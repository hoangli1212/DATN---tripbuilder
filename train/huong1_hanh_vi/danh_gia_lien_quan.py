# -*- coding: utf-8 -*-
"""
DANH GIA "NGUOI DI DIEM NAY CUNG DI" (ung_dung/kham_pha.py, item-to-item CF + nhung mo ta).

Bai toan (bo de mot): moi hanh trinh that (1 ngay tour / 1 ngay chup anh) co >= 2 diem app cung vung; lay lan luot
1 diem lam truy van i -> xep cac diem con lai CUNG VUNG; dap an = cac diem khac trong cung hanh trinh.
Chi so: Recall@5, NDCG@5 (nhi phan) - trung binh theo truy van roi theo hanh trinh.
Chia theo cot tap cua hanh_trinh.csv (theo nguoi): dong xuat hien tu A -> chon ALPHA, LAM, BETA tren B;
dong xuat hien tu A+B -> bao cao MOT LAN tren C. Moc: pho bien (so hanh trinh), chi dong xuat hien tho (C_ij),
xac suat co dieu kien P(j|i) (alpha = 1, khong nhung), chi nhung mo ta (cos), ngau nhien.
Ra: results/lien_quan.md, models/lien_quan.json (tham so cho app).
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/danh_gia_lien_quan.py
"""
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
from kham_pha import TQ, TQ_TRAIN, dong_xuat_hien, nhung_vung, diem_lien_quan  # noqa: E402

LUOI = dict(alpha=[0.3, 0.5, 0.7, 1.0], lam=[0.0, 1.0, 3.0], beta=[0.0, 0.05, 0.1, 0.3])
LUOI_LGB = dict(num_leaves=[7, 15, 31], min_child_samples=[20, 50])


def truy_van(bo, tap):
    """[(trail_id, i, ung vien (np), set dap an)]"""
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig", usecols=["trail_id", "tap"])
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig", usecols=["trail_id", "ma_dd"])
    lg = lg[lg.trail_id.isin(ht[ht.tap == tap].trail_id)]
    chi_so = {}
    for k, d in enumerate(bo.dd):
        m = int(float(d["ma_dd"]))
        if m >= 0:
            chi_so.setdefault(m, []).append(k)
    vung = np.array([d["vung"] for d in bo.dd])
    ung_vung = {v: np.array([k for k in bo.dia_diem_vung(v) if not bo.dd[k].get("chi_di_qua_app")]) for v in set(vung)}
    ra = []
    for t, g in lg.groupby("trail_id").ma_dd:
        ks = sorted({k for m in g for k in chi_so.get(int(m), [])})
        for v in sorted({vung[k] for k in ks}):              # sap xep: thu tu set chuoi doi moi lan chay
            kv = [k for k in ks if vung[k] == v and k in set(ung_vung[v])]
            if len(kv) < 2:
                continue
            for i in kv:
                ra.append((t, i, ung_vung[v][ung_vung[v] != i], set(kv) - {i}))
    return ra


def cham(tv, ham):
    """-> DataFrame(trail, recall5, ndcg5) theo truy van."""
    out = []
    for t, i, ung, dap in tv:
        s = ham(i, ung)
        top = ung[np.argsort(-s, kind="stable")[:5]]
        hit = np.array([k in dap for k in top], float)
        idcg = (1 / np.log2(np.arange(2, min(len(dap), 5) + 2))).sum()
        out.append((t, hit.sum() / min(len(dap), 5), (hit / np.log2(np.arange(2, len(top) + 2))).sum() / idcg))
    d = pd.DataFrame(out, columns=["trail", "recall5", "ndcg5"])
    return d.groupby("trail")[["recall5", "ndcg5"]].mean()


def lgb_xep(bo, C, nn, E, B, Cq, seed=0):
    """LightGBM LambdaMART tren DAC_TRUNG_LQ (kham_pha.dac_trung_lien_quan); thong ke tu C, nn (tap A).
    Train tren 70 % hanh trinh B, dung som + chon tham so tren 30 % con lai -> du doan cho Cq."""
    import lightgbm as lgb
    from kham_pha import dac_trung_lien_quan

    def mau(tv):
        X, y, g = [], [], []
        for t, i, ung, dap in tv:
            X.append(dac_trung_lien_quan(bo, C, nn, E, i, ung))
            y.append(np.array([k in dap for k in ung], int))
            g.append(len(ung))
        return np.vstack(X), np.concatenate(y), np.array(g)
    r = np.random.default_rng(seed)
    ht = sorted({t for t, *_ in B})
    val = set(r.choice(ht, size=int(0.3 * len(ht)), replace=False).tolist())
    Tr, Va = mau([x for x in B if x[0] not in val]), mau([x for x in B if x[0] in val])
    tot, best = None, -1
    for vals in itertools.product(*LUOI_LGB.values()):
        ts = dict(zip(LUOI_LGB, vals))
        m = lgb.LGBMRanker(objective="lambdarank", n_estimators=1000, learning_rate=0.05, subsample=0.8,
                           subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=seed,
                           deterministic=True, force_row_wise=True, **ts)   # chay lai ra cung ket qua
        m.fit(*Tr[:2], group=Tr[2], eval_set=[Va[:2]], eval_group=[Va[2]], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        sc = m.best_score_["valid_0"]["ndcg@5"]
        if sc > best:
            best, tot = sc, (ts, m)
    ts, m = tot
    print("LightGBM lien quan: tham so", ts, "so cay", m.best_iteration_, "NDCG@5 val", round(best, 4))
    return m, ts


def bootstrap(a, b, n=2000, seed=0):
    r = np.random.default_rng(seed)
    d = a - b
    bs = [d[r.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def cac_ham(C, nn, E, ts, seed=0):
    r = np.random.default_rng(seed)
    pop = np.log1p(nn)
    return {"**Lọc cộng tác + nhúng (kham_pha.py)**": lambda i, u: diem_lien_quan(C, nn, E, i, u, **ts) + 1e-6 * pop[u],
            "Xác suất có điều kiện P(j | i)": lambda i, u: C[i, u] / max(nn[i], 1) + 1e-6 * pop[u],
            "Đồng xuất hiện thô C_ij": lambda i, u: C[i, u] + 1e-6 * pop[u],
            "Chỉ nhúng mô tả (cos)": lambda i, u: E[u] @ E[i],
            "Phổ biến": lambda i, u: pop[u],
            "Ngẫu nhiên": lambda i, u: r.random(len(u))}


def main():
    from lap_lich_vn import BoLapLichVN
    bo = BoLapLichVN()
    E = nhung_vung(bo)
    B, Cq = truy_van(bo, "B"), truy_van(bo, "C")
    print("truy van B", len(B), "C", len(Cq))
    CA, nA = dong_xuat_hien(bo, ("A",))
    luoi = []
    for vals in itertools.product(*LUOI.values()):
        ts = dict(zip(LUOI, vals))
        d = cham(B, lambda i, u: diem_lien_quan(CA, nA, E, i, u, **ts) + 1e-6 * np.log1p(nA[u]))
        luoi.append(dict(**ts, NDCG5_B=d.ndcg5.mean(), Recall5_B=d.recall5.mean()))
    L = pd.DataFrame(luoi).sort_values("NDCG5_B", ascending=False).reset_index(drop=True)
    tot = {k: float(L.iloc[0][k]) for k in LUOI}
    print(L.head(5).to_string(index=False))

    from kham_pha import dac_trung_lien_quan, DAC_TRUNG_LQ
    m_lgb, ts_lgb = lgb_xep(bo, CA, nA, E, B, Cq)
    m_lgb.booster_.save_model(os.path.join(HERE, "models", "lien_quan_lgb.txt"), num_iteration=m_lgb.best_iteration_)
    imp = pd.Series(m_lgb.booster_.feature_importance("gain"), index=DAC_TRUNG_LQ)
    imp = (imp / imp.sum()).sort_values(ascending=False).round(3)
    CAB, nAB = dong_xuat_hien(bo, ("A", "B"))
    kq, cot = [], {}
    ham = {"LightGBM (đặc trưng thống kê từ A)": lambda i, u: m_lgb.predict(dac_trung_lien_quan(bo, CA, nA, E, i, u)),
           "P(j | i) (thống kê từ A, cùng dữ liệu với LightGBM)": lambda i, u: CA[i, u] / max(nA[i], 1) + 1e-6 * np.log1p(nA[u])}
    ham.update(cac_ham(CAB, nAB, E, tot))
    for ten, h in ham.items():
        d = cham(Cq, h)
        cot[ten] = d
        kq.append(dict(cach=ten, NDCG5=d.ndcg5.mean(), Recall5=d.recall5.mean()))
    K = pd.DataFrame(kq)
    chinh = cot["**Lọc cộng tác + nhúng (kham_pha.py)**"].ndcg5.to_numpy()
    ss = [(t, bootstrap(chinh, d.ndcg5.to_numpy())) for t, d in cot.items() if not t.startswith("**")]
    g_lgb = cot["LightGBM (đặc trưng thống kê từ A)"].ndcg5.to_numpy()
    ss_lgb = [(t, bootstrap(g_lgb, cot[t].ndcg5.to_numpy())) for t in
              ("P(j | i) (thống kê từ A, cùng dữ liệu với LightGBM)", "**Lọc cộng tác + nhúng (kham_pha.py)**", "Phổ biến")]
    print(K.to_string(index=False))
    for t, v in ss + [("LGB vs " + t, v) for t, v in ss_lgb]:
        print(" ", t, [round(x, 4) for x in v])

    os.makedirs(os.path.join(HERE, "models"), exist_ok=True)
    json.dump(dict(tham_so=tot, chon_tren="B (dong xuat hien tu A)", NDCG5_C=round(float(chinh.mean()), 4),
                   lgb=dict(tham_so=ts_lgb, NDCG5_C=round(float(g_lgb.mean()), 4),
                            dung=bool(ss_lgb[0][1][1] > 0), dac_trung=DAC_TRUNG_LQ)),
              open(os.path.join(HERE, "models", "lien_quan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def md(df):
        hang = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            hang.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(hang)

    n_ht = len(cot["Phổ biến"])
    dong = ["# “Người đi điểm này cũng đi” – gợi ý liên quan (item-to-item)", "",
            "Bài toán bỏ-một: mỗi hành trình thật (1 ngày tour / 1 ngày chụp ảnh) có ≥ 2 điểm app cùng vùng; lần lượt lấy 1 "
            "điểm làm truy vấn, xếp các điểm còn lại cùng vùng, đáp án = các điểm khác trong cùng hành trình. Chia theo "
            "người (cột `tap` của `hanh_trinh.csv`): đồng xuất hiện tính từ A để chọn tham số trên B; từ A+B để báo cáo "
            "**một lần** trên C.", "",
            "Công thức (lọc cộng tác item-to-item kiểu Amazon – Linden, Smith & York 2003 – cộng nhúng mô tả cho điểm ít "
            "dữ liệu): `s(i,j) = C_ij / (n_i^α · n_j^(1−α)) · C_ij / (C_ij + λ) + β · cos(e_i, e_j)`.", "",
            f"- Truy vấn: B {len(B)}, C {len(Cq)} ({n_ht} hành trình ở C).",
            f"- Tham số chọn trên B: `{tot}`.", "",
            "## Lưới trên B (5 tốt nhất)", "", md(L.head(5)), "",
            "## Kết quả trên C (báo cáo một lần)", "", md(K), "",
            "Chênh NDCG@5 so với từng mốc (bootstrap theo hành trình, 2.000 lần, KTC 95 %):", ""]
    dong += [f"- {t}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''}" for t, (d, lo, hi) in ss]
    dong += ["", "## LightGBM LambdaMART", "",
             f"Đặc trưng `{DAC_TRUNG_LQ}` tính từ thống kê tập A; train trên 70 % hành trình B, chọn tham số + dừng sớm "
             f"trên 30 % còn lại (`{ts_lgb}`); báo cáo trên C. Chênh NDCG@5 của LightGBM:", ""]
    dong += [f"- so với {t}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''}" for t, (d, lo, hi) in ss_lgb]
    dong += ["", "Độ quan trọng đặc trưng (gain): " + ", ".join(f"{k} {v}" for k, v in imp.items()), "",
             f"**App dùng LightGBM:** {'có' if ss_lgb[0][1][1] > 0 else 'không'} (chỉ khi hơn P(j | i) cùng dữ liệu có ý nghĩa).",
             "", "Hạn chế: 77 % hành trình là tour (công ty chọn) → “đi cùng” phản ánh tuyến tour phổ biến nhiều hơn "
             "sở thích cá nhân; đáp án chỉ gồm điểm đã ghé cùng ngày (điểm hợp nhưng chưa ghé bị tính là sai)."]
    open(os.path.join(HERE, "results", "lien_quan.md"), "w", encoding="utf-8").write("\n".join(dong))
    print("ghi results/lien_quan.md, models/lien_quan.json")


if __name__ == "__main__":
    main()

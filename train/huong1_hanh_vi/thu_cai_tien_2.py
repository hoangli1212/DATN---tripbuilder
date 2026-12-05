# -*- coding: utf-8 -*-
"""
THU CAI TIEN MO-DUN 1 - DOT 2 (sau khi da co 33 dac trung). Quy trinh: hoc A, CHON tren B, C bao cao MOT LAN.
  1. Lai SASRec: 33 dac trung + 3 dac trung SASRec (diem out-of-fold tren A, results/tuan_tu/diem_tuan_tu.npz).
  2. Nhan phan cap: diem ghe ngay sau = 2, diem ghe o buoc sau nua = 1 (danh gia van chi tinh diem ngay sau).
  3. Chinh lai sieu tham so cho mo hinh lai (luoi nho tren B).
  4. Trung binh 5 seed (bagging).
  5. Huan luyen tren A+B (sau khi da chon cau hinh tren B): thong ke hanh vi + mau tu A U B (out-of-fold), so cay =
     trung vi so cay dung som x 1,2; Markov cung tinh tren A U B de so sanh cong bang.
Ra: results/thu_cai_tien_huong1_dot2.md
CHAY (tu thu muc tripbuilder): python train/huong1_hanh_vi/thu_cai_tien_2.py
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402
from so_sanh_tuan_tu import dac_trung_tt, z_nhom  # noqa: E402

OUT = os.path.join(T.HERE, "results", "thu_cai_tien_huong1_dot2")
TOT = {k: (float(v) if k == "learning_rate" else int(v)) for k, v in pd.read_csv(
    os.path.join(T.HERE, "results", "hanh_vi_toan_quoc_luoi.csv")).iloc[0][["num_leaves", "learning_rate",
                                                                            "min_child_samples"]].items()}


def nhan_buoc_sau(chuyen, S):
    """nhan cho diem ghe o buoc SAU NUA (k+1), cung thu tu mau / ung vien voi T.tao_mau."""
    y2 = []
    for c in chuyen:
        d = c["diem"]
        for k in range(1, len(d)):
            tien, dich = d[:k], d[k]
            ung = S["THEO_VUNG"].get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, tien)]
            if dich not in ung or len(ung) < 2:
                continue
            y2.append((ung == d[k + 1]).astype(int) if k + 1 < len(d) else np.zeros(len(ung), int))
    return np.concatenate(y2)


def nhan_buoc_sau_oof(chuyen, S, seed=42):
    nh = np.array(sorted({c["nguoi"] for c in chuyen}))
    np.random.default_rng(seed).shuffle(nh)
    phan = {u: i % 5 for i, u in enumerate(nh)}
    return np.concatenate([nhan_buoc_sau([c for c in chuyen if phan[c["nguoi"]] == f], S) for f in range(5)])


def du_lieu():
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd),
             THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),  # noqa
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    return dd, tap, S, lich_su, n


def main():
    import lightgbm as lgb
    t0 = time.time()
    dd, tap, S, lich_su, n = du_lieu()
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n, S["NHOM"])
    Xb, yb, gb, mb = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
    y2a = nhan_buoc_sau_oof(tap["A"], S)
    assert len(y2a) == len(ya)
    z = np.load(os.path.join(T.HERE, "results", "tuan_tu", "diem_tuan_tu.npz"))
    for k, (y, g) in dict(A=(ya, ga), B=(yb, gb), C=(yc, gc)).items():
        assert np.array_equal(z[f"y_{k}"], y) and np.array_equal(z[f"g_{k}"], g), f"mau {k} khong khop SASRec"
    tt = {s: (dac_trung_tt(z[f"sasrec_day_du_Aoof_s{s}"], ga), dac_trung_tt(z[f"sasrec_day_du_B_s{s}"], gb),
              dac_trung_tt(z[f"sasrec_day_du_C_s{s}"], gc)) for s in (0, 1, 2)}
    print(f"du lieu xong {time.time() - t0:.0f}s", flush=True)
    nd = lambda s, y, g: T.chi_so(s, y, g)[:, 4].mean()                   # noqa: E731

    def mo_hinh(lai, nhan2, ts, seed, s_tt=None):
        s_tt = seed % 3 if s_tt is None else s_tt
        A = np.c_[Xa, tt[s_tt][0]] if lai else Xa
        B = np.c_[Xb, tt[s_tt][1]] if lai else Xb
        C = np.c_[Xc, tt[s_tt][2]] if lai else Xc
        y = (2 * ya + (y2a if nhan2 else 0)) if nhan2 else ya
        m = lgb.LGBMRanker(**T.CO_DINH, **ts, random_state=seed)
        m.fit(A, y, group=ga, eval_set=[(B, yb)], eval_group=[gb], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        return m.predict(B), m.predict(C), m.best_iteration_

    kq, diem_C = [], {}

    def thu(ten, lai, nhan2, ts, seeds=(0, 1, 2), tb=False):
        Bs, Cs, cay = [], [], []
        for s in seeds:
            b, c, k = mo_hinh(lai, nhan2, ts, s)
            Bs.append(b)
            Cs.append(c)
            cay.append(k)
        if tb:
            nb = nd(np.mean([z_nhom(b, gb) for b in Bs], 0), yb, gb)
        else:
            nb = float(np.mean([nd(b, yb, gb) for b in Bs]))
        kq.append(dict(cau_hinh=ten, NDCG10_B=round(nb, 4), so_cay=cay))
        diem_C[ten] = (Cs, tb)
        print(f"[{time.time() - t0:5.0f}s] {ten}: B {nb:.4f} cay {cay}", flush=True)
        return nb

    thu("33 đặc trưng", False, False, TOT)
    thu("33 đặc trưng + nhãn phân cấp", False, True, TOT)
    thu("Lai SASRec", True, False, TOT)
    thu("Lai SASRec + nhãn phân cấp", True, True, TOT)
    best_nhan = kq[3]["NDCG10_B"] > kq[2]["NDCG10_B"]
    luoi = dict(num_leaves=[7, 15, 31], learning_rate=[0.03, 0.05], min_child_samples=[50, 100, 200])
    L = []
    for vals in itertools.product(*luoi.values()):
        ts = dict(zip(luoi, vals))
        b, _, k = mo_hinh(True, best_nhan, ts, 0)
        L.append(dict(**ts, NDCG10_B=round(nd(b, yb, gb), 4), so_cay=k))
    L = pd.DataFrame(L).sort_values("NDCG10_B", ascending=False)
    TOT_LAI = {k: (float(L.iloc[0][k]) if k == "learning_rate" else int(L.iloc[0][k])) for k in luoi}
    ten_lai = "Lai SASRec" + (" + nhãn phân cấp" if best_nhan else "")
    thu(f"{ten_lai}, chỉnh tham số {TOT_LAI}", True, best_nhan, TOT_LAI)
    thu(f"{ten_lai}, chỉnh tham số, TB 5 seed", True, best_nhan, TOT_LAI, seeds=(0, 1, 2, 3, 4), tb=True)
    K = pd.DataFrame(kq)
    chon = K.iloc[2:].sort_values("NDCG10_B", ascending=False).iloc[0].cau_hinh       # chon trong cac cach lai
    print("CHON tren B:", chon, flush=True)

    # ---------------- C mot lan: 33 dac trung (moc), lai goc, cach chon
    def r_C(ten):
        Cs, tb = diem_C[ten]
        if tb:
            return T.chi_so(np.mean([z_nhom(c, gc) for c in Cs], 0), yc, gc)
        return np.mean([T.chi_so(c, yc, gc) for c in Cs], 0)

    rng = np.random.default_rng(0)

    def bs(a, b):
        d = [(b[i, 4] - a[i, 4]).mean() for i in (rng.integers(0, len(a), len(a)) for _ in range(2000))]
        return (b[:, 4] - a[:, 4]).mean(), *np.percentile(d, [2.5, 97.5])

    goc = r_C("33 đặc trưng")
    hang_C = [("33 đặc trưng (hiện tại)", goc), ("Lai SASRec (hiện tại)", r_C("Lai SASRec"))]
    if chon != "Lai SASRec":
        hang_C.append((chon, r_C(chon)))

    # ---------------- 5. huan luyen tren A+B (cau hinh 33 dac trung da chon tren B), so voi Markov tren A+B
    AB = tap["A"] + tap["B"]
    X7, y7, g7, _ = T.tao_mau_oof(AB, lich_su, n, S)
    tkAB = T.ThongKe(AB, n, S["NHOM"])
    Xc7, yc7, gc7, _ = T.tao_mau(tap["C"], lich_su, tkAB, S)
    assert np.array_equal(yc7, yc)
    n_cay = int(np.median(kq[0]["so_cay"]) * 1.2)
    ds7 = []
    for s in (0, 1, 2):
        m = lgb.LGBMRanker(**{**T.CO_DINH, "n_estimators": n_cay}, **TOT, random_state=s)
        m.fit(X7, y7, group=g7)
        ds7.append(m.predict(Xc7))
    r7 = np.mean([T.chi_so(d, yc, gc) for d in ds7], 0)
    di = {d: j for j, d in enumerate(T.DT)}
    mk_A = T.chi_so(Xc[:, di["chuyen"]] + 1e-3 * Xc[:, di["pho_bien"]], yc, gc)
    mk_AB = T.chi_so(Xc7[:, di["chuyen"]] + 1e-3 * Xc7[:, di["pho_bien"]], yc, gc)

    md = ["# Thử cải tiến mô-đun 1 – đợt 2", "",
          f"Cấu hình gốc (33 đặc trưng, chọn trên B): {TOT}. Học trên A, **chọn trên B**, C báo cáo một lần.", "",
          "## Trên tập B", "", "| Cách | NDCG@10 B | Số cây (dừng sớm) |", "|---|---|---|"]
    md += [f"| {r.cau_hinh} | {r.NDCG10_B:.4f} | {r.so_cay} |" for r in K.itertuples()]
    md += ["", f"Lưới cho mô hình lai (seed 0) – tốt nhất: {TOT_LAI}", "", "## Trên tập C (báo cáo một lần)", "",
           "| Cách | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 | Chênh NDCG@10 so với 33 đặc trưng [KTC 95 %] |",
           "|---|---|---|---|---|---|---|"]
    for ten, r in hang_C:
        d, lo, hi = bs(goc, r)
        md.append(f"| {ten} | " + " | ".join(f"{v:.3f}" for v in r.mean(0)) +
                  (" | – |" if r is goc else f" | {d:+.4f} [{lo:+.4f}; {hi:+.4f}] |"))
    d, lo, hi = bs(goc, r7)
    md += ["", "## Huấn luyện trên A + B (cấu hình đã chọn trên B, số cây = trung vị dừng sớm × 1,2)", "",
           "| Cách | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |", "|---|---|---|---|---|---|",
           "| LightGBM 33 đặc trưng, học trên A + B | " + " | ".join(f"{v:.3f}" for v in r7.mean(0)) + " |",
           "| Markov, thống kê A | " + " | ".join(f"{v:.3f}" for v in mk_A.mean(0)) + " |",
           "| Markov, thống kê A + B | " + " | ".join(f"{v:.3f}" for v in mk_AB.mean(0)) + " |", "",
           f"Chênh NDCG@10 (A + B so với chỉ A, cùng 33 đặc trưng): {d:+.4f} [{lo:+.4f}; {hi:+.4f}]"]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    L.to_csv(OUT + "_luoi.csv", index=False, encoding="utf-8-sig")
    print("\n".join(md))
    print(f"xong {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

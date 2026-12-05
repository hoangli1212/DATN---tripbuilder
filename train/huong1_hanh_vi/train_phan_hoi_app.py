# -*- coding: utf-8 -*-
"""
HUONG 1 - MO HINH PHAN HOI: HOC TU HANH VI NGUOI DUNG TRONG APP (nhat ky ung_dung/du_lieu_app/hanh_vi.db).

BAI TOAN: moi LAN HIEN = 1 nhom xep hang:
  hien_lich_trinh   cac diem cua lich trinh vua lap (vi tri = thu tu trong lich)
  hien_goi_y_rieng  khung "Goi y rieng cho ban" (vi tri = hang 1..5)
NHAN (phan ung SAU lan hien, truoc lan hien ke tiep cung loai trong phien):
  3 = Thich (giu) / Them vao lich (them);  2 = nam trong lich da chot;  1 = hien nhung khong phan ung;  0 = Khong thich / Doi
DAC TRUNG: ca_nhan_hoa.dac_trung_phan_hoi (DUNG CHUNG voi app) tinh tu HO SO CHI GOM phan hoi TRUOC lan hien
  -> phat lai su kien tung phien theo thu tu id; khong ro ri nhan.
CHIA TAP theo NGUOI (ma phien, tao_du_lieu_tu_app.tap_cua): A train, B chon sieu tham so + dung som, C bao cao 1 lan.
MOC SO SANH tren C: thu tu app da hien (vi tri), cong thuc ca nhan hoa hien tai (he so Rocchio + Beta), pho bien.
Chi so: NDCG@5 (nhan bac 0-3), Hit@1 (diem dau co nhan >= 2); chi nhom co >= 2 muc nhan khac nhau.
Ra: models/phan_hoi_app.txt + .json, results/phan_hoi_app.md. App CHI dung mo hinh khi dung_trong_app = true:
  du lieu THAT (khong --mo-phong), >= 30 phien tren C, va hon cong thuc hien tai co y nghia (KTC 95% > 0).

CHAY (tu thu muc tripbuilder; venv chinh):
  python train/huong1_hanh_vi/train_phan_hoi_app.py                       # nhat ky that
  python train/huong1_hanh_vi/train_phan_hoi_app.py --db X.db --ra THU_MUC --mo-phong   # kiem tra duong ong bang du lieu gia
"""
import argparse
import copy
import itertools
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
from tao_du_lieu_tu_app import DB, doc_db, tap_cua  # noqa: E402

LOAI_HIEN = {"hien_lich_trinh": 0, "hien_goi_y_rieng": 1, "hien_kham_pha": 1}   # kham pha: danh sach goi y nhu goi y rieng
NHAN_PH = {"giu": 3, "them": 3, "luu": 3, "bo": 0, "doi": 0, "bo_luu": 0}
HO_SO_PH = {"them": "giu", "luu": "giu", "bo_luu": "bo"}          # su kien -> cap nhat ho so
LUOI = dict(num_leaves=[7, 15], learning_rate=[0.05], min_child_samples=[10, 30])
CO_DINH = dict(objective="lambdarank", n_estimators=1000, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
               reg_lambda=1.0, verbose=-1)
SEEDS = [0, 1, 2]
TOI_THIEU_NHOM_A = 50
TOI_THIEU_PHIEN_C = 30


# ============================================================================ phat lai nhat ky -> mau
def _khu(r):
    """khu hien thi (kham pha: khop / rieng / lien_quan / pho_bien) trong du_lieu JSON; None voi loai khac."""
    try:
        return json.loads(r.du_lieu).get("khu") if r.du_lieu else None
    except (TypeError, ValueError):
        return None


def tao_mau(bo, sk):
    from ca_nhan_hoa import HoSo, dac_trung_phan_hoi
    vt = {(d["ten"], d["vung"]): k for k, d in enumerate(bo.dd)}
    sk = sk.copy()
    sk["k"] = [vt.get((t, v)) for t, v in zip(sk.ten, sk.vung)]
    goc = HoSo(bo)
    X, y, nhom, meta = [], [], [], []
    for mp, g in sk.groupby("ma_phien", sort=False):
        hs = copy.copy(goc)
        hs.w = {}
        ds_hien = []               # [dict(loai, ung, F, nhan)]
        mo = {}                    # loai hien -> lan hien dang nhan phan hoi
        chot_cuoi = []
        rows = list(g.itertuples())
        i = 0
        while i < len(rows):
            r = rows[i]
            if r.loai in LOAI_HIEN:                       # 1 khoi lien tiep cung loai = 1 lan hien
                j = i
                khu = _khu(r)
                while j < len(rows) and rows[j].loai == r.loai and rows[j].ma_lich == r.ma_lich and _khu(rows[j]) == khu                         and not (j > i and r.loai != "hien_lich_trinh" and rows[j].hang == 1):   # hang 1 = danh sach moi
                    j += 1
                ung, vi_tri = [], []
                for n, x in enumerate(rows[i:j]):
                    if x.k == x.k and x.k is not None and int(x.k) not in ung:
                        ung.append(int(x.k))
                        vi_tri.append(int(x.hang) if r.loai != "hien_lich_trinh" and x.hang == x.hang else n + 1)
                if len(ung) >= 2:
                    h = dict(loai=r.loai, ung=ung, F=dac_trung_phan_hoi(bo, hs, ung, vi_tri, LOAI_HIEN[r.loai]),
                             nhan={k: 1 for k in ung}, ma_lich=r.ma_lich)
                    ds_hien.append(h)
                    mo[(r.loai, khu)] = h
                i = j
                continue
            k = int(r.k) if r.k == r.k and r.k is not None else None
            if r.loai in NHAN_PH and k is not None:
                for h in mo.values():
                    if k in h["nhan"]:
                        h["nhan"][k] = NHAN_PH[r.loai]          # phan ung cuoi cung thang
                hs.cap_nhat(HO_SO_PH.get(r.loai, r.loai), k)
            elif r.loai == "chot":
                j = i
                ds = []
                while j < len(rows) and rows[j].loai == "chot":
                    if rows[j].k == rows[j].k and rows[j].k is not None:
                        ds.append(int(rows[j].k))
                    j += 1
                h = mo.get(("hien_lich_trinh", None))
                for kk in ds:
                    if h is not None and kk in h["nhan"] and h["nhan"][kk] == 1:
                        h["nhan"][kk] = 2
                    hs.cap_nhat("chot", kk)
                chot_cuoi = ds
                i = j
                continue
            elif r.loai == "danh_gia" and chot_cuoi:
                hs.cham_sao(chot_cuoi, json.loads(r.du_lieu)["sao"])
            i += 1
        for h in ds_hien:
            nh = np.array([h["nhan"][k] for k in h["ung"]])
            if len(set(nh)) < 2:
                continue
            X.append(h["F"])
            y.append(nh)
            nhom.append(len(nh))
            meta.append(dict(ma_phien=mp, tap=tap_cua(mp), loai=h["loai"], n=len(nh), ung=h["ung"]))
    if not X:
        return None
    return np.vstack(X), np.concatenate(y), np.array(nhom), pd.DataFrame(meta)


# ============================================================================ chi so
def ndcg5(diem, y, g):
    out, s = [], 0
    for n in g:
        sc, lb = diem[s:s + n], y[s:s + n].astype(float)
        thu_tu = np.argsort(-sc, kind="stable")[:5]
        dcg = ((2 ** lb[thu_tu] - 1) / np.log2(np.arange(2, len(thu_tu) + 2))).sum()
        tot = np.sort(lb)[::-1][:5]
        idcg = ((2 ** tot - 1) / np.log2(np.arange(2, len(tot) + 2))).sum()
        out.append((dcg / idcg if idcg > 0 else 0.0, float(lb[thu_tu[0]] >= 2)))
        s += n
    return np.array(out)


def chia(X, y, g, meta, tap):
    m = (meta.tap == tap).to_numpy()
    dong = np.repeat(m, g)
    return X[dong], y[dong], g[m], meta[m].reset_index(drop=True)


def bootstrap(a, b, n=2000, seed=0):
    d = a - b
    r = np.random.default_rng(seed)
    bs = [d[r.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


# ============================================================================ main
def danh_gia_so_thich_that(db, C, cac_mh, moc, j):
    """Chi voi du lieu ban thuc: cham thu hang tren C theo SO THICH THAT (diem nguoi that da ghe, R = 1/0) thay vi
    theo click; vi_tri dat = 1 nhu luc app goi (bo loi the hoc thien lech vi tri)."""
    f = os.path.splitext(db)[0] + "_so_thich.json"
    if not os.path.exists(f):
        return []
    rel = {k: set(v) for k, v in json.load(open(f, encoding="utf-8")).items()}
    R = np.concatenate([[float(k in rel.get(mp, ())) for k in u] for mp, u in zip(C[3].ma_phien, C[3].ung)])
    X1 = C[0].copy()
    X1[:, j["vi_tri"]] = 1
    co = np.array([R[s:s + n].sum() > 0 for s, n in zip(np.r_[0, np.cumsum(C[2])[:-1]], C[2])])
    lgb_r = np.mean([ndcg5(m.predict(X1), R, C[2]) for m in cac_mh], 0)[co, 0]
    dong = ["", "## Theo sở thích thật (chỉ có ở dữ liệu bán thực)", "",
            f"Nhãn = 1 nếu người thật đã ghé điểm đó, 0 nếu không; vị trí cố định = 1 như lúc app dùng mô hình. "
            f"{int(co.sum())}/{len(co)} lần hiển thị ở C có ít nhất 1 điểm người đó đã ghé.", "",
            "| cách | NDCG@5 | chênh LightGBM − cách (KTC 95%) |", "|---|---|---|",
            f"| **LightGBM phản hồi** | {lgb_r.mean():.3f} | |"]
    for ten, sc in moc.items():
        r = ndcg5(sc, R, C[2])[co, 0]
        d, lo, hi = bootstrap(lgb_r, r)
        dong.append(f"| {ten} | {r.mean():.3f} | {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''} |")
        print("  so thich that:", ten, round(r.mean(), 4), [round(x, 4) for x in (d, lo, hi)])
    print("  so thich that: LightGBM", round(lgb_r.mean(), 4))
    return dong


def main():
    import lightgbm as lgb
    from ca_nhan_hoa import DT_PHAN_HOI, F_MO_HINH_PH
    from lap_lich_vn import BoLapLichVN
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.environ.get("HANH_VI_DB", DB))
    ap.add_argument("--ra", default=None, help="thu muc ra (mac dinh models/ + results/)")
    ap.add_argument("--mo-phong", action="store_true", help="du lieu GIA LAP: chi kiem tra duong ong, khong dung trong app")
    ap.add_argument("--ban-thuc", action="store_true", help="du lieu BAN THUC (mo_phong_ban_thuc.py): khong dung trong app")
    a = ap.parse_args()
    ban_thuc = a.ban_thuc
    a.mo_phong = a.mo_phong or a.ban_thuc
    if a.mo_phong and a.ra is None:
        sys.exit("--mo-phong phai kem --ra (khong ghi de mo hinh / ket qua that)")
    f_mh = os.path.join(a.ra, "phan_hoi_app.txt") if a.ra else F_MO_HINH_PH
    f_md = os.path.join(a.ra, "phan_hoi_app.md") if a.ra else os.path.join(HERE, "results", "phan_hoi_app.md")
    if a.ra:
        os.makedirs(a.ra, exist_ok=True)
    if not os.path.exists(a.db):
        sys.exit(f"chua co nhat ky: {a.db}")
    _, sk, _ = doc_db(a.db)
    bo = BoLapLichVN()
    du = tao_mau(bo, sk)
    tieu_de = ["# Mô hình phản hồi – học từ hành vi người dùng trong app", ""]
    if ban_thuc:
        tieu_de += ["> **DỮ LIỆU BÁN THỰC** (`mo_phong_ban_thuc.py`), **không phải người dùng thật**: sở thích lấy từ "
                    "điểm người thật (hành trình tập B/C) đã ghé; cách bấm theo mô hình click đã công bố (Joachims và "
                    "cộng sự 2017; Oosterhuis & de Rijke 2018). Tỉ lệ bấm Không thích, tỉ lệ chốt là giả định. "
                    f"Cấu hình: `{os.path.splitext(a.db)[0]}_cau_hinh.json`.", ""]
    elif a.mo_phong:
        tieu_de += ["> **DỮ LIỆU MÔ PHỎNG** (`mo_phong_nhat_ky_app.py`): chỉ kiểm tra đường ống chạy đúng. Sở thích ẩn của "
                    "người dùng giả được đặt trong cùng không gian nhúng với đặc trưng, nên số liệu dưới đây **không** "
                    "phải kết quả và không được báo cáo.", ""]
    if du is None:
        open(f_md, "w", encoding="utf-8").write("\n".join(tieu_de + ["Chưa có lần hiển thị nào có phản hồi."]))
        print("chua co lan hien nao co phan hoi")
        return
    X, y, g, meta = du
    A, B, C = (chia(X, y, g, meta, t) for t in "ABC")
    so = {t: dict(phien=int(d[3].ma_phien.nunique()), lan_hien=len(d[2]), dong=len(d[1])) for t, d in zip("ABC", (A, B, C))}
    print("so lieu:", so)
    if len(A[2]) < TOI_THIEU_NHOM_A or len(B[2]) == 0 or len(C[2]) == 0:
        open(f_md, "w", encoding="utf-8").write("\n".join(tieu_de + [
            f"**Chưa đủ dữ liệu để train** (cần ≥ {TOI_THIEU_NHOM_A} lần hiển thị có phản hồi ở tập A và có B, C).", "",
            f"Hiện có: `{so}`."]))
        print("chua du du lieu")
        return

    # ---- chon sieu tham so tren B (seed 0, dung som theo NDCG@5)
    luoi = []
    for vals in itertools.product(*LUOI.values()):
        ts = dict(zip(LUOI, vals))
        m = lgb.LGBMRanker(**CO_DINH, **ts, random_state=0)
        m.fit(A[0], A[1], group=A[2], eval_set=[(B[0], B[1])], eval_group=[B[2]], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        luoi.append(dict(**ts, so_cay=int(m.best_iteration_ or CO_DINH["n_estimators"]),
                         NDCG5_B=round(float(ndcg5(m.predict(B[0]), B[1], B[2])[:, 0].mean()), 4)))
    L = pd.DataFrame(luoi).sort_values("NDCG5_B", ascending=False).reset_index(drop=True)
    tot = {k: type(LUOI[k][0])(L.iloc[0][k]) for k in LUOI}

    # ---- train cuoi (3 seed) + bao cao 1 lan tren C
    du_doan, cay, mh, cac_mh = [], [], None, []
    for s in SEEDS:
        m = lgb.LGBMRanker(**CO_DINH, **tot, random_state=s)
        m.fit(A[0], A[1], group=A[2], eval_set=[(B[0], B[1])], eval_group=[B[2]], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        du_doan.append(ndcg5(m.predict(C[0]), C[1], C[2]))
        cay.append(int(m.best_iteration_ or CO_DINH["n_estimators"]))
        mh = mh or m
        cac_mh.append(m)
    j = {c: i for i, c in enumerate(DT_PHAN_HOI)}
    lgb_c = np.mean(du_doan, 0)
    moc = {"Thứ tự app đã hiển thị": -C[0][:, j["vi_tri"]],
           "Công thức cá nhân hóa hiện tại (Rocchio + Beta)": C[0][:, j["log_he_so"]] - 1e-3 * C[0][:, j["vi_tri"]],
           "Phổ biến": C[0][:, j["pho_bien"]]}
    kq = [dict(cach="**LightGBM phản hồi**", NDCG5=lgb_c[:, 0].mean(), Hit1=lgb_c[:, 1].mean())]
    so_sanh = []
    for ten, sc in moc.items():
        r = ndcg5(sc, C[1], C[2])
        kq.append(dict(cach=ten, NDCG5=r[:, 0].mean(), Hit1=r[:, 1].mean()))
        so_sanh.append((ten, bootstrap(lgb_c[:, 0], r[:, 0])))
    K = pd.DataFrame(kq)
    theo_loai = []
    for loai in LOAI_HIEN:
        msk = (C[3].loai == loai).to_numpy()
        if msk.any():
            theo_loai.append(dict(loai=loai, so_lan_hien=int(msk.sum()), NDCG5_LightGBM=lgb_c[msk, 0].mean(),
                                  NDCG5_cong_thuc=ndcg5(moc["Công thức cá nhân hóa hiện tại (Rocchio + Beta)"], C[1],
                                                        C[2])[msk, 0].mean()))
    imp = pd.Series(mh.booster_.feature_importance("gain"), index=DT_PHAN_HOI)
    imp = (imp / imp.sum()).sort_values(ascending=False).round(3)

    # ---- quyet dinh dung trong app
    d_cong_thuc = dict(so_sanh)["Công thức cá nhân hóa hiện tại (Rocchio + Beta)"]
    dung = (not a.mo_phong) and so["C"]["phien"] >= TOI_THIEU_PHIEN_C and d_cong_thuc[1] > 0
    mh.booster_.save_model(f_mh, num_iteration=mh.best_iteration_)
    json.dump(dict(dac_trung=DT_PHAN_HOI, sieu_tham_so=tot, so_cay=cay, so_lieu=so, mo_phong=a.mo_phong,
                   dung_trong_app=bool(dung), NDCG5_C=round(float(lgb_c[:, 0].mean()), 4),
                   chenh_so_cong_thuc=[round(x, 4) for x in d_cong_thuc], db=os.path.abspath(a.db)),
              open(f_mh.replace(".txt", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def md(df):
        cot = list(df.columns)
        hang = ["| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)]
        for r in df.itertuples(index=False):
            hang.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(hang)

    dong = tieu_de + [
        f"- Nhật ký: `{a.db}`. Mỗi lần hiển thị (lịch trình / khung gợi ý riêng) là 1 nhóm xếp hạng; nhãn 3 = Thích / "
        "Thêm, 2 = nằm trong lịch đã chốt, 1 = hiện nhưng không phản ứng, 0 = Không thích / Đổi. Đặc trưng tính từ hồ "
        "sơ chỉ gồm phản hồi **trước** lần hiển thị.",
        f"- Chia theo người (mã phiên): `{so}`.",
        f"- Siêu tham số chọn trên B: `{tot}`; số cây (dừng sớm, 3 seed): {cay}.", "",
        "## Lưới trên B", "", md(L), "", "## Kết quả trên C (báo cáo một lần)", "", md(K), "",
        "Chênh NDCG@5 của LightGBM so với từng mốc (bootstrap ghép cặp 2.000 lần, KTC 95%):", ""]
    dong += [f"- {t}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''}" for t, (d, lo, hi) in so_sanh]
    if ban_thuc:
        dong += danh_gia_so_thich_that(a.db, C, cac_mh, moc, j)
    dong += ["", "## Theo loại hiển thị", "", md(pd.DataFrame(theo_loai)) if theo_loai else "(không có)", "",
             "## Độ quan trọng đặc trưng (gain)", "", md(imp.rename("gain").reset_index().rename(columns={"index": "dac_trung"})),
             "", f"**Dùng trong app:** {'có' if dung else 'không'} "
             f"(cần dữ liệu thật, ≥ {TOI_THIEU_PHIEN_C} phiên ở C và hơn công thức hiện tại có ý nghĩa)."]
    open(f_md, "w", encoding="utf-8").write("\n".join(dong))
    print(K.to_string(index=False))
    for t, v in so_sanh:
        print(" ", t, [round(x, 4) for x in v])
    print("dung_trong_app:", dung, "| ghi", f_mh, f_md)


if __name__ == "__main__":
    main()

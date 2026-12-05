# -*- coding: utf-8 -*-
"""
HOC "DO HOP NHAU TRONG NGAY" GIUA CAC DIA DIEM tu du lieu that (614 ngay tour + 451 ngay YFCC cua du khach).

s(a, b) = NPMI duong (normalized pointwise mutual information, cat ve [0, 1]) cua viec a va b XUAT HIEN CUNG MOT NGAY,
CO RUT ve gia tri tien nghiem (prior) theo luong bang chung:
    s = (c_ab * npmi + K * prior * exp(-E)) / (c_ab + K),   E = c_a * c_b / N (so lan cung ngay KY VONG neu doc lap)
- prior = trung vi NPMI cua cac cap cung ngay >= 2 lan (hoc tu du lieu);
- chua tung cung ngay (c_ab = 0): neu E nho (it du lieu ve a hoac b) thi "chua thay" la bang chung YEU -> s ~ prior;
  neu E lon ma van chua tung cung ngay -> s ~ 0 (xac suat Poisson khong gap = exp(-E)). Diem con (Chua Cau, The Mieu...) gop vao
diem cha (ung_dung/dieu_chinh_dia_diem.csv). Bo lap lich dung s de PHAT viec noi 2 diem it khi di cung ngay.

CHIA 3 PHAN chong ro ri (ca cac ngay cua 1 tour vao cung 1 phan): A (hoc) / B (chon tham so) / C (chi bao cao 1 lan),
can theo SO NGAY 60 / 20 / 20 (1 nhom tour chiem 184/614 ngay -> chia theo so tour se lech), seed 42.
  s_A : hoc tu tour A + toan bo YFCC     -> chon tham so, do tren ngay tour B (danh_gia_thuc_te.py --tap B)
  s_AB: hoc tu tour A + B + toan bo YFCC -> do 1 LAN tren ngay tour C (danh_gia_thuc_te.py --tap C)
  s   : hoc tu TAT CA                    -> dung trong ung dung
Ket qua: models/cung_ngay.npz (s, s_A, s_AB, tour_B, tour_C = trail_id thuoc B / C,
  km_<vung> / km_A_<vung> = PHAN VI 90 km giua cac diem lien tiep trong 1 ngay tour (x 1,3 duong vong) -> tran km mem/ngay)

CHAY (tu thu muc tripbuilder):  ..\\massive_steps\\.venv\\Scripts\\python.exe train\\huong1_hanh_vi\\hoc_cung_ngay.py
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
K_CO_RUT = float(os.environ.get("K_CO_RUT", 2.0))       # chon tren B (ung_dung/toi_uu_cung_ngay.py)
PHAN_VI_KM = float(os.environ.get("PHAN_VI_KM", 80))     # tran km / ngay = phan vi nay cua ngay tour 1 vung (chon tren B)


def ma_tran(ngay, n):
    """ngay: list cac tap dia diem (moi tap 1 ngay) -> ma tran s (n x n)."""
    N = len(ngay)
    c = np.zeros(n)
    cc = np.zeros((n, n))
    for s in ngay:
        s = sorted(s)
        for a in s:
            c[a] += 1
        for i, a in enumerate(s):
            for b in s[i + 1:]:
                cc[a, b] += 1
                cc[b, a] += 1
    with np.errstate(divide="ignore", invalid="ignore"):
        p_ab, p_a = cc / N, c / N
        npmi = np.log(p_ab / np.outer(p_a, p_a)) / -np.log(p_ab)
    npmi = np.clip(np.nan_to_num(np.where(cc > 0, npmi, 0.0)), 0.0, 1.0)
    iu = np.triu_indices(n, 1)
    prior = float(np.median(npmi[iu][cc[iu] >= 2])) if (cc[iu] >= 2).any() else 0.0
    E = np.outer(c, c) / N
    s = (cc * npmi + K_CO_RUT * prior * np.exp(-E)) / (cc + K_CO_RUT)
    np.fill_diagonal(s, 1.0)
    return s, prior


def main():
    dd = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_ba_vung.csv"), encoding="utf-8", dtype=str)
    n = len(dd)
    vt = {t: i for i, t in enumerate(dd.ten)}
    dc = pd.read_csv(os.path.join(HERE, "ung_dung", "dieu_chinh_dia_diem.csv"), encoding="utf-8").fillna("")
    cha = {vt[r.ten]: vt[r.cha] for r in dc.itertuples() if r.cha and r.ten in vt and r.cha in vt}
    lg = pd.read_csv(os.path.join(B, "ba_vung-luot-ghe.csv"), encoding="utf-8-sig")
    ht = pd.read_csv(os.path.join(B, "ba_vung-hanh-trinh.csv"), encoding="utf-8-sig")
    t = lg.merge(ht, on="trail_id")
    t["goc"] = t.clus.map(lambda c: cha.get(c, c))
    ngay = {tid: set(g.goc) for tid, g in t.groupby("trail_id")}
    so_ngay = ht[ht.nguon == "tour"].groupby("nhom").size()
    tour = list(so_ngay.index)
    np.random.default_rng(42).shuffle(tour)
    tour.sort(key=lambda x: -so_ngay[x])                  # nhom lon truoc (sort on dinh: cung co tron ngau nhien)
    muc_tieu = {"A": 0.6 * so_ngay.sum(), "B": 0.2 * so_ngay.sum(), "C": 0.2 * so_ngay.sum()}
    phan = {"A": [], "B": [], "C": []}
    co = {"A": 0, "B": 0, "C": 0}
    for t_ in tour:                                       # vao phan dang THIEU nhieu nhat (theo ty le)
        p_ = max(phan, key=lambda x: (muc_tieu[x] - co[x]) / muc_tieu[x])
        phan[p_].append(t_)
        co[p_] += so_ngay[t_]
    trail_B = sorted(ht[ht.nhom.isin(phan["B"])].trail_id)
    trail_C = sorted(ht[ht.nhom.isin(phan["C"])].trail_id)
    tour_B = phan["B"]
    s_all, prior = ma_tran(list(ngay.values()), n)
    s_A, _ = ma_tran([v for k, v in ngay.items() if k not in set(trail_B) | set(trail_C)], n)
    s_AB, _ = ma_tran([v for k, v in ngay.items() if k not in set(trail_C)], n)
    print("chia (so tour / so ngay):", {p_: (len(phan[p_]), co[p_]) for p_ in phan})
    print(f"prior (trung vi NPMI cap cung ngay >= 2 lan) = {prior:.3f}")
    # TRAN KM / NGAY hoc tu ngay tour: phan vi PHAN_VI_KM cua km giua cac diem lien tiep (theo gio ghe), tinh bang KM DUONG
    # BO THAT (lap_lich_vn.km_duong, OSRM) - CUNG thuoc do voi bo lap lich (truoc: chim bay x 1,3 -> lech khi bo lap lich
    # chuyen sang OSRM)
    sys.path.insert(0, os.path.join(HERE, "ung_dung"))
    from lap_lich_vn import km_duong
    la_, lo_ = dd.lat.astype(float).to_numpy(), dd.lon.astype(float).to_numpy()

    def km_ngay(g):
        c = g.sort_values("t_dau").clus.to_numpy()
        return float(sum(np.ravel(km_duong(la_[a], lo_[a], np.array([la_[b]]), np.array([lo_[b]])))[0]
                         for a, b in zip(c[:-1], c[1:])))
    km = {}
    tt = t[t.nguon == "tour"]
    for v in sorted(tt.vung.unique()):
        for ten, sub in (("km", tt), ("km_A", tt[~tt.trail_id.isin(set(trail_B) | set(trail_C))]),
                         ("km_AB", tt[~tt.trail_id.isin(set(trail_C))])):
            # chi ngay MOT VUNG (bo ngay chuyen vung Da Nang -> Hue: co ca diem 2 vung, km lon)
            x = [km_ngay(g) for _, g in sub[sub.vung == v].groupby("trail_id")
                 if (dd.vung.to_numpy()[g.clus.to_numpy()] == v).all()]
            km[f"{ten}_{v}"] = np.float64(np.percentile(x, PHAN_VI_KM))
    print(f"tran km / ngay (P{PHAN_VI_KM:g}):", {k: round(float(v), 1) for k, v in km.items()})
    np.savez_compressed(os.environ.get("RA_CUNG_NGAY", os.path.join(HERE, "models", "cung_ngay.npz")), s=s_all, s_A=s_A, s_AB=s_AB,
                        tour_B=np.array(trail_B), tour_C=np.array(trail_C), **km)
    print(f"{len(ngay)} ngay ({(ht.nguon == 'tour').sum()} tour, {(ht.nguon == 'yfcc').sum()} YFCC); "
          f"tap B: {len(tour_B)} tour / {len(trail_B)} ngay")
    a = vt["Phố cổ Hội An"]
    print("  pho co voi:", ", ".join(f"{t} {s_all[a, vt[t]]:.2f}" for t in
                                     ("Sông Thu Bồn", "Thánh địa Mỹ Sơn", "Rừng Dừa Bảy Mẫu", "Công viên Hội An")))
    for ten in ("Bán đảo Sơn Trà", "Phố cổ Hội An", "Đèo Hải Vân", "Đại Nội – Kinh thành Huế"):
        a = vt[ten]
        top = np.argsort(-s_all[a])[1:6]
        print(f"  {ten}: " + ", ".join(f"{dd.ten[b]} {s_all[a, b]:.2f}" for b in top))


if __name__ == "__main__":
    main()

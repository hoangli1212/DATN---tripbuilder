import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
SO SANH CACH LAP LICH: THAM LAM TUNG NGAY (lap_lich_vn) vs CA CHUYEN MOT LAN (lap_ca_chuyen.py, khoi tao rong hoac tu
ban tham lam) tren ngay tour TAP C (moi thu hoc tu A+B) - 36 yeu cau 1 vung (Da Nang - Hoi An 2/3/4 ngay, Hue 1/2/3
ngay x 3 kieu so thich x thang 6, 10). Dieu kien chung: 1 khach san / vung (tat doi khu o), taxi, khong ngay den / ve.
Chi so giong danh_gia_thuc_te.py (+ tong thuong cung thang do, thoi gian chay). Ket qua: results/so_sanh_ca_chuyen_*.csv
-> thong_ke_danh_gia.py de co khoang tin cay ghep cap.

CHAY (tu thu muc tripbuilder\\ung_dung):  ..\\..\\massive_steps\\.venv\\Scripts\\python.exe so_sanh_ca_chuyen.py
"""
import os
import time

import numpy as np
import pandas as pd

import lap_lich_vn as L
from danh_gia_thuc_te import SO_THICH, buoi_toi
from lap_ca_chuyen import lap_ca_chuyen
from thu_vien_km import km_chuoi

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
GOC = os.path.dirname(HERE)
B = os.path.join(GOC, "du_lieu_train", "ba_vung")
YEU_CAU = [("da_nang_hoi_an", 2), ("da_nang_hoi_an", 3), ("da_nang_hoi_an", 4), ("hue", 1), ("hue", 2), ("hue", 3)]


def main():
    b = L.BoLapLichVN()
    b.dat_cung_ngay("AB")
    L.KHU_O = {}                                          # 1 khach san / vung cho ca 2 cach
    z = np.load(os.path.join(GOC, "models", "cung_ngay.npz"))
    tc = set(z["tour_C"].tolist())
    lg = pd.read_csv(os.path.join(B, "ba_vung-luot-ghe.csv"), encoding="utf-8-sig").merge(
        pd.read_csv(os.path.join(B, "ba_vung-hanh-trinh.csv"), encoding="utf-8-sig"), on="trail_id")
    lg = lg[lg.nguon == "tour"]
    gop = lambda k: b.cha.get(k, k)
    lg = lg.assign(goc=lg.clus.map(gop))
    t_C, t_AB = lg[lg.trail_id.isin(tc)], lg[~lg.trail_id.isin(tc)]
    ngay_tour = {v: [set(g.goc) for _, g in t_C[t_C.vung == v].groupby("trail_id")] for v in ("da_nang_hoi_an", "hue")}
    phai_di = {v: list(t_AB[t_AB.vung == v].groupby("goc").trail_id.nunique().sort_values(ascending=False).index[:8])
               for v in ngay_tour}
    TOI = buoi_toi()
    rows = []
    for (vung, ng), (ten_st, st), thang in [(y, s_, t_) for y in YEU_CAU for s_ in SO_THICH.items() for t_ in (6, 10)]:
        yc = L.YeuCauVN(vung=vung, so_ngay=ng, so_dem=ng - 1, so_nguoi=2, ngan_sach=4e6 * ng, thang=thang,
                        so_thich={n: st.get(n, 1) for n in L.NHOM}, toi_da_diem=4)
        t0 = time.time()
        g = L.lap_tuyen(b, yc, [vung])
        t_g = time.time() - t0
        kt = [[x["ma"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"] for n in g["ngay"]]
        kq_r = lap_ca_chuyen(b, yc)
        kq_w = lap_ca_chuyen(b, yc, khoi_tao=kt)
        th = kq_r["th"]
        for ten, ngay, tong, giay in (("Tham lam tung ngay", kt, g["tong"], t_g),
                                      ("Ca chuyen (khoi tao rong)", [[x["ma"] for x in n["lich"]] for n in kq_r["ngay"]],
                                       kq_r.get("tong", np.nan), kq_r.get("giay", np.nan)),
                                      ("Ca chuyen (khoi tao tham lam)", [[x["ma"] for x in n["lich"]] for n in kq_w["ngay"]],
                                       kq_w.get("tong", np.nan), kq_w.get("giay", np.nan) + t_g)):
            if not ngay:                                    # khong tim duoc loi giai -> tinh nhu lich rong
                ngay = [[] for _ in range(ng)]
            ma = {k for n in ngay for k in n}
            can = phai_di[vung][:min(8, 2 * ng)]
            jac = [max(len({gop(k) for k in n} & r) / len({gop(k) for k in n} | r) for r in ngay_tour[vung])
                   for n in ngay if n]
            km_gd = [km_chuoi([(b.dd[k]["lat"], b.dd[k]["lon"]) for k in n], L.DUONG_VONG) for n in ngay if n]
            so_d = [len(n) for n in ngay]
            rows.append(dict(cau_hinh=ten, tuyen=vung, so_ngay=ng, so_thich=ten_st, thang=thang,
                             giong_tour=float(np.mean(jac)) if jac else 0.0,
                             phu_phai_di=float(np.mean([k in ma for k in can])),
                             diem_ngay=sum(so_d) / ng, km_giua_diem=float(np.mean(km_gd)) if km_gd else 0.0,
                             ngay_it_diem=np.mean([x <= 1 for x in so_d]),
                             ty_le_chi=tong / yc.ngan_sach, tong_thuong=float(sum(th.get(k, 0) for k in ma)),
                             giay=giay, dung_buoi_toi=np.nan))
        print(vung, ng, ten_st, thang, "| thuong:", " / ".join(f"{r['tong_thuong']:.2f}" for r in rows[-3:]), flush=True)
    df = pd.DataFrame(rows)
    for ten, d in df.groupby("cau_hinh", sort=False):
        d.to_csv(os.path.join(GOC, "results", f"so_sanh_ca_chuyen_{ten.split()[0].lower()}_{len(ten)}.csv"),
                 index=False, encoding="utf-8-sig")
    print(df.groupby("cau_hinh", sort=False)[["giong_tour", "phu_phai_di", "diem_ngay", "km_giua_diem", "ngay_it_diem",
                                              "ty_le_chi", "tong_thuong", "giay"]].mean().round(3).T.to_string())


if __name__ == "__main__":
    main()

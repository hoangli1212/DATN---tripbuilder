import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
DANH GIA GOI Y THEO HANH VI BANG NGUOI DUNG MO PHONG (chua co nguoi dung that - ket qua chi mang tinh mo phong).

Nguoi dung mo phong co SO THICH AN, KHONG dung khong gian nhung (tranh danh gia vong tron):
    U_k = w_nhom[nhom_k] + w_the[the_k] + nhieu_k,   w ~ N(0, 1), nhieu ~ N(0, 0,5)
-> phan vi pct_k trong vung. Moi vong: app lap lich (so thich KHAI BAO trung lap - truong hop nguoi dung khong noi gi);
nguoi dung bam THICH diem co pct >= 0,7 va KHONG THICH diem co pct <= 0,3 (diem bi che -> tranh, nhu app).
Cach so sanh: chi tranh diem bi che (app hien tai) | ho so nhom | ho so nhung | ca hai (ca_nhan_hoa.HoSo).
Chi so (vong 1, 2): pct trung binh cac diem trong lich; ty le diem HOP GU (pct >= 0,7) va TRAI GU (pct <= 0,3) - tinh
tren diem MOI (chua duoc danh gia) = kha nang KHAI QUAT, va tren moi diem.

CHAY: python mo_phong_ca_nhan_hoa.py --nguoi 1,20 --cach ca_hai --gamma 2 --delta 1 --ra kq.csv
"""
import argparse
import os

import numpy as np
import pandas as pd

import lap_lich_vn as L
from ca_nhan_hoa import HoSo

YEU_CAU = [("da_nang_hoi_an", 3), ("hue", 2)]


def nguoi_mo_phong(b, seed, vung):
    rng = np.random.default_rng(seed)
    w_nhom = dict(zip(L.NHOM, rng.normal(0, 1, len(L.NHOM))))
    w_the = {"bien": rng.normal(0, 1), "nui": rng.normal(0, 1), None: 0.0}
    ds = [k for k in b.dia_diem_vung(vung) if k not in b.cha and k not in b.chi_di_qua]
    u = np.array([w_nhom[b.dd[k]["nhom"]] + w_the[b.the_cua(k)] + rng.normal(0, 0.5) for k in ds])
    pct = (np.argsort(np.argsort(u)) + 0.5) / len(u)
    return dict(zip(ds, pct))


def chay(b, seed, cach, gamma, delta, so_vong=3, tran=None):
    vung, ng = YEU_CAU[seed % len(YEU_CAU)]
    pct = nguoi_mo_phong(b, seed, vung)
    hs = HoSo(b)
    tranh, da_danh_gia, rows = [], set(), []
    for vong in range(so_vong):
        ca_nhan = hs.he_so(gamma, delta, tran) if cach != "chi_tranh" else {}
        yc = L.YeuCauVN(vung=vung, so_ngay=ng, so_dem=ng - 1, so_nguoi=2, ngan_sach=4e6 * ng, thang=6,
                        so_thich={n: 1 for n in L.NHOM}, toi_da_diem=4, tranh=list(tranh), ca_nhan=ca_nhan,
                        solver_ms=800)
        kq = L.lap_tuyen(b, yc, [vung])
        ds = [x["ma"] for n in kq.get("ngay", []) for x in n["lich"] if x.get("loai_nut") == "dia_danh"]
        moi = [k for k in ds if k not in da_danh_gia]
        p = [pct.get(k, 0.5) for k in ds]
        pm = [pct.get(k, 0.5) for k in moi]
        rows.append(dict(nguoi=seed, cach=cach, vong=vong, vung=vung, so_diem=len(ds), so_moi=len(moi),
                         pct_tb=np.mean(p) if p else np.nan, hop_gu=np.mean([x >= 0.7 for x in p]) if p else np.nan,
                         trai_gu=np.mean([x <= 0.3 for x in p]) if p else np.nan,
                         pct_moi=np.mean(pm) if pm else np.nan, hop_gu_moi=np.mean([x >= 0.7 for x in pm]) if pm else np.nan,
                         trai_gu_moi=np.mean([x <= 0.3 for x in pm]) if pm else np.nan))
        for k in ds:                                         # phan hoi cua nguoi dung mo phong
            if k in da_danh_gia:
                continue
            da_danh_gia.add(k)
            if pct.get(k, 0.5) >= 0.7:
                hs.cap_nhat("giu", k)
            elif pct.get(k, 0.5) <= 0.3:
                hs.cap_nhat("bo", k)
                tranh.append(k)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nguoi", default="1,20")
    ap.add_argument("--cach", default="ca_hai", choices=["chi_tranh", "nhom", "nhung", "ca_hai"])
    ap.add_argument("--gamma", type=float, default=2.0)
    ap.add_argument("--delta", type=float, default=1.0)
    ap.add_argument("--tran", type=float, default=None)
    ap.add_argument("--nhan", default="")
    ap.add_argument("--ra", required=True)
    a = ap.parse_args()
    g, d = {"chi_tranh": (0, 0), "nhom": (0, a.delta), "nhung": (a.gamma, 0), "ca_hai": (a.gamma, a.delta)}[a.cach]
    bat_dau, so = (int(x) for x in a.nguoi.split(","))
    b = L.BoLapLichVN()
    rows = []
    for s in range(bat_dau, bat_dau + so):
        rows += chay(b, s, a.cach, g, d, tran=a.tran)
        print(s, flush=True)
    df = pd.DataFrame(rows).assign(cau_hinh=a.nhan or f"{a.cach}_g{g}_d{d}_t{a.tran}")
    df.to_csv(a.ra, index=False, encoding="utf-8-sig")
    print(df.groupby("vong")[["pct_tb", "hop_gu", "trai_gu", "pct_moi", "hop_gu_moi", "trai_gu_moi"]].mean().round(3))


if __name__ == "__main__":
    main()

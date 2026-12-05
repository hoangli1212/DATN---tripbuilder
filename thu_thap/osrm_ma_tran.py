# -*- coding: utf-8 -*-
"""
MA TRAN DUONG BO THAT (OSRM, du lieu OpenStreetMap) cho moi toa do co dinh cua bo lap lich VN:
dia diem (dia_diem_ba_vung), khach san trung tam vung (chi_phi_vn.csv), san bay / ga (DIEM_DEN_VE), quan an (quan_an_vn.csv).
Thay cho 'duong chim bay x 1,3' (DUONG_VONG dat tay).

Nguon: may chu OSRM cong khai router.project-osrm.org (ho so 'driving', ban do OSM) - dich vu 'table'
(annotations=distance,duration), chia khoi 50 x 50 toa do, nghi 1,5 s giua cac lan goi (dung muc su dung nhe theo chinh
sach may chu demo). Diem bi 'bat' vao duong qua xa (> 1 km, vd dao Cu Lao Cham) hoac khong co tuyen -> danh dau, bo lap
lich dung lai duong chim bay x he so.
Ra: ung_dung/du_lieu_osrm.npz  (lat, lon, ten, km, phut_osrm, bat_m, ngay_lay)
CHAY: python osrm_ma_tran.py
"""
import datetime as dt
import os
import sys
import time

import numpy as np
import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
URL = "https://router.project-osrm.org/table/v1/driving/"
KHOI = 50


def diem_co_dinh():
    import lap_lich_vn as L
    b = L.BoLapLichVN()
    ds = [(d["ten"], float(d["lat"]), float(d["lon"])) for d in b.dd]
    for v, c in b.cp.iterrows():
        ds.append((f"Khách sạn ({c['khu_khach_san']})", float(c["khach_san_lat"]), float(c["khach_san_lon"])))
    for ten, lat, lon, *_ in L.DIEM_DEN_VE.values():
        ds.append((ten, lat, lon))
    q = pd.read_csv(os.path.join(GOC, "ung_dung", "quan_an_vn.csv"))
    ds += [(f"Quán {r.ten}", float(r.lat), float(r.lon)) for r in q.itertuples()]
    vu, ra = set(), []
    for t, la, lo in ds:                                          # bo trung toa do
        k = (round(la, 5), round(lo, 5))
        if k not in vu:
            vu.add(k)
            ra.append((t, la, lo))
    return ra


def goi(toa, nguon, dich):
    s = ";".join(f"{lo:.6f},{la:.6f}" for la, lo in toa)
    p = dict(annotations="distance,duration", sources=";".join(map(str, nguon)),
             destinations=";".join(map(str, dich)))
    for lan in range(4):
        try:
            r = requests.get(URL + s, params=p, timeout=60)
            if r.status_code == 200 and r.json().get("code") == "Ok":
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(5 * (lan + 1))
    raise RuntimeError("OSRM loi")


def main():
    ds = diem_co_dinh()
    n = len(ds)
    lat = np.array([x[1] for x in ds])
    lon = np.array([x[2] for x in ds])
    km = np.full((n, n), np.nan)
    phut = np.full((n, n), np.nan)
    bat = np.zeros(n)
    khoi = [list(range(i, min(i + KHOI, n))) for i in range(0, n, KHOI)]
    for a in khoi:
        for c in khoi:
            idx = a + [j for j in c if j not in a]
            toa = [(lat[i], lon[i]) for i in idx]
            j = goi(toa, range(len(a)), [idx.index(x) for x in c])
            d, t = np.array(j["distances"], dtype=float), np.array(j["durations"], dtype=float)
            km[np.ix_(a, c)] = d / 1000.0
            phut[np.ix_(a, c)] = t / 60.0
            for i, w in zip(a, j["sources"]):
                bat[i] = w.get("distance", 0.0)
            print(f"khoi {a[0]}-{c[0]} xong", flush=True)
            time.sleep(1.5)
    np.fill_diagonal(km, 0.0)
    np.fill_diagonal(phut, 0.0)
    ra = os.path.join(GOC, "ung_dung", "du_lieu_osrm.npz")
    np.savez(ra, lat=lat, lon=lon, ten=np.array([x[0] for x in ds]), km=km, phut_osrm=phut, bat_m=bat,
             ngay_lay=np.array(dt.date.today().isoformat()))
    print(n, "diem ->", ra, "| bat > 1 km:", [ds[i][0] for i in np.where(bat > 1000)[0]])


if __name__ == "__main__":
    main()

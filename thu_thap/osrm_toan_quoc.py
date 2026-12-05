# -*- coding: utf-8 -*-
"""
MA TRAN DUONG BO THAT (OSRM) GIUA CAC DIA DIEM TRONG TUNG VUNG cua bo du lieu toan quoc.

Nguon: may chu OSRM cong khai router.project-osrm.org (ho so 'driving', ban do OpenStreetMap), dich vu 'table'
(annotations=distance,duration), khoi 50 x 50 toa do, nghi 1,5 s giua cac lan goi (muc su dung nhe theo chinh sach
may chu demo) - cung cach voi osrm_ma_tran.py cua 3 vung. Moi vung mot ma tran (dia diem + tam vung). Diem bi 'bat'
vao duong > 1 km (dao, giua vinh) -> bat_m ghi lai, nguoi dung du lieu tu quyet dinh (vd dung duong chim bay x he so).
Ra: data_vn/toan_quoc/osrm/<ma_vung>.npz  (ma_dd [-1 = tam vung], lat, lon, km, phut, bat_m, ngay_lay)
CHAY (tu thu muc tripbuilder):  python thu_thap/osrm_toan_quoc.py   (bo qua vung da co)
"""
import datetime as dt
import os
import time

import numpy as np
import pandas as pd

from osrm_ma_tran import KHOI, goi

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")


def ma_tran(lat, lon):
    n = len(lat)
    km, phut, bat = np.full((n, n), np.nan), np.full((n, n), np.nan), np.zeros(n)
    khoi = [list(range(i, min(i + KHOI, n))) for i in range(0, n, KHOI)]
    for a in khoi:
        for c in khoi:
            idx = a + [j for j in c if j not in a]
            if len(idx) < 2:                              # khoi 1 diem voi chinh no (n % 50 == 1): OSRM tu choi bang 1x1
                continue                                  # -> o duong cheo, gan 0 o duoi
            for lan in range(5):                          # may chu demo gioi han khi goi lien tiep -> nghi lau, thu lai
                try:
                    j = goi([(lat[i], lon[i]) for i in idx], range(len(a)), [idx.index(x) for x in c])
                    break
                except RuntimeError:
                    print(f"   OSRM loi khoi {a[0]}-{c[0]}, nghi 60 s (lan {lan + 1})", flush=True)
                    time.sleep(60)
            else:
                raise RuntimeError("OSRM loi sau 5 lan thu lai")
            km[np.ix_(a, c)] = np.array(j["distances"], dtype=float) / 1000.0
            phut[np.ix_(a, c)] = np.array(j["durations"], dtype=float) / 60.0
            for i, w in zip(a, j["sources"]):
                bat[i] = w.get("distance", 0.0)
            time.sleep(1.5)
    np.fill_diagonal(km, 0.0)
    np.fill_diagonal(phut, 0.0)
    return km, phut, bat


def main():
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig")
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    os.makedirs(os.path.join(TQ, "osrm"), exist_ok=True)
    for v in vg.itertuples():
        f = os.path.join(TQ, "osrm", f"{v.ma_vung}.npz")
        if os.path.exists(f):
            continue
        g = dd[dd.vung == v.ten_vung]
        ma = np.r_[g.ma_dd.to_numpy(), -1]
        lat, lon = np.r_[g.latitude.to_numpy(), v.lat], np.r_[g.longitude.to_numpy(), v.lon]
        km, phut, bat = ma_tran(lat, lon)
        np.savez(f, ma_dd=ma, lat=lat, lon=lon, km=km, phut=phut, bat_m=bat, ngay_lay=np.array(dt.date.today().isoformat()))
        print(f"{v.ten_vung}: {len(ma)} diem, thieu tuyen {int(np.isnan(km).sum())} o, bat > 1 km {int((bat > 1000).sum())}",
              flush=True)


if __name__ == "__main__":
    main()

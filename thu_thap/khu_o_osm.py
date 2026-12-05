# -*- coding: utf-8 -*-
"""
KHU O (vi tri khach san mac dinh) cho cac vung chua co du lieu chi phi rieng (ung_dung/chi_phi_vung_them.csv): truoc la
TAM VUNG (trung vi toa do diem tour) -> co vung tam roi vao ruong / nui, chang dau va cuoi ngay sai.

Nguon: OpenStreetMap qua Overpass (tourism = hotel | guest_house | hostel | motel | apartment) trong khung cac diem app.
Chon 1 cho o lam tam khu o, diem = so cho o trong 1 km (khu co nhieu khach san) + 2 x tong log(1 + luot tour) cua diem
app trong 3 km (gan cac diem hay di). Khong dat gia: gia phong van theo chi_phi_vung_them.csv.
Ra: ung_dung/khu_o_osm.csv (vung, lat, lon, so_cho_o_1km, so_diem_3km, ten_gan, osm) - tao_dia_diem_toan_quoc_app.py
doc file nay khi tao chi_phi_vung_them.csv.
CHAY (tu thu muc tripbuilder):  python thu_thap/khu_o_osm.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quan_an_osm import goi  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_khu_o_osm_cache.json")
BAN_KINH_KM = 10.0


def km_ma_tran(la1, lo1, la2, lo2):
    a1, b1, a2, b2 = map(np.radians, (la1, lo1, la2, lo2))
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((a1[:, None] - a2) / 2) ** 2 +
                                        np.cos(a1[:, None]) * np.cos(a2) * np.sin((b1[:, None] - b2) / 2) ** 2))


def main():
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")
    vung = pd.read_csv(os.path.join(UD, "chi_phi_vung_them.csv"), encoding="utf-8").vung.tolist()
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    rows = []
    for v in vung:
        g = app[app.vung == v]
        if g.empty:
            continue
        la0, la1, lo0, lo1 = g.lat.min() - 0.02, g.lat.max() + 0.02, g.lon.min() - 0.02, g.lon.max() + 0.02
        q = (f'[out:json][timeout:120];nwr["tourism"~"^(hotel|guest_house|hostel|motel|apartment)$"]'
             f'({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f});out center tags;')
        els = goi(q, cache)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        ks = [(e.get("lat", e.get("center", {}).get("lat")), e.get("lon", e.get("center", {}).get("lon")),
               e.get("tags", {}).get("name", ""), f"{e['type']}/{e['id']}") for e in (els or [])]
        ks = [k for k in ks if k[0] is not None]
        if len(ks) < 3:
            print(f"{v}: chi {len(ks)} cho o tren OSM -> giu tam vung")
            continue
        la, lo = np.array([k[0] for k in ks]), np.array([k[1] for k in ks])
        mat_do = (km_ma_tran(la, lo, la, lo) <= 1.0).sum(1)
        # CHI XET cho o trong BAN_KINH_KM quanh tam 5 diem nhieu tour nhat cua vung (khung bao rong co the trum thanh pho
        # khac: My Tho - Ben Tre tung chon nha khach o TP.HCM cach 57 km vi mat do khach san cao)
        top = g.sort_values("so_tour", ascending=False).head(5)
        tam = (float(top.lat.median()), float(top.lon.median()))
        trong = km_ma_tran(la, lo, np.array([tam[0]]), np.array([tam[1]]))[:, 0] <= BAN_KINH_KM
        if trong.sum() < 3:
            print(f"{v}: < 3 cho o trong {BAN_KINH_KM:.0f} km quanh cac diem chinh -> giu tam vung")
            continue
        kp = km_ma_tran(la, lo, g.lat.to_numpy(float), g.lon.to_numpy(float))
        gan = ((kp <= 3.0) * np.log1p(g.so_tour.fillna(0).to_numpy(float))).sum(1)
        i = int(np.argmax(np.where(trong, mat_do + 2 * gan, -np.inf)))
        rows.append(dict(vung=v, lat=float(la[i]), lon=float(lo[i]), so_cho_o_1km=int(mat_do[i]),
                         so_diem_3km=int((kp[i] <= 3.0).sum()), ten_gan=ks[i][2], osm=ks[i][3]))
        print(f"{v}: {len(ks)} cho o; chon gan '{ks[i][2]}' ({mat_do[i]} cho o / 1 km, {rows[-1]['so_diem_3km']} diem / 3 km)",
              flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(UD, "khu_o_osm.csv"), index=False, encoding="utf-8")


if __name__ == "__main__":
    main()

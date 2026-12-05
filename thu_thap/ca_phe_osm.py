# -*- coding: utf-8 -*-
"""
QUAN CA PHE TU OPENSTREETMAP (03/12/2026) - DU PHONG cho goi y "ca phe gan day" khi vung / diem khong co quan ca phe noi
tieng (ung_dung/ca_phe_vn.csv, co nguon bao / cong du lich).

Nguon: Overpass API (OSM, ODbL), amenity = cafe co ten, trong khung bao cac diem app cua vung (ca 33 vung, ca diem them
tinh); chi giu quan cach mot diem tham quan <= 1,5 km. Gio: chi khi opening_hours la 1 khung don gian; gia: OSM khong co.
App ghi ro "OpenStreetMap, chua ra soat".
Ra: ung_dung/ca_phe_osm.csv (cung cot voi ca_phe_vn.csv + osm)
CHAY (tu thu muc tripbuilder):  python thu_thap/ca_phe_osm.py
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quan_an_osm import gio  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_ca_phe_osm_cache.json")
MAY = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
KM = 1.5


def goi(q, cache):
    if q in cache:
        return cache[q]
    for lan in range(8):
        try:
            req = urllib.request.Request(MAY[lan % 2], data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "tripbuilder-research/1.0"})
            cache[q] = json.loads(urllib.request.urlopen(req, timeout=180).read())["elements"]
            time.sleep(3)
            return cache[q]
        except Exception as e:  # noqa: BLE001
            print("   Overpass loi lan", lan + 1, repr(e)[:60], flush=True)
            time.sleep(20)
    return None


def main():
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")[["vung", "lat", "lon"]]
    tinh = os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_them_tinh.csv")
    if os.path.exists(tinh):
        app = pd.concat([app, pd.read_csv(tinh, encoding="utf-8")[["vung", "lat", "lon"]]], ignore_index=True)
    cp = pd.concat([pd.read_csv(os.path.join(UD, f), encoding="utf-8") for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")])
    ten_vung = dict(zip(cp.vung, cp.ten_vung))
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    rows = []
    for v, g in app.groupby("vung"):
        la0, la1, lo0, lo1 = g.lat.min() - 0.015, g.lat.max() + 0.015, g.lon.min() - 0.015, g.lon.max() + 0.015
        q = (f'[out:json][timeout:150];nwr["amenity"="cafe"]["name"]({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f});'
             'out center tags;')
        els = goi(q, cache)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        if els is None:
            print(v, "BO QUA (Overpass loi)", flush=True)
            continue
        pla, plo = np.radians(g.lat.to_numpy(float)), np.radians(g.lon.to_numpy(float))
        n0 = len(rows)
        for e in els:
            t = e.get("tags", {})
            la, lo = e.get("lat", e.get("center", {}).get("lat")), e.get("lon", e.get("center", {}).get("lon"))
            if la is None:
                continue
            a, b = np.radians(la), np.radians(lo)
            kc = 6371 * 2 * np.arcsin(np.sqrt(np.sin((pla - a) / 2) ** 2 + np.cos(a) * np.cos(pla) * np.sin((plo - b) / 2) ** 2))
            if kc.min() > KM:
                continue
            mo, dong = gio(t.get("opening_hours"))
            rows.append(dict(vung=v, khu=ten_vung.get(v, v), ten=t.get("name:vi") or t["name"], mon="cà phê",
                             dia_chi=" ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street")) if x),
                             lat=la, lon=lo, ghi_nhan="OpenStreetMap", mo=mo, dong=dong, gia_min="", gia_max="",
                             muc_tin_cay="chưa kiểm chứng (OSM)",
                             ghi_chu="Quán từ OpenStreetMap, chưa rà soát – giá chưa rõ",
                             nguon=f"https://www.openstreetmap.org/{e['type']}/{e['id']}"))
        print(f"{v}: {len(rows) - n0} quan ca phe (<= {KM} km quanh diem app; {len(els)} trong khung)", flush=True)
    out = pd.DataFrame(rows).drop_duplicates(["vung", "ten", "lat", "lon"])
    out["ngay_lay"] = dt.date.today().isoformat()
    out.to_csv(os.path.join(UD, "ca_phe_osm.csv"), index=False, encoding="utf-8")
    print("tong:", len(out), "| vung:", out.vung.nunique(), "| co gio:", int((out.mo != "").sum()))


if __name__ == "__main__":
    main()

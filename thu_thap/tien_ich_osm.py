# -*- coding: utf-8 -*-
"""
TIEN ICH THIET YEU TU OPENSTREETMAP (03/12/2026) cho hop "Gan toi": co so y te, nha thuoc, ATM / ngan hang, cay xang, nha
ve sinh cong cong, tram sac xe dien, cong an - trong <= 3 km quanh diem tham quan cua app (33 vung).

Nguon: Overpass API (OSM, ODbL). Gio: chi khi opening_hours la 1 khung don gian (hoac "24/7"); khong co -> "gio chua ro".
Ra: ung_dung/tien_ich_osm.csv (vung, kieu, ten, dia_chi, lat, lon, mo, dong, osm, ngay_lay)
CHAY (tu thu muc tripbuilder):  python thu_thap/tien_ich_osm.py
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
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_tien_ich_osm_cache.json")
MAY = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
KM = 3.0
KIEU = {"hospital": "y_te", "clinic": "y_te", "doctors": "y_te", "pharmacy": "nha_thuoc", "atm": "atm", "bank": "atm",
        "fuel": "xang", "toilets": "ve_sinh", "charging_station": "sac_dien", "police": "cong_an"}


def goi(q, cache):
    if q in cache:
        return cache[q]
    for lan in range(8):
        try:
            req = urllib.request.Request(MAY[lan % 2], data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "tripbuilder-research/1.0"})
            j = json.loads(urllib.request.urlopen(req, timeout=200).read())
            if j.get("remark") and not j.get("elements"):     # het gio / qua tai: HTTP 200 nhung rong -> KHONG luu
                raise RuntimeError(j["remark"][:80])
            cache[q] = j["elements"]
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
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    rows = []
    loc = "|".join(KIEU)
    for v, g in app.groupby("vung"):
        la0, la1, lo0, lo1 = g.lat.min() - 0.03, g.lat.max() + 0.03, g.lon.min() - 0.03, g.lon.max() + 0.03
        q = f'[out:json][timeout:180];nwr["amenity"~"^({loc})$"]({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f});out center tags;'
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
            if la is None or t.get("amenity") not in KIEU:
                continue
            a, b = np.radians(la), np.radians(lo)
            kc = 6371 * 2 * np.arcsin(np.sqrt(np.sin((pla - a) / 2) ** 2 + np.cos(a) * np.cos(pla) * np.sin((plo - b) / 2) ** 2))
            if kc.min() > KM:
                continue
            oh = str(t.get("opening_hours") or "")
            mo, dong = ("00:00", "23:59") if oh.strip() == "24/7" else gio(oh)
            ten = t.get("name:vi") or t.get("name") or t.get("operator") or t.get("brand") or ""
            rows.append(dict(vung=v, kieu=KIEU[t["amenity"]], ten=ten,
                             dia_chi=" ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street")) if x),
                             lat=round(la, 6), lon=round(lo, 6), mo=mo, dong=dong, osm=f"{e['type']}/{e['id']}"))
        print(f"{v}: {len(rows) - n0} tien ich (<= {KM} km quanh diem app)", flush=True)
    out = pd.DataFrame(rows).drop_duplicates(["vung", "kieu", "lat", "lon"])
    out["ngay_lay"] = dt.date.today().isoformat()
    out.to_csv(os.path.join(UD, "tien_ich_osm.csv"), index=False, encoding="utf-8")
    print("tong:", len(out), out.kieu.value_counts().to_dict())


if __name__ == "__main__":
    main()

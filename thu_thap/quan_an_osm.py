# -*- coding: utf-8 -*-
"""
QUAN AN TU OPENSTREETMAP cho 30 vung moi cua app (3 vung cu da co quan_an_vn.csv ra soat tay: Michelin, bao chi).

Nguon: Overpass API (OSM, ODbL), amenity = restaurant | fast_food | food_court co ten, trong khung bao cac diem app cua
vung; chi giu quan cach mot diem tham quan cua app <= 2 km (an giua 2 diem). KHONG dung Overture: gan nhu moi quan an
Overture chi co 1 nguon (Meta) - quy uoc du an khong nhan 1 nguon Meta.
Gio mo cua: chi lay khi opening_hours la 1 khung don gian ap dung moi ngay ("07:00-22:00", "Mo-Su 06:30-21:00");
con lai de trong (app ghi "gio chua ro"). Gia: OSM khong co -> de trong (tien an da tinh theo muc an uong cua vung).
Ra: ung_dung/quan_an_osm.csv (vung, ten, mon, dia_chi, lat, lon, mo, dong, osm, ngay_lay)
CHAY (tu thu muc tripbuilder):  python thu_thap/quan_an_osm.py
"""
import datetime as dt
import json
import os
import re
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_quan_an_osm_cache.json")
VUNG_CU = ("da_nang_hoi_an",)       # 03/12/2026: them Hue (chi 49 % diem co quan ra soat trong 3 km) + vung them tay (khe_sanh); quan OSM chi dung khi khong co quan noi tieng gan
MON = {"vietnamese": "món Việt", "seafood": "hải sản", "noodle": "bún / phở / mì", "coffee_shop": "cà phê",
       "barbecue": "nướng", "chinese": "món Hoa", "korean": "món Hàn", "japanese": "món Nhật", "italian": "món Ý",
       "pizza": "pizza", "indian": "món Ấn", "thai": "món Thái", "vegetarian": "món chay", "burger": "burger",
       "chicken": "gà", "regional": "đặc sản địa phương", "asian": "món Á", "international": "món Âu – Á"}


def goi(q, cache):
    if q in cache:
        return cache[q]
    url = "https://overpass-api.de/api/interpreter"
    data = urllib.parse.urlencode({"data": q}).encode()
    for lan in range(5):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "tripbuilder-do-an/1.0 (luan van)"})
            with urllib.request.urlopen(req, timeout=180) as f:
                kq = json.load(f).get("elements", [])
            cache[q] = kq
            time.sleep(3)
            return kq
        except Exception as e:  # noqa: BLE001 - may chu qua tai -> nghi roi thu lai
            print("  overpass loi:", e, "- nghi", 20 * (lan + 1), "s", flush=True)
            time.sleep(20 * (lan + 1))
    return None


def gio(oh):
    """'07:00-22:00' / 'Mo-Su 06:30-21:00' -> (mo, dong); khac -> ('', '')."""
    m = re.fullmatch(r"\s*(?:Mo-Su\s+)?(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*", str(oh or ""))
    if not m:
        return "", ""
    a, b, c, d = map(int, m.groups())
    return f"{a:02d}:{b:02d}", ("23:59" if (c, d) in ((24, 0), (0, 0)) else f"{c:02d}:{d:02d}")


def main():
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")
    f_tinh = os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_them_tinh.csv")   # diem them tinh (vd vung khe_sanh)
    if os.path.exists(f_tinh):
        app = pd.concat([app, pd.read_csv(f_tinh, encoding="utf-8")[["vung", "ten", "lat", "lon"]]], ignore_index=True)
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    rows = []
    for v, g in app[~app.vung.isin(VUNG_CU)].groupby("vung"):
        la0, la1, lo0, lo1 = g.lat.min() - 0.02, g.lat.max() + 0.02, g.lon.min() - 0.02, g.lon.max() + 0.02
        q = (f'[out:json][timeout:120];nwr["amenity"~"^(restaurant|fast_food|food_court)$"]["name"]'
             f'({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f});out center tags;')
        els = goi(q, cache)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        if els is None:
            print(v, "BO QUA (Overpass loi)")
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
            if kc.min() > 2.0:
                continue
            mo, dong = gio(t.get("opening_hours"))
            mon = "; ".join(dict.fromkeys(MON.get(c.strip(), c.strip()) for c in t.get("cuisine", "").split(";") if c.strip()))
            rows.append(dict(vung=v, ten=t.get("name:vi") or t["name"], mon=mon or {"fast_food": "đồ ăn nhanh"}.get(
                t.get("amenity"), "quán ăn"), dia_chi=" ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street"))
                                                              if x), lat=la, lon=lo, mo=mo, dong=dong,
                             osm=f"{e['type']}/{e['id']}", ngay_lay=dt.date.today().isoformat()))
        print(f"{v}: {len(rows) - n0} quan (trong 2 km quanh diem app; {len(els)} trong khung)", flush=True)
    out = pd.DataFrame(rows).drop_duplicates(["vung", "ten", "lat", "lon"])
    out.to_csv(os.path.join(UD, "quan_an_osm.csv"), index=False, encoding="utf-8")
    print("tong:", len(out), "| co gio mo cua:", int((out.mo != "").sum()))


if __name__ == "__main__":
    main()

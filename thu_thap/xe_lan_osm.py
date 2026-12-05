# -*- coding: utf-8 -*-
"""
THONG TIN XE LAN TU OPENSTREETMAP (04/12/2026) cho diem tham quan cua app (33 vung).

Nguon: Overpass API (OSM, ODbL) - doi tuong co the `wheelchair` (yes / limited / no / designated) va nha ve sinh co
`wheelchair=yes` hoac `toilets:wheelchair=yes`.
Ghep voi diem app (KHONG doan): doi tuong OSM co TEN khop ten diem (bo dau, trung >= 80 % tu ten ngan + 50 % tu ten dai)
hoac nguoc lai) trong <= 300 m; hoac doi tuong la diem tham quan (tourism / historic / amenity=place_of_worship...) cach
<= 60 m. Diem khong khop -> khong co dong (app ghi "chưa có dữ liệu").
Ra: ung_dung/xe_lan_osm.csv (ma_dd, ten, vung, xe_lan, ten_osm, osm, m, ngay_lay)
    ung_dung/ve_sinh_xe_lan.csv (vung, ten, lat, lon, osm, ngay_lay)  - nha ve sinh cho xe lan trong 1 km quanh diem app
CHAY (tu thu muc tripbuilder):  python thu_thap/xe_lan_osm.py
"""
import datetime as dt
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_xe_lan_osm_cache.json")
MAY = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
TEN_M, GAN_M, VS_KM = 300, 30, 1.0
LOAI_DIEM = ("tourism", "historic", "leisure", "building")
TU_CHUNG = {"chua", "den", "nha", "tho", "cho", "ho", "song", "cau", "pho", "bai", "nui", "dao", "thac", "khu", "du", "lich",
            "cong", "vien", "bao", "tang", "di", "tich", "the", "va", "cua", "o", "tai", "quan", "thanh", "co", "le", "lang"}


def bo_dau(s):
    s = str(s or "").lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def khop_ten(a, b):
    """trung >= 80 % so tu cua ten NGAN hon va >= 50 % so tu cua ten DAI hon (bo dau, tinh ca tu chung nhu bao tang / pho
    co): "Phố cổ Hội An" vs "Bảo tàng Hội An" chi trung "hoi an" (2/4 tu ten ngan) -> KHONG khop."""
    x, y = set(bo_dau(a).split()), set(bo_dau(b).split())
    if not x or not y:
        return False
    ngan, dai = sorted((x, y), key=len)
    chung = len(x & y)
    return chung / len(ngan) >= 0.8 and chung / len(dai) >= 0.5


def goi(q, cache):
    if q in cache:
        return cache[q]
    for lan in range(8):
        try:
            req = urllib.request.Request(MAY[lan % 2], data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "tripbuilder-research/1.0"})
            j = json.loads(urllib.request.urlopen(req, timeout=200).read())
            if j.get("remark") and not j.get("elements"):
                raise RuntimeError(j["remark"][:80])
            cache[q] = j["elements"]
            time.sleep(3)
            return cache[q]
        except Exception as e:  # noqa: BLE001
            print("   Overpass loi lan", lan + 1, repr(e)[:60], flush=True)
            time.sleep(20)
    return None


def km(la1, lo1, la2, lo2):
    a, b = np.radians(la1), np.radians(la2)
    x = np.sin((b - a) / 2) ** 2 + np.cos(a) * np.cos(b) * np.sin(np.radians(lo2 - lo1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(x))


def main():
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")[["ma_dd", "ten", "vung", "lat", "lon"]]
    tinh = os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_them_tinh.csv")
    if os.path.exists(tinh):
        app = pd.concat([app, pd.read_csv(tinh, encoding="utf-8")[["ten", "vung", "lat", "lon"]].assign(ma_dd=-1)],
                        ignore_index=True)
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    hang, vs = [], []
    for v, g in app.groupby("vung"):
        la0, la1, lo0, lo1 = g.lat.min() - 0.02, g.lat.max() + 0.02, g.lon.min() - 0.02, g.lon.max() + 0.02
        q = (f'[out:json][timeout:180];(nwr["wheelchair"]({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f});'
             f'nwr["amenity"="toilets"]["toilets:wheelchair"="yes"]({la0:.4f},{lo0:.4f},{la1:.4f},{lo1:.4f}););'
             'out center tags;')
        els = goi(q, cache)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        if els is None:
            print(v, "BO QUA (Overpass loi)", flush=True)
            continue
        ds = []
        for e in els:
            t = e.get("tags", {})
            la, lo = e.get("lat", e.get("center", {}).get("lat")), e.get("lon", e.get("center", {}).get("lon"))
            if la is not None:
                ds.append((float(la), float(lo), t, f"{e['type']}/{e['id']}"))
        n0 = len(hang)
        for r in g.itertuples():
            tot = None
            for la, lo, t, osm in ds:
                xl = t.get("wheelchair")
                if xl not in ("yes", "limited", "no", "designated") or t.get("amenity") == "toilets":
                    continue
                m = float(km(r.lat, r.lon, la, lo)) * 1000
                ten_o = t.get("name:vi") or t.get("name") or ""
                # (04/12/2026) ghep theo TEN; chi doi tuong KHONG ten la di tich / diem tham quan trong GAN_M moi ghep theo
                # vi tri (truoc ghep ca quan ca phe / khach san ten khac: "Hoàng Thành" = "Highlands Coffee")
                ok = (m <= TEN_M and ten_o and khop_ten(r.ten, ten_o)) or \
                    (m <= GAN_M and not ten_o and bool(t.get("historic") or t.get("tourism") in ("attraction", "museum")))
                if ok and (tot is None or m < tot[2]):
                    tot = ({"designated": "yes"}.get(xl, xl), ten_o, m, osm)
            if tot:
                hang.append(dict(ma_dd=int(r.ma_dd), ten=r.ten, vung=v, xe_lan=tot[0], ten_osm=tot[1], osm=tot[3],
                                 m=round(tot[2])))
        for la, lo, t, osm in ds:
            if t.get("amenity") == "toilets" and (t.get("wheelchair") in ("yes", "designated")
                                                   or t.get("toilets:wheelchair") == "yes"):
                if float(np.min(km(la, lo, g.lat.to_numpy(float), g.lon.to_numpy(float)))) <= VS_KM:
                    vs.append(dict(vung=v, ten=t.get("name:vi") or t.get("name") or "", lat=round(la, 6), lon=round(lo, 6),
                                   osm=osm))
        print(f"{v}: {len(hang) - n0} diem co the xe lan / {len(g)}; {len(ds)} doi tuong OSM", flush=True)
    hom = dt.date.today().isoformat()
    pd.DataFrame(hang).assign(ngay_lay=hom).to_csv(os.path.join(UD, "xe_lan_osm.csv"), index=False, encoding="utf-8")
    pd.DataFrame(vs).drop_duplicates(["lat", "lon"]).assign(ngay_lay=hom).to_csv(os.path.join(UD, "ve_sinh_xe_lan.csv"),
                                                                                 index=False, encoding="utf-8")
    h = pd.DataFrame(hang)
    print("tong:", len(h), "diem;", h.xe_lan.value_counts().to_dict() if len(h) else {}, "| ve sinh xe lan:", len(vs))


if __name__ == "__main__":
    main()

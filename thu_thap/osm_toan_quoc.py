# -*- coding: utf-8 -*-
"""
THUOC TINH DIA DIEM TU OPENSTREETMAP cho bo du lieu toan quoc: gio mo cua, thu phi, website, ten OSM, ma Wikidata.

Nguon: Overpass API (overpass-api.de, du phong overpass.kumi.systems), du lieu OSM (ODbL, (c) nguoi dong gop OSM).
Moi vung: phan tu CO TEN thuoc tourism (attraction, museum, viewpoint, theme_park, zoo, gallery), historic, amenity
(place_of_worship, marketplace), leisure (park, water_park), natural (beach, cave_entrance, waterfall, peak, bay)
trong khung dia diem cua vung (+ 0,03 do).
GHEP (chat, khong doan):
  1. the wikidata cua OSM == ma Wikidata cua dia diem   (chac chan)
  2. hoac: cach <= 300 m (1 km cho Thien nhien / Cong vien) VA ten giong >= 0,85 (hoac ten nay chua ten kia, >= 60% do dai)
Gio mo cua: doc dang don gian bang doc_gio (gio_mo_cua_osm.py); dang phuc tap -> giu chuoi goc, khong doan.
Ra: data_vn/toan_quoc/dia_diem_osm.csv
CHAY (tu thu muc tripbuilder\\thu_thap):  python osm_toan_quoc.py
"""
import datetime as dt
import difflib
import os
import sys
import time

import numpy as np
import pandas as pd
import requests

from gio_mo_cua_osm import H, doc_gio

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402

LOC = ['nwr["name"]["tourism"~"^(attraction|museum|viewpoint|theme_park|zoo|gallery)$"]',
       'nwr["name"]["historic"]',
       'nwr["name"]["amenity"~"^(place_of_worship|marketplace)$"]',
       'nwr["name"]["leisure"~"^(park|water_park)$"]',
       'nwr["name"]["natural"~"^(beach|cave_entrance|waterfall|peak|bay)$"]']
RONG = {"Thiên nhiên", "Công viên, hồ & cảnh quan"}


def overpass(bb):
    q = "[out:json][timeout:180];(" + "".join(f"{x}{bb};" for x in LOC) + ");out tags center;"
    for lan in range(6):
        url = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
        try:
            r = requests.post(url, data={"data": q}, headers=H, timeout=240)
            if r.status_code == 200:
                return r.json()["elements"]
            print("   HTTP", r.status_code, flush=True)
        except requests.RequestException as e:
            print("   loi", e, flush=True)
        time.sleep(20 * (lan + 1))
    return None


def giong(t0, t1):
    t1 = bo_dau(t1)
    ngan, dai = sorted((t0, t1), key=len)
    chua = 1.0 if t1 and len(ngan) >= 4 and ngan in dai and len(ngan) >= 0.6 * len(dai) else 0.0
    return max(difflib.SequenceMatcher(None, t0, t1).ratio(), chua)


def main():
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
    ra, loi = [], []
    for v, g in dd.groupby("vung"):
        bb = f"({g.latitude.min() - .03},{g.longitude.min() - .03},{g.latitude.max() + .03},{g.longitude.max() + .03})"
        el = overpass(bb)
        if el is None:
            loi.append(v)
            continue
        osm = [(x["type"] + "/" + str(x["id"]), x["tags"], float(x.get("center", x)["lat"]), float(x.get("center", x)["lon"]))
               for x in el if "lat" in x.get("center", x)]
        la_o, lo_o = np.array([o[2] for o in osm] or [0.0]), np.array([o[3] for o in osm] or [0.0])
        theo_q = {}
        for o in osm:
            if o[1].get("wikidata"):
                theo_q.setdefault(o[1]["wikidata"], o)
        n_khop = 0
        for r in g.itertuples():
            best = None
            for q in str(r.wikidata).split(";"):
                if q in theo_q:
                    o = theo_q[q]
                    best = (1.0, o, km(r.latitude, r.longitude, o[2], o[3]), "wikidata")
                    break
            if best is None and osm:
                kc = km(r.latitude, r.longitude, la_o, lo_o)
                gh = 1.0 if r.nhom in RONG else 0.3
                ten = [bo_dau(r.ten)] + [bo_dau(x) for x in str(r.ten_khac).split("|") if len(x.strip()) >= 4]
                for j in np.where(kc <= gh)[0]:
                    tags = osm[j][1]
                    sim = max(giong(t0, tags[k]) for t0 in ten for k in ("name", "name:vi", "name:en") if tags.get(k))
                    if sim >= 0.85 and (best is None or sim > best[0]):
                        best = (sim, osm[j], kc[j], "ten_toa_do")
            if best is None:
                continue
            sim, (oid, tags, _, _), kc_, cach = best
            oh = tags.get("opening_hours", "")
            gio = doc_gio(oh) if oh else None
            ra.append(dict(ma_dd=r.ma_dd, ten=r.ten, vung=v, osm=oid, ten_osm=tags.get("name", ""),
                           cach_ghep=cach, giong_ten=round(sim, 2), km=round(float(kc_), 3),
                           loai_osm=next((f"{k}={tags[k]}" for k in ("tourism", "historic", "amenity", "leisure", "natural")
                                          if k in tags), ""),
                           wikidata_osm=tags.get("wikidata", ""), opening_hours=oh,
                           mo=gio[0] if gio else "", dong=gio[1] if gio else "", nghi=gio[2] if gio else "",
                           nghi_trua=gio[3] if gio else "", fee=tags.get("fee", ""), charge=tags.get("charge", ""),
                           website=tags.get("website", tags.get("contact:website", "")),
                           nguon=f"https://www.openstreetmap.org/{oid}", ngay_lay=dt.date.today().isoformat()))
            n_khop += 1
        print(f"{v}: {len(osm)} phan tu OSM, ghep {n_khop}/{len(g)} dia diem", flush=True)
        time.sleep(5)
    df = pd.DataFrame(ra)
    df.to_csv(os.path.join(TQ, "dia_diem_osm.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: ghep {len(df)}/{len(dd)} dia diem; co gio mo cua {int(df.opening_hours.ne('').sum())} "
          f"(doc duoc {int(df.mo.ne('').sum())}); co fee {int(df.fee.ne('').sum())}; vung loi: {loi}")


if __name__ == "__main__":
    main()

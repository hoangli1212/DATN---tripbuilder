# -*- coding: utf-8 -*-
"""
GIO MO CUA TU OPENSTREETMAP (the opening_hours, fee) cho cac dia diem cua app CHUA doi chieu web.

Nguon: Overpass API (overpass-api.de), du lieu OSM (ODbL, (c) nguoi dong gop OpenStreetMap), lay ngay chay script.
Ghep: phan tu OSM co opening_hours trong khung bao cua vung; khop voi dia diem app khi cach <= 200 m VA ten giong nhau
(ty le giong chuoi da bo dau >= 0,6, hoac ten nay chua ten kia). Chi doc dang don gian:
  "24/7", "HH:MM-HH:MM", "Mo-Su HH:MM-HH:MM", "Mo-Fr ...; Sa,Su ..." (lay khung rong nhat), "...; Tu off" (ngay nghi).
Dang phuc tap (nhieu khung / theo mua) -> bo qua (khong doan).
Ra: ung_dung/gio_mo_cua_osm.csv (ten, osm, ten_osm, km, opening_hours, mo, dong, nghi, fee, nguon)
CHAY: python gio_mo_cua_osm.py
"""
import datetime as dt
import difflib
import os
import re
import sys
import time

import numpy as np
import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
H = {"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (academic project)"}
NGAY = {"Mo": "T2", "Tu": "T3", "We": "T4", "Th": "T5", "Fr": "T6", "Sa": "T7", "Su": "CN"}
THU_TU = list(NGAY)


def bo_dau(s):
    from hieu_cau import bo_dau as b
    return re.sub(r"[^a-z0-9 ]", " ", b(str(s).lower())).strip()


def doc_gio(oh):
    """-> (mo, dong, nghi) hoac None neu dang phuc tap."""
    oh = oh.strip()
    if oh == "24/7":
        return "00:00", "23:59", "", ""
    nghi, khung, phu, co_ngay = [], [], set(), True

    def ds_ngay(ngay):
        out = []
        for d in ngay.split(","):
            if "-" in d:
                a_, b_ = d.split("-")
                out += THU_TU[THU_TU.index(a_):THU_TU.index(b_) + 1]
            else:
                out.append(d)
        return out
    for phan in [p.strip() for p in oh.split(";") if p.strip()]:
        m = re.fullmatch(r"((?:Mo|Tu|We|Th|Fr|Sa|Su)(?:[-,](?:Mo|Tu|We|Th|Fr|Sa|Su))*)?\s*(off|closed|"
                         r"\d{1,2}:\d{2}-\d{1,2}:\d{2}(?:,\s*\d{1,2}:\d{2}-\d{1,2}:\d{2})?)", phan)
        if not m:
            return None
        ngay, gio = m.group(1), m.group(2)
        if gio in ("off", "closed"):
            if not ngay:
                return None
            for d in re.split(r",", ngay):
                if "-" in d:
                    a, b = d.split("-")
                    nghi += [NGAY[x] for x in THU_TU[THU_TU.index(a):THU_TU.index(b) + 1]]
                else:
                    nghi.append(NGAY[d])
            continue
        if ngay:
            phu |= set(ds_ngay(ngay))
        else:
            co_ngay = False
        for g_ in gio.split(","):
            a, b = g_.strip().split("-")
            khung.append((a.zfill(5), b.zfill(5)))
    if not khung:
        return None
    if co_ngay:                                      # moi khung deu ghi ngay -> ngay khong liet ke = nghi
        nghi += [NGAY[d] for d in THU_TU if d not in phu]
    k_ = sorted(set(khung))
    trua = f"{k_[0][1]}-{k_[1][0]}" if len(k_) == 2 and k_[0][1] < k_[1][0] else ""   # 2 khung -> nghi trua
    return min(k[0] for k in khung), max(k[1] for k in khung), ";".join(dict.fromkeys(nghi)), trua


def main():
    import lap_lich_vn as L
    b = L.BoLapLichVN()
    dd = pd.DataFrame(b.dd)
    ra = []
    for vung, g in dd.groupby("vung"):
        s, w, n, e = g.lat.min() - 0.05, g.lon.min() - 0.05, g.lat.max() + 0.05, g.lon.max() + 0.05
        bb = f"({s},{w},{n},{e})"
        q = ("[out:json][timeout:150];(" + "".join(f'nwr["opening_hours"]["name"]["{t}"]{bb};' for t in
                                                  ("tourism", "historic", "amenity", "leisure", "shop")) +
             ");out tags center;")
        el = None
        for lan in range(6):
            url = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
            try:
                r = requests.post(url, data={"data": q}, headers=H, timeout=200)
                if r.status_code == 200:
                    el = r.json()["elements"]
                    break
            except requests.RequestException:
                pass
            time.sleep(15 * (lan + 1))
        if el is None:
            raise RuntimeError("Overpass loi")
        print(vung, len(el), "phan tu OSM co opening_hours", flush=True)
        osm = []
        for x in el:
            c = x.get("center", x)
            if "lat" in c:
                osm.append((x["type"] + "/" + str(x["id"]), x["tags"], float(c["lat"]), float(c["lon"])))
        for k, r_ in g.iterrows():
            if "đối chiếu" in str(b.dd[k]["muc_tin_cay"]):
                continue
            t0 = bo_dau(r_["ten"])
            best = None
            for oid, tags, la, lo in osm:
                km = float(np.ravel(L.haversine_vec(r_["lat"], r_["lon"], np.array([la]), np.array([lo])))[0])
                if km > 0.2:
                    continue
                ten_o = [tags.get(x, "") for x in ("name", "name:vi", "name:en") if tags.get(x)]
                def giong(t1):
                    t1 = bo_dau(t1)
                    ngan, dai = sorted((t0, t1), key=len)
                    chua = 1.0 if t1 and ngan in dai and len(ngan) >= 0.6 * len(dai) else 0.0
                    return max(difflib.SequenceMatcher(None, t0, t1).ratio(), chua)
                sim = max(giong(t) for t in ten_o)
                if sim >= 0.85 and (best is None or sim > best[0]):
                    best = (sim, oid, tags, km)
            if best:
                sim, oid, tags, km = best
                gio = doc_gio(tags["opening_hours"])
                ra.append(dict(ten=r_["ten"], vung=vung, osm=oid, ten_osm=tags.get("name"), km=round(km, 3),
                               giong_ten=round(sim, 2), opening_hours=tags["opening_hours"],
                               mo=gio[0] if gio else "", dong=gio[1] if gio else "", nghi=gio[2] if gio else "", nghi_trua=gio[3] if gio else "",
                               fee=tags.get("fee", ""), charge=tags.get("charge", ""),
                               nguon=f"https://www.openstreetmap.org/{oid} (OSM, lay {dt.date.today().isoformat()})"))
        time.sleep(5)
    df = pd.DataFrame(ra)
    df.to_csv(os.path.join(GOC, "ung_dung", "gio_mo_cua_osm.csv"), index=False, encoding="utf-8")
    print(df.to_string())


if __name__ == "__main__":
    main()

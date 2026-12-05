# -*- coding: utf-8 -*-
"""
Lay DANH SACH DIA DIEM DU LICH cua cac thanh pho Viet Nam tu Wikidata (SPARQL, cong khai, khong can key).
(OpenStreetMap / Overpass khong truy cap duoc tu mang hien tai.)

Lay moi muc Wikidata co toa do trong khung thanh pho (cung khung voi yfcc_quet.py --vung vn) va thuoc
(P31/P279*) mot trong cac lop du lich duoi day; gan NHOM theo lop uu tien dau tien. Gop cac muc trung ten cach
nhau < 150 m. Thoi gian tham quan mac dinh theo nhom (uoc luong).

Ket qua: data_vn/<tp>/<tp>-dia-diem.csv  (clus, ten, ten_en, nhom, latitude, longitude, time (giay), wikidata)

CHAY (tu thu muc tripbuilder):
    python thu_thap/vn_dia_diem.py ha_noi tp_hcm
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

from yfcc_quet import KHUNG_VN, KHUNG_VN2

KHUNG_VN = {**KHUNG_VN, **KHUNG_VN2}

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
UA = {"User-Agent": "tripbuilder-thesis-research/1.0", "Accept": "application/sparql-results+json"}
# (ma lop Wikidata, nhom) - xet theo thu tu, lop dau tien khop quyet dinh nhom
LOP = [
    ("Q33506", "Bảo tàng & nghệ thuật"), ("Q207694", "Bảo tàng & nghệ thuật"), ("Q1007870", "Bảo tàng & nghệ thuật"),
    ("Q162875", "Di tích lịch sử"), ("Q16560", "Di tích lịch sử"), ("Q57821", "Di tích lịch sử"),
    ("Q839954", "Di tích lịch sử"), ("Q4989906", "Di tích lịch sử"), ("Q23413", "Di tích lịch sử"),
    ("Q44539", "Đền, chùa & nhà thờ"), ("Q5393308", "Đền, chùa & nhà thờ"), ("Q199451", "Đền, chùa & nhà thờ"),
    ("Q16970", "Đền, chùa & nhà thờ"), ("Q2977", "Đền, chùa & nhà thờ"), ("Q697295", "Đền, chùa & nhà thờ"),
    ("Q330284", "Chợ & mua sắm"), ("Q11315", "Chợ & mua sắm"),
    ("Q22698", "Công viên, hồ & cảnh quan"), ("Q23397", "Công viên, hồ & cảnh quan"),
    ("Q167346", "Công viên, hồ & cảnh quan"), ("Q43501", "Công viên, hồ & cảnh quan"),
    ("Q174782", "Quảng trường, phố & công trình"), ("Q12280", "Quảng trường, phố & công trình"),
    ("Q24354", "Quảng trường, phố & công trình"), ("Q153562", "Quảng trường, phố & công trình"),
    ("Q570116", "Quảng trường, phố & công trình"),
]
PHUT = {"Bảo tàng & nghệ thuật": 60, "Di tích lịch sử": 30, "Đền, chùa & nhà thờ": 25, "Chợ & mua sắm": 45,
        "Công viên, hồ & cảnh quan": 30, "Quảng trường, phố & công trình": 15}


def sparql(q, lan=5):
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
    for k in range(lan):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return json.loads(r.read().decode("utf-8"))["results"]["bindings"]
        except Exception as e:
            print("  thu lai:", e, flush=True)
            time.sleep(10 * (k + 1))
    return []


def main():
    os.makedirs(os.path.join(HERE, "data_vn"), exist_ok=True)
    for city in sys.argv[1:]:
        la0, la1, lo0, lo1 = KHUNG_VN[city]
        rows = []
        for ma, nhom in LOP:
            q = f"""SELECT ?i ?vi ?en ?c WHERE {{
              SERVICE wikibase:box {{ ?i wdt:P625 ?c .
                bd:serviceParam wikibase:cornerSouthWest "Point({lo0} {la0})"^^geo:wktLiteral .
                bd:serviceParam wikibase:cornerNorthEast "Point({lo1} {la1})"^^geo:wktLiteral . }}
              ?i wdt:P31/wdt:P279* wd:{ma} .
              OPTIONAL {{ ?i rdfs:label ?vi FILTER(lang(?vi) = "vi") }}
              OPTIONAL {{ ?i rdfs:label ?en FILTER(lang(?en) = "en") }} }}"""
            kq = sparql(q)
            for b in kq:
                lon, lat = map(float, b["c"]["value"].replace("Point(", "").replace(")", "").split())
                rows.append(dict(wikidata=b["i"]["value"].rsplit("/", 1)[-1], ten=b.get("vi", {}).get("value", ""),
                                 ten_en=b.get("en", {}).get("value", ""), nhom=nhom, latitude=lat, longitude=lon,
                                 uu_tien=[m for m, _ in LOP].index(ma)))
            print(f"  {city} {ma} {nhom}: {len(kq)}", flush=True)
            time.sleep(1)
        df = pd.DataFrame(rows)
        df = df[(df["ten"] != "") | (df["ten_en"] != "")]
        df["ten"] = df["ten"].where(df["ten"] != "", df["ten_en"])
        df = df.sort_values("uu_tien").drop_duplicates("wikidata")          # nhom = lop uu tien cao nhat
        # gop muc trung ten gan nhau (< 150 m)
        df = df.sort_values(["ten", "uu_tien"]).reset_index(drop=True)
        giu, da = [], set()
        for ten, g in df.groupby("ten", sort=False):
            for i in g.index:
                if i in da:
                    continue
                d = np.hypot((g["latitude"] - g.at[i, "latitude"]) * 111, (g["longitude"] - g.at[i, "longitude"]) * 104)
                da |= set(g.index[d < 0.15])
                giu.append(i)
        df = df.loc[giu].reset_index(drop=True)
        df.insert(0, "clus", range(len(df)))
        df["time"] = df["nhom"].map(PHUT) * 60
        os.makedirs(os.path.join(HERE, "du_lieu_train", "yfcc", city), exist_ok=True)
        f = os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem.csv")
        df.drop(columns="uu_tien").to_csv(f, index=False, encoding="utf-8-sig")
        print(f"{city}: {len(df)} dia diem -> {f}\n  {df['nhom'].value_counts().to_dict()}", flush=True)


if __name__ == "__main__":
    main()

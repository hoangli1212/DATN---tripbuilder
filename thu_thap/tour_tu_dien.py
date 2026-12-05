# -*- coding: utf-8 -*-
"""
TU DIEN DIA DIEM DU LICH TOAN VIET NAM tu Wikidata (de tim ten dia diem trong van ban lich trinh tour).

  - Lay moi muc co quoc gia (P17) = Viet Nam (Q881), co toa do (P625), thuoc (P31/P279*) mot lop du lich
    (lop cua vn_dia_diem.py + thien nhien: thac, hang dong, bai bien, dao, nui, vinh, vuon quoc gia, khu vui chơi...).
  - Lay ten tieng Viet, tieng Anh va TEN KHAC (alias) tieng Viet -> moi ten la 1 dong.
  - Gan tinh (P131* -> cap tinh, Q2824648 / thanh pho truc thuoc TW Q1381899) de phan biet ten trung nhau.

Ket qua: data_tour/tu_dien_vn.csv (wikidata, ten, loai_ten [vi/en/alias], nhom, latitude, longitude, tinh)

CHAY (tu thu muc tripbuilder):
    python thu_thap/tour_tu_dien.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import os
import time

import pandas as pd

from vn_dia_diem import sparql, LOP, PHUT

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
LOP_TN = [("Q34038", "Thiên nhiên"), ("Q35509", "Thiên nhiên"), ("Q40080", "Thiên nhiên"), ("Q23442", "Thiên nhiên"),
          ("Q8502", "Thiên nhiên"), ("Q39594", "Thiên nhiên"), ("Q46169", "Thiên nhiên"), ("Q473972", "Thiên nhiên"),
          ("Q194195", "Vui chơi giải trí"), ("Q2416723", "Vui chơi giải trí"), ("Q43229", "Vui chơi giải trí")]
LOP_ALL = LOP + LOP_TN
PHUT_ALL = {**PHUT, "Thiên nhiên": 90, "Vui chơi giải trí": 180}
LOP_TINH = ["Q2824648", "Q1381899"]   # tinh cua Viet Nam, thanh pho truc thuoc trung uong


def main():
    rows = []
    for ma, nhom in LOP_ALL:
        q = f"""SELECT ?i ?c ?vi ?en ?al ?tinhL WHERE {{
          ?i wdt:P17 wd:Q881; wdt:P625 ?c; wdt:P31/wdt:P279* wd:{ma} .
          OPTIONAL {{ ?i rdfs:label ?vi FILTER(lang(?vi) = "vi") }}
          OPTIONAL {{ ?i rdfs:label ?en FILTER(lang(?en) = "en") }}
          OPTIONAL {{ ?i skos:altLabel ?al FILTER(lang(?al) = "vi") }}
          OPTIONAL {{ ?i wdt:P131* ?tinh . ?tinh wdt:P31 ?lt . VALUES ?lt {{ wd:{LOP_TINH[0]} wd:{LOP_TINH[1]} }}
                     ?tinh rdfs:label ?tinhL FILTER(lang(?tinhL) = "vi") }} }}"""
        kq = sparql(q)
        for b in kq:
            try:
                lon, lat = map(float, b["c"]["value"].replace("Point(", "").replace(")", "").split())
            except ValueError:
                continue
            base = dict(wikidata=b["i"]["value"].rsplit("/", 1)[-1], nhom=nhom, latitude=lat, longitude=lon,
                        tinh=b.get("tinhL", {}).get("value", ""), uu_tien=[m for m, _ in LOP_ALL].index(ma))
            for loai in ["vi", "en", "al"]:
                if loai in b:
                    rows.append(dict(base, ten=b[loai]["value"], loai_ten={"al": "alias"}.get(loai, loai)))
        print(f"  {ma} {nhom}: {len(kq)} dong", flush=True)
        time.sleep(1)
    df = pd.DataFrame(rows)
    # nhom = lop uu tien cao nhat cua muc
    nhom = df.sort_values("uu_tien").drop_duplicates("wikidata").set_index("wikidata")["nhom"]
    df["nhom"] = df["wikidata"].map(nhom)
    df = df.drop(columns="uu_tien").drop_duplicates(["wikidata", "ten", "loai_ten"])
    df["time"] = df["nhom"].map(PHUT_ALL) * 60
    os.makedirs(os.path.join(HERE, "data_tour"), exist_ok=True)
    f = os.path.join(HERE, "data_tour", "tu_dien_vn.csv")
    df.to_csv(f, index=False, encoding="utf-8-sig")
    print(f"{df['wikidata'].nunique()} dia diem, {len(df)} ten -> {f}")
    print(df.drop_duplicates("wikidata")["nhom"].value_counts().to_string())


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
TRA TEN TIENG VIET CHO DIEM DANG HIEN CO TEN TIENG ANH (17/11/2026) -> danh sach UNG VIEN de NGUOI DUYET, khong ap dung tu dong.
Ung vien: diem hien (an != 1) trong ung_dung/dia_diem_app_mo_rong.csv co tu tieng Anh trong ten (Hall, Museum, Pagoda...).
Cach tra: SPARQL Wikidata (wikibase:around) - moi thuc the trong ban kinh 0,5 km quanh toa do diem cua app CO nhan tieng
Viet; kem nhan tieng Anh va khoang cach. Chi gui toa do + truy van cong khai (User-Agent chung), gian cach 3 s, thu lai khi 429.
Ra: data_vn/toan_quoc/ten_viet_wikidata_ung_vien.csv (vung, ten, qid, nhan_vi, nhan_en, km) - DUYET TAY roi moi chep sang
    data_vn/toan_quoc/ten_hien_thi.csv (tep app doc).
CHAY (tu thu muc tripbuilder):  python xu_ly/tra_ten_viet_wikidata.py
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPARQL = "https://query.wikidata.org/sparql"
UA = {"User-Agent": "tripbuilder-thesis/1.0 (academic project; Wikidata label lookup)",
      "Accept": "application/sparql-results+json"}
TU_ANH = (r"\b(?:Hall|Museum|House|Temple|Pagoda|Market|Beach|Church|Park|Bridge|Village|Island|Cave|Lake|Mountain|"
          r"Waterfall|Tomb|Palace|Gate|Street|Square|Garden|Tower|Fort|Citadel|Assembly|Theatre|Theater|Cathedral|"
          r"Falls|River|Hill|Center|Centre|Monument|Memorial|Shrine|Gallery|Geopark|Complex|Show|Circus)\b")
Q = """SELECT ?item ?vi ?en ?dist WHERE {
  SERVICE wikibase:around { ?item wdt:P625 ?loc . bd:serviceParam wikibase:center "Point(%f %f)"^^geo:wktLiteral .
                            bd:serviceParam wikibase:radius "0.5" . bd:serviceParam wikibase:distance ?dist . }
  ?item rdfs:label ?vi . FILTER(LANG(?vi) = "vi")
  OPTIONAL { ?item rdfs:label ?en . FILTER(LANG(?en) = "en") }
} ORDER BY ?dist LIMIT 12"""


def hoi(q):
    for lan in range(5):
        try:
            r = urllib.request.Request(SPARQL + "?" + urllib.parse.urlencode({"query": q}), headers=UA)
            return json.loads(urllib.request.urlopen(r, timeout=60).read())["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(15 * (lan + 1))
    return []


def main():
    d = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_app_mo_rong.csv"), dtype=str).fillna("")
    h = d[(d.an != "1") & d.ten.str.contains(TU_ANH, regex=True)]
    out = []
    for r in h.itertuples():
        kq = hoi(Q % (float(r.lon), float(r.lat)))
        for b in kq:
            out.append(dict(vung=r.vung, ten=r.ten, qid=b["item"]["value"].rsplit("/", 1)[-1], nhan_vi=b["vi"]["value"],
                            nhan_en=b.get("en", {}).get("value", ""), km=round(float(b["dist"]["value"]), 3)))
        print(f"{r.vung} | {r.ten}: {len(kq)} ung vien", flush=True)
        time.sleep(3)
    ra = os.path.join(GOC, "data_vn", "toan_quoc", "ten_viet_wikidata_ung_vien.csv")
    pd.DataFrame(out).to_csv(ra, index=False, encoding="utf-8")
    print("ghi", ra, len(out), "dong")


if __name__ == "__main__":
    main()

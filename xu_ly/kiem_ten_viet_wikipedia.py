# -*- coding: utf-8 -*-
"""
TEN TIENG VIET CHO DIEM CO TEN TIENG ANH (17/11/2026), CO NGUON.
Buoc 1 (--tim): moi diem dang hien co ten tieng Anh -> cac bai Wikipedia tieng Viet CO TOA DO trong ban kinh 1 km
         (list=geosearch) -> data_vn/toan_quoc/ten_viet_wikipedia_ung_vien.csv de DUYET TAY.
Buoc 2 (mac dinh): ghi data_vn/toan_quoc/ten_hien_thi.csv tu danh sach DUYET (DA_DUYET duoi day: chi cap ma bai
         Wikipedia nam trong danh sach ung vien buoc 1, tuc co toa do <= 1 km) + ket qua Wikidata (tra_ten_viet_wikidata.py).
Chi gui toa do cong khai + truy van len vi.wikipedia.org (User-Agent chung), gian cach 2 s, thu lai khi 429.
CHAY (tu thu muc tripbuilder):  python xu_ly/kiem_ten_viet_wikipedia.py --tim   ;   python xu_ly/kiem_ten_viet_wikipedia.py
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://vi.wikipedia.org/w/api.php"
UA = {"User-Agent": "tripbuilder-thesis/1.0 (academic project; place name check)"}
F_UV = os.path.join(GOC, "data_vn", "toan_quoc", "ten_viet_wikipedia_ung_vien.csv")
F_RA = os.path.join(GOC, "data_vn", "toan_quoc", "ten_hien_thi.csv")
TU_ANH = (r"\b(?:Hall|Museum|House|Temple|Pagoda|Market|Beach|Church|Park|Bridge|Village|Island|Cave|Lake|Mountain|"
          r"Waterfall|Tomb|Palace|Gate|Street|Square|Garden|Tower|Fort|Citadel|Assembly|Theatre|Theater|Cathedral|"
          r"Falls|River|Hill|Center|Centre|Monument|Memorial|Shrine|Gallery|Geopark|Complex|Show|Circus)\b|^Ky Quan San$")
# DUYET TAY (vung, ten goc) -> (ten hien thi, tieu de bai Wikipedia la nguon). Dien sau khi xem tep ung vien.
DA_DUYET = {("ha_long", "Dragon Park"): ("Công viên Rồng Hạ Long", "Công viên Rồng Hạ Long")}
# Cac diem con lai (hoi quan / dinh / bao tang Hoi An, Chua Bao Quoc...) KHONG co bai Wikipedia tieng Viet co toa do trong
# 1 km -> khong co nguon de doi tu dong; de xuat ten Viet de TAC GIA duyet: data_vn/toan_quoc/ten_hien_thi_de_xuat.csv
WIKIDATA = [("hue", "Hòn Chén Temple", "Điện Hòn Chén", "Wikidata Q10840229 (nhãn tiếng Việt, tọa độ cách 0,23 km)")]


def goi(**q):
    q.update(format="json")
    for lan in range(6):
        try:
            r = urllib.request.Request(API + "?" + urllib.parse.urlencode(q), headers=UA)
            return json.loads(urllib.request.urlopen(r, timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(20 * (lan + 1))
    raise RuntimeError("Wikipedia tu choi lien tuc (429)")


def tim():
    d = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_app_mo_rong.csv"), dtype=str).fillna("")
    h = d[(d.an != "1") & d.ten.str.contains(TU_ANH, regex=True)]
    out = []
    for r in h.itertuples():
        g = goi(action="query", list="geosearch", gscoord=f"{r.lat}|{r.lon}", gsradius=1000, gslimit=15)
        for x in g.get("query", {}).get("geosearch", []):
            out.append(dict(vung=r.vung, ten=r.ten, bai=x["title"], m=round(float(x["dist"]))))
        print(f"{r.vung} | {r.ten}: {len(g.get('query', {}).get('geosearch', []))} bai", flush=True)
        time.sleep(2)
    pd.DataFrame(out).to_csv(F_UV, index=False, encoding="utf-8")
    print("ghi", F_UV, len(out), "dong")


def ghi():
    uv = pd.read_csv(F_UV, dtype=str).fillna("")
    co = {(r.vung, r.ten, r.bai): r.m for r in uv.itertuples()}
    nhan = [dict(vung=v, ten=t, ten_hien_thi=m, nguon=n) for v, t, m, n in WIKIDATA]
    for (v, t), (m, bai) in DA_DUYET.items():
        assert (v, t, bai) in co, f"{t}: bai '{bai}' khong nam trong ung vien geosearch"
        nhan.append(dict(vung=v, ten=t, ten_hien_thi=m, nguon=f"vi.wikipedia: {bai} (tọa độ cách {co[(v, t, bai)]} m)"))
    pd.DataFrame(nhan).to_csv(F_RA, index=False, encoding="utf-8")
    print(f"ghi {F_RA}: {len(nhan)} tên")


if __name__ == "__main__":
    tim() if "--tim" in sys.argv else ghi()

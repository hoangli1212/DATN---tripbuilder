# -*- coding: utf-8 -*-
"""
TRA TRUC TUYEN cac diem TU XEP vao lich nhung bang chung yeu (xac_minh_toan_bo.csv: chi_overture / overture_hv /
chi_hanh_vi / khong) - Wikidata (wbsearchentities + P625) va OpenStreetMap Nominatim (khung 30 km quanh diem, <= 1 yeu cau
/ giay), CUNG ham goi / cache / quy tac loai hinh (OSM_OK) cua xu_ly/ra_soat_dia_diem.py. Chi gui TEN DIA DIEM cong khai.
Thu ca ten bo phan dia danh hanh chinh o cuoi ("Thac Bac Sa Pa Lao Cai" -> "Thac Bac").
  xac_nhan : nguon khop ten (>= 0,85) trong 2 km
  lech     : khop ten nhung cach 2-30 km
  khong_thay
Ra: data_vn/toan_quoc/xac_minh_truc_tuyen.csv
CHAY (tu tripbuilder):  python xu_ly/xac_minh_truc_tuyen.py [--mau 40 | --con-lai]
"""
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "xu_ly"))
from ra_soat_dia_diem import F_CACHE, OSM_OK, giong, goi  # noqa: E402
from tao_du_lieu_toan_quoc import km  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
DUOI = re.compile(r"[\s,\-–(]+(tp\.?|thành phố|tỉnh|huyện|thị xã|đảo|vietnam|việt nam|sa pa|sapa|lào cai|hà giang|an giang|"
                  r"châu đốc|bà rịa|vũng tàu|hòa bình|quy nhơn|bình định|phan thiết|nha trang|hà nội|hà tiên|cát bà)"
                  r"(\s.*)?$", re.I)


def tra(ten, la, lo, cache):
    bc = {}
    j = goi("https://www.wikidata.org/w/api.php", cache, f"wd:{ten}", action="wbsearchentities", search=ten, language="vi",
            uselang="vi", type="item", limit=7, format="json")
    ids = [x["id"] for x in (j or {}).get("search", []) if giong(ten, x.get("label", "")) >= 0.85
           or any(giong(ten, a) >= 0.85 for a in x.get("aliases", []))]
    if ids:
        e = goi("https://www.wikidata.org/w/api.php", cache, "wde:" + "|".join(ids), action="wbgetentities",
                ids="|".join(ids), props="claims|labels", languages="vi", format="json")
        for q in ids:
            c = ((e or {}).get("entities", {}).get(q, {}).get("claims", {}).get("P625") or [{}])[0]
            v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
            if v:
                k = float(km(la, lo, v["latitude"], v["longitude"]))
                if k <= 30 and ("wikidata" not in bc or k < bc["wikidata"][0]):
                    bc["wikidata"] = (k, q)
    time.sleep(0.3)
    dla, dlo = 30 / 111, 30 / (111 * np.cos(np.radians(la)))
    k_ = f"nm:{ten}|{la:.2f},{lo:.2f}"
    moi = k_ not in cache
    j = goi("https://nominatim.openstreetmap.org/search", cache, k_, q=ten, format="jsonv2", countrycodes="vn", limit=5,
            bounded=1, viewbox=f"{lo - dlo},{la + dla},{lo + dlo},{la - dla}", **{"accept-language": "vi"})
    for x in j or []:
        loai = f"{x.get('category')}={x.get('type')}"
        if giong(ten, x.get("name") or x.get("display_name", "").split(",")[0]) >= 0.85 and re.search(OSM_OK, loai):
            k = float(km(la, lo, float(x["lat"]), float(x["lon"])))
            if "osm" not in bc or k < bc["osm"][0]:
                bc["osm"] = (k, f"{x.get('osm_type')}/{x.get('osm_id')} {loai}")
    if moi:
        time.sleep(1.1)
    return bc


def main(mau=0):
    d = pd.read_csv(os.path.join(TQ, "xac_minh_toan_bo.csv"), encoding="utf-8-sig").fillna("")
    if mau == -1:  # --con-lai: TAT CA diem con bang chung yeu (ca an lan tu xep) -> xac_minh_truc_tuyen_con_lai.csv
        d = d[(d.bi_loai == 0) & d.muc.isin(["chi_overture", "overture_hv", "chi_hanh_vi", "khong"])]
    elif mau:    # --mau N: MAU NGAU NHIEN (seed 11) cac diem AN chi co Overture -> uoc luong ty le xac minh duoc
        d = d[(d.bi_loai == 0) & (d.tu_xep == 0) & (d.muc == "chi_overture")].sample(mau, random_state=11)
    else:
        d = d[(d.bi_loai == 0) & (d.tu_xep == 1) & d.muc.isin(["chi_overture", "overture_hv", "chi_hanh_vi", "khong"])]
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    rows = []
    for r in d.itertuples():
        bc = {}
        for t in dict.fromkeys([r.ten, DUOI.sub("", r.ten).strip()]):
            if len(t) >= 4:
                for k, v in tra(t, r.lat, r.lon, cache).items():
                    if k not in bc or v[0] < bc[k][0]:
                        bc[k] = v
        gan = min([v[0] for v in bc.values()], default=None)
        rows.append(dict(vung=r.vung, ten=r.ten, muc=r.muc, so_tour=r.so_tour, so_anh=r.so_anh,
                         wikidata=f"{bc['wikidata'][1]} ({bc['wikidata'][0]:.1f} km)" if "wikidata" in bc else "",
                         osm=f"{bc['osm'][1]} ({bc['osm'][0]:.1f} km)" if "osm" in bc else "",
                         ket_qua="khong_thay" if gan is None else "xac_nhan" if gan <= 2 else "lech"))
        print(rows[-1]["ket_qua"], r.vung, r.ten, time.strftime("%H:%M:%S"), flush=True)
        if len(rows) % 25 == 0:      # cache ~35 MB: ghi dinh ky, khong sau moi diem
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    pd.DataFrame(rows).to_csv(os.path.join(TQ, {-1: "xac_minh_truc_tuyen_con_lai.csv", 0: "xac_minh_truc_tuyen.csv"}.get(mau, "xac_minh_truc_tuyen_mau.csv")),
                              index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main(-1 if "--con-lai" in sys.argv else int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--mau" else 0)

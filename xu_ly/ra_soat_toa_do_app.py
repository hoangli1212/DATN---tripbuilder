# -*- coding: utf-8 -*-
"""
RA SOAT TOA DO CHO APP TOAN QUOC: nhieu diem tour ngoai 3 vung co toa do bi GEOCODE VE TAM THANH PHO (vd 'Cu Chi
Tunnels', 'Khu Du Lich Madagui', 'Ho Coc' nam o Quan 1 TP.HCM); Overture cung co ban ghi sai cung ten (dai ly tour) nen
'ov_id' khong xac nhan duoc toa do. Chi Wikidata (P625) va OpenStreetMap la nguon co HINH HOC RIENG.

Voi moi diem cua 30 vung (bo Da Nang / Hoi An / Hue da ra soat tay) CHUA co wikidata / osm trong nguon_xac_nhan: tra
Wikidata (wbsearchentities, ten tieng Viet) va Nominatim (khung 1,5 x ban kinh vung) bang CUNG ham va CUNG quy tac khop
ten / loai hinh cua xu_ly/ra_soat_dia_diem.py (dung chung cache, Nominatim <= 1 yeu cau / giay).
  xac_nhan : tim thay, cach toa do hien tai <= 2 km
  sua      : tim thay, cach > 2 km -> toa do moi (Wikidata > OSM); vung theo toa do moi
  khong_thay : khong nguon nao -> app KHONG dung diem nay (van giu trong bo du lieu)
Ra: data_vn/toan_quoc/ra_soat_toa_do_app.csv
CHAY (tu thu muc tripbuilder):  python xu_ly/ra_soat_toa_do_app.py
"""
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ra_soat_dia_diem import F_CACHE, OSM_OK, TQ, giong, goi, vung_trong  # noqa: E402
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402

OUT = os.path.join(TQ, "ra_soat_toa_do_app.csv")


def main():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    vgi = vg.set_index("ten_vung")
    d = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig")
    d = d[d.vung.isin(vgi.index) & ~d.vung.isin(["Đà Nẵng", "Hội An", "Huế"])]
    d = d[~d.nguon_xac_nhan.fillna("").str.contains("wikidata|osm")]
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    print(f"{len(d)} diem can tra toa do", flush=True)
    rows = []
    for i, r in enumerate(d.itertuples()):
        tim_vung = list(dict.fromkeys([v for v in vgi.index if bo_dau(v) in bo_dau(r.ten)] + [r.vung]))
        bc = {}
        j = goi("https://www.wikidata.org/w/api.php", cache, f"wd:{r.ten}", action="wbsearchentities", search=r.ten,
                language="vi", uselang="vi", type="item", limit=7, format="json")
        ids = [x["id"] for x in (j or {}).get("search", []) if giong(r.ten, x.get("label", "")) >= 0.85
               or any(giong(r.ten, a) >= 0.85 for a in x.get("aliases", []))]
        if ids:
            e = goi("https://www.wikidata.org/w/api.php", cache, "wde:" + "|".join(ids), action="wbgetentities",
                    ids="|".join(ids), props="claims|labels", languages="vi", format="json")
            for q in ids:
                c = ((e or {}).get("entities", {}).get(q, {}).get("claims", {}).get("P625") or [{}])[0]
                v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
                if v and any(km(v["latitude"], v["longitude"], vgi.at[t, "lat"], vgi.at[t, "lon"]) <= vgi.at[t, "ban_kinh_km"] * 1.5
                             for t in tim_vung):
                    bc["wikidata"] = (v["latitude"], v["longitude"], q)
                    break
        for t in tim_vung[:2]:
            if "osm" in bc:
                break
            la0, lo0, rk = vgi.at[t, "lat"], vgi.at[t, "lon"], vgi.at[t, "ban_kinh_km"] * 1.5
            dla, dlo = rk / 111, rk / (111 * np.cos(np.radians(la0)))
            k_ = f"nm:{r.ten}|{t}"
            moi_goi = k_ not in cache
            j = goi("https://nominatim.openstreetmap.org/search", cache, k_, q=r.ten, format="jsonv2", countrycodes="vn",
                    limit=5, bounded=1, viewbox=f"{lo0 - dlo},{la0 + dla},{lo0 + dlo},{la0 - dla}", **{"accept-language": "vi"})
            for x in j or []:
                if giong(r.ten, x.get("name") or x.get("display_name", "").split(",")[0]) >= 0.85:
                    bc["osm"] = (float(x["lat"]), float(x["lon"]),
                                 f"{x.get('osm_type')}/{x.get('osm_id')} {x.get('category')}={x.get('type')}")
                    break
            if moi_goi:
                time.sleep(1.1)                               # chinh sach Nominatim: toi da 1 yeu cau / giay
        if "osm" in bc and not re.search(OSM_OK, bc["osm"][2].split(" ", 1)[-1]):
            bc.pop("osm")
        uu = next((k for k in ("wikidata", "osm") if k in bc), None)
        if uu:
            la, lo = bc[uu][:2]
            kc = float(km(r.latitude, r.longitude, la, lo))
            de = "xac_nhan" if kc <= 2 else "sua"
            v_moi = vung_trong(la, lo, vg)[1] or ""
        else:
            la = lo = kc = np.nan
            de, v_moi = "khong_thay", ""
        rows.append(dict(ma_dd=r.ma_dd, ten=r.ten, vung=r.vung, nguon_tim_thay=";".join(bc), wikidata=bc.get("wikidata", ("", "", ""))[2],
                         osm=bc.get("osm", ("", "", ""))[2], lat_moi=la, lon_moi=lo, vung_moi=v_moi,
                         cach_cu_km=round(kc, 1) if uu else np.nan, de_xuat=de))
        if i % 25 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"  {i}/{len(d)}", flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    o = pd.DataFrame(rows)
    o.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(o.de_xuat.value_counts().to_string())


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
RA SOAT TU DONG CO BANG CHUNG cho (a) dia diem bi loai (dia_diem_loai.csv) va (b) diem tour MOI trong 3 vung chinh
chua qua ra soat tay - thay viec doan bang viec tra 3 nguon doc lap:
  1. Wikidata: wbsearchentities (ten, tieng Viet) -> toa do P625                     (API chinh thuc, CC0)
  2. OpenStreetMap: Nominatim search trong khung vung (<= 1 yeu cau / giay, theo chinh sach su dung)    (ODbL)
  3. Overture Maps Places (ban 2026-09-23 da tai, 1,57 trieu muc)                    (CDLA / ODbL)
Moi nguon chi tinh la "tim thay" khi: ten giong >= 0,85 (hoac ten nay chua tron ten kia, >= 6 ky tu) VA toa do nam
trong 1,5 x ban kinh cua mot vung du lich (vung nhan, hoac vung ghi trong ten).
DE XUAT:
  (OSM / Overture chi tinh khi loai hinh la diem tham quan; ten phai co tu chi loai hoac co Wikidata; doi vung chi khi ten
   chua ten vung moi - neu khong -> can_xem_tay)
  khoi_phuc   : >= 2 nguon tim thay va cach nhau <= 3 km, HOAC 1 nguon Wikidata / OSM -> toa do lay theo
                Wikidata > OSM > Overture; vung theo toa do moi
  can_xem_tay : chi Overture tim thay, hoac cac nguon lech nhau > 3 km
  giu_loai    : khong nguon nao tim thay
Diem moi 3 vung: 'xac_nhan' (co nguon) / 'chua_xac_nhan'; neu toa do tour lech nguon > 2 km -> de xuat sua toa do.
Ra: data_vn/toan_quoc/ra_soat_dia_diem.csv (moi diem: bang chung tung nguon + de xuat),
    data_vn/toan_quoc/ra_soat_tu_dong.csv (cac dong khoi_phuc / sua toa do -> tao_du_lieu_toan_quoc.py dung),
    results/ra_soat_dia_diem.md
CHAY (tu thu muc tripbuilder):  python xu_ly/ra_soat_dia_diem.py
"""
import difflib
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402
from tour_chuoi import LOAI_THUONG_MAI  # noqa: E402

OSM_OK = (r"^(tourism|historic|leisure|natural|waterway|boundary|place)=|^amenity=(place_of_worship|marketplace|theatre|"
          r"arts_centre|community_centre)|^building=(church|temple|pagoda|cathedral|shrine)|^man_made=(bridge|tower|lighthouse)")
TU_LOAI = {"chua", "den", "dinh", "mieu", "nha", "tho", "thanh", "that", "toa", "ho", "song", "suoi", "thac", "hang", "dong",
           "bai", "bien", "dao", "hon", "cu", "lao", "nui", "deo", "doi", "rung", "vuon", "cong", "vien", "cho", "pho", "lang",
           "cau", "thap", "bao", "tang", "khu", "di", "tich", "ben", "pha", "dam", "vinh", "mui", "quang", "truong", "tuong",
           "dai", "thien", "vien", "tu", "phat", "duc", "me", "lang", "co", "ga", "cang", "thung", "lung", "cao", "nguyen"}
UA = {"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (nghien cuu; ra soat dia diem du lich)"}
F_CACHE = os.path.join(TQ, "_ra_soat_cache.json")


def giong(a, b):
    a, b = bo_dau(a), bo_dau(b)
    ngan, dai = sorted((a, b), key=len)
    if len(ngan) >= 6 and ngan in dai:
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def ten_loi(t):
    """bo phan ten vung o cuoi ('Ban Ta Van Sapa' -> 'Ban Ta Van') de tim chinh xac hon."""
    return t


def goi(url, cache, khoa, **p):
    if khoa in cache:
        return cache[khoa]
    for lan in range(4):
        try:
            r = requests.get(url, params=p, headers=UA, timeout=30)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", 0) or 0) or 30)
                continue
            r.raise_for_status()
            cache[khoa] = r.json()
            return cache[khoa]
        except requests.RequestException:
            time.sleep(5)
    return None


def vung_trong(la, lo, vg):
    k = km(la, lo, vg.lat.to_numpy(), vg.lon.to_numpy())
    ok = k <= vg.ban_kinh_km.to_numpy() * 1.5
    return vg.ten_vung.to_numpy()[ok].tolist(), (vg.ten_vung.iat[int(k.argmin())] if ok.any() else None)


def main():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
    lo_ = pd.read_csv(os.path.join(TQ, "dia_diem_loai.csv"), encoding="utf-8-sig").fillna("")
    ung = [dict(nhom_ra_soat="bi_loai", ten=r.ten, vung_nhan=r.vung_nhan, lat=r.latitude, lon=r.longitude,
                ly_do_cu=r.ly_do, so_lan_nhac_tour=r.so_lan_nhac_tour) for r in lo_.itertuples()]
    moi = dd[dd.vung.isin(["Đà Nẵng", "Hội An", "Huế"]) & dd.nguon.eq("tour")]
    ung += [dict(nhom_ra_soat="moi_3_vung", ten=r.ten, vung_nhan=r.vung, lat=r.latitude, lon=r.longitude,
                 ly_do_cu="", so_lan_nhac_tour=r.so_lan_nhac_tour) for r in moi.itertuples()]
    ung = pd.DataFrame(ung).drop_duplicates(["ten", "vung_nhan"]).reset_index(drop=True)
    print(f"{len(ung)} diem can ra soat ({(ung.nhom_ra_soat == 'bi_loai').sum()} bi loai, "
          f"{(ung.nhom_ra_soat == 'moi_3_vung').sum()} moi trong 3 vung)", flush=True)
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    # ---------- Overture (may)
    ov = pd.read_parquet(os.path.join(HERE, "..", "overture_vn", "ov_vn_2026-09-23.1.parquet"),
                         columns=["ten", "ten_vi", "loai", "tin_cay", "lat", "lon"]).dropna(subset=["lat", "lon", "ten"])
    ov = ov[ov.tin_cay >= 0.5]
    vgi = vg.set_index("ten_vung")
    ov_vung = {}
    rows = []
    for i, r in ung.iterrows():
        vn = r.vung_nhan if r.vung_nhan in vgi.index else None
        # vung de tim: vung nhan + vung co ten nam trong ten diem
        tim_vung = [v for v in vgi.index if bo_dau(v) in bo_dau(r.ten)] + ([vn] if vn else [])
        if not tim_vung:
            tim_vung = [vung_trong(r.lat, r.lon, vg)[1]] if vung_trong(r.lat, r.lon, vg)[1] else list(vgi.index)
        bc = {}
        # ---- 1. Wikidata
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
        time.sleep(0.3)
        # ---- 2. Nominatim (OSM)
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
                    bc["osm"] = (float(x["lat"]), float(x["lon"]), f"{x.get('osm_type')}/{x.get('osm_id')} {x.get('category')}={x.get('type')}")
                    break
            if moi_goi:
                time.sleep(1.1)                               # chinh sach Nominatim: toi da 1 yeu cau / giay
        # ---- 3. Overture (ten chuan hoa 1 lan / vung; loc truoc theo tu dai nhat cua ten roi moi so khop chi tiet)
        for t in tim_vung:
            if t not in ov_vung:
                la0, lo0, rk = vgi.at[t, "lat"], vgi.at[t, "lon"], vgi.at[t, "ban_kinh_km"] * 1.5
                dla, dlo = rk / 111, rk / (111 * np.cos(np.radians(la0)))
                x = ov[ov.lat.between(la0 - dla, la0 + dla) & ov.lon.between(lo0 - dlo, lo0 + dlo)].copy()
                x["k"] = (x.ten.fillna("") + " | " + x.ten_vi.fillna("")).map(bo_dau)
                ov_vung[t] = x
            x = ov_vung[t]
            tu = sorted(bo_dau(r.ten).split(), key=len)[-1:] if r.ten else []
            if not tu or len(x) == 0:
                continue
            x = x[x.k.str.contains(re.escape(tu[0]), regex=True)]
            if len(x) == 0:
                continue
            s = np.array([max(giong(r.ten, a), giong(r.ten, b) if isinstance(b, str) else 0) for a, b in zip(x.ten, x.ten_vi)])
            if s.max() >= 0.9:
                y = x.iloc[int(s.argmax())]
                bc["overture"] = (float(y.lat), float(y.lon), y.loai)
                break
        # ---- loc nguon: OSM / Overture phai la LOAI HINH THAM QUAN (khong tinh ben xe, cua hang, nha hang, khach san ...)
        if "osm" in bc and not re.search(OSM_OK, bc["osm"][2].split(" ", 1)[-1]):
            bc.pop("osm")
        if "overture" in bc and re.search(LOAI_THUONG_MAI, str(bc["overture"][2])):
            bc.pop("overture")
        # ---- de xuat
        toa = {k: v[:2] for k, v in bc.items()}
        lech = max([km(*toa[a], *toa[b]) for a in toa for b in toa if a < b], default=0)
        uu = next((k for k in ("wikidata", "osm", "overture") if k in toa), None)
        if r.nhom_ra_soat == "bi_loai":
            if not toa:
                de = "giu_loai"
            elif lech > 3 or set(toa) == {"overture"}:
                de = "can_xem_tay"
            else:
                de = "khoi_phuc"
        else:
            de = "xac_nhan" if toa and lech <= 3 and set(toa) != {"overture"} else ("can_xem_tay" if toa else "chua_xac_nhan")
        la_m, lo_m = toa[uu] if uu else (np.nan, np.nan)
        v_moi = vung_trong(la_m, lo_m, vg)[1] if uu else ""
        tk = set(bo_dau(r.ten).split())
        if de in ("khoi_phuc", "xac_nhan"):
            if re.search(r"resort|hotel|khach san|homestay|villa|restaurant|nha hang", bo_dau(r.ten)):
                de = "can_xem_tay"                       # co so luu tru / kinh doanh, khong phai diem tham quan
            elif not (tk & TU_LOAI) and "wikidata" not in toa:
                de = "can_xem_tay"                       # cum tu chung khong co tu chi loai (vd 'Tuyet Voi')
            elif v_moi and r.vung_nhan and v_moi != r.vung_nhan and bo_dau(v_moi) not in bo_dau(r.ten):
                de = "can_xem_tay"                       # doi vung chi dua vao ten pho bien (vd 'Chua Ca') -> nguoi xem
        kc_tour = km(r.lat, r.lon, la_m, lo_m) if uu else np.nan
        rows.append(dict(r.to_dict(), nguon_tim_thay=";".join(toa), wikidata=bc.get("wikidata", ("", "", ""))[2],
                         osm=bc.get("osm", ("", "", ""))[2], overture_loai=bc.get("overture", ("", "", ""))[2],
                         lech_giua_nguon_km=round(lech, 2), lat_de_xuat=la_m, lon_de_xuat=lo_m, vung_de_xuat=v_moi,
                         cach_toa_do_cu_km=round(kc_tour, 1) if uu else np.nan, de_xuat=de))
        if i % 20 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"  {i}/{len(ung)}", flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    o = pd.DataFrame(rows)
    o.to_csv(os.path.join(TQ, "ra_soat_dia_diem.csv"), index=False, encoding="utf-8-sig")
    # dong dung cho bo dung du lieu: khoi phuc + diem moi xac nhan co toa do lech > 2 km
    td = o[(o.de_xuat == "khoi_phuc") | ((o.de_xuat == "xac_nhan") & (o.cach_toa_do_cu_km > 2)) | (o.de_xuat == "xac_nhan")]
    td = td.assign(khoa_ten=td.ten.map(bo_dau), sua_toa_do=(td.cach_toa_do_cu_km > 2) | (td.nhom_ra_soat == "bi_loai"))
    td[["khoa_ten", "ten", "vung_nhan", "lat_de_xuat", "lon_de_xuat", "vung_de_xuat", "sua_toa_do", "nguon_tim_thay",
        "wikidata", "de_xuat"]].to_csv(os.path.join(TQ, "ra_soat_tu_dong.csv"), index=False, encoding="utf-8-sig")
    tk = o.groupby(["nhom_ra_soat", "de_xuat"]).size()
    md = ["# Rà soát tự động có bằng chứng", "",
          "Mỗi điểm được tra ở 3 nguồn độc lập: Wikidata, OpenStreetMap (Nominatim), Overture. Một nguồn chỉ được tính là "
          "\"tìm thấy\" khi tên giống ≥ 0,85 (Overture ≥ 0,9) và tọa độ nằm trong vùng.", "",
          "| Nhóm | Đề xuất | Số điểm |", "|---|---|---|"] + [f"| {a} | {b} | {n} |" for (a, b), n in tk.items()] + [
          "", "Chi tiết từng điểm (nguồn tìm thấy, mã Wikidata / OSM, tọa độ đề xuất): `data_vn/toan_quoc/ra_soat_dia_diem.csv`.",
          "Các điểm `can_xem_tay` và `chua_xac_nhan` cần người kiểm tra."]
    open(os.path.join(HERE, "results", "ra_soat_dia_diem.md"), "w", encoding="utf-8").write("\n".join(md))
    print(tk.to_string())


if __name__ == "__main__":
    main()

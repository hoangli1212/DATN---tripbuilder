# -*- coding: utf-8 -*-
"""
TIM TOA DO CHO CAC DIEM APP CON THIEU (ra_soat_tay = van_khong_thay trong results/app_toan_quoc_diem_can_xem_tay.csv):
Wikidata khong co P625, Nominatim khong co dung ten. Toa do tour cua cac diem nay chep tu 1 ban ghi Overture chi co
nguon Meta (trang Facebook do nguoi dung tao) -> nhieu ban dat sai (vd 'Cong Vien Phu Dong Nha Trang' o Cam Ranh), nen
KHONG dung 1 nguon. Gom ung vien tu 3 nguon mo, doc lap:
  - overture : Overture Maps Places ban day du da tai (../overture_vn; CDLA-Permissive-2.0 / ODbL), ten chua tron ten
               diem, bo loai hinh thuong mai (cua hang, khach san, nha hang...).
  - osm      : OpenStreetMap qua Nominatim (<= 1 yeu cau / giay), tim theo PHAN TEN RIENG trong khung vung, ten ket qua
               chua phan ten rieng.
  - commons  : anh Wikimedia Commons co gan toa do, tim theo ten (co dau va khong dau); lay trung vi cum anh trong vung.
CHAP NHAN 1 toa do khi >= 2 NGUON KHAC NHAU nam trong 1 km (1,5 km voi doi cat / thung lung / lang / khu du lich - dien
tich rong) quanh ung vien osm / overture; toa do = ung vien osm neu co, nguoc lai ung vien overture. Khong du -> van bo.
Ra: data_vn/toan_quoc/toa_do_con_thieu.csv (ma_dd, lat, lon, nguon, chi tiet ung vien) - tao_dia_diem_toan_quoc_app.py
doc file nay nhu mot nguon xac nhan.
CHAY (tu thu muc tripbuilder):  python xu_ly/tim_toa_do_con_thieu.py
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
from ra_soat_dia_diem import F_CACHE, TQ, goi  # noqa: E402
from ra_soat_tay_app import TRA  # noqa: E402
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402

OV = os.path.join(HERE, "..", "overture_vn", "ov_vn_2026-09-23.1.parquet")
OUT = os.path.join(TQ, "toa_do_con_thieu.csv")
TU_CHUNG = (r"^(ben|khu du lich|lang du lich|cho dem|cho|chua|den|nha tho|cong vien|quang truong|ho|suoi|doi cat|doi|"
            r"bai da|bai|dao|thung lung man|thung lung|cau kinh|vuon trai cay|lang hoa|lang chai|lang)\s+")
THUONG_MAI = (r"store|shop|clinic|dental|hotel|resort|homestay|restaurant|cafe|coffee|hostel|real_estate|spa|salon|school|"
              r"bank|pharmacy|motel|guest|agency|service|dealer|repair|office|apartment|gym|bar$|food|tea|bakery|"
              r"accommodation|lodging|beauty|clothing|computer|phone|construction|company|furniture|grocery|printing|"
              r"advertising|massage|karaoke|supplier|distributor|travel_and_transportation|organization|government")
RONG = r"^(doi cat|thung lung|lang|khu du lich|vuon|bai)"


def loi(ten):
    """Phan ten rieng khong dau, vd 'Ben Ninh Kieu' -> 'ninh kieu' (giu nguyen neu con < 4 ky tu)."""
    t = bo_dau(ten).lower().strip()
    t2 = re.sub(TU_CHUNG, "", t)
    return t2 if len(t2) >= 4 else t


def commons(ten, la0, lo0, rk, cache):
    """Toa do anh Commons (File:) tim theo ten, trong ban kinh rk km quanh tam vung."""
    diem = []
    for q in dict.fromkeys([ten, bo_dau(ten)]):
        j = goi("https://commons.wikimedia.org/w/api.php", cache, f"cm:{q}", action="query", generator="search",
                gsrsearch=f'"{q}"', gsrnamespace=6, gsrlimit=50, prop="coordinates", format="json")
        for p in ((j or {}).get("query", {}).get("pages", {}) or {}).values():
            for c in p.get("coordinates", []):
                if km(la0, lo0, c["lat"], c["lon"]) <= rk:
                    diem.append((c["lat"], c["lon"], p.get("title", "")))
    return diem


def overpass(lc, la0, lo0, rk, cache):
    """OSM qua Overpass API: phan tu co ten (name / name:vi / name:en) chua phan ten rieng (khong phan biet dau qua bieu
    thuc chinh quy ky tu goc), trong ban kinh rk km quanh tam vung. Bo sung cho Nominatim (chi tra dung chuoi ten);
    van tinh la nguon "osm" (cung co so du lieu voi Nominatim, khong phai nguon doc lap)."""
    import urllib.parse
    import urllib.request
    k_ = f"op:{lc}|{la0:.3f},{lo0:.3f}"
    if k_ not in cache:
        # moi chu cai khong dau -> lop ky tu cac bien the co dau (vd 'a' -> [aàáảãạăằắẳẵặâầấẩẫậ])
        BIEN = {"a": "aàáảãạăằắẳẵặâầấẩẫậ", "e": "eèéẻẽẹêềếểễệ", "i": "iìíỉĩị", "o": "oòóỏõọôồốổỗộơờớởỡợ",
                "u": "uùúủũụưừứửữự", "y": "yỳýỷỹỵ", "d": "dđ"}
        rx = "".join(f"[{BIEN[c]}{BIEN[c].upper()}]" if c in BIEN else (f"[{c}{c.upper()}]" if c.isalpha() else c)
                     for c in lc)
        # ban kinh <= 25 km va chi khoa `name`: truy van khoa theo bieu thuc chinh quy / ban kinh lon bi qua thoi gian
        q = (f'[out:json][timeout:150];nwr(around:{int(min(rk, 25) * 1000)},{la0},{lo0})[name~"{rx}"];'
             "out center tags 50;")
        for lan in range(4):
            url = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
            try:
                req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                             headers={"User-Agent": "tripbuilder-luan-van/1.0 (do an tot nghiep)"})
                cache[k_] = json.loads(urllib.request.urlopen(req, timeout=200).read()).get("elements", [])
                break
            except Exception as e:                       # noqa: BLE001 - 429 / 502 / 504 khi may chu ban
                print(f"  overpass loi ({e}), thu lai", flush=True)
                time.sleep(10 * (lan + 1))
        time.sleep(2)
    diem = []
    for e in cache.get(k_) or []:
        la, lo = (e.get("lat"), e.get("lon")) if "lat" in e else (e.get("center", {}).get("lat"), e.get("center", {}).get("lon"))
        tg = e.get("tags", {})
        loai = next((f"{k}={tg[k]}" for k in ("tourism", "amenity", "leisure", "natural", "historic", "place", "shop",
                                                "building", "highway", "landuse") if k in tg), "")
        if la is not None and not re.search(THUONG_MAI, loai.split("=")[-1] if loai else ""):
            diem.append((la, lo, f"{tg.get('name')} [{loai}; {e['type']}/{e['id']}; Overpass]"))
    return diem


def main():
    can = pd.read_csv(os.path.join(HERE, "results", "app_toan_quoc_diem_can_xem_tay.csv"), encoding="utf-8-sig")
    can = can[can.ra_soat_tay == "van_khong_thay"]
    da_co = pd.read_csv(OUT, encoding="utf-8-sig") if os.path.exists(OUT) else None
    if "--overpass" in sys.argv and da_co is not None:   # chi tra them cho diem LAN TRUOC chua du 2 nguon
        can = can[can.ma_dd.isin(da_co.ma_dd[da_co.lat.isna()])]
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig").set_index("ten_vung")
    ov = pd.read_parquet(OV, columns=["id", "ten", "ten_vi", "ten_en", "loai", "tin_cay", "lat", "lon", "nguon"])
    ov["k"] = (ov.ten.fillna("") + " | " + ov.ten_vi.fillna("")).map(lambda s: bo_dau(s).lower())
    ov = ov[~ov.loai.fillna("").str.contains(THUONG_MAI)]
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    rows = []
    for r in can.itertuples():
        x = TRA.get(r.ma_dd)
        ten_tra = list(x[0]) if isinstance(x, tuple) else [r.ten]
        vung_tra = (x[1] if isinstance(x, tuple) and x[1] else None) or [r.vung]
        uv = []                                          # (nguon, lat, lon, mo ta)
        for v in vung_tra:
            la0, lo0, rk = vg.at[v, "lat"], vg.at[v, "lon"], vg.at[v, "ban_kinh_km"] * 1.5
            for t in ten_tra:
                tk = bo_dau(t).lower()
                o = ov[ov.k.str.contains(tk, regex=False)]
                o = o[km(la0, lo0, o.lat.to_numpy(), o.lon.to_numpy()) <= rk]
                uv += [("overture", a.lat, a.lon, f"{a.ten} [{a.loai}; {a.nguon}; tin cay {a.tin_cay:.2f}]")
                       for a in o.itertuples()]
                lc = loi(t)
                dla, dlo = rk / 111, rk / (111 * np.cos(np.radians(la0)))
                k_ = f"nm_loi:{lc}|{v}"
                moi = k_ not in cache
                j = goi("https://nominatim.openstreetmap.org/search", cache, k_, q=" ".join(t.split()[-len(lc.split()):]),
                        format="jsonv2", countrycodes="vn", limit=15, bounded=1, namedetails=1,
                        viewbox=f"{lo0 - dlo},{la0 + dla},{lo0 + dlo},{la0 - dla}", **{"accept-language": "vi"})
                if moi:
                    time.sleep(1.1)
                for a in j or []:
                    ten_a = " | ".join([a.get("name") or ""] + list((a.get("namedetails") or {}).values()))
                    if lc in bo_dau(ten_a).lower():
                        uv.append(("osm", float(a["lat"]), float(a["lon"]),
                                   f"{a.get('name')} [{a.get('category')}={a.get('type')}; "
                                   f"{a.get('osm_type')}/{a.get('osm_id')}]"))
                uv += [("commons", la, lo, tt) for la, lo, tt in commons(t, la0, lo0, rk, cache)]
                if "--overpass" in sys.argv:
                    uv += [("osm", la, lo, tt) for la, lo, tt in overpass(lc, la0, lo0, rk, cache)]
        json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        nguong = 1.5 if re.match(RONG, bo_dau(r.ten).lower()) else 1.0
        tot = None
        for u in uv:
            if u[0] == "commons":
                continue
            gan = {w[0] for w in uv if km(u[1], u[2], w[1], w[2]) <= nguong}
            diem_ = (len(gan), u[0] == "osm")
            if len(gan) >= 2 and (tot is None or diem_ > tot[0]):
                tot = (diem_, u, sorted(gan))
        o = dict(ma_dd=r.ma_dd, ten=r.ten, vung=r.vung, lat=np.nan, lon=np.nan, nguon="", ung_vien=len(uv),
                 chi_tiet="", cach_tour_km=np.nan)
        if tot:
            u = tot[1]
            o.update(lat=u[1], lon=u[2], nguon="+".join(tot[2]), chi_tiet=u[3],
                     cach_tour_km=round(float(km(r.latitude, r.longitude, u[1], u[2])), 2))
        rows.append(o)
        print(f"{r.ma_dd} {r.ten}: {len(uv)} ung vien -> {o['nguon'] or 'KHONG DU 2 NGUON'} {o['chi_tiet'][:70]} "
              f"(lech tour {o['cach_tour_km']} km)", flush=True)
        f_uv = os.path.join(TQ, "ung_vien_toa_do_con_thieu" + ("_overpass" if "--overpass" in sys.argv else "") + ".csv")
        pd.DataFrame(uv, columns=["nguon", "lat", "lon", "mo_ta"]).assign(ma_dd=r.ma_dd).to_csv(
            f_uv, mode="a" if rows[:-1] else "w", header=not rows[:-1], index=False, encoding="utf-8-sig")
    out = pd.DataFrame(rows)
    if "--overpass" in sys.argv:                         # chi GHI DE dong vua tra them; dong da tim duoc giu nguyen
        out = pd.concat([da_co[~da_co.ma_dd.isin(out.ma_dd)], out], ignore_index=True)
    out.to_csv(OUT, index=False, encoding="utf-8-sig")
    print("tim duoc:", out.lat.notna().sum(), "/", len(out))


if __name__ == "__main__":
    main()

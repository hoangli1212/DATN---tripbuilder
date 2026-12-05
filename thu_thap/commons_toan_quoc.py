# -*- coding: utf-8 -*-
"""
ANH CO TOA DO TREN WIKIMEDIA COMMONS quanh dia diem cua bo du lieu toan quoc -> hanh vi CA NHAN that (bo sung YFCC).

Nguon: Wikimedia Commons API (list=geosearch, prop=imageinfo + extmetadata), anh giay phep tu do (CC / PD) - ghi
ten tep de truy nguon. Chi lay ANH CHUP TU 2015 (YFCC da phu 2004-2014 -> khong trung lap).
  1. moi dia diem: tep anh (namespace 6) trong ban kinh 100 m (250 m cho cong vien / canh quan / thien nhien),
     cung quy uoc gan anh voi YFCC (tao_du_lieu_toan_quoc.py);
  2. thong tin tep (50 tep / lan): nguoi tai len, tac gia (Artist), thoi diem chup (DateTimeOriginal), toa do;
  3. NGUOI = tac gia (Artist, bo HTML) neu co, nguoc lai nguoi tai len; bo tai khoan bot (ten chua 'bot').
Ra: data_vn/toan_quoc/commons_anh.csv (pageid, tep, nguoi, chup_luc, lat, lon, ma_dd, giay_phep)
    data_vn/toan_quoc/_commons_cache.json (chay lai khong tai lai)
CHAY (tu thu muc tripbuilder):  python thu_thap/commons_toan_quoc.py
"""
import json
import os
import re
import sys
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
from tao_du_lieu_toan_quoc import NHOM_RONG  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (nghien cuu; python-requests)"}
F_CACHE = os.path.join(TQ, "_commons_cache.json")


def goi(**p):
    for lan in range(6):
        try:
            r = requests.post(API, data=dict(p, format="json"), headers=UA, timeout=(10, 60))
            if r.status_code in (429, 503):
                cho = int(r.headers.get("Retry-After", 0) or 0) or 60 * (lan + 1)
                print("   HTTP", r.status_code, "- doi", cho, "s", flush=True)
                time.sleep(cho)
                continue
            r.raise_for_status()
            time.sleep(1)
            return r.json()
        except requests.RequestException as e:
            print("   loi:", e, flush=True)
            time.sleep(15)
    raise RuntimeError("Commons khong tra loi")


def sach(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(x or ""))).strip()


def main():
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig")
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    # ---- 1. geosearch quanh tung dia diem
    for i, r in enumerate(dd.itertuples()):
        bk = 250 if r.nhom in NHOM_RONG else 100
        k = f"gs:{r.latitude:.5f},{r.longitude:.5f},{bk}"
        if k in cache:
            continue
        j = goi(action="query", list="geosearch", gscoord=f"{r.latitude}|{r.longitude}", gsradius=bk, gslimit=500,
                gsnamespace=6)
        cache[k] = [x["pageid"] for x in j.get("query", {}).get("geosearch", [])]
        if i % 50 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
            print(f"  geosearch {i}/{len(dd)}  tep {len({p for v in cache.values() if isinstance(v, list) for p in v})}",
                  flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
    # ---- 2. thong tin tep
    tep_cua = {}
    for r in dd.itertuples():
        bk = 250 if r.nhom in NHOM_RONG else 100
        for p in cache.get(f"gs:{r.latitude:.5f},{r.longitude:.5f},{bk}", []):
            tep_cua.setdefault(p, int(r.ma_dd))                       # tep gan nhieu diem -> diem dau tien (it gap)
    can = [p for p in tep_cua if f"ii:{p}" not in cache]
    for s in range(0, len(can), 50):
        j = goi(action="query", pageids="|".join(map(str, can[s:s + 50])), prop="imageinfo|coordinates",
                iiprop="user|timestamp|extmetadata", iiextmetadatafilter="DateTimeOriginal|Artist|LicenseShortName")
        for p, v in j.get("query", {}).get("pages", {}).items():
            ii = (v.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            c = (v.get("coordinates") or [{}])[0]
            cache[f"ii:{p}"] = dict(tep=v.get("title", ""), user=ii.get("user", ""),
                                    artist=sach(em.get("Artist", {}).get("value")),
                                    chup=sach(em.get("DateTimeOriginal", {}).get("value")),
                                    lic=sach(em.get("LicenseShortName", {}).get("value")), lat=c.get("lat"), lon=c.get("lon"))
        if s % 1000 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
            print(f"  thong tin tep {s}/{len(can)}", flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
    # ---- 2b. tep chua co toa do CHINH (nhieu anh chi co toa do may anh) -> lay moi loai toa do (coprimary=all)
    can = [p for p in tep_cua if (cache.get(f"ii:{p}") or {}).get("lat") is None and f"co:{p}" not in cache]
    for s in range(0, len(can), 50):
        j = goi(action="query", pageids="|".join(map(str, can[s:s + 50])), prop="coordinates", coprimary="all",
                colimit="max")
        for p in can[s:s + 50]:
            cs = j.get("query", {}).get("pages", {}).get(str(p), {}).get("coordinates") or []
            cache[f"co:{p}"] = [cs[0]["lat"], cs[0]["lon"]] if cs else None
        if s % 1000 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
            print(f"  toa do bo sung {s}/{len(can)}", flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"))
    for p in tep_cua:
        x, co = cache.get(f"ii:{p}"), cache.get(f"co:{p}")
        if x and x.get("lat") is None and co:
            x["lat"], x["lon"] = co
    # ---- 3. loc
    rows = []
    for p, m in tep_cua.items():
        x = cache.get(f"ii:{p}")
        if not x:
            continue
        t = pd.to_datetime(re.sub(r"^(\d{4}):(\d{2}):(\d{2})", r"\1-\2-\3", x["chup"][:19]), errors="coerce")
        nguoi = x["artist"] if 2 <= len(x["artist"]) <= 80 else x["user"]
        if pd.isna(t) or t.year < 2015 or t > pd.Timestamp.now() or re.search(r"bot\b", x["user"].lower()):
            continue
        rows.append(dict(pageid=int(p), tep=x["tep"], nguoi=nguoi, nguoi_tai_len=x["user"], chup_luc=t,
                         lat=x["lat"], lon=x["lon"], ma_dd=m, giay_phep=x["lic"]))
    a = pd.DataFrame(rows)
    a.to_csv(os.path.join(TQ, "commons_anh.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: {len(tep_cua)} tep quanh dia diem -> {len(a)} anh chup tu 2015 co thoi diem chup; "
          f"{a.nguoi.nunique() if len(a) else 0} nguoi; {a.ma_dd.nunique() if len(a) else 0} dia diem")


if __name__ == "__main__":
    main()

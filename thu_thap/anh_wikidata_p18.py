# -*- coding: utf-8 -*-
"""
ANH DAI DIEN CHO DIEM APP tu WIKIDATA P18 (thuoc tinh "hinh anh" cua chinh thuc the Wikidata) - bo sung cho cach gan anh
Commons theo toa do + ten tep (ung_dung/kham_pha.py, KhamPha._anh: chi ~1/4 diem co anh, ghi_chu_han_che.md muc 55).
P18 la anh do cong dong Wikidata chon cho DUNG thuc the -> khong co loi "anh gan nhat la mon an / toa nha ben canh".

Ma Wikidata cua diem app: cot `wikidata` cua data_vn/toan_quoc/dia_diem_day_du.csv theo ma_dd, uu tien ma da ra soat
tay / ra soat toa do (ra_soat_tay_app.csv, ra_soat_toa_do_app.csv - ma dung de lay toa do app).
Thong tin tep (tac gia, giay phep): Commons API prop=imageinfo&iiprop=extmetadata; CHI nhan giay phep mo (CC / PD).
Ra: data_vn/toan_quoc/anh_p18.csv (ma_dd, qid, tep, tac_gia, giay_phep); cache rieng _p18_cache.json.
CHAY (tu thu muc tripbuilder):  python thu_thap/anh_wikidata_p18.py
"""
import json
import os
import re
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
UA = {"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (nghien cuu; python-requests)"}
F_CACHE = os.path.join(TQ, "_p18_cache.json")


def goi(url, cache, khoa, **p):
    if khoa in cache:
        return cache[khoa]
    for lan in range(4):
        try:
            r = requests.get(url, params=p, headers=UA, timeout=60)
            if r.status_code == 429:
                time.sleep(int(r.headers.get("Retry-After", 0) or 0) or 30)
                continue
            r.raise_for_status()
            cache[khoa] = r.json()
            time.sleep(0.5)
            return cache[khoa]
        except requests.RequestException:
            time.sleep(5 * (lan + 1))
    return None


def sach(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(x or ""))).strip()


def main():
    app = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8-sig")
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig", usecols=["ma_dd", "wikidata"])
    qid = dict(zip(dd.ma_dd, dd.wikidata))
    for f in ("ra_soat_toa_do_app.csv", "ra_soat_tay_app.csv"):           # sau ghi de truoc (ra soat tay uu tien)
        r = pd.read_csv(os.path.join(TQ, f), encoding="utf-8-sig")
        r = r[r.wikidata.fillna("").str.match(r"^Q\d+$") & r.de_xuat.isin(["xac_nhan", "sua"])]
        qid.update(dict(zip(r.ma_dd, r.wikidata)))
    ma = sorted({int(m) for m in app.ma_dd if m == m and int(m) >= 0})
    q_ma = {m: qid[m] for m in ma if isinstance(qid.get(m), str) and re.match(r"^Q\d+$", qid[m])}
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    qs = sorted(set(q_ma.values()))
    p18 = {}
    for s in range(0, len(qs), 50):
        j = goi("https://www.wikidata.org/w/api.php", cache, "wd:" + "|".join(qs[s:s + 50]), action="wbgetentities",
                ids="|".join(qs[s:s + 50]), props="claims", format="json")
        for q, e in ((j or {}).get("entities") or {}).items():
            c = (e.get("claims") or {}).get("P18") or []
            # uu tien anh xep hang "preferred", roi anh dau tien
            c = sorted(c, key=lambda x: x.get("rank") != "preferred")
            v = next((x["mainsnak"].get("datavalue", {}).get("value") for x in c if x.get("rank") != "deprecated"), None)
            if v:
                p18[q] = "File:" + v
    teps = sorted(set(p18.values()))
    meta = {}
    for s in range(0, len(teps), 50):
        j = goi("https://commons.wikimedia.org/w/api.php", cache, "cm:" + "|".join(teps[s:s + 50]), action="query",
                titles="|".join(teps[s:s + 50]), prop="imageinfo", iiprop="extmetadata", format="json")
        q_ = (j or {}).get("query") or {}
        doi = {x["to"]: x["from"] for x in q_.get("normalized", [])}
        for p in (q_.get("pages") or {}).values():
            em = ((p.get("imageinfo") or [{}])[0]).get("extmetadata") or {}
            gp = sach(em.get("LicenseShortName", {}).get("value"))
            meta[doi.get(p.get("title"), p.get("title"))] = (sach(em.get("Artist", {}).get("value")) or "không rõ", gp)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    rows = []
    for m, q in q_ma.items():
        t = p18.get(q)
        if not t or t not in meta:
            continue
        tg, gp = meta[t]
        if not re.match(r"^(CC|Public domain|PD)", gp, re.I):          # chi giay phep mo
            continue
        rows.append(dict(ma_dd=m, qid=q, tep=t, tac_gia=tg, giay_phep=gp))
    out = pd.DataFrame(rows, columns=["ma_dd", "qid", "tep", "tac_gia", "giay_phep"])
    out.to_csv(os.path.join(TQ, "anh_p18.csv"), index=False, encoding="utf-8-sig")
    print(f"diem app {len(ma)}, co ma Wikidata {len(q_ma)}, co P18 {sum(q in p18 for q in q_ma.values())}, "
          f"giay phep mo -> {len(out)}")


if __name__ == "__main__":
    main()

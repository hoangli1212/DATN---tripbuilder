# -*- coding: utf-8 -*-
"""
THUC THE WIKIDATA O VIET NAM CO TOA DO (P17 = Q881, P625) -> nguon DANH MUC MO va TIN HIEU NOI TIENG cho dia diem chua
co trong tour (xu_ly/mo_rong_danh_muc.py).

Nguon: Wikidata (CC0). Hai buoc, co cache (chay lai khong tai lai):
  1. SPARQL nhe (1 truy van): ma thuc the, toa do, so lien ket wiki (wikibase:sitelinks);
  2. API wbgetentities (50 thuc the / lan, nghi giua cac lan): nhan vi / en, lien ket viwiki / enwiki / Wikivoyage,
     anh P18, di san P1435, the loai Commons P373, loai P31; nhan tieng Anh cua cac loai.
  (Loc theo khoang ma Q trong SPARQL lam may chu quet toan bo -> 504, nen khong dung.)
Ra: data_vn/toan_quoc/wikidata_vn_poi.csv  (1 dong / thuc the)
    data_vn/toan_quoc/wikidata_vn_loai.csv (1 dong / cap thuc the - loai, kem nhan loai)
CHAY (tu thu muc tripbuilder):  python thu_thap/wikidata_vn_poi.py
"""
import json
import os
import time

import pandas as pd
import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
CACHE = os.path.join(TQ, "_wikidata_vn_cache.json")
SPARQL = "https://query.wikidata.org/sparql"
API = "https://www.wikidata.org/w/api.php"
UA = "TripBuilderDoAnTotNghiep/1.0 (nghien cuu, goi theo lo, co cache)"
Q = """SELECT ?i ?lat ?lon ?sl WHERE {
  ?i wdt:P17 wd:Q881; p:P625/psv:P625 [wikibase:geoLatitude ?lat; wikibase:geoLongitude ?lon]; wikibase:sitelinks ?sl.
}"""
Q_LOAI = """SELECT ?i ?t WHERE { ?i wdt:P17 wd:Q881; wdt:P625 ?c; wdt:P31 ?t. }"""
Q_DI_SAN = """SELECT DISTINCT ?i WHERE { ?i wdt:P17 wd:Q881; wdt:P625 ?c; wdt:P1435 ?h. }"""
# TEN DON VI HANH CHINH (xa, phuong, thi tran, huyen, quan, thi xa, thanh pho, tinh): nut ung vien co ten TRUNG dia danh
# hanh chinh (vd Overture 'Ly Son', 'Yen Minh' gan nhan historic_site) khong phai diem tham quan (xu_ly/mo_rong_danh_muc.py)
LOAI_HANH_CHINH = ["Q2389082", "Q687188", "Q1070942", "Q2582669", "Q2112349", "Q12357832", "Q3249005", "Q6644510",
                   "Q2824648", "Q1381899", "Q137325529", "Q134999516", "Q486972", "Q515", "Q1549591", "Q902814"]
Q_HANH_CHINH = """SELECT DISTINCT ?l WHERE { VALUES ?c { %s } ?i wdt:P17 wd:Q881; wdt:P31 ?c; rdfs:label ?l.
  FILTER(LANG(?l) = "vi" || LANG(?l) = "en") }""" % " ".join("wd:" + c for c in LOAI_HANH_CHINH)
# LOAI DU LICH (P31) - chi lay chi tiet cho thuc the thuoc cac loai nay hoac co xep hang di san (P1435); bo don vi hanh
# chinh, song, kenh, khach san, truong hoc, nha may... (xem danh sach loai pho bien nhat: 35.642 cap thuc the - loai)
LOAI_DU_LICH = {
    "Q8502": "nui", "Q54050": "nui", "Q207326": "nui", "Q46831": "nui", "Q740445": "nui", "Q133056": "deo",
    "Q23442": "dao", "Q1402592": "dao", "Q33837": "dao", "Q42523": "dao", "Q34763": "ban_dao", "Q185113": "mui",
    "Q40080": "bien", "Q187223": "dam_pha", "Q39594": "vinh", "Q17018380": "vinh", "Q23397": "ho", "Q131681": "ho",
    "Q35509": "hang", "Q2232001": "hang", "Q34038": "thac", "Q695793": "thac", "Q39816": "thung_lung", "Q4421": "rung",
    "Q46169": "vuon_quoc_gia", "Q122395435": "vuon_quoc_gia", "Q179049": "bao_ton", "Q158454": "bao_ton",
    "Q22698": "cong_vien", "Q22746": "cong_vien", "Q174782": "quang_truong",
    "Q10748583": "chua", "Q5393308": "chua", "Q44539": "den", "Q199451": "chua", "Q842402": "den", "Q618618": "van_mieu",
    "Q4161959": "dinh", "Q16970": "nha_tho", "Q2977": "nha_tho", "Q56242215": "nha_tho",
    "Q33506": "bao_tang", "Q24354": "nha_hat", "Q839954": "khao_co", "Q109607": "khao_co", "Q4989906": "tuong_niem",
    "Q88291": "thanh_co", "Q1785071": "thanh_co", "Q16560": "cung_dien", "Q381885": "lang_mo", "Q53060": "cong",
    "Q330284": "cho", "Q37654": "cho", "Q532": "lang", "Q570116": "diem_du_lich", "Q2065736": "di_san",
}


def lay(url, params, thu=8):
    for k in range(thu):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": UA}, timeout=180)
            if r.status_code == 200:
                return r.json()
            cho = int(r.headers.get("Retry-After", "0") or 0) or 15 * (k + 1)   # 429: ton trong Retry-After
            print("  HTTP", r.status_code, "- doi", cho, "s", flush=True)
            time.sleep(cho)
            continue
        except (requests.RequestException, ValueError) as e:
            print("  loi", type(e).__name__, flush=True)
        time.sleep(15 * (k + 1))
    raise RuntimeError("Wikidata khong tra loi: " + url)


def main():
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    luu = lambda: json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)  # noqa: E731
    if "sparql" not in cache:
        t = time.time()
        b = lay(SPARQL, {"query": Q, "format": "json"})["results"]["bindings"]
        cache["sparql"] = [[x["i"]["value"].rsplit("/", 1)[-1], float(x["lat"]["value"]), float(x["lon"]["value"]),
                            int(x["sl"]["value"])] for x in b]
        luu()
        print(f"SPARQL: {len(cache['sparql'])} dong ({time.time() - t:.0f}s)", flush=True)
    for khoa, q_ in (("p31", Q_LOAI), ("di_san", Q_DI_SAN)):
        if khoa not in cache:
            b = lay(SPARQL, {"query": q_, "format": "json"})["results"]["bindings"]
            cache[khoa] = [[x["i"]["value"].rsplit("/", 1)[-1]] + ([x["t"]["value"].rsplit("/", 1)[-1]] if "t" in x else [])
                           for x in b]
            luu()
            print(f"SPARQL {khoa}: {len(cache[khoa])} dong", flush=True)
    co_so = {}
    for q, lat, lon, sl in cache["sparql"]:
        co_so.setdefault(q, (lat, lon, sl))                 # thuc the nhieu toa do: lay toa do dau
    p31 = {}
    for q, t in cache["p31"]:
        p31.setdefault(q, []).append(t)
    di_san = {x[0] for x in cache["di_san"]}
    # CHI thuc the thuoc loai du lich hoac co xep hang di san
    ma = sorted(q for q in co_so if q in di_san or any(t in LOAI_DU_LICH for t in p31.get(q, [])))
    tt = cache.setdefault("thuc_the", {})
    con = [q for q in ma if q not in tt]
    print(f"{len(ma)} thuc the; con {len(con)} chua co chi tiet", flush=True)
    for i in range(0, len(con), 50):
        lo = con[i:i + 50]
        d = lay(API, dict(action="wbgetentities", ids="|".join(lo), format="json", languages="vi|en",
                          props="labels|sitelinks|claims"))
        for q in lo:
            e = d.get("entities", {}).get(q, {})
            cl, sl = e.get("claims", {}), e.get("sitelinks", {})
            gt = lambda p: [c["mainsnak"].get("datavalue", {}).get("value") for c in cl.get(p, [])]  # noqa: E731
            tt[q] = dict(vi=e.get("labels", {}).get("vi", {}).get("value"), en=e.get("labels", {}).get("en", {}).get("value"),
                         viwiki=int("viwiki" in sl), enwiki=int("enwiki" in sl),
                         voy=int(any(k.endswith("wikivoyage") for k in sl)),
                         anh=int(bool(gt("P18"))), di_san=int(bool(gt("P1435"))), commons=int(bool(gt("P373"))),
                         loai=[v["id"] for v in gt("P31") if isinstance(v, dict) and "id" in v])
        luu()                                               # luu moi lo: bi ngat giua chung khong mat
        if (i // 50) % 10 == 0:
            print(f"  chi tiet {i + len(lo)}/{len(con)}", flush=True)
        time.sleep(1.5)
    luu()
    # nhan tieng Anh cua cac loai
    nl = cache.setdefault("nhan_loai", {})
    loai_can = sorted({c for x in tt.values() for c in x["loai"]} - set(nl))
    for i in range(0, len(loai_can), 50):
        d = lay(API, dict(action="wbgetentities", ids="|".join(loai_can[i:i + 50]), format="json", languages="en",
                          props="labels"))
        for c in loai_can[i:i + 50]:
            nl[c] = d.get("entities", {}).get(c, {}).get("labels", {}).get("en", {}).get("value")
        time.sleep(1.5)
    luu()
    nhom_wd = lambda q: next((LOAI_DU_LICH[t] for t in tt[q]["loai"] if t in LOAI_DU_LICH), "di_san")  # noqa: E731
    poi = pd.DataFrame([dict(wikidata=q, ten_vi=tt[q]["vi"], ten_en=tt[q]["en"], lat=co_so[q][0], lon=co_so[q][1],
                             so_lien_ket=co_so[q][2], co_viwiki=tt[q]["viwiki"], co_enwiki=tt[q]["enwiki"],
                             co_wikivoyage=tt[q]["voy"], co_anh=tt[q]["anh"], di_san=tt[q]["di_san"],
                             co_commons=tt[q]["commons"], nhom_wd=nhom_wd(q)) for q in ma if q in tt])
    loai = pd.DataFrame([dict(wikidata=q, loai=c, ten_loai=nl.get(c)) for q in ma if q in tt for c in tt[q]["loai"]])
    if "hanh_chinh" not in cache:
        b = lay(SPARQL, {"query": Q_HANH_CHINH, "format": "json"})["results"]["bindings"]
        cache["hanh_chinh"] = sorted({x["l"]["value"] for x in b})
        luu()
    pd.DataFrame({"ten": cache["hanh_chinh"]}).to_csv(os.path.join(TQ, "wikidata_vn_hanh_chinh.csv"), index=False,
                                                      encoding="utf-8-sig")
    poi.to_csv(os.path.join(TQ, "wikidata_vn_poi.csv"), index=False, encoding="utf-8-sig")
    loai.to_csv(os.path.join(TQ, "wikidata_vn_loai.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: {len(poi)} thuc the, {len(loai)} cap (thuc the, loai), {len(nl)} loai")


if __name__ == "__main__":
    main()

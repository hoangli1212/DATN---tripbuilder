# -*- coding: utf-8 -*-
"""
BAI WIKIPEDIA (vi, en) CHO DIA DIEM CUA BO DU LIEU TOAN QUOC (data_vn/toan_quoc/dia_diem.csv).

Chi dung API chinh thuc (Wikidata wbgetentities, MediaWiki query), noi dung CC BY-SA 4.0 - ghi nguon url tung bai.
GOI THEO LO de khong qua tai may chu Wikimedia (lan dau goi tung bai bi HTTP 429 lien tuc):
  1. dia diem CO ma Wikidata -> sitelink viwiki / enwiki (50 ma / lan).
  2. dia diem CHUA co ma Wikidata -> tra TEN (va ten khac) nhu TIEU DE bai vi.wikipedia (50 tieu de / lan, theo
     chuyen huong); CHI nhan khi bai co toa do cach dia diem <= 5 km (tranh nham noi cung ten o tinh khac) va khong
     phai trang dinh huong.
  3. noi dung: PHAN MO DAU bai (exintro, van ban thuong; 20 bai / lan) - phan mo ta dia diem chinh cua bai.
Ra: data_vn/toan_quoc/wikipedia_dia_diem.jsonl  {ma_dd, ten, vung, trang (vi/en), tieu_de, url, cach, noi_dung}
    data_vn/toan_quoc/_wiki_cache.json (chay lai khong tai lai)
CHAY (tu thu muc tripbuilder):  python thu_thap/wiki_toan_quoc.py
"""
import json
import os
import sys
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
from tao_du_lieu_toan_quoc import km  # noqa: E402

UA = {"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (nghien cuu; python-requests)"}
F_CACHE = os.path.join(TQ, "_wiki_cache.json")


def goi(url, **p):
    for lan in range(6):
        try:
            r = requests.post(url, data=dict(p, format="json"), headers=UA, timeout=(10, 60))
            if r.status_code in (429, 503):                       # ton trong Retry-After cua Wikimedia
                cho = int(r.headers.get("Retry-After", 0) or 0) or 60 * (lan + 1)
                print("   HTTP", r.status_code, "- doi", cho, "s", flush=True)
                time.sleep(cho)
                continue
            r.raise_for_status()
            time.sleep(2)
            return r.json()
        except requests.RequestException as e:
            print("   loi:", e, flush=True)
            time.sleep(15)
    raise RuntimeError("Wikimedia khong tra loi")


def tra_tieu_de(trang, tieu_de):
    """{tieu_de_goc: {title, lat, lon, dinh_huong}} cho cac trang TON TAI (theo chuyen huong)."""
    out = {}
    for s in range(0, len(tieu_de), 50):
        lo = tieu_de[s:s + 50]
        j = goi(f"https://{trang}.wikipedia.org/w/api.php", action="query", titles="|".join(lo), redirects=1,
                prop="coordinates|pageprops", ppprop="disambiguation", colimit="max")
        q = j.get("query", {})
        doi = {x["from"]: x["to"] for x in q.get("normalized", []) + q.get("redirects", [])}
        trang_ = {p["title"]: p for p in q.get("pages", {}).values() if "missing" not in p and "invalid" not in p}
        for t in lo:
            t2 = doi.get(doi.get(t, t), doi.get(t, t))
            p = trang_.get(t2)
            if p:
                c = (p.get("coordinates") or [{}])[0]
                out[t] = dict(title=p["title"], lat=c.get("lat"), lon=c.get("lon"),
                              dinh_huong="disambiguation" in p.get("pageprops", {}))
        print(f"   tra tieu de {trang}: {min(s + 50, len(tieu_de))}/{len(tieu_de)}", flush=True)
    return out


def mo_dau(trang, tieu_de):
    out = {}
    for s in range(0, len(tieu_de), 20):
        lo = tieu_de[s:s + 20]
        j = goi(f"https://{trang}.wikipedia.org/w/api.php", action="query", titles="|".join(lo), prop="extracts",
                exintro=1, explaintext=1, exlimit=20, redirects=1)
        for p in j.get("query", {}).get("pages", {}).values():
            if p.get("extract"):
                out[p["title"]] = p["extract"].strip()
        print(f"   mo dau {trang}: {min(s + 20, len(tieu_de))}/{len(tieu_de)}", flush=True)
    return out


def main():
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    # ---- 1. sitelink tu Wikidata
    q_all = sorted({q for qs in dd.wikidata for q in str(qs).split(";") if q.startswith("Q")})
    can = [q for q in q_all if f"sl:{q}" not in cache]
    for s in range(0, len(can), 50):
        j = goi("https://www.wikidata.org/w/api.php", action="wbgetentities", ids="|".join(can[s:s + 50]),
                props="sitelinks", sitefilter="viwiki|enwiki")
        for q in can[s:s + 50]:
            sl = j.get("entities", {}).get(q, {}).get("sitelinks", {})
            cache[f"sl:{q}"] = {k[:2]: v["title"] for k, v in sl.items()}
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    # ---- 2. tra ten nhu tieu de (dia diem khong co sitelink vi)
    bai = []                                                          # (ma_dd, trang, tieu_de, cach)
    tra = {}
    for r in dd.itertuples():
        sl = {}
        for q in [x for x in str(r.wikidata).split(";") if x.startswith("Q")][:1]:
            sl = cache.get(f"sl:{q}", {})
        for trang, td in sl.items():
            bai.append((r.ma_dd, trang, td, "wikidata"))
        if "vi" not in sl:
            ten = [r.ten] + [x.strip() for x in str(r.ten_khac).split("|") if len(x.strip()) >= 4][:4]
            tra[r.ma_dd] = list(dict.fromkeys(t[:1].upper() + t[1:] for t in ten))
    can = sorted({t for ts in tra.values() for t in ts if f"td:{t}" not in cache})
    kq = tra_tieu_de("vi", can) if can else {}
    for t in can:
        cache[f"td:{t}"] = kq.get(t)                                  # None = khong co trang
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    vi_tri = dd.set_index("ma_dd")
    n_tim = 0
    for m, ts in tra.items():
        la, lo = vi_tri.at[m, "latitude"], vi_tri.at[m, "longitude"]
        for t in ts:
            p = cache.get(f"td:{t}")
            if p and not p["dinh_huong"] and p["lat"] is not None and km(la, lo, p["lat"], p["lon"]) <= 5:
                bai.append((m, "vi", p["title"], "tim_ten"))
                n_tim += 1
                break
    # ---- 3. phan mo dau bai
    for trang in ("vi", "en"):
        can = sorted({td for _, tr, td, _ in bai if tr == trang and f"md:{trang}:{td}" not in cache})
        kq = mo_dau(trang, can) if can else {}
        for td in can:
            cache[f"md:{trang}:{td}"] = kq.get(td)
        json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    out, vu = [], set()
    for m, trang, td, cach in bai:
        nd = cache.get(f"md:{trang}:{td}")
        if not nd or len(nd) < 100 or (m, trang) in vu:
            continue
        vu.add((m, trang))
        out.append(dict(ma_dd=int(m), ten=vi_tri.at[m, "ten"], vung=vi_tri.at[m, "vung"], trang=trang, tieu_de=td,
                        url=f"https://{trang}.wikipedia.org/wiki/" + td.replace(" ", "_"), cach=cach, noi_dung=nd))
    with open(os.path.join(TQ, "wikipedia_dia_diem.jsonl"), "w", encoding="utf-8") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    o = pd.DataFrame(out)
    print(f"XONG: {len(o)} bai, {o.ma_dd.nunique()} dia diem ({o[o.trang == 'vi'].ma_dd.nunique()} co bai tieng Viet), "
          f"tim theo ten: {n_tim}; theo trang: {o.trang.value_counts().to_dict()}; "
          f"do dai mo dau trung vi {int(o.noi_dung.str.len().median())} ky tu")


if __name__ == "__main__":
    main()

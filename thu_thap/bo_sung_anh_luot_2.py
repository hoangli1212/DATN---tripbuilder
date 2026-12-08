# -*- coding: utf-8 -*-
"""
BO SUNG ANH LUOT 2 (07/12/2026) cho diem app VAN CHUA CO ANH sau thu_thap/bo_sung_anh_mo_ta.py (cach A-D).
Chi API chinh thuc Wikimedia (Wikidata + Commons), giay phep CC / Public domain, dung lai bo loc + khop ten cua A-D.
  W. Wikidata tim THEO TEN (wbsearchentities vi / en) -> thuc the co P625 cach diem <= 3 km (6 km thien nhien / cong vien)
     VA nhan / ten khac khop ten diem (Ten.khop chat) -> anh P18 + tep trong danh muc Commons P373 + tep Commons co
     'depicts' (P180) = thuc the. (Cong dong da gan anh cho DUNG thuc the -> khong can khop ten tep.)
  E. Commons tim theo TEN TIENG ANH ("Chua Mia" -> "Mia Pagoda") va ten khong dau: tep co toa do cach diem <= 3 / 6 km VA
     ten tep khop ten diem; tep khong toa do chi nhan khi ten tep chua NGUYEN ten diem (>= 3 tu) + ten vung.
Vao: thieu_anh.csv (k, ma_dd, ten, vung, nhom, lat, lon). Ra: anh_bo_sung_2.csv (cung cot anh_bo_sung.csv).
CHAY: python thu_thap/bo_sung_anh_luot_2.py <thieu_anh.csv> <ra.csv> <cache.json>
SAU DO: loc tay bang thu_thap/loc_anh_luot_2.py (danh sach loai da soat 07/12/2026) roi noi vao anh_bo_sung.csv.
Ket qua 07/12/2026: 58/350 diem co anh -> sau loc tay 49 diem, 106 anh. Cach W (Wikidata theo ten) thu 12 diem: 0 anh -> bo.
Diem van khong co anh that -> app dung ANH MINH HOA (dich_vu.anh_minh_hoa), giao dien ghi ro "Ảnh minh họa".
"""
import csv
import json
import math
import os
import re
import sys

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(GOC, "thu_thap"), os.path.join(GOC, "ung_dung")]
import bo_sung_anh_mo_ta as B  # noqa: E402
from kham_pha import TU_LOAI_DD  # noqa: E402

VAO, RA, CACHE = sys.argv[1:4]
B.UA = {"User-Agent": "tripbuilder-thesis-research/1.0"}
B.F_CACHE = os.path.abspath(CACHE)
if os.path.exists(B.F_CACHE):
    B._cache.update(json.load(open(B.F_CACHE, encoding="utf-8")))
B.nap_dia_danh()
WD_API = "https://www.wikidata.org/w/api.php"
THIEN_NHIEN = {"Thiên nhiên", "Công viên, hồ & cảnh quan"}
SO_ANH = 4
VUNG = pd.read_csv(os.path.join(B.TQ, "vung.csv"), encoding="utf-8-sig").set_index("ma_vung").ten_vung.to_dict()
_T = pd.read_csv(os.path.join(B.TQ, "tinh_thanh_34.csv"), encoding="utf-8-sig").fillna("")
NOI = {}                                  # ma vung -> ten vung + tinh moi / cu gan vung (bo dau, bo khoang trang)
for v, tv in VUNG.items():
    ds = re.split(r"[;|,–-]", tv)
    for x in _T[_T.vung_gan == v].itertuples():
        ds += [x.ten_ngan] + re.split(r"[;|,–-]", x.ten_cu)
    NOI[v] = {B.bo_dau(y).replace(" ", "") for y in ds if len(B.bo_dau(y).replace(" ", "")) >= 4}
NOI["tphcm"] = NOI.get("tphcm", set()) | {"saigon", "hochiminh"}
NOI["ha_noi"] = NOI.get("ha_noi", set()) | {"hanoi"}

# loai dia diem tieng Viet -> tieng Anh (ten tep Commons hay ghi tieng Anh)
LOAI_EN = [("thiền viện", "Monastery"), ("tu viện", "Monastery"), ("nhà thờ", "Church"), ("bảo tàng", "Museum"),
           ("công viên", "Park"), ("chùa", "Pagoda"), ("đền", "Temple"), ("miếu", "Temple"), ("đình", "Communal House"),
           ("lăng", "Tomb"), ("núi", "Mountain"), ("hòn", "Island"), ("đảo", "Island"), ("thác", "Waterfall"),
           ("chợ", "Market"), ("hồ", "Lake"), ("bãi", "Beach"), ("biển", "Beach"), ("cầu", "Bridge"), ("hang", "Cave"),
           ("động", "Cave"), ("đèo", "Pass"), ("sông", "River"), ("đầm", "Lagoon"), ("làng", "Village"),
           ("suối", "Stream"), ("mũi", "Cape"), ("vịnh", "Bay"), ("đồi", "Hill")]


def ten_anh(ten):
    """['Mia Pagoda', 'Mount Thi Vai', ...] tu ten tieng Viet co loai o dau."""
    t = re.sub(r"\s*\(.*?\)\s*", " ", ten).strip()
    tl = t.lower()
    for vi, en in LOAI_EN:
        if tl.startswith(vi + " "):
            phan = t[len(vi):].strip()
            pd_ = " ".join(w.capitalize() for w in B.bo_dau(phan).split())
            if not pd_:
                return []
            ra = [f"{pd_} {en}"]
            if en == "Mountain":
                ra.append(f"Mount {pd_}")
            return ra
    return []


def hop_le(tt):
    return (tt and str(tt.get("mime", "")).startswith("image/") and tt["mime"] != "image/svg+xml"
            and min(tt.get("w", 0), tt.get("h", 0)) >= 500
            and re.match(r"^(CC|Public domain|PD|CC0)", tt.get("giay_phep", ""), re.I))


def tep_tot(tep):
    return not B.TU_BO_TEP.search(B.bo_dau(tep[5:]))


def gia_tri(cl, p):
    ra = []
    for c in cl.get(p, []):
        v = ((c.get("mainsnak") or {}).get("datavalue") or {}).get("value")
        if v is not None:
            ra.append(v)
    return ra


def cach_w(r, ten, ban_kinh):
    """-> [(tep, kc_m, cach)]"""
    qid = {}
    for lang in ("vi", "en"):
        for q in dict.fromkeys([r.ten, re.sub(r"\s*\(.*?\)\s*", " ", r.ten).strip()]):
            j = B.goi(WD_API, f"wds:{lang}:{q}", action="wbsearchentities", search=q, language=lang, uselang=lang,
                      type="item", limit=10)
            for x in (j or {}).get("search", []):
                qid.setdefault(x["id"], None)
    if not qid:
        return []
    ids = list(qid)[:40]
    j = B.goi(WD_API, "wde:" + "|".join(ids), action="wbgetentities", ids="|".join(ids), props="claims|labels|aliases",
              languages="vi|en")
    tot = None
    for q, e in ((j or {}).get("entities") or {}).items():
        cl = e.get("claims") or {}
        toa = [v for v in gia_tri(cl, "P625") if isinstance(v, dict) and "latitude" in v]
        if not toa:
            continue
        kc = min(B.km(r.lat, r.lon, v["latitude"], v["longitude"]) for v in toa)
        if kc > ban_kinh:
            continue
        nhan = [x["value"] for x in (e.get("labels") or {}).values()] + \
               [a["value"] for ds in (e.get("aliases") or {}).values() for a in ds]
        if not any(ten.khop(n, chat=True) for n in nhan):
            continue
        if tot is None or kc < tot[1]:
            tot = (q, kc, cl)
    if tot is None:
        return []
    q, kc, cl = tot
    teps = ["File:" + v for v in gia_tri(cl, "P18") if isinstance(v, str)]
    for cat in [v for v in gia_tri(cl, "P373") if isinstance(v, str)][:1]:
        j = B.goi(B.COMMONS, f"cat:{cat}", action="query", list="categorymembers", cmtitle="Category:" + cat,
                  cmtype="file", cmlimit=40)
        teps += [x["title"] for x in (j or {}).get("query", {}).get("categorymembers", [])]
    j = B.goi(B.COMMONS, f"p180:{q}", action="query", list="search", srsearch=f"haswbstatement:P180={q}",
              srnamespace=6, srlimit=20)
    teps += [x["title"] for x in (j or {}).get("query", {}).get("search", [])]
    return [(t, round(kc * 1000), f"wikidata_tim_ten:{q}") for t in dict.fromkeys(teps)]


TT_CUOI = {}


def cach_e(r, ten, ban_kinh):
    hoi = ten_anh(r.ten) + [re.sub(r"\s*\(.*?\)\s*", " ", r.ten).strip()]
    teps = []
    for q in dict.fromkeys(hoi):
        j = B.goi(B.COMMONS, f"srch:{q}", action="query", list="search", srsearch=q, srnamespace=6, srlimit=30)
        teps += [x["title"] for x in (j or {}).get("query", {}).get("search", [])]
    teps = [t for t in dict.fromkeys(teps) if ten.khop(t[5:].rsplit(".", 1)[0])]
    if not teps:
        return []
    tt = B.thong_tin_tep(teps)
    TT_CUOI.update(tt)
    ra, khong_toa = [], []
    for t in teps:
        x = tt.get(t)
        if not x:
            continue
        if x.get("lat") is not None:
            kc = B.km(r.lat, r.lon, x["lat"], x["lon"])
            if kc <= ban_kinh:
                ra.append((t, round(kc * 1000), "commons_tim_ten_en"))
        elif ten.chua_nguyen(t) or any(" " + B.bo_dau(e) + " " in " " + B.bo_dau(t) + " " for e in ten_anh(r.ten)):
            khong_toa.append(t)
    # tep KHONG toa do: ten tep chua NGUYEN ten diem VA mo ta / danh muc / ten tep nhac tinh hoac vung cua diem
    for s_ in range(0, len(khong_toa), 50):
        lo = khong_toa[s_:s_ + 50]
        j = B.goi(B.COMMONS, "md:" + "|".join(lo), action="query", titles="|".join(lo), prop="imageinfo|categories",
                  iiprop="extmetadata", iiextmetadatafilter="ImageDescription|Categories", cllimit="max")
        q = (j or {}).get("query") or {}
        doi = {x["to"]: x["from"] for x in q.get("normalized", [])}
        for p in (q.get("pages") or {}).values():
            t = doi.get(p.get("title"), p.get("title"))
            md = ((p.get("imageinfo") or [{}])[0].get("extmetadata")) or {}
            chu = " ".join([t, B.sach_html((md.get("ImageDescription") or {}).get("value")),
                            str((md.get("Categories") or {}).get("value", ""))] + [c["title"] for c in p.get("categories", [])])
            gon = B.bo_dau(chu).replace(" ", "")
            if any(n in gon for n in NOI.get(r.vung, ())):
                ra.append((t, "", "commons_tim_ten_tinh"))
    return ra


def main():
    d = pd.read_csv(VAO, encoding="utf-8-sig")
    ra, co = [], 0
    for i, r in enumerate(d.itertuples(), 1):
        ban_kinh = 6.0 if r.nhom in THIEN_NHIEN else 3.0
        ten = B.Ten([r.ten], VUNG.get(r.vung, ""), TU_LOAI_DD)
        ung = cach_e(r, ten, ban_kinh)          # (cach W - Wikidata theo ten - thu 12 diem: 0 diem co them anh, bo)
        nhan = []
        if ung:
            tt = TT_CUOI
            for t, kc, cach in ung:
                x = tt.get(t)
                if hop_le(x) and tep_tot(t):
                    nhan.append(dict(ma_dd=int(r.ma_dd) if pd.notna(r.ma_dd) and r.ma_dd >= 0 else -1, ten=r.ten,
                                     vung=r.vung, tep=t, tac_gia=x["tac_gia"], giay_phep=x["giay_phep"],
                                     cach=cach, kc_m=kc))
                if len(nhan) >= SO_ANH:
                    break
        co += bool(nhan)
        ra += nhan
        print(f"[{i}/{len(d)}] {r.ten} ({r.vung}): {len(nhan)} anh" + (f" - {nhan[0]['cach']} {nhan[0]['tep'][:70]}" if nhan else ""),
              flush=True)
        if i % 25 == 0:
            B.luu_cache()
    B.luu_cache()
    with open(RA, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["ma_dd", "ten", "vung", "tep", "tac_gia", "giay_phep", "cach", "kc_m"])
        w.writeheader()
        w.writerows(ra)
    print(f"XONG: {co}/{len(d)} diem co them anh, {len(ra)} anh -> {RA}")


main()

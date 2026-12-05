# -*- coding: utf-8 -*-
"""
BO SUNG ANH + MO TA CHO DIEM APP CON THIEU (04/12/2026).

Truoc: 797 diem dang hien, 456 diem khong co anh nao, 492 diem khong co doan gioi thieu (kham_pha.KhamPha: anh tu
commons_anh.csv theo toa do + Wikidata P18; gioi thieu tu wikipedia_dia_diem.jsonl theo sitelink / dung tieu de).
Chi dung API chinh thuc cua Wikimedia (noi dung giay phep mo, ghi nguon tung muc); khong cao trang web.

ANH (diem co < 3 anh), moi cach deu phai qua kiem tra DUNG DIEM:
  A. danh muc Commons cua chinh thuc the Wikidata (P373) -> tep trong danh muc (cong dong da xep dung thuc the).
  B. anh dau bai Wikipedia (pageimages) cua bai da gan voi diem - chi nhan tep nam tren Commons (giay phep mo).
  C. Commons geosearch quanh toa do (1 km; 2,5 km voi thien nhien / cong vien) + ten tep trung ten rieng cua diem.
  D. Commons tim theo ten: ten tep trung ten rieng VA (toa do tep cach diem <= 3 km / 6 km thien nhien, hoac tep khong
     co toa do nhung ten tep chua NGUYEN ten diem + ten vung).
  Loai: svg, anh < 500 px, ban do / logo / so do / co / con dau; chi nhan giay phep CC / Public domain.
MO TA (diem chua co gioi thieu):
  E. Wikipedia (vi roi en) geosearch quanh toa do (2 km; 5 km thien nhien) - tieu de bai trung ten rieng cua diem.
  F. Wikipedia tim theo ten (vi roi en) - tieu de trung ten rieng VA bai co toa do cach diem <= 5 km (10 km thien nhien);
     bai khong toa do / trang dinh huong -> bo.
  G. Wikivoyage (en, vi): truong `content` cua muc liet ke {{see}}/{{do}} - ten giong >= 0,85 VA (cach <= 1 km neu
     muc co toa do, nguoc lai cung vung).
  Noi dung Wikipedia: phan mo dau bai (exintro, >= 100 ky tu); Wikivoyage: >= 60 ky tu.
Ra:  data_vn/toan_quoc/anh_bo_sung.csv      (ma_dd, ten, tep, tac_gia, giay_phep, cach, kc_m)
     data_vn/toan_quoc/mo_ta_bo_sung.jsonl  (ma_dd, ten, vung, nguon, trang, tieu_de, url, cach, noi_dung, giay_phep)
     cache: data_vn/toan_quoc/_bo_sung_cache.json (chay lai khong goi lai)
Diem ma_dd < 0 (diem them tinh / khong co trong danh muc goc) ghi ma_dd = -1, app ghep theo TEN.
CHAY (tu thu muc tripbuilder):  .venv/Scripts/python.exe thu_thap/bo_sung_anh_mo_ta.py
"""
import csv
import difflib
import json
import math
import os
import re
import sys
import time
import unicodedata
from urllib.parse import quote

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path[:0] = [os.path.join(GOC, "ung_dung"), os.path.join(GOC, "thu_thap")]
os.environ["KHAM_PHA_BO_SUNG"] = "0"        # tinh "da co" chi tu du lieu goc, khong tu ket qua lan truoc
UA = {"User-Agent": "tripbuilder-research/1.0 (educational, non-commercial)"}
F_CACHE = os.path.join(TQ, "_bo_sung_cache.json")
F_ANH = os.path.join(TQ, "anh_bo_sung.csv")
F_MO_TA = os.path.join(TQ, "mo_ta_bo_sung.jsonl")
COMMONS = "https://commons.wikimedia.org/w/api.php"
WD = "https://www.wikidata.org/w/api.php"
SO_ANH = 8
CAN_ANH = 3
THIEN_NHIEN = {"Thiên nhiên", "Công viên, hồ & cảnh quan"}
TU_BO_TEP = re.compile(r"\b(map|maps|ban do|locator|location|logo|flag|coat of arms|seal|plan|so do|diagram|icon|"
                       r"signature|chart|stamp|tem|banknote|poster)\b")
CHUNG = {"cho", "chua", "den", "cau", "bai", "bien", "ho", "nui", "pho", "cong", "vien", "bao", "tang", "nha", "tho",
         "khu", "du", "lich", "viet", "nam", "ha", "noi", "thanh", "song", "dao", "the", "of", "and", "in", "jpg", "jpeg",
         "png", "file", "img", "dsc", "webp", "tif", "tiff", "jpe"}

_cache = {}


def bo_dau(s):
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", str(s))           # ten tep viet dinh: "Hue DoiVongCanh" -> "Doi Vong Canh"
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in s if unicodedata.category(c) != "Mn")))


def tu(s):
    return set(re.findall(r"[a-z]{2,}", bo_dau(s)))


def km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(min(1.0, h)))


def goi(url, khoa, **p):
    """GET (POST khi tham so dai) co cache theo khoa; ton trong 429 / Retry-After; None neu loi han."""
    if khoa in _cache:
        return _cache[khoa]
    p = dict(p, format="json", maxlag=5)
    for lan in range(8):
        try:
            if sum(len(str(v)) for v in p.values()) > 1500:
                r = requests.post(url, data=p, headers=UA, timeout=(10, 60))
            else:
                r = requests.get(url, params=p, headers=UA, timeout=(10, 60))
            if r.status_code in (429, 503):
                cho = int(r.headers.get("Retry-After", 0) or 0) or 30 * (lan + 1)
                print("   HTTP", r.status_code, "- doi", cho, "s", flush=True)
                time.sleep(cho)
                continue
            r.raise_for_status()
            j = r.json()
            if j.get("error"):                     # maxlag / cirrussearch-too-busy... -> KHONG luu cache, doi roi thu lai
                print("   API:", j["error"].get("code"), "- doi", 20 * (lan + 1), "s", flush=True)
                time.sleep(20 * (lan + 1))
                continue
            _cache[khoa] = j
            time.sleep(1.0)
            if len(_cache) % 50 == 0:
                luu_cache()
            return j
        except (requests.RequestException, ValueError) as e:
            print("   loi:", str(e)[:120], flush=True)
            time.sleep(10 * (lan + 1))
    return None


def luu_cache():
    tam = F_CACHE + ".tmp"
    json.dump(_cache, open(tam, "w", encoding="utf-8"), ensure_ascii=False)
    os.replace(tam, F_CACHE)


# ------------------------------------------------------------------ khop ten
# tu CHUNG CHUNG khong chi ra dung 1 dia diem (vd "Nha tho Chanh Toa" co o nhieu tinh; "Cho Dem" o moi thanh pho)
TU_CHUNG_THEM = {"chanh", "toa", "dem", "lon", "nho", "moi", "quang", "truong", "trung", "tam", "hat", "cang", "ga",
                 "san", "bay", "cua", "khau", "te", "sai", "gon", "saigon", "old", "new", "great", "big", "small",
                 "central", "city", "town", "market", "night", "church", "cathedral", "bridge", "island", "street",
                 "square", "house", "tower", "hill", "river", "bay", "cave", "waterfall", "falls", "garden", "tomb"}
_TEN_DIA_DANH = []                          # cum ten tinh / vung (bo dau), dai truoc
# LOAI CONG TRINH (chu co dau / tieng Anh): ten diem va tieu de bai / ten tep deu co loai ma KHONG trung -> khac thuc the
# (lan chay thu: "Bien Cua Dai" -> bai "Cau Cua Dai", "Song Nhat Le" -> "Cau Nhat Le", "Nha co Binh Thuy" -> "Dinh Binh
# Thuy", "Nha tho chinh toa Ban Me Thuot" -> bai giao phan)
LOAI_CT = {"cau": r"cầu|bridge", "cho": r"chợ|market", "chua": r"chùa|pagoda",
           "den": r"đền|miếu|temple|shrine", "dinh": r"đình|communal house",
           "nha_tho": r"nhà thờ|church|cathedral|thánh đường|basilica",
           "giao_phan": r"diocese|giáo phận|tổng giáo phận|archdiocese", "nha_co": r"nhà cổ|old house|ancient house",
           "bien": r"biển|bãi|beach", "song": r"sông|river", "ho": r"hồ|lake",
           "nui": r"núi|mountain|mount", "deo": r"đèo|pass",
           "thac": r"thác|waterfall|falls", "hang": r"hang|động|cave|grotto",
           "bao_tang": r"bảo tàng|museum", "lang_mo": r"lăng|tomb|mausoleum",
           "cong_vien": r"công viên|park", "dao": r"đảo|hòn|island",
           "quang_truong": r"quảng trường|square", "hoi_quan": r"hội quán|assembly hall|meeting hall|congregation",
           "ham": r"hầm|địa đạo|tunnel", "doi": r"đồi|dune|dunes|hill", "khu_du_lich": r"khu du lịch|khu nghỉ dưỡng|resort",
           "thuong_mai": r"trung tâm thương mại|mall|plaza", "chung_cu": r"chung cư|apartment|apartments",
           # lan chay 05/12: "Vien Son" -> truong THPT, "Ngu Hanh Son" -> san bay quan su, "Thap Cham" / "Suoi Tien" -> nha
           # ga, "Dam Thi Nai" -> cang
           "truong_hoc": r"trường trung học|trường đại học|trường tiểu học|trường thpt|school|university|college",
           "san_bay": r"sân bay|airport|airfield|air facility|air base", "ga": r"ga|nhà ga|station",
           "cang": r"cảng|port|harbour|harbor", "dam": r"đầm|phá|lagoon",
           # bai ve DON VI HANH CHINH ("Kim Lien (phuong)", "Ngu Hanh Son (phuong)") - diem du lich khong bao gio la loai nay
           "hanh_chinh": r"\(phường\)|\(xã\)|\(quận\)|\(huyện\)|\(thị xã\)|\(thị trấn\)|\(thành phố\)|\(tỉnh\)|ward|"
                         r"commune|district|province"}


def loai_ct(s):
    s = unicodedata.normalize("NFC", str(s).lower()).replace("hồ chí minh", " ").replace("ho chi minh", " ")
    # s? : so nhieu tieng Anh (tunnels, caves, temples)
    return {k for k, r in LOAI_CT.items() if re.search(r"(?<!\w)(?:" + r + r")s?(?!\w)", s)}


def nap_dia_danh():
    """CUM TEN TINH / THANH (34 tinh moi + ten cu) va ten vung du lich -> bo ca CUM khoi ten diem truoc khi lay tu rieng
    (truoc: "Bao Tang Ba Ria Vung Tau" nhan anh doi bien vi tep ghi "Ba Ria - Vung Tau"). Bo theo CUM, khong theo tung
    am tiet: bo am tiet "hai" / "ben" / "chi" lam mat ca "Deo Hai Van", "Cho Ben Thanh", "Dia dao Cu Chi"."""
    t = pd.read_csv(os.path.join(TQ, "tinh_thanh_34.csv"), encoding="utf-8-sig").fillna("")
    v = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig").fillna("")
    cum = set()
    for s_ in list(t.ten_ngan) + list(t.ten_cu) + list(v.ten_vung) + ["Sài Gòn", "Saigon", "Hồ Chí Minh"]:
        for phan in re.split(r"[;|,–-]", str(s_)):
            p = bo_dau(re.sub(r"^(tỉnh|thành phố|tp\.?)\s+", "", phan.strip().lower()))
            if p:
                cum.add(p)
    _TEN_DIA_DANH.clear()
    _TEN_DIA_DANH.extend(sorted(cum, key=len, reverse=True))


def bo_dia_danh(s):
    """chuoi bo dau cua ten, da bo cac CUM ten tinh / vung."""
    s = " " + bo_dau(s) + " "
    for p in _TEN_DIA_DANH:
        s = s.replace(" " + p + " ", " ")
    return s


class Ten:
    """cac ten cua 1 diem -> tap tu rieng (bo tu chi loai dia diem, cum ten tinh / vung, tu chung chung)."""

    def __init__(self, ds_ten, ten_vung, tu_loai):
        self.ds = [t for t in dict.fromkeys(x.strip() for x in ds_ten if x and str(x).strip())]
        bo = tu_loai | CHUNG | TU_CHUNG_THEM
        vung = " " + bo_dau(ten_vung) + " "
        self.rieng = [(t, set(re.findall(r"[a-z]{2,}", bo_dia_danh(t).replace(vung, " "))) - bo) for t in self.ds]
        # ten nguyen ven (>= 2 tu, >= 7 ky tu) - vd "nha hat lon hai phong", "cau sai gon"
        # ... va co it nhat 1 tu KHONG chung chung (ten tinh tinh la rieng o day): "Nha Tho Chanh Toa" (co o nhieu tinh)
        # khong duoc khop nguyen ven
        chung_chung = tu_loai | CHUNG | TU_CHUNG_THEM
        self.nguyen = [" " + bo_dau(t) + " " for t in self.ds if len(bo_dau(t)) >= 7 and len(bo_dau(t).split()) >= 2
                       and tu(t) - chung_chung]
        self.nguyen_dai = [n for n in self.nguyen if len(n.split()) >= 3]
        self.loai = set().union(*[loai_ct(t) for t in self.ds]) if self.ds else set()

    def khop(self, tieu_de, chat=False):
        """diem khop (0 = khong): ten nguyen ven nam trong tieu de -> 10 + so tu; nguoc lai so tu rieng trung khi trung
        DU tu rieng (ten co <= 2 tu rieng) hoac >= 2/3 so tu rieng (va >= 2), co tu >= 3 chu.
        Loai cong trinh: ten tep anh -> chi loai khi hai ben co loai ma khong trung (ten tep thuong khong dau, hay ghi
        'District 1', 'Phuong 1'); chat=True (tieu de bai Wikipedia) -> moi loai cua tieu de phai la loai cua diem
        ("Khu du lich Song Hau" != "Song Hau", "Ham duong bo Deo Ngang" != "Deo Ngang", bai phuong / xa bi loai) va diem co
        loai thi tieu de cung phai co ("Toa Thuong Bac" != "Cong vien Thuong Bac")."""
        lt = loai_ct(tieu_de)
        if chat:
            if lt - self.loai or self.loai and not lt:
                return 0
        elif self.loai and lt - {"hanh_chinh"} and not self.loai & lt:
            return 0
        s = " " + bo_dau(tieu_de) + " "
        nguyen = [len(n.split()) for n in self.nguyen if n in s]
        if nguyen:
            return 10 + max(nguyen)
        tt = tu(tieu_de)
        tot = 0
        for _, r in self.rieng:
            if not r:
                continue
            chung = tt & r
            can = len(r) if len(r) <= 2 else max(2, math.ceil(len(r) * 2 / 3))
            if len(chung) >= can and any(len(w) >= 3 for w in chung):
                tot = max(tot, len(chung))
        return tot

    def chua_nguyen(self, tieu_de, dai=False):
        s = " " + bo_dau(tieu_de) + " "
        return any(n in s for n in (self.nguyen_dai if dai else self.nguyen))


def sach_html(s):
    return " ".join(re.sub(r"<[^>]+>", " ", str(s or "")).split())


# ------------------------------------------------------------------ thong tin tep Commons
def thong_tin_tep(teps):
    """{tep: dict(ok, w, h, mime, tac_gia, giay_phep, lat, lon)} - lo 50 tep."""
    ra = {}
    teps = sorted(set(teps))
    for s in range(0, len(teps), 50):
        lo = teps[s:s + 50]
        j = goi(COMMONS, "ii:" + "|".join(lo), action="query", titles="|".join(lo), prop="imageinfo|coordinates",
                iiprop="size|mime|extmetadata", iiextmetadatafilter="Artist|LicenseShortName", colimit="max")
        q = (j or {}).get("query") or {}
        doi = {x["to"]: x["from"] for x in q.get("normalized", [])}
        for p in (q.get("pages") or {}).values():
            t = doi.get(p.get("title"), p.get("title"))
            ii = (p.get("imageinfo") or [None])[0]
            if not ii or "missing" in p:
                continue
            md = ii.get("extmetadata") or {}
            c = (p.get("coordinates") or [{}])[0]
            ra[t] = dict(w=ii.get("width", 0), h=ii.get("height", 0), mime=ii.get("mime", ""),
                         tac_gia=sach_html((md.get("Artist") or {}).get("value"))[:120] or "Wikimedia Commons",
                         giay_phep=sach_html((md.get("LicenseShortName") or {}).get("value")) or "",
                         lat=c.get("lat"), lon=c.get("lon"))
    return ra


def tep_dung_duoc(t, i):
    if not i or not str(i["mime"]).startswith("image/") or i["mime"] == "image/svg+xml":
        return False
    if min(i["w"], i["h"]) < 500 or TU_BO_TEP.search(bo_dau(t[5:])):
        return False
    return bool(re.match(r"^(CC|Public domain|PD|CC0)", i["giay_phep"], re.I))


# ------------------------------------------------------------------ diem app
def diem_app():
    from kham_pha import TU_LOAI_DD, KhamPha
    from lap_lich_vn import BoLapLichVN
    b = BoLapLichVN()
    kp = KhamPha(b)
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig",
                     usecols=["ma_dd", "wikidata", "ten_khac", "vung"]).fillna("")
    qid = {int(m): str(q).split(";")[0] for m, q in zip(dd.ma_dd, dd.wikidata) if str(q).startswith("Q")}
    for f in ("ra_soat_toa_do_app.csv", "ra_soat_tay_app.csv"):
        r = pd.read_csv(os.path.join(TQ, f), encoding="utf-8-sig")
        r = r[r.wikidata.fillna("").str.match(r"^Q\d+$") & r.de_xuat.isin(["xac_nhan", "sua"])]
        qid.update({int(m): q for m, q in zip(r.ma_dd, r.wikidata)})
    ten_khac = {int(m): [x.strip() for x in str(t).split("|") if len(x.strip()) >= 4][:4] for m, t in zip(dd.ma_dd, dd.ten_khac)}
    vung_ds = {int(m): v for m, v in zip(dd.ma_dd, dd.vung)}
    hien = pd.read_csv(os.path.join(TQ, "ten_hien_thi.csv"), encoding="utf-8-sig")
    ten_hien = {(v, t): h for v, t, h in zip(hien.vung, hien.ten, hien.ten_hien_thi)}
    ten_vung = b.cp["ten_vung"].to_dict() if "ten_vung" in b.cp else {}
    ds = []
    for k, d in enumerate(b.dd):
        if k in b.loai_bo or d.get("an"):
            continue
        ma = int(float(d["ma_dd"]))
        wiki = kp.wiki_ma.get(ma) if ma >= 0 else kp.wiki_ten.get(d["ten"])
        ds.append(dict(ma_dd=ma, ten=d["ten"], vung=d["vung"], ten_vung=ten_vung.get(d["vung"], d["vung"]),
                       vung_tq=vung_ds.get(ma, ""), nhom=d["nhom"], lat=float(d["lat"]), lon=float(d["lon"]),
                       qid=qid.get(ma) if ma >= 0 else None, ten_hien=ten_hien.get((d["vung"], d["ten"]), ""),
                       ten_khac=ten_khac.get(ma, []) if ma >= 0 else [],
                       so_anh=len(kp.anh_nhieu.get(ma, [])) if ma >= 0 else 0,
                       anh_co=[x[0] for x in kp.anh_nhieu.get(ma, [])] if ma >= 0 else [],
                       wiki={tr: v[0] for tr, v in (wiki or {}).items()}))
    # diem them tinh (dia_diem_them_tinh.csv) - chua nam trong b.dd khi khong qua dich_vu
    for r in csv.DictReader(open(os.path.join(TQ, "dia_diem_them_tinh.csv"), encoding="utf-8")):
        if str(r.get("an") or "0") == "1":
            continue
        ds.append(dict(ma_dd=-1, ten=r["ten"], vung=r["vung"], ten_vung=ten_vung.get(r["vung"], r["vung"]), vung_tq="",
                       nhom=r["nhom"], lat=float(r["lat"]), lon=float(r["lon"]), qid=None, ten_hien="", ten_khac=[],
                       so_anh=0, anh_co=[], wiki={}, tinh=True))
    return ds, TU_LOAI_DD


# ------------------------------------------------------------------ ANH
def anh_danh_muc(ds):
    """A: P373 cua QID -> tep trong danh muc."""
    qs = sorted({x["qid"] for x in ds if x["qid"]})
    p373 = {}
    for s in range(0, len(qs), 50):
        lo = qs[s:s + 50]
        j = goi(WD, "wd373:" + "|".join(lo), action="wbgetentities", ids="|".join(lo), props="claims")
        for q, e in ((j or {}).get("entities") or {}).items():
            c = (e.get("claims") or {}).get("P373") or []
            v = next((x["mainsnak"].get("datavalue", {}).get("value") for x in c if x.get("rank") != "deprecated"), None)
            if v:
                p373[q] = v
    ra = {}
    for q, dm in p373.items():
        j = goi(COMMONS, "cm:" + dm, action="query", list="categorymembers", cmtitle="Category:" + dm, cmtype="file",
                cmlimit=40)
        ra[q] = [x["title"] for x in ((j or {}).get("query") or {}).get("categorymembers", [])]
    print(f"A. {len(qs)} QID, {len(p373)} co danh muc Commons", flush=True)
    return ra


def anh_dau_bai(ds):
    """B: anh dau bai Wikipedia (pageimages) cua bai da gan."""
    ra = {}
    for tr in ("vi", "en"):
        tds = sorted({x["wiki"][tr] for x in ds if tr in x["wiki"]})
        for s in range(0, len(tds), 50):
            lo = tds[s:s + 50]
            j = goi(f"https://{tr}.wikipedia.org/w/api.php", f"pi:{tr}:" + "|".join(lo), action="query",
                    titles="|".join(lo), prop="pageimages", piprop="name", redirects=1)
            q = (j or {}).get("query") or {}
            doi = {}
            for x in q.get("normalized", []) + q.get("redirects", []):
                doi[x["to"]] = doi.get(x["from"], x["from"])
            for p in (q.get("pages") or {}).values():
                if p.get("pageimage"):
                    ra[(tr, doi.get(p["title"], p["title"]))] = "File:" + p["pageimage"].replace("_", " ")
    return ra


def anh_geo(x, ban_kinh):
    j = goi(COMMONS, f"geo:{x['lat']:.5f},{x['lon']:.5f},{ban_kinh}", action="query", list="geosearch",
            gscoord=f"{x['lat']}|{x['lon']}", gsradius=ban_kinh, gsnamespace=6, gslimit=100)
    return [(g["title"], g.get("dist", 0) / 1000) for g in ((j or {}).get("query") or {}).get("geosearch", [])]


def anh_tim(cau):
    j = goi(COMMONS, "srf:" + cau, action="query", list="search", srsearch=cau, srnamespace=6, srlimit=40)
    return [g["title"] for g in ((j or {}).get("query") or {}).get("search", [])]


def chay_anh(ds, tu_loai):
    can = [x for x in ds if x["so_anh"] < CAN_ANH]
    print(f"ANH: {len(can)} diem co < {CAN_ANH} anh", flush=True)
    dm = anh_danh_muc(can)
    dau = anh_dau_bai(can)
    ung = {}                                                     # id diem -> [(tep, cach, kc hoac None)]
    for i, x in enumerate(can):
        ten = Ten([x["ten"], x["ten_hien"]] + x["ten_khac"] + list(x["wiki"].values()), x["ten_vung"], tu_loai)
        tn = x["nhom"] in THIEN_NHIEN
        # thu tu = thu tu hien: anh dau bai Wikipedia (bien tap vien chon lam anh dai dien) truoc, roi danh muc
        u = [(dau[(tr, td)], "anh_dau_wikipedia", None) for tr, td in x["wiki"].items() if (tr, td) in dau]
        u += [(t, "danh_muc_wikidata", None) for t in dm.get(x["qid"], [])]
        for t, kc in anh_geo(x, 2500 if tn else 1000):
            if ten.khop(t[5:].rsplit(".", 1)[0]):
                u.append((t, "commons_toa_do", kc))
        ung[i] = u
        if (i + 1) % 25 == 0:
            print(f"   anh geo {i + 1}/{len(can)}", flush=True)
    # D: tim theo ten cho diem van < CAN_ANH ung vien (truoc kiem tra tep)
    tim = {}
    for i, x in enumerate(can):
        if len({t for t, _, _ in ung[i]}) + x["so_anh"] >= CAN_ANH:
            continue
        ten = Ten([x["ten"], x["ten_hien"]] + x["ten_khac"] + list(x["wiki"].values()), x["ten_vung"], tu_loai)
        cau = (x["ten_hien"] or x["ten"])
        tim[i] = [t for t in anh_tim(cau) if ten.khop(t[5:].rsplit(".", 1)[0])]
        if len(tim) % 25 == 0:
            print(f"   anh tim ten {len(tim)}", flush=True)
    tt = thong_tin_tep([t for u in ung.values() for t, _, _ in u] + [t for v in tim.values() for t in v])
    rows = []
    for i, x in enumerate(can):
        ten = Ten([x["ten"], x["ten_hien"]] + x["ten_khac"] + list(x["wiki"].values()), x["ten_vung"], tu_loai)
        tn = x["nhom"] in THIEN_NHIEN
        u = list(ung[i])
        for t in tim.get(i, []):
            inf = tt.get(t)
            if not inf:
                continue
            if inf["lat"] is not None:
                kc = km(x["lat"], x["lon"], inf["lat"], inf["lon"])
                if kc <= (5 if tn else 2):
                    u.append((t, "commons_tim_ten", kc))
            elif ten.chua_nguyen(t[5:], dai=True) and (tu(x["ten_vung"]) - CHUNG) & tu(t[5:]):
                u.append((t, "commons_tim_ten", None))
        vu = set(x["anh_co"])
        so = x["so_anh"]
        for t, cach, kc in u:
            if so >= SO_ANH or t in vu or not tep_dung_duoc(t, tt.get(t)):
                continue
            inf = tt[t]
            if kc is None and inf["lat"] is not None:
                kc = km(x["lat"], x["lon"], inf["lat"], inf["lon"])
                # anh danh muc / dau bai co toa do qua xa (vd anh toan canh ca thanh pho) -> bo
                if kc > (15 if tn else 5):
                    continue
            vu.add(t)
            so += 1
            rows.append(dict(ma_dd=x["ma_dd"], ten=x["ten"], vung=x["vung"], tep=t, tac_gia=inf["tac_gia"],
                             giay_phep=inf["giay_phep"], cach=cach, kc_m=round(kc * 1000) if kc is not None else ""))
    o = pd.DataFrame(rows, columns=["ma_dd", "ten", "vung", "tep", "tac_gia", "giay_phep", "cach", "kc_m"])
    o.to_csv(F_ANH, index=False, encoding="utf-8-sig")
    co = o.groupby(["ma_dd", "ten"]).size()
    print(f"ANH XONG: {len(o)} anh cho {len(co)} diem; theo cach {o.cach.value_counts().to_dict()}", flush=True)
    return o


# ------------------------------------------------------------------ MO TA
def wp_geo(tr, x, ban_kinh):
    j = goi(f"https://{tr}.wikipedia.org/w/api.php", f"wgeo:{tr}:{x['lat']:.5f},{x['lon']:.5f},{ban_kinh}",
            action="query", list="geosearch", gscoord=f"{x['lat']}|{x['lon']}", gsradius=ban_kinh, gslimit=50)
    return [(g["title"], g.get("dist", 0) / 1000) for g in ((j or {}).get("query") or {}).get("geosearch", [])]


def wp_tim(tr, cau):
    j = goi(f"https://{tr}.wikipedia.org/w/api.php", f"wsr:{tr}:{cau}", action="query", list="search", srsearch=cau,
            srlimit=6)
    return [g["title"] for g in ((j or {}).get("query") or {}).get("search", [])]


def wp_trang(tr, tds):
    """{tieu_de: dict(title, lat, lon, dinh_huong)} theo chuyen huong."""
    ra = {}
    tds = sorted(set(tds))
    for s in range(0, len(tds), 50):
        lo = tds[s:s + 50]
        j = goi(f"https://{tr}.wikipedia.org/w/api.php", f"wtt:{tr}:" + "|".join(lo), action="query",
                titles="|".join(lo), redirects=1, prop="coordinates|pageprops", ppprop="disambiguation", colimit="max")
        q = (j or {}).get("query") or {}
        doi = {x["from"]: x["to"] for x in q.get("normalized", []) + q.get("redirects", [])}
        tr_ = {p["title"]: p for p in (q.get("pages") or {}).values() if "missing" not in p and "invalid" not in p}
        for t in lo:
            t2 = doi.get(doi.get(t, t), doi.get(t, t))
            p = tr_.get(t2)
            if p:
                c = (p.get("coordinates") or [{}])[0]
                ra[t] = dict(title=p["title"], lat=c.get("lat"), lon=c.get("lon"),
                             dinh_huong="disambiguation" in (p.get("pageprops") or {}))
    return ra


def wp_mo_dau(tr, tds):
    ra = {}
    tds = sorted(set(tds))
    for s in range(0, len(tds), 20):
        lo = tds[s:s + 20]
        j = goi(f"https://{tr}.wikipedia.org/w/api.php", f"wex:{tr}:" + "|".join(lo), action="query",
                titles="|".join(lo), prop="extracts", exintro=1, explaintext=1, exlimit=20, redirects=1)
        for p in ((j or {}).get("query") or {}).get("pages", {}).values():
            if p.get("extract"):
                ra[p["title"]] = p["extract"].strip()
    return ra


def wikivoyage_noi_dung():
    """muc liet ke Wikivoyage co truong content (bai vung + trang con)."""
    from wikivoyage_gia_gio import tach_mau
    vy = pd.read_json(os.path.join(TQ, "wikivoyage_vung.jsonl"), lines=True)
    trang = []
    for r in vy.itertuples():
        trang.append((r.trang, r.tieu_de, r.ten_vung))
        j = goi(f"https://{r.trang}.wikivoyage.org/w/api.php", f"vyap:{r.trang}:{r.tieu_de}", action="query",
                list="allpages", apprefix=r.tieu_de + "/", aplimit=100)
        trang += [(r.trang, p["title"], r.ten_vung) for p in ((j or {}).get("query") or {}).get("allpages", [])]
    rows = []
    for t, td, vung in trang:
        j = goi(f"https://{t}.wikivoyage.org/w/api.php", f"vywt:{t}:{td}", action="query", prop="revisions",
                rvprop="content", rvslots="main", titles=td, redirects=1)
        for p in ((j or {}).get("query") or {}).get("pages", {}).values():
            wt = ((p.get("revisions") or [{}])[0].get("slots", {}).get("main", {}) or {}).get("*", "")
            for x in tach_mau(wt):
                nd = re.sub(r"\{\{[^{}]*\}\}", "", x.get("content", "")).strip()
                # "As above, ..." / "See above" / "Same as ..." chi doc duoc trong bai goc -> bo
                if not x.get("name") or len(nd) < 60 or re.match(r"(as|see|same as|similar to)\b", nd, re.I) and \
                        re.search(r"\b(above|below|previous|same)\b", nd[:40], re.I):
                    continue
                if x.get("type", x["loai_mau"]).lower() not in ("see", "do", "xem", "lam", "listing", "buy", "mua"):
                    continue
                rows.append(dict(trang=t, tieu_de=p.get("title", td), vung=vung, name=x.get("name", ""),
                                 alt=x.get("alt", ""), lat=x.get("lat", ""), long=x.get("long", ""), noi_dung=nd,
                                 url=f"https://{t}.wikivoyage.org/wiki/" + quote(p.get("title", td).replace(" ", "_"))))
    print(f"G. Wikivoyage: {len(trang)} trang, {len(rows)} muc liet ke co mo ta", flush=True)
    return rows


def chay_mo_ta(ds, tu_loai):
    can = [x for x in ds if not x["wiki"] and not x.get("tinh")]
    print(f"MO TA: {len(can)} diem chua co gioi thieu", flush=True)
    chon = {}                                                    # i -> (tr, tieu_de, cach, kc)
    for tr in ("vi", "en"):
        ung = {}
        for i, x in enumerate(can):
            if i in chon:
                continue
            ten = Ten([x["ten"], x["ten_hien"]] + x["ten_khac"], x["ten_vung"], tu_loai)
            tn = x["nhom"] in THIEN_NHIEN
            g = [(ten.khop(t, chat=True), -kc, t, "wiki_toa_do", kc) for t, kc in wp_geo(tr, x, 5000 if tn else 2000)]
            g = [z for z in g if z[0]]
            if g:
                ung[i] = [z[2:] for z in sorted(g, reverse=True)]       # khop nhieu + gan truoc; bi loai thi xet bai sau
            else:
                ung[i] = [(t, "wiki_tim_ten", None) for t in wp_tim(tr, x["ten_hien"] or x["ten"]) if ten.khop(t, chat=True)]
            if (i + 1) % 50 == 0:
                print(f"   wiki {tr} {i + 1}/{len(can)}", flush=True)
        tt = wp_trang(tr, [t for u in ung.values() for t, _, _ in u])
        for i, u in ung.items():
            x = can[i]
            tn = x["nhom"] in THIEN_NHIEN
            for t, cach, kc in u:
                p = tt.get(t)
                if not p or p["dinh_huong"]:
                    continue
                if cach == "wiki_tim_ten":
                    if p["lat"] is None:
                        continue
                    kc = km(x["lat"], x["lon"], p["lat"], p["lon"])
                    if kc > (10 if tn else 5):
                        continue
                # tieu de co them TU RIENG ma moi ten cua diem deu khong co ("Dinh Kim" -> "Dinh Kim Ngan" cach 3 km,
                # "Vien Son" -> "Truong THPT chuyen Son Tay") -> chi nhan khi bai o ngay tai diem (<= 500 m)
                ten = Ten([x["ten"], x["ten_hien"]] + x["ten_khac"], x["ten_vung"], tu_loai)
                tu_ten = set().union(*[tu(n) for n in ten.ds])
                them = set(re.findall(r"[a-z]{2,}", bo_dia_danh(p["title"]))) - tu_ten - tu_loai - CHUNG - \
                    TU_CHUNG_THEM - tu(x["ten_vung"])
                if them and (kc is None or kc > 0.5):
                    continue
                chon[i] = (tr, p["title"], cach, kc)
                break
        print(f"E/F. sau {tr}: {len(chon)} diem co bai", flush=True)
    md = {tr: wp_mo_dau(tr, [v[1] for v in chon.values() if v[0] == tr]) for tr in ("vi", "en")}
    out = []
    for i, (tr, td, cach, kc) in chon.items():
        nd = md[tr].get(td)
        # bai ve DON VI HANH CHINH (cau dau "... la mot xa / phuong ...", "... is a ward / commune ...") -> khong phai diem
        if not nd or len(nd) < 100 or re.search(
                r"là một (xã|phường|huyện|quận|thị trấn|thị xã)\b|\bis an? (\w+ ){0,3}(commune|ward|district|township|town)\b",
                nd.split("\n")[0][:250]):
            continue
        x = can[i]
        out.append(dict(ma_dd=x["ma_dd"], ten=x["ten"], vung=x["vung"], nguon="Wikipedia", trang=tr, tieu_de=td,
                        url=f"https://{tr}.wikipedia.org/wiki/" + quote(td.replace(" ", "_")), cach=cach,
                        kc_m=round(kc * 1000) if kc is not None else None, noi_dung=nd, giay_phep="CC BY-SA 4.0"))
    co = {(o["ma_dd"], o["ten"]) for o in out}
    # G. Wikivoyage cho diem con lai
    L = wikivoyage_noi_dung()
    n_vy = 0
    for x in can:
        if (x["ma_dd"], x["ten"]) in co:
            continue
        ten = [bo_dau(t) for t in [x["ten"], x["ten_hien"]] + x["ten_khac"] if t]
        best = None
        for l in L:
            dung_vung = l["vung"] in (x["vung_tq"], x["ten_vung"])
            try:
                kc = km(x["lat"], x["lon"], float(l["lat"]), float(l["long"]))
            except ValueError:
                kc = None
            if kc is None and not dung_vung or kc is not None and kc > 1.0:
                continue
            s = max(difflib.SequenceMatcher(None, a, bo_dau(b)).ratio() for a in ten for b in (l["name"], l["alt"]) if b)
            lx = set().union(*[loai_ct(t) for t in [x["ten"], x["ten_hien"]] + x["ten_khac"] if t])
            ll = loai_ct(l["name"] + " " + l["alt"])
            if lx and ll and not lx & ll:
                continue
            if s >= 0.85 and (best is None or s > best[0]):
                best = (s, l, kc)
        if best:
            s, l, kc = best
            out.append(dict(ma_dd=x["ma_dd"], ten=x["ten"], vung=x["vung"], nguon="Wikivoyage", trang=l["trang"],
                            tieu_de=l["tieu_de"], url=l["url"], cach=f"wikivoyage_ten_{s:.2f}",
                            kc_m=round(kc * 1000) if kc is not None else None, noi_dung=l["noi_dung"],
                            giay_phep="CC BY-SA 4.0", ten_muc=l["name"]))
            n_vy += 1
    with open(F_MO_TA, "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    o = pd.DataFrame(out)
    print(f"MO TA XONG: {len(o)} diem (Wikipedia {int((o.nguon == 'Wikipedia').sum())}, tieng Viet "
          f"{int(((o.nguon == 'Wikipedia') & (o.trang == 'vi')).sum())}; Wikivoyage {n_vy})", flush=True)
    return o


def main():
    global _cache
    if os.path.exists(F_CACHE):
        _cache = json.load(open(F_CACHE, encoding="utf-8"))
    nap_dia_danh()
    ds, tu_loai = diem_app()
    print(f"{len(ds)} diem (gom {sum(1 for x in ds if x.get('tinh'))} diem them tinh)", flush=True)
    try:
        if "mo_ta" not in sys.argv[1:]:
            chay_anh(ds, tu_loai)
        if "anh" not in sys.argv[1:]:
            chay_mo_ta(ds, tu_loai)
    finally:
        luu_cache()


if __name__ == "__main__":
    main()

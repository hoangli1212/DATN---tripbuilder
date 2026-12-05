# -*- coding: utf-8 -*-
"""
TIM THEM DIA DIEM THAM QUAN cho Da Nang - Hoi An - Hue tu 5 nguon, gop trung, dem so nguon xac nhan.
  - Wikidata     : data_tour/tu_dien_vn.csv (lop du lich, da loc khi tao tu dien)            CC0
  - Wikivoyage   : listing "see" / "do" co toa do tren cac trang en.wikivoyage (kem MO TA)    CC BY-SA
  - OpenStreetMap: Overpass (tourism / historic / leisure / natural / cho / noi tho tu co wikidata) ODbL
  - Overture     : overture_vn/ov_vn_du_lich.parquet, chi loai hinh tham quan, bo ten doanh nghiep CDLA-P 2.0
  - GeoNames     : data_vn/ngoai/geonames_dia_danh.csv, ma loai tham quan (MUS, TMPL, PGDA, BCH...) CC BY 4.0
Gop: cung cum neu cach <= 150 m VA ten giong (Jaccard tu dac trung >= 0.5, bo tu chi loai).
Giu cum neu: >= 2 nguon, hoac co Wikidata / Wikivoyage (nguon da tuyen chon).
Cum trung dia diem dang co (du_lieu_train/ba_vung, <= 300 m + ten giong) -> ghi `khop_ten` (bo sung ten khac), khong them moi.
Ket qua: du_lieu_train/ba_vung/dia_diem_mo_rong.csv, du_lieu_train/ba_vung/wikivoyage_listing.csv (tho, de dung lai)

CHAY (tu thu muc tripbuilder):  python xu_ly/tim_dia_diem_ba_vung.py
"""

import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
RA = os.path.join(HERE, "du_lieu_train", "ba_vung")
KHUNG = {"da_nang_hoi_an": (15.75, 16.25, 107.80, 108.60), "hue": (16.10, 16.80, 107.20, 108.00)}
UA = {"User-Agent": "DoAnTotNghiep research (tripbuilder)"}
WV_TRANG = ["Da_Nang", "Hoi_An", "Hue", "Lang_Co", "Bach_Ma_National_Park", "My_Son", "Cham_Islands", "Ba_Na_Hills"]
LOAI_TU = set("""chua pagoda temple den mieu nha tho church cathedral basilica bai bien beach cau bridge song river nui mount
mountain dao island ho lake thap tower lang tomb mausoleum cho market bao tang museum cong vien park thac waterfall falls
dong cave dam lagoon vinh bay pho street khu du lich resort tuong statue quang truong square di tich site the of and
hoi an da nang danang hue viet nam vietnam""".split())
BO_TEN = re.compile(r"karaoke|hotel|homestay|villa|resort|spa\b|cafe|coffee|cà phê|shop|cửa hàng|công ty|nhà nghỉ|apartment|"
                    r"căn hộ|quán|restaurant|nhà hàng|bar\b|massage|tour|travel|bất động sản|hostel|kho\b|xưởng|đại lý|"
                    r"trường|school|hospital|bệnh viện|ngân hàng|bank|garage|parking|bãi xe|bãi đỗ|kcn|khu công nghiệp|"
                    r"khu công nghệ|hi-tech|cảng\b|\bport\b|airport|sân bay|đầu mối|wreck|motorbike ride|surf|"
                    r"cầu rồng, cầu quay", re.I)
# dia hinh (nui, dong, hon, khe...) chi co trong GeoNames / Wikidata = ten ban do, khong phai diem du lich
DIA_HINH = re.compile(r"^(núi|nui|động|dong|hòn|hon|khé|khe|đồng|coc|cốc|đá|da|lung|lươi|maï|ma|tho|baie|đèo)\b", re.I)
NHOM_TU_TEN = [(r"museum|bảo tàng|gallery|art\b|trưng bày", "Bảo tàng & nghệ thuật"),
               (r"assembly hall|meeting hall|communal house|đình|hội quán|temple|pagoda|chùa|miếu|church|nhà thờ|văn chỉ",
                "Đền, chùa & nhà thờ"),
               (r"show|circus|theatre|theater|performance|memories|park\b|công viên nước", "Vui chơi giải trí"),
               (r"market|chợ|silk village|craft|workshop|làng (mộc|gốm|lụa)", "Chợ & mua sắm"),
               (r"beach|bãi|biển|island|đảo|lagoon|đầm|phá|waterfall|thác|cave|hang|national park|vườn quốc gia",
                "Thiên nhiên"),
               (r"tomb|lăng|citadel|thành|fortress|old house|nhà cổ|tháp|tower|ruin", "Di tích lịch sử"),
               (r"bridge|cầu|station|square|quảng trường|street|phố", "Quảng trường, phố & công trình")]
OV_LOAI = {"historic_site": "Di tích lịch sử", "monument": "Di tích lịch sử", "religious_organization": "Đền, chùa & nhà thờ",
           "beach": "Thiên nhiên", "mountain": "Thiên nhiên", "river": "Thiên nhiên", "lake": "Công viên, hồ & cảnh quan",
           "nature_reserve": "Thiên nhiên", "national_park": "Thiên nhiên", "park": "Công viên, hồ & cảnh quan",
           "museum": "Bảo tàng & nghệ thuật", "art_museum": "Bảo tàng & nghệ thuật", "history_museum": "Bảo tàng & nghệ thuật",
           "art_gallery": "Bảo tàng & nghệ thuật", "cultural_center": "Bảo tàng & nghệ thuật",
           "amusement_park": "Vui chơi giải trí", "water_park": "Vui chơi giải trí",
           "night_market": "Chợ & mua sắm", "farmers_market": "Chợ & mua sắm",
           "bridge": "Quảng trường, phố & công trình", "public_plaza": "Quảng trường, phố & công trình",
           "sculpture_statue": "Quảng trường, phố & công trình"}
GN_LOAI = {"MUS": "Bảo tàng & nghệ thuật", "TMPL": "Đền, chùa & nhà thờ", "PGDA": "Đền, chùa & nhà thờ",
           "CH": "Đền, chùa & nhà thờ", "SHRN": "Đền, chùa & nhà thờ", "HSTS": "Di tích lịch sử", "MNMT": "Di tích lịch sử",
           "TMB": "Di tích lịch sử", "RUIN": "Di tích lịch sử", "PAL": "Di tích lịch sử", "CSTL": "Di tích lịch sử",
           "PRK": "Công viên, hồ & cảnh quan", "GDN": "Công viên, hồ & cảnh quan", "BCH": "Thiên nhiên", "BCHS": "Thiên nhiên",
           "CAVE": "Thiên nhiên", "WTRF": "Thiên nhiên", "PK": "Thiên nhiên", "MT": "Thiên nhiên", "LGN": "Thiên nhiên",
           "BAY": "Thiên nhiên", "ISL": "Thiên nhiên", "SPNG": "Thiên nhiên", "SPNT": "Thiên nhiên", "ZOO": "Vui chơi giải trí",
           "AMUS": "Vui chơi giải trí", "MKT": "Chợ & mua sắm", "LTHSE": "Quảng trường, phố & công trình",
           "OBPT": "Quảng trường, phố & công trình", "SQR": "Quảng trường, phố & công trình", "BDG": "Quảng trường, phố & công trình"}


def vung_cua(la, lo):
    for v, (a, b, c, d) in KHUNG.items():
        if a <= la <= b and c <= lo <= d:
            return v
    return None


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def tu_dac_trung(s):
    return set(re.findall(r"[a-z0-9]+", bo_dau(s))) - LOAI_TU - {"nan"}


def ds_ten(t, k):
    return [t] + [x.strip() for x in str(k).split(" | ") if x.strip() and x.strip().lower() != "nan"]


def diem_ten(a, b):
    x, y = tu_dac_trung(a), tu_dac_trung(b)
    return len(x & y) / len(x | y) if x and y else float(bo_dau(a) == bo_dau(b))


KIEU = {"cau": "cau", "bridge": "cau", "cho": "cho", "market": "cho", "chua": "chua", "pagoda": "chua", "temple": "chua",
        "den": "chua", "mieu": "chua", "lang": "lang", "tomb": "lang", "mausoleum": "lang", "bien": "bien", "beach": "bien",
        "bai": "bien", "nui": "nui", "mountain": "nui", "museum": "bao_tang", "bao": "bao_tang", "park": "cong_vien",
        "vien": "cong_vien", "thac": "thac", "waterfall": "thac", "dam": "dam", "lagoon": "dam", "church": "nha_tho",
        "tho": "nha_tho", "thap": "thap", "tower": "thap", "song": "song", "river": "song", "dao": "dao", "island": "dao",
        "vinh": "vinh", "bay": "vinh", "dang": "hai_dang", "lighthouse": "hai_dang", "nha": "nha", "house": "nha",
        "pho": "pho", "street": "pho"}


# cap da kiem tra tay: KHONG phai cung mot noi ("Lang" trong ten Lang Co; ten khac "Den bien" cua hai dang)
KHONG_GHEP = {("Cầu Lăng Cô", "Vịnh Lăng Cô"), ("Hải đăng Cửa Đại", "Biển Cửa Đại")}


def kieu(s):
    return {KIEU[t] for t in re.findall(r"[a-z]+", bo_dau(s)) if t in KIEU}


def giong(a, b):
    ka, kb = kieu(a), kieu(b)
    if ka and kb and not (ka & kb):                    # khac loai (cau / cho, chua / lang...) -> khong bao gio gop
        return False
    x, y = tu_dac_trung(a), tu_dac_trung(b)
    if not x or not y:
        return bo_dau(a) == bo_dau(b) and bo_dau(a).strip() not in ("", "nan")
    nho = x if len(x) <= len(y) else y
    # tap con chi tinh khi ten ngan hon co >= 2 tu dac trung (tranh 'co' cua 'Nha co ...' khop 'Pho co ...')
    return len(x & y) / len(x | y) >= 0.5 or (len(nho) >= 2 and nho <= (x | y) and nho == (x & y))


def km(la1, lo1, la2, lo2):
    p = np.pi / 180
    a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def lay(url, data=None, lan=4):
    for i in range(lan):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            return urllib.request.urlopen(req, timeout=180).read().decode("utf-8")
        except Exception as e:                                        # noqa: BLE001
            print("   thu lai", i + 1, e, flush=True)
            time.sleep(5 * (i + 1))
    raise RuntimeError("khong tai duoc " + url)


# ---------------------------------------------------------------------------- nguon
def nguon_wikidata():
    w = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
    rows = []
    for q, g in w.groupby("wikidata"):
        r0 = g.iloc[0]
        if vung_cua(r0.latitude, r0.longitude) is None:
            continue
        vi = g[g.loai_ten == "vi"].ten.tolist()
        ten = (vi or g.ten.tolist())[0]
        rows.append(dict(nguon="wikidata", ma=q, ten=ten, ten_khac=[t for t in g.ten if t != ten], nhom=r0.nhom,
                         lat=r0.latitude, lon=r0.longitude, mo_ta=""))
    return rows


def nguon_wikivoyage():
    rows = []
    for p in WV_TRANG:
        try:
            j = json.loads(lay("https://en.wikivoyage.org/w/api.php?action=parse&prop=wikitext&format=json&page=" + p))
        except Exception as e:                                        # noqa: BLE001
            print("   bo trang", p, e)
            continue
        if "parse" not in j:
            continue
        txt = j["parse"]["wikitext"]["*"]
        for m in re.finditer(r"\{\{\s*(see|do|listing)\b(.*?)\}\}", txt, re.S | re.I):
            loai, body = m.group(1).lower(), m.group(2)
            f = {}
            for kv in re.split(r"\|(?![^\[]*\]\])", body):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    f[k.strip().lower()] = v.strip()
            if loai == "listing" and f.get("type", "").lower() not in ("see", "do"):
                continue
            try:
                la, lo = float(f.get("lat", "")), float(f.get("long", ""))
            except ValueError:
                continue
            ten = re.sub(r"\[\[|\]\]|'''|''", "", f.get("name", "")).strip()
            if not ten or vung_cua(la, lo) is None:
                continue
            alt = [x.strip() for x in re.split(r"[;,]", re.sub(r"\[\[|\]\]|''", "", f.get("alt", ""))) if x.strip()]
            mo_ta = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", f.get("content", ""))
            mo_ta = re.sub(r"''+|<[^>]+>|\{\{[^}]*\}\}", "", mo_ta).strip()
            rows.append(dict(nguon="wikivoyage", ma=f"{p}:{ten}", ten=ten, ten_khac=alt, nhom="", lat=la, lon=lo,
                             mo_ta=mo_ta, wv_loai=loai, wv_trang=p, gio=f.get("hours", ""), gia=f.get("price", "")))
        time.sleep(1)
    return rows


OSM_LOC = """
  nwr["name"]["tourism"~"^(attraction|museum|viewpoint|theme_park|zoo|gallery|aquarium)$"]({b});
  nwr["name"]["historic"]["historic"!~"^(milestone|boundary_stone|memorial)$"]({b});
  nwr["name"]["leisure"~"^(park|water_park|nature_reserve|garden)$"]({b});
  nwr["name"]["natural"~"^(beach|peak|cave_entrance|waterfall|bay|hot_spring)$"]({b});
  nwr["name"]["amenity"="marketplace"]({b});
  nwr["name"]["amenity"="place_of_worship"]["wikidata"]({b});
  nwr["name"]["man_made"="lighthouse"]({b});
  nwr["name"]["bridge"]["wikidata"]({b});
"""


def nhom_osm(t):
    if t.get("tourism") in ("museum", "gallery"):
        return "Bảo tàng & nghệ thuật"
    if t.get("tourism") in ("theme_park", "zoo", "aquarium") or t.get("leisure") == "water_park":
        return "Vui chơi giải trí"
    if t.get("amenity") == "place_of_worship":
        return "Đền, chùa & nhà thờ"
    if t.get("amenity") == "marketplace":
        return "Chợ & mua sắm"
    if "historic" in t:
        return "Di tích lịch sử"
    if t.get("leisure") in ("park", "garden"):
        return "Công viên, hồ & cảnh quan"
    if "natural" in t or t.get("leisure") == "nature_reserve" or t.get("tourism") == "viewpoint":
        return "Thiên nhiên"
    if "bridge" in t or t.get("man_made") == "lighthouse":
        return "Quảng trường, phố & công trình"
    return "Quảng trường, phố & công trình"


def nguon_osm():
    rows = []
    for v, (a, b, c, d) in KHUNG.items():
        bb = f"{a},{c},{b},{d}"
        q = "[out:json][timeout:180];(" + OSM_LOC.format(b=bb) + ");out center tags;"
        j = json.loads(lay("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode()))
        for e in j.get("elements", []):
            t = e.get("tags", {})
            la = e.get("lat", e.get("center", {}).get("lat"))
            lo = e.get("lon", e.get("center", {}).get("lon"))
            if la is None or BO_TEN.search(t.get("name", "")):
                continue
            ten = t.get("name:vi") or t["name"]
            khac = [t[k] for k in ("name", "name:en", "alt_name", "old_name", "int_name") if k in t and t[k] != ten]
            rows.append(dict(nguon="osm", ma=f"{e['type']}/{e['id']}", ten=ten, ten_khac=khac, nhom=nhom_osm(t),
                             lat=la, lon=lo, mo_ta="", wikidata=t.get("wikidata", "")))
        time.sleep(2)
    return rows


def nguon_overture():
    o = pd.read_parquet(os.path.join(HERE, "..", "overture_vn", "ov_vn_du_lich.parquet"))
    o = o[o.loai_chinh.isin(OV_LOAI) & (o.tin_cay >= 0.6)]
    rows = []
    for r in o.itertuples():
        if vung_cua(r.lat, r.lon) is None or BO_TEN.search(str(r.ten)):
            continue
        ten = r.ten_vi if isinstance(r.ten_vi, str) and r.ten_vi else r.ten
        khac = [x for x in (r.ten, r.ten_en) if isinstance(x, str) and x and x != ten]
        rows.append(dict(nguon="overture", ma=r.id, ten=ten, ten_khac=khac, nhom=OV_LOAI[r.loai_chinh], lat=r.lat,
                         lon=r.lon, mo_ta=""))
    return rows


def nguon_geonames():
    g = pd.read_csv(os.path.join(HERE, "data_vn", "ngoai", "geonames_dia_danh.csv"), keep_default_na=False)
    g = g[g.fcode.isin(GN_LOAI)]
    return [dict(nguon="geonames", ma=str(r.id), ten=r.ten, ten_khac=[x for x in str(r.ten_khac).split(",") if x][:8],
                 nhom=GN_LOAI[r.fcode], lat=r.lat, lon=r.lon, mo_ta="") for r in g.itertuples()]


# ---------------------------------------------------------------------------- gop
def gop(rows):
    n = len(rows)
    cha = list(range(n))

    def goc(i):
        while cha[i] != i:
            cha[i] = cha[cha[i]]
            i = cha[i]
        return i
    la = np.array([r["lat"] for r in rows], float)
    lo = np.array([r["lon"] for r in rows], float)
    for i in range(n):
        kc = km(la[i], lo[i], la, lo)
        for j in np.where((kc <= 0.15) & (np.arange(n) > i))[0]:
            # chi gop khi TEN giong (pho co Hoi An rat day: gop theo khoang cach se noi day chuyen nhieu noi khac nhau)
            if any(giong(a, b) for a in [rows[i]["ten"]] + rows[i]["ten_khac"][:3]
                   for b in [rows[j]["ten"]] + rows[j]["ten_khac"][:3]):
                cha[goc(int(j))] = goc(i)
    cum = {}
    for i in range(n):
        cum.setdefault(goc(i), []).append(rows[i])
    return list(cum.values())


UU_TIEN = {"wikidata": 0, "overture": 1, "osm": 2, "geonames": 3, "wikivoyage": 4}


def co_dau(s):
    return bo_dau(s) != str(s).lower()


def tom(c):
    ng = sorted({r["nguon"] for r in c})
    c = sorted(c, key=lambda r: (not co_dau(r["ten"]), UU_TIEN[r["nguon"]]))
    ten = c[0]["ten"]
    khac = sorted({x for r in c for x in [r["ten"]] + r["ten_khac"] if x and x != ten and len(x) <= 80})
    nhom = next((r["nhom"] for r in sorted(c, key=lambda r: UU_TIEN[r["nguon"]]) if r["nhom"]), "")
    if not nhom:                                                     # chi co Wikivoyage: doan nhom tu ten
        ten_all = " ".join([ten] + khac).lower()
        nhom = next((n for p, n in NHOM_TU_TEN if re.search(p, ten_all)), "")
    wv = [r for r in c if r["nguon"] == "wikivoyage"]
    goc_toa_do = next(r for r in sorted(c, key=lambda r: UU_TIEN[r["nguon"]]))
    return dict(ten=ten, nhom=nhom or "Quảng trường, phố & công trình", lat=goc_toa_do["lat"], lon=goc_toa_do["lon"],
                vung=vung_cua(goc_toa_do["lat"], goc_toa_do["lon"]), so_nguon=len(ng), nguon=";".join(ng),
                ten_khac=" | ".join(khac[:15]), mo_ta=" ".join(r["mo_ta"] for r in wv if r["mo_ta"])[:1500],
                gio_mo_cua=next((r["gio"] for r in wv if r.get("gio")), ""), gia=next((r["gia"] for r in wv if r.get("gia")), ""),
                ma_nguon=";".join(f"{r['nguon']}:{r['ma']}" for r in c)[:500])


def main():
    rows = []
    for ten, f in [("Wikidata", nguon_wikidata), ("Wikivoyage", nguon_wikivoyage), ("OpenStreetMap", nguon_osm),
                   ("Overture", nguon_overture), ("GeoNames", nguon_geonames)]:
        x = f()
        print(f"  {ten:<14} {len(x):>6,} muc trong 2 khung", flush=True)
        rows += x
    pd.DataFrame([r for r in rows if r["nguon"] == "wikivoyage"]).to_csv(
        os.path.join(RA, "wikivoyage_listing.csv"), index=False, encoding="utf-8-sig")
    cum = [tom(c) for c in gop(rows)]
    df = pd.DataFrame(cum)
    df["tin_cay"] = np.where(df.so_nguon >= 3, "cao", np.where((df.so_nguon >= 2) | df.nguon.str.contains("wikidata|wikivoyage"),
                                                               "trung_binh", "thap"))
    print(f"  sau khi gop: {len(df):,} cum | tin cay: {df.tin_cay.value_counts().to_dict()}")
    df = df[df.tin_cay != "thap"].copy()
    df["ten_khac"] = df.ten_khac.fillna("")
    # ---- loc: dia hinh chi co ten ban do; noi khong danh cho du khach
    chi_ban_do = df.nguon.map(lambda s: set(s.split(";")) <= {"geonames", "wikidata", "osm", "overture"}) & \
        df.ten.str.match(DIA_HINH) & df.nhom.eq("Thiên nhiên")
    khong_du_lich = df.ten.str.contains(BO_TEN) | df.ten_khac.fillna("").str.contains(BO_TEN)
    df["giu"] = np.where(chi_ban_do, "bo:dia_hinh", np.where(khong_du_lich, "bo:khong_du_lich", "co"))
    # ---- gop them cac cum trung ten cach <= 1,5 km (vd 2 diem 'Lang Thieu Tri' tu nguon khac nhau)
    df = df.reset_index(drop=True)
    for i in range(len(df)):
        if df.at[i, "giu"] != "co":
            continue
        ten_i = ds_ten(df.at[i, "ten"], df.at[i, "ten_khac"])
        for j in range(i + 1, len(df)):
            if df.at[j, "giu"] != "co" or km(df.at[i, "lat"], df.at[i, "lon"], df.at[j, "lat"], df.at[j, "lon"]) > 1.5:
                continue
            if any(giong(a, b) for a in ten_i for b in ds_ten(df.at[j, "ten"], df.at[j, "ten_khac"])):
                df.at[i, "ten_khac"] = " | ".join(dict.fromkeys(
                    str(df.at[i, "ten_khac"]).split(" | ") + [df.at[j, "ten"]] + str(df.at[j, "ten_khac"]).split(" | ")))
                df.at[i, "nguon"] = ";".join(sorted(set(df.at[i, "nguon"].split(";")) | set(df.at[j, "nguon"].split(";"))))
                df.at[i, "so_nguon"] = len(df.at[i, "nguon"].split(";"))
                df.at[j, "giu"] = f"bo:trung:{df.at[i, 'ten']}"
    # ---- khop voi dia diem dang co (danh sach DA SUA, ca ten khac), ban kinh 1,5 km neu ten giong
    dd = pd.read_csv(os.path.join(RA, "ba_vung-dia-diem-goc.csv"), encoding="utf-8-sig").fillna("")
    ten_dd = [ds_ten(t, k) for t, k in zip(dd.ten, dd.ten_khac)]
    khop = []
    for r in df.itertuples():
        kc = km(r.lat, r.lon, dd.latitude.to_numpy(), dd.longitude.to_numpy())
        ten_r = ds_ten(r.ten, r.ten_khac)
        ung = []
        for j in np.argsort(kc)[:40]:
            if (r.ten, dd.ten.iat[j]) in KHONG_GHEP:
                continue
            ds = [(diem_ten(a, b), a, b) for a in ten_r for b in ten_dd[j] if giong(a, b)]
            if not ds:
                continue
            d = max(ds)[0]
            if kc[j] <= 1.5 or (d >= 0.99 and kc[j] <= 8):         # ten giong het: cho lech toa do toi 8 km
                ung.append((d, -kc[j], j))
        khop.append(dd.ten.iat[max(ung)[2]] if ung else "")             # chon dia diem TEN GIONG NHAT
    df["khop_ten"] = khop
    df = df.sort_values(["vung", "so_nguon"], ascending=[True, False])
    df.to_csv(os.path.join(RA, "dia_diem_mo_rong.csv"), index=False, encoding="utf-8-sig")
    moi = df[(df.khop_ten == "") & (df.giu == "co")]
    print(f"  tin cay >= trung binh: {len(df):,} | bo: {df.giu.str.split(':').str[:2].str.join(':').value_counts().to_dict()}")
    print(f"  trung dia diem dang co: {int(((df.khop_ten != '') & (df.giu == 'co')).sum())} | "
          f"MOI: {len(moi):,} {moi.vung.value_counts().to_dict()}")
    print("  moi theo nhom:", moi.nhom.value_counts().to_dict())
    print("  co mo ta Wikivoyage:", int((moi.mo_ta.str.len() > 0).sum()))


if __name__ == "__main__":
    main()

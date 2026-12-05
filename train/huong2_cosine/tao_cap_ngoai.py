# -*- coding: utf-8 -*-
"""
HUONG 2 - GHEP THEM CAP (CAU MO TA DA CHE TEN, DIA DIEM) cho 178 dia diem 3 vung Da Nang - Hoi An - Hue.

Nguon (data_vn/ngoai/ + du_lieu_train/ba_vung/):
  iVIVU (trang tour / luu tru), bai bao Nhan Dan, review TripAdvisor, review hienbm, mo ta Wikivoyage,
  + bai Wikipedia / Wikivoyage vi + en KHAC co nhac ten dia diem (thu_thap/thu_nhac_ten_wiki.py, nguon "wiki_nhac_ten"),
  + WIKIPEDIA tieng Viet (CC BY-SA, qua API chinh thuc): bai cua dia diem (theo ma Wikidata, hoac tim theo ten va
    CHI nhan khi tieu de trung ten dia diem) -> luu data_vn/ngoai/wikipedia_dia_diem.jsonl (tai 1 lan, dung lai).

Cach lam (giong tour_tai_lieu.py de cau moi va cau cu cung kieu):
  1. tach cau, bo cau < 25 ky tu;
  2. do ten dia diem (ten + ten khac + ten trong ung dung; >= 2 am tiet, >= 6 ky tu). Voi REVIEW va trang LUU TRU,
     ten khop phai co tu chi loai (bien, vinh, chua...) hoac >= 3 am tiet -> tranh "lang co" trong ten resort;
     Wikipedia: moi cau cua bai deu noi ve dia diem do (khong can nhac ten);
  3. LOC NHIEU: khoang cach, gia / gio / dat phong / khach san / dua don, cau nhac > 3 dia diem;
  4. che MOI cach goi cua dia diem dich + ten tinh / thanh pho -> "[địa điểm]"; bo cau con < 6 tu;
  5. bo trung (cung dia diem + cung cau), ke ca trung cau tour cu;
  6. TOI DA 150 cau / dia diem (uu tien Wikipedia, Wikivoyage, bao, trang tour; sau do review, trang luu tru);
  7. chia train / val / test 70 / 10 / 20 THEO TAI LIEU GOC (bai Wikipedia, trang, bai bao, khach san) -> khong ro ri.
Dau ra: du_lieu_train/ba_vung/ba_vung-cau-hoi-ngoai.jsonl  ({clus, cau_che, cau_goc, tap, nhom, nguon})
        du_lieu_train/ba_vung/ba_vung-cau-hoi-tat-ca.jsonl (cau tour cu + cau moi, cot nguon)
        du_lieu_train/ba_vung/thong_ke_cau_ngoai.json

CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/tao_cap_ngoai.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import random
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zlib

import pandas as pd

from tour_chuoi import chuan
from tour_tai_lieu import TU_VUNG
from tim_dia_diem_ba_vung import giong, kieu, tu_dac_trung

VUNG_TU = ("đà nẵng", "hội an", "quảng nam", "huế", "thừa thiên", "da nang", "danang", "hoi an", "quang nam", "hue",
           "thua thien")
# cau review / trang luu tru noi ve TRAI NGHIEM KHACH SAN (khong mo ta dia diem) -> bo
KHACH_SAN = re.compile(r"laguna|banyan|angsana|vedana|six miles|villa|\bspa\b|hồ bơi|bể bơi|\bpool\b|phòng|\broom|staff|"
                       r"nhân viên|lễ tân|buffet|bữa sáng|breakfast|giường|\bbed\b|check|dịch vụ|service|homestay", re.I)
# chua Linh Ung: cau nhac Son Tra / Non Nuoc (va khong nhac Ba Na) -> chuyen sang chua tuong ung
LINH_UNG = [("Chùa Linh Ứng Bãi Bụt (Sơn Trà)", re.compile(r"sơn trà|bãi bụt|quan âm|quán thế âm|quan thế âm|son tra|lady buddha", re.I)),
            ("Chùa Linh Ứng Non Nước", re.compile(r"non nước|ngũ hành|marble|non nuoc|tam thai|tàng chơn|huyền không|hoa nghiêm|linh nham|"
                                                r"thủy sơn|xá lợi", re.I))]
BA_NA_RE = re.compile(r"bà nà|ba na|thích ca", re.I)


def bai_dung(tieu_de, noi_dung, ten_dd):
    """Bai Wikipedia co dung la bai ve dia diem khong (loai 'Le Duan' cho 'Cho dem Le Duan', 'Chuon chuon'...):
    (1) tu dac trung cua tieu de (bo phan trong ngoac) nam trong ten / ten khac cua dia diem;
    (2) cung loai (cau / cho / chua...) neu ca hai co tu chi loai;
    (3) 3.000 ky tu dau cua bai co nhac ten (hoac ten khac) dia diem VA ten vung."""
    td = re.sub(r"\(.*?\)", " ", tieu_de)
    t = tu_dac_trung(td)
    p = set().union(*[tu_dac_trung(x) for x in ten_dd]) if ten_dd else set()
    trung_het = chuan(td) in {chuan(x) for x in ten_dd}               # tieu de trung het ten (vd 'Pho co Hoi An')
    if not trung_het and (not t or not t <= p):
        return False
    kt, kp = kieu(td), set().union(*[kieu(x) for x in ten_dd])
    if kt and kp and not (kt & kp):
        return False
    if kp and not kt and not trung_het:                               # 'cho dem Son Tra' khong nhan bai 'Son Tra'
        return False
    dau = chuan(noi_dung[:3000])
    return any(chuan(x) in dau for x in ten_dd if len(chuan(x)) >= 4) and any(v in dau for v in VUNG_TU)

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
N = os.path.join(HERE, "data_vn", "ngoai")
TOI_DA = 150
UA = {"User-Agent": "DoAnTotNghiep-tripbuilder/1.0 (research; contact via project owner) python-urllib"}
NHIEU = re.compile(r"cách\s.{0,60}?\d+([.,]\d+)?\s?(km|m)\b|\d+([.,]\d+)?\s?km\b|phút (đi bộ|lái xe|đi xe)|nhận phòng|"
                   r"trả phòng|khách sạn|resort|nơi nghỉ|chỗ nghỉ|đặt phòng|giá vé|giá chỉ|vnđ|\d{1,2}[:h]\d{2}|đón khách|"
                   r"đưa đón|ăn sáng|ăn trưa|ăn tối|hướng dẫn viên|xe đưa|hủy|hoàn tiền|wifi|bãi đỗ xe|khoảng cách|"
                   r"distance|minutes? (walk|drive)|airport|\bhotel\b|check-?in", re.I)
LICH_TRINH = re.compile(r"nghỉ đêm|\bngày \d", re.I)                    # chi ap dung cho trang iVIVU (cau liet ke lich trinh)
LOAI = re.compile(r"(?<!\w)(biển|bãi|vịnh|đầm|phá|sông|núi|đèo|thác|đảo|cù lao|chùa|đền|miếu|lăng|nhà thờ|đình|hội quán|"
                  r"bảo tàng|chợ|cầu|phố|tháp|thành|điện|cung|công viên|vườn|khu du lịch|bán đảo|beach|bay|bridge|"
                  r"pagoda|temple|tomb|museum|market|river|island|mountain|pass|citadel)(?!\w)")
UU_TIEN = {"wikipedia": 0, "wikivoyage": 1, "wiki_nhac_ten": 1, "web_mo_ta": 2, "bao": 2, "ivivu_tour": 3, "tripadvisor": 4, "hienbm": 5, "ivivu_luu_tru": 6}
DUNG_TRONG_REVIEW = {"tripadvisor", "hienbm", "ivivu_luu_tru", "wiki_nhac_ten", "web_mo_ta"}
# trang web du lich thuong mai: cau quang cao / dat ve / ten thuong hieu trang -> bo
WEB_RAC = re.compile(r"vinpearl|vinwonders|mia\.vn|mytour|vietnambooking|sun paradise|klook|headout|foody|đặt (vé|tour|phòng)|"
                     r"\bbook|liên hệ|hotline|xem thêm|đọc thêm|bài viết|bỏ túi|ưu đãi|khuyến mãi|giảm giá|combo|voucher|"
                     r"theo dõi|fanpage|cookie|đăng ký|subscribe|ảnh:|photo:|nguồn:", re.I)
# cau MEO / HUONG DAN chung (khong mo ta dia diem): gui xe, chuan bi do, di chuyen, gia ve, 'duoi day', 'sau sap nhap'...
WEB_MEO = re.compile(r"gửi xe|đỗ xe|đồ dùng|chuẩn bị|mang theo|kem chống nắng|tham khảo|dưới đây|trên đây|hy vọng|"
                     r"chúc bạn|hãy cùng|cùng .{0,20}tìm hiểu|sáp nhập|giá vé|vé vào|mức vé|bảng giá|di chuyển|taxi|grab|"
                     r"xe buýt|xe máy|thuê xe|lưu ý|kinh nghiệm|mẹo|bí kíp|tôi vừa|mình đã|thông số|ngân sách|chi phí|"
                     r"parking|tickets?\b|admission|opening hours|how to get|tips?\b|affiliate|premium content", re.I)   # ten khop phai co tu chi loai / >= 3 am tiet
DIA_DANH_THEM = re.compile(r"(?<!\w)(cửa|làng|hồ|đồi|rừng|vườn quốc gia|hải đăng|kinh thành|hoàng thành|cố đô|phố cổ|"
                           r"di tích|quần thể|national park|lagoon|forest|village|hills?|mountains?|parks?|islands?|peninsula|"
                           r"imperial|monuments|ancient town|old town|lighthouse|sanctuary|cathedral|church)(?!\w)")
SU_KIEN = re.compile(r"^(vụ|biến cố|biểu tình|cuộc|trận|chiến dịch|danh sách|lịch sử hành chính|sự kiện|list of|battle|"
                     r"siege|massacre|khu kinh tế|khu công nghiệp|trường|bệnh viện|đại học)\b|cá chết")
HANH_CHINH = re.compile(r"phường|quận|huyện|xã|thị trấn|thị xã|tỉnh|district|ward|commune|province")
THANH_PHO = {"đà nẵng", "da nang", "huế", "hue", "hội an", "hoi an", "thừa thiên huế", "quảng nam"}
# 'quan Ngu Hanh Son', 'khu kinh te Chan May - Lang Co': ten dia danh hanh chinh, khong phai dia diem tham quan
TRUOC_HC = r"(?:quận|phường|huyện|xã|thị trấn|thị xã|tỉnh|khu kinh tế|khu công nghiệp|district of|ward)\s+"
DIA_CHI = re.compile(r"^\d|tuyến [a-z]{0,2}\d|địa chỉ|address|\bst\.|điện thoại|\bphone\b|\+84|\btel\b|\bđt\b|@|www\.|http", re.I)


def tach(s):
    return [x.strip() for x in re.split(r"(?<=[.!?;])\s+|\s{2,}|\n+", str(s)) if len(x.strip()) >= 25]


def nhom_tap(k):
    h = zlib.crc32(k.encode("utf-8")) % 10
    return "train" if h < 7 else "val" if h < 8 else "test"


def lay_json(url):
    for i in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
        except urllib.error.HTTPError as e:
            cho = int(e.headers.get("Retry-After", "0") or 0) if e.code == 429 else 0
            print(f"   thu lai {i + 1} ({e.code}), cho {max(cho, 10 * (i + 1))} s", flush=True)
            time.sleep(max(cho, 10 * (i + 1)))
        except Exception as e:                                         # noqa: BLE001
            print("   thu lai", i + 1, e, flush=True)
            time.sleep(5 * (i + 1))
    return {}


def bai_wiki(lang, tieu_de):
    j = lay_json(f"https://{lang}.wikipedia.org/w/api.php?format=json&action=query&prop=extracts&explaintext=1"
                 f"&redirects=1&titles=" + urllib.parse.quote(tieu_de))
    for p in j.get("query", {}).get("pages", {}).values():
        txt = p.get("extract", "")
        txt = re.split(r"\n=+\s*(Tham khảo|Chú thích|Liên kết ngoài|Xem thêm|Ghi chú|Đọc thêm|References|See also|"
                       r"External links|Notes|Further reading)\s*=+", txt)[0]
        if len(txt) >= 100:
            return p.get("title", tieu_de), txt
    return None, None


def bo_sung_wikipedia(dd, w, f):
    """Tai THEM bai cho dia diem chua co (lan truoc bi 429 hoac khong co bai tieng Viet): vi truoc, roi en.
    Moi dia diem chi thu 1 lan (ghi vao wikipedia_da_thu.json)."""
    f_thu = os.path.join(N, "wikipedia_da_thu.json")
    da_thu = set(json.load(open(f_thu, encoding="utf-8"))) if os.path.exists(f_thu) else set()
    co = set(w.clus) if len(w) else set()
    can = [r for r in dd.itertuples() if r.clus not in co and not
           ({r.ten} | {x.strip() for x in r.ten_khac.split("|")}) & da_thu]
    print(f"  Wikipedia: tai bo sung cho {len(can)} dia diem (vi -> en)", flush=True)
    moi = []
    for r in can:
        ten_dd = [r.ten] + [x.strip() for x in r.ten_khac.split("|") if x.strip()]
        q = str(r.wikidata).split(";")[0] if str(r.wikidata).startswith("Q") else ""
        for lang in ("vi", "en"):
            ung = []
            if q:
                j = lay_json(f"https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks&format=json"
                             f"&sitefilter={lang}wiki&ids={q}")
                t = j.get("entities", {}).get(q, {}).get("sitelinks", {}).get(f"{lang}wiki", {}).get("title")
                ung += [t] if t else []
            for ten in ten_dd[:3]:
                j = lay_json(f"https://{lang}.wikipedia.org/w/api.php?format=json&action=query&list=search&srlimit=3"
                             f"&srsearch=" + urllib.parse.quote(ten))
                ung += [h["title"] for h in j.get("query", {}).get("search", [])]
                time.sleep(1)
            tim = None
            for t in dict.fromkeys(ung):
                tt, txt = bai_wiki(lang, t)
                time.sleep(1)
                if tt and bai_dung(tt, txt, ten_dd):
                    tim = (tt, txt)
                    break
            if tim:
                moi.append(dict(clus=int(r.clus), ten_dd=r.ten, tieu_de=tim[0], cach_tim=f"bo_sung_{lang}",
                                noi_dung=tim[1], url=f"https://{lang}.wikipedia.org/wiki/" +
                                urllib.parse.quote(tim[0].replace(" ", "_"))))
                break
        da_thu.add(r.ten)
        json.dump(sorted(da_thu), open(f_thu, "w", encoding="utf-8"), ensure_ascii=False)
    if moi:
        w = pd.concat([w, pd.DataFrame(moi)], ignore_index=True)
        tat = pd.read_json(f, lines=True) if os.path.exists(f) else pd.DataFrame()
        pd.concat([tat, pd.DataFrame(moi)], ignore_index=True).to_json(f, orient="records", lines=True, force_ascii=False)
    print(f"  Wikipedia: tim them {len(moi)} bai ({pd.Series([m['cach_tim'] for m in moi]).value_counts().to_dict()})")
    return w


# ============================================================================ Wikipedia
def wikipedia(dd):
    f = os.path.join(N, "wikipedia_dia_diem.jsonl")
    if os.path.exists(f):                                              # da tai: noi lai voi ma clus hien tai THEO TEN
        w = pd.read_json(f, lines=True)
        if "ten_dd" in w:
            ma = {}
            for r in dd.itertuples():
                for t in [r.ten] + [x.strip() for x in r.ten_khac.split("|")]:
                    ma.setdefault(chuan(t), r.clus)
            w["clus"] = w.ten_dd.map(lambda t: ma.get(chuan(t), -1))
            w = w[w.clus >= 0].drop_duplicates(["clus", "tieu_de"])
        return w
    api = "https://vi.wikipedia.org/w/api.php?format=json&"
    tieu_de = {}
    q = {r.clus: r.wikidata.split(";")[0] for r in dd.itertuples() if str(r.wikidata).startswith("Q")}
    ids = list(dict.fromkeys(q.values()))
    for i in range(0, len(ids), 50):
        j = lay_json("https://www.wikidata.org/w/api.php?action=wbgetentities&props=sitelinks&sitefilter=viwiki"
                     "&format=json&ids=" + "|".join(ids[i:i + 50]))
        for qid, e in j.get("entities", {}).items():
            t = e.get("sitelinks", {}).get("viwiki", {}).get("title")
            for c, v in q.items():
                if v == qid and t:
                    tieu_de[c] = (t, "wikidata")
        time.sleep(1)
    for r in dd.itertuples():                                          # chua co: tim theo ten, chi nhan tieu de trung ten
        if r.clus in tieu_de:
            continue
        j = lay_json(api + "action=query&list=search&srlimit=3&srsearch=" + urllib.parse.quote(r.ten))
        for h in j.get("query", {}).get("search", []):
            if giong(h["title"], r.ten) and len(h["title"]) >= 4:
                tieu_de[r.clus] = (h["title"], "tim_ten")
                break
        time.sleep(0.5)
    rows = []
    for c, (t, cach) in tieu_de.items():
        j = lay_json(api + "action=query&prop=extracts&explaintext=1&redirects=1&titles=" + urllib.parse.quote(t))
        for p in j.get("query", {}).get("pages", {}).values():
            txt = p.get("extract", "")
            txt = re.split(r"\n=+\s*(Tham khảo|Chú thích|Liên kết ngoài|Xem thêm|Ghi chú|Đọc thêm)\s*=+", txt)[0]
            if len(txt) >= 100:
                rows.append(dict(clus=int(c), ten_dd=dd.set_index("clus").ten[c], tieu_de=p.get("title", t),
                                 cach_tim=cach, noi_dung=txt,
                                 url="https://vi.wikipedia.org/wiki/" + urllib.parse.quote(p.get("title", t).replace(" ", "_"))))
        time.sleep(0.5)
    w = pd.DataFrame(rows)
    w.to_json(f, orient="records", lines=True, force_ascii=False)
    return w


# ============================================================================ ghep
def bo_ten_sai(dd):
    """Bo ten khac SAI / QUA CHUNG (du_lieu_train/ba_vung/bo_ten_khac.csv, ghi tay co ly do), vd 'Phu Xuan' cua cau Phu Xuan;
    THEM ten tieng Viet cho dia diem mang ten tieng Anh (them_ten_khac.csv, vd 'Hoi quan Trieu Chau') -> do ten + che ten."""
    f = os.path.join(B, "them_ten_khac.csv")
    if os.path.exists(f):
        for r in pd.read_csv(f, encoding="utf-8-sig").itertuples():
            for i in dd.index[dd.ten == r.ten]:
                cu = [x.strip() for x in str(dd.at[i, "ten_khac"]).split("|") if x.strip()]
                moi = [x.strip() for x in r.ten_khac_them.split(";") if chuan(x) not in {chuan(y) for y in cu}]
                dd.at[i, "ten_khac"] = " | ".join(cu + moi)
    f = os.path.join(B, "bo_ten_khac.csv")
    if not os.path.exists(f):
        return dd
    for r in pd.read_csv(f, encoding="utf-8-sig").itertuples():
        bo = {chuan(x) for x in r.ten_khac_bo.split(";")}
        for i in dd.index[dd.ten == r.ten]:
            for cot in ("ten_khac", "ten_ung_dung"):
                dd.at[i, cot] = " | ".join(x.strip() for x in str(dd.at[i, cot]).split("|")
                                           if x.strip() and chuan(x) not in bo)
    return dd


def bai_dia_danh(trang, tieu_de, ten_cac_dd):
    """Bai 'nhac ten' chi nhan khi la bai ve DIA DANH (khong phai nhan vat / su kien): bai tong quan cua vung,
    hoac tieu de co tu chi loai, hoac tieu de trung / chua ten mot dia diem."""
    from thu_nhac_ten_wiki import TONG_QUAN                             # import trong ham: tranh import vong
    if "wikivoyage" in trang:                                          # Wikivoyage: chi bai du lich cua vung
        return tieu_de in TONG_QUAN.get(trang, [])
    if chuan(tieu_de) in THANH_PHO:                                    # bai ca thanh pho: nhieu cau hanh chinh / kinh te
        return False
    if tieu_de in TONG_QUAN.get(trang, []):
        return True
    ngoac = " ".join(re.findall(r"\((.*?)\)", chuan(tieu_de)))
    t = " ".join(chuan(re.sub(r"\(.*?\)", " ", tieu_de)).split())
    if SU_KIEN.search(t) or HANH_CHINH.search(ngoac):
        return False
    tu_loai = rf"(?:{LOAI.pattern[8:-7]}|{DIA_DANH_THEM.pattern[8:-7]}|dãy)"   # bo (?<!\w)( ... )(?!\w)
    return bool(re.match(rf"{tu_loai}(?!\w)", t) or re.search(rf"(?<!\w){tu_loai}$", t)) or t in ten_cac_dd


def main():
    random.seed(0)
    dd = bo_ten_sai(pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna(""))
    cu = pd.read_json(os.path.join(B, "ba_vung-cau-hoi.jsonl"), lines=True)
    ten_cua = {}                                                       # clus -> moi cach goi (da chuan hoa)
    ten = {}                                                           # cach goi -> clus (cach goi dau tien)
    for r in dd.itertuples():
        ds = []
        for t in [r.ten] + r.ten_khac.split("|") + r.ten_ung_dung.split("|"):
            t = chuan(t)
            if len(t) >= 6 and len(t.split()) >= 2 and t not in ("hội an", "đà nẵng", "thành phố huế", "thừa thiên huế"):
                ds.append(t)
                ten.setdefault(t, r.clus)
        ten_cua[r.clus] = sorted(set(ds), key=len, reverse=True)
    pat = re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in sorted(ten, key=len, reverse=True)) + r")(?!\w)")
    # ten RUT GON chi dung de CHE (khong dung de do ten): 'helio', 'non nuoc'... -> tranh lot ten trong cau trang rieng
    f = os.path.join(B, "che_them.csv")
    if os.path.exists(f):
        ma_ten = dict(zip(dd.ten, dd.clus))
        for r in pd.read_csv(f, encoding="utf-8-sig").itertuples():
            if r.ten in ma_ten:
                c = ma_ten[r.ten]
                ten_cua[c] = ten_cua[c] + [chuan(x) for x in r.tu_che.split(";") if chuan(x) not in ten_cua[c]]
    wp = wikipedia(dd)
    wp = bo_sung_wikipedia(dd, wp, os.path.join(N, "wikipedia_dia_diem.jsonl"))
    ten_goc = {r.clus: [r.ten] + [x.strip() for x in r.ten_khac.split("|") if x.strip()] for r in dd.itertuples()}
    wp = wp[wp.clus.isin(ten_goc)].copy()
    wp["dung"] = [bai_dung(r.tieu_de, r.noi_dung, ten_goc[r.clus]) for r in wp.itertuples()]
    # tieu de TRUNG HET ten (hoac ten khac) cua dia diem khac -> bai thuoc dia diem do; ten chung cua >= 2 dia diem -> bo
    chu = {}
    for c, ds in ten_goc.items():
        for t in ds:
            chu.setdefault(chuan(t), set()).add(c)
    for i in wp.index:
        ex = chu.get(chuan(re.sub(r"\(.*?\)", " ", wp.at[i, "tieu_de"])), set())
        if ex and (wp.at[i, "clus"] not in ex or len(ex) >= 2):
            wp.at[i, "dung"] = False
    bo = wp[~wp.dung]
    print(f"  Wikipedia: {len(wp)} bai, LOAI {len(bo)} bai khong dung dia diem: " +
          "; ".join(f"{dd.set_index('clus').ten[c]} -> {t}" for c, t in zip(bo.clus, bo.tieu_de)), flush=True)
    wp = wp[wp.dung]
    wp.drop(columns="dung").to_json(os.path.join(N, "wikipedia_dia_diem_da_kiem.jsonl"), orient="records", lines=True,
                                    force_ascii=False)
    iv = pd.read_csv(os.path.join(N, "trang_ivivu.csv"))
    nguon = []                                                         # (ten nguon, ma tai lieu, van ban, clus co dinh)
    nguon += [("wikipedia", f"wiki:{r.clus}", r.noi_dung, int(r.clus)) for r in wp.itertuples()]
    wv = pd.read_csv(os.path.join(B, "wikivoyage_listing.csv")).fillna("")
    # mo ta Wikivoyage thuoc CHINH listing do -> gan thang cho dia diem cua listing (mo ta thuong khong nhac lai ten)
    for r in wv.itertuples():
        if r.mo_ta:
            c = next((ten[chuan(t)] for t in [r.ten] + str(r.ten_khac).strip("[]").replace("'", "").split(",")
                      if chuan(t) in ten), None)
            nguon.append(("wikivoyage", f"wv:{r.ma}", r.mo_ta, c))
    # bai Wikipedia / Wikivoyage KHAC co nhac ten dia diem (thu_thap/thu_nhac_ten_wiki.py) -> do ten tung cau.
    # Bai trung bai rieng cua dia diem (da dung o tren) -> CUNG nhom chia tap de cau giong nhau khong roi 2 tap.
    f_wn = os.path.join(N, "wiki_nhac_ten.jsonl")
    if os.path.exists(f_wn):
        rieng = {chuan(r.tieu_de): f"wiki:{r.clus}" for r in wp.itertuples()}
        wn = pd.read_json(f_wn, lines=True)
        wn = wn[wn.giu].drop_duplicates(["trang", "tieu_de"])
        tat_ca_ten = {t for ds in ten_cua.values() for t in ds}
        n0 = len(wn)
        wn = wn[[bai_dia_danh(r.trang, r.tieu_de, tat_ca_ten) for r in wn.itertuples()]]
        print(f"  wiki_nhac_ten: {n0} bai co nhac vung -> giu {len(wn)} bai ve dia danh", flush=True)
        nguon += [("wiki_nhac_ten", rieng.get(chuan(r.tieu_de), f"wn:{r.trang}:{r.tieu_de}"), r.noi_dung, None)
                  for r in wn.itertuples()]
    # trang web mo ta (thu_thap/thu_trang_web_dia_diem.py) cho dia diem khong co bai Wikipedia / Wikivoyage:
    # trang RIENG -> gan thang cho dia diem; trang chung -> do ten tung cau
    f_web = os.path.join(N, "trang_web_dia_diem.csv")
    if os.path.exists(f_web):
        web = pd.read_csv(f_web, encoding="utf-8-sig").fillna("")
        web = web[(web.kiem_ok.astype(str) == "True") & (web.so_doan > 0)]
        ma_ten = dict(zip(dd.ten, dd.clus))
        nguon += [("web_mo_ta", f"web:{r.url}", r.noi_dung,
                   int(ma_ten[r.ten_dd]) if int(r.rieng) and r.ten_dd in ma_ten else None) for r in web.itertuples()]
    bb = pd.read_csv(os.path.join(N, "bai_bao_du_lich.csv")).fillna("")
    nguon += [("bao", f"bao:{r.url}", r.noi_dung, None) for r in bb.itertuples()]
    for r in iv.itertuples():
        loai = "ivivu_tour" if r.loai_trang == "tour" else "ivivu_luu_tru"
        nguon.append((loai, f"iv:{r.ten_tour if isinstance(r.ten_tour, str) and r.ten_tour else r.Index}", r.noi_dung, None))
    tr = pd.read_csv(os.path.join(N, "tripadvisor_review.csv")).fillna("")
    nguon += [("tripadvisor", f"ta:{r.khach_san_id}", r.noi_dung, None) for r in tr.itertuples()]
    hb = pd.read_csv(os.path.join(N, "review_khia_canh_hienbm.csv")).fillna("")
    nguon += [("hienbm", f"hb:{r.Index}", r.noi_dung, None) for r in hb.itertuples()]

    da_co = set(zip(cu.clus, cu.cau_goc.map(chuan)))
    thong = {}
    out = {}
    for ng, ma, txt, co_dinh in nguon:
        st = thong.setdefault(ng, dict(cap_tho=0, loai_nhieu=0, giu=0))
        for s in tach(txt):
            cs = chuan(s)
            if co_dinh is not None:
                dich = {co_dinh}
                if ng == "web_mo_ta" and {ten[k] for k in pat.findall(cs)} - dich:   # cau trang rieng nhac dia diem khac
                    continue
            else:
                khop = pat.findall(cs)
                if ng in DUNG_TRONG_REVIEW:
                    khop = [k for k in khop if LOAI.search(k) or len(k.split()) >= 3]
                if ng == "wiki_nhac_ten":
                    khop = [k for k in khop if not re.search(TRUOC_HC + re.escape(k), cs)]
                dich = {ten[k] for k in khop}
            if not dich:
                continue
            st["cap_tho"] += len(dich)
            if NHIEU.search(s) or len(dich) > 3 or (ng.startswith("ivivu") and LICH_TRINH.search(s)) or \
                    (ng in DUNG_TRONG_REVIEW and ng != "wiki_nhac_ten" and KHACH_SAN.search(s)) or \
                    (ng in ("wiki_nhac_ten", "web_mo_ta") and DIA_CHI.search(s)) or \
                    (ng == "web_mo_ta" and (WEB_RAC.search(s) or WEB_MEO.search(s) or len(s.split()) < 8)):
                st["loai_nhieu"] += len(dich)
                continue
            for c in dich:
                x = " " + cs + " "
                for t in ten_cua[c]:
                    x = x.replace(" " + t + " ", " [địa điểm] ")
                for v in TU_VUNG:
                    x = x.replace(" " + v + " ", " ")
                x = " ".join(x.split())
                if len(x.split()) < 6 or (co_dinh is None and "[địa điểm]" not in x) or (c, cs) in da_co:
                    continue
                k = (c, x[:200])
                if k not in out:
                    out[k] = dict(clus=int(c), cau_che=x, cau_goc=s[:400], nhom=ma, nguon=ng)
                    st["giu"] += 1
    moi = pd.DataFrame(out.values())
    # ---- toi da TOI_DA cau / dia diem: uu tien nguon mo ta, roi ngau nhien
    moi["uu"] = moi.nguon.map(UU_TIEN)
    moi["r"] = [random.random() for _ in range(len(moi))]
    co_cu = cu.groupby("clus").size()
    moi = moi.sort_values(["clus", "uu", "r"])
    moi["thu_tu"] = moi.groupby("clus").cumcount() + moi.clus.map(co_cu).fillna(0)
    bi_cat = int((moi.thu_tu >= TOI_DA).sum())
    moi = moi[moi.thu_tu < TOI_DA].copy()
    moi["tap"] = moi.nhom.map(nhom_tap)
    moi = moi[["clus", "cau_che", "cau_goc", "tap", "nhom", "nguon"]]
    with open(os.path.join(B, "ba_vung-cau-hoi-ngoai.jsonl"), "w", encoding="utf-8") as f:
        for x in moi.to_dict("records"):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    cu2 = cu.assign(nhom=cu.nhom_tour.map(lambda n: f"tour:{n}"), nguon="tour")[moi.columns]
    tat = pd.concat([cu2, moi], ignore_index=True)
    # ---- tach chua Linh Ung theo noi dung cau
    ma = dict(zip(dd.ten, dd.clus))
    if "Chùa Linh Ứng Bà Nà" in ma:
        goc = ma["Chùa Linh Ứng Bà Nà"]
        doi = 0
        for i in tat.index[tat.clus == goc]:
            s = tat.at[i, "cau_goc"]
            if BA_NA_RE.search(s):
                continue
            for dich, p in LINH_UNG:
                if dich in ma and p.search(s):
                    tat.at[i, "clus"] = ma[dich]
                    doi += 1
                    break
        print(f"  tach chua Linh Ung: chuyen {doi} cau sang Bai But / Non Nuoc")
    with open(os.path.join(B, "ba_vung-cau-hoi-ngoai.jsonl"), "w", encoding="utf-8") as f:
        for x in tat[tat.nguon != "tour"].to_dict("records"):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(os.path.join(B, "ba_vung-cau-hoi-tat-ca.jsonl"), "w", encoding="utf-8") as f:
        for x in tat.to_dict("records"):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    so = tat.groupby("clus").size().reindex(dd.clus, fill_value=0)
    tk = dict(nguon=thong, bi_cat_vi_vuot_150=bi_cat, cau_moi=len(moi), cau_moi_theo_nguon=moi.nguon.value_counts().to_dict(),
              cau_moi_theo_tap=moi.tap.value_counts().to_dict(), cau_tour_cu=len(cu), tong=len(tat),
              tong_theo_tap=tat.tap.value_counts().to_dict(), dia_diem=len(dd), dia_diem_co_cau=int((so > 0).sum()),
              dia_diem_co_5_cau=int((so >= 5).sum()), dia_diem_co_20_cau=int((so >= 20).sum()),
              dia_diem_mo_rong_co_cau=int((so[dd.nguon.str.startswith("mo_rong").values] > 0).sum()),
              wikipedia_bai=len(wp))
    json.dump(tk, open(os.path.join(B, "thong_ke_cau_ngoai.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in tk.items():
        print(f"  {k:<26} {v}")


if __name__ == "__main__":
    main()

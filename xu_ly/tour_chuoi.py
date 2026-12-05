# -*- coding: utf-8 -*-
"""
TRICH CHUOI DIA DIEM tu van ban lich trinh tour (data_tour/*/*.json) -> bo du lieu "hanh trinh" Viet Nam cung dinh
dang voi data_vn/<tp> (doc bang vn_train.doc_vn).

1. LOC TOUR TRONG NUOC: tieu de / tieu de ngay / dau mo ta co dia danh Viet Nam va khong co dia danh nuoc ngoai.
2. TU DIEN TEN (gazetteer): ten Overture Places VN (1,57 trieu muc, moi loai hinh) + Wikidata (tu_dien_vn.csv).
   Chi giu ten "co tinh du lich": bat dau bang tu loai dia diem (chua, den, cho, bao tang, ho, thac, hang, bai, dao,
   pho, ban, lang, dinh, cau, nha tho...) HOAC thuoc loai hinh du lich cua Overture HOAC co trong Wikidata;
   >= 2 am tiet; bo ten tinh / thanh pho. Khop NGUYEN TEN da chuan hoa (chu thuong, giu dau; nguon tieng Anh: bo dau).
3. TIM TEN TRONG MO TA tung ngay: quet trai -> phai, uu tien cum dai nhat (2-8 am tiet), giu thu tu xuat hien.
4. CHON VI TRI khi ten trung nhieu noi: diem moc = tam vung cua ngay (theo tu khoa trong tieu de ngay / tieu de
   tour), neu khong co thi trung vi cac ten chi co 1 vi tri; chon ung vien gan diem moc nhat; bo neu > 120 km.
5. GOP DIA DIEM: cac vi tri cach nhau < 150 m -> 1 dia diem (clus). Lien tiep trung nhau -> gop.
6. NHOM TOUR GAN TRUNG (cung tuyen, khac ngay khoi hanh / gia): Jaccard tap dia diem >= 0.6 -> cung nhom; tour_train.py
   chia train/val/test THEO NHOM de tranh ro ri.

Gio: tour khong co gio chinh xac cho tung diem -> gan gio GIA LAP theo thu tu (8:00 + 90 phut x vi tri) de dung chung
pipeline; dac trung gio vi vay chi phan anh thu tu trong ngay (ghi trong ghi_chu_han_che.md).

Ket qua: du_lieu_train/tour_vn/tour_vn-dia-diem.csv, tour_vn-luot-ghe.csv, tour_vn-ngay.csv (trail_id -> tour, nhom, vung)

CHAY (tu thu muc tripbuilder):
    python xu_ly/tour_chuoi.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import glob
import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

from yfcc_hanh_trinh import km_ma_tran

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
RA = os.path.join(HERE, "du_lieu_train", "tour_vn")
NGUON_ANH = {"exotravel", "gadventures", "intrepid", "goldentour"}

# tam vung (lat, lon) + tu khoa (khong dau) de dat diem moc cho tung ngay
VUNG = {
    "Hà Nội": (21.03, 105.85, "ha noi|hanoi"), "Hạ Long": (20.95, 107.07, "ha long|halong|lan ha|tuan chau|quang ninh|yen tu"),
    "Cát Bà": (20.73, 107.05, "cat ba|hai phong"), "Ninh Bình": (20.25, 105.97, "ninh binh|trang an|tam coc|bai dinh|hoa lu"),
    "Sa Pa": (22.34, 103.84, "sapa|sa pa|fansipan|lao cai|bac ha"), "Hà Giang": (22.82, 104.98, "ha giang|dong van|lung cu|meo vac"),
    "Cao Bằng": (22.67, 106.26, "cao bang|ban gioc|ba be"), "Mộc Châu": (20.85, 104.65, "moc chau"),
    "Mai Châu": (20.66, 105.08, "mai chau|hoa binh|pu luong"), "Tây Bắc": (21.80, 104.10, "mu cang chai|dien bien|lai chau|tu le|nghia lo|yen bai"),
    "Phong Nha": (17.59, 106.28, "quang binh|phong nha|dong hoi"), "Huế": (16.46, 107.59, "hue"),
    "Đà Nẵng": (16.05, 108.22, "da nang|danang|ba na|son tra|ngu hanh son|my khe"), "Hội An": (15.88, 108.33, "hoi an|hoian|my son|cu lao cham"),
    "Lý Sơn": (15.38, 109.12, "ly son|quang ngai"), "Quy Nhơn": (13.78, 109.22, "quy nhon|binh dinh|ky co|eo gio"),
    "Phú Yên": (13.10, 109.30, "phu yen|tuy hoa|ganh da dia"), "Nha Trang": (12.24, 109.19, "nha trang|cam ranh|khanh hoa"),
    "Ninh Thuận": (11.56, 108.99, "ninh thuan|phan rang|vinh hy"), "Đà Lạt": (11.94, 108.44, "da lat|dalat|lam dong"),
    "Phan Thiết": (10.93, 108.10, "phan thiet|mui ne|binh thuan"), "Tây Nguyên": (12.67, 108.04, "buon ma thuot|dak lak|pleiku|gia lai|kon tum|tay nguyen"),
    "TP.HCM": (10.78, 106.70, "ho chi minh|hcm|sai gon|saigon|cu chi"), "Vũng Tàu": (10.35, 107.08, "vung tau|ba ria|ho tram"),
    "Tây Ninh": (11.37, 106.12, "tay ninh|ba den"), "Cát Tiên": (11.42, 107.43, "cat tien|dong nai"),
    "Mỹ Tho - Bến Tre": (10.30, 106.37, "my tho|ben tre|tien giang|thoi son|vinh long|cai be"),
    "Cần Thơ": (10.03, 105.78, "can tho|cai rang|soc trang|hau giang"), "Châu Đốc": (10.70, 105.12, "chau doc|an giang|tra su|nui cam"),
    "Hà Tiên": (10.38, 104.48, "ha tien|kien giang|rach gia"), "Cà Mau": (9.18, 105.15, "ca mau|dat mui|bac lieu"),
    "Phú Quốc": (10.22, 103.96, "phu quoc"), "Côn Đảo": (8.69, 106.61, "con dao"),
}
# tu loai dia diem o dau ten (co dau, chu thuong)
DAU = ("chùa", "đền", "đình", "miếu", "chợ", "bảo tàng", "hồ", "núi", "thác", "động", "hang", "bãi", "đảo", "vịnh", "phố",
       "làng", "bản", "cầu", "lăng", "dinh", "nhà thờ", "công viên", "khu du lịch", "cột cờ", "tháp", "thành", "hoàng thành",
       "văn miếu", "nhà cổ", "hội quán", "suối", "đèo", "đồi", "vườn quốc gia", "rừng", "thiền viện", "tu viện", "nhà tù",
       "địa đạo", "nhà hát", "quảng trường", "cung", "điện", "khu di tích", "di tích", "phủ", "cồn", "mũi", "ghềnh",
       "đầm", "phá", "sông", "bến", "thung lũng", "cánh đồng", "vườn", "tượng", "nhà lưu niệm", "đài", "kinh thành",
       "pagoda", "temple", "museum", "lake", "market", "cave", "beach", "bay", "island", "mountain", "waterfall")
LOAI_DL = re.compile(r"historic|monument|landmark|museum|gallery|place_of_worship|temple|pagoda|church|religious|park|"
                     r"beach|lake|island|mountain|waterfall|cave|bay|nature|zoo|aquarium|amusement|market|attraction|"
                     r"bridge|palace|castle|fort|memorial|plaza|cultural|river|botanical|tower|scenic")
NHOM = [(r"^(bảo tàng|nhà hát)|museum|gallery|theatre|nha_hat", "Bảo tàng & nghệ thuật"),
        (r"^(chùa|đền|đình|miếu|nhà thờ|thiền viện|tu viện|phủ|pagoda|temple)|worship|religious|church", "Đền, chùa & nhà thờ"),
        (r"^(chợ|phố)|market|shopping|mall", "Chợ & mua sắm"),
        (r"^(lăng|dinh|cung|điện|hoàng thành|kinh thành|thành|văn miếu|di tích|khu di tích|nhà tù|địa đạo|cột cờ|tháp|"
         r"nhà cổ|hội quán|nhà lưu niệm|tượng|đài)|historic|monument|memorial|fort|castle|palace", "Di tích lịch sử"),
        (r"^(núi|thác|động|hang|bãi|đảo|vịnh|suối|đèo|đồi|vườn quốc gia|rừng|cồn|mũi|ghềnh|đầm|phá|sông|thung lũng|"
         r"cánh đồng)|beach|island|mountain|waterfall|cave|bay|nature|national_park|river", "Thiên nhiên"),
        (r"^(khu du lịch)|amusement|theme_park|water_park|zoo|aquarium|vinwonders|sun world", "Vui chơi giải trí"),
        (r"^(hồ|công viên|vườn)|park|lake|garden|botanical", "Công viên, hồ & cảnh quan")]
TINH_63 = ["An Giang", "Bà Rịa - Vũng Tàu", "Bạc Liêu", "Bắc Giang", "Bắc Kạn", "Bắc Ninh", "Bến Tre", "Bình Dương",
           "Bình Định", "Bình Phước", "Bình Thuận", "Cà Mau", "Cao Bằng", "Cần Thơ", "Đà Nẵng", "Đắk Lắk", "Đắk Nông",
           "Điện Biên", "Đồng Nai", "Đồng Tháp", "Gia Lai", "Hà Giang", "Hà Nam", "Hà Nội", "Hà Tĩnh", "Hải Dương",
           "Hải Phòng", "Hậu Giang", "Hòa Bình", "Hưng Yên", "Khánh Hòa", "Kiên Giang", "Kon Tum", "Lai Châu", "Lâm Đồng",
           "Lạng Sơn", "Lào Cai", "Long An", "Nam Định", "Nghệ An", "Ninh Bình", "Ninh Thuận", "Phú Thọ", "Phú Yên",
           "Quảng Bình", "Quảng Nam", "Quảng Ngãi", "Quảng Ninh", "Quảng Trị", "Sóc Trăng", "Sơn La", "Tây Ninh",
           "Thái Bình", "Thái Nguyên", "Thanh Hóa", "Thừa Thiên Huế", "Tiền Giang", "TP Hồ Chí Minh", "Trà Vinh",
           "Tuyên Quang", "Vĩnh Long", "Vĩnh Phúc", "Yên Bái"]
LOP_HC = {"district", "district-level town of Vietnam", "provincial city of Vietnam", "former provinces of Vietnam",
          "urban district", "provinces of Vietnam", "big city", "second-level administrative division",
          "province of South Vietnam", "province of French Indochina", "border city", "special zones of Vietnam",
          "commune-level town of Vietnam"}
# cau noi ve diem hen / don khach -> bo truoc khi tim ten (vd "tap trung tai Nha hat Lon")
DIEM_HEN = re.compile(r"[^.\n]*(điểm hẹn|tập trung tại|đón quý khách tại|đón khách tại|xe đón|meeting point|pick up|"
                      r"picked up|văn phòng|trả khách|kết thúc chương trình|tiễn khách)[^.\n]*", re.I)
# cum viet hoa nhung la tu chung / ten dich vu, khong phai dia diem
TU_CHUNG = {"hoàng gia", "thủ đô", "trung tâm", "du thuyền", "khách sạn", "nhà hàng", "hướng dẫn viên", "quý khách",
            "việt nam", "miền nam", "miền bắc", "miền trung", "đông dương", "di sản", "di sản văn hóa", "kỳ quan",
            "thế giới", "unesco", "royal", "heritage", "old quarter", "city tour", "free time", "hotel", "airport",
            "làng chài", "phòng tranh", "đài loan", "phố cổ", "phố phường", "núi rừng", "bến thành", "phố mỹ",
            "nhà hát lớn", "bạch long", "đảo ngọc", "cố đô", "đất phật", "chợ đêm", "phố đi bộ", "bảo tàng",
            "công viên nước", "khu du lịch", "nhà yến", "ga cáp treo", "cáp treo", "bến du thuyền", "cảng",
            "đi du lịch", "du lịch", "dương đông", "an thới", "bãi cháy hạ long", "biệt thự", "xuân thiều"}
# ten muc VUNG (tu loai / tinh tu + ten tinh thanh), vd "đảo phú quốc", "cố đô huế", "phố phường hà nội"
DAU_VUNG = re.compile(r"^(đảo ngọc|đảo|cố đô|phố phường|núi rừng|thành phố|thủ đô|xứ|miền|vùng|đất|thị trấn|"
                      r"tỉnh|biển|cao nguyên|đồng bằng|thiên đường|tây nguyên|núi rừng tây bắc|tây bắc|đông bắc)\s(.+)$")
PHUT = {"Bảo tàng & nghệ thuật": 60, "Di tích lịch sử": 45, "Đền, chùa & nhà thờ": 30, "Chợ & mua sắm": 45,
        "Công viên, hồ & cảnh quan": 30, "Quảng trường, phố & công trình": 20, "Thiên nhiên": 90, "Vui chơi giải trí": 180}


def chuan(s):
    """chu thuong, NFC, bo ky tu la -> chuoi am tiet cach nhau 1 dau cach (GIU dau)."""
    s = unicodedata.normalize("NFC", str(s).lower())
    return " ".join(re.sub(r"[^\w]+", " ", s).split())


def bo_dau(s):
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


NUOC_NGOAI = ("seoul|bangkok|singapore|tokyo|osaka|bac kinh|beijing|thuong hai|shanghai|han quoc|korea|nhat ban|japan|"
              "thai lan|thailand|trung quoc|china|dai loan|taiwan|chau au|europe|campuchia|cambodia|laos|nuoc lao|vien chan|"
              "bali|dubai|hong kong|malaysia|siem reap|phnom penh|luang prabang|melbourne|sydney|nuoc uc|canada|con minh|"
              "le giang|truong gia gioi|an do|india|tho nhi ky|ai cap|quang chau|myanmar|angkor|chiang mai|indonesia|"
              "philippines|cebu|maldives|sri lanka|nepal|hoa ky|nuoc my|paris|du lich duc|nuoc duc|munich|berlin|tay uc|"
              "du lich uc|nuoc uc|chau uc|chau my|"
              "trung my|nam my|bac my|cuba|havana|mexico|panama|perth|new york|los angeles|san francisco|las vegas|"
              "chau phi|nam phi|kenya|ma roc|morocco|du lich y|nuoc y|rome|milan|venice|thuy si|ha lan|du lich bi|"
              "anh quoc|london|scotland|"
              "bac au|dong au|tay ban nha|bo dao nha|hy lap|na uy|phan lan|thuy dien|dan mach|iceland|du lich nga|"
              "nuoc nga|moscow|"
              "kazakhstan|uzbekistan|georgia|israel|jordan|mong co|bhutan|new zealand|hawaii|alaska|ma cao|macau|"
              "busan|jeju|hokkaido|kyoto|nagoya|fukuoka|da lien|tay an|thanh do|truong khanh|trung khanh|hang chau|"
              "to chau|nam kinh|quy chau|tan cuong|tay tang|mauritius|madagascar|brunei|singapore|kuala lumpur|"
              "penang|malacca|phuket|pattaya|krabi|chiang rai|vientiane|xieng khouang|pakse|nam ninh|huu nghi quan|"
              "bang tuong|quang tay|thai binh co tran|duc thien")
VN_TU = "|".join(v[2] for v in VUNG.values()) + "|viet nam|vietnam|mekong|mien tay|mien bac|mien trung|tay bac|dong bac"


def trong_nuoc(t):
    x = bo_dau(chuan(t["tieu_de"] + " " + " ".join(d["tieu_de"] + " " + d["mo_ta"][:150] for d in t["ngay"])))
    return t.get("nguon", "vietravel") == "vietravel" or (
        re.search(rf"\b({VN_TU})\b", x) is not None and re.search(rf"\b({NUOC_NGOAI})\b", x) is None)


def cac_vung(s):
    """Cac vung duoc nhac trong chuoi, theo thu tu xuat hien."""
    x = bo_dau(chuan(s))
    vt = []
    for ten, (la, lo, p) in VUNG.items():
        m = re.search(rf"\b({p})\b", x)
        if m:
            vt.append((m.start(), ten))
    return [t for _, t in sorted(vt)]


def vung_cua(s):
    """Vung cua tu khoa xuat hien SOM NHAT trong chuoi (khong theo thu tu tu dien)."""
    x = bo_dau(chuan(s))
    tot, vt = None, 10 ** 9
    for ten, (la, lo, p) in VUNG.items():
        m = re.search(rf"\b({p})\b", x)
        if m and m.start() < vt:
            tot, vt = ten, m.start()
    return tot


def tu_dien():
    """ten chuan -> mang (lat, lon, loai, nguon) ; va tap ten hanh chinh can bo."""
    ov = pd.read_parquet(os.path.join(HERE, "..", "overture_vn", "ov_vn_2026-09-23.1.parquet"),
                         columns=["ten", "ten_vi", "ten_en", "loai", "lat", "lon"])
    wd = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
    hanh_chinh = set()
    for v in VUNG:
        hanh_chinh.add(chuan(v))
    for p in VN_TU.split("|"):
        hanh_chinh.add(p)
    hanh_chinh |= {"việt nam", "hà nội", "sài gòn", "thành phố hồ chí minh", "tp hồ chí minh", "hồ chí minh", "miền tây",
                   "miền bắc", "miền trung", "tây nguyên", "tây bắc", "đông bắc", "hội an", "đà nẵng", "huế", "nha trang",
                   "đà lạt", "phú quốc", "côn đảo", "sa pa", "sapa", "hạ long", "ninh bình", "cần thơ", "quy nhơn", "vũng tàu"}
    hanh_chinh |= {chuan(x) for x in TINH_63}
    # tinh / huyen / thi xa / thi tran tu Wikidata (KHONG lay xa, phuong: nhieu ten trung diem du lich, vd Bai Chay)
    f_hc = os.path.join(HERE, "data_tour", "hanh_chinh_vn_tho.csv")
    if os.path.exists(f_hc):
        hc = pd.read_csv(f_hc, encoding="utf-8-sig")
        for x in hc.loc[hc["lop"].isin(LOP_HC), "ten"].dropna().map(chuan):
            hanh_chinh.add(x)
            hanh_chinh.add(re.sub(r"^(tỉnh|thành phố|huyện|quận|thị xã|thị trấn|tp) ", "", x))
    rows = []
    for col in ["ten", "ten_vi", "ten_en"]:
        x = ov[ov[col].notna()]
        rows.append(pd.DataFrame({"k": x[col].map(chuan), "lat": x["lat"], "lon": x["lon"], "loai": x["loai"].fillna(""),
                                  "nguon": "overture"}))
    rows.append(pd.DataFrame({"k": wd["ten"].map(chuan), "lat": wd["latitude"], "lon": wd["longitude"],
                              "loai": wd["nhom"].fillna(""), "nguon": "wikidata"}))
    g = pd.concat(rows, ignore_index=True)
    g = g[(g["k"].str.count(" ") >= 1) & (g["k"].str.count(" ") <= 7)]
    g = g[~g["k"].isin(hanh_chinh) & ~g["k"].map(bo_dau).isin({bo_dau(h) for h in hanh_chinh})]
    # bo ten la don vi hanh chinh / thanh pho (vd "thành phố hà nội", "ho chi minh city", "tỉnh ...")
    # (pandas 3 dung regex RE2 cua pyarrow: \b khong hieu chu co dau -> dung so khop tien to bang Python)
    tien_to = ("thành phố ", "tp ", "tỉnh ", "quận ", "huyện ", "thị xã ", "phường ", "xã ", "city ", "province ",
               "district ")
    hc_kd = {bo_dau(h) for h in hanh_chinh}

    def muc_vung(k):
        m = DAU_VUNG.match(k)
        return bool(m) and (bo_dau(m.group(2)) in hc_kd or m.group(2) in ("đại ngàn", "tây bắc", "hà nội"))
    def bi_loai(k):
        return (k in hanh_chinh or bo_dau(k) in hc_kd or k.startswith(tien_to) or
                k.endswith((" city", " province", " district")) or k in TU_CHUNG or muc_vung(k) or k.endswith(" đại ngàn"))
    global BI_LOAI
    BI_LOAI = bi_loai                                   # dung lai cho cum do NER tim ra (tim_mo)
    g = g[~g["k"].map(bi_loai)]
    dau = g["k"].str.startswith(tuple(d + " " for d in DAU))
    dl = g["loai"].str.contains(LOAI_DL) | (g["nguon"] == "wikidata")
    # ten giu lai: bat dau bang tu loai dia diem, hoac co it nhat 1 muc thuoc loai du lich / Wikidata
    k_dl = set(g.loc[dl, "k"])
    g = g[dau | g["k"].isin(k_dl)]
    # uu tien vi tri thuoc loai du lich (neu ten co ca muc du lich lan muc thuong, chi giu muc du lich)
    g["dl"] = dl.loc[g.index] | dau.loc[g.index]
    co_dl = g.groupby("k")["dl"].transform("any")
    g = g[g["dl"] | ~co_dl]
    g = g.drop_duplicates(["k", g["lat"].round(3).name, g["lon"].round(3).name]) if False else \
        g.assign(la3=g["lat"].round(3), lo3=g["lon"].round(3)).drop_duplicates(["k", "la3", "lo3"])
    # ten qua chung chung (> 25 vi tri khac nhau) -> bo
    n = g.groupby("k").size()
    g = g[g["k"].isin(n[n <= 25].index)]
    d = {}
    for k, x in g.groupby("k"):
        d[k] = x[["lat", "lon"]].to_numpy(), x["loai"].tolist()
    d_kd = defaultdict(list)                            # khoa khong dau (nguon tieng Anh)
    for k in d:
        d_kd[bo_dau(k)].append(k)
    return d, d_kd


BI_LOAI = None
LOAI_THUONG_MAI = re.compile(r"restaurant|eatery|cafe|coffee|store|shop|service|hotel|lodging|real_estate|bar$|pub|"
                             r"office|bank|school|education|hospital|clinic|salon|spa|gym|dealer|repair|agency|company|"
                             r"manufacturer|supplier|wholesale|motel|hostel|apartment|beauty|pharmacy|fitness")


class TuDienMo:
    """Tim GAN DUNG cho cum NER khong co nguyen van trong tu dien: ten Overture CHUA cum (hoac nam trong cum),
    trong ban kinh quanh diem moc. Bo cac loai thuong mai (nha hang, cua hang, dich vu...) de tranh 'Cafe Chua Cau'."""

    def __init__(self):
        ov = pd.read_parquet(os.path.join(HERE, "..", "overture_vn", "ov_vn_2026-09-23.1.parquet"),
                             columns=["ten", "loai", "lat", "lon"]).dropna(subset=["ten"])
        ov = ov[~ov["loai"].fillna("").str.contains(LOAI_THUONG_MAI)]
        k = ov["ten"].map(chuan)
        m = (k.str.count(" ") >= 1) & (k.str.count(" ") <= 9)
        self.k = k[m].tolist()
        self.lat, self.lon = ov["lat"][m].to_numpy(), ov["lon"][m].to_numpy()
        self.loai = ov["loai"][m].fillna("").tolist()
        idx = defaultdict(list)
        for i, kk in enumerate(self.k):
            for w in set(kk.split()):
                idx[w].append(i)
        self.idx = {w: np.array(v) for w, v in idx.items()}

    def tim(self, cum, moc_ds, km=40.0):
        """cum (chuan hoa) -> (khoa, mang toa do [[lat, lon]], [loai]) hoac None."""
        w = cum.split()
        h = so_am_dau(cum)
        loi = w[h:] if len(w) - h >= 1 else w
        # cum NER bi cat cut ("chùa linh", "cầu tình") -> qua mo ho: can >= 2 am tiet ten rieng
        if len(loi) < 2:
            return None
        ds = [self.idx.get(x) for x in loi]
        if not loi or any(x is None for x in ds):
            return None
        ung = min(ds, key=len)
        if len(ung) > 20000:
            return None
        la, lo = self.lat[ung], self.lon[ung]
        gan = np.zeros(len(ung), bool)
        for m in moc_ds:
            gan |= km_ma_tran(np.array([m[0]]), np.array([m[1]]), la, lo)[0] <= km
        tot = None
        for i in ung[gan]:
            kk = self.k[i]
            # ten tim duoc chi dai / ngan hon cum toi da 2 am tiet; bo ve, co quan, quan an
            if abs(len(kk.split()) - len(w)) > 2 or kk.startswith(("vé ", "trạm ", "khu nhà ", "khu ăn uống ")) or \
                    re.search(r"government|food_and_drink|rv_park", self.loai[i]):
                continue
            if f" {cum} " in f" {kk} " or (f" {kk} " in f" {cum} " and len(kk.split()) >= 2):
                diem = (kk != cum, abs(len(kk) - len(cum)), not LOAI_DL.search(self.loai[i]))
                if tot is None or diem < tot[0]:
                    tot = (diem, i)
        if tot is None:
            return None
        i = tot[1]
        return self.k[i], np.array([[self.lat[i], self.lon[i]]]), [self.loai[i]]


def so_am_dau(k):
    """So am tiet cua tu loai dia diem o dau ten (0 neu khong co)."""
    for dd in sorted(DAU, key=len, reverse=True):
        if k.startswith(dd + " ") or k == dd:
            return len(dd.split())
    return 0


def tim_ten(text, d, d_kd, anh):
    """Tra ve danh sach ten (khoa) theo thu tu xuat hien, uu tien cum dai nhat.
    Ten rieng tieng Viet viet hoa -> cum khop phai co >= 1 am tiet VIET HOA ngoai tu loai o dau
    (loai 'cung cấp', 'điện thoại', 'nhà thờ' don le...)."""
    goc_tok = re.sub(r"[^\w]+", " ", unicodedata.normalize("NFC", str(text))).split()
    tok = [t.lower() for t in goc_tok]
    if anh:
        tok = [bo_dau(t) for t in tok]
    out, i = [], 0
    while i < len(tok):
        ok = False
        for n in range(min(8, len(tok) - i), 1, -1):
            k = " ".join(tok[i:i + n])
            ks = d_kd.get(k, []) if anh else ([k] if k in d else [])
            if ks:
                h = so_am_dau(ks[0])
                hoa = [t[:1].isupper() for t in goc_tok[i + max(h, 1):i + n]]
                if h == 0:                        # khong co tu loai: am tiet dau cung phai viet hoa
                    hoa = [goc_tok[i][:1].isupper()] + hoa
                if not any(hoa) or (h == 0 and not goc_tok[i][:1].isupper()):
                    continue
                # chu IN HOA toan bo (tieu de ngay) khong cho biet ten rieng -> chi nhan cum mo dau bang tu loai dia diem
                if h == 0 and all(t.isupper() for t in goc_tok[i:i + n] if len(t) > 1):
                    continue
                out.append(ks[0] if len(ks) == 1 else ks)
                i += n
                ok = True
                break
        if not ok:
            i += 1
    return out


def main():
    global RA
    ten_bo = "tour_vn_ner" if "--ner" in sys.argv else os.environ.get("TEN_BO_TOUR", "tour_vn")   # vd tour_vn2
    RA = os.path.join(HERE, "du_lieu_train", ten_bo)
    os.makedirs(RA, exist_ok=True)
    T = []
    for f in sorted(glob.glob(os.path.join(HERE, "data_tour", "*", "*.json"))):
        t = json.load(open(f, encoding="utf-8"))
        t.setdefault("nguon", "vietravel")
        if trong_nuoc(t):
            T.append(t)
    print(f"{len(T)} tour trong nuoc", flush=True)
    d, d_kd = tu_dien()
    print(f"tu dien: {len(d)} ten", flush=True)
    ner = {}
    if "--ner" in sys.argv:                 # dung cum do mo hinh NER (tour_ner.py) tim ra + tim gan dung toa do
        for line in open(os.path.join(HERE, "data_tour", "ner_cum.jsonl"), encoding="utf-8"):
            x = json.loads(line)
            ner[(x["url"], x["ngay"])] = x["cum"]
        mo = TuDienMo()
        print(f"NER: {len(ner)} ngay | tu dien gan dung: {len(mo.k)} ten Overture", flush=True)
    dem_ner = Counter()
    ngay_rows, diem = [], []          # diem: (trail, thu_tu, ten, lat, lon, loai)
    trail = 0
    for ti, t in enumerate(T):
        anh = t["nguon"] in NGUON_ANH
        vung_tour = vung_cua(t["tieu_de"])
        for nd in t["ngay"]:
            mo_ta = re.split(r"\n(Giá tour|Giá từ|Bao gồm|Không bao gồm|Điều kiện|Lưu ý|Ghi chú|Inclusions|Price)\b", nd["mo_ta"])[0]
            mo_ta = DIEM_HEN.sub(" ", mo_ta)
            ten_td = tim_ten(nd["tieu_de"] + "\n" + mo_ta, d, d_kd, anh)
            if ner and (t["url"], nd["ngay"]) in ner:
                moc_n = cac_vung(nd["tieu_de"]) or cac_vung(mo_ta[:300]) or cac_vung(t["tieu_de"])
                moc_n = [np.array(VUNG[v][:2]) for v in moc_n]
                ten = []
                for c in ner[(t["url"], nd["ngay"])]:
                    k = chuan(c)
                    if len(k.split()) < 2 or BI_LOAI(k):
                        dem_ner["loai"] += 1
                        continue
                    if anh:
                        if d_kd.get(bo_dau(k)):
                            ten.append(d_kd[bo_dau(k)][0])
                            dem_ner["khop"] += 1
                        continue
                    if k in d:
                        ten.append(k)
                        dem_ner["khop"] += 1
                    elif moc_n:
                        r = mo.tim(k, moc_n)
                        if r and not BI_LOAI(r[0]):
                            d.setdefault(r[0], (r[1], r[2]))
                            ten.append(r[0])
                            dem_ner["gan_dung"] += 1
                        else:
                            dem_ner["khong_toa_do"] += 1
                    else:
                        dem_ner["khong_toa_do"] += 1
                # GOP: ten do tu dien + ten moi do NER, sap theo vi tri xuat hien trong van ban (chuan hoa)
                van = chuan(nd["tieu_de"] + " " + mo_ta)
                van = " " + (bo_dau(van) if anh else van) + " "

                def vi_tri(k):
                    p = van.find(" " + (bo_dau(k) if anh else k) + " ")
                    return p if p >= 0 else 10 ** 9
                tat_ca = {}
                for x in list(ten_td) + ten:
                    k = x if isinstance(x, str) else x[0]
                    if k not in tat_ca:
                        tat_ca[k] = vi_tri(k)
                dem_ner["tu_dien"] += len(ten_td)
                ten = [k for k, _ in sorted(tat_ca.items(), key=lambda z: z[1])]
            else:
                ten = ten_td
            if not ten:
                continue
            ks = [x if isinstance(x, str) else x[0] for x in ten]
            # diem moc: cac vung nhac trong tieu de ngay (hoac dau mo ta / tieu de tour); VUNG CHINH = vung co nhieu ten
            # khop trong 60 km nhat (vd "HÀ NỘI – PHÚ QUỐC": diem tham quan o Phu Quoc -> vung chinh Phu Quoc)
            moc_ds = cac_vung(nd["tieu_de"]) or cac_vung(mo_ta[:300]) or cac_vung(t["tieu_de"])
            if moc_ds:
                moc_ds = [np.array(VUNG[v][:2]) for v in moc_ds]
            else:
                don = [d[k][0][0] for k in ks if len(d[k][0]) == 1]
                if not don:
                    continue
                moc_ds = [np.median(np.array(don), axis=0)]

            def kc_den(k, m):
                xy = d[k][0]
                return km_ma_tran(np.array([m[0]]), np.array([m[1]]), xy[:, 0], xy[:, 1])[0]
            diem_moc = [sum(kc_den(k, m).min() <= 60 for k in ks) for m in moc_ds]
            thu_tu_moc = [moc_ds[i] for i in sorted(range(len(moc_ds)), key=lambda i: (-diem_moc[i], -i))]
            chon2 = []
            for k in ks:
                xy, loai = d[k]
                # nguon tieng Anh: ten tieng Anh trung nhieu nha hang / cong ty du lich ("Ha Long Bay", "Cu Chi Tunnels"
                # o TP.HCM) -> chi nhan vi tri thuoc loai hinh du lich (Overture) hoac Wikidata
                hop_le = np.array([True] * len(loai)) if not anh else np.array(
                    [bool(LOAI_DL.search(x)) or x in PHUT for x in loai])
                for m in thu_tu_moc:                      # vung chinh truoc, sau do cac vung khac
                    kc = np.where(hop_le, kc_den(k, m), np.inf)
                    j = int(kc.argmin())
                    if kc[j] <= 60:
                        chon2.append((k, xy[j, 0], xy[j, 1], loai[j]))
                        break
            # moi dia diem chi tinh lan nhac DAU TIEN trong ngay (mo ta hay nhac lai ten o phan ghi chu / lua chon)
            da, tmp = set(), []
            for c in chon2:
                if c[0] not in da:
                    da.add(c[0])
                    tmp.append(c)
            chon2 = tmp
            if not chon2:
                continue
            for r, (k, la, lo, loai) in enumerate(chon2):
                diem.append((trail, r, k, la, lo, loai))
            # vung cua ngay = tam vung gan trung vi toa do cac diem thuc te nhat (khong theo thu tu tu khoa)
            m3 = np.median(np.array([[c[1], c[2]] for c in chon2]), axis=0)
            tam = np.array([v[:2] for v in VUNG.values()])
            kc = km_ma_tran(np.array([m3[0]]), np.array([m3[1]]), tam[:, 0], tam[:, 1])[0]
            vung_tt = list(VUNG)[int(kc.argmin())] if kc.min() <= 80 else ""
            ngay_rows.append(dict(trail_id=trail, tour=ti, nguon=t["nguon"], url=t["url"], ngay=nd["ngay"],
                                  vung=vung_tt, so_ten=len(chon2)))
            trail += 1
    P = pd.DataFrame(diem, columns=["trail_id", "thu_tu", "k", "lat", "lon", "loai"])
    N = pd.DataFrame(ngay_rows)
    # gop vi tri < 150 m -> 1 dia diem (union-find tren luoi)
    u = P[["k", "lat", "lon", "loai"]].drop_duplicates(["k", "lat", "lon"]).reset_index(drop=True)
    cha = list(range(len(u)))

    def goc(a):
        while cha[a] != a:
            cha[a] = cha[cha[a]]
            a = cha[a]
        return a
    o = defaultdict(list)
    for i, (la, lo) in enumerate(zip(u["lat"], u["lon"])):
        o[(round(la / 0.002), round(lo / 0.002))].append(i)
    for (a, b), ids in o.items():
        lan = [j for da in (-1, 0, 1) for db in (-1, 0, 1) for j in o.get((a + da, b + db), [])]
        for i in ids:
            for j in lan:
                if j <= i:
                    continue
                kc = km_ma_tran(np.array([u.at[i, "lat"]]), np.array([u.at[i, "lon"]]),
                                np.array([u.at[j, "lat"]]), np.array([u.at[j, "lon"]]))[0, 0]
                # ten khac nhau: chi gop khi rat gan (< 60 m), hoac < 150 m neu 1 ben la ten tieng Anh (khong dau)
                # -> tranh gop day chuyen ca mot khu (vd Lang Bac - chua Mot Cot - Phu Chu tich)
                anh_ij = u.at[i, "k"].isascii() != u.at[j, "k"].isascii()
                if kc < 0.06 or (anh_ij and kc < 0.15):
                    cha[goc(i)] = goc(j)
    # cung ten, cach nhau < 10 km (vinh, nui, ban dao... rong) -> cung dia diem
    for k, ids in u.groupby("k").groups.items():
        ids = list(ids)
        for a in range(len(ids)):
            for b in range(a + 1, len(ids)):
                i, j = ids[a], ids[b]
                if km_ma_tran(np.array([u.at[i, "lat"]]), np.array([u.at[i, "lon"]]),
                              np.array([u.at[j, "lat"]]), np.array([u.at[j, "lon"]]))[0, 0] < 10:
                    cha[goc(i)] = goc(j)
    # ten long nhau (vd "tháp bà" / "tháp bà ponagar", "nam cát tiên" / "vườn quốc gia nam cát tiên"), cach < ~3 km
    def loi(k):
        return re.sub(r"^(khu du lịch|khu di tích|vườn quốc gia|khu bảo tồn|công viên|quần thể|danh thắng|kdl) ", "", k)
    loi_u = [loi(k) for k in u["k"]]
    for i in range(len(u)):
        for j in range(i + 1, len(u)):
            a_, b_ = loi_u[i], loi_u[j]
            ngan, dai = (a_, b_) if len(a_) <= len(b_) else (b_, a_)
            them = (f" {dai} ".replace(f" {ngan} ", " ", 1)).split()
            # long nhau khi ten dai = ten ngan + toi da 2 am tiet, va phan them khong mo dau 1 dia diem khac
            # (tranh gop "lăng bác" voi "chùa một cột" qua muc ghep "lăng bác chùa một cột")
            long_nhau = (len(ngan) >= 6 and f" {ngan} " in f" {dai} " and len(them) <= 2 and
                         so_am_dau(" ".join(them)) == 0)
            if a_ == b_ or long_nhau:
                if abs(u.at[i, "lat"] - u.at[j, "lat"]) < 0.03 and abs(u.at[i, "lon"] - u.at[j, "lon"]) < 0.03:
                    cha[goc(i)] = goc(j)
    u["g"] = [goc(i) for i in range(len(u))]
    P = P.merge(u[["k", "lat", "lon", "g"]], on=["k", "lat", "lon"], how="left")
    # ten dai dien cua dia diem = ten duoc nhac nhieu nhat
    dem = P.groupby(["g", "k"]).size().rename("n").reset_index().sort_values("n", ascending=False)
    ten_g = dem.drop_duplicates("g").set_index("g")["k"]
    toa = P.groupby("g")[["lat", "lon"]].mean()
    loai_g = P.groupby("g")["loai"].agg(lambda s: Counter(s).most_common(1)[0][0])
    nhac = P.groupby("g").size()
    DD = pd.DataFrame({"g": toa.index, "ten": ten_g.reindex(toa.index).values, "latitude": toa["lat"].values,
                       "longitude": toa["lon"].values, "loai_goc": loai_g.reindex(toa.index).values,
                       "so_lan_nhac": nhac.reindex(toa.index).values})

    def nhom_cua(r):
        s = f"{r.ten} {r.loai_goc}"
        for p, n in NHOM:
            if re.search(p, s):
                return n
        return "Quảng trường, phố & công trình"
    DD["nhom"] = [nhom_cua(r) for r in DD.itertuples()]
    DD["time"] = DD["nhom"].map(PHUT) * 60
    DD = DD.sort_values("so_lan_nhac", ascending=False).reset_index(drop=True)
    DD["clus"] = np.arange(len(DD))
    P = P.merge(DD[["g", "clus"]], on="g")
    P = P.sort_values(["trail_id", "thu_tu"])
    P = P[(P["clus"] != P.groupby("trail_id")["clus"].shift())]          # gop lien tiep trung nhau
    # nhom tour gan trung: Jaccard tap dia diem >= 0.6
    tap = P.merge(N[["trail_id", "tour"]], on="trail_id").groupby("tour")["clus"].agg(set)
    tours = list(tap.index)
    cha_t = {t: t for t in tours}

    def goc_t(a):
        while cha_t[a] != a:
            cha_t[a] = cha_t[cha_t[a]]
            a = cha_t[a]
        return a
    chi_so = defaultdict(set)
    for t in tours:
        for c in tap[t]:
            chi_so[c].add(t)
    for a in tours:
        A = tap[a]
        if len(A) < 3:
            continue
        ung = Counter(b for c in A for b in chi_so[c] if b > a)
        for b, chung in ung.items():
            # chi gom bien the CUNG CONG TY (cung chuong trinh, khac ngay khoi hanh / gia); nhieu cong ty cung chon 1
            # tuyen la tin hieu that (khong phai ban sao) - gom ca chuoi lien cong ty tao 1 nhom 111 tour Da Nang
            if T[a]["nguon"] == T[b]["nguon"] and chung / len(A | tap[b]) >= 0.6:
                cha_t[goc_t(a)] = goc_t(b)
    N["nhom_tour"] = N["tour"].map(lambda t: goc_t(t) if t in cha_t else t)
    # luot ghe (gio gia lap theo thu tu)
    P["r"] = P.groupby("trail_id").cumcount()
    base = pd.Timestamp("2020-01-01") + pd.to_timedelta(P["trail_id"], unit="D")
    P["t_dau"] = base + pd.to_timedelta(8 * 60 + 90 * P["r"], unit="m")
    P["t_cuoi"] = P["t_dau"] + pd.to_timedelta(60, unit="m")
    P = P.merge(N[["trail_id", "nhom_tour"]], on="trail_id")
    LG = pd.DataFrame({"trail_id": P["trail_id"], "user_id": "nhom" + P["nhom_tour"].astype(str), "clus": P["clus"],
                       "so_anh": 1, "t_dau": P["t_dau"], "t_cuoi": P["t_cuoi"]})
    vung_dd = P.merge(N[["trail_id", "vung"]], on="trail_id").groupby("clus")["vung"].agg(
        lambda s: Counter(x for x in s if x).most_common(1)[0][0] if any(s) else "")
    DD["vung"] = DD["clus"].map(vung_dd).fillna("")
    DD["ten"] = DD["ten"].str.title() if False else DD["ten"]
    DD[["clus", "ten", "nhom", "latitude", "longitude", "time", "loai_goc", "so_lan_nhac", "vung"]].to_csv(
        os.path.join(RA, f"{ten_bo}-dia-diem.csv"), index=False, encoding="utf-8-sig")
    LG.to_csv(os.path.join(RA, f"{ten_bo}-luot-ghe.csv"), index=False, encoding="utf-8-sig")
    N.to_csv(os.path.join(RA, f"{ten_bo}-ngay.csv"), index=False, encoding="utf-8-sig")
    L = LG.groupby("trail_id").size()
    if dem_ner:
        print("NER:", dict(dem_ner))
    print(f"ngay co >= 1 dia diem: {len(L)} | >= 2 dia diem: {(L >= 2).sum()} | TB {L[L >= 2].mean():.1f} diem/ngay | "
          f"buoc chuyen: {int((L[L >= 2] - 1).sum())} | dia diem: {LG['clus'].nunique()} | "
          f"nhom tour: {N['nhom_tour'].nunique()} / {N['tour'].nunique()} tour")
    v = N.merge(L.rename("n").reset_index(), on="trail_id")
    v = v[v["n"] >= 2]
    print(v.groupby("vung").agg(ngay=("trail_id", "size"), buoc=("n", lambda s: int((s - 1).sum())))
          .sort_values("ngay", ascending=False).to_string())
    print("dia diem nhac nhieu nhat:", ", ".join(f"{r.ten} ({r.so_lan_nhac})" for r in DD.head(25).itertuples()))


if __name__ == "__main__":
    main()

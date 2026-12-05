# -*- coding: utf-8 -*-
"""
BO HIEU CAU YEU CAU DU LICH TIENG VIET BANG HOC MAY (thay cho hieu_cau.py dua tren luat).

Vao : 1 cau tu do, vd "Tôi muốn đi Hà Nội 4 ngày 3 đêm, chi phí là 8 triệu dành cho 1 người, thích ẩm thực, văn hóa"
Ra  : YeuCauChuyenDi (cung kieu voi hieu_cau.py) + danh sach diem den (de lap TUYEN nhieu thanh pho).

KIEN TRUC (scikit-learn, khong can GPU / thu vien ngoai):
  1. GAN NHAN CHUOI (Logistic Regression B/I/O tren tung tu, nhu tour_ner.py): tim cac cum
       DIEM (diem den), NGAY (so ngay), DEM (so dem), TIEN (ngan sach), NGUOI (so nguoi),
       THICH (cum so thich), KTHICH (cum khong thich).
     Dac trung: tu (da bo dau) va lan can +-2, hinh dang (so / chu / dau), cap tu, tu so dem bang chu, tu thuoc ten
     dia danh, vi tri sau "o / tu" (noi xuat phat).
  2. PHAN LOAI VAN BAN (TF-IDF n-gram ky tu + Logistic Regression):
       - cum THICH / KTHICH -> nhom so thich (6 nhom, cung nhom voi hieu_cau.py)
       - ca cau -> ngan sach MOI NGUOI hay CA NHOM; ngan sach THEO NGAY hay ca chuyen; NHIP di (3 lop)
  3. CHUAN HOA (quy tac nho, xac dinh): cum -> gia tri (so chu -> so, "8tr5" -> 8.500.000, "cuoi tuan" -> 2 ngay,
     ten dia danh -> ma vung), suy luan mac dinh (so dem = so ngay - 1, tong = moi nguoi x so nguoi), cau hoi lai.

DU LIEU HUAN LUYEN: SINH TU DONG ~6.000 cau tu mau + tu dien cum tu (viet doc lap voi 2 bo cau thu cau_thu.json,
cau_thu_doc_lap.json); 75 cau thu CHI dung de danh gia (so voi hieu_cau.py dua tren luat).

CHAY:
    python hieu_cau_ml.py                # huan luyen + danh gia, luu mo_hinh_hieu_cau.joblib
    python hieu_cau_ml.py "Đà Nẵng Hội An Huế 5 ngày 10 triệu thích biển"
"""

import json
import os
import random
import re
import sys

import joblib
import numpy as np
from sklearn.feature_extraction import FeatureHasher
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from hieu_cau import YeuCauChuyenDi, bo_dau, tim_tien, SO_CHU, hieu as hieu_luat
# HE SO DIEU CHUAN C cua tung bo phan loai (toi_uu_hieu_cau.py chon tren du lieu sinh DOC LAP / chia theo cum goc)
# (truoc: dat tay 2 / 10 / 10 / 4 / 2 / 4 / 4; results/toi_uu_hieu_cau.md)
C_MO_HINH = dict(gan_nhan=0.25, nhom=1.0, the=1.0, moi_nguoi=16.0, tien=0.5, theo_ngay=32.0, nhip=32.0)
NGUONG_MOI_NGUOI = 0.75   # chi hieu "moi nguoi" (nhan ngan sach len) khi CHAC; khong chac -> TONG (an toan ngan sach)
# THANG DI trong cau (them 11/2026; truoc bo qua -> "di bien thang 11" van lap lich theo ngay chon tren giao dien).
# Luat: "thang <1-12 | chu>" (khong phai "<so> thang" = thoi luong / tuoi be), "ngay/ngay d/m"; Tet, mua... khong doan.
THANG_CHU = {"gieng": 1, "mot": 1, "hai": 2, "ba": 3, "tu": 4, "bon": 4, "nam": 5, "sau": 6, "bay": 7,
             "tam": 8, "chin": 9, "muoi": 10, "muoi mot": 11, "muoi hai": 12, "chap": 12}
# CAU KHONG NOI SO NGUOI nhung noi kieu nhom (truoc mac dinh 1 nguoi -> "gia dinh ... 12 trieu" bi hieu 1 nguoi x 12 trieu
# MOI NGUOI vi luat so_nguoi == 1 -> moi nguoi). So mac dinh la QUY UOC, hien ghi chu de nguoi dung sua.
NHOM_NGAM = ((r"\b(vo|chong) (va|voi|cung) (\w+ )?(con|cac con|be|chau)\b", 4, "gia đình"),   # truoc cap doi
             (r"\b(dua|cung|voi|va) (bo me|ong ba)\b", 3, "đi cùng bố mẹ / ông bà"),            # 13/11/2026
             (r"\b(co nguoi gia|nguoi gia di cung|nguoi lon tuoi di cung)\b", 2, "có người lớn tuổi đi cùng"),
             (r"\b(voi|va|cung) (vo|chong|nguoi yeu|ny|ban gai|ban trai|crush)\b", 2, "cặp đôi / vợ chồng"),
             (r"\b(vo chong|cap doi|nguoi yeu|hai dua|hai vo chong|hai ban)\b", 2, "cặp đôi / vợ chồng"),
             (r"\b(gia dinh|ca nha|ca gia dinh|bo me va|dua con|cac con|nha minh)\b", 4, "gia đình"),
             (r"\b(nhom ban|ban be|hoi ban|nhom|ca nhom)\b", 4, "nhóm"))   # khong dung "doan": "doan duong"
MOT_NGUOI = r"\b(mot minh|1 minh|mot nguoi|1 nguoi|solo|di le)\b"


def vi_tri_thang(toks):
    """chi so token thuoc cum THANG ("thang muoi hai" -> vi tri "muoi", "hai") de bo cum NGUOI / TIEN bi gan nham."""
    vt = set()
    for i, w in enumerate(toks[:-1]):
        if w != "thang":
            continue
        j = i + 1
        if toks[j] == "muoi" and j + 1 < len(toks) and toks[j + 1] in ("mot", "hai"):
            vt |= {j, j + 1}
        elif toks[j] in THANG_CHU or (toks[j].isdigit() and 1 <= int(toks[j]) <= 12):
            vt.add(j)
    return vt


def thang_trong_cau(cau):
    """-> thang 1..12 neu cau neu thang di, nguoc lai None."""
    t = bo_dau(cau)
    m = re.search(r"(?<![a-z0-9])thang (muoi mot|muoi hai|muoi|gieng|chap|mot|hai|ba|tu|bon|nam|sau|bay|tam|chin|\d{1,2})"
                  r"(?![a-z0-9])(?! tuoi)", t)
    if m:
        x = m.group(1)
        n = int(x) if x.isdigit() else THANG_CHU.get(x)
        # "be 8 thang" da loai (so dung TRUOC chu thang); "thang 2 nguoi"? khong gap trong tieng Viet tu nhien
        if n and 1 <= n <= 12:
            return n
    m = re.search(r"(?<![\d/])(\d{1,2})\s*[/-]\s*(\d{1,2})(?![\d/]*\s*(trieu|tr|k|nghin|nguoi))", t)
    if m and 1 <= int(m.group(1)) <= 31 and 1 <= int(m.group(2)) <= 12:
        return int(m.group(2))
    return None


# "IT DI CHUYEN" (11/2026): nguoi dung muon cac diem gan nhau, khong chay xa -> YeuCauVN.it_di_chuyen (gom cum theo ngay).
# Luat tu khoa tren cau bo dau; "khong ngai di xa" / "di xa cung duoc" KHONG tinh.
IT_DI_CHUYEN = re.compile(r"(?<![a-z])(it di chuyen|han che di chuyen|khong (muon |thich |can )?di chuyen nhieu|"
                          r"it di lai|khong (muon |thich )?(chay|di) xa|khong (muon |thich )?(ngoi|di) xe (nhieu|lau)|"
                          r"it ngoi xe|(cac )?diem gan nhau|gan nhau thoi|quanh quanh|loanh quanh)(?![a-z])")


def it_di_chuyen_trong_cau(cau):
    """-> True neu cau noi muon it di chuyen / cac diem gan nhau."""
    return bool(IT_DI_CHUYEN.search(bo_dau(cau)))


def so_nguoi_ngam(t):
    """cau KHONG co cum so nguoi: kieu nhom ngam -> (so nguoi mac dinh, ten kieu) hoac None."""
    for mau, n, ten in NHOM_NGAM:
        if re.search(mau, t):
            return n, ten
    return None

HERE = os.path.dirname(os.path.abspath(__file__))
F_MO_HINH = os.path.join(HERE, "mo_hinh_hieu_cau.joblib")
TOK = re.compile(r"\d+(?:[.,]\d+)*|[a-z]+|[^\sa-z0-9]")

# ---------------------------------------------------------------- tu dien (da bo dau)
DIEM = {  # ma -> (ten hien thi, cach viet)
    "ha_noi": ("Hà Nội", ["ha noi", "hanoi", "hn", "thu do", "thu do ha noi"]),
    "tp_hcm": ("TP. Hồ Chí Minh", ["sai gon", "saigon", "sg", "tp hcm", "tphcm", "hcm", "ho chi minh", "thanh pho ho chi minh"]),
    "hue": ("Huế", ["hue", "co do hue", "co do"]),
    "hoi_an": ("Hội An", ["hoi an", "hoian", "pho co hoi an"]),
    "da_nang": ("Đà Nẵng", ["da nang", "danang", "dn"]),
    "ha_long": ("Hạ Long", ["ha long", "halong", "vinh ha long", "quang ninh"]),
    "da_lat": ("Đà Lạt", ["da lat", "dalat", "thanh pho suong mu", "lam dong"]),
    "sa_pa": ("Sa Pa", ["sa pa", "sapa", "lao cai"]),
    "nha_trang": ("Nha Trang", ["nha trang", "nhatrang", "khanh hoa"]),
    "phu_quoc": ("Phú Quốc", ["phu quoc", "dao ngoc", "pq"]),
    "ninh_binh": ("Ninh Bình", ["ninh binh", "trang an", "tam coc"]),
    "quy_nhon": ("Quy Nhơn", ["quy nhon", "binh dinh"]),
    "phu_yen": ("Phú Yên", ["phu yen", "tuy hoa"]),
    "can_tho": ("Cần Thơ", ["can tho", "mien tay"]),
    "phong_nha": ("Phong Nha", ["phong nha", "quang binh", "dong hoi"]),
    "con_dao": ("Côn Đảo", ["con dao"]),
    "cao_bang": ("Cao Bằng", ["cao bang", "ban gioc"]),
}
BIEN_THE = sorted(((v, ma) for ma, (_, ds) in DIEM.items() for v in ds), key=lambda x: -len(x[0]))
TU_DIA_DANH = {w for v, _ in BIEN_THE for w in v.split()}
# DIEM DEN THEM (app toan quoc, 26/10/2026): CHI so khop bang LUAT tren ca cau (khong dua vao DIEM / TU_DIA_DANH de dac
# trung cua mo hinh gan nhan giu nguyen nhu luc train). Ma = ma_vung cua data_vn/toan_quoc/vung.csv.
DIEM_THEM = {
    "vung_tau": ("Vũng Tàu", ["vung tau", "ba ria", "ho coc"]),
    "phan_thiet": ("Phan Thiết", ["phan thiet", "mui ne", "binh thuan"]),
    "my_tho_ben_tre": ("Mỹ Tho - Bến Tre", ["my tho", "ben tre", "tien giang", "mien tay song nuoc"]),
    "chau_doc": ("Châu Đốc", ["chau doc", "an giang", "nui sam"]),
    "ha_tien": ("Hà Tiên", ["ha tien"]),
    "ca_mau": ("Cà Mau", ["ca mau", "dat mui", "mui ca mau"]),
    "cat_ba": ("Cát Bà", ["cat ba"]),
    "cat_tien": ("Cát Tiên", ["cat tien", "vuon quoc gia cat tien"]),
    "ha_giang": ("Hà Giang", ["ha giang", "dong van", "ma pi leng"]),
    "mai_chau": ("Mai Châu", ["mai chau"]),
    "moc_chau": ("Mộc Châu", ["moc chau", "son la"]),
    "ly_son": ("Lý Sơn", ["ly son", "dao ly son"]),
    "ninh_thuan": ("Ninh Thuận", ["ninh thuan", "phan rang", "vinh vinh hy"]),
    "tay_nguyen": ("Tây Nguyên", ["tay nguyen", "buon ma thuot", "dak lak", "pleiku", "kon tum", "gia lai"]),
    "tay_ninh": ("Tây Ninh", ["tay ninh", "nui ba den"]),
    "tay_bac": ("Tây Bắc", ["tay bac", "mu cang chai", "dien bien", "yen bai"]),
    # vung THEM TAY 02/12/2026 (khong co trong vung.csv; diem o dia_diem_them_tinh.csv)
    "khe_sanh": ("Khe Sanh", ["khe sanh", "huong hoa", "ta con", "lao bao"]),
}
DIEM_TAT_CA = {**DIEM, **DIEM_THEM}
BIEN_THE_TAT_CA = sorted(((v, ma) for ma, (_, ds) in DIEM_TAT_CA.items() for v in ds), key=lambda x: -len(x[0]))
NHOM_THICH = {
    "Ẩm thực": ["am thuc", "an uong", "do an", "mon an", "dac san", "an vat", "do an duong pho", "quan an ngon",
                "an ngon", "cafe", "ca phe", "nha hang", "hai san", "an hai san", "mon dia phuong", "food tour",
                "thu mon moi", "an sang pho", "bun bo", "mi quang", "banh mi", "lau nuong", "che", "an uong vat vat",
                "am thuc duong pho", "san do ngon", "quan nuong", "mon ngon"],
    "Văn hóa & lịch sử": ["van hoa", "lich su", "di tich", "bao tang", "di san", "kien truc co", "phong tuc",
                          "lang co", "co kinh", "nghe thuat", "lang tam", "hoang thanh", "thanh co", "nha co",
                          "truyen thong", "van hoa dia phuong", "tim hieu lich su", "di tich lich su", "trieu nguyen",
                          "khao co", "mua roi nuoc", "lang nghe", "tranh", "xem tranh", "tranh son mai", "trien lam",
                          "hoi hoa"],
    "Mua sắm": ["mua sam", "shopping", "mua do", "qua luu niem", "trung tam thuong mai", "di cho", "cho dem",
                "mua qua", "san sale", "mua dac san ve lam qua", "dao cho", "outlet", "mua sam do luu niem"],
    "Tâm linh": ["tam linh", "chua chien", "den chua", "le chua", "di chua", "nha tho", "cau an", "hanh huong",
                 "vieng chua", "thien vien", "chua", "den", "mieu", "phu tho mau", "le den"],
    "Thiên nhiên & cảnh quan": ["thien nhien", "canh dep", "phong canh", "canh quan", "bien", "tam bien", "nui",
                                "san may", "ngam canh", "chup anh", "check in", "song ho", "thac nuoc", "hang dong",
                                "trekking", "leo nui", "ruong bac thang", "dao", "vinh", "cam trai", "hoang hon",
                                "binh minh", "khong khi trong lanh", "rung", "lan ngam san ho", "song nuoc",
                                "cong vien", "vuon hoa", "ho nuoc", "dao bien"],
    "Giải trí về đêm": ["ve dem", "cuoc song ve dem", "nightlife", "bar", "pub", "quay", "nhac song",
                        "pho di bo", "bia", "club", "di choi dem", "rooftop"],
}
# THE CON cua nhom "Thien nhien & canh quan" (de "khong thich leo nui" KHONG loai luon bien)
THE_THIEN_NHIEN = {
    "bien": ["bien", "tam bien", "bai bien", "di bien", "dao", "vinh", "lan ngam san ho", "dao bien", "hai dao",
             "bien dao", "ngam bien", "lan bien", "luot song", "cat trang", "bai tam", "nghi bien", "cano", "ra dao"],
    "nui": ["nui", "leo nui", "trekking", "san may", "rung", "hang dong", "deo", "thac nuoc", "leo deo", "di bo duong dai",
            "leo doc", "vuon quoc gia", "nui rung", "cam trai", "dinh nui", "leo bac thang"],
    "chung": ["thien nhien", "canh dep", "phong canh", "canh quan", "ngam canh", "chup anh", "check in", "song ho",
              "hoang hon", "binh minh", "khong khi trong lanh", "song nuoc", "cong vien", "vuon hoa", "ho nuoc",
              "ruong bac thang"],
}
KHAC = ["lang man", "yen tinh", "dong vui", "noi tieng", "moi la", "doc dao", "sang chanh", "gia re", "an toan",
        "song ao", "check in song ao", "dia diem hot", "cho dong nguoi", "dong nguoi", "on ao", "xem", "di choi",
        "danh cho"]       # cum khong thuoc nhom so thich nao
NHIP_CUM = {"Thong thả": ["co con nho", "be 5 tuoi", "cho be", "bo me", "ong ba", "nguoi lon tuoi", "thong tha", "nhe nhang", "thu gian", "nghi duong", "khong voi", "it di bo", "cham thoi",
                          "di cham", "khong di nhieu", "co tre em", "co tre nho", "dua bo me gia", "ong ba di cung",
                          "co nguoi gia", "chill"],
            "Dày đặc": ["day dac", "kham pha toi da", "di cang nhieu cang tot", "tranh thu", "nhieu dia diem",
                        "di het", "di khap", "lich day", "toi da diem den"]}
SO_CHU_TU = ["mot", "hai", "ba", "bon", "nam", "sau", "bay", "tam", "chin", "muoi"]
TU_SO = set(SO_CHU_TU)
PHU_DINH = {"khong", "tranh", "ngai", "ghet", "dung", "chang", "cha", "so", "bo"}
NHAN = ["DIEM", "NGAY", "DEM", "TIEN", "NGUOI", "THICH", "KTHICH"]


def tach(t):
    return TOK.findall(t)


# ---------------------------------------------------------------- sinh du lieu
def sinh_cau(rng):
    """Tra ve (cac tu, nhan B/I/O, nhan cau) cho 1 cau sinh ngau nhien (da bo dau)."""
    phan = []          # (chuoi, nhan cum hoac None)

    def them(s, l=None):
        phan.append((s, l))
    so_nguoi, moi_nguoi, theo_ngay, nhip = 1, None, 0, "Vừa phải"
    khoi = []
    # --- diem den (1-3), co the kem noi xuat phat
    ds = rng.sample(list(DIEM), k=1)
    if rng.random() < 0.25:
        ds = rng.sample(list(DIEM)[:17], k=rng.choice([2, 2, 3]))

    def khoi_diem():
        if rng.random() < 0.12:
            goc = rng.choice([m for m in DIEM if m not in ds][:17])
            them(rng.choice(["toi o", "minh dang o", "xuat phat tu", "tu", "nha o", "song o"]))
            them(rng.choice(DIEM[goc][1]))
            them(rng.choice(["muon di", "di", "ra", "vao", "len", "muon ghe"]))
        else:
            them(rng.choice(["toi muon di", "minh muon di", "di", "len lich trinh", "goi y lich trinh",
                             "cho minh hoi lich trinh", "lap ke hoach di", "tu van chuyen di", "muon kham pha",
                             "dat tour", "chuyen du lich", "", "", "dinh di", "sap di", "plan di", "minh se di"]))
        for i, m in enumerate(ds):
            if i:
                them(rng.choice([",", "va", "-", "roi", "sau do", "ket hop", ", roi"]))
            them(rng.choice(DIEM[m][1]), "DIEM")
    khoi.append(khoi_diem)

    # --- thoi gian
    def khoi_ngay():
        n = rng.randint(1, 8)
        d = max(0, n - 1) if rng.random() < 0.85 else n
        so_n = str(n) if rng.random() < 0.8 else SO_CHU_TU[n - 1]
        so_d = str(d) if rng.random() < 0.8 or d == 0 else SO_CHU_TU[d - 1]
        k = rng.random()
        if k < 0.45:
            them(f"{so_n} ngay", "NGAY")
            if d and rng.random() < 0.8:
                them(f"{so_d} dem", "DEM")
        elif k < 0.6 and d:
            them(f"{n}n", "NGAY")
            them(f"{d}d", "DEM")
        elif k < 0.7 and d:
            them(f"{n} n", "NGAY")
            them(f"{d} d", "DEM")
        elif k < 0.8:
            them(rng.choice(["trong", "khoang", "tam", "di", ""]))
            them(f"{so_n} ngay", "NGAY")
        elif k < 0.88:
            them(rng.choice(["dip cuoi tuan", "cuoi tuan nay", "cuoi tuan"]), "NGAY")
        elif k < 0.94:
            them(rng.choice(["1 tuan", "mot tuan", "2 tuan"]), "NGAY")
        else:
            them(f"{so_d if d else 1} dem", "DEM")
    khoi.append(khoi_ngay)

    # --- so nguoi
    def khoi_nguoi():
        nonlocal so_nguoi
        k = rng.random()
        if k < 0.35:
            so_nguoi = rng.randint(2, 8)
            them(rng.choice(["nhom", "gia dinh", "doan", "ca nha", "", "", "di"]))
            them(f"{so_nguoi if rng.random() < 0.7 else SO_CHU_TU[so_nguoi - 1]} "
                 f"{rng.choice(['nguoi', 'nguoi', 'ban', 'thanh vien', 'dua'])}", "NGUOI")
        elif k < 0.5:
            so_nguoi = 2
            them(rng.choice(["hai vo chong", "vo chong minh", "cap doi", "minh va nguoi yeu", "2 vo chong",
                             "minh voi ban than", "hai dua"]), "NGUOI")
        elif k < 0.6:
            so_nguoi = 1
            them(rng.choice(["mot minh", "di mot minh", "solo", "1 nguoi", "mot nguoi"]), "NGUOI")
    if rng.random() < 0.6:
        khoi.append(khoi_nguoi)

    # --- ngan sach
    def khoi_tien():
        nonlocal moi_nguoi, theo_ngay
        truoc = rng.random()
        if truoc < 0.15:                                    # "moi nguoi 4 trieu", "moi dua 3tr"
            moi_nguoi = 1
            them(rng.choice(["moi nguoi", "moi dua", "moi ban", "1 nguoi", "dau nguoi", "moi suat"]))
        elif truoc < 0.25:                                  # "tong 5 trieu", "ca nhom 10 trieu"
            moi_nguoi = 0
            them(rng.choice(["tong", "tong cong", "ca nhom", "ca nha", "ca doan", "tong ngan sach"]))
        elif truoc < 0.3:
            theo_ngay = 1
            them(rng.choice(["moi ngay", "1 ngay", "moi ngay tieu", "ngay tieu"]))
        them(rng.choice(["ngan sach", "chi phi", "budget", "tong chi phi", "tam", "khoang", "toi da", "khong qua",
                         "co", "voi", "tien", "mang theo", "chi", "chi tieu", "", "", "duoi", "tieu"]))
        x = rng.choice([1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30, 40, 50] +
                       [round(rng.uniform(1, 9), 1) for _ in range(8)])
        nguyen = int(x)
        le = int(round((x - nguyen) * 10))
        k = rng.random()
        if k < 0.12 and le:
            s = f"{nguyen} trieu {le}00 " + rng.choice(["nghin", "ngan", "k"])
        elif k < 0.2 and le:
            s = f"{nguyen},{le} trieu"
        elif k < 0.35:
            s = f"{nguyen} trieu" + (" ruoi" if le == 5 and rng.random() < 0.5 else (f" {le}" if le else ""))
        elif k < 0.6:
            s = f"{nguyen}tr" + (str(le) if le else "")
        elif k < 0.7:
            s = f"{nguyen} cu"
        elif k < 0.8:
            s = f"{int(x * 1e6):,}".replace(",", ".") + rng.choice([" d", "d", " dong", " vnd", ""])
        elif k < 0.9:
            s = f"{SO_CHU_TU[min(nguyen, 10) - 1]} trieu" if nguyen <= 10 else f"{nguyen} trieu"
        else:
            s = f"{int(x * 1000)}k" if x < 3 else f"{nguyen} trieu"
        them(s, "TIEN")
        r = rng.random() if truoc >= 0.3 else 1.0
        if r < 0.3:
            moi_nguoi = 1
            them(rng.choice(["moi nguoi", "/nguoi", "mot nguoi", "cho 1 nguoi", "moi dua", "1 nguoi", "dau nguoi",
                             "tren nguoi", "moi ban"]))
        elif r < 0.45:
            moi_nguoi = 0
            them(rng.choice(["ca nhom", "cho ca nha", "tong", "ca doan", "cho ca gia dinh", "chung"]))
        elif r < 0.6 and so_nguoi > 1:                      # "8 trieu cho 4 nguoi" = TONG cho ca nhom (sua 23/10/2026)
            moi_nguoi = 0
            them(rng.choice(["cho", "cho ca", "cho nhom", "cho ca nhom"]))
            them(rng.choice([f"{so_nguoi} nguoi", f"{so_nguoi} dua", f"{SO_CHU_TU[so_nguoi - 1]} nguoi"]), "NGUOI")
        elif r < 0.52:
            theo_ngay = 1
            them(rng.choice(["moi ngay", "/ngay", "1 ngay", "mot ngay"]))
    if rng.random() < 0.9:
        khoi.append(khoi_tien)

    # --- so thich / khong thich
    def khoi_thich(nhan, mo):
        them(rng.choice(mo))
        nh = rng.sample(list(NHOM_THICH), k=rng.choice([1, 1, 2, 2, 3]))
        if rng.random() < 0.15:
            nh.insert(rng.randint(0, len(nh)), "Khác")
        for i, g in enumerate(nh):
            if i:
                them(rng.choice([",", "va", "voi", "cung nhu", ", ca"]))
            them(rng.choice(KHAC if g == "Khác" else NHOM_THICH[g]), nhan)
    if rng.random() < 0.85:
        khoi.append(lambda: khoi_thich("THICH", ["thich", "yeu thich", "me", "muon", "quan tam", "uu tien", "dam me",
                                                  "ghien", "muon trai nghiem", "thich di", "minh thich", "toi thich",
                                                  "so thich la", "hop voi", "kieu", "muon tim hieu", ""]))
    if rng.random() < 0.15:
        khoi.append(lambda: khoi_thich("KTHICH", ["khong thich", "khong muon", "tranh", "ngai", "khong can",
                                                   "ghet", "so", "dung dua di"]))
    # --- nhip
    if rng.random() < 0.25:
        nhip = rng.choice(list(NHIP_CUM))
        khoi.append(lambda: them(rng.choice(NHIP_CUM[nhip])))

    dau = khoi[0]
    sau = khoi[1:]
    rng.shuffle(sau)
    for f in [dau] + sau:
        f()
        if rng.random() < 0.5:
            them(rng.choice([",", ".", ";", ""]))
    if rng.random() < 0.3:
        them(rng.choice(["nhe", "a", "giup minh voi", "cam on", "thanks", "?"]))
    toks, lab = [], []
    for s, l in phan:
        tt = tach(s)
        toks += tt
        lab += ["O"] * len(tt) if l is None else [f"B-{l}"] + [f"I-{l}"] * (len(tt) - 1)
    if moi_nguoi is None:
        moi_nguoi = 1 if so_nguoi == 1 else 0
    return toks, lab, dict(moi_nguoi=moi_nguoi, theo_ngay=theo_ngay, nhip=nhip, so_nguoi=so_nguoi)


# ---------------------------------------------------------------- dac trung
def hinh(w):
    if w.isdigit() or re.fullmatch(r"\d+(?:[.,]\d+)*", w):
        return "SO"
    if re.fullmatch(r"\d+[a-z]+", w):
        return "SOCHU"
    if not re.match(r"[a-z]", w):
        return "DAU"
    return "CHU"


def dac_trung_tu(toks):
    X = []
    n = len(toks)
    for i in range(n):
        def w(k):
            j = i + k
            return toks[j] if 0 <= j < n else ("<S>" if j < 0 else "</S>")
        f = [f"w={w(0)}", f"w-1={w(-1)}", f"w+1={w(1)}", f"w-2={w(-2)}", f"w+2={w(2)}",
             f"w-1w={w(-1)}|{w(0)}", f"ww+1={w(0)}|{w(1)}", f"w+1w+2={w(1)}|{w(2)}", f"w-2w-1={w(-2)}|{w(-1)}",
             f"h={hinh(w(0))}", f"h-1={hinh(w(-1))}", f"h+1={hinh(w(1))}", f"hw+1={hinh(w(0))}|{w(1)}",
             f"so={w(0) in TU_SO}", f"dd={w(0) in TU_DIA_DANH}", f"dd-1={w(-1) in TU_DIA_DANH}",
             f"dd+1={w(1) in TU_DIA_DANH}", f"suf={w(0)[-2:]}",
             f"phudinh={any(toks[j] in PHU_DINH for j in range(max(0, i - 5), i))}",
             f"thich_gan={any(toks[j] in ('thich', 'me', 'ghien', 'muon') for j in range(max(0, i - 4), i))}", "bias"]
        X.append(f)
    return X


def dac_trung_tien(toks, a, b, so_nguoi=1):
    """Dac trung CUA SO quanh cum so tien toks[a:b] (4 tu truoc, 5 tu sau) + SO NGUOI trong cau -> 'moi nguoi' / 'tong'."""
    f = ["bias", f"nguoi={'1' if so_nguoi <= 1 else 'nhieu'}"]
    for k in range(1, 5):
        w = toks[a - k] if a - k >= 0 else "<S>"
        f += [f"t-{k}={w}", f"L={w}"]
    for k in range(5):
        w = toks[b + k] if b + k < len(toks) else "</S>"
        f += [f"t+{k + 1}={w}", f"R={w}"]
        if k < 4 and b + k + 1 < len(toks):
            f.append(f"R2={w}|{toks[b + k + 1]}")
            if re.fullmatch(r"\d+", w) or w in TU_SO:
                n_ = int(w) if w.isdigit() else SO_CHU_TU.index(w) + 1
                f.append(f"R_so={'1' if n_ == 1 else '>1'}|{toks[b + k + 1]}")
    return f


def cum_tien(lab):
    """vi tri (a, b) cua cum TIEN dau tien trong day nhan B/I/O."""
    for i, l in enumerate(lab):
        if l == "B-TIEN":
            j = i + 1
            while j < len(lab) and lab[j] == "I-TIEN":
                j += 1
            return i, j
    return None


# ---------------------------------------------------------------- mo hinh
class BoHieuCauML:
    def __init__(self, n_cau=10000, seed=0):
        rng = random.Random(seed)
        du_lieu = [sinh_cau(rng) for _ in range(n_cau)]
        self.hasher = FeatureHasher(n_features=2 ** 19, input_type="string", alternate_sign=False)
        X = self.hasher.transform([f for toks, _, _ in du_lieu for f in dac_trung_tu(toks)])
        y = np.array([l for _, lab, _ in du_lieu for l in lab])
        self.gan_nhan = LogisticRegression(C=C_MO_HINH["gan_nhan"], max_iter=400, solver="saga").fit(X, y)
        # nhom so thich: cum tu dien + bien the co tu dem
        cum, nhom = [], []
        for g, ds in list(NHOM_THICH.items()) + [("Khác", KHAC)]:
            for c in ds:
                for v in [c, f"di {c}", f"cac {c}", f"nhung {c}", f"kham pha {c}", f"{c} dia phuong", f"tim {c}"]:
                    cum.append(v)
                    nhom.append(g)
        self.vec_nhom = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit(cum)
        self.phan_nhom = LogisticRegression(C=C_MO_HINH["nhom"], max_iter=2000).fit(self.vec_nhom.transform(cum), nhom)
        # the con thien nhien: bien / nui / chung
        cum_t, the_t = [], []
        for t, ds in THE_THIEN_NHIEN.items():
            for c in ds:
                for v in [c, f"di {c}", f"cac {c}", f"kham pha {c}"]:
                    cum_t.append(v)
                    the_t.append(t)
        self.vec_the = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit(cum_t)
        self.phan_the = LogisticRegression(C=C_MO_HINH["the"], max_iter=2000).fit(self.vec_the.transform(cum_t), the_t)
        # cap cau: moi nguoi / theo ngay / nhip
        cau = [" ".join(toks) for toks, _, _ in du_lieu]
        self.vec_cau = TfidfVectorizer(analyzer="word", ngram_range=(1, 3), min_df=2).fit(cau)
        Xc = self.vec_cau.transform(cau)
        self.moi_nguoi = LogisticRegression(C=C_MO_HINH["moi_nguoi"], max_iter=2000).fit(Xc, [m["moi_nguoi"] for _, _, m in du_lieu])
        # MOI NGUOI / TONG theo cua so quanh so tien (thay phan loai ca cau - sua 23/10/2026)
        mau = [(dac_trung_tien(toks, *cum_tien(lab), m["so_nguoi"]), m["moi_nguoi"]) for toks, lab, m in du_lieu
               if cum_tien(lab)]
        self.hash_tien = FeatureHasher(n_features=2 ** 16, input_type="string", alternate_sign=False)
        self.moi_nguoi_tien = LogisticRegression(C=C_MO_HINH["tien"], max_iter=2000).fit(
            self.hash_tien.transform([f for f, _ in mau]), [y for _, y in mau])
        self.theo_ngay = LogisticRegression(C=C_MO_HINH["theo_ngay"], max_iter=2000).fit(Xc, [m["theo_ngay"] for _, _, m in du_lieu])
        self.nhip = LogisticRegression(C=C_MO_HINH["nhip"], max_iter=2000).fit(Xc, [m["nhip"] for _, _, m in du_lieu])
        self.n_cau = n_cau

    # ------------------------------------------------------------
    def cum(self, cau):
        toks = tach(bo_dau(cau).strip())
        if not toks:
            return toks, []
        nhan = self.gan_nhan.predict(self.hasher.transform(dac_trung_tu(toks)))
        out, cur = [], None
        for i, l in enumerate(list(nhan) + ["O"]):
            loai = l[2:] if l != "O" else None
            if l.startswith("B-") or (l.startswith("I-") and (cur is None or cur[0] != loai)):
                if cur:
                    out.append(cur)
                cur = [loai, i, i + 1]
            elif l.startswith("I-") and cur:
                cur[2] = i + 1
            else:
                if cur:
                    out.append(cur)
                cur = None
        # cum so thich lien nhau (THICH / KTHICH xen ke do gan nhan tung tu doc lap, vd "tam"|"linh") -> 1 cum,
        # cuc tinh (thich / khong thich) theo DA SO so tu trong cum
        gop = []
        for c in out:
            if gop and c[0] in ("THICH", "KTHICH") and gop[-1][0] in ("THICH", "KTHICH") and c[1] == gop[-1][2]:
                gop[-1] = [gop[-1][0], gop[-1][1], c[2], gop[-1][3] + [c[0]] * (c[2] - c[1])]
            else:
                gop.append(c + [[c[0]] * (c[2] - c[1])])
        kq = []
        for l, a, b, ds in gop:
            if l in ("THICH", "KTHICH"):
                l = "KTHICH" if ds.count("KTHICH") > len(ds) / 2 else "THICH"
            kq.append((l, " ".join(toks[a:b]), a))
        return toks, kq

    def hieu(self, cau, bo_qua=()):
        """bo_qua: cac ten (da bo dau) da duoc nhan la TEN DIA DIEM cu the (doc_cau_them.py) -> cum so thich chua chung bi
        bo qua (dia diem do thanh diem bat buoc, khong phai so thich ca nhom)."""
        yc = YeuCauChuyenDi(cau_goc=cau)
        yc.the = {}                                          # the con thien nhien -> {"THICH", "KTHICH"}
        toks, cums = self.cum(cau)
        t = " " + " ".join(toks) + " "
        vt_thang = vi_tri_thang(toks)                        # "thang muoi hai": "hai" khong phai so nguoi / tien
        cums = [x for x in cums if not (x[0] in ("NGUOI", "TIEN") and x[2] in vt_thang)]
        diem, vi_tri_tien = [], None
        # CHON CUM TIEN: uu tien cum CO DON VI tien (trieu / tr / nghin / k / dong / cu / lit); bo con so tron khong don vi
        # (vd "co 1 be 4 tuoi" bi gan nham "1" la TIEN -> truoc lay cum dau tien = 1.000.000 d)
        tien_ = [x for x in cums if x[0] == "TIEN"]
        co_dv = [x for x in tien_ if re.search(r"\b(trieu|tr|nghin|ngan|k|dong|d|vnd|cu|lit|ty)\b|\d(tr|k|d)\b", x[1])]
        if co_dv:
            cums = [x for x in cums if x[0] != "TIEN" or x is co_dv[0]]
        for l, s, a in cums:
            if l == "DIEM":
                s2 = " " + s + " "
                for v, ma in BIEN_THE:
                    if f" {v} " in s2 and ma not in diem:
                        diem.append(ma)
                        s2 = s2.replace(f" {v} ", " ")
            elif l == "NGAY" and yc.so_ngay is None:
                yc.so_ngay = so_tu_cum(s, "ngay")
            elif l == "DEM" and yc.so_dem is None:
                yc.so_dem = so_tu_cum(s, "dem")
            elif l == "TIEN" and yc.ngan_sach is None:
                yc.ngan_sach = tim_tien(" " + s.replace(" .", ".").replace(". ", ".") + " ") or so_tien_tho(s)
                vi_tri_tien = (a, a + len(s.split()))
            elif l == "NGUOI":
                yc.so_nguoi = so_nguoi_tu_cum(s)
            elif l in ("THICH", "KTHICH") and (
                    re.search(r"\b(xe may|xe rieng|xe tay ga|taxi|grab|phun lua|phun nuoc)\b",
                              " ".join(toks[max(0, a - 1):a + len(s.split()) + 1]))
                    or any(t_ and t_ in " " + s + " " or (" " + s + " ") in " " + t_ + " " for t_ in bo_qua)):
                continue                                     # cum la phuong tien / su kien / ten dia diem, khong phai so thich
            elif l in ("THICH", "KTHICH"):
                # cum "bien va an hai san" -> tach theo tu noi, phan loai TUNG PHAN (sua 23/10/2026)
                for s_ in [x.strip() for x in re.split(r"\s(?:va|voi|cung nhu|hoac)\s|,|;", " " + s + " ") if x.strip()]:
                    p = self.phan_nhom.predict_proba(self.vec_nhom.transform([s_]))[0]
                    g = str(self.phan_nhom.classes_[p.argmax()])
                    if g != "Khác" and p.max() >= 0.45:      # khong chac -> coi la cum khong thuoc nhom nao
                        (yc.so_thich if l == "THICH" else yc.khong_thich).append(g)
                        if g == "Thiên nhiên & cảnh quan":   # the con: bien / nui / chung
                            t_ = str(self.phan_the.predict(self.vec_the.transform([s_]))[0])
                            yc.the.setdefault(t_, set()).add(l)
        yc.so_thich = list(dict.fromkeys(g for g in yc.so_thich if g not in yc.khong_thich))
        yc.khong_thich = list(dict.fromkeys(yc.khong_thich))
        if any(f" {v} " in t for v, _ in BIEN_THE_TAT_CA if _ in DIEM_THEM):
            # co dia danh vung moi: lay TAT CA dia danh bang luat, theo thu tu xuat hien trong cau
            s2, vt = t, {}
            for v, ma in BIEN_THE_TAT_CA:
                p = s2.find(f" {v} ")
                if p >= 0:
                    vt.setdefault(ma, p)
                    s2 = s2.replace(f" {v} ", " " + "_" * len(v) + " ")
            diem = list(dict.fromkeys([m for m, _ in sorted(vt.items(), key=lambda x: x[1])]))
        if diem:
            yc.thanh_pho, yc.ten_thanh_pho = diem[0], DIEM_TAT_CA[diem[0]][0]
            if len(diem) > 1:
                yc.ghi_chu.append("Tuyến nhiều điểm đến: " + " → ".join(DIEM_TAT_CA[d][0] for d in diem) + ".")
        yc.diem_den = diem
        if yc.so_ngay is None and yc.so_dem is not None:
            yc.so_ngay = yc.so_dem + 1
        if yc.so_dem is None and yc.so_ngay is not None:
            yc.so_dem = max(0, yc.so_ngay - 1)
        yc.thang = thang_trong_cau(cau)
        yc.it_di_chuyen = it_di_chuyen_trong_cau(cau)
        # khong co CON SO nguoi ro rang (khong cum NGUOI, hoac cum chi la "cap" / "moi nguoi") va khong noi "mot minh"
        if yc.so_nguoi == 1 and not re.search(MOT_NGUOI, t):
            ngam = so_nguoi_ngam(t)
            if ngam:
                yc.so_nguoi = ngam[0]
                yc.ghi_chu.append(f"Câu không nói số người – tạm tính {ngam[0]} người ({ngam[1]}); sửa nếu khác.")
        # "vo chong minh voi 2 con": cum NGUOI chi la SO TRE -> cong 2 nguoi lon (sua 13/11/2026; truoc hieu 2 nguoi)
        m_tre = re.search(r"\b(\d|hai|ba|bon) (dua con|dua nho|con|be|chau|tre)\b", t)
        if m_tre and re.search(r"\b(vo chong|vo|chong|bo me|cap doi)\b", t):
            so_tre = int(m_tre[1]) if m_tre[1].isdigit() else SO_CHU_TU.index(m_tre[1]) + 1
            noi_ro = re.search(r"\b(\d+|hai|ba|bon|nam|sau|bay|tam|chin|muoi) (nguoi|thanh vien)\b", t)
            if not noi_ro and yc.so_nguoi != so_tre + 2:
                yc.so_nguoi = so_tre + 2
                yc.ghi_chu = [g for g in yc.ghi_chu if not g.startswith("Câu không nói số người")]
                yc.ghi_chu.append(f"Hiểu là 2 người lớn + {so_tre} trẻ = {yc.so_nguoi} người; sửa nếu khác.")
        Xc = self.vec_cau.transform([" ".join(toks)])
        if yc.ngan_sach is not None:
            # MOI NGUOI chi khi mo hinh CHAC (>= 0,6); khong chac -> TONG (an toan: khong nhan ngan sach len)
            if vi_tri_tien and hasattr(self, "moi_nguoi_tien"):
                m_ = self.moi_nguoi_tien
                p_mn = float(m_.predict_proba(self.hash_tien.transform([dac_trung_tien(toks, *vi_tri_tien,
                                                                                        yc.so_nguoi)]))[0]
                             [list(m_.classes_).index(1)])
            else:
                p_mn = float(self.moi_nguoi.predict_proba(Xc)[0][list(self.moi_nguoi.classes_).index(1)])
            yc.p_moi_nguoi = p_mn
            yc.ngan_sach_moi_nguoi = p_mn >= NGUONG_MOI_NGUOI or yc.so_nguoi == 1
            # theo ngay: giu phan loai CA CAU (ban cua so quanh so tien da thu, khong tot hon tren cau thu doc lap)
            theo_ngay = bool(self.theo_ngay.predict(Xc)[0])
            if theo_ngay and yc.so_ngay:
                yc.ghi_chu.append(f"Ngân sách ghi theo ngày × {yc.so_ngay} ngày.")
                yc.ngan_sach *= yc.so_ngay
        yc.nhip = str(self.nhip.predict(Xc)[0])
        if not yc.thanh_pho:
            yc.hoi_lai.append("Bạn muốn đi thành phố nào?")
        if not yc.so_ngay:
            yc.hoi_lai.append("Chuyến đi kéo dài mấy ngày?")
        if yc.ngan_sach is None:
            yc.hoi_lai.append("Ngân sách tối đa của bạn là bao nhiêu?")
        yc.cum = cums
        return yc


# ---------------------------------------------------------------- chuan hoa cum -> gia tri
def so_dau(s):
    for w in s.split():
        if re.fullmatch(r"\d+", w):
            return int(w)
        m = re.fullmatch(r"(\d+)[a-z]+", w)
        if m:
            return int(m.group(1))
        if w in SO_CHU:
            return SO_CHU[w]
    return None


def so_tu_cum(s, loai):
    if "nua ngay" in s:
        return 1
    if "cuoi tuan" in s:
        return 2 if loai == "ngay" else 1
    n = so_dau(s)
    if "tuan" in s:
        return 7 * (n or 1) - (1 if loai == "dem" else 0)
    return n


def so_tien_tho(s):
    n = so_dau(s)
    if n is None:
        return None
    return n * 1000 if "k" in s.split() or s.endswith("k") else (n * 10 ** 6 if n < 1000 else n)


def so_nguoi_tu_cum(s):
    n = so_dau(s)
    if n:
        return n
    if re.search(r"vo chong|cap doi|nguoi yeu|ban than|hai dua", s):
        return 2
    return 1


# ---------------------------------------------------------------- nap / danh gia
_BO = None


def nap():
    global _BO
    if _BO is None:
        _BO = joblib.load(F_MO_HINH) if os.path.exists(F_MO_HINH) else BoHieuCauML()
        if not os.path.exists(F_MO_HINH):
            joblib.dump(_BO, F_MO_HINH)
    return _BO


def hieu(cau):
    return nap().hieu(cau)


TRUONG = ["thanh_pho", "so_ngay", "so_dem", "ngan_sach_tong", "so_nguoi", "so_thich", "khong_thich", "nhip", "hoi_lai"]


def danh_gia(ham, ds):
    dung = {k: 0 for k in TRUONG}
    hoan_toan, loi = 0, []
    for c in ds:
        yc = ham(c["cau"])
        sai = []
        for k in TRUONG:
            mong = c.get(k, {"khong_thich": [], "nhip": "Vừa phải", "hoi_lai": False}.get(k))
            co = (yc.ngan_sach_tong if k == "ngan_sach_tong" else bool(yc.hoi_lai) if k == "hoi_lai"
                  else sorted(getattr(yc, k)) if k in ("so_thich", "khong_thich") else getattr(yc, k))
            if k in ("so_thich", "khong_thich"):
                mong = sorted(mong)
            if co == mong:
                dung[k] += 1
            else:
                sai.append(f"{k}: mong {mong} / ra {co}")
        hoan_toan += not sai
        if sai:
            loi.append((c["cau"], sai))
    n = len(ds)
    return dict(hoan_toan=hoan_toan / n, **{k: dung[k] / n for k in TRUONG}), loi


def main():
    if len(sys.argv) > 1:
        yc = hieu(" ".join(sys.argv[1:]))
        print("Cum:", yc.cum)
        from hieu_cau import mo_ta
        print(mo_ta(yc))
        print("Điểm đến:", yc.diem_den)
        return
    from hieu_cau_ml import BoHieuCauML as Lop        # luu theo ten module (nap lai duoc tu app / script khac)
    bo = Lop()
    joblib.dump(bo, F_MO_HINH)
    global _BO
    _BO = bo
    kq = {}
    for ten in ["cau_thu.json", "cau_thu_doc_lap.json"]:
        ds = json.load(open(os.path.join(HERE, ten), encoding="utf-8"))
        a, loi_ml = danh_gia(bo.hieu, ds)
        b, _ = danh_gia(hieu_luat, ds)
        kq[ten] = dict(hoc_may=a, luat=b, n=len(ds))
        print(f"\n== {ten} ({len(ds)} câu) | đúng hoàn toàn: học máy {a['hoan_toan']:.0%} | luật {b['hoan_toan']:.0%}")
        for k in TRUONG:
            print(f"   {k:<15} học máy {a[k]:6.1%} | luật {b[k]:6.1%}")
        print("   Câu học máy sai:")
        for cau, sai in loi_ml[:12]:
            print(f"    - {cau}\n        " + " | ".join(sai))
    json.dump(kq, open(os.path.join(HERE, "..", "results", "hieu_cau_danh_gia.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

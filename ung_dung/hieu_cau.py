# -*- coding: utf-8 -*-
"""
BO HIEU CAU YEU CAU DU LICH TIENG VIET (dua tren luat, khong can mang / API).

Vao : 1 cau tu do, vd "Tôi muốn đi Hà Nội 4 ngày 3 đêm, chi phí là 8 triệu dành cho 1 người, tôi yêu thích
      ẩm thực và văn hóa, mua sắm"
Ra  : YeuCauChuyenDi (thanh pho, so ngay / dem, ngan sach TOI DA (khong duoc vuot), so nguoi, ngan sach moi nguoi
      hay ca nhom, so thich / khong thich, nhip di, doi tuong, hang khach san, ngay di) + danh sach cau hoi lai khi
      thieu thong tin bat buoc.

Cach lam: chuan hoa (chu thuong, bo dau, d -> d) roi so khop bieu thuc chinh quy va tu dien tu khoa tren ban bo dau,
nen nhan ca cau co dau lan khong dau ("ha noi 4 ngay 3 dem 8tr").

CHAY THU:
    python hieu_cau.py "Tôi muốn đi Hà Nội 4 ngày 3 đêm, chi phí là 8 triệu dành cho 1 người, thích ẩm thực"
"""

import re
import sys
import unicodedata
from dataclasses import dataclass, field, asdict

# ----------------------------------------------------------------------------
# Tu dien
# ----------------------------------------------------------------------------
THANH_PHO = {  # ma -> (ten hien thi, cac cach viet (da bo dau))
    "ha_noi": ("Hà Nội", ["ha noi", "hanoi", "hn", "thu do"]),
    "tp_hcm": ("TP. Hồ Chí Minh", ["tp hcm", "tphcm", "tp.hcm", "hcm", "ho chi minh", "sai gon", "saigon", "sg"]),
    "hue": ("Huế", ["hue", "co do"]),
    "hoi_an": ("Hội An", ["hoi an", "hoian", "pho co hoi an"]),
    "da_nang": ("Đà Nẵng", ["da nang", "danang"]),
    "ha_long": ("Hạ Long", ["ha long", "halong", "vinh ha long"]),
    "da_lat": ("Đà Lạt", ["da lat", "dalat"]),
    "sa_pa": ("Sa Pa", ["sa pa", "sapa"]),
    "nha_trang": ("Nha Trang", ["nha trang", "nhatrang"]),
}
SO_THICH = {  # nhom -> tu khoa (da bo dau)
    "Ẩm thực": ["am thuc", "an uong", "do an", "mon an", "dac san", "an vat", "street food", "quan an", "an ngon",
                "ca phe", "cafe", "coffee", "nha hang", "food", "hai san", "lau", "nuong", "cung dinh", "an sang"],
    "Văn hóa & lịch sử": ["van hoa", "lich su", "di tich", "bao tang", "truyen thong", "di san", "co kinh",
                          "kien truc", "mua roi", "nghe thuat", "culture", "museum", "lang tam", "hoang thanh",
                          "thanh co", "chien tranh"],
    "Mua sắm": ["mua sam", "shopping", "mua do", "qua luu niem", "trung tam thuong mai", "di cho", "cho dem", "mall"],
    "Tâm linh": ["tam linh", "chua", "den chua", "le chua", "nha tho"],
    "Thiên nhiên & cảnh quan": ["thien nhien", "canh dep", "phong canh", "canh quan", "cong vien", "song nuoc",
                                "chup anh", "check in", "checkin", "song ao", "nature", "ho nuoc", "di dao", "ngam",
                                "bien", "vinh", "nui", "ruong bac thang", "trekking", "leo nui", "thac", "ho tay",
                                "ho guom", "ho hoan kiem", "ho truc bach", "ho xuan huong", "san may"],
    "Giải trí về đêm": ["ve dem", "cuoc song dem", "nightlife", "bar", "pub", "pho di bo", "nhac song"],
}
NHIP = {"Thong thả": ["thong tha", "nhe nhang", "thu gian", "nghi duong", "cham", "khong voi", "it di bo",
                      "khong di nhieu", "khong muon di bo nhieu"],
        "Dày đặc": ["day dac", "kham pha toi da", "di duoc nhieu", "nhieu noi nhat", "tranh thu", "nhieu dia diem",
                    "cang nhieu noi", "cang nhieu cang tot", "di het", "di khap"]}
DOI_TUONG = {"gia đình": ["gia dinh"], "trẻ em": ["tre em", "tre con", "con nho", "em be"], "người lớn tuổi":
             ["nguoi gia", "lon tuoi", "bo me gia", "ong ba"], "cặp đôi": ["cap doi", "vo chong", "nguoi yeu",
                                                                           "trang mat"], "bạn bè": ["ban be", "nhom ban"]}
KHACH_SAN = {"bình dân": ["binh dan", "gia re", "tiet kiem", "nha nghi", "hostel", "homestay"],
             "3 sao": ["3 sao", "ba sao"], "4 sao": ["4 sao", "bon sao"], "cao cấp": ["5 sao", "nam sao", "cao cap",
                                                                                         "sang trong", "resort"]}
SO_CHU = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9,
          "muoi": 10}
SO = r"(\d+(?:[.,]\d+)?|mot|hai|ba|bon|nam|sau|bay|tam|chin|muoi)"


@dataclass
class YeuCauChuyenDi:
    cau_goc: str = ""
    thanh_pho: str | None = None
    ten_thanh_pho: str | None = None
    so_ngay: int | None = None
    so_dem: int | None = None
    ngan_sach: int | None = None            # VND, TOI DA - khong duoc vuot
    ngan_sach_moi_nguoi: bool = True
    so_nguoi: int = 1
    so_thich: list = field(default_factory=list)
    khong_thich: list = field(default_factory=list)
    nhip: str = "Vừa phải"
    doi_tuong: list = field(default_factory=list)
    khach_san: str | None = None
    ngay_di: str | None = None
    thang: int | None = None                # thang di neu cau co neu ("thang 11", "20/11") - hieu_cau_ml.thang_trong_cau
    it_di_chuyen: bool = False              # "it di chuyen", "cac diem gan nhau" - hieu_cau_ml.it_di_chuyen_trong_cau
    ghi_chu: list = field(default_factory=list)
    hoi_lai: list = field(default_factory=list)

    @property
    def ngan_sach_tong(self):
        if self.ngan_sach is None:
            return None
        return self.ngan_sach * self.so_nguoi if self.ngan_sach_moi_nguoi else self.ngan_sach


def bo_dau(s):
    s = s.lower().replace("đ", "d").replace("Đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " " + re.sub(r"\s+", " ", s) + " "


def tu(k):
    """Bieu thuc khop NGUYEN TU (khong khop ben trong tu khac, vd 'ho' trong 'cho')."""
    return r"(?<![a-z0-9])" + re.escape(k.strip()) + r"(?![a-z0-9])"


def so(x):
    x = x.strip()
    if x in SO_CHU:
        return float(SO_CHU[x])
    return float(x.replace(",", "."))


def tim_tien(t):
    """Tra ve so tien (VND) dau tien tim thay hoac None."""
    # 8tr5 / 8 trieu 5 / 8 trieu ruoi / 8 trieu 500 (nghin)
    m = re.search(SO + r"\s*(trieu|tr|cu)(?![a-z])\s*(ruoi|\d{1,3})?\s*(nghin|ngan|k)?", t)
    if m:
        v = so(m.group(1)) * 1e6
        if m.group(3) == "ruoi":
            v += 5e5
        elif m.group(3):
            phan = m.group(3)
            v += int(phan) * (1e3 if (m.group(4) or len(phan) == 3) else 10 ** (6 - len(phan)))
        return int(round(v))
    m = re.search(SO + r"\s*(ty|ti)\b", t)
    if m:
        return int(so(m.group(1)) * 1e9)
    m = re.search(r"(\d{1,3}(?:[.,]\d{3})+|\d{4,})\s*(d|dong|vnd|vnđ)?\b", t)
    if m and (m.group(2) or len(re.sub(r"\D", "", m.group(1))) >= 6):
        return int(re.sub(r"\D", "", m.group(1)))
    m = re.search(SO + r"\s*(nghin|ngan|k)\b", t)
    if m:
        return int(so(m.group(1)) * 1e3)
    return None


def hieu(cau: str) -> YeuCauChuyenDi:
    yc = YeuCauChuyenDi(cau_goc=cau)
    t = bo_dau(cau)
    t_khong_tien = t

    # --- thanh pho (cum dai truoc de "ho chi minh" khong bi "hcm" chen)
    tim = []
    for ma, (ten, ds) in THANH_PHO.items():
        for k in ds:
            for m in re.finditer(tu(k), t):
                tim.append((m.start(), ma, ten))
    if tim:
        tim.sort()
        # noi dang o / xuat phat ("toi o Ha Noi muon di Ha Long") khong phai diem den: uu tien thanh pho khong
        # dung sau "o / tu / xuat phat tu / dang o / song o / que"
        di_tu = lambda p: re.search(r"(?<![a-z])(o|tu|xuat phat tu|dang o|song o|que|que o)\s*$", t[max(0, p - 15):p])
        den = [x for x in tim if not di_tu(x[0])] or tim
        if len(den) < len(tim):
            yc.ghi_chu.append("Bỏ qua nơi xuất phát: " + ", ".join(dict.fromkeys(x[2] for x in tim if x not in den)) + ".")
        tim = den
        yc.thanh_pho, yc.ten_thanh_pho = tim[0][1], tim[0][2]
        if len({x[1] for x in tim}) > 1:
            yc.ghi_chu.append("Câu nhắc nhiều thành phố: " + ", ".join(dict.fromkeys(x[2] for x in tim)) +
                              f"; đang lấy {tim[0][2]}.")

    # --- so ngay / dem
    m = re.search(SO + r"\s*(?:ngay|n)\s*" + SO + r"\s*(?:dem|d)\b", t)
    if m:
        yc.so_ngay, yc.so_dem = int(so(m.group(1))), int(so(m.group(2)))
    else:
        m = re.search(r"(\d+)\s*-\s*(\d+)\s*ngay", t)
        if m:
            yc.so_ngay = int(m.group(2))
            yc.ghi_chu.append(f"Câu ghi {m.group(1)}–{m.group(2)} ngày; đang lấy {m.group(2)} ngày.")
        else:
            md = re.search(SO + r"\s*ngay\b", t)
            mn = re.search(SO + r"\s*dem\b", t)
            if md:
                yc.so_ngay = int(so(md.group(1)))
            if mn:
                yc.so_dem = int(so(mn.group(1)))
            if re.search(r"nua ngay", t):
                yc.so_ngay, yc.so_dem = 1, 0
                yc.ghi_chu.append("Nửa ngày.")
            elif re.search(SO + r"\s*tuan\b", t):
                n = int(so(re.search(SO + r"\s*tuan\b", t).group(1)))
                yc.so_ngay, yc.so_dem = 7 * n, 7 * n - 1
            elif re.search(r"cuoi tuan", t) and yc.so_ngay is None:
                yc.so_ngay, yc.so_dem = 2, 1
    if yc.so_ngay is None and yc.so_dem is not None:
        yc.so_ngay = yc.so_dem + 1
    if yc.so_dem is None and yc.so_ngay is not None:
        yc.so_dem = max(0, yc.so_ngay - 1)

    # --- so nguoi (truoc ngan sach de biet moi nguoi / ca nhom)
    m = re.search(r"(?:cho|danh cho|gom|nhom|gia dinh|doan)\s*" + SO + r"\s*(?:nguoi|ban|thanh vien)", t) or \
        re.search(SO + r"\s*nguoi\b", t)
    if m:
        yc.so_nguoi = int(so(m.group(1)))
    elif re.search(r"mot minh|di le|solo", t):
        yc.so_nguoi = 1
    elif re.search(r"cap doi|vo chong|hai vo chong|2 vo chong|nguoi yeu", t):
        yc.so_nguoi = 2

    # --- ngan sach (toi da)
    tien = tim_tien(t)
    if tien:
        yc.ngan_sach = tien
        moi = re.search(r"moi (nguoi|dua|ban|thanh vien|suat|khach)|/ ?nguoi|1 nguoi|mot nguoi|tren nguoi|1 suat|"
                        r"nguoi/", t)
        tong = re.search(r"tong|ca nhom|ca nha|ca doan|ca gia dinh|cho ca", t)
        yc.ngan_sach_moi_nguoi = bool(moi) or (yc.so_nguoi == 1 and not tong)
        if yc.so_nguoi > 1 and not moi and not tong:
            yc.ngan_sach_moi_nguoi = False
            yc.ghi_chu.append(f"Chưa rõ ngân sách cho mỗi người hay cả {yc.so_nguoi} người; đang hiểu là cả nhóm.")
        theo_ngay = re.search(r"(trieu|tr|cu|nghin|ngan|k|d|dong)\s*(moi ngay|/ ?ngay|1 ngay|mot ngay)\b", t) or \
            re.search(r"(moi ngay|1 ngay|mot ngay)\s*(chi|tieu|khoang|tam)?\s*" + SO + r"\s*(trieu|tr|cu|nghin|ngan|k)", t)
        if theo_ngay and yc.so_ngay:
            yc.ngan_sach = tien * yc.so_ngay
            yc.ghi_chu.append(f"Ngân sách ghi theo ngày ({tien:,.0f} đ/ngày) × {yc.so_ngay} ngày.".replace(",", "."))
        if re.search(r"(khoang|tam|tam tam|chung)\s*" + SO, t):
            yc.ghi_chu.append("Câu ghi ngân sách 'khoảng'; hệ thống vẫn coi đây là mức tối đa, không vượt.")
    if re.search(r"(usd|\$|euro|eur|€)", t):
        yc.ghi_chu.append("Có nhắc ngoại tệ; hiện chỉ hiểu ngân sách bằng VND.")

    # --- so thich / khong thich (tu khoa sau "khong thich/khong muon/tranh/ghet" -> khong thich)
    for nhom, kws in SO_THICH.items():
        for k in kws:
            for m in re.finditer(tu(k), t):
                truoc = t[max(0, m.start() - 25):m.start()]
                if re.search(r"(?<![a-z])(khong (thich|muon|can|di)|tranh|ghet|so)(?![a-z])\s*[a-z ]{0,12}$", truoc):
                    if nhom not in yc.khong_thich:
                        yc.khong_thich.append(nhom)
                elif nhom not in yc.so_thich:
                    yc.so_thich.append(nhom)
    yc.so_thich = [x for x in yc.so_thich if x not in yc.khong_thich]

    # --- nhip, doi tuong, khach san, ngay di
    for nhip, kws in NHIP.items():
        if any(re.search(tu(k), t) for k in kws):
            yc.nhip = nhip
    for dt, kws in DOI_TUONG.items():
        if any(re.search(tu(k), t) for k in kws):
            yc.doi_tuong.append(dt)
    if re.search(r"(?<![a-z])(be|chau|con)\s*\d+\s*tuoi", t) and "trẻ em" not in yc.doi_tuong:
        yc.doi_tuong.append("trẻ em")
    if ("trẻ em" in yc.doi_tuong or "người lớn tuổi" in yc.doi_tuong) and yc.nhip == "Vừa phải":
        yc.nhip = "Thong thả"
        yc.ghi_chu.append("Có trẻ em hoặc người lớn tuổi: chọn nhịp thong thả.")
    for ks, kws in KHACH_SAN.items():
        if any(re.search(tu(k), t) for k in kws):
            yc.khach_san = ks
    m = re.search(r"(?:ngay|tu ngay|vao ngay|tu)\s*(\d{1,2})\s*[/-]\s*(\d{1,2})(?:\s*[/-]\s*(\d{2,4}))?", t)
    if m:
        yc.ngay_di = f"{int(m.group(1)):02d}/{int(m.group(2)):02d}" + (f"/{m.group(3)}" if m.group(3) else "")

    # --- hoi lai khi thieu thong tin bat buoc
    if not yc.thanh_pho:
        yc.hoi_lai.append("Bạn muốn đi thành phố nào?")
    if not yc.so_ngay:
        yc.hoi_lai.append("Chuyến đi kéo dài mấy ngày?")
    if yc.ngan_sach is None:
        yc.hoi_lai.append("Ngân sách tối đa của bạn là bao nhiêu?")
    if not yc.so_thich:
        yc.ghi_chu.append("Chưa nêu sở thích: gợi ý theo các điểm được du khách ghé nhiều nhất.")
    return yc


def mo_ta(yc: YeuCauChuyenDi) -> str:
    dong = []
    dong.append(f"Thành phố: {yc.ten_thanh_pho or '?'} | {yc.so_ngay or '?'} ngày {yc.so_dem if yc.so_dem is not None else '?'} đêm"
                f" | {yc.so_nguoi} người")
    if yc.ngan_sach:
        pham_vi = "mỗi người" if yc.ngan_sach_moi_nguoi else "cả nhóm"
        dong.append(f"Ngân sách TỐI ĐA: {yc.ngan_sach:,.0f} đ ({pham_vi}) → tổng {yc.ngan_sach_tong:,.0f} đ".replace(",", "."))
    dong.append("Sở thích: " + (", ".join(yc.so_thich) or "—") + (" | Tránh: " + ", ".join(yc.khong_thich)
                                                                  if yc.khong_thich else ""))
    dong.append(f"Nhịp: {yc.nhip}" + (f" | Đối tượng: {', '.join(yc.doi_tuong)}" if yc.doi_tuong else "") +
                (f" | Khách sạn: {yc.khach_san}" if yc.khach_san else "") + (f" | Ngày đi: {yc.ngay_di}" if yc.ngay_di else ""))
    for g in yc.ghi_chu:
        dong.append("Ghi chú: " + g)
    for h in yc.hoi_lai:
        dong.append("Cần hỏi lại: " + h)
    return "\n".join(dong)


if __name__ == "__main__":
    cau = " ".join(sys.argv[1:]) or ("Tôi muốn đi Hà Nội 4 ngày 3 đêm, chi phí là 8 triệu dành cho 1 người, "
                                     "tôi yêu thích ẩm thực và văn hóa, mua sắm")
    print(cau)
    print(mo_ta(hieu(cau)))

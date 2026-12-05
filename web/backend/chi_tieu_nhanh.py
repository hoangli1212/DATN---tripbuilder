# -*- coding: utf-8 -*-
"""
GHI CHI TIEU BANG MOT CAU (25/11/2026; nhu o "them nhanh" cua cac app chi tieu du lich): "bún bò 2 người 90k Lan trả",
"khách sạn 1tr2 hôm qua", "taxi 120.000", "vé Đại Nội 400 nghìn chia Lan Minh" -> ban nhap khoan chi (ngay, hang muc,
mo ta, so tien, nguoi tra, chia cho). Chi dung luat (bieu thuc chinh quy + tu khoa, bo dau) - khong goi AI ben ngoai.
So khong co don vi (vd "cà phê 45") hieu la NGHIN dong va bao ro cho nguoi dung (doan_don_vi=True).
"""
import datetime as dt
import re

HANG_MUC_TU_KHOA = [
    ("luu_tru", r"khach san|homestay|resort|nha nghi|hostel|villa|tien phong|thue phong|dat phong|\bphong\b"),
    ("di_chuyen", r"taxi|grab|\bxe\b|xang|ve xe|ve may bay|may bay|ve tau|\btau\b|gui xe|xe om|xanh sm|\bbe\b|thue xe|\bbus\b|"
                  r"cano|pha|cap treo"),
    ("ve", r"\bve\b|tham quan|cong vao|\btour\b|bao tang|\bshow\b|vinwonders|vui choi"),
    ("an_uong", r"\ban\b|com|pho|bun|\bmi\b|banh|ca phe|cafe|\bcf\b|tra sua|\btra\b|\bnuoc\b|bia|lau|nuong|hai san|nha hang|"
                r"\bquan\b|\bche\b|kem|sinh to|an sang|an trua|an toi|nhau|oc\b"),
    ("mua_sam", r"\bmua\b|\bqua\b|\bcho\b|\bao\b|dac san|luu niem|sieu thi|my pham"),
]
_TIEN_TR = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:tr|trieu|triệu|m)(?![^\W\d_])\s*(\d{1,3})?", re.I)
_TIEN_K = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:k|nghìn|nghin|ngàn|ngan)(?![^\W\d_])", re.I)
_TIEN_CHAM = re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+)(?![\d.,])\s*(?:đ|d|vnd|đồng|dong)?", re.I)
_TIEN_D = re.compile(r"(?<![\d.,])(\d{4,9})\s*(?:đ|d|vnd|đồng|dong)?(?![\d])", re.I)
_SO_TRAN = re.compile(r"(?<![\d.,])(\d{1,3})(?![\d.,])(?!\s*(?:người|nguoi|ngày|ngay|đêm|dem|vé|ve|phòng|phong|cái|cai|ly|"
                      r"suất|suat|tô|to|bát|bat|chai|lon|đĩa|dia|phần|phan|giờ|gio|km|tiếng|tieng|h\b))", re.I)


def _bo_dau(s):
    from tim_kiem_cau import bo_dau
    return " ".join(bo_dau(str(s or "")).split())


def _so(s):
    return float(str(s).replace(",", "."))


def doc_so_tien(cau):
    """-> (so tien, (vi tri dau, cuoi) trong cau, doan_don_vi) hoac (None, None, False)."""
    m = _TIEN_TR.search(cau)
    if m:
        v = _so(m.group(1)) * 1_000_000
        if m.group(2):                                  # "1tr2" = 1.200.000, "1tr25" = 1.250.000
            v += int(m.group(2).ljust(3, "0")[:3]) * 1000
        return round(v), m.span(), False
    m = _TIEN_K.search(cau)
    if m:
        return round(_so(m.group(1)) * 1000), m.span(), False
    m = _TIEN_CHAM.search(cau)
    if m:
        return int(re.sub(r"[.,]", "", m.group(1))), m.span(), False
    m = _TIEN_D.search(cau)
    if m:
        return int(m.group(1)), m.span(), False
    ds = list(_SO_TRAN.finditer(cau))
    if ds:
        m = ds[-1]
        return int(m.group(1)) * 1000, m.span(), True
    return None, None, False


def hieu_chi_tieu(cau, thanh_vien, ngay_bd=None, so_ngay=None, hom_nay=None):
    cau = " ".join(str(cau or "").split())[:200]
    if not cau:
        raise ValueError("Câu trống")
    so_tien, vt, doan = doc_so_tien(cau)
    if not so_tien:
        raise ValueError("Không thấy số tiền – ví dụ: “bún bò 90k”, “khách sạn 1tr2”, “taxi 120.000”")
    phan = cau[:vt[0]] + " " + cau[vt[1]:]
    kd = f" {_bo_dau(phan).lower()} "
    hang_muc = next((h for h, mau in HANG_MUC_TU_KHOA if re.search(mau, kd)), "khac")
    hn = hom_nay or dt.date.today()
    ngay = hn
    if re.search(r"\bhom kia\b", kd):
        ngay = hn - dt.timedelta(days=2)
    elif re.search(r"\bhom qua\b", kd):
        ngay = hn - dt.timedelta(days=1)
    m = re.search(r"\bngay (\d{1,2})\b", kd)
    if m and ngay_bd and so_ngay and 1 <= int(m.group(1)) <= int(so_ngay):
        ngay = dt.date.fromisoformat(str(ngay_bd)[:10]) + dt.timedelta(days=int(m.group(1)) - 1)
    tv = list(thanh_vien or [])
    low = phan.lower()
    tv_low = {t: t.lower() for t in tv}
    nguoi_tra = tv[0] if tv else "Tôi"
    # nguoi tra: so tren chu CO DAU ("Minh trả" la ten, "mình trả" la nguoi noi)
    m = re.search(r"(\w+)\s+(?:trả|bao|chi trả|thanh toán)(?!\w)", low)
    if m:
        w = m.group(1)
        if w in ("tôi", "mình", "em", "anh", "chị", "tớ", "tao"):
            nguoi_tra = tv[0] if tv else nguoi_tra
        else:
            nguoi_tra = next((t for t, k in tv_low.items() if k == w or k.split()[-1] == w), nguoi_tra)
    nhac = [t for t, k in tv_low.items() if re.search(rf"(?<!\w){re.escape(k)}(?!\w)", low)]
    chia = [t for t in nhac if t != nguoi_tra]
    chia_cho = tv if (not chia or re.search(r"chia deu|ca nhom|moi nguoi", kd)) else list(dict.fromkeys([nguoi_tra] + chia))
    mo_ta = re.sub(r"(\w+)\s+(trả|bao|chi trả|thanh toán)(?!\w)", "", phan, flags=re.I)
    mo_ta = re.sub(r"(?<!\w)chia(?!\w).*$", "", mo_ta, flags=re.I)
    mo_ta = re.sub(r"(?<!\w)(hôm qua|hôm kia|ngày \d{1,2})(?!\w)", "", mo_ta, flags=re.I)
    mo_ta = " ".join(mo_ta.split()).strip(" ,.-–") or None
    return dict(ngay=ngay.isoformat(), hang_muc=hang_muc, mo_ta=(mo_ta or "")[:120], so_tien=float(so_tien),
                nguoi_tra=nguoi_tra, chia_cho=chia_cho, doan_don_vi=doan)

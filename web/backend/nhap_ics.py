# -*- coding: utf-8 -*-
"""
NHAP DAT CHO TU TEP LICH .ics (24/11/2026; nhu TripIt nhap xac nhan dat cho): email xac nhan cua hang bay / khach san / nha
xe thuong kem tep .ics (hoac nguoi dung "Xuat su kien" tu Google / Outlook Calendar). Doc VEVENT (RFC 5545: noi dong gap,
bo ky tu thoat) -> BAN NHAP dat cho: loai (doan theo tu khoa), ten (SUMMARY), bat dau / ket thuc (gio Viet Nam), dia chi
(LOCATION), ghi chu (DESCRIPTION), ma dat cho (neu thay "ma dat cho / booking code / PNR ..."). KHONG luu tep, KHONG tu ghi:
nguoi dung xem lai roi chon muc can luu (giao dien goi API luu dat cho thuong le).
"""
import datetime as dt
import re

TOI_DA_BYTE = 512 * 1024
TOI_DA_SU_KIEN = 100
GIO_VN = dt.timezone(dt.timedelta(hours=7))

LOAI_TU_KHOA = [
    ("bay", r"chuyến bay|flight|hãng bay|airline|sân bay|airport|boarding|\b(vn|vj|qh|vu|bl)\s?-?\d{2,4}\b"),
    ("tau", r"tàu hỏa|tàu hoả|đường sắt|\btrain\b|nhà ga|\bse\s?\d{1,2}\b"),
    ("xe", r"xe khách|limousine|nhà xe|vé xe|\bbus\b|coach|xe giường nằm"),
    ("khach_san", r"khách sạn|hotel|resort|homestay|nhận phòng|check-in|booking\.com|agoda|traveloka|nhà nghỉ|villa"),
    ("thue_xe", r"thuê xe|car rental|rent a car|xe tự lái"),
    ("tour", r"\btour\b|vé tham quan|vé vào cổng|ticket|show|vé xem"),
]
MA_DAT = re.compile(r"(?:mã đặt chỗ|mã đặt phòng|mã đặt vé|booking (?:code|reference|number|id)|confirmation(?: number| code)?|"
                    r"\bpnr\b|reservation (?:code|number)|mã xác nhận)\s*(?:là|is)?\s*[:#]?\s*([A-Z0-9]{5,12})\b", re.I)


class LoiIcs(ValueError):
    pass


def _mo_dong(txt):
    """noi dong gap (dong bat dau bang dau cach / tab la phan tiep cua dong truoc)."""
    ra = []
    for d in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if d[:1] in (" ", "\t") and ra:
            ra[-1] += d[1:]
        else:
            ra.append(d)
    return ra


def _bo_thoat(v):
    return (v.replace("\\n", "\n").replace("\\N", "\n").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")
            .strip())


def _thoi_gian(gia_tri, tham_so):
    """DTSTART / DTEND -> 'YYYY-MM-DDTHH:MM' (gio Viet Nam) | 'YYYY-MM-DD' | ''. UTC (Z) -> +7; co TZID / tha noi -> giu gio."""
    v = gia_tri.strip()
    try:
        if re.fullmatch(r"\d{8}", v) or "VALUE=DATE" in tham_so.upper() and len(v) == 8:
            return dt.datetime.strptime(v, "%Y%m%d").date().isoformat()
        m = re.fullmatch(r"(\d{8}T\d{4})(\d{2})?(Z)?", v)
        if not m:
            return ""
        t = dt.datetime.strptime(m.group(1), "%Y%m%dT%H%M")
        if m.group(3):
            t = t.replace(tzinfo=dt.timezone.utc).astimezone(GIO_VN).replace(tzinfo=None)
        return t.strftime("%Y-%m-%dT%H:%M")
    except ValueError:
        return ""


def doan_loai(chu):
    c = str(chu or "").lower()
    for loai, mau in LOAI_TU_KHOA:
        if re.search(mau, c):
            return loai
    return "ghi_chu"


def doc_ics(du_lieu):
    """bytes / str .ics -> [ban nhap dat cho] (theo thu tu thoi gian)."""
    if isinstance(du_lieu, bytes):
        if len(du_lieu) > TOI_DA_BYTE:
            raise LoiIcs("Tệp quá lớn (tối đa 512 KB)")
        du_lieu = du_lieu.decode("utf-8", errors="replace")
    if "BEGIN:VCALENDAR" not in du_lieu.upper():
        raise LoiIcs("Không phải tệp lịch .ics")
    ra, sk = [], None
    for d in _mo_dong(du_lieu):
        u = d.upper()
        if u.startswith("BEGIN:VEVENT"):
            sk = {}
            continue
        if u.startswith("END:VEVENT"):
            if sk is not None and (sk.get("SUMMARY") or sk.get("DTSTART")):
                ra.append(sk)
            sk = None
            if len(ra) > TOI_DA_SU_KIEN:
                raise LoiIcs(f"Tệp có quá nhiều sự kiện (tối đa {TOI_DA_SU_KIEN})")
            continue
        if sk is None or ":" not in d:
            continue
        ten_ts, gia_tri = d.split(":", 1)
        ten, _, ts = ten_ts.partition(";")
        ten = ten.upper()
        if ten in ("SUMMARY", "LOCATION", "DESCRIPTION"):
            sk[ten] = _bo_thoat(gia_tri)
        elif ten in ("DTSTART", "DTEND"):
            sk[ten] = _thoi_gian(gia_tri, ts)
    out = []
    for s in ra:
        ten = (s.get("SUMMARY") or "Đặt chỗ").strip()[:120]
        mo_ta = (s.get("DESCRIPTION") or "").strip()
        m = MA_DAT.search(f"{ten}\n{mo_ta}")
        out.append(dict(loai=doan_loai(f"{ten}\n{mo_ta}\n{s.get('LOCATION', '')}"), ten=ten,
                        ma_dat_cho=m.group(1).upper()[:40] if m else "", bat_dau=(s.get("DTSTART") or "")[:16],
                        ket_thuc=(s.get("DTEND") or "")[:16], dia_chi=(s.get("LOCATION") or "")[:200],
                        ghi_chu=mo_ta[:2000]))
    out.sort(key=lambda x: x["bat_dau"] or "9999")
    return out

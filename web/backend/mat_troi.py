# -*- coding: utf-8 -*-
"""
BINH MINH / HOANG HON / GIO VANG (23/11/2026) - tinh TAI CHO theo cong thuc NOAA (General Solar Position Calculations,
gml.noaa.gov/grad/solcalc/solareqns.PDF), khong goi dich vu ngoai, khong them thu vien. Sai so ~1-2 phut (doi chieu
sunrise-sunset.org: Ha Noi 21/6/2026 moc 05:16 / lan 18:41; Hue 21/12/2026 06:13 / 17:22 - xem kiem_thu_dot3.py).
Toa do = khu khach san trung tam vung (gio thuc o diem tham quan cach vai chuc km lech < 1-2 phut).
GIO VANG: quy uoc nhiep anh ~1 gio sau binh minh va ~1 gio truoc hoang hon (anh sang thap, am) - chi la goi y.
"""
import datetime as dt
import math

MUI_GIO_VN = 7


def _phut(p):
    p = int(round(p)) % 1440
    return f"{p // 60:02d}:{p % 60:02d}"


def mat_troi(lat, lon, ngay, mui_gio=MUI_GIO_VN):
    """-> dict(moc, lan, gio_vang_sang, gio_vang_chieu, ban_ngay) theo gio dia phuong; None neu khong tinh duoc
    (vung cuc - khong xay ra o Viet Nam)."""
    if isinstance(ngay, str):
        ngay = dt.date.fromisoformat(ngay[:10])
    lat, lon = float(lat), float(lon)
    n = ngay.timetuple().tm_yday
    nam_nhuan = ngay.year % 4 == 0 and (ngay.year % 100 != 0 or ngay.year % 400 == 0)
    g = 2 * math.pi / (366 if nam_nhuan else 365) * (n - 1)          # goc nam (tinh luc 12:00)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))                      # phuong trinh thoi gian (phut)
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))   # xich vi (rad)
    phi = math.radians(lat)
    x = math.cos(math.radians(90.833)) / (math.cos(phi) * math.cos(decl)) - math.tan(phi) * math.tan(decl)
    if not -1 <= x <= 1:
        return None
    ha = math.degrees(math.acos(x))                                    # goc gio luc moc / lan (do)
    moc = 720 - 4 * (lon + ha) - eqt + 60 * mui_gio
    lan = 720 - 4 * (lon - ha) - eqt + 60 * mui_gio
    dai = lan - moc
    return dict(moc=_phut(moc), lan=_phut(lan), gio_vang_sang=f"{_phut(moc)}–{_phut(moc + 60)}",
                gio_vang_chieu=f"{_phut(lan - 60)}–{_phut(lan)}",
                ban_ngay=f"{int(dai // 60)} giờ {int(round(dai % 60)):02d} phút", phut_moc=round(moc, 1),
                phut_lan=round(lan, 1))

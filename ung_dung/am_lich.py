# -*- coding: utf-8 -*-
"""
DOI NGAY DUONG LICH -> AM LICH VIET NAM (mui gio +7), thuat toan thien van cua Ho Ngoc Duc
(https://www.informatik.uni-leipzig.de/~duc/amlich/calrules.html) - khong can thu vien ngoai.
Dung cho su kien theo am lich: Dem pho co Hoi An (dem 14 am lich hang thang: tat den dien, den long, tha hoa dang).
"""
import math

TZ = 7.0


def jd_tu_ngay(d, m, y):
    a = (14 - m) // 12
    y_ = y + 4800 - a
    m_ = m + 12 * a - 3
    jd = d + (153 * m_ + 2) // 5 + 365 * y_ + y_ // 4 - y_ // 100 + y_ // 400 - 32045
    if jd < 2299161:
        jd = d + (153 * m_ + 2) // 5 + 365 * y_ + y_ // 4 - 32083
    return jd


def _trang_moi(k):
    T = k / 1236.85
    T2, T3 = T * T, T * T * T
    dr = math.pi / 180
    Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    Jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    C1 = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    C1 -= 0.4068 * math.sin(Mpr * dr) - 0.0161 * math.sin(dr * 2 * Mpr)
    C1 -= 0.0004 * math.sin(dr * 3 * Mpr)
    C1 += 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    C1 -= 0.0074 * math.sin(dr * (M - Mpr)) - 0.0004 * math.sin(dr * (2 * F + M))
    C1 -= 0.0004 * math.sin(dr * (2 * F - M)) + 0.0006 * math.sin(dr * (2 * F + Mpr))
    C1 += 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        deltat = -0.000278 + 0.000265 * T + 0.000262 * T2
    return Jd1 + C1 - deltat


def ngay_trang_moi(k):
    return int(math.floor(_trang_moi(k) + 0.5 + TZ / 24))


def _kinh_do_mat_troi(jdn):
    T = (jdn - 2451545.5 - TZ / 24) / 36525
    T2 = T * T
    dr = math.pi / 180
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M)
    DL += (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L = L - math.pi * 2 * int(L / (math.pi * 2))
    return int(L / math.pi * 6)


def _thang_11(y):
    off = jd_tu_ngay(31, 12, y) - 2415021
    k = int(off / 29.530588853)
    nm = ngay_trang_moi(k)
    if _kinh_do_mat_troi(nm) >= 9:
        nm = ngay_trang_moi(k - 1)
    return nm


def _thang_nhuan(a11):
    k = int((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    i, arc = 1, _kinh_do_mat_troi(ngay_trang_moi(k + 1))
    last = arc
    while True:
        last = arc
        i += 1
        arc = _kinh_do_mat_troi(ngay_trang_moi(k + i))
        if not (arc != last and i < 14):
            break
    return i - 1


def am_lich(d, m, y):
    """-> (ngay, thang, nam, nhuan) am lich."""
    jd = jd_tu_ngay(d, m, y)
    k = int((jd - 2415021.076998695) / 29.530588853)
    dau_thang = ngay_trang_moi(k + 1)
    if dau_thang > jd:
        dau_thang = ngay_trang_moi(k)
    a11 = _thang_11(y)
    b11 = a11
    if a11 >= dau_thang:
        nam = y
        a11 = _thang_11(y - 1)
    else:
        nam = y + 1
        b11 = _thang_11(y + 1)
    ngay = jd - dau_thang + 1
    diff = int((dau_thang - a11) / 29)
    nhuan = 0
    thang = diff + 11
    if b11 - a11 > 365:
        lo = _thang_nhuan(a11)
        if diff >= lo:
            thang = diff + 10
            if diff == lo:
                nhuan = 1
    if thang > 12:
        thang -= 12
    if thang >= 11 and diff < 4:
        nam -= 1
    return ngay, thang, nam, nhuan

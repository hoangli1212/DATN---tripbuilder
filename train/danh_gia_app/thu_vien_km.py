import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""Tinh quang duong (km) cua mot chuoi diem (lat, lon) - dung trong danh_gia_thuc_te.py."""
import math


def km_2_diem(a, b):
    """Khoang cach duong chim bay (km, haversine) giua 2 diem (lat, lon)."""
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def km_chuoi(diem, he_so=1.0):
    """Tong km giua cac diem lien tiep x he so duong vong."""
    return sum(km_2_diem(a, b) for a, b in zip(diem[:-1], diem[1:])) * he_so

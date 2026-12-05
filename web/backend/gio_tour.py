# -*- coding: utf-8 -*-
"""
GIO DOAN TOUR DEN THEO TUNG DIEM (04/12/2026) - doc ung_dung/gio_dong_khach.csv (xu_ly/gio_dong_khach.py; danh gia cheo
o results/gio_dong_khach.md). Chi dung nguon GIO DOAN TOUR (nguon gio chup anh khong vuot phan bo chung -> bo).
  cua(ma_dd)                     -> dict(muc "rieng" | "it", n, ty_le[8], khung[8]) | None (it hon 5 luot tour: khong hien)
  danh_gia_luc_den(x, phut, mo, dong) -> dict(luc_den "dong"|"vua"|"vang", goi_y_khung "7–9h"...) | None
Khung 2 gio 6-8 ... 20-22. "dong" = ty le khung >= 60 % khung cao nhat; goi y = 2 khung thap nhat NAM TRON trong gio mo cua.
"""
import csv
import os

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(GOC, "ung_dung", "gio_dong_khach.csv")
KHUNG = list(range(6, 22, 2))
_C = {}


def bang():
    if "b" not in _C:
        b = {}
        try:
            with open(F, encoding="utf-8-sig", newline="") as f:
                for r in csv.DictReader(f):
                    if r.get("muc") in ("rieng", "it"):
                        b[int(r["ma_dd"])] = dict(muc=r["muc"], n=int(r["n_tour"]),
                                                  ty_le=[float(r[f"t{i}"]) for i in range(len(KHUNG))])
        except FileNotFoundError:
            pass
        _C["b"] = b
    return _C["b"]


def cua(ma_dd):
    try:
        x = bang().get(int(float(ma_dd)))
    except (TypeError, ValueError):
        return None
    if not x:
        return None
    m = max(x["ty_le"]) or 1.0
    return dict(muc=x["muc"], n=x["n"], ty_le=[round(v / m, 3) for v in x["ty_le"]],
                khung=[f"{h}–{h + 2}h" for h in KHUNG])


def _phut(s):
    try:
        h, m = str(s).split(":")[:2]
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def danh_gia_luc_den(x, gio_den, mo="", dong=""):
    """x = cua(...); gio_den "HH:MM" -> muc luc den + goi y khung vang hon (trong gio mo cua)."""
    p = _phut(gio_den)
    if not x or p is None:
        return None
    i = (p // 60 - 6) // 2
    if not 0 <= i < len(KHUNG):
        return None
    tl = x["ty_le"]
    luc = "dong" if tl[i] >= 0.6 else "vang" if tl[i] <= 0.25 else "vua"
    a, z = _phut(mo), _phut(dong)
    mo_cua = [j for j in range(len(KHUNG)) if (a is None or KHUNG[j] * 60 >= a) and (z is None or (KHUNG[j] + 2) * 60 <= z)]
    vang = sorted((j for j in mo_cua if tl[j] <= 0.25 and j != i), key=lambda j: (tl[j], abs(j - i)))[:2]
    return dict(luc_den=luc, goi_y_khung=[x["khung"][j] for j in sorted(vang)])

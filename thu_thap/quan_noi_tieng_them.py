# -*- coding: utf-8 -*-
"""
NAP 1 LO QUAN NOI TIENG vao data_vn/toan_quoc/quan_noi_tieng_nguon.csv (roi chay thu_thap/quan_noi_tieng.py de dinh vi).

Dau vao: tep JSON {"vung": {"<ten vung trong dong>": ["ma_vung", "khu"]}, "trang": {"P1": "ten bai mm/yyyy @ url"},
"ghi_trang": {"P3": "ghi chu chung cho dong lay tu trang nay"}, "dong": "<cac dong loai|vung|ten|mon|so|duong|mo|dong|
gia_min|gia_max|trang>"}  (loai Q = quan an, C = ca phe).

Luat dien (ghi ro la UOC LUONG trong cot gia_nguon / gio_nguon = 0):
  gio thieu -> theo loai mon (bun / pho / banh cuon 06:00-13:30; lau / hai san / nuong / com 10:00-22:00; ca phe
               07:00-22:00); dong qua nua dem -> 23:30
  gia thieu -> theo loai mon (bun / pho 35-60 nghin; banh xeo / khot 30-60; com 40-80; lau / hai san / oc / de / nuong
               150-350; nha hang 200-450; ca phe 25-60)
  bua       -> theo gio mo: sang neu mo <= 08:00; trua neu mo qua 11:30-13:00; toi neu mo qua 18:00-19:30
Trung ten trong cung vung -> giu dong dau. Chay lai cung tep -> thay dong cu cung (vung, ten).
CHAY: python thu_thap/quan_noi_tieng_them.py <lo.json>
"""
import csv
import json
import os
import re
import sys

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(GOC, "data_vn", "toan_quoc", "quan_noi_tieng_nguon.csv")
COT = ["loai", "vung", "khu", "ten", "mon", "so", "duong", "bua", "mo", "dong", "gia_min", "gia_max", "gia_nguon",
       "gio_nguon", "nguon", "ghi_chu", "ten_osm"]
SANG = ("bánh cuốn", "phở", "bún", "miến", "bánh canh", "hủ tiếu", "xôi", "bánh mì", "cháo", "bánh căn", "bánh bèo")
BANH = ("bánh xèo", "bánh khọt", "bánh tráng", "bánh tôm")
COM = ("cơm",)
NANG = ("lẩu", "hải sản", "ốc", "cua", "dê", "nướng", "cá", "gà", "sam", "tôm", "mẹt", "lợn", "thắng cố", "vịt", "kho")


def loai_mon(loai, ten, mon):
    s = f"{mon} {ten}".lower()
    if loai == "C":
        return "ca_phe"
    for k, ds in (("sang", SANG), ("banh", BANH), ("com", COM), ("nang", NANG)):
        if any(w in s for w in ds):
            return k
    return "nha_hang"


GIO = {"sang": ("06:00", "13:30"), "banh": ("10:00", "21:00"), "com": ("10:00", "21:30"), "nang": ("10:00", "22:00"),
       "nha_hang": ("10:00", "22:00"), "ca_phe": ("07:00", "22:00")}
GIA = {"sang": (35000, 60000), "banh": (30000, 60000), "com": (40000, 80000), "nang": (150000, 350000),
       "nha_hang": (200000, 450000), "ca_phe": (25000, 60000)}


def phut(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def gio_chuan(t):
    m = re.fullmatch(r"\s*(\d{1,2})[:h](\d{2})?\s*", t or "")
    if not m:
        return ""
    h, mm = int(m[1]), int(m[2] or 0)
    return f"{h:02d}:{mm:02d}"


def bua(mo, dong):
    a, b = phut(mo), phut(dong)
    out = []
    if a <= 8 * 60:
        out.append("sang")
    if a <= 11 * 60 + 30 and b >= 13 * 60:
        out.append("trua")
    if a <= 18 * 60 and b >= 19 * 60 + 30:
        out.append("toi")
    return ";".join(out)


def main(f_lo):
    lo = json.load(open(f_lo, encoding="utf-8"), strict=False)     # "dong" viet nhieu dong cho de doc
    cu = list(csv.DictReader(open(F, encoding="utf-8")))
    moi, da = [], set()
    for ln in lo["dong"].strip().splitlines():
        p = [x.strip() for x in ln.split("|")]
        if len(p) < 11 or p[0] not in ("Q", "C"):
            continue
        loai, vung_t, ten, mon, so, duong, mo, dong, g1, g2, trang = p[:11]
        ma, khu = lo["vung"][vung_t]
        # khong co pho: chi nhan khi lo cho phep (thi tran nho, ten quan rieng -> khop ten OSM >= 0.8, xem dinh_vi)
        if (ma, ten.lower()) in da or (not duong and not lo.get("cho_phep_khong_pho")):
            continue
        da.add((ma, ten.lower()))
        so = re.split(r"\s*[–-]\s*|\s+", so)[0] if so else ""
        k = loai_mon(loai, ten, mon)
        mo, dong = gio_chuan(mo), gio_chuan(dong)
        gio_ng = bool(mo and dong)
        if not gio_ng:
            mo, dong = GIO[k]
        if dong in ("00:00", "24:00") or phut(dong) <= phut(mo):
            dong = "23:30"                                   # mo qua nua dem -> app tinh toi 23:30
        gia_ng = bool(g1 and g2)
        gmin, gmax = (int(g1), int(g2)) if gia_ng else GIA[k]
        b = "" if loai == "C" else bua(mo, dong)
        if loai == "Q" and not b:
            continue                                         # khong ban bua chinh nao (vd chi ban 15:00-17:00)
        ghi = lo.get("ghi_trang", {}).get(trang, "")
        moi.append(dict(loai="quan" if loai == "Q" else "ca_phe", vung=ma, khu=khu, ten=ten, mon=(mon or "").strip()
                        .capitalize(), so=so, duong=duong, bua=b, mo=mo, dong=dong, gia_min=gmin, gia_max=gmax,
                        gia_nguon=int(gia_ng), gio_nguon=int(gio_ng), nguon=lo["trang"][trang], ghi_chu=ghi, ten_osm=""))
    khoa = {(r["vung"], r["ten"]) for r in moi}
    giu = [r for r in cu if (r["vung"], r["ten"]) not in khoa]
    with open(F, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COT)
        w.writeheader()
        w.writerows(giu + moi)
    import collections
    print(f"them / thay {len(moi)} dong:", dict(collections.Counter((r["vung"], r["loai"]) for r in moi)), "- tong", len(giu + moi))


if __name__ == "__main__":
    main(sys.argv[1])

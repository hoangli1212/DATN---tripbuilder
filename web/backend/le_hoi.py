# -*- coding: utf-8 -*-
"""
LE HOI & SU KIEN TRONG CHUYEN DI (03/12/2026). Bang data_vn/toan_quoc/le_hoi.csv (co nguon) - moi dong 1 quy luat lap:
  nam_am       hang nam theo AM LICH, bd..kt = "dd/mm" am lich (vd Trung Thu 15/08)
  nam_duong    hang nam theo duong lich, "dd/mm"
  nam_le_duong nhu nam_duong nhung CHI nam le (vd Festival Hoa Da Lat thang 12 nam le)
  thang_am     ngay am lich hang thang, bd = so ngay (vd Dem pho co Hoi An 14 am lich)
  hang_tuan    thu trong tuan, bd = T2..CN (vd cho tinh Sa Pa toi thu Bay)
  mot_lan      khoang ngay cu the "YYYY-MM-DD"
vung = ma vung app, "*" = toan quoc. Chuyen di ngan -> doi TUNG NGAY trong chuyen sang am lich (ung_dung/am_lich.py) roi so.
"""
import csv
import datetime as dt
import os

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(GOC, "data_vn", "toan_quoc", "le_hoi.csv")
THU = {"T2": 0, "T3": 1, "T4": 2, "T5": 3, "T6": 4, "T7": 5, "CN": 6}
_BANG = {}


def bang():
    if "d" not in _BANG:
        _BANG["d"] = list(csv.DictReader(open(F, encoding="utf-8"))) if os.path.exists(F) else []
    return _BANG["d"]


def _dm(s):
    d, m = s.split("/")
    return int(m), int(d)                       # (thang, ngay) de so sanh theo thu tu trong nam


def _trong(mm_dd, bd, kt):
    """mm_dd trong khoang bd..kt ("dd/mm"); khoang vat qua cuoi nam (vd 20/12..05/01) cung dung."""
    a, b = _dm(bd), _dm(kt or bd)
    return a <= mm_dd <= b if a <= b else (mm_dd >= a or mm_dd <= b)


def khop(r, ngay):
    """dong le hoi r co dien ra vao ngay (date) khong -> (True/False, ghi am lich | '')."""
    lap = r["lap"]
    if lap in ("nam_duong", "nam_le_duong"):
        if lap == "nam_le_duong" and ngay.year % 2 == 0:
            return False, ""
        return _trong((ngay.month, ngay.day), r["bd"], r["kt"]), ""
    if lap == "hang_tuan":
        return ngay.weekday() == THU.get(r["bd"], -1), ""
    if lap == "mot_lan":
        return dt.date.fromisoformat(r["bd"]) <= ngay <= dt.date.fromisoformat(r["kt"] or r["bd"]), ""
    import sys
    sys.path.insert(0, os.path.join(GOC, "ung_dung"))
    from am_lich import am_lich
    d, m, _, nhuan = am_lich(ngay.day, ngay.month, ngay.year)
    if nhuan:                                   # thang nhuan: le hoi am lich to chuc theo thang chinh -> bo qua
        return False, ""
    ghi = f"{d}/{m} âm lịch"
    if lap == "thang_am":
        return d == int(r["bd"]), ghi
    if lap == "nam_am":
        return _trong((m, d), r["bd"], r["kt"]), ghi
    return False, ""


def trong_chuyen(ngay_vung, toi_da=8):
    """ngay_vung: [(date, ma_vung)] tung ngay cua chuyen -> [dict(ten, vung, ngay=[dd/mm...], am, dia_diem, mo_ta, nguon,
    ghi_chu)] cac le hoi / su kien roi vao chuyen (vung "*" ap moi vung); gop cac ngay lien tiep cua cung 1 su kien."""
    ra = {}
    for r in bang():
        for i_ngay, (ngay, vung) in enumerate(ngay_vung):
            if r["vung"] not in ("*", vung):
                continue
            co, ghi = khop(r, ngay)
            if not co:
                continue
            x = ra.setdefault(r["ten"], dict(ten=r["ten"], vung=r["vung"], ngay=[], am=[], dia_diem=r["dia_diem"],
                                             mo_ta=r["mo_ta"], nguon=r["nguon"], ghi_chu=r.get("ghi_chu") or "",
                                             toan_quoc=r["vung"] == "*", diem_app=r.get("diem_app") or "",
                                             i_ngay=[]))
            nhan = ngay.strftime("%d/%m")
            if nhan not in x["ngay"]:
                x["ngay"].append(nhan)
                x["i_ngay"].append(i_ngay)
                if ghi:
                    x["am"].append(ghi)
    # su kien rieng cua vung truoc, roi le toan quoc
    return sorted(ra.values(), key=lambda x: (x["toan_quoc"], x["ngay"][0]))[:toi_da]

# -*- coding: utf-8 -*-
"""
KIEM CHUNG DIA LY CAU TRA LOI CUA TRO LY (04/12/2026).

Loi da gap: mo hinh tu dien tinh sai ("Mộc Châu (Thanh Hóa)" - dung la Sơn La) vi ket qua cong cu khong co ten tinh.
  1) tinh_cua_vung(ma): bang data_vn/toan_quoc/vung_tinh.csv (34 tinh tu 1/7/2025, Nghi quyet 202/2025/QH15, doi chieu
     tinh_thanh_34.csv) + ten tinh CU khach hay goi -> dua vao ket qua cong cu.
  2) soat_tinh(tra_loi, b): tim cum "<ten> (<tinh>)", "<ten> thuộc / ở tỉnh <tinh>"; <ten> la TEN VUNG (hoac ten diem app
     da biet tinh) ma <tinh> la ten mot tinh KHONG khop -> thay bang tinh dung, tra danh sach da sua. Ten diem chua biet
     tinh -> de nguyen (vd vung Ninh Bình co diem o Thanh Hóa: khong doan).
"""
import csv
import os
import re
import sys
import unicodedata

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
if os.path.join(GOC, "ung_dung") not in sys.path:             # doc_cau_them (VUNG_TU) nam o ung_dung/
    sys.path.insert(0, os.path.join(GOC, "ung_dung"))
_C = {}


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())


def _nap():
    if "vt" in _C:
        return
    vt = {}
    with open(os.path.join(TQ, "vung_tinh.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            vt[r["vung"]] = dict(tinh=[x for x in r["tinh"].split(";") if x],
                                 tinh_cu=[x for x in (r.get("tinh_cu") or "").split(";") if x], ghi_chu=r.get("ghi_chu") or "")
    ten_tinh = {}
    with open(os.path.join(TQ, "tinh_thanh_34.csv"), encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ten_tinh[bo_dau(r["ten_ngan"])] = r["ten_ngan"]
            for x in (r.get("ten_cu") or "").split(";"):
                if x:
                    ten_tinh[bo_dau(x)] = x
    for x in ("Thừa Thiên Huế", "TP.HCM", "TP HCM", "Thành phố Hồ Chí Minh", "Sài Gòn", "Bà Rịa Vũng Tàu"):
        ten_tinh[bo_dau(x)] = x
    _C["vt"], _C["ten_tinh"] = vt, ten_tinh
    try:                                                   # tinh cua tung DIEM (khi biet) - dia_diem_lam_giau.csv
        d = {}
        with open(os.path.join(TQ, "dia_diem_lam_giau.csv"), encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("tinh"):
                    d[(r["ten"], r["vung"])] = r["tinh"].replace("Thành phố ", "").replace("Tỉnh ", "")
        _C["tinh_diem"] = d
    except FileNotFoundError:
        _C["tinh_diem"] = {}


def tinh_cua_vung(ma):
    """-> "Sơn La" | "Gia Lai (trước 7/2025: Bình Định)" | None."""
    _nap()
    x = _C["vt"].get(ma)
    if not x:
        return None
    s = ", ".join(x["tinh"])
    return s + (f" (trước 7/2025: {', '.join(x['tinh_cu'])})" if x["tinh_cu"] else "")


def vung_cua_tinh(ten):
    """ten tinh (moi hoac cu, co / khong dau) -> ma vung DAU TIEN trong vung_tinh.csv thuoc tinh do | None."""
    _nap()
    b = bo_dau(ten)
    b = {"tp hcm": "ho chi minh", "sai gon": "ho chi minh", "thanh pho ho chi minh": "ho chi minh"}.get(b, b)
    for v, x in _C["vt"].items():
        if b in {bo_dau(t) for t in x["tinh"] + x["tinh_cu"]}:
            return v
    return None


def _hop_le(vung):
    x = _C["vt"].get(vung) or {}
    return {bo_dau(t) for t in x.get("tinh", []) + x.get("tinh_cu", [])}


def _chu_the(cum, b):
    """cum (phan dung truoc "(" / "thuộc") -> (vung, tinh diem | None, la_vung) cua ten vung / ten diem DAI NHAT o CUOI cum."""
    s = bo_dau(cum)
    s = re.sub(r"\s+(?:la|nam|von|hien nay|hien|nay|thi|cung)\b.*$", "", s)   # "Phú Quốc là đảo thuộc ..." -> "phu quoc"
    tot = None
    try:
        from doc_cau_them import VUNG_TU
        for v, mau in VUNG_TU:
            for m in re.finditer(mau, " " + s + " "):
                if m.end() >= len(s) - 1 and (tot is None or m.end() - m.start() > tot[3]):
                    tot = (v, None, True, m.end() - m.start())
    except ImportError:                                    # pragma: no cover
        pass
    if b is not None:
        for d in b.dd:
            t = bo_dau(d["ten"])
            if len(t) >= 4 and s.endswith(t) and (tot is None or len(t) > tot[3]):
                tot = (d["vung"], _C["tinh_diem"].get((d["ten"], d["vung"])), False, len(t))
    return tot[:3] if tot else None


MAU = [re.compile(r"([^\n()|*]{2,70}?)\**\s*\(\s*(?:tỉnh\s+|thuộc\s+)?([^()\n,;|]{3,30}?)\s*\)"),
       re.compile(r"([^\n,.;:()|*]{2,70}?)\**\s+(?:thuộc|ở|tại)\s+(?:tỉnh\s+|thành phố\s+)?\**"
                  r"([A-ZĐÂÊÔƠƯÁÀẢÃẠ][^\n,.;:()|*]{2,30})")]


def soat_tinh(tra_loi, b=None):
    """-> (cau tra loi da sua, [dict(cum, sai, dung)])."""
    _nap()
    sua = []
    out = tra_loi
    for mau in MAU:
        for m in reversed(list(mau.finditer(out))):   # tu cuoi len: sua khong lech vi tri
            cum, x = m.group(1).strip(" *"), m.group(2).strip(" *")
            # chi xet khi x la (hoac bat dau bang) ten mot tinh: "Sơn La", "Thanh Hóa – Tây Bắc"...
            xb = bo_dau(x)
            khop = next((k for k in sorted(_C["ten_tinh"], key=len, reverse=True) if xb == k or xb.startswith(k + " ")), None)
            if not khop:
                continue
            ct = _chu_the(cum, b)
            if not ct:
                continue
            vung, tinh_diem, la_vung = ct
            hop = _hop_le(vung) | ({bo_dau(tinh_diem)} if tinh_diem else set())
            moi_ = {bo_dau(t) for t in _C["vt"].get(vung, {}).get("tinh", [])}
            hien = ", ".join(_C["vt"].get(vung, {}).get("tinh", []))
            if (la_vung and khop in hop and khop not in moi_ and not tinh_diem and bo_dau(hien) not in khop
                    and not re.match(r"\s*\**\s*[(,–-]\s*(?:từ|nay|trước|sau|cũ)", out[m.end(2):m.end(2) + 14])):
                # (04/12/2026) ten tinh CU cua vung ("Phú Quốc thuộc Kiên Giang") -> giu, them tinh hien nay (sap nhap
                # 7/2025; "Thừa Thiên Huế" -> "Huế" khong ghi vi ten moi nam san trong ten cu)
                ghep = f", nay thuộc {hien}" if mau is MAU[0] else f" (nay thuộc {hien})"
                ten_c = _C["ten_tinh"][khop]
                vt_ = m.start(2) + (len(ten_c) if bo_dau(m.group(2)[:len(ten_c)]) == khop else len(m.group(2).rstrip()))
                out = out[:vt_] + ghep + out[vt_:]
                sua.append(dict(cum=cum[-40:], sai=_C["ten_tinh"][khop], dung=hien, ten_cu=True))
                continue
            if khop in hop or not hop:
                continue
            if not la_vung and not tinh_diem:              # ten diem chua biet tinh -> khong doan
                continue
            dung = tinh_diem or _C["vt"][vung]["tinh"][0]
            if bo_dau(dung) == khop:
                continue
            sai = _C["ten_tinh"][khop]
            vt0, vt1 = m.start(2), m.start(2) + len(m.group(2))
            moi = m.group(2).replace(m.group(2)[:len(sai)], dung, 1) if bo_dau(m.group(2)[:len(sai)]) == khop else dung
            out = out[:vt0] + moi + out[vt1:]
            sua.append(dict(cum=cum[-40:], sai=sai, dung=dung))
    return out, sua

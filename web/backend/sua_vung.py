# -*- coding: utf-8 -*-
"""
SUA LICH THEO VUNG BANG CAU NOI (04/12/2026) - bo sung cho sua_bang_cau.tach_them_vung (them vung MOI):
  them_ngay_vung  vung, so_ngay (+ / -)   "thêm 1 ngày ở Quảng Bình", "ở Huế thêm 1 ngày", "bớt 1 ngày ở Huế",
                                           "thêm 1 ngày nữa" (khong noi vung -> vung cuoi chuyen, ghi ro)
  bo_vung         vung                     "không đi Huế nữa", "bỏ Huế" (chi khi chuyen co >= 2 vung)
  doi_thu_tu      tuyen moi                "đi Huế trước rồi mới Quảng Bình", "Quảng Bình sau Huế"
  vi_tri_sau_ngay(nmv, n)                  "thêm 2 ngày ở Huế sau ngày 2" -> chen vung moi sau vung chua ngay n
LUAT minh bach tren cau bo dau (khong hoc may); ve khong khop -> de nguyen cho bo sua diem (sua_bang_cau.hieu).
"""
import re

from sua_bang_cau import SO_CHU_NGAY, bo_dau, tach_ve

SO = r"(\d{1,2}|mot|hai|ba|bon|nam|sau|bay)"
THEM = r"(?:them|cong them|keo dai(?: them)?|o them|choi them|tang)"
BOT = r"(?:bot|giam|rut ngan|cat|bo bot|bo di)"


def _so(t):
    return int(t) if t.isdigit() else SO_CHU_NGAY.get(t, 1)


def _vung(s_, chi=None):
    """[(bat dau, ket thuc, ma vung)] cac vung duoc nhac trong chuoi bo dau (chi = tap vung can xet, None = moi vung)."""
    try:
        from doc_cau_them import VUNG_TU
    except ImportError:                                  # pragma: no cover
        return []
    ra = []
    for v, mau in VUNG_TU:
        if chi is None or v in chi:
            m = re.search(mau, s_)
            if m:
                ra.append((m.start(), m.end(), v))
    return sorted(ra)


def vi_tri_sau_ngay(nmv, n):
    """chen vung moi SAU ngay n (1-based) -> (chi so chen trong tuyen = sau vung chua ngay n, n la ngay cuoi vung do?)."""
    tong = 0
    for i, d in enumerate(nmv):
        tong += d
        if n <= tong:
            return i + 1, n == tong
    return len(nmv), True


def _doi_thu_tu(cau, tuyen):
    """xet CA CAU (tach_ve cat o 'roi', 'sau do'): "A truoc (roi moi) B" / "A sau B" / "doi thu tu ... A truoc B"."""
    if len(tuyen) < 2:
        return None
    s_ = " " + bo_dau(cau) + " "
    vt = _vung(s_, set(tuyen))
    if len(vt) < 2:
        return None
    (a0, a1, va), (b0, _b1, vb) = vt[0], vt[1]
    giua = s_[a1:b0]
    if re.search(r"^\s*(truoc|di truoc|o truoc)\b", giua) or re.search(r"\b(roi moi|roi|sau do|xong (roi )?moi)\b", giua) \
            and re.search(r"\b(di|toi|den|ghe|tham)\b", s_[max(0, a0 - 12):a0] + " " + giua):
        truoc, sau_ = va, vb
    elif re.search(r"^\s*(sau|di sau|o sau)\b", giua):
        truoc, sau_ = vb, va
    else:
        return None
    if tuyen.index(truoc) < tuyen.index(sau_):
        return dict(loai="doi_thu_tu", tuyen=list(tuyen), da_dung=True)
    moi = [x for x in tuyen if x != truoc]
    moi.insert(moi.index(sau_), truoc)
    return dict(loai="doi_thu_tu", tuyen=moi)


def tach_sua_vung(cau, tuyen, nmv):
    """-> (ds thao tac, phan cau con lai). tuyen = ma vung theo thu tu, nmv = so ngay tung vung (cung do dai)."""
    dt_ = _doi_thu_tu(cau, tuyen)
    if dt_ is not None:
        return [dt_], ""
    ve = tach_ve(cau) or [cau]
    ra, dung = [], set()
    for i_ve, v_ in enumerate(ve):
        s_ = " " + bo_dau(v_) + " "
        moi_ = [v for _, _, v in _vung(s_) if v not in tuyen]
        if moi_:
            continue                                     # vung CHUA co -> viec cua tach_them_vung, khong doan
        vt = _vung(s_, set(tuyen))
        # 1) them / bot ngay o vung dang co
        m = re.search(rf"\b{THEM} {SO} ngay\b", s_) or re.search(rf"\b{SO} ngay nua\b", s_)
        m_bot = re.search(rf"\b{BOT} (?:di )?{SO} ngay\b", s_)
        mm = m_bot or m
        if mm and not re.search(r"\b(sau|truoc) ngay\b", s_):
            n = _so(mm.group(1)) * (-1 if m_bot else 1)
            sau_ = [x for x in vt if 0 <= x[0] - mm.end() <= 12]       # "them 1 ngay (o) Hue"
            truoc_ = [x for x in vt if 0 <= mm.start() - x[1] <= 12]   # "o Hue them 1 ngay"
            chon = (sau_ or truoc_ or (vt if len(vt) == 1 else []))
            v = chon[0][2] if chon else tuyen[-1]
            ra.append(dict(loai="them_ngay_vung", vung=v, so_ngay=n, mac_dinh_vung=not chon))
            dung.add(i_ve)
            continue
        # 2) bo ca vung: "khong di Hue nua", "bo Hue", "bo vung Hue"
        if vt:                                           # chuyen 1 vung -> dich_vu.bo_vung bao ro, khong lam
            a0, a1, v = vt[0]
            truoc_v, sau_v = s_[max(0, a0 - 25):a0], s_[a1:]
            if re.search(r"\b(bo|bo qua|huy|khong (di|den|ghe|toi)|thoi khong di|khong can di)( vung)?\s*$", truoc_v) \
                    and re.fullmatch(r"\s*(nua|ra|di|khoi (lich|chuyen))?\s*", sau_v):
                ra.append(dict(loai="bo_vung", vung=v))
                dung.add(i_ve)
    if not ra:
        return [], cau
    return ra, ", ".join(x for i, x in enumerate(ve) if i not in dung)


def mo_ta(x, ten_vung=lambda v: v):
    if x["loai"] == "them_ngay_vung":
        n = x["so_ngay"]
        return (f"{'Thêm' if n > 0 else 'Bớt'} {abs(n)} ngày ở {ten_vung(x['vung'])}"
                + (" (không nói vùng nên lấy vùng cuối chuyến)" if x.get("mac_dinh_vung") else ""))
    if x["loai"] == "bo_vung":
        return f"Bỏ {ten_vung(x['vung'])} khỏi chuyến"
    if x["loai"] == "doi_thu_tu":
        return ("Thứ tự vùng đã đúng: " if x.get("da_dung") else "Đổi thứ tự vùng: ") + " → ".join(ten_vung(v) for v in x["tuyen"])
    return str(x)

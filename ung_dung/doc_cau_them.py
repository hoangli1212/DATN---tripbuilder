# -*- coding: utf-8 -*-
"""
DOC THEM TU CAU NGUOI DUNG (bo sung cho mo hinh hieu cau hieu_cau_ml.py):
  - TEN DIA DIEM cu the ("muon xem cau Rong phun lua", "khong muon di Ba Na") -> diem BAT BUOC / TRANH, khop theo ten +
    ten khac (du_lieu_train/ba_vung/ba_vung-dia-diem.csv, cot ten_khac); diem con (Cau Vang, Chua Cau...) -> diem cha;
    bo ten chung chung trung nhieu diem ("chua linh ung") va ten ngan.
  - PHUONG TIEN ("phuot xe may", "thue xe rieng", "di grab").
  - THU TU VUNG ("tu Da Nang ra Hue" -> tuyen Da Nang - Hoi An -> Hue; mo hinh coi "tu X" la noi xuat phat).
"""
import os
import re

import pandas as pd

from hieu_cau import bo_dau

HERE = os.path.dirname(os.path.abspath(__file__))
PHU_DINH = r"(khong|dung|tranh|khoi|bo qua|chang|cha)"
PT = [("xe_may", r"\b(xe may|phuot|xe tay ga|xe so|thue xe may|motorbike|scooter)\b"),
      ("xe_rieng", r"\b(xe rieng|thue xe|o to rieng|xe 4 cho|xe 7 cho|xe 16 cho|co tai xe|tai xe rieng|xe hop dong)\b"),
      ("taxi", r"\b(taxi|grab|xanh sm|be car)\b")]
VUNG_TU = [("da_nang_hoi_an", r"\b(da nang|danang|hoi an|hoian)\b"), ("hue", r"\b(hue|co do)\b")]
# app toan quoc: them cac vung con lai tu tu dien dia danh cua hieu_cau_ml (ma tp_hcm -> tphcm nhu bo toan quoc)
from hieu_cau_ml import DIEM_TAT_CA  # noqa: E402
VUNG_TU += [({"tp_hcm": "tphcm"}.get(m, m), r"\b(" + "|".join(map(re.escape, ds)) + r")\b")
            for m, (_, ds) in DIEM_TAT_CA.items() if m not in ("da_nang", "hoi_an", "hue")]
TEN_VUNG = {v for _, (_, ds) in DIEM_TAT_CA.items() for v in ds}


def _chuan(s):
    return " " + re.sub(r"[^a-z0-9]+", " ", bo_dau(str(s)).lower()).strip() + " "


class DocCauThem:
    def __init__(self, bo):
        """bo: BoLapLichVN (danh sach dia diem + quan he cha - con)."""
        f = os.path.join(os.path.dirname(HERE), "du_lieu_train", "ba_vung", "ba_vung-dia-diem.csv")
        ds = pd.read_csv(f, encoding="utf-8-sig")
        ten = {}                                              # ten chuan hoa -> tap chi so dia diem
        for k, r in enumerate(bo.dd):
            ten.setdefault(_chuan(r["ten"]), set()).add(k)
        for r in ds.itertuples():
            for t in str(r.ten_khac).split("|") if isinstance(r.ten_khac, str) else []:
                ten.setdefault(_chuan(t), set()).add(int(r.clus))
        self.ten = []
        for t, ks in ten.items():
            ks = {bo.cha.get(k, k) for k in ks}                # diem con -> diem cha
            if len(ks) != 1 or len(t.split()) < 2 or len(t.strip()) < 5:
                continue                                      # ten chung / qua ngan -> bo
            if t.strip() in ("da nang", "hoi an", "hue", "pho co", "co do", "song nuoc") or t.strip() in TEN_VUNG:
                continue
            self.ten.append((t, ks.pop()))
        self.ten.sort(key=lambda x: -len(x[0]))               # ten dai khop truoc
        self.bo = bo

    def ten_trong_cau(self, cau):
        """cac TEN dia diem (da chuan hoa, bo dau) xuat hien trong cau."""
        s = _chuan(cau)
        return [t.strip() for t, _ in self.ten if t in s]

    def dia_diem(self, cau):
        """-> (bat_buoc, tranh): chi so dia diem nhac ten trong cau; tranh neu co phu dinh trong 4 tu truoc."""
        s = _chuan(cau)
        bb, tr = [], []
        for t, k in self.ten:
            i = s.find(t)
            if i < 0 or k in bb or k in tr:
                continue
            truoc = s[:i].split()[-4:]
            (tr if re.search(PHU_DINH, " ".join(truoc)) else bb).append(k)
            s = s.replace(t, " # ")
        return bb, tr

    @staticmethod
    def phuong_tien(cau):
        s = _chuan(cau)
        for pt, mau in PT:
            if re.search(mau, s):
                return pt
        return None

    @staticmethod
    def thu_tu_vung(cau):
        """cac vung ung dung theo THU TU nhac trong cau (ca 'tu X ra Y')."""
        s = _chuan(cau)
        vt = []
        for v, mau in VUNG_TU:
            m = re.search(mau, s)
            if m:
                vt.append((m.start(), v))
        return [v for _, v in sorted(vt)]


SO_CHU = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "nam": 5}
TU_TRE = r"(be|chau|con|tre|tre em|tre nho|em be|nhoc|ban nho)"


def tre_em(cau):
    """(so tre 6-11 tuoi, so tre duoi 6 tuoi) doc tu cau; (0, 0) neu khong noi. Chi dem khi co TUOI (hoac 'em be' /
    'so sinh' = tre nho); 'tre em' khong ro tuoi -> khong doan."""
    t = _chuan(cau)
    tuoi = []
    for m in re.finditer(TU_TRE + r"((?: \d{1,2}(?: va| ,)?)+) (?:tuoi|thang)", t):
        don_vi_thang = t[m.end() - 5:m.end()].strip() == "thang"
        tuoi += [0 if don_vi_thang else int(x) for x in re.findall(r"\d{1,2}", m.group(2))]
    if not tuoi:
        m = re.search(r"(\d+|mot|hai|ba) (?:em be|be so sinh|tre so sinh)", t) or re.search(r" (em be|so sinh) ", t)
        if m:
            n = m.group(1)
            n = int(n) if n.isdigit() else SO_CHU.get(n, 1)
            return 0, n
        return 0, 0
    # "2 be 3 va 7 tuoi" -> 2 tuoi; "1 be 4 tuoi" -> 1
    return sum(6 <= x <= 11 for x in tuoi), sum(x < 6 for x in tuoi)

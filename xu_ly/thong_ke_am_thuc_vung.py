# -*- coding: utf-8 -*-
"""
AM THUC THEO VUNG TU CAU MO TA TOUR THAT (11/2026) -> ung_dung/am_thuc_vung.json

Nguon: du_lieu_train/toan_quoc/cau_mo_ta.jsonl (24.536 cau trong lich trinh tour cua cac cong ty, moi cau gan 1 dia diem
-> vung app). Moi vung:
  ty_le_am_thuc  = so cau nhac TRAI NGHIEM an uong / so cau cua vung. Tu khoa: dac san, am thuc, thuong thuc, mon ngon,
                   mon an, hai san, an vat, cho dem / pho am thuc. KHONG tinh cau hau can ("dung bua trua tai nha hang") vi
                   tour nao cung co.
  (Da thu trich MON DAC SAN tu cum sau "dac san" / "thuong thuc mon": ra nhieu cum vo nghia - "nui rung", "sam uat tren
  song" - nen KHONG xuat; can danh sach mon co nguon rieng.)
  LUU Y DIEN GIAI: ty le do muc cac TOUR NHAN MANH an uong, khong phai chat luong am thuc cua vung (Hue 2,9 % vi tour
  Hue tap trung di tich) -> app chi hien nhu so lieu mo ta co ghi nguon, khong goi la "diem am thuc".
Chi la SO LIEU MO TA de HIEN THI (the vung, lich trinh), KHONG dua vao xep hang vung (cau hinh da danh gia trong
results/tim_vung.md giu nguyen). Vung < SO_CAU_TOI_THIEU cau: khong tinh ty le (qua it du lieu).
CHAY (tu thu muc tripbuilder):  python xu_ly/thong_ke_am_thuc_vung.py
"""
import collections
import json
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
from kham_pha import TQ, TQ_TRAIN, ma_vung_app  # noqa: E402

SO_CAU_TOI_THIEU = 100
MON = r"(?:món|các món|đặc sản|hải sản|ẩm thực|cà phê|café|cafe|trà|bánh|bún|phở|mì|cơm|lẩu|nem|chè|kem|trái cây|rượu)"
AM_THUC = re.compile(r"đặc sản|ẩm thực|món ngon|món ăn|hải sản|ăn vặt|phố ẩm thực|nếm thử|thưởng thức " + MON, re.I)
SAU_TU = re.compile(r"(?:đặc sản|thưởng thức (?:món|các món))\s+((?:[\wÀ-ỹ]+\s?){1,4})", re.I)
DAU_BO = re.compile(r"^(về|qua|làm|mua|cho|của|để|được|tại|ở|nổi|nhất|như|này|đó|khác|chương|show|không|tiết|nghệ)\b", re.I)
CAT = re.compile(r"\b(tại|ở|của|và|với|cùng|nổi tiếng|như|là|trong|khi|quý|đoàn|vùng|miền|địa phương|nơi|đây|này|"
                 r"hấp dẫn|thơm|ngon|tối|trưa|sáng|nhà|hàng)\b.*$", re.I)
BO = {"", "các", "món", "những", "một", "nhiều", "ẩm", "thực", "biển", "đặc", "sản", "vùng", "địa", "phương", "tự", "do",
      "khung", "cảnh", "bữa", "cơm"}


def main():
    q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig", usecols=["ma_dd", "vung"])
    q = q.merge(dd, on="ma_dd")
    q["vung_app"] = q.vung.map(ma_vung_app())
    q = q[q.vung_app.notna()]
    ten_vung = {w for t in q.vung.dropna().unique() for w in str(t).lower().split()}       # bo ten dia danh khoi mon
    ra = {}
    for v, g in q.groupby("vung_app"):
        cau = g.cau_goc.astype(str)
        co = cau[cau.str.contains(AM_THUC)]
        mon = collections.Counter()
        for c in co:
            for m in SAU_TU.finditer(c):
                x = CAT.sub("", m.group(1).strip().lower()).strip(" ,.;:-")
                x = " ".join(w for w in x.split() if w not in ten_vung)
                if x and x.split()[0] not in BO and len(x) >= 3 and not DAU_BO.search(x):
                    mon[x] += 1
        ra[v] = dict(so_cau=int(len(g)), so_cau_am_thuc=int(len(co)), so_tour=int(g.nhom_tour.nunique()),
                     so_tour_am_thuc=int(g[g.cau_goc.astype(str).str.contains(AM_THUC)].nhom_tour.nunique()),
                     ty_le_am_thuc=round(len(co) / len(g), 4) if len(g) >= SO_CAU_TOI_THIEU else None)
    out = dict(nguon="du_lieu_train/toan_quoc/cau_mo_ta.jsonl (câu mô tả lịch trình tour của các công ty du lịch)",
               cach_tinh=__doc__.split("Chi la")[0].strip(), so_cau_toi_thieu=SO_CAU_TOI_THIEU, vung=ra)
    f = os.path.join(HERE, "ung_dung", "am_thuc_vung.json")
    json.dump(out, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bang = sorted(((v, x["ty_le_am_thuc"], x["so_cau"], []) for v, x in ra.items()),
                  key=lambda z: -(z[1] or -1))
    for v, t, n, ds in bang:
        print(f"{v:16} {('%.1f %%' % (100 * t)) if t is not None else '  –  ':>7} ({n:5} câu)  {', '.join(ds)}")
    print("->", f)


if __name__ == "__main__":
    main()

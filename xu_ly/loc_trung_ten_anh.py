# -*- coding: utf-8 -*-
"""
LOC DIEM TRUNG DO TEN TIENG ANH / KHONG DAU (13/11/2026). Mau 40 diem an chi co Overture (xac_minh_truc_tuyen_mau.csv) cho
thay ~15-20 % la ban trung cua mot diem da co ("Hoan Kiem Lake" ~ "Hồ Hoàn Kiếm"). Quy tac (dat TRUOC khi xem ket qua):
  - chuan hoa: bo dau, 'đ' -> 'd', chu thuong, bo tu chi loai ca hai thu tieng (lake / hồ, temple / đền, pagoda / chùa, ...)
    va tu dia danh hanh chinh cuoi ten;
  - hai diem CUNG VUNG, cach nhau <= 1,5 km, phan loi ten (>= 4 ky tu) TRUNG KHOP hoac giong >= 0,9 (difflib);
  - giu diem co bang chung manh hon (muc xac minh: tay > hinh_hoc > overture_hv > chi_hanh_vi > chi_overture > khong; roi
    so tour; roi ten co dau tieng Viet); diem con lai -> ung vien loai_bo.
Ra: data_vn/toan_quoc/trung_ten_anh.csv (de xem tay truoc khi dua vao THU_CONG cua ra_soat_du_lieu_toan_quoc.py)
CHAY (tu tripbuilder):  python xu_ly/loc_trung_ten_anh.py
"""
import os
import re
import unicodedata
from difflib import SequenceMatcher

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
LOAI = ("lake ho temple den pagoda chua church nha tho museum bao tang market cho beach bai bien tam waterfall thac falls "
        "bridge cau cave hang dong island dao hon mountain nui mount hill doi park cong vien vuon garden tower thap house nha "
        "co old ancient village lang ban street pho duong road square quang truong monument tuong dai memorial tuong niem "
        "citadel thanh palace cung dinh tomb lang mausoleum shrine mieu am assembly hall hoi quan national quoc gia the of "
        "khu du lich di tich lich su area site kdl").split()
HC = re.compile(r"\b(viet nam|vietnam|tp|thanh pho|tinh|huyen|thi xa|city|province)\b")
THU_TU = {"tay": 0, "truc_tuyen": 1, "hinh_hoc": 1, "overture_hv": 2, "chi_hanh_vi": 3, "chi_overture": 4, "khong": 5}


def khong_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d").replace("Đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def loi(s):
    s = HC.sub(" ", re.sub(r"[^a-z0-9 ]", " ", khong_dau(s)))
    return " ".join(w for w in s.split() if w not in LOAI)


def co_dau(s):
    return khong_dau(s) != str(s).lower()


def main():
    d = pd.read_csv(os.path.join(TQ, "xac_minh_toan_bo.csv"), encoding="utf-8-sig").fillna("")
    d = d[d.bi_loai == 0].reset_index(drop=True)
    d["loi"] = d.ten.map(loi)
    rows = []
    for v, g in d.groupby("vung"):
        a = g.to_dict("records")
        for i in range(len(a)):
            for j in range(i + 1, len(a)):
                x, y = a[i], a[j]
                if len(x["loi"]) < 4 or len(y["loi"]) < 4:
                    continue
                k = 6371 * 2 * np.arcsin(np.sqrt(np.sin(np.radians(y["lat"] - x["lat"]) / 2) ** 2 + np.cos(np.radians(
                    x["lat"])) * np.cos(np.radians(y["lat"])) * np.sin(np.radians(y["lon"] - x["lon"]) / 2) ** 2))
                if k > 1.5:
                    continue
                gi = 1.0 if x["loi"] == y["loi"] else SequenceMatcher(None, x["loi"], y["loi"]).ratio()
                if gi < 0.9 or x["ten"] == y["ten"]:
                    continue
                khoa = lambda r: (THU_TU.get(r["muc"], 9), -float(r["so_tour"] or 0), not co_dau(r["ten"]), -int(r["tu_xep"]))
                giu, bo = (x, y) if khoa(x) <= khoa(y) else (y, x)
                rows.append(dict(vung=v, bo=bo["ten"], muc_bo=bo["muc"], tu_xep_bo=bo["tu_xep"], giu=giu["ten"],
                                 muc_giu=giu["muc"], km=round(float(k), 2), giong=round(gi, 2)))
    r = pd.DataFrame(rows).drop_duplicates(["vung", "bo"])
    r.to_csv(os.path.join(TQ, "trung_ten_anh.csv"), index=False, encoding="utf-8-sig")
    print(len(r), "cap trung;", (r.tu_xep_bo == 1).sum(), "diem bo dang tu xep")
    print(r.to_string(max_rows=400))


if __name__ == "__main__":
    main()

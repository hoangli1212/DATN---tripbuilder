# -*- coding: utf-8 -*-
"""LOC TAY ket qua bo_sung_anh_2.py (soat tung tep 07/12/2026) -> dong them vao anh_bo_sung.csv.
Loai DIEM (anh la noi khac cung ten / tranh ve / khu nghi duong): xem LOAI_DIEM. Loai TEP: giay to, hien vat trong bao tang.
Xep: tep co ten = dung ten diem len dau (anh dai dien)."""
import re
import sys
import unicodedata

import pandas as pd

LOAI_DIEM = {
    ("Bạch Đằng Giang", "ha_long"): "tranh ve tran danh 938, khong phai anh dia diem",
    ("Nhà Sàn Bác Hồ", "ha_noi"): "anh nha san Bac Ho o Cao Lanh (Dong Thap)",
    ("Đền Thượng", "ha_noi"): "khong xac dinh duoc den nao",
    ("Đền Bà Chúa", "ha_noi"): "anh den Ba Chua Kho (Bac Ninh), diem o nam Ha Noi",
    ("Núi Ông", "quy_nhon"): "anh nui Ong Binh, deo An Khe",
    ("Chùa Thiền Lâm", "tphcm"): "anh Thien Lam Tu Vung Tau, diem o Quan 8",
    ("Chùa Vân Sơn", "tphcm"): "anh chua Van Son Con Dao, diem o Thu Duc",
    ("Thánh Thất Cao Đài", "tphcm"): "anh thanh that Tan Son Nhi (Tan Phu), diem o Thu Duc",
    ("Vịnh Cam Ranh", "ninh_thuan"): "anh khu nghi duong",
}
TEP_BO = re.compile(r"Bằng công nhận|Vietnam National Museum of Fine Arts", re.I)


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return " ".join(re.findall(r"[a-z0-9]+", "".join(c for c in s if unicodedata.category(c) != "Mn")))


d = pd.read_csv(sys.argv[1], encoding="utf-8-sig")
n0 = len(d)
giu = pd.Series([(t, v) not in LOAI_DIEM for t, v in zip(d.ten, d.vung)], index=d.index)
d = d[giu & ~d.tep.str.contains(TEP_BO)].copy()
d["_dung"] = [bo_dau(re.sub(r"\.\w+$", "", t[5:])) != bo_dau(re.sub(r"\s*\(.*?\)\s*", " ", n)) for t, n in zip(d.tep, d.ten)]
d["_tt"] = range(len(d))
d["_nhom"] = d.groupby(["ten", "vung"], sort=False).ngroup()
d = d.sort_values(["_nhom", "_dung", "_tt"]).drop(columns=["_dung", "_tt", "_nhom"])
d.to_csv(sys.argv[2], index=False, encoding="utf-8-sig")
print(f"{n0} -> {len(d)} anh, {d.groupby(['ten', 'vung']).ngroups} diem")

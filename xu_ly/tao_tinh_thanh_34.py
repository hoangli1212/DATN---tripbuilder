# -*- coding: utf-8 -*-
"""
DANH MUC 34 TINH / THANH SAU SAP NHAP 1/7/2025 (22/11/2026) -> data_vn/toan_quoc/tinh_thanh_34.csv

Nguon: thu vien vietnamadminunits (github.com/tranngocminhhieu/vietnamadminunits, MIT) - CSDL don vi hanh chinh moi
(34 tinh / thanh, 3.321 xa) + cu (63 tinh) kem toa do trung tam, ham doi dia chi cu -> moi (convert_address). Doi chieu:
vietnamese-provinces-database (github.com/thanglequoc/vietnamese-provinces-database, MIT) cung 34 tinh.

Dung trong app: o "Đi từ" / cau "tu Bac Ninh di Da Lat", "xuat phat tu Binh Duong" (TEN CU van hieu) -> tinh moi ->
VUNG DU LICH GAN NHAT cua app (vung_gan, km_vung) de uoc luong chang di + ve (ghi ro "qua <vung>").
Cot: ma, ten (day du), ten_ngan, lat, lon, ten_cu (cac tinh cu da nhap vao, ";"), vung_gan, km_vung, nguon.
CHAY (tu thu muc tripbuilder): .venv\\Scripts\\python.exe xu_ly\\tao_tinh_thanh_34.py   (khong goi mang)
"""
import math
import os
import sqlite3

import pandas as pd
import vietnamadminunits
from vietnamadminunits import convert_address

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(GOC, "data_vn", "toan_quoc", "tinh_thanh_34.csv")
DB = os.path.join(os.path.dirname(vietnamadminunits.__file__), "data", "dataset.db")


def km(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(math.radians, (la1, lo1, la2, lo2))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2
                                          + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def main():
    c = sqlite3.connect(DB)
    moi = pd.read_sql("SELECT DISTINCT provinceCode AS ma, province AS ten, provinceShort AS ten_ngan, provinceLat AS lat, "
                      "provinceLon AS lon FROM admin_units", c)
    cu = pd.read_sql("SELECT DISTINCT province, provinceShort FROM admin_units_legacy", c)
    assert len(moi) == 34, len(moi)
    gop = {}
    for r in cu.itertuples():
        try:
            m = convert_address(str(r.province))
            gop.setdefault(m.short_province, []).append(str(r.provinceShort))
        except Exception as e:                                     # noqa: BLE001
            print("khong doi duoc", r.province, e)
    cp = pd.concat([pd.read_csv(os.path.join(GOC, "ung_dung", f)) for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")
                    if os.path.exists(os.path.join(GOC, "ung_dung", f))]).drop_duplicates("vung")
    cp = cp.dropna(subset=["khach_san_lat", "khach_san_lon"])
    dong = []
    for r in moi.itertuples():
        gan = min(((v, km(r.lat, r.lon, la, lo)) for v, la, lo in zip(cp.vung, cp.khach_san_lat, cp.khach_san_lon)),
                  key=lambda x: x[1])
        ten_cu = sorted(set(gop.get(r.ten_ngan, [])) - {r.ten_ngan})
        dong.append(dict(ma=int(r.ma), ten=r.ten, ten_ngan=r.ten_ngan, lat=round(float(r.lat), 5), lon=round(float(r.lon), 5),
                         ten_cu=";".join(ten_cu), vung_gan=gan[0], km_vung=round(gan[1]),
                         nguon="vietnamadminunits (MIT) – đơn vị hành chính từ 1/7/2025"))
    pd.DataFrame(dong).sort_values("ma").to_csv(RA, index=False, encoding="utf-8")
    print(f"{RA}: {len(dong)} tỉnh/thành; {sum(bool(d['ten_cu']) for d in dong)} tỉnh có tên cũ nhập vào")


if __name__ == "__main__":
    main()

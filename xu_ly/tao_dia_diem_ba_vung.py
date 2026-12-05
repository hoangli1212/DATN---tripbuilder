# -*- coding: utf-8 -*-
"""
DIA DIEM CHO UNG DUNG – 3 VUNG CHINH (Da Nang - Hoi An, Hue) tu du_lieu_train/ba_vung/ba_vung-dia-diem.csv (158 diem)
-> ung_dung/dia_diem_ba_vung.csv (cung cot voi dia_diem_vn.csv de lap_lich_vn.py doc duoc).

  - diem da co trong ung dung cu (cot ten_ung_dung): GIU gio mo cua, ngay nghi, gia ve, thoi gian tham quan, nguon nhap tay;
  - diem moi: gio mo cua / gia ve / thoi gian theo LOAI (muc_tin_cay = "ước lượng theo loại", ghi chu nhac kiem tra);
  - clus = ma dia diem tour (de noi voi mo hinh hanh vi LightGBM); diem khong co trong tour -> rong (chi dung pho bien 0).

CHAY (tu thu muc tripbuilder):  python xu_ly/tao_dia_diem_ba_vung.py
"""

import os
import re

import pandas as pd

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
GOC = os.path.dirname(HERE)
# nhom -> (mo, dong, gia ve uoc luong / nguoi, phut tham quan)
MAC_DINH = {"Di tích lịch sử": ("07:00", "17:30", 50000, 60), "Bảo tàng & nghệ thuật": ("08:00", "17:00", 30000, 60),
            "Đền, chùa & nhà thờ": ("06:00", "18:00", 0, 30), "Chợ & mua sắm": ("06:00", "18:00", 0, 60),
            "Công viên, hồ & cảnh quan": ("05:00", "22:00", 0, 45), "Quảng trường, phố & công trình": ("05:00", "23:00", 0, 30),
            "Thiên nhiên": ("06:00", "18:00", 0, 90), "Vui chơi giải trí": ("08:00", "21:00", 200000, 180)}


def main():
    b = pd.read_csv(os.path.join(GOC, "du_lieu_train", "ba_vung", "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
    cu = pd.concat([pd.read_csv(os.path.join(HERE, f), encoding="utf-8", dtype=str).fillna("")
                    for f in ["dia_diem_vn.csv", "dia_diem_vn_tu_dong.csv"]])
    cu = cu[cu.vung.isin(["da_nang_hoi_an", "hue"])].drop_duplicates("ten").set_index("ten")
    rows, giu = [], 0
    for r in b.itertuples():
        ten_cu = [t.strip() for t in r.ten_ung_dung.split("|") if t.strip() in cu.index]
        if ten_cu:
            c = cu.loc[ten_cu[0]]
            mo, dong, nghi, gia, phut = c.mo, c.dong, c.nghi, c.gia_ve, c.phut
            tin_cay, ghi_chu, nguon = c.muc_tin_cay, c.ghi_chu, c.nguon
            giu += 1
        else:
            mo, dong, gia, phut = MAC_DINH.get(r.nhom, ("07:00", "18:00", 0, 60))
            if re.search(r"chợ đêm|night market", r.ten, re.I):
                mo, dong = "17:00", "23:00"
            nghi = ""
            tin_cay = "ước lượng theo loại"
            ghi_chu = "Giờ mở cửa / giá vé ước lượng theo loại địa điểm — kiểm tra trước khi đi"
            nguon = {"tour": "lịch trình tour", "yfcc_wikidata": "Wikidata + ảnh YFCC", "wikidata_dn": "Wikidata",
                     "them_tay": "thêm tay"}.get(r.nguon, r.nguon.replace("mo_rong:", "tìm thêm: "))
        rows.append(dict(vung=r.vung, ten=r.ten, clus=r.tour_clus, nhom=r.nhom, lat=round(r.latitude, 6),
                         lon=round(r.longitude, 6), phut=phut, mo=mo, dong=dong, nghi=nghi, gia_ve=gia,
                         muc_tin_cay=tin_cay, ghi_chu=ghi_chu, nguon=nguon))
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(HERE, "dia_diem_ba_vung.csv"), index=False, encoding="utf-8")
    print(f"dia_diem_ba_vung.csv: {len(out)} dia diem {out.vung.value_counts().to_dict()} | giu thong tin nhap tay: {giu} | "
          f"uoc luong theo loai: {len(out) - giu} | noi duoc voi mo hinh tour: {int((out.clus != '').sum())}")


if __name__ == "__main__":
    main()

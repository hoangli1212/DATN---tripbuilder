# -*- coding: utf-8 -*-
"""
NOI DIA DIEM APP (ung_dung/dia_diem_ba_vung.csv, 156 diem Da Nang - Hoi An, Hue) VOI MA DIA DIEM BO TOAN QUOC
(data_vn/toan_quoc/dia_diem_day_du.csv, ma_dd) -> de app dung mo hinh hanh vi + nhung cau toan quoc.

Ung vien: diem toan quoc thuoc Da Nang / Hoi An / Hue (ranh gioi vung 2 bo khac nhau: Lang Co, Bach Ma o bo toan quoc
la "Da Nang", o app la "hue"). Khop lan luot (lay diem GAN NHAT thoa dieu kien):
  1. TEN CHINH trung (bo dau), cach <= 3 km
  2. trung mot TEN KHAC (bi danh) cua diem toan quoc, cach <= 3 km (tru KHONG_NOI)
  3. TEN LOI (bo tu chung + ten tinh) trung nhau, cach <= 3 km
  4. ten chinh giong >= 0,9 (SequenceMatcher), cach <= 1 km
KHONG dung luat "ten chua nhau" (khop nham diem con vao diem cha: Thai To Mieu -> Dai Noi, Song Han -> cau song Han).
Moi diem app khop toi da 1 ma; 1 ma co the khop nhieu diem app.
Ra: ung_dung/anh_xa_toan_quoc.csv (chi_so_app, ten, vung, ma_dd, ten_toan_quoc, km, cach_khop) - diem khong khop: ma_dd = -1.
CHAY (tu thu muc tripbuilder):  python xu_ly/noi_toan_quoc.py
"""
import os
import sys
from difflib import SequenceMatcher

import numpy as np
import pandas as pd

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
GOC = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(GOC, d) for d in ("xu_ly", "thu_thap")]
from tao_du_lieu_toan_quoc import bo_dau, ten_loi  # noqa: E402

VUNG_TQ = ("Đà Nẵng", "Hội An", "Huế")
# ra soat tay: bo toan quoc da GOP nham cac diem nay vao diem khac qua ten khac (song != cau; cau Phu Xuan != Dai Noi)
KHONG_NOI = {"Sông Hàn", "Cầu Phú Xuân"}
OUT = os.path.join(HERE, "anh_xa_toan_quoc.csv")


def km(lat, lon, la, lo):
    lat, lon, la, lo = map(np.radians, (lat, lon, la, lo))
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((la - lat) / 2) ** 2 + np.cos(lat) * np.cos(la) * np.sin((lo - lon) / 2) ** 2))


def main():
    app = pd.read_csv(os.path.join(HERE, "dia_diem_ba_vung.csv"), encoding="utf-8", dtype=str).fillna("")
    tq = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_day_du.csv"), encoding="utf-8-sig")
    tq["ten_khac"] = tq.ten_khac.fillna("")
    tq["loi"] = tq.ten.map(ten_loi)
    tq["chinh"] = tq.ten.map(bo_dau)
    tq["bi_danh"] = tq.ten_khac.map(lambda s: {bo_dau(x) for x in str(s).split("|") if x.strip()})
    c = tq[tq.vung.isin(VUNG_TQ)]
    rows = []
    for i, r in app.iterrows():
        kc = km(float(r.lat), float(r.lon), c.latitude.to_numpy(), c.longitude.to_numpy())
        a, loi, ma, cach = bo_dau(r.ten), ten_loi(r.ten), None, ""
        for ten_luat, nguong, dk in (("ten chinh trung", 3, lambda k: c.chinh.iat[k] == a),
                                     ("trung ten khac", 3, lambda k: a in c.bi_danh.iat[k] and r.ten not in KHONG_NOI),
                                     ("ten loi trung", 3, lambda k: bool(loi) and c.loi.iat[k] == loi),
                                     ("ten giong >= 0,9", 1, lambda k: SequenceMatcher(None, a, c.chinh.iat[k]).ratio() >= 0.9)):
            j = [k for k in np.argsort(kc) if kc[k] <= nguong and dk(k)]
            if j:
                ma, cach = c.index[j[0]], f"{ten_luat}, <= {nguong} km"
                break
        if ma is None:
            rows.append(dict(chi_so_app=i, ten=r.ten, vung=r.vung, ma_dd=-1, ten_toan_quoc="", km=np.nan, cach_khop=""))
        else:
            j = c.index.get_loc(ma)
            rows.append(dict(chi_so_app=i, ten=r.ten, vung=r.vung, ma_dd=int(tq.ma_dd.at[ma]), ten_toan_quoc=tq.ten.at[ma],
                             vung_toan_quoc=tq.vung.at[ma], km=round(float(kc[j]), 3), cach_khop=cach))
    R = pd.DataFrame(rows)
    R.to_csv(OUT, index=False, encoding="utf-8-sig")
    co = R[R.ma_dd >= 0]
    print(f"khop {len(co)}/{len(R)} diem app; {co.ma_dd.nunique()} ma toan quoc khac nhau")
    print(co.cach_khop.str.split(",").str[0].value_counts().to_string())
    print("\n-- khop khong trung ten (kiem tra):")
    print(co[co.ten != co.ten_toan_quoc][["ten", "ten_toan_quoc", "km", "cach_khop"]].to_string())
    print("\n-- KHONG khop:")
    print(R[R.ma_dd < 0][["ten", "vung"]].to_string())


if __name__ == "__main__":
    main()

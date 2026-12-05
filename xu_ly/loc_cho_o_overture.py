# -*- coding: utf-8 -*-
"""
LOC CHO O (khach san / homestay / resort...) TU OVERTURE MAPS PLACES cho chuc nang "Goi y cho o" (22/11/2026).
Vao : ../overture_vn/ov_vn_2026-09-23.1.parquet (Overture Places Viet Nam, tai san - xem data_vn/toan_quoc/README.md;
      giay phep CDLA-Permissive-2.0 / ODbL tuy nguon)
Ra  : data_vn/toan_quoc/cho_o_overture.csv  (vung, ten, loai, hang, lat, lon, dia_chi, website, tin_cay, ov_id, km_tam)

Du lieu Overture nhieu nhieu (loai "lodging" co ca phong kham, cong ty nha dat...) -> giu diem:
  - TEN co tu chi cho o (khach san / hotel / homestay / resort / nha nghi / hostel / villa ...) va khong co tu loai tru
    ro rang (phong kham, bat dong san, karaoke...), HOAC
  - loai hotel / resort / inn / bed_and_breakfast voi do tin cay Overture >= 0,85 va ten khong co tu cua hang / quan an.
  - do tin cay >= 0,6; trong <= 25 km tu khu khach san trung tam cua 1 vung app (chi_phi_vn*.csv); bo trung (cung ten
    chuan hoa, cach < 200 m).
HANG (tiet_kiem / tam_trung / cao_cap) DOAN THEO TEN + LOAI - uoc luong, ghi ro tren giao dien (Overture khong co hang
sao hay gia). Khong goi mang.
CHAY (tu thu muc tripbuilder):  .venv\\Scripts\\python.exe xu_ly\\loc_cho_o_overture.py
"""
import os
import re
import unicodedata

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F_VAO = os.path.join(os.path.dirname(GOC), "overture_vn", "ov_vn_2026-09-23.1.parquet")
F_RA = os.path.join(GOC, "data_vn", "toan_quoc", "cho_o_overture.csv")
BAN_KINH_KM = 25.0
TIN_CAY_MIN = 0.6

TU_CHO_O = (r"\b(khach san|hotel|hotels|homestay|home stay|resort|nha nghi|hostel|villa|villas|guest ?house|motel|inn|"
            r"lodge|bungalow|boutique|apartment|apartments|can ho|nha khach|retreat|glamping|camping|backpacker|"
            r"suites?|residence|spa resort|ecolodge|farmstay|nha tro)\b")
LOAI_TRU = (r"\b(bac si|phong kham|nhi khoa|nha khoa|nha dat|bat dong san|karaoke|massage|ve may bay|benh vien|"
            r"ngan hang|atm|cong ty|cty|tnhh|showroom|dai ly|bao hiem|xay dung|noi that|gara|garage|salon|nail|"
            r"truong|school|clinic|dental|real estate|tuyen dung)\b")
CUA_HANG = r"\b(shop|cua hang|quan|cafe|ca phe|coffee|nha hang|restaurant|bar|pub|tour|travel|mart|sieu thi|cho)\b"
CAO_CAP = (r"\b(resort|luxury|grand|palace|premier|intercontinental|marriott|sheraton|hilton|hyatt|novotel|pullman|"
           r"movenpick|vinpearl|melia|sofitel|radisson|crowne|four seasons|six senses|anantara|fusion|azerai|banyan|"
           r"jw|le meridien|regent|park hyatt|amanoi|accor|5 sao|4 sao|five star)\b")
TIET_KIEM = (r"\b(homestay|home stay|hostel|nha nghi|guest ?house|backpacker|dorm|motel|bungalow|camping|nha tro|"
             r"farmstay|glamping)\b")


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).split())


def khoang_cach(la1, lo1, la2, lo2):
    la1, lo1, la2, lo2 = map(np.radians, (la1, lo1, la2, lo2))
    return 2 * 6371 * np.arcsin(np.sqrt(np.sin((la2 - la1) / 2) ** 2
                                        + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2))


def main():
    cp = pd.concat([pd.read_csv(os.path.join(GOC, "ung_dung", f)) for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")
                    if os.path.exists(os.path.join(GOC, "ung_dung", f))]).drop_duplicates("vung")
    cp = cp.dropna(subset=["khach_san_lat", "khach_san_lon"])
    d = pd.read_parquet(F_VAO, columns=["id", "ten", "loai", "phan_cap", "tin_cay", "website", "lat", "lon", "dia_chi"])
    loai = d.loai.fillna("")
    cho_o = loai.str.contains(r"hotel|resort|lodging|inn$|bed_and_breakfast|hostel|motel|guest_house|campground",
                              regex=True) | d.phan_cap.fillna("").str.contains("lodging")
    d = d[cho_o & (d.tin_cay.fillna(0) >= TIN_CAY_MIN)].copy()
    d["chu"] = d.ten.map(bo_dau)
    co_tu = d.chu.str.contains(TU_CHO_O, regex=True)
    tru = d.chu.str.contains(LOAI_TRU, regex=True)
    cua_hang = d.chu.str.contains(CUA_HANG, regex=True)
    loai_chac = d.loai.isin(["hotel", "resort", "inn", "bed_and_breakfast"]) & (d.tin_cay >= 0.85)
    d = d[(co_tu & ~tru) | (loai_chac & ~tru & ~cua_hang)].copy()
    print("sau loc ten / loai:", len(d))
    # gan vung gan nhat (khu khach san trung tam) trong BAN_KINH_KM
    km = khoang_cach(d.lat.to_numpy()[:, None], d.lon.to_numpy()[:, None],
                     cp.khach_san_lat.to_numpy()[None, :], cp.khach_san_lon.to_numpy()[None, :])
    j = km.argmin(axis=1)
    d["vung"] = cp.vung.to_numpy()[j]
    d["km_tam"] = km[np.arange(len(d)), j].round(2)
    d = d[d.km_tam <= BAN_KINH_KM].copy()

    def hang(r):
        # tu cho o binh dan (guest house, homestay...) uu tien hon ten thuong hieu ("Four Seasons Guest House")
        if r.loai in ("bed_and_breakfast", "campground") or (re.search(TIET_KIEM, r.chu) and "resort" not in r.chu):
            return "tiet_kiem"
        if r.loai == "resort" or re.search(CAO_CAP, r.chu):
            return "cao_cap"
        return "tam_trung"
    d["hang"] = [hang(r) for r in d.itertuples()]
    # bo trung: cung ten chuan hoa trong ~200 m (giu ban tin cay cao nhat)
    d = d.sort_values("tin_cay", ascending=False)
    d["o"] = (d.lat * 500).round().astype(int).astype(str) + "_" + (d.lon * 500).round().astype(int).astype(str)
    d = d.drop_duplicates(["chu", "o"])
    ra = d.rename(columns={"id": "ov_id"})[["vung", "ten", "loai", "hang", "lat", "lon", "dia_chi", "website", "tin_cay",
                                             "ov_id", "km_tam"]]
    ra = ra.sort_values(["vung", "km_tam"])
    ra.to_csv(F_RA, index=False, encoding="utf-8")
    print("ghi", F_RA, len(ra), "cho o |", ra.vung.nunique(), "vung")
    print(ra.groupby("vung").size().describe().round(1).to_string())
    print(ra.hang.value_counts().to_string())


if __name__ == "__main__":
    main()

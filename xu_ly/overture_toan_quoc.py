# -*- coding: utf-8 -*-
"""
BO SUNG THUOC TINH TU OVERTURE MAPS PLACES (da tai: ../overture_vn, CDLA-Permissive-2.0 / ODbL tuy nguon goc) cho
dia diem cua bo du lieu toan quoc - chay tren may, khong goi mang.

1. GHEP dia diem voi Overture (ban du lich ov_vn_du_lich.parquet, 57 nghin muc): cach <= 300 m (1 km cho thien nhien /
   cong vien) VA ten giong >= 0,85 (hoac chua nhau, >= 60% do dai) -> loai Overture, dia chi, website, do tin cay,
   so nguon xac nhan.
2. NGU CANH XUNG QUANH (ban day du 1,57 trieu muc, chi muc tin cay >= 0,5): so nha hang / quan an, quan ca phe,
   khach san / cho o, diem tham quan khac trong ban kinh 500 m va 1 km -> dac trung cho mo hinh goi y (diem gan
   nhieu dich vu an uong, luu tru...).
Ra: data_vn/toan_quoc/dia_diem_overture.csv (ma_dd, ten, vung + cot tren)
CHAY (tu thu muc tripbuilder):  python xu_ly/overture_toan_quoc.py
"""
import difflib
import os
import sys

import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
OV = os.path.join(HERE, "..", "overture_vn")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tao_du_lieu_toan_quoc import NHOM_RONG, bo_dau  # noqa: E402

R_DAT = 6371.0
NHOM_DV = {
    "an_uong": r"restaurant|food|eatery|noodle|pho_|bistro|diner|seafood|barbecue|hot_pot|bakery|street_food",
    "ca_phe": r"cafe|coffee|tea_room|bubble_tea|juice",
    "luu_tru": r"hotel|hostel|resort|guest_house|homestay|motel|accommodation|lodging|bed_and_breakfast",
    "tham_quan": r"museum|historic|landmark|monument|temple|pagoda|church|park|beach|attraction|tourist|viewpoint|"
                 r"cultural|art_gallery|zoo|aquarium|waterfall|cave|island|lake|mountain",
}


def giong(a, b):
    b = bo_dau(b)
    ngan, dai = sorted((a, b), key=len)
    chua = 1.0 if len(ngan) >= 4 and ngan in dai and len(ngan) >= 0.6 * len(dai) else 0.0
    return max(difflib.SequenceMatcher(None, a, b).ratio(), chua)


def main():
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
    X = np.radians(dd[["latitude", "longitude"]].to_numpy())
    # ---------- 1. ghep voi Overture du lich
    ov = pd.read_parquet(os.path.join(OV, "ov_vn_du_lich.parquet")).dropna(subset=["lat", "lon"]).reset_index(drop=True)
    cay = BallTree(np.radians(ov[["lat", "lon"]].to_numpy()), metric="haversine")
    gh = np.where(dd.nhom.isin(NHOM_RONG), 1.0, 0.3)
    ds, _ = None, None
    idx = cay.query_radius(X, r=gh / R_DAT)
    ghep = []
    for i, r in enumerate(dd.itertuples()):
        ten = [bo_dau(r.ten)] + [bo_dau(x) for x in str(r.ten_khac).split("|") if len(x.strip()) >= 4]
        best = None
        for j in idx[i]:
            o = ov.iloc[j]
            tn = [x for x in (o.ten, o.ten_vi, o.ten_en) if isinstance(x, str) and x]
            if not tn:
                continue
            s = max(giong(a, b) for a in ten for b in tn)
            if s >= 0.85 and (best is None or s > best[0] or (s == best[0] and o.tin_cay > best[1].tin_cay)):
                best = (s, o)
        if best:
            s, o = best
            ghep.append(dict(ma_dd=r.ma_dd, ov_id=o.id, ov_ten=o.ten, ov_loai=o.loai, ov_phan_cap=o.phan_cap,
                             ov_tin_cay=round(float(o.tin_cay), 3), ov_so_nguon=int(o.so_nguon or 0),
                             ov_dia_chi=o.dia_chi if isinstance(o.dia_chi, str) else "",
                             ov_website=o.website if isinstance(o.website, str) else "", ov_giong_ten=round(s, 2)))
    g = pd.DataFrame(ghep)
    print(f"  ghep Overture du lich: {len(g)}/{len(dd)} dia diem", flush=True)
    # ---------- 2. ngu canh xung quanh
    full = pd.read_parquet(os.path.join(OV, "ov_vn_2026-09-23.1.parquet"), columns=["lat", "lon", "loai", "tin_cay"])
    full = full.dropna(subset=["lat", "lon", "loai"])
    full = full[full.tin_cay >= 0.5]
    out = dd[["ma_dd", "ten", "vung"]].copy()
    for nhom, mau in NHOM_DV.items():
        x = full[full.loai.str.contains(mau, regex=True)]
        cay = BallTree(np.radians(x[["lat", "lon"]].to_numpy()), metric="haversine")
        for r_m in (500, 1000):
            out[f"so_{nhom}_{r_m}m"] = cay.query_radius(X, r=r_m / 1000 / R_DAT, count_only=True)
        print(f"  {nhom}: {len(x):,} muc Overture", flush=True)
    out = out.merge(g, on="ma_dd", how="left")
    out.to_csv(os.path.join(TQ, "dia_diem_overture.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: {len(out)} dong; trung vi so quan an trong 500 m = {int(out.so_an_uong_500m.median())}, "
          f"luu tru trong 1 km = {int(out.so_luu_tru_1000m.median())}")


if __name__ == "__main__":
    main()

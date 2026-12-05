# -*- coding: utf-8 -*-
"""
Bo sung DIA DIEM DUA TREN DU LIEU ("diem nong") cho Viet Nam: danh sach Wikidata thieu nhieu khu du khach hay toi
(vd Pho co Ha Noi, ven Ho Tay, Cho Lon), nen chi 34-41% anh nam trong 100 m quanh 1 dia diem.

Cach lam (giong cac nghien cuu xac dinh dia danh tu anh Flickr):
  1. Lay anh hop le (2004-2014, accuracy >= 13) cach moi dia diem Wikidata > 100 m.
  2. Chia luoi o 0.001 do (~110 m); giu o co >= 8 NGUOI KHAC NHAU chup (loai nha rieng / noi lam cua 1 nguoi).
  3. Moi o la 1 dia diem (khong gop o lien ke); toa do = trung binh anh; ten = "Khu vuc gan <dia diem Wikidata
     gan nhat>"; nhom = "Khu phố & điểm chụp ảnh"; thoi gian tham quan mac dinh 20 phut.
Chi dung anh, KHONG dung thong tin hanh trinh / tap test -> khong ro ri (diem nong dung chung cho moi cach chia).

Ket qua: data_vn/<tp>/<tp>-dia-diem-mo-rong.csv (= danh sach Wikidata + diem nong)

CHAY (tu thu muc tripbuilder):
    python xu_ly/vn_diem_nong.py ha_noi tp_hcm
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import glob
import os
import sys
import numpy as np
import pandas as pd

from yfcc_hanh_trinh import km_ma_tran

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
O_DO, NGUOI_MIN = 0.001, 8


def main():
    anh = pd.concat([pd.read_csv(f, dtype={"uid": str})
                     for f in sorted(glob.glob(os.path.join(HERE, "..", "yfcc_vn", "anh_[0-9]*.csv")) + glob.glob(os.path.join(HERE, "..", "yfcc_vn2", "anh_[0-9]*.csv")))]).drop_duplicates(["photoid", "thanh_pho"])
    anh["t"] = pd.to_datetime(anh["datetaken"].str[:19], errors="coerce")
    for city in sys.argv[1:]:
        a = anh[(anh["thanh_pho"] == city) & anh["t"].notna()]
        a = a[(a["t"].dt.year >= 2004) & (a["t"].dt.year <= 2014) & (a["accuracy"].fillna(0) >= 13)].copy()
        dd = pd.read_csv(os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem.csv"), encoding="utf-8-sig")
        D = km_ma_tran(a["lat"].to_numpy(), a["lon"].to_numpy(), dd["latitude"].to_numpy(), dd["longitude"].to_numpy()) * 1000
        x = a[D.min(1) > 100].copy()
        x["i"], x["j"] = (x["lat"] / O_DO).round().astype(int), (x["lon"] / O_DO).round().astype(int)
        u = x.groupby(["i", "j"])["uid"].nunique()
        nong = set(u[u >= NGUOI_MIN].index)
        # moi o ~110 m la 1 dia diem (khong gop o lien ke: gop tao vung qua lon, vd ca Pho co thanh 1 diem)
        nhom = {o: k for k, o in enumerate(sorted(nong))}
        x = x[[(i, j) in nhom for i, j in zip(x["i"], x["j"])]].copy()
        x["k"] = [nhom[(i, j)] for i, j in zip(x["i"], x["j"])]
        g = x.groupby("k").agg(latitude=("lat", "mean"), longitude=("lon", "mean"), anh=("photoid", "size"),
                               nguoi=("uid", "nunique")).reset_index()
        Dg = km_ma_tran(g["latitude"].to_numpy(), g["longitude"].to_numpy(), dd["latitude"].to_numpy(),
                        dd["longitude"].to_numpy()) * 1000
        jn = Dg.argmin(1)
        moi = pd.DataFrame({
            "clus": np.arange(dd["clus"].max() + 1, dd["clus"].max() + 1 + len(g)),
            "wikidata": "", "ten": [f"Khu vực gần {dd['ten'].iloc[q]} (~{Dg[r, q]:.0f} m)" for r, q in enumerate(jn)],
            "ten_en": "", "nhom": "Khu phố & điểm chụp ảnh", "latitude": g["latitude"], "longitude": g["longitude"],
            "time": 20 * 60, "nguon": f"điểm nóng ảnh (>= {NGUOI_MIN} người)", "so_nguoi_chup": g["nguoi"]})
        dd["nguon"] = "Wikidata"
        out = pd.concat([dd, moi], ignore_index=True)
        out.to_csv(os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem-mo-rong.csv"), index=False, encoding="utf-8-sig")
        print(f"{city}: {len(nong)} o nong -> {len(g)} dia diem moi ({int(g['anh'].sum())} anh) | tong {len(out)} dia diem")
        for r in moi.sort_values("so_nguoi_chup", ascending=False).head(6).itertuples():
            print(f"   {r.ten} - {r.so_nguoi_chup} nguoi")


if __name__ == "__main__":
    main()

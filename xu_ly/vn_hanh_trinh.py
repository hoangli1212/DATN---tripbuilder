# -*- coding: utf-8 -*-
"""
Dung HANH TRINH DU LICH VIET NAM tu anh YFCC100M (yfcc_quet.py --vung vn) va danh sach dia diem Wikidata
(vn_dia_diem.py, vn_them_dia_diem.py), theo cung quy tac voi TripBuilder / yfcc_hanh_trinh.py:

  1. Anh hop le: nam 2004-2014, do chinh xac vi tri accuracy >= 13 (cap duong pho tro len).
  2. Gan anh vao dia diem GAN NHAT trong ban kinh 100 m (250 m cho nhom "Cong vien, ho & canh quan", vi Wikidata
     chi luu 1 diem tam cho ho / cong vien rong). Anh xa hon -> bo qua.
  3. Theo tung nguoi: sap theo gio chup, tach chuyen khi 2 anh lien tiep cach nhau > 8 gio; anh lien tiep cung dia
     diem gop thanh 1 luot ghe (so anh, gio anh dau, gio anh cuoi). Giu ca chuyen 1 diem (dung cho thong ke).
  4. Gio = gio chup ghi tren anh (gio dia phuong, khong doi mui gio).

Ket qua: data_vn/<tp>/<tp>-luot-ghe.csv (trail_id, user_id, clus, so_anh, t_dau, t_cuoi)

CHAY (tu thu muc tripbuilder):
    python xu_ly/vn_hanh_trinh.py ha_noi tp_hcm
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
BAN_KINH_M = {"Công viên, hồ & cảnh quan": 250}
BAN_KINH_MAC_DINH, TACH_GIO = 100, 8


def main():
    anh = pd.concat([pd.read_csv(f, dtype={"uid": str})
                     for f in sorted(glob.glob(os.path.join(HERE, "..", "yfcc_vn", "anh_[0-9]*.csv")) + glob.glob(os.path.join(HERE, "..", "yfcc_vn2", "anh_[0-9]*.csv")))],
                    ignore_index=True).drop_duplicates(["photoid", "thanh_pho"])
    anh["t"] = pd.to_datetime(anh["datetaken"].str[:19], errors="coerce")
    for city in sys.argv[1:]:
        a = anh[(anh["thanh_pho"] == city) & anh["t"].notna()].copy()
        n0 = len(a)
        a = a[(a["t"].dt.year >= 2004) & (a["t"].dt.year <= 2014) & (a["accuracy"].fillna(0) >= 13)]
        f_mr = os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem-mo-rong.csv")      # Wikidata + diem nong
        dd = pd.read_csv(f_mr if os.path.exists(f_mr) else os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem.csv"),
                         encoding="utf-8-sig")
        D = km_ma_tran(a["lat"].to_numpy(), a["lon"].to_numpy(), dd["latitude"].to_numpy(), dd["longitude"].to_numpy()) * 1000
        ban_kinh = dd["nhom"].map(BAN_KINH_M).fillna(BAN_KINH_MAC_DINH).to_numpy()
        D = np.where(D <= ban_kinh[None, :], D, np.inf)            # chi xet dia diem trong ban kinh cua no
        j = D.argmin(1)
        ok = np.isfinite(D[np.arange(len(a)), j])
        a = a[ok].copy()
        a["clus"] = dd["clus"].to_numpy()[j[ok]]
        a = a.sort_values(["uid", "t", "photoid"])
        moi_chuyen = (a["uid"] != a["uid"].shift()) | ((a["t"] - a["t"].shift()).dt.total_seconds() > TACH_GIO * 3600)
        a["chuyen"] = moi_chuyen.cumsum()
        a["luot"] = (moi_chuyen | (a["clus"] != a["clus"].shift())).cumsum()
        luot = a.groupby("luot").agg(trail_id=("chuyen", "first"), user_id=("uid", "first"), clus=("clus", "first"),
                                     so_anh=("photoid", "size"), t_dau=("t", "min"), t_cuoi=("t", "max")).reset_index(drop=True)
        luot.to_csv(os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-luot-ghe.csv"), index=False, encoding="utf-8-sig")
        L = luot.groupby("trail_id").size()
        m = L >= 2
        nguoi2 = luot[luot["trail_id"].isin(L[m].index)]["user_id"].nunique()
        dung = dd.set_index("clus")["ten"]
        top = luot["clus"].value_counts().head(8)
        print(f"== {city}: {n0} anh -> hop le {(a.shape[0])} anh gan dia diem | {len(L)} chuyen ({m.sum()} chuyen >= 2 diem, "
              f"{nguoi2} nguoi; TB {L[m].mean():.1f} diem/chuyen, dai nhat {L.max()}) | {luot['clus'].nunique()}/{len(dd)} "
              f"dia diem co luot ghe | mau 'diem truoc -> diem sau': {int((L[m] - 1).sum())}")
        print("   dia diem dong nhat:", ", ".join(f"{dung[c]} ({n})" for c, n in top.items()))
        nam = luot.groupby("trail_id")["t_dau"].min().dt.year
        print("   chuyen >= 2 diem theo nam:", nam[nam.index.isin(L[m].index)].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()

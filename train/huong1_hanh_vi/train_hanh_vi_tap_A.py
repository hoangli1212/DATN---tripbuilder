# -*- coding: utf-8 -*-
"""
MO HINH HANH VI CHI HOC TREN MOT PHAN DU LIEU - de danh gia bo lap lich KHONG ro ri (chia A / B / C theo nhom tour trong
models/cung_ngay.npz, train/huong1_hanh_vi/hoc_cung_ngay.py):
  --tap A : bo ngay tour B va C -> models/lgbm_hanh_vi_tap_A.txt  (chon tham so, do tren B)
  --tap AB: bo ngay tour C      -> models/lgbm_hanh_vi_tap_AB.txt (bao cao 1 lan tren C)
Train DUNG cach cua ban ung dung (train_hanh_vi_ba_vung.luu_cho_app: dac trung out-of-fold, cung so cay); YFCC giu nguyen
(khong nam trong tap danh gia).

CHAY (tu thu muc tripbuilder):  ..\\massive_steps\\.venv\\Scripts\\python.exe train\\huong1_hanh_vi\\train_hanh_vi_tap_A.py --tap A
"""
import argparse
import os

import numpy as np

import train_hanh_vi_ba_vung as T

HERE = T.HERE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", default="A", choices=["A", "AB"])
    tap = ap.parse_args().tap
    so_cay = int(np.load(T.THONG_KE_APP)["so_cay"])               # cung so cay voi ban ung dung
    z = np.load(os.path.join(HERE, "models", "cung_ngay.npz"))
    bo = set(z["tour_C"].tolist()) | (set(z["tour_B"].tolist()) if tap == "A" else set())
    dd, lg, COS, ta = T.nap(T.B)
    T.NGOAI.update(T.thong_ke_ngoai(ta, len(dd)))
    ds = [c for c in T.hanh_trinh(lg) if c["id"] not in bo]
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    T.MODEL_APP = os.path.join(HERE, "models", f"lgbm_hanh_vi_tap_{tap}.txt")
    T.THONG_KE_APP = os.path.join(HERE, "models", f"hanh_vi_tap_{tap}_thong_ke.npz")
    T.luu_cho_app(dd, ds, COS, KC, dd.nhom.to_numpy(), dd.vung.to_numpy(), so_cay)
    print(f"tap {tap}: {len(ds)} chuyen (bo {len(bo)} ngay tour), {so_cay} cay")


if __name__ == "__main__":
    main()

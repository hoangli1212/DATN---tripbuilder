import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
THONG KE KET QUA danh_gia_thuc_te.py: trung binh + KHOANG TIN CAY 95% (bootstrap theo YEU CAU, 2000 lan) cho moi cau
hinh, va CHENH LECH GHEP CAP so voi cau hinh goc (cung yeu cau: tuyen, so ngay, so thich, thang) kem khoang tin cay -
chenh lech co y nghia khi khoang tin cay khong chua 0.

CHAY:  python thong_ke_danh_gia.py <goc.csv> [cau_hinh_khac.csv ...] [--ra bang.md]
"""
import argparse
import os

import numpy as np
import pandas as pd

CHI_SO = [("giong_tour", "Giống tour (Jaccard)", 3), ("phu_phai_di", "Phủ điểm phải đi", 3),
          ("dung_buoi_toi", "Điểm tối đúng giờ", 3), ("diem_ngay", "Điểm / ngày", 2),
          ("km_giua_diem", "Km giữa điểm / ngày", 1), ("ngay_it_diem", "Tỷ lệ ngày ≤ 1 điểm", 3),
          ("ty_le_chi", "Chi / ngân sách", 3)]
KHOA = ["tuyen", "so_ngay", "so_thich", "thang"]


def bootstrap(x, n=2000, seed=0):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if not len(x):
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    m = rng.choice(x, size=(n, len(x)), replace=True).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tep", nargs="+")
    ap.add_argument("--ra", default=None)
    a = ap.parse_args()
    ds = [pd.read_csv(f, encoding="utf-8-sig") for f in a.tep]
    goc = ds[0]
    ten = [d["cau_hinh"].iat[0] if "cau_hinh" in d and len(d) else os.path.basename(f) for d, f in zip(ds, a.tep)]
    dong = [f"| Cấu hình | n | " + " | ".join(t for _, t, _ in CHI_SO) + " |", "|" + "---|" * (len(CHI_SO) + 2)]
    for d, t in zip(ds, ten):
        o = []
        for c, _, k in CHI_SO:
            m, lo, hi = bootstrap(d[c]) if c in d else (np.nan,) * 3
            o.append(f"{m:.{k}f} [{lo:.{k}f}; {hi:.{k}f}]" if np.isfinite(m) else "–")
        dong.append(f"| {t} | {len(d)} | " + " | ".join(o) + " |")
    dong += ["", f"Chênh lệch GHÉP CẶP so với **{ten[0]}** (cấu hình − gốc; * = khoảng tin cậy 95% không chứa 0):", "",
             "| Cấu hình | " + " | ".join(t for _, t, _ in CHI_SO) + " |", "|" + "---|" * (len(CHI_SO) + 1)]
    for d, t in zip(ds[1:], ten[1:]):
        g = goc.merge(d, on=KHOA, suffixes=("_g", "_c"))
        o = []
        for c, _, k in CHI_SO:
            if f"{c}_g" not in g:
                o.append("–")
                continue
            m, lo, hi = bootstrap(g[f"{c}_c"] - g[f"{c}_g"])
            sao = "*" if np.isfinite(lo) and (lo > 0 or hi < 0) else ""
            o.append(f"{m:+.{k}f}{sao} [{lo:+.{k}f}; {hi:+.{k}f}]" if np.isfinite(m) else "–")
        dong.append(f"| {t} (n = {len(g)}) | " + " | ".join(o) + " |")
    bang = "\n".join(dong)
    print(bang)
    if a.ra:
        open(a.ra, "w", encoding="utf-8").write(bang + "\n")


if __name__ == "__main__":
    main()

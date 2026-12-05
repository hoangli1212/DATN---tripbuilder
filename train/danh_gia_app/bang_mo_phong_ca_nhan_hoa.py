import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""Bang ket qua mo phong ca nhan hoa tren TEST (results/mo_phong_test_*.csv) + bootstrap ghep cap theo nguoi."""
import os

import numpy as np
import pandas as pd

R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results")
CACH = [("chi_tranh", "Chỉ tránh điểm bị chê (app cũ)"), ("nhom", "Hồ sơ nhóm"), ("nhung", "Hồ sơ nhúng"),
        ("ca_hai", "Hồ sơ nhúng + nhóm (chọn)")]
CS = [("pct_tb", "Mức hợp gu TB (phân vị)"), ("hop_gu", "Tỷ lệ điểm hợp gu"), ("trai_gu", "Tỷ lệ điểm trái gu"),
      ("pct_moi", "Hợp gu – điểm MỚI"), ("hop_gu_moi", "Hợp gu – điểm mới (≥ 0,7)"),
      ("trai_gu_moi", "Trái gu – điểm mới (≤ 0,3)")]


def theo_nguoi(c):
    d = pd.read_csv(os.path.join(R, f"mo_phong_test_{c}.csv"))
    return d[d.vong > 0].groupby("nguoi")[[k for k, _ in CS]].mean()


def ci(x, rng, B=5000):
    x = np.asarray(x)[~np.isnan(x)]
    m = rng.choice(x, (B, len(x))).mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    rng = np.random.default_rng(0)
    goc = theo_nguoi("chi_tranh")
    dong = []
    for c, ten in CACH:
        d = theo_nguoi(c)
        o = [ten]
        for k, _ in CS:
            m, a, b = ci(d[k], rng)
            s = f"{m:.3f} [{a:.3f}; {b:.3f}]"
            if c != "chi_tranh":
                dm, da, db = ci((d[k] - goc[k]).values, rng)
                s += f" ({dm:+.3f}{'*' if da > 0 or db < 0 else ''})"
            o.append(s)
        dong.append("| " + " | ".join(o) + " |")
    n = len(goc)
    md = ["# Gợi ý theo hành vi trong app – đánh giá bằng người dùng mô phỏng", "",
          "Script: `train/danh_gia_app/mo_phong_ca_nhan_hoa.py`, bảng: `train/danh_gia_app/bang_mo_phong_ca_nhan_hoa.py`. Tham số γ = 3, "
          "δ = 1, trần hệ số = 5 chọn trên 20 người mô phỏng DEV (seed 1–20; lưới γ 1–3 × δ 1–2 × trần 3, 5); bảng dưới "
          f"là {n} người TEST khác (seed 101–140). Nhúng PhoBERT trừ trung bình THEO VÙNG. Trong ngoặc: chênh lệch ghép "
          "cặp so với 'Chỉ tránh điểm bị chê' (* = khoảng tin cậy 95% bootstrap không chứa 0). KẾT QUẢ MÔ PHỎNG, chưa "
          "phải người dùng thật.", "",
          f"| Cách gợi ý ({n} người mô phỏng, vòng 1–2) | " + " | ".join(t for _, t in CS) + " |",
          "|" + "---|" * (len(CS) + 1)] + dong
    open(os.path.join(R, "mo_phong_ca_nhan_hoa.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

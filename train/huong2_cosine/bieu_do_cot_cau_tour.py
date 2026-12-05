# -*- coding: utf-8 -*-
"""
BIEU DO COT (cho bao cao): CHI cau mo ta tour - MRR test (3.634 cau, 33 vung) cua mo hinh dang dung va 6 mo hinh
tinh chinh vong 3 (moi mo hinh + TF-IDF). Doc results/cosine_vong3_tong_hop.csv. Chay bang .venv.
Ra: bao_cao/hinh_so_sanh/h2_vong3_cot_cau_tour.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = pd.read_csv(os.path.join(HERE, "results", "cosine_vong3_tong_hop.csv"), encoding="utf-8-sig").set_index("ma")
# MRR cau tour CHINH XAC (csv tong chi luu 4 chu so -> 0,7275 lam tron sai thanh 0,728): bao_cao_cau_tour.py
R["tour"] = pd.read_csv(os.path.join(HERE, "results", "vong3_cau_tour.csv"), encoding="utf-8-sig").set_index("ma")["MRR"].reindex(R.index).fillna(R["tour"])
moc = json.load(open(os.path.join(HERE, "results", "cosine_vong3_tong_hop_moc.json")))["tour"]
MH = [("A", "PhoBERT 3 vùng\n(bản cũ)"), ("A-tq", "PhoBERT 3 vùng\n+ toàn quốc"), ("e5-tq", "multilingual-e5\n(đang dùng)"),
      ("bkai-tq", "PhoBERT bkai"), ("halong-tq", "Halong"), ("gte-tq", "gte-multilingual"), ("dvt-tq", "dangvantuan")]
MH = [MH[0]] + sorted(MH[1:], key=lambda m: -R.at[m[0], "tour"])          # ban cu (moc) dau, con lai giam dan
DANG_DUNG = "e5-tq"                                                     # app dung tu 17/11/2026
XANH, CAM, CHU, PHU = "#2a78d6", "#eb6834", "#1f2937", "#6b7280"
so = lambda x: f"{x:.3f}".replace(".", ",")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.edgecolor": "#9ca3af",
                     "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(10, 5.4))
x = np.arange(len(MH))
v = [R.at[m, "tour"] for m, _ in MH]
ax.bar(x, v, width=0.62, color=["#9ca3af"] + [CAM if m == DANG_DUNG else XANH for m, _ in MH[1:]], edgecolor="white", linewidth=1.5, zorder=2)
for xi, (m, _), vi in zip(x, MH, v):
    co = m != "A" and R.at[m, "d_tour_lo"] > 0
    ax.text(xi, vi + 0.012, so(vi) + (" *" if co else ""), ha="center", va="bottom", fontsize=10,
            color=CHU, fontweight="bold")
ax.axhline(moc, color=PHU, lw=1, ls=(0, (4, 3)), zorder=3)
ax.text(len(MH) - 0.45, moc, f"chỉ TF-IDF {so(moc)}", ha="right", va="center", fontsize=9, color=PHU, zorder=4, bbox=dict(boxstyle="square,pad=0.25", fc="white", ec="none"))
ax.set_ylim(0, 0.85)
ax.set_xlim(-0.6, len(MH) - 0.4)
ax.set_xticks(x, [t for _, t in MH])
ax.get_xticklabels()[[m for m, _ in MH].index(DANG_DUNG)].set_fontweight("bold")
ax.tick_params(axis="x", length=0)
ax.yaxis.set_major_formatter(lambda y, p: f"{y:.1f}".replace(".", ","))
ax.set_ylabel("MRR (cao hơn = tốt hơn)", color=PHU)
ax.grid(axis="y", color="#eceef1", lw=0.8, zorder=0)
fig.suptitle("Câu mô tả tour: MRR của các mô hình nhúng câu", x=0.012, ha="left", fontsize=13.5,
             fontweight="bold", color=CHU)
fig.text(0.012, 0.9, "3.634 câu test, 33 vùng; xám = PhoBERT 3 vùng (bản cũ), cam = e5 đang dùng, xanh = tinh chỉnh toàn quốc khác; "
         "mọi mô hình kết hợp TF-IDF", fontsize=9.4, color=PHU)
fig.text(0.012, 0.015, "* khác bản PhoBERT 3 vùng cũ có ý nghĩa (KTC 95 % bootstrap ghép cặp 2.000 lần). "
         "Vòng 3 – chưa đo sạch; câu tổng hợp do Claude viết, không phải người thật.", fontsize=8.2, color=PHU)
fig.tight_layout(rect=(0, 0.035, 1, 0.9))
ra = os.path.join(HERE, "bao_cao", "hinh_so_sanh", "h2_vong3_cot_cau_tour.png")
fig.savefig(ra, dpi=220, facecolor="white")
print("ghi", ra)

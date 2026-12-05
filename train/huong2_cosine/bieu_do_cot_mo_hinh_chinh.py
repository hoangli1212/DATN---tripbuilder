# -*- coding: utf-8 -*-
"""
BIEU DO COT (cho bao cao): so sanh mo hinh chinh dang dung voi 6 mo hinh da tinh chinh o vong 3,
3 thuoc do (moi mo hinh + TF-IDF): nDCG@5 cau nguoi that, nDCG@5 cau tong hop, MRR cau tour.
Doc results/cosine_vong3_tong_hop.csv. Chay bang .venv (matplotlib).
Ra: bao_cao/hinh_so_sanh/h2_vong3_cot_mo_hinh_chinh.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = pd.read_csv(os.path.join(HERE, "results", "cosine_vong3_tong_hop.csv"), encoding="utf-8-sig").set_index("ma")
# MRR cau tour CHINH XAC (csv tong chi luu 4 chu so -> 0,7275 lam tron sai thanh 0,728): bao_cao_cau_tour.py
R["tour"] = pd.read_csv(os.path.join(HERE, "results", "vong3_cau_tour.csv"), encoding="utf-8-sig").set_index("ma")["MRR"].reindex(R.index).fillna(R["tour"])
moc = json.load(open(os.path.join(HERE, "results", "cosine_vong3_tong_hop_moc.json")))
# 17/11/2026: app dung e5-tq -> e5 dung dau (to nen), PhoBERT 3 vung = ban cu (moc so sanh)
MH = [("e5-tq", "multilingual-e5\n(đang dùng)"), ("A", "PhoBERT\nbản đầu"), ("A-tq", "PhoBERT bản đầu\n+ toàn quốc"),
      ("bkai-tq", "PhoBERT bkai"), ("halong-tq", "Halong"), ("gte-tq", "gte-multilingual"), ("dvt-tq", "dangvantuan")]
DO = [("user", "Câu người thật – nDCG@5 (80 câu)", "#2a78d6"),
      ("tong", "Câu tổng hợp – nDCG@5 (103 câu, 30 vùng)", "#eb6834"),
      ("tour", "Câu mô tả tour – MRR (3.634 câu, 33 vùng)", "#1baf7a")]
CHU, PHU = "#1f2937", "#6b7280"
so = lambda x: f"{x:.3f}".replace(".", ",")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.edgecolor": "#9ca3af",
                     "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(11.5, 5.8))
x = np.arange(len(MH))
w = 0.26
for j, (k, ten, mau) in enumerate(DO):
    v = [R.at[m, k] for m, _ in MH]
    xs = x + (j - 1) * w
    ax.bar(xs, v, width=w, color=mau, edgecolor="white", linewidth=1.5, label=ten, zorder=2)
    for xi, vi, (m, _) in zip(xs, v, MH):
        ax.text(xi, vi + 0.008, so(vi), ha="center", va="bottom", rotation=90, fontsize=8.6,
                color=CHU, fontweight="bold" if m == "e5-tq" else "normal")
ax.axvspan(-0.5, 0.5, color="#fdf0ea", zorder=0)                       # danh dau mo hinh dang dung
ax.set_xlim(-0.5, len(MH) - 0.5)
ax.set_ylim(0, 1.0)
ax.set_xticks(x, [t for _, t in MH])
for lb in ax.get_xticklabels()[:1]:
    lb.set_fontweight("bold")
ax.tick_params(axis="x", length=0)
ax.yaxis.set_major_formatter(lambda v, p: f"{v:.1f}".replace(".", ","))
ax.set_ylabel("Điểm (cao hơn = tốt hơn)", color=PHU)
ax.grid(axis="y", color="#eceef1", lw=0.8, zorder=0)
fig.suptitle("So sánh các mô hình nhúng câu đã huấn luyện", x=0.012, ha="left", fontsize=13.5, fontweight="bold",
             color=CHU)
fig.text(0.012, 0.905, "Mô hình đang dùng (nền cam nhạt), PhoBERT bản đầu và 5 mô hình tinh chỉnh toàn quốc + câu tổng hợp khác; "
         "mọi mô hình kết hợp TF-IDF", fontsize=9.6, color=PHU)
fig.legend(handles=[Patch(color=m, label=t) for _, t, m in DO], loc="upper left", bbox_to_anchor=(0.006, 0.885),
           ncol=3, frameon=False, fontsize=9.2, handlelength=1.2, columnspacing=1.6)
fig.text(0.012, 0.015, f"Mốc chỉ TF-IDF: người thật {so(moc['user'])}, tổng hợp {so(moc['tong'])}, tour {so(moc['tour'])}. "
         "Vòng 3 – chưa đo sạch (chạy sau khi đóng băng tập test); câu tổng hợp do Claude viết, không phải người thật.",
         fontsize=8.2, color=PHU)
fig.tight_layout(rect=(0, 0.035, 1, 0.83))
ra = os.path.join(HERE, "bao_cao", "hinh_so_sanh", "h2_vong3_cot_mo_hinh_chinh.png")
fig.savefig(ra, dpi=220, facecolor="white")
print("ghi", ra)

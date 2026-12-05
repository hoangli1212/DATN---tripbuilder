# -*- coding: utf-8 -*-
"""
BIEU DO RIENG CAU TOUR (vong 3): MRR test 3.634 cau mo ta tour, moi mo hinh chinh 1 dong:
cham rong xam = chua tinh chinh toan quoc, cham dac xanh = tinh chinh toan quoc + cau tong hop (noi bang vach).
Doc results/cosine_vong3_tong_hop.csv (moi mo hinh + TF-IDF, trong so chon tren val). Chay bang .venv (matplotlib).
Ra: bao_cao/hinh_so_sanh/h2_vong3_cau_tour.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = pd.read_csv(os.path.join(HERE, "results", "cosine_vong3_tong_hop.csv"), encoding="utf-8-sig").set_index("ma")
# MRR cau tour CHINH XAC (csv tong chi luu 4 chu so -> 0,7275 lam tron sai thanh 0,728): bao_cao_cau_tour.py
R["tour"] = pd.read_csv(os.path.join(HERE, "results", "vong3_cau_tour.csv"), encoding="utf-8-sig").set_index("ma")["MRR"].reindex(R.index).fillna(R["tour"])
moc = json.load(open(os.path.join(HERE, "results", "cosine_vong3_tong_hop_moc.json")))["tour"]
# ten hien thi: (chua tinh chinh, tinh chinh)
HO = {"PhoBERT bản đầu": ("A", "A-tq"), "PhoBERT bkai": ("bkai", "bkai-tq"),
      "multilingual-e5 (đang dùng)": ("e5", "e5-tq"), "Halong": ("halong", "halong-tq"), "gte-multilingual": ("gte", "gte-tq"),
      "dangvantuan": ("dvt-phobert", "dvt-tq"), "bge-m3": ("bge-m3", None), "AITeamVN v2": ("AITeamVN-v2", None)}
XAM, XANH, CAM, CHU, PHU = "#7b879b", "#2a78d6", "#eb6834", "#1f2937", "#6b7280"
so = lambda x: f"{x:.3f}".replace(".", ",")

d = [(t, R.at[a, "tour"], R.at[b, "tour"] if b else None, b and R.at[b, "d_tour_lo"] > 0) for t, (a, b) in HO.items()]
d.sort(key=lambda x: (x[2] if x[2] is not None else x[1]))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.edgecolor": "#9ca3af",
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
fig, ax = plt.subplots(figsize=(9.6, 5.4))
for i, (t, x0, x1, co) in enumerate(d):
    ax.axhline(i, color="#eceef1", lw=0.8, zorder=0)
    goc = XAM
    if x1 is not None:
        ax.plot([x0, x1], [i, i], color="#c3cad5", lw=2, zorder=1, solid_capstyle="round")
        ax.plot(x1, i, "o", ms=9, color=CAM if t.endswith("(đang dùng)") else XANH, mec="white", mew=1.5, zorder=3)
        ax.text(x1 + 0.0025, i, so(x1) + (" *" if co else ""), va="center", fontsize=9.5, color=CHU, fontweight="bold")
    ax.plot(x0, i, "o", ms=9, mfc="white", mec=goc, mew=2, zorder=2)
    ax.text(x0 - 0.0025, i, so(x0), va="center", ha="right", fontsize=9.5, color=PHU)
ax.axvline(moc, color=PHU, lw=1, ls=(0, (4, 3)))
ax.text(moc + 0.0015, len(d) - 0.45, f"chỉ TF-IDF {so(moc)}", fontsize=8.8, color=PHU, va="bottom")
ax.set_yticks(range(len(d)), [x[0] for x in d])
for lb in ax.get_yticklabels():
    if lb.get_text().endswith("(đang dùng)"):
        lb.set_fontweight("bold")
ax.tick_params(axis="y", length=0)
ax.set_xlim(0.615, 0.765)
ax.set_ylim(-0.6, len(d) - 0.1)
ax.xaxis.set_major_formatter(lambda v, p: f"{v:.2f}".replace(".", ","))
ax.set_xlabel("MRR (cao hơn = địa điểm đúng xếp gần đầu hơn)", color=PHU, fontsize=9.5)
fig.suptitle("Câu mô tả tour: tinh chỉnh toàn quốc tăng MRR ở mọi mô hình", x=0.015, ha="left",
             fontsize=13, fontweight="bold", color=CHU)
fig.text(0.015, 0.915, "MRR trên 3.634 câu test, 33 vùng; mọi mô hình + TF-IDF (trọng số chọn trên val)",
         fontsize=9.5, color=PHU)
fig.legend(handles=[Line2D([], [], marker="o", ls="", ms=9, mfc="white", mec=XAM, mew=2, label="Chưa tinh chỉnh toàn quốc"),
                   Line2D([], [], marker="o", ls="", ms=9, color=XANH, mec="white", label="Tinh chỉnh toàn quốc + câu tổng hợp"),
                   Line2D([], [], marker="o", ls="", ms=9, color=CAM, mec="white", label="e5 tinh chỉnh (đang dùng)")],
          loc="upper left", bbox_to_anchor=(0.008, 0.9), ncol=3, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.6)
fig.text(0.015, 0.015, "* khác PhoBERT bản đầu có ý nghĩa (KTC 95 % bootstrap ghép cặp 2.000 lần). "
         "Vòng 3 – chưa đo sạch; câu tổng hợp do Claude viết, không phải người thật.", fontsize=8.3, color=PHU)
fig.tight_layout(rect=(0, 0.04, 1, 0.86))
ra = os.path.join(HERE, "bao_cao", "hinh_so_sanh", "h2_vong3_cau_tour.png")
fig.savefig(ra, dpi=220, facecolor="white")
print("ghi", ra)

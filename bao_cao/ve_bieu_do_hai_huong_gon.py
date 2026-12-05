# -*- coding: utf-8 -*-
"""
BIEU DO GON: 2 mo hinh chinh so voi CAC THUAT TOAN CHINH (moi thuat toan 1 thanh = bien the tot nhat cua no tren tap
kiem tra). So lieu chep tu results/so_sanh_mo_hinh.md, so_sanh_tuan_tu.md, hanh_vi_toan_quoc.md, cosine_so_sanh_mo_hinh.md.
Ban day du: bao_cao/ve_bieu_do_hai_huong.py.
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_bieu_do_hai_huong_gon.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(HERE, "bao_cao", "hinh_so_sanh")
os.makedirs(RA, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9aa0a8"})
CHU, XAM = "#1f2937", "#6b7280"
MAU = {"chinh": "#eb6834", "hoc_may": "#2a78d6", "hoc_sau": "#7c5cc4", "co_so": "#b8bdc6"}
TEN = {"chinh": "Mô hình chính", "hoc_may": "Học máy", "hoc_sau": "Học sâu", "co_so": "Cơ sở (không học máy)"}
vn = lambda v: f"{v:.3f}".replace(".", ",")          # noqa: E731


def ve(ds, tieu_de, truc_x, ghi_chu, ten_tep, gh):
    d = ds[::-1]
    fig, ax = plt.subplots(figsize=(8.2, 0.52 * len(d) + 1.6))
    y = np.arange(len(d))
    ax.barh(y, [r[1] for r in d], color=[MAU[r[2]] for r in d], height=0.62)
    for i, r in enumerate(d):
        ax.text(r[1] + gh * 0.012, i, vn(r[1]), va="center", fontsize=10, color=CHU,
                fontweight="bold" if r[2] == "chinh" else "normal")
    ax.set_yticks(y, [r[0] for r in d])
    for t, r in zip(ax.get_yticklabels(), d):
        if r[2] == "chinh":
            t.set_fontweight("bold")
    ax.set_xlim(0, gh)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    ax.set_xlabel(truc_x, fontsize=9.5)
    ax.set_title(tieu_de, fontsize=12, fontweight="bold", color=CHU, loc="left")
    loai = [k for k in MAU if any(r[2] == k for r in ds)]
    from matplotlib.transforms import offset_copy
    ax.legend(handles=[Patch(color=MAU[k], label=TEN[k]) for k in loai], frameon=False, fontsize=9, ncol=len(loai),
              loc="upper center", bbox_to_anchor=(0.45, 0),
              bbox_transform=offset_copy(ax.transAxes, fig=fig, y=-42, units="points"))
    ax.annotate(ghi_chu, xy=(0.45, 0), xycoords="axes fraction", xytext=(0, -72), textcoords="offset points",
                ha="center", va="top", fontsize=8.6, color=XAM)
    fig.savefig(os.path.join(RA, ten_tep), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi", ten_tep)


if __name__ == "__main__":
    ve([("LightGBM LambdaMART", 0.651, "chinh"), ("XGBoost", 0.653, "hoc_may"), ("CatBoost", 0.648, "hoc_may"),
        ("MLP", 0.630, "hoc_sau"), ("Hồi quy logistic", 0.608, "hoc_may"), ("Markov", 0.582, "co_so"),
        ("SASRec", 0.579, "hoc_sau"), ("GRU4Rec", 0.577, "hoc_sau"), ("Phổ biến", 0.442, "co_so")],
       "Hướng 1 – Gợi ý điểm đến tiếp theo", "NDCG@10 trên tập kiểm tra (2.994 lần dự đoán)",
       "Mỗi thuật toán lấy biến thể tốt nhất. XGBoost cao hơn LightGBM 0,004 (rất nhỏ) nhưng huấn luyện chậm hơn khoảng "
       "3,5 lần.", "h1_gon.png", 0.75)
    ve([("PhoBERT tinh chỉnh + TF-IDF", 0.608, "chinh"), ("PhoBERT gốc + TF-IDF", 0.584, "hoc_sau"),
        ("bge-m3 + TF-IDF", 0.578, "hoc_sau"), ("e5 + TF-IDF", 0.578, "hoc_sau"), ("TF-IDF", 0.498, "co_so")],
       "Hướng 2 – So khớp câu với địa điểm", "nDCG@5 trên 80 câu người dùng (tập kiểm tra)",
       "Mỗi mô hình lấy biến thể tốt nhất. Chênh giữa các mô hình nhúng dưới 0,03 – trong mức nhiễu của bộ câu nhỏ.",
       "h2_gon.png", 0.70)

# -*- coding: utf-8 -*-
"""
BIEU DO SO SANH 2 MO HINH CHINH voi cac thuat toan da train cung bai toan -> bao_cao/hinh_so_sanh/*.png
  Huong 1 (goi y diem tiep theo): LightGBM LambdaMART so voi XGBoost, CatBoost, MLP, hoi quy logistic, SASRec, GRU4Rec,
          mo hinh lai va cac cach co so - results/so_sanh_mo_hinh.md, results/so_sanh_tuan_tu.md, results/hanh_vi_toan_quoc.md
  Huong 2 (so khop cau): PhoBERT tinh chinh + TF-IDF so voi cac mo hinh nhung khac, co / khong TF-IDF, mo hinh chung cat
          - results/cosine_so_sanh_mo_hinh.md, results/chung_cat_nguoi_dung.md
So lieu CHEP tu cac tep tren (tap kiem tra, bao cao mot lan); khong chay lai danh gia.
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_bieu_do_hai_huong.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(HERE, "bao_cao", "hinh_so_sanh")
os.makedirs(RA, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9aa0a8"})
XANH, XANH_NHAT, CAM, CAM_NHAT, XAM, XAM_NHAT, CHU = "#2a78d6", "#dce9f9", "#eb6834", "#fbe3d8", "#6b7280", "#f1f2f4", "#1f2937"
TIM = "#7c5cc4"                       # hoc sau (mo hinh tuan tu / nhung khac)
MAU = {"chinh": CAM, "app": "#c2410c", "hoc_may": XANH, "hoc_sau": TIM, "co_so": "#b8bdc6"}
TEN_LOAI = {"chinh": "Mô hình chính của đồ án", "app": "Bản dùng trong ứng dụng", "hoc_may": "Học máy khác (cùng 22 đặc trưng)",
            "hoc_sau": "Học sâu", "co_so": "Phương pháp cơ sở (không học máy)"}
vn = lambda v, n=3: f"{v:.{n}f}".replace(".", ",")          # noqa: E731


def luu(fig, ten):
    from matplotlib.ticker import FuncFormatter
    for ax in fig.axes:
        for truc in (ax.xaxis, ax.yaxis):
            if truc.get_scale() == "linear" and truc.get_major_formatter().__class__.__name__ == "ScalarFormatter":
                truc.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−")))
    fig.savefig(os.path.join(RA, ten), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi", ten)


def chu_giai(ax, loai, **kw):
    ax.legend(handles=[Patch(color=MAU[k], label=TEN_LOAI[k]) for k in loai], frameon=False, fontsize=8.8, **kw)


# ============================================================================ HUONG 1
# (ten, NDCG@10 tren C, do lech chuan 3 seed, loai, chenh so voi LightGBM, KTC 95 %, Hit@1, Hit@5, Hit@10, MRR, giay train)
H1 = [
    ("LightGBM + SASRec (lai)", 0.657, 0.005, "app", 0.010, (0.005, 0.015), 0.435, 0.787, 0.899, 0.586, None),
    ("XGBoost rank:ndcg", 0.653, 0.001, "hoc_may", 0.004, (0.000, 0.007), 0.433, 0.778, 0.893, 0.583, 38.1),
    ("LightGBM LambdaMART", 0.651, 0.003, "chinh", 0.0, None, 0.428, 0.778, 0.894, 0.580, 10.8),
    ("CatBoost YetiRank", 0.648, 0.001, "hoc_may", -0.001, (-0.005, 0.003), 0.424, 0.772, 0.892, 0.577, 40.7),
    ("XGBoost rank:pairwise", 0.647, 0.004, "hoc_may", -0.005, (-0.009, 0.000), 0.430, 0.774, 0.888, 0.578, 14.5),
    ("LightGBM phân loại từng điểm", 0.643, 0.003, "hoc_may", -0.004, (-0.009, 0.001), 0.425, 0.763, 0.882, 0.574, 13.7),
    ("MLP (mạng nơ-ron)", 0.630, 0.003, "hoc_sau", -0.015, (-0.021, -0.009), 0.401, 0.753, 0.883, 0.558, 20.7),
    ("Hồi quy logistic", 0.608, 0.000, "hoc_may", -0.043, (-0.050, -0.036), 0.379, 0.738, 0.859, 0.537, 1.3),
    ("Markov", 0.582, 0.0, "co_so", -0.069, (-0.077, -0.061), 0.376, 0.692, 0.812, 0.519, None),
    ("SASRec + nội dung + khoảng cách", 0.579, 0.010, "hoc_sau", -0.063, (-0.072, -0.053), 0.368, 0.693, 0.821, 0.512, None),
    ("GRU4Rec + nội dung + khoảng cách", 0.577, 0.003, "hoc_sau", -0.066, (-0.076, -0.056), 0.362, 0.695, 0.825, 0.508, None),
    ("Cùng chuyến (đồng xuất hiện)", 0.549, 0.0, "co_so", None, None, 0.305, 0.687, 0.827, 0.470, None),
    ("GRU4Rec (chỉ mã điểm)", 0.467, 0.003, "hoc_sau", -0.183, (-0.196, -0.171), 0.236, 0.578, 0.747, 0.394, None),
    ("SASRec (chỉ mã điểm)", 0.466, 0.002, "hoc_sau", -0.180, (-0.192, -0.168), 0.234, 0.580, 0.746, 0.393, None),
    ("Phổ biến", 0.442, 0.0, "co_so", -0.209, (-0.222, -0.196), 0.202, 0.564, 0.724, 0.368, None),
    ("Nội dung (cosine TF-IDF)", 0.407, 0.0, "co_so", None, None, 0.204, 0.501, 0.667, 0.343, None),
    ("Gần nhất", 0.279, 0.0, "co_so", None, None, 0.118, 0.329, 0.485, 0.238, None),
]


def h1_ndcg():
    d = H1[::-1]
    fig, ax = plt.subplots(figsize=(9.2, 6.6))
    y = np.arange(len(d))
    ax.barh(y, [r[1] for r in d], xerr=[r[2] if r[2] else 0 for r in d], color=[MAU[r[3]] for r in d], height=0.68,
            error_kw=dict(ecolor=CHU, lw=0.9, capsize=2.5))
    for i, r in enumerate(d):
        ax.text(r[1] + max(r[2], 0) + 0.008, i, vn(r[1]), va="center", fontsize=8.8, color=CHU,
                fontweight="bold" if r[3] in ("chinh", "app") else "normal")
    ax.set_yticks(y, [r[0] for r in d], fontsize=9)
    for t, r in zip(ax.get_yticklabels(), d):
        if r[3] in ("chinh", "app"):
            t.set_fontweight("bold")
    ax.axvline(0.651, color=CAM, lw=1, ls="--", alpha=0.7)
    ax.set_xlim(0, 0.75)
    ax.set_xlabel("NDCG@10 trên tập kiểm tra C (2.994 lần dự đoán; thanh lỗi: độ lệch chuẩn 3 seed)")
    ax.set_title("Hướng 1 – Gợi ý điểm đến tiếp theo: LightGBM LambdaMART so với các thuật toán khác",
                 fontsize=11, fontweight="bold", color=CHU, loc="left")
    chu_giai(ax, ["chinh", "app", "hoc_may", "hoc_sau", "co_so"], loc="upper center", bbox_to_anchor=(0.4, -0.09),
             ncol=3)
    luu(fig, "h1_ndcg_cac_thuat_toan.png")


Y_NGHIA = {"LightGBM + SASRec (lai)", "XGBoost rank:ndcg", "MLP (mạng nơ-ron)", "Hồi quy logistic", "Markov",
           "SASRec + nội dung + khoảng cách", "GRU4Rec + nội dung + khoảng cách", "GRU4Rec (chỉ mã điểm)",
           "SASRec (chỉ mã điểm)", "Phổ biến"}     # dau * trong results/so_sanh_mo_hinh.md, so_sanh_tuan_tu.md


def dau(v):
    return ("+" if v > 0 else "−" if v < 0 else "") + vn(abs(v))


def h1_chenh():
    d = [r for r in H1 if r[5] is not None][::-1]
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    y = np.arange(len(d))
    for i, r in enumerate(d):
        lo, hi = r[5]
        y_nghia = r[0] in Y_NGHIA
        ax.plot([lo, hi], [i, i], color=MAU[r[3]], lw=2.4, solid_capstyle="round")
        ax.plot(r[4], i, "o", ms=7, mfc=MAU[r[3]] if y_nghia else "white", mec=MAU[r[3]], mew=1.6)
        ax.text(0.03, i, f"{dau(r[4])}  [{dau(lo)}; {dau(hi)}]" + (" *" if y_nghia else ""), va="center",
                fontsize=8.4, color=CHU)
    ax.axvline(0, color=CAM, lw=1.3)
    ax.text(0.002, -0.9, "LightGBM", color=CAM, fontsize=9, fontweight="bold", va="center")
    ax.set_yticks(y, [r[0] for r in d], fontsize=9)
    ax.set_ylim(-1.3, len(d) - 0.4)
    ax.set_xlim(-0.25, 0.14)
    ax.set_xlabel("Chênh NDCG@10 so với LightGBM LambdaMART (KTC 95 %, bootstrap ghép cặp 2.000 lần; "
                  "chấm đặc = có ý nghĩa)")
    ax.set_title("Hướng 1 – Chênh lệch so với LightGBM: chỉ mô hình lai và XGBoost (rất nhỏ) cao hơn có ý nghĩa",
                 fontsize=11, fontweight="bold", color=CHU, loc="left")
    luu(fig, "h1_chenh_so_voi_lightgbm.png")


def h1_nhieu_chi_so():
    chon = ["LightGBM + SASRec (lai)", "LightGBM LambdaMART", "XGBoost rank:ndcg", "MLP (mạng nơ-ron)",
            "SASRec + nội dung + khoảng cách", "Markov", "Phổ biến"]
    mau = [MAU["app"], MAU["chinh"], XANH, TIM, "#a78bdb", "#8b929c", "#c9cdd3"]
    d = [next(r for r in H1 if r[0] == t) for t in chon]
    cs = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]
    vals = np.array([[r[6], r[7], r[8], r[9], r[1]] for r in d])
    fig, ax = plt.subplots(figsize=(10, 4.8))
    w = 0.8 / len(d)
    x = np.arange(len(cs))
    for i, (r, m) in enumerate(zip(d, mau)):
        ax.bar(x - 0.4 + w / 2 + i * w, vals[i], w * 0.92, color=m, label=r[0],
               edgecolor=CHU if r[3] == "chinh" else "none", lw=1.1)
    for j in range(len(cs)):
        i = 1
        ax.text(x[j] - 0.4 + w / 2 + i * w, vals[i, j] + 0.015, vn(vals[i, j]), ha="center", fontsize=7.6,
                color=CAM, fontweight="bold", rotation=90)
    ax.set_xticks(x, cs)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Giá trị trên tập kiểm tra C")
    ax.yaxis.grid(True, color="#e5e7eb")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.6, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    ax.set_title("Hướng 1 – So sánh trên năm chỉ số (số in trên cột: LightGBM LambdaMART)", fontsize=11,
                 fontweight="bold", color=CHU, loc="left")
    luu(fig, "h1_nhieu_chi_so.png")


def h1_thoi_gian():
    d = [r for r in H1 if r[10] is not None]
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    for r in d:
        ax.scatter(r[10], r[1], s=120 if r[3] == "chinh" else 70, color=MAU[r[3]], zorder=3,
                   edgecolor=CHU if r[3] == "chinh" else "white", lw=1.2)
        dx, dy, ha, va = (1.0, 0.0012, "left", "bottom")
        if r[0] in ("CatBoost YetiRank",):
            dx, dy, ha, va = (0.6, -0.0015, "right", "top")
        ax.text(r[10] + dx, r[1] + dy, f"{r[0]}  ({vn(r[1])}; {vn(r[10], 1)} s)", fontsize=8.5, color=CHU, ha=ha,
                va=va, fontweight="bold" if r[3] == "chinh" else "normal")
    ax.set_xlabel("Thời gian huấn luyện trung bình mỗi seed (giây)")
    ax.set_ylabel("NDCG@10 trên tập C")
    ax.set_xlim(-2, 48)
    ax.set_ylim(0.600, 0.662)
    ax.yaxis.grid(True, color="#e5e7eb")
    ax.set_axisbelow(True)
    ax.set_title("Hướng 1 – Độ chính xác và thời gian huấn luyện (cùng 22 đặc trưng)", fontsize=11,
                 fontweight="bold", color=CHU, loc="left")
    luu(fig, "h1_do_chinh_xac_thoi_gian.png")


# ============================================================================ HUONG 2
# (ten, MRR cau tour test, nDCG@5 cau nguoi dung khong TF-IDF, nDCG@5 + TF-IDF, loai)
H2 = [
    ("PhoBERT tinh chỉnh 3 vùng\n(mô hình chính, ứng dụng)", 0.696, 0.557, 0.608, "chinh"),
    ("PhoBERT tinh chỉnh\ntoàn quốc", 0.731, 0.507, 0.595, "hoc_sau"),
    ("PhoBERT gốc bkai\n(không tinh chỉnh)", 0.696, 0.510, 0.584, "hoc_sau"),
    ("bge-m3\n(không tinh chỉnh)", 0.698, 0.464, 0.578, "hoc_sau"),
    ("e5 tinh chỉnh\ntoàn quốc", 0.736, 0.531, 0.578, "hoc_sau"),
    ("multilingual-e5\n(không tinh chỉnh)", 0.689, 0.469, 0.573, "hoc_sau"),
    ("AITeamVN Embedding\n(không tinh chỉnh)", 0.692, 0.411, 0.560, "hoc_sau"),
    ("Chỉ TF-IDF", 0.641, None, 0.498, "co_so"),
]


def h2_mo_hinh_nhung():
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 5.4), sharey=True)
    y = np.arange(len(H2))[::-1]
    for ax, cot, tieu_de, gh in ((axs[0], 3, "nDCG@5 – 80 câu người dùng thật (test)", 0.70),
                                 (axs[1], 1, "MRR – 3.634 câu mô tả tour (test)", 0.85)):
        v = [r[cot] for r in H2]
        ax.barh(y, v, color=[MAU[r[4]] for r in H2], height=0.66)
        for yi, vi, r in zip(y, v, H2):
            ax.text(vi + 0.008, yi, vn(vi), va="center", fontsize=8.8, color=CHU,
                    fontweight="bold" if r[4] == "chinh" else "normal")
        ax.set_xlim(0, gh)
        ax.set_title(tieu_de, fontsize=9.8, color=CHU, loc="left")
    axs[0].set_yticks(y, [r[0] for r in H2], fontsize=8.8)
    axs[0].get_yticklabels()[0].set_fontweight("bold")
    fig.suptitle("Hướng 2 – So khớp câu với địa điểm: các mô hình nhúng câu (đều kết hợp TF-IDF, bộ toàn quốc)",
                 fontsize=11, fontweight="bold", color=CHU, x=0.01, ha="left")
    fig.text(0.01, -0.10, "Mô hình chính cao nhất trên câu người dùng – đúng mục tiêu của ứng dụng; các bản tinh chỉnh toàn "
             "quốc cao hơn trên câu mô tả tour nhưng không hơn trên câu người dùng. Với 41 câu dev, chênh dưới ~0,03 nằm "
             "trong mức nhiễu.", fontsize=8.6, color=XAM, wrap=True)
    fig.tight_layout()
    fig.legend(handles=[Patch(color=MAU[k], label=TEN_LOAI[k]) for k in ("chinh", "hoc_sau", "co_so")], frameon=False,
               fontsize=8.8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, -0.06))
    luu(fig, "h2_cac_mo_hinh_nhung.png")


def h2_tf_idf():
    d = [r for r in H2 if r[2] is not None]
    fig, ax = plt.subplots(figsize=(9.6, 4.8))
    x = np.arange(len(d))
    ax.bar(x - 0.19, [r[2] for r in d], 0.36, color=XAM_NHAT, edgecolor=XAM, label="Chỉ mô hình nhúng")
    ax.bar(x + 0.19, [r[3] for r in d], 0.36, color=[MAU[r[4]] for r in d], label="Mô hình nhúng + TF-IDF")
    for i, r in enumerate(d):
        ax.text(i - 0.19, r[2] + 0.01, vn(r[2]), ha="center", fontsize=8, color=XAM)
        ax.text(i + 0.19, r[3] + 0.01, vn(r[3]), ha="center", fontsize=8, color=CHU,
                fontweight="bold" if r[4] == "chinh" else "normal")
    ax.axhline(0.498, color=XAM, ls=":", lw=1.2, label="Chỉ TF-IDF (0,498)")
    ngan = ["PhoBERT 3 vùng\n(mô hình chính)", "PhoBERT\ntoàn quốc", "PhoBERT gốc\nbkai", "bge-m3", "e5 tinh chỉnh\ntoàn quốc",
            "multilingual-\ne5", "AITeamVN"]
    ax.set_xticks(x, ngan, fontsize=8.4)
    ax.get_xticklabels()[0].set_fontweight("bold")
    ax.set_ylim(0, 0.7)
    ax.set_ylabel("nDCG@5 – 80 câu người dùng (test)")
    ax.yaxis.grid(True, color="#e5e7eb")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.15))
    ax.set_title("Hướng 2 – Kết hợp TF-IDF tăng điểm ở mọi mô hình nhúng", fontsize=11, fontweight="bold",
                 color=CHU, loc="left")
    luu(fig, "h2_tac_dung_tf_idf.png")


def h2_co_dau():
    d = [("PhoBERT tinh chỉnh + TF-IDF\n(mô hình chính)", 0.790, 0.610, "chinh"),
         ("Mô hình chưng cất (CPU)\n+ TF-IDF bỏ dấu", 0.718, 0.674, "hoc_sau"),
         ("Chỉ TF-IDF", 0.623, 0.251, "co_so")]
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    x = np.arange(2)
    w = 0.26
    for i, r in enumerate(d):
        b = ax.bar(x + (i - 1) * w, [r[1], r[2]], w * 0.92, color=MAU[r[3]], label=r[0].replace("\n", " "))
        for bi, v in zip(b, [r[1], r[2]]):
            ax.text(bi.get_x() + bi.get_width() / 2, v + 0.012, vn(v), ha="center", fontsize=8.8, color=CHU,
                    fontweight="bold" if r[3] == "chinh" else "normal")
    ax.set_xticks(x, ["Câu có dấu", "Câu gõ không dấu"])
    ax.set_ylim(0, 0.95)
    ax.set_ylabel("nDCG@5 (80 câu người dùng, test)")
    ax.set_xlabel("Ứng viên: 156 địa điểm ba vùng của ứng dụng", fontsize=8.6, color=XAM)
    ax.yaxis.grid(True, color="#e5e7eb")
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8.6, loc="upper right")
    ax.set_title("Hướng 2 – Câu có dấu và không dấu: ứng dụng tự chọn mô hình theo kiểu câu", fontsize=11,
                 fontweight="bold", color=CHU, loc="left")
    fig.text(0.01, -0.06, "Không dấu: chưng cất hơn PhoBERT +0,065 [+0,020; +0,111]*; có dấu: PhoBERT hơn chưng cất "
             "+0,072 [+0,028; +0,119]*.", fontsize=8.6, color=XAM)
    luu(fig, "h2_co_dau_khong_dau.png")


if __name__ == "__main__":
    h1_ndcg()
    h1_chenh()
    h1_nhieu_chi_so()
    h1_thoi_gian()
    h2_mo_hinh_nhung()
    h2_tf_idf()
    h2_co_dau()

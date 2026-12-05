# -*- coding: utf-8 -*-
"""
Hinh cho BAI BAO - Huong 2 (so khop cau nguoi dung voi dia diem bang cosine). Phong cach don gian:
khong tieu de trong hinh (chu thich viet trong bai), it mau, doc duoc khi in den trang; xuat PNG 300 dpi + PDF.
  H1 so_do_huong2       So do quy trinh: cau -> tach ve -> PhoBERT -> cosine -> ket hop TF-IDF -> xep hang
  H2 ket_qua_chinh      (a) 80 cau nguoi dung: nDCG@5, P@1   (b) 1.143 cau mo ta tour: MRR
  H3 cac_cach_nang_cap  nDCG@5 tren 80 cau nguoi dung cua cac cach nang cap (so voi mo hinh trong ung dung)
Doc so lieu tu ../results/cosine_v2.csv.   CHAY (tu tripbuilder):  python bao_cao/ve_hinh_bai_bao.py
"""

import os

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
RA = os.path.join(HERE, "hinh_bai_bao")
os.makedirs(RA, exist_ok=True)

DAM, NHAT, XAM, CHU, PHU = "#0f5f67", "#8fc1c6", "#b9c1c8", "#1d2731", "#5b6670"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9aa4ad", "axes.labelcolor": CHU,
                     "xtick.color": PHU, "ytick.color": CHU, "axes.grid": False})

D = pd.read_csv(os.path.join(RES, "cosine_v2.csv"), encoding="utf-8-sig") \
    .drop_duplicates(["phuong_phap", "nhiem_vu"], keep="last").set_index(["phuong_phap", "nhiem_vu"])
V1 = "PhoBERT tinh chỉnh v1 – "


def so(pp, nv, ct):
    return float(D.loc[(pp, nv), ct])


def luu(fig, ten):
    for duoi in ("png", "pdf"):
        fig.savefig(os.path.join(RA, f"{ten}.{duoi}"), dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("  da ve", ten)


# ----------------------------------------------------------------------------- H1
def h1():
    fig, ax = plt.subplots(figsize=(7.8, 2.4))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 30)
    ax.axis("off")

    def hop(x, y, w, h, chu, nho="", nhan=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.6",
                                    fc=DAM if nhan else "white", ec=DAM, lw=1.1))
        mau = "white" if nhan else CHU
        ax.text(x + w / 2, y + h / 2 + (2.4 if nho else 0), chu, ha="center", va="center", fontsize=8.2,
                color=mau, fontweight="bold")
        if nho:
            ax.text(x + w / 2, y + h / 2 - 2.6, nho, ha="center", va="center", fontsize=7.2,
                    color="#d8ecee" if nhan else PHU)

    def mui(x1, y1, x2, y2):
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=PHU, lw=1, mutation_scale=9))

    # cot x: 0 | 21 | 40 | 59 | 79 ; moi hop rong 16 (hop cuoi 20)
    hop(0.5, 17, 16, 10, "Câu nhập", "“ngắm hoàng hôn\ntrên sông…”")
    hop(21, 17, 16, 10, "Tách vế", "theo dấu câu\nvà từ nối")
    hop(40.5, 17, 15, 10, "PhoBERT", "tinh chỉnh trên\nvăn bản tour", nhan=True)
    hop(60, 17, 14, 10, "Cosine", "lấy max theo vế")
    hop(21, 2, 16, 10, "Mô tả", "địa điểm\n(câu trích từ tour)")
    hop(40.5, 2, 15, 10, "PhoBERT", "vector tính sẵn", nhan=True)
    hop(60, 2, 14, 10, "TF-IDF", "cosine từ khoá")
    hop(79.5, 9.5, 20, 10, "Điểm khớp", "0,9·z(PhoBERT)\n+ 0,1·z(TF-IDF)")
    mui(17.3, 22, 20.6, 22)
    mui(37.8, 22, 40.1, 22)
    mui(56.3, 22, 59.6, 22)
    mui(37.8, 7, 40.1, 7)
    mui(48, 12.4, 62.5, 16.6)                       # vector dia diem -> cosine
    mui(56.3, 7, 59.6, 7)
    mui(74.8, 22, 79.1, 17.5)
    mui(74.8, 7, 79.1, 11.5)
    ax.text(89.5, 6.5, "→ xếp hạng địa điểm\n→ đưa vào lập lịch", ha="center", va="top", fontsize=7.2, color=PHU)
    luu(fig, "H1_so_do_huong2")


# ----------------------------------------------------------------------------- H2
def thanh_ngang(ax, nhan, gt, noi_bat, xmax=1.0, fmt="{:.3f}"):
    y = range(len(nhan))[::-1]
    mau = [DAM if i == noi_bat else (XAM if i == 0 else NHAT) for i in range(len(nhan))]
    ax.barh(list(y), gt, color=mau, height=0.62)
    for yi, x, i in zip(y, gt, range(len(gt))):
        ax.text(x + 0.012, yi, fmt.format(x), va="center", fontsize=8.2, color=CHU,
                fontweight="bold" if i == noi_bat else "normal")
    ax.set_yticks(list(y), nhan)
    ax.set_xlim(0, xmax)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True, color="#e6e9ec", lw=0.7)
    ax.set_axisbelow(True)


def h2():
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.5), gridspec_kw={"wspace": 0.95})
    pp = ["TF-IDF (mốc)", "PhoBERT gốc – 1 vector / địa điểm", V1 + "1 vector / địa điểm",
          V1 + "1 vector / địa điểm + TF-IDF (lai, a=0.9)"]
    nhan = ["TF-IDF", "PhoBERT gốc", "PhoBERT tinh chỉnh", "PhoBERT tinh chỉnh\n+ TF-IDF (đề xuất)"]
    thanh_ngang(axs[0], nhan, [so(p, "user_test", "nDCG@5") for p in pp], 3)
    axs[0].set_xlabel("nDCG@5")
    axs[0].set_title("(a) 80 câu người dùng", fontsize=9, loc="left", color=CHU)
    pp = ["TF-IDF (mốc)", "PhoBERT gốc – 1 vector / địa điểm", V1 + "1 vector / địa điểm", V1 + "nhiều vector (max)"]
    nhan = ["TF-IDF", "PhoBERT gốc", "PhoBERT tinh chỉnh", "PhoBERT tinh chỉnh\nnhiều vector/địa điểm"]
    thanh_ngang(axs[1], nhan, [so(p, "tour_test", "MRR") for p in pp], 3)
    axs[1].set_xlabel("MRR")
    axs[1].set_title("(b) 1.143 câu mô tả tour", fontsize=9, loc="left", color=CHU)
    luu(fig, "H2_ket_qua_chinh")


# ----------------------------------------------------------------------------- H3
def h3():
    goc = so(V1 + "1 vector / địa điểm + TF-IDF (lai, a=0.9)", "user_test", "nDCG@5")
    hang = [("PhoBERT tinh chỉnh + TF-IDF (đề xuất)", goc),
            ("+ xếp hạng lại bằng cross-encoder", so("+ xếp lại cross-encoder (b=0.3)", "user_test", "nDCG@5")),
            ("Huấn luyện lại: dữ liệu sạch, âm khó,\ncâu giả lập người dùng",
             so("PhoBERT – + câu giả lập người dùng (lr 2e-05, 5 epoch) – nhiều vector (max)", "user_test", "nDCG@5")),
            ("Mô hình lớn hơn: bge-m3 tinh chỉnh",
             so("bge-m3 tinh chỉnh 4 lớp trên (4 epoch) – nhiều vector (TB top-3) + TF-IDF (lai, a=0.7)",
                "user_test", "nDCG@5")),
            ("TF-IDF (mốc)", so("TF-IDF (mốc)", "user_test", "nDCG@5"))]
    fig, ax = plt.subplots(figsize=(5.2, 2.3))
    y = list(range(len(hang)))[::-1]
    ax.axvline(goc, color=DAM, lw=0.9, ls=(0, (3, 2)), zorder=1)
    for yi, (t, x) in zip(y, hang):
        mau = DAM if t.endswith("(đề xuất)") else (XAM if "mốc" in t else NHAT)
        ax.plot([0.68, x], [yi, yi], color="#e1e5e8", lw=1.2, zorder=1)
        ax.scatter([x], [yi], s=46, color=mau, edgecolor="white", lw=1.2, zorder=3)
        d = x - goc
        ax.text(x + 0.006, yi + 0.02, f"{x:.3f}" + ("" if abs(d) < 1e-9 else f"  ({d:+.3f})"), va="center",
                fontsize=8, color=CHU)
    ax.set_yticks(y, [t for t, _ in hang])
    ax.tick_params(axis="y", length=0)
    ax.set_xlim(0.68, 0.92)
    ax.set_xlabel("nDCG@5 trên 80 câu người dùng")
    luu(fig, "H3_cac_cach_nang_cap")


if __name__ == "__main__":
    h1()
    h2()
    h3()

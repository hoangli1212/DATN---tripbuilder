# -*- coding: utf-8 -*-
"""
VE HINH MINH HOA CHUONG 1 (CO SO LY THUYET) -> bao_cao/hinh_chuong_1/*.png
Hinh so do tu ve (khong lay cua tai lieu khac) nen khong can trich nguon anh.
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_hinh_chuong_1.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hinh_chuong_1")
os.makedirs(RA, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
XANH, XANH_NHAT, CAM, CAM_NHAT, XAM, XAM_NHAT, CHU = "#2a78d6", "#dce9f9", "#eb6834", "#fbe3d8", "#6b7280", "#f1f2f4", "#1f2937"


def hop(ax, x, y, w, h, chu, nen=XAM_NHAT, vien=XAM, co=10, dam=False, mau=CHU):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=nen, ec=vien, lw=1.2))
    ax.text(x + w / 2, y + h / 2, chu, ha="center", va="center", fontsize=co, color=mau,
            fontweight="bold" if dam else "normal", linespacing=1.35)


def mui_ten(ax, x1, y1, x2, y2, chu=None):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1.3, shrinkA=2, shrinkB=2))
    if chu:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, chu, ha="center", va="bottom", fontsize=8.5, color=XAM)


def khung(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def luu(fig, ten):
    fig.savefig(os.path.join(RA, ten), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi", ten)


def h1_vi_tri():
    """AI > hoc may > (hoc xep hang | hoc sau > NLP) va vi tri 2 mo-dun."""
    fig, ax = khung(9, 5.4)
    hop(ax, 0.1, 0.1, 8.8, 5.2, "", nen="#f7f9fc", vien=XAM)
    ax.text(0.35, 5.0, "Trí tuệ nhân tạo (AI)", fontsize=12, fontweight="bold", color=CHU, va="top")
    hop(ax, 0.5, 0.35, 8.0, 4.15, "", nen="#eef3fa", vien=XAM)
    ax.text(0.75, 4.25, "Học máy (Machine Learning)", fontsize=11, fontweight="bold", color=CHU, va="top")
    hop(ax, 0.85, 0.6, 3.4, 3.2, "", nen="white", vien=XAM)
    ax.text(1.05, 3.6, "Học có giám sát trên\nđặc trưng dạng bảng", fontsize=9.5, color=CHU, va="top")
    hop(ax, 1.1, 0.85, 2.9, 1.7, "Học xếp hạng\n(Learning to Rank)\nGBDT – LambdaMART\n\nMô-đun 1: gợi ý\nđiểm đến tiếp theo",
        nen=XANH_NHAT, vien=XANH, co=9.5)
    hop(ax, 4.55, 0.6, 3.7, 3.2, "", nen="white", vien=XAM)
    ax.text(4.75, 3.6, "Học sâu (Deep Learning)", fontsize=9.5, color=CHU, va="top")
    hop(ax, 4.8, 0.85, 3.2, 2.2, "Xử lý ngôn ngữ tự nhiên\nTransformer – e5\nbi-encoder\n\nMô-đun 2: so khớp câu\nmô tả với địa điểm",
        nen=CAM_NHAT, vien=CAM, co=9.5)
    luu(fig, "h1_1_vi_tri_hai_mo_dun.png")


def h1_phan_loai():
    fig, ax = khung(10, 4.2)
    hop(ax, 3.6, 3.2, 2.8, 0.8, "Hệ thống gợi ý", nen=XANH_NHAT, vien=XANH, co=11, dam=True)
    nhom = [("Dựa trên nội dung\n(content-based)", "So khớp hồ sơ người dùng\nvới thuộc tính / mô tả\nđối tượng"),
            ("Lọc cộng tác\n(collaborative filtering)", "Item-to-item, phân rã\nma trận; học từ hành vi\ncủa đám đông"),
            ("Dựa trên chuỗi / phiên\n(sequential)", "Dự đoán đối tượng kế tiếp\ntừ thứ tự tương tác\n(Markov, RNN, xếp hạng)"),
            ("Lai\n(hybrid)", "Kết hợp nhiều nguồn tín hiệu\ntrong một mô hình\nhoặc tổ hợp điểm")]
    for i, (ten, mo_ta) in enumerate(nhom):
        x = 0.1 + i * 2.5
        hop(ax, x, 1.75, 2.3, 0.95, ten, nen="white", vien=XANH, co=9.5, dam=True)
        hop(ax, x, 0.15, 2.3, 1.3, mo_ta, nen=XAM_NHAT, vien=XAM_NHAT, co=8.8)
        mui_ten(ax, 5.0, 3.2, x + 1.15, 2.7)
    luu(fig, "h1_2_phan_loai_he_goi_y.png")


def h1_diem_tiep_theo():
    fig, ax = khung(10, 4.3)
    ax.text(0.1, 4.1, "Hành trình hiện tại (đã ghé, theo thứ tự)", fontsize=10, fontweight="bold", color=CHU, va="top")
    da_ghe = ["p₁", "p₂", "p₃"]
    for i, p in enumerate(da_ghe):
        hop(ax, 0.2 + i * 1.25, 2.75, 0.95, 0.7, p, nen=XANH_NHAT, vien=XANH, co=11, dam=True)
        if i:
            mui_ten(ax, 0.2 + i * 1.25 - 0.3, 3.1, 0.2 + i * 1.25, 3.1)
    hop(ax, 3.95, 2.75, 0.95, 0.7, "?", nen="white", vien=CAM, co=13, dam=True, mau=CAM)
    mui_ten(ax, 3.65, 3.1, 3.95, 3.1)
    hop(ax, 0.2, 0.3, 4.7, 1.9, "Ngữ cảnh: giờ trong ngày, tháng / mùa,\nvị trí hiện tại, loại hình đã ghé,\n"
        "khoảng cách tới từng ứng viên …", nen=XAM_NHAT, vien=XAM_NHAT, co=9.5)
    mui_ten(ax, 5.0, 2.3, 5.9, 2.3, "đặc trưng")
    ax.text(6.0, 4.1, "Danh sách ứng viên được xếp hạng", fontsize=10, fontweight="bold", color=CHU, va="top")
    ung = [("c₁", 0.81, True), ("c₂", 0.64, False), ("c₃", 0.47, False), ("c₄", 0.22, False)]
    for i, (c, s, dung) in enumerate(ung):
        y = 3.05 - i * 0.78
        hop(ax, 6.0, y, 0.9, 0.6, c, nen=CAM_NHAT if dung else "white", vien=CAM if dung else XAM, co=10.5, dam=dung)
        ax.barh(y + 0.3, s * 2.4, height=0.32, left=7.05, color=XANH if dung else "#b9c3d0")
        ax.text(7.05 + s * 2.4 + 0.08, y + 0.3, f"{s:.2f}", va="center", fontsize=9, color=CHU)
    ax.text(6.0, 0.0, "điểm số f(ứng viên | hành trình, ngữ cảnh) – số liệu minh họa", fontsize=8.5, color=XAM)
    luu(fig, "h1_3_bai_toan_diem_tiep_theo.png")


def h1_boosting():
    fig, ax = khung(11.2, 3.0)
    phan = [("F₀(x)", "giá trị\nkhởi tạo"), ("ν·h₁(x)", "cây 1 học\nphần sai của F₀"),
            ("ν·h₂(x)", "cây 2 học\nphần sai của F₁"), ("…", ""), (r"$\nu\cdot h_M(x)$", "cây M")]
    x = 0.1
    for i, (ky_hieu, mo_ta) in enumerate(phan):
        w = 0.8 if ky_hieu == "…" else 1.45
        hop(ax, x, 1.3, w, 0.9, ky_hieu, nen=XANH_NHAT if i else XAM_NHAT, vien=XANH if i else XAM, co=11, dam=True)
        if mo_ta:
            ax.text(x + w / 2, 1.1, mo_ta, ha="center", va="top", fontsize=8.5, color=XAM)
        x += w
        if i < len(phan) - 1:
            ax.text(x + 0.17, 1.75, "+", ha="center", va="center", fontsize=15, color=CHU)
            x += 0.34
    ax.text(x + 0.25, 1.75, "=", ha="center", va="center", fontsize=15, color=CHU)
    hop(ax, x + 0.5, 1.3, 1.5, 0.9, r"$F_M(x)$", nen=CAM_NHAT, vien=CAM, co=11, dam=True)
    ax.text(x + 1.25, 1.1, "mô hình\ncuối cùng", ha="center", va="top", fontsize=8.5, color=XAM)
    luu(fig, "h1_4_gradient_boosting.png")


def h1_bi_encoder():
    fig, ax = khung(10, 5.0)
    cot = [(0.4, "Câu truy vấn q\n“muốn tắm biển, ăn hải sản”", XANH_NHAT, XANH),
           (5.6, "Mô tả địa điểm d\n“bãi biển cát trắng, nước trong …”", CAM_NHAT, CAM)]
    for x, chu, nen, vien in cot:
        hop(ax, x, 4.0, 4.0, 0.85, chu, nen=nen, vien=vien, co=9.5)
        hop(ax, x + 0.5, 2.85, 3.0, 0.7, "Bộ mã hóa Transformer\n(12 lớp, ví dụ e5 / PhoBERT)", nen="white", vien=XAM, co=9)
        hop(ax, x + 0.5, 1.85, 3.0, 0.55, "Gộp trung bình (mean pooling)", nen="white", vien=XAM, co=9)
        hop(ax, x + 1.0, 0.95, 2.0, 0.5, "u ∈ ℝ⁷⁶⁸" if x < 1 else "v ∈ ℝ⁷⁶⁸", nen=nen, vien=vien, co=10, dam=True)
        mui_ten(ax, x + 2.0, 4.0, x + 2.0, 3.55)
        mui_ten(ax, x + 2.0, 2.85, x + 2.0, 2.4)
        mui_ten(ax, x + 2.0, 1.85, x + 2.0, 1.45)
    ax.text(5.0, 3.3, "dùng chung\ntrọng số", ha="center", va="bottom", fontsize=8.5, color=XAM)
    ax.annotate("", (5.95, 3.2), (4.05, 3.2), arrowprops=dict(arrowstyle="<->", color=XAM, lw=1, ls="--"))
    hop(ax, 3.5, 0.05, 3.0, 0.6, "cos(u, v)  →  điểm phù hợp", nen=XAM_NHAT, vien=XAM, co=9.5, dam=True)
    mui_ten(ax, 2.4, 0.95, 3.6, 0.55)
    mui_ten(ax, 7.6, 0.95, 6.4, 0.55)
    luu(fig, "h1_5_kien_truc_bi_encoder.png")


if __name__ == "__main__":
    h1_vi_tri()
    h1_phan_loai()
    h1_diem_tiep_theo()
    h1_boosting()
    h1_bi_encoder()

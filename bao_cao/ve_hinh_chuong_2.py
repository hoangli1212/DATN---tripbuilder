# -*- coding: utf-8 -*-
"""
VE HINH CHUONG 2 (PHUONG PHAP DE XUAT) -> bao_cao/hinh_chuong_2/*.png
So do tu ve; hinh 2.7 lay so lieu that tu results/vong3_nhat_ky_train/e5-tq.json (e5 tinh chinh, app dung tu 17/11/2026).
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_hinh_chuong_2.py
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from ve_hinh_chuong_1 import CAM, CAM_NHAT, CHU, XAM, XAM_NHAT, XANH, XANH_NHAT, hop, khung, mui_ten

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(HERE, "bao_cao", "hinh_chuong_2")
os.makedirs(RA, exist_ok=True)


def luu(fig, ten):
    fig.savefig(os.path.join(RA, ten), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi", ten)


def thoi(ax, x, y, w, h, chu, co=9.5):
    """Hinh thoi (dieu kien) tam (x, y)."""
    ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True, fc="white",
                         ec=CAM, lw=1.3))
    ax.text(x, y, chu, ha="center", va="center", fontsize=co, color=CHU, linespacing=1.3)


def h2_tong_quan():
    """tong quan phuong phap (ve lai 25/11/2026): moi mo-dun di du cac buoc du lieu tho -> tien xu ly -> du lieu huan
    luyen -> huan luyen -> mo hinh -> ket qua, roi ca hai cung cap diem cho bo lap lich."""
    W_, H_ = 9.6, 10.3
    fig, ax = khung(W_, H_)
    x1, x2, w, h, buoc = 1.8, 5.72, 3.78, 0.98, 1.18
    hop(ax, x1, 9.45, w, 0.6, "Mô-đun 1 – Gợi ý điểm đến tiếp theo", nen=XANH, vien=XANH, co=9.6, dam=True, mau="white")
    hop(ax, x2, 9.45, w, 0.6, "Mô-đun 2 – So khớp câu với địa điểm", nen=CAM, vien=CAM, co=9.6, dam=True, mau="white")
    nhan = ["① Dữ liệu thô", "② Tiền xử lý", "③ Dữ liệu\nhuấn luyện", "④ Huấn luyện,\nchọn mô hình", "⑤ Mô hình\nđã huấn luyện",
            "⑥ Kết quả\n(suy luận)"]
    cot1 = ["Lịch trình tour của 15 công ty (JSON)\nẢnh có định vị: YFCC100M,\nWikimedia Commons",
            "Làm sạch văn bản; trích tên địa điểm\ntheo từ điển (Overture + Wikidata);\nghép ảnh thành chuyến đi",
            "13.122 hành trình, chia A / B / C theo nhóm\n→ tình huống (ngữ cảnh, ứng viên, nhãn 1/0)\nvới 33 đặc trưng",
            "LightGBM LambdaMART (tối ưu NDCG)\nhọc trên A; dò siêu tham số\nvà dừng sớm trên B",
            "Bộ xếp hạng LightGBM (.txt)\n+ thống kê hành vi tính sẵn",
            "Xếp hạng điểm đến tiếp theo\nNDCG@10 = 0,658 trên tập kiểm tra C"]
    cot2 = ["Văn bản mô tả từng ngày tour\nMô tả địa điểm (Wikipedia, Wikidata)",
            "Tách câu, khớp địa điểm trong câu,\nche tên địa điểm; chia train / val / test\ntheo nhóm tour",
            "24.536 câu mô tả đã che tên\n→ bộ ba (neo, dương, âm khó cùng vùng)",
            "Tinh chỉnh multilingual-e5 (hàm MNRL);\nchọn epoch và trọng số α của TF-IDF\ntrên tập val / dev",
            "Mô hình e5 đã tinh chỉnh\n+ vectơ 1.813 địa điểm (.npz)",
            "Top-k địa điểm khớp câu mô tả\nMRR = 0,741 trên tập test"]
    for i in range(6):
        y = 8.2 - i * buoc
        ax.text(0.02, y + h / 2, nhan[i], ha="left", va="center", fontsize=9.2, fontweight="bold", color=CHU,
                linespacing=1.25)
        kq = i == 5
        for x, chu, nen, vien in ((x1, cot1[i], XANH_NHAT, XANH), (x2, cot2[i], CAM_NHAT, CAM)):
            hop(ax, x, y, w, h, chu, nen="white" if i == 4 else nen, vien=vien, co=8.9, dam=kq)
            if i:
                mui_ten(ax, x + w / 2, y + h + buoc - h, x + w / 2, y + h)
        if i == 0:
            for x in (x1, x2):
                mui_ten(ax, x + w / 2, 9.45, x + w / 2, y + h)
    ax.text(0.02, 1.1, "⑦ Lập lịch", ha="left", va="center", fontsize=9.2, fontweight="bold", color=CHU)
    hop(ax, x1, 0.5, x2 + w - x1, 1.2, "Bộ lập lịch OR-Tools: điểm thưởng wᵥ kết hợp điểm xếp hạng (mô-đun 1)\n"
        "và điểm khớp câu (mô-đun 2) → lịch trình nhiều ngày thỏa thời gian,\ngiờ mở cửa, quãng đường và ngân sách",
        nen=XAM_NHAT, vien=XAM, co=9.4, dam=True)
    y6 = 8.2 - 5 * buoc
    for x in (x1, x2):
        mui_ten(ax, x + w / 2, y6, x + w / 2, 1.7)
    luu(fig, "h2_1_tong_quan_phuong_phap.png")


def zic_zac_8(ten, buoc, cam, ghi_chu):
    """8 buoc: hang tren 1-4 trai -> phai, hang duoi 5-8 phai -> trai; buoc 8 la ket qua (nen xanh dam)."""
    fig, ax = khung(11.8, 4.4)
    w, h, g = 2.6, 1.05, 0.33
    vt = [(0.1 + (i if i < 4 else 7 - i) * (w + g), 2.75 if i < 4 else 0.35) for i in range(8)]
    for i, ((so, chu), (x, y)) in enumerate(zip(buoc, vt)):
        if so == "8":
            hop(ax, x, y, w, h, f"Bước {so}\n{chu}", nen=XANH, vien=XANH, co=8.6, dam=True, mau="white")
        else:
            dac = so in cam
            hop(ax, x, y, w, h, f"Bước {so}\n{chu}", nen=CAM_NHAT if dac else XANH_NHAT, vien=CAM if dac else XANH,
                co=8.6)
        if i:
            px, py = vt[i - 1]
            if i == 4:
                mui_ten(ax, px + w / 2, py, x + w / 2, y + h)
            elif i < 4:
                mui_ten(ax, px + w, py + h / 2, x, y + h / 2)
            else:
                mui_ten(ax, px, py + h / 2, x + w, y + h / 2)
    ax.text(5.9, 0.05, ghi_chu, ha="center", fontsize=8.3, color=XAM)
    luu(fig, ten)


def luu_do_doc(ten, buoc, w=7.0, ve_lap=None, nhanh_khong=None):
    """Luu do doc: buoc = [(loai, chu)], loai in {'dau', 'hop', 'thoi'}; ve_lap = (tu_buoc, ve_buoc, nhan);
    nhanh_khong = (buoc_thoi, buoc_dich): nhanh 'Khong' di tu dinh trai hinh thoi xuong buoc dich (khong noi buoc truoc
    dich vao dich)."""
    h_bk = 1.05
    H = len(buoc) * h_bk + 0.3
    fig, ax = khung(w, H)
    cx, ys = w / 2 - 0.6, []
    for i, (loai, chu) in enumerate(buoc):
        y = H - 0.6 - i * h_bk
        ys.append(y)
        if loai == "thoi":
            thoi(ax, cx, y, 3.4, 0.82, chu, co=9)
        elif loai == "dau":
            hop(ax, cx - 1.2, y - 0.3, 2.4, 0.6, chu, nen=XANH, vien=XANH, co=9.5, dam=True, mau="white")
        else:
            hop(ax, cx - 2.3, y - 0.33, 4.6, 0.66, chu, nen=XANH_NHAT if loai == "hop" else XAM_NHAT, vien=XANH, co=9)
        if i and not (nhanh_khong and i == nhanh_khong[1]):
            tren = ys[i - 1] - (0.41 if buoc[i - 1][0] == "thoi" else 0.33 if buoc[i - 1][0] != "dau" else 0.3)
            mui_ten(ax, cx, tren, cx, y + (0.41 if loai == "thoi" else 0.33))
            if buoc[i - 1][0] == "thoi":
                ax.text(cx + 0.12, tren - 0.12, "Có", fontsize=8.5, color=XAM, va="top")
    if ve_lap:
        a, b, nhan = ve_lap
        x_le = cx + (1.7 if buoc[a][0] == "thoi" else 2.3)
        ax.plot([x_le, w - 0.5, w - 0.5, cx + 2.3], [ys[a], ys[a], ys[b], ys[b]], color=XAM, lw=1.2)
        ax.annotate("", (cx + 2.3, ys[b]), (cx + 2.6, ys[b]), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1.2))
        ax.text(x_le + 0.1, ys[a] + 0.08, nhan, fontsize=8.5, color=XAM)
    if nhanh_khong:
        t, d = nhanh_khong
        x_tr = cx - 1.7
        ax.plot([x_tr, 0.4, 0.4], [ys[t], ys[t], ys[d]], color=XAM, lw=1.2)
        ax.annotate("", (cx - 1.2, ys[d]), (0.4, ys[d]), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1.2))
        ax.text(x_tr - 0.1, ys[t] + 0.08, "Không", fontsize=8.5, color=XAM, ha="right")
    luu(fig, ten)


def h2_luu_do_mo_dun_1():
    luu_do_doc("h2_2_luu_do_mo_dun_1.png", [
        ("dau", "Bắt đầu"),
        ("hop", "Nhận hành trình hiện tại (p₁ … pₖ),\ngiờ, tháng đi, các ngày trước của chuyến"),
        ("hop", "Lấy tập ứng viên: địa điểm cùng vùng\nchưa ghé trong hành trình"),
        ("hop", "Tính 33 đặc trưng cho từng ứng viên\n(thống kê hành vi tính sẵn từ tập huấn luyện)"),
        ("hop", "LightGBM LambdaMART chấm điểm\nvà sắp xếp giảm dần"),
        ("hop", "Hiển thị top-k gợi ý kèm lý do\n(“hay đi sau …”, “gần …”, “hợp mùa”)"),
        ("thoi", "Người dùng chọn\nthêm điểm?"),
        ("hop", "Thêm điểm vào hành trình (pₖ₊₁)"),
        ("dau", "Kết thúc"),
    ], w=8.6, ve_lap=(7, 1, "lặp lại"), nhanh_khong=(6, 8))


def h2_luu_do_mo_dun_2():
    fig, ax = khung(10.5, 6.6)
    hop(ax, 3.4, 5.8, 3.6, 0.6, "Câu mô tả của người dùng q", nen=XANH, vien=XANH, co=9.5, dam=True, mau="white")
    hop(ax, 0.3, 4.4, 4.2, 0.85, "Thêm tiền tố “query: ” → e5 bi-encoder\n→ vectơ u (768 chiều)", nen=XANH_NHAT,
        vien=XANH, co=9)
    hop(ax, 5.9, 4.4, 4.2, 0.85, "Biểu diễn TF-IDF của câu", nen=CAM_NHAT, vien=CAM, co=9)
    hop(ax, 0.3, 2.95, 4.2, 0.85, "cos(u, vᵢ) với vectơ mô tả địa điểm\nđã tính sẵn (lưu trong tệp .npz)",
        nen=XANH_NHAT, vien=XANH, co=9)
    hop(ax, 5.9, 2.95, 4.2, 0.85, "cos TF-IDF với tài liệu\nmô tả từng địa điểm", nen=CAM_NHAT, vien=CAM, co=9)
    hop(ax, 2.2, 1.5, 6.1, 0.85, "Chuẩn hóa z-score từng loại điểm trong phạm vi tìm,\n"
        "kết hợp: α·z(cos e5) + (1 − α)·z(cos TF-IDF)", nen=XAM_NHAT, vien=XAM, co=9)
    hop(ax, 3.2, 0.2, 4.1, 0.7, "Sắp xếp → top-k địa điểm phù hợp", nen=XANH, vien=XANH, co=9.5, dam=True, mau="white")
    for x in (2.4, 8.0):
        mui_ten(ax, 5.2, 5.8, x, 5.25)
        mui_ten(ax, x, 4.4, x, 3.8)
        mui_ten(ax, x, 2.95, 5.25 + (x - 5.2) * 0.35, 2.35)
    mui_ten(ax, 5.25, 1.5, 5.25, 0.9)
    luu(fig, "h2_3_luu_do_mo_dun_2.png")


def h2_du_lieu():
    fig, ax = khung(11, 4.6)
    nguon = [("Lịch trình tour\n15 công ty", 3.55), ("Ảnh YFCC100M\n(Flickr, có tọa độ)", 2.35),
             ("Ảnh Wikimedia\nCommons", 1.15)]
    for chu, y in nguon:
        hop(ax, 0.1, y, 2.2, 0.85, chu, nen=XAM_NHAT, co=9)
    hop(ax, 3.0, 3.55, 3.0, 0.85, "Trích tên địa điểm theo từ điển\n(Overture + Wikidata)", nen=XANH_NHAT,
        vien=XANH, co=9)
    hop(ax, 3.0, 1.75, 3.0, 0.85, "Gán ảnh vào địa điểm ≤ 100 m,\ntách chuyến khi cách > 8 giờ", nen=XANH_NHAT,
        vien=XANH, co=9)
    hop(ax, 6.7, 2.6, 2.0, 0.9, "Hành trình\n(chuỗi địa điểm\ntheo thứ tự)", nen=CAM_NHAT, vien=CAM, co=9, dam=True)
    hop(ax, 9.3, 3.5, 1.6, 0.7, "A  60 %", nen=XANH_NHAT, vien=XANH, co=9.5, dam=True)
    hop(ax, 9.3, 2.7, 1.6, 0.7, "B  20 %", nen=XAM_NHAT, vien=XAM, co=9.5, dam=True)
    hop(ax, 9.3, 1.9, 1.6, 0.7, "C  20 %", nen=XAM_NHAT, vien=XAM, co=9.5, dam=True)
    hop(ax, 3.0, 0.1, 5.7, 0.85, "Địa điểm: tọa độ, nhóm loại, 12 nhãn chủ đề, dịch vụ xung quanh (OSM / Overture),\n"
        "Wikipedia, ma trận đường đi OSRM, khí hậu Open-Meteo", nen="white", co=8.5)
    mui_ten(ax, 2.3, 3.95, 3.0, 3.95)
    mui_ten(ax, 2.3, 2.75, 3.0, 2.25)
    mui_ten(ax, 2.3, 1.55, 3.0, 2.1)
    mui_ten(ax, 6.0, 3.95, 6.7, 3.2)
    mui_ten(ax, 6.0, 2.2, 6.7, 2.9)
    mui_ten(ax, 5.85, 0.95, 7.2, 2.6)
    for y in (3.85, 3.05, 2.25):
        mui_ten(ax, 8.7, 3.05, 9.3, y)
    ax.text(10.1, 1.6, "chia theo người /\nnhóm tour", ha="center", va="top", fontsize=8.5, color=XAM)
    luu(fig, "h2_4_quy_trinh_du_lieu.png")


def h2_huan_luyen_1():
    """ve lai 25/11/2026: tu du lieu vao den ket qua cua mo hinh (8 buoc)."""
    zic_zac_8("h2_5_quy_trinh_huan_luyen_mo_dun_1.png", [
        ("1", "Dữ liệu vào: 13.122 hành trình\n(A / B / C), 1.301 địa điểm"),
        ("2", "Thống kê hành vi trên A\n(out-of-fold 5 phần cho mẫu A)"),
        ("3", "Sinh tình huống (ứng viên,\nnhãn 1/0) và 33 đặc trưng"),
        ("4", "Dò lưới 18 cấu hình\ntrên B (NDCG@10)"),
        ("5", "Huấn luyện trên A, 3 seed,\ndừng sớm trên B"),
        ("6", "Đánh giá một lần trên C\n(NDCG@10 = 0,658)"),
        ("7", "Huấn luyện bản ứng dụng\ntrên A + B + C → tệp .txt"),
        ("8", "Kết quả: xếp hạng\nđiểm đến tiếp theo")],
        cam=("4", "5"), ghi_chu="Ô cam: bước chọn trên tập phát triển B; tập kiểm tra C chỉ dùng một lần để báo cáo "
                                "kết quả.")


def h2_pipeline_tong_the():
    """pipeline tu dau den cuoi: nguon du lieu -> xu ly / chia tap -> huan luyen + chon tham so (2 mo-dun) -> san pham
    da luu -> ung dung (them 20/11/2026)."""
    fig, ax = khung(13.2, 6.3)
    cot = [(0.1, "① Nguồn dữ liệu mở"), (2.85, "② Xử lý & chia tập"), (5.75, "③ Huấn luyện & chọn tham số"),
           (8.65, "④ Sản phẩm đã lưu"), (11.0, "⑤ Ứng dụng")]
    rong = [2.45, 2.6, 2.6, 2.05, 2.1]
    for (x, t), w in zip(cot, rong):
        ax.text(x + w / 2, 6.05, t, ha="center", va="center", fontsize=10, fontweight="bold", color=CHU)
    # 1) nguon
    hop(ax, 0.1, 3.55, 2.45, 2.05, "Lịch trình tour\n11 công ty\n\nẢnh có định vị\n(YFCC, Commons)\n\nTripAdvisor",
        nen=XAM_NHAT, co=8.6)
    hop(ax, 0.1, 0.75, 2.45, 2.5, "Wikidata, Wikipedia,\nWikivoyage\n\nOpenStreetMap,\nOverture Maps\n\nOSRM (đường đi),\n"
        "Open-Meteo (khí hậu)", nen=XAM_NHAT, co=8.6)
    # 2) xu ly
    hop(ax, 2.85, 3.55, 2.6, 2.05, "13.122 hành trình\n(chuỗi địa điểm)\n\nChia A / B / C theo nhóm\n(60 / 20 / 20 %)",
        nen=XANH_NHAT, vien=XANH, co=8.6)
    hop(ax, 2.85, 0.75, 2.6, 2.5, "Danh mục địa điểm +\ntài liệu mô tả\n\nCâu tour đã che tên\n(train / val / test)\n\n"
        "121 câu người dùng\n+ 343 câu tổng hợp", nen=CAM_NHAT, vien=CAM, co=8.6)
    # 3) huan luyen
    hop(ax, 5.75, 3.55, 2.6, 2.05, "Mô-đun 1 (Hình 2.6)\nLightGBM LambdaMART\n33 đặc trưng\n\nhọc A · chọn trên B\n"
        "· báo cáo một lần trên C", nen=XANH_NHAT, vien=XANH, co=8.6)
    hop(ax, 5.75, 0.75, 2.6, 2.5, "Mô-đun 2 (Hình 2.10)\ntinh chỉnh multilingual-e5\n(bộ ba, MNRL)\n\nchọn epoch trên val/dev\n"
        "α (TF-IDF), b (reranker)\ntrên 41 câu dev", nen=CAM_NHAT, vien=CAM, co=8.6)
    # 4) san pham
    hop(ax, 8.65, 3.55, 2.05, 2.05, "Mô hình LightGBM\n(.txt)\n\nThống kê hành vi\ntính sẵn\n\nTham số (.json)",
        nen="white", vien=XANH, co=8.4)
    hop(ax, 8.65, 0.75, 2.05, 2.5, "Mô hình e5\ntinh chỉnh\n\nVectơ 1.813\nđịa điểm (.npz)\n\nMô hình chưng cất\nchạy CPU (.joblib)",
        nen="white", vien=CAM, co=8.4)
    # 5) ung dung
    hop(ax, 11.0, 4.25, 2.1, 1.35, "Giao diện web\n(React)", nen=XAM_NHAT, co=8.8, dam=True)
    hop(ax, 11.0, 2.35, 2.1, 1.55, "Máy chủ ứng dụng\n(FastAPI) + bộ lập\nlịch OR-Tools", nen=XAM_NHAT, co=8.6)
    hop(ax, 11.0, 0.75, 2.1, 1.25, "Máy chủ nhúng câu\ne5 + reranker (GPU)", nen=XAM_NHAT, co=8.6)
    for y in (4.575, 2.0):
        mui_ten(ax, 2.55, y, 2.85, y)
        mui_ten(ax, 5.45, y, 5.75, y)
        mui_ten(ax, 8.35, y, 8.65, y)
    mui_ten(ax, 2.55, 3.4, 2.85, 3.9)                      # du lieu mo -> danh muc dung cho ca hanh trinh
    mui_ten(ax, 10.7, 4.575, 11.0, 3.4)
    mui_ten(ax, 10.7, 2.0, 11.0, 2.9)
    mui_ten(ax, 10.7, 1.4, 11.0, 1.4)
    mui_ten(ax, 12.05, 3.9, 12.05, 4.25)
    mui_ten(ax, 12.05, 2.35, 12.05, 2.0)
    ax.text(6.6, 0.25, "Đánh giá và so sánh với phương pháp cơ sở: Chương 4.  Hàng trên: mô-đun 1 (gợi ý điểm tiếp theo);"
            " hàng dưới: mô-đun 2 (so khớp câu).", ha="center", fontsize=8.3, color=XAM)
    luu(fig, "h2_2_pipeline_tong_the.png")


def h2_huan_luyen_2():
    """quy trinh huan luyen mo-dun 2 (e5), cung kieu h2_huan_luyen_1 (them 20/11/2026; ve lai 25/11/2026: them ket qua)."""
    zic_zac_8("h2_10_quy_trinh_huan_luyen_mo_dun_2.png", [
        ("1", "Dữ liệu vào: câu tour đã che tên\n(train) + 171 câu tổng hợp"),
        ("2", "Tạo 10.610 bộ ba: neo, dương,\nâm khó cùng vùng (Hình 2.11)"),
        ("3", "Tinh chỉnh multilingual-e5\nMNRL có bộ nhớ đệm, lô 32"),
        ("4", "Mỗi epoch: MRR val câu tour,\nnDCG@5 dev câu tổng hợp"),
        ("5", "Giữ epoch tốt nhất (epoch 5),\ndừng sớm sau 2 epoch"),
        ("6", "Chọn α (TF-IDF) và b\n(reranker) trên 41 câu dev"),
        ("7", "Tính vectơ 1.813 địa điểm;\nchưng cất mô hình CPU dự phòng"),
        ("8", "Kết quả: top-k địa điểm\nkhớp câu (MRR = 0,741)")],
        cam=("4", "5", "6"), ghi_chu="Ô cam: bước chọn trên tập phát triển (không dùng tập test). So sánh 15 mô hình "
                                     "nhúng trên tập test: mục 4.4.")


def h2_bo_ba():
    fig, ax = khung(11, 3.9)
    hop(ax, 0.1, 2.75, 10.8, 0.95, "Câu gốc (lịch trình tour): “Quý khách đi cáp treo, tham quan Vườn Tháp Tổ, Chùa Hoa Yên”\n"
        "→ che tên địa điểm: “quý khách đi cáp treo tham quan vườn tháp tổ [địa điểm]”   (nhãn: Chùa Hoa Yên)",
        nen=XAM_NHAT, co=9)
    hop(ax, 0.1, 0.4, 3.4, 1.6, "Neo (anchor)\ncâu đã che tên", nen=XANH_NHAT, vien=XANH, co=9.5, dam=True)
    hop(ax, 3.8, 0.4, 3.4, 1.6, "Dương (positive)\ncâu / tài liệu khác của\ncùng địa điểm", nen="white", vien=XANH,
        co=9.5)
    hop(ax, 7.5, 0.4, 3.4, 1.6, "Âm khó (hard negative)\nđịa điểm khác cùng vùng,\nưu tiên cùng loại", nen=CAM_NHAT,
        vien=CAM, co=9.5)
    for x in (1.8, 5.5, 9.2):
        mui_ten(ax, x, 2.75, x, 2.0)
    ax.text(5.5, 0.1, "mọi câu khác trong lô (các địa điểm khác nhau) cũng đóng vai trò mẫu âm", ha="center",
            fontsize=8.5, color=XAM)
    luu(fig, "h2_6_bo_ba_huan_luyen.png")


def h2_epoch():
    """e5 tinh chinh toan quoc (17/11/2026): nhat ky results/vong3_nhat_ky_train/e5-tq.json (train/huong2_cosine/
    vong3_tong_hop.py). Hai thuoc do chon epoch tren tap phat trien; duong doc = epoch chon."""
    f = os.path.join(HERE, "results", "vong3_nhat_ky_train", "e5-tq.json")
    nk = json.load(open(f, encoding="utf-8"))
    ls = nk["epochs"]
    ep = [x["epoch"] for x in ls]
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.3))
    for ax, k, ten, mau in ((axs[0], "val_mrr_tour", "MRR câu tour tập val", XANH),
                            (axs[1], "dev_tong_hop_ndcg5", "nDCG@5 câu tổng hợp tập dev", CAM)):
        ax.axvline(nk["epoch_chon"], color=XAM, lw=1, ls=":")
        v = [x[k] for x in ls]
        ax.plot(ep, v, color=mau, lw=2, marker="o", ms=6, mec="white", mew=1.5)
        for e, y in zip(ep, v):
            ax.annotate(f"{y:.3f}", (e, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5,
                        color=CHU)
        ax.set_title(ten, fontsize=10.5, loc="left", fontweight="bold", color=CHU)
        ax.set_xlabel("epoch")
        ax.set_xticks(ep)
        ax.grid(axis="y", color="#e5e7eb")
        ax.spines[["top", "right"]].set_visible(False)
        lo, hi = min(v), max(v)
        ax.set_ylim(lo - (hi - lo) * 0.15, hi + (hi - lo) * 0.25)
    fig.tight_layout()
    luu(fig, "h2_7_tinh_chinh_e5.png")


def h2_luu_do_toi_uu_lich():
    luu_do_doc("h2_8_luu_do_toi_uu_lich.png", [
        ("dau", "Bắt đầu"),
        ("hop", "Nhận yêu cầu: vùng, số ngày, ngân sách,\nsở thích, ngày đi, điểm bắt buộc"),
        ("hop", "Ngân sách tham quan = ngân sách − lưu trú\n− ăn uống − 5 % dự phòng"),
        ("hop", "Ngày d: tính điểm thưởng wᵥ (LightGBM + nổi tiếng,\n× thời lượng, mùa mưa, sở thích, cá nhân hóa)"),
        ("hop", "Dựng bài toán định tuyến có thu thưởng: giờ mở cửa,\ngiờ ăn, ngân sách ngày, số điểm, phạt km"),
        ("hop", "OR-Tools: chèn rẻ nhất song song\n→ tìm kiếm cục bộ có hướng dẫn (500 ms)"),
        ("hop", "Ghi lịch ngày d; loại điểm đã đi,\nchuyển tiền còn lại sang ngày sau"),
        ("thoi", "Đã lập đủ\nsố ngày?"),
        ("hop", "Chia lại bằng VRP nhiều xe: nhận nếu\nkm giảm, không mất điểm, không thêm ngày trống"),
        ("hop", "Gán quán ăn, kiểm tra tổng chi phí\n≤ ngân sách, sinh cảnh báo"),
        ("dau", "Kết thúc"),
    ], w=9.4, ve_lap=(7, 3, "Không: ngày d + 1"))


if __name__ == "__main__":
    h2_luu_do_toi_uu_lich()
    h2_tong_quan()
    h2_luu_do_mo_dun_1()
    h2_luu_do_mo_dun_2()
    h2_du_lieu()
    h2_huan_luyen_1()
    h2_pipeline_tong_the()
    h2_huan_luyen_2()
    h2_bo_ba()
    h2_epoch()

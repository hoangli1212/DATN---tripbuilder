# -*- coding: utf-8 -*-
"""
VE HINH CHUONG 3 (PHAN TICH VA THIET KE HE THONG) -> bao_cao/hinh_chuong_3/*.png
So do tu ve theo ma nguon web/ (backend FastAPI, frontend React) va ung_dung/ (kham_pha.py, lap_lich_vn.py, nhung_cau_server.py, ghi_hanh_vi.py ...).
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_hinh_chuong_3.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse

from ve_hinh_chuong_1 import CAM, CAM_NHAT, CHU, XAM, XAM_NHAT, XANH, XANH_NHAT, hop, khung, mui_ten
from ve_hinh_chuong_2 import thoi

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(HERE, "bao_cao", "hinh_chuong_3")
os.makedirs(RA, exist_ok=True)


def luu(fig, ten):
    fig.savefig(os.path.join(RA, ten), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi", ten)


def nguoi(ax, x, y, ten):
    """Tac nhan (hinh nguoi que) tai chan (x, y)."""
    ax.add_patch(plt.Circle((x, y + 1.05), 0.16, fc="white", ec=CHU, lw=1.3))
    ax.plot([x, x], [y + 0.89, y + 0.45], color=CHU, lw=1.3)
    ax.plot([x - 0.3, x + 0.3], [y + 0.75, y + 0.75], color=CHU, lw=1.3)
    ax.plot([x, x - 0.25], [y + 0.45, y + 0.05], color=CHU, lw=1.3)
    ax.plot([x, x + 0.25], [y + 0.45, y + 0.05], color=CHU, lw=1.3)
    ax.text(x, y - 0.12, ten, ha="center", va="top", fontsize=9.5, color=CHU, fontweight="bold")


def h3_use_case():
    """3 tac nhan: du khach (trai), quan tri vien (phai tren), nguoi phat trien (phai duoi) - theo web/ (11/2026)."""
    fig, ax = khung(15.2, 11.2)
    ax.add_patch(plt.Rectangle((2.0, 0.2), 10.9, 10.8, fc="#fafbfc", ec=XAM, lw=1.2))
    ax.text(7.45, 10.75, "Hệ thống gợi ý và lập lịch trình du lịch (ứng dụng web)", ha="center", fontsize=10.5,
            fontweight="bold", color=CHU)
    uc_khach = ["Tìm điểm đến theo câu mô tả", "Xem nơi nên đi theo tháng", "Chọn điểm muốn ghé\n(gợi ý điểm tiếp theo)",
                "Nhập ngày, số người, ngân sách", "Lập lịch trình", "Lập lịch bằng một câu",
                "Phản hồi: Thích / Không thích /\nĐổi / Chốt", "Chỉnh lịch bằng câu", "Xuất lịch (.ics, in / PDF,\nGoogle Maps)",
                "Đang đi: thời tiết bây giờ,\nlập lại phần còn lại", "Tài khoản: lưu, mở lại lịch;\nnhắc dự báo đổi",
                "Chuyến đi: chi tiêu, hành lý,\nđặt chỗ, chia sẻ, bình chọn", "Đánh giá, báo lỗi địa điểm",
                "Đồng ý ghi thao tác ẩn danh", "Hỏi trợ lý AI (chatbot\ngọi chức năng của ứng dụng)"]
    ys = [10.2 - i * 0.67 for i in range(len(uc_khach))]
    for chu, y in zip(uc_khach, ys):
        ax.add_patch(Ellipse((4.55, y), 4.2, 0.6, fc=XANH_NHAT, ec=XANH, lw=1.1))
        ax.text(4.55, y, chu, ha="center", va="center", fontsize=7.9, color=CHU, linespacing=1.1)
        ax.plot([0.95, 2.45], [5.6, y], color=XAM, lw=0.7)
    nguoi(ax, 0.7, 4.9, "Du khách")
    ax.annotate("", (4.55, ys[4] + 0.31), (4.55, ys[3] - 0.31), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1,
                                                                               ls="--"))
    ax.text(4.7, (ys[3] + ys[4]) / 2, "«include»", fontsize=7.2, color=XAM, va="center")
    uc_qt = ["Quản lý người dùng", "Xử lý báo lỗi, kiểm duyệt\nđánh giá", "Sửa dữ liệu địa điểm;\nthêm địa điểm mới",
             "Giá vé theo mùa, chi phí vùng,\nchuyến liên vùng (có nguồn)", "Đăng thông báo",
             "Nghi vấn dữ liệu,\nchất lượng gợi ý", "Sao lưu / khôi phục,\nnạp lại dữ liệu"]
    yq = [10.0 - i * 0.82 for i in range(len(uc_qt))]
    for chu, y in zip(uc_qt, yq):
        ax.add_patch(Ellipse((9.85, y), 4.0, 0.7, fc=CAM_NHAT, ec=CAM, lw=1.1))
        ax.text(9.85, y, chu, ha="center", va="center", fontsize=7.9, color=CHU, linespacing=1.1)
        ax.plot([11.85, 13.65], [y, 7.95], color=XAM, lw=0.7)
    nguoi(ax, 14.0, 7.2, "Quản trị viên")
    for y, chu in ((3.25, "Thu thập, xử lý dữ liệu"), (2.2, "Huấn luyện, đánh giá mô hình"),
                   (1.15, "Xuất thao tác / nhãn để học lại")):
        ax.add_patch(Ellipse((9.85, y), 4.0, 0.7, fc="white", ec=XAM, lw=1.1))
        ax.text(9.85, y, chu, ha="center", va="center", fontsize=7.9, color=CHU)
        ax.plot([11.85, 13.65], [y, 2.3], color=XAM, lw=0.7)
    nguoi(ax, 14.0, 1.6, "Người phát triển")
    luu(fig, "h3_1_use_case.png")


def h3_kien_truc():
    fig, ax = khung(12, 7.4)
    lop = [(5.9, "Lớp giao diện (React + Vite, ứng dụng web cài được – PWA)",
            ["Trang người dùng\n(ô nhập chung trợ lý AI +\nmột câu; khám phá, lịch,\nchuyến đi)",
             "Trang quản trị\n(dữ liệu, giá, sao lưu…)",
             "Service worker\n(xem lịch khi\nmất mạng)"], XAM_NHAT, XAM),
           (4.2, "Lớp API và nghiệp vụ (FastAPI)", ["API REST, phiên,\nkho bộ lập lịch\n(main, dich_vu)",
                                                    "Khám phá, lập lịch\n(kham_pha,\nlap_lich_vn)",
                                                    "Hiểu câu, sửa lịch\nbằng câu,\ncá nhân hóa",
                                                    "Tài khoản, quản trị,\ntiện ích chuyến đi",
                                                    "Thời tiết, xuất lịch,\nghi thao tác",
                                                    "Trợ lý AI\n(tro_ly_ai:\ngọi công cụ)"], XANH_NHAT, XANH),
           (2.5, "Lớp mô hình AI", ["LightGBM gợi ý\nđiểm tiếp theo", "e5 bi-encoder\n(máy chủ :8765)",
                                    "LightGBM gợi ý\nvùng theo tháng", "Mô hình hiểu câu\n(scikit-learn)"],
            CAM_NHAT, CAM),
           (0.8, "Lớp dữ liệu", ["Địa điểm, chi phí,\ngiờ mở cửa (CSV)", "Thống kê hành vi,\nvectơ địa điểm (npz)",
                                 "Ma trận đường đi\nOSRM (npz)", "Tài khoản, quản trị\n(tai_khoan.db)",
                                 "Thao tác ẩn danh\n(hanh_vi.db)"], XAM_NHAT, XAM)]
    for y, ten, khoi, nen, vien in lop:
        ax.add_patch(plt.Rectangle((0.1, y - 0.15), 9.3, 1.45, fc="white", ec=vien, lw=1.1, ls="--"))
        ax.text(0.25, y + 1.18, ten, fontsize=9.5, fontweight="bold", color=CHU, va="center")
        w = (9.0 - 0.15 * (len(khoi) - 1)) / len(khoi)
        for i, chu in enumerate(khoi):
            hop(ax, 0.25 + i * (w + 0.15), y, w, 0.95, chu, nen=nen, vien=vien, co=7.6)
    for y in (5.75, 4.05, 2.35):
        mui_ten(ax, 4.75, y + 0.02, 4.75, y - 0.32)
    hop(ax, 9.8, 0.65, 2.1, 2.45, "Huấn luyện\nngoại tuyến\n(thư mục train/)\n\ndữ liệu → mô hình\n→ tệp .txt / .npz",
        nen="white", vien=CAM, co=8.5)
    mui_ten(ax, 9.8, 2.85, 9.4, 2.85)
    ax.text(10.85, 6.75, "Dịch vụ ngoài", ha="center", fontsize=8.5, color=XAM, style="italic")
    hop(ax, 9.8, 5.55, 2.1, 1.0, "WeatherAPI.com\n(dự báo 3 ngày,\nthời tiết hiện tại)", nen="white", vien=XAM, co=8.2)
    mui_ten(ax, 9.8, 5.75, 9.4, 5.0)
    hop(ax, 9.8, 4.0, 2.1, 1.25, "Groq (LLM gpt-oss-120b)\n+ Tavily (tìm web)\nchỉ dùng cho\ntrợ lý AI", nen="white", vien=XAM, co=8.2)
    mui_ten(ax, 9.8, 4.6, 9.4, 4.6)
    luu(fig, "h3_2_kien_truc_tong_the.png")


def h3_luong_4_buoc():
    fig, ax = khung(12.3, 3.6)
    buoc = [("① Nơi đi", "Gõ câu mô tả, chọn sở thích,\ntháng, đi cùng ai", "So khớp câu · gợi ý vùng\ntheo tháng"),
            ("② Điểm muốn ghé", "Chọn những nơi chắc chắn\nmuốn đến trong vùng", "Gợi ý điểm tiếp theo ·\nngười đến đây cũng đi"),
            ("③ Thông tin chuyến đi", "Ngày đi, số ngày, số người,\nngân sách cả nhóm", "Ước tính chi phí ở + ăn\n"
             "(cảnh báo sớm)"),
            ("④ Lịch trình", "Lịch từng ngày, bản đồ, chi phí;\nThích / Đổi / Chốt / Xuất", "Lập lịch tối ưu · cá nhân\n"
             "hóa trong phiên")]
    w, g = 2.75, 0.33
    for i, (ten, viec, ai) in enumerate(buoc):
        x = 0.1 + i * (w + g)
        hop(ax, x, 2.5, w, 0.75, ten, nen=XANH, vien=XANH, co=10, dam=True, mau="white")
        hop(ax, x, 1.35, w, 0.95, viec, nen="white", vien=XANH, co=8.5)
        hop(ax, x, 0.15, w, 0.95, ai, nen=CAM_NHAT, vien=CAM, co=8.5)
        if i:
            mui_ten(ax, x - g, 2.87, x, 2.87)
    ax.text(0.1, 3.45, "Người dùng làm", fontsize=8.5, color=XAM)
    luu(fig, "h3_3_luong_4_buoc.png")


def h3_tuan_tu():
    fig, ax = khung(11.5, 6.0)
    ben = [(1.0, "Người dùng\n(trình duyệt)"), (4.0, "Backend FastAPI\n(dich_vu.py)"), (7.2, "Máy chủ nhúng câu\n(e5, :8765)"),
           (10.2, "Dữ liệu vectơ\n+ TF-IDF")]
    for x, ten in ben:
        hop(ax, x - 1.0, 5.2, 2.0, 0.7, ten, nen=XANH_NHAT, vien=XANH, co=8.8, dam=True)
        ax.plot([x, x], [5.2, 0.2], color=XAM, lw=1, ls="--")
    tin = [(1.0, 4.0, 4.75, "gõ câu “tôi muốn đi biển”"),
           (4.0, 7.2, 4.15, "POST /nhung {\"cau\": …}"),
           (7.2, 7.2, 3.55, "thêm tiền tố “query: ” + mã hóa"),
           (7.2, 4.0, 2.95, "{\"vec\": [768 số]}"),
           (4.0, 10.2, 2.35, "cos với vectơ địa điểm; cos TF-IDF"),
           (10.2, 4.0, 1.75, "điểm hai nhánh"),
           (4.0, 4.0, 1.15, "z-score, kết hợp α, xếp vùng"),
           (4.0, 1.0, 0.55, "hiển thị vùng / địa điểm phù hợp")]
    for x1, x2, y, chu in tin:
        if x1 == x2:
            ax.annotate("", (x1 + 0.05, y - 0.22), (x1 + 0.05, y), arrowprops=dict(
                arrowstyle="-|>", color=CAM, lw=1.2, connectionstyle="arc3,rad=-1.6"))
            ax.text(x1 + 0.45, y - 0.1, chu, fontsize=8.5, color=CHU, va="center")
        else:
            ax.annotate("", (x2, y), (x1, y), arrowprops=dict(arrowstyle="-|>", color=CAM if x2 > x1 else XAM, lw=1.3,
                                                             ls="-" if x2 > x1 else "--"))
            ax.text((x1 + x2) / 2, y + 0.07, chu, ha="center", va="bottom", fontsize=8.5, color=CHU)
    luu(fig, "h3_4_tuan_tu_tim_theo_cau.png")


def h3_lap_lich():
    fig, ax = khung(10.5, 8.7)
    cx = 4.0
    hop(ax, cx - 2.6, 7.75, 5.2, 0.75, "Yêu cầu: vùng, số ngày, số người, ngân sách, hạng khách sạn,\nmức ăn, sở thích, "
        "điểm bắt buộc / không muốn ghé", nen=XANH, vien=XANH, co=8, mau="white")
    hop(ax, cx - 2.6, 6.55, 5.2, 0.75, "Chi phí cố định = phòng (số đêm × số phòng × giá)\n+ ăn uống (số ngày × số người "
        "× mức ăn)", nen=XANH_NHAT, vien=XANH, co=8.5)
    thoi(ax, cx, 5.45, 4.2, 0.95, "Còn lại = ngân sách − cố định\n− dự phòng  ≥ 0 ?", co=8.5)
    hop(ax, 7.4, 5.1, 3.0, 0.7, "Báo không khả thi,\ngợi ý hạ hạng khách sạn", nen=CAM_NHAT, vien=CAM, co=8.3)
    hop(ax, cx - 2.6, 3.7, 5.2, 0.9, "Điểm thưởng mỗi địa điểm = mô hình hành vi + độ phổ biến\n× hệ số sở thích × hệ số "
        "cá nhân hóa", nen=XANH_NHAT, vien=XANH, co=8.5)
    hop(ax, cx - 2.6, 2.3, 5.2, 0.95, "Mỗi ngày: OR-Tools chọn điểm tối đa tổng điểm thưởng\nràng buộc thời gian (giờ mở "
        "cửa, di chuyển, nghỉ)\nvà chi phí (vé + taxi ≤ trần chi phí của ngày)", nen=XANH_NHAT, vien=XANH, co=8.3)
    hop(ax, cx - 2.6, 1.1, 5.2, 0.75, "Cộng dồn tiền chưa dùng sang ngày sau;\nlặp đến ngày cuối", nen=XAM_NHAT,
        vien=XAM, co=8.5)
    hop(ax, cx - 2.6, 0.05, 5.2, 0.6, "Lịch từng ngày + bảng chi phí (tổng ≤ ngân sách)", nen=XANH, vien=XANH, co=8.8,
        dam=True, mau="white")
    mui_ten(ax, cx, 7.75, cx, 7.3)
    mui_ten(ax, cx, 6.55, cx, 5.93)
    mui_ten(ax, cx + 2.1, 5.45, 7.4, 5.45)
    ax.text(cx + 2.25, 5.55, "Không", fontsize=8.5, color=XAM)
    mui_ten(ax, cx, 4.97, cx, 4.6)
    ax.text(cx + 0.12, 4.85, "Có", fontsize=8.5, color=XAM)
    mui_ten(ax, cx, 3.7, cx, 3.25)
    mui_ten(ax, cx, 2.3, cx, 1.85)
    mui_ten(ax, cx, 1.1, cx, 0.65)
    luu(fig, "h3_5_luu_do_lap_lich.png")


def h3_csdl():
    fig, ax = khung(11.5, 4.4)
    bang = [(0.1, "phien", ["ma_phien (khóa)", "t_bat_dau", "dong_y"]),
            (3.3, "su_kien", ["id (khóa)", "ma_phien", "t, loai", "ma_lich, ten, vung", "hang, ngay, thu_tu",
                              "du_lieu (JSON)"]),
            (6.7, "khao_sat", ["ma_phien", "t", "sus_1 … sus_10", "hai_long, hop_so_thich", "hop_ngan_sach, se_dung",
                               "cau_mong_muon, gop_y"]),
            (9.6, "ho_so", ["ma_nguoi (khóa)", "t", "du_lieu (JSON)"])]
    for x, ten, cot in bang:
        h = 0.42 * len(cot)
        y0 = 3.55 - h
        hop(ax, x, 3.55, 1.8 if ten in ("phien", "ho_so") else 2.6, 0.55, ten, nen=XANH, vien=XANH, co=9.5, dam=True,
            mau="white")
        w = 1.8 if ten in ("phien", "ho_so") else 2.6
        ax.add_patch(plt.Rectangle((x, y0), w, h, fc="white", ec=XANH, lw=1.1))
        for i, c in enumerate(cot):
            ax.text(x + 0.1, 3.55 - 0.21 - i * 0.42, c, fontsize=8.3, color=CHU, va="center")
    mui_ten(ax, 1.9, 3.3, 3.3, 3.3)
    ax.text(2.6, 3.4, "1 – n", ha="center", fontsize=8.5, color=XAM)
    ax.plot([1.0, 1.0, 6.7], [2.28, 0.45, 0.45], color=XAM, lw=1.1)
    ax.annotate("", (7.4, 1.05), (7.4, 0.45), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1.1))
    ax.plot([6.7, 7.4], [0.45, 0.45], color=XAM, lw=1.1)
    ax.text(4.0, 0.52, "1 – 1 (theo ma_phien)", fontsize=8.5, color=XAM)
    luu(fig, "h3_6_co_so_du_lieu.png")


def h3_tro_ly_ai():
    """Quy trinh tro ly AI (web/backend/tro_ly_ai.py, cap nhat 04/12/2026): chon cong cu theo cau, may chu goi truoc khi
    can, vong lap tac tu goi cong cu = chuc nang san co (18 cong cu, 11 quy tac, 8 tin gan nhat), soat so gia + ten tinh."""
    fig, ax = khung(12.6, 7.0)
    hop(ax, 0.1, 5.6, 2.4, 1.1, "Người dùng\nô nhập trang chính\nhoặc khung chat nổi", nen=XAM_NHAT, vien=XAM, co=8.6)
    hop(ax, 3.0, 5.6, 2.4, 1.1, "POST /api/chat\ncâu + tối đa 8 tin gần nhất\nchọn công cụ theo câu", nen=XANH_NHAT,
        vien=XANH, co=8.4)
    hop(ax, 5.9, 5.6, 2.9, 1.1, "Vòng lặp tác tử (tro_ly_ai.py)\nmáy chủ gọi trước công cụ\nkhi cần; tối đa 6 lượt gọi",
        nen=XANH_NHAT, vien=XANH, co=8.4, dam=True)
    hop(ax, 9.6, 5.6, 2.9, 1.1, "Mô hình ngôn ngữ (mặc định\nGroq – gpt-oss-120b)\nchỉ dẫn 11 quy tắc +\ncác công cụ đã chọn",
        nen=CAM_NHAT, vien=CAM, co=8.2)
    for x1, x2 in ((2.5, 3.0), (5.4, 5.9), (8.8, 9.6)):
        mui_ten(ax, x1, 6.4, x2, 6.4)
        ax.annotate("", (x1, 5.85), (x2, 5.85), arrowprops=dict(arrowstyle="-|>", color=XAM, lw=1.1, ls="--",
                                                                shrinkA=2, shrinkB=2))
    ax.text(9.2, 6.48, "tin nhắn", ha="center", fontsize=7.6, color=XAM)
    ax.text(9.2, 5.6, "gọi công cụ /\ntrả lời", ha="center", va="top", fontsize=7.6, color=XAM)
    ax.text(2.75, 5.6, "trả lời\n+ thẻ", ha="center", va="top", fontsize=7.6, color=XAM)
    # cong cu = chuc nang san co (18 cong cu, 5 nhom)
    ax.text(2.8, 2.3, "Công cụ = chức năng sẵn có của ứng dụng + 3 công cụ tra web (chỉ đọc; lưu lịch vào tài khoản "
            "chỉ khi đã đăng nhập)", fontsize=8.5, color=CHU, style="italic")
    cc = ["Gợi ý nơi đi\ntim_diem_den\nthang_nen_di\ndi_dau_gan",
          "Địa điểm\nthong_tin_dia_diem\nchi_tiet_dia_diem\nquanh_dia_diem",
          "Chi phí, thời tiết,\nlễ hội, đặc sản\nchi_phi_vung, thoi_tiet\nle_hoi, qua_dac_san",
          "Lịch\nlap_lich, lich_dang_xem\nsua_lich, hoan_tac\nluu_lich",
          "Web (chưa kiểm chứng)\ntra_gia_web\ntim_web\nlich_dien"]
    w = (9.7 - 0.15 * (len(cc) - 1)) / len(cc)
    for i, chu in enumerate(cc):
        hop(ax, 2.8 + i * (w + 0.15), 2.6, w, 1.4, chu, nen="white", vien=XANH, co=7.8)
    mui_ten(ax, 6.9, 5.6, 6.9, 4.05)
    ax.text(6.8, 4.8, "chạy công cụ", ha="right", va="center", fontsize=7.6, color=XAM)
    mui_ten(ax, 8.0, 4.05, 8.0, 5.6)
    ax.text(8.1, 4.8, "kết quả JSON (tên địa điểm\nđổi sang tiếng Việt, ≤ 6.000 ký tự)", ha="left", va="center",
            fontsize=7.6, color=XAM)
    # ket qua tren giao dien
    mui_ten(ax, 1.3, 5.6, 1.3, 2.05)
    hop(ax, 0.1, 0.55, 3.9, 1.45, "Câu trả lời ngắn + thẻ bấm được;\nmáy chủ soát lại: giá không có trong\ndữ liệu vừa tra "
        "→ cảnh báo,\ntên tỉnh sai → sửa theo dữ liệu", nen=XANH_NHAT, vien=XANH, co=8.2)
    mui_ten(ax, 4.0, 1.27, 4.3, 1.27)
    hop(ax, 4.3, 0.55, 3.9, 1.45, "Thẻ vùng → Khám phá, bước 2\nThẻ lịch → lịch đầy đủ dưới trang\n(Đổi / Bỏ / Lưu / "
        "xuất .ics\nnhư lịch thường)", nen=XANH_NHAT, vien=XANH, co=8.2)
    ax.add_patch(plt.Rectangle((8.5, 0.55), 4.0, 1.45, fc="white", ec=CAM, lw=1.2, ls="--"))
    ax.text(10.5, 1.27, "Dự phòng: nhà cung cấp dự phòng (tùy chọn);\nthiếu khóa, lỗi mạng, hết hạn mức → câu\nlập lịch "
            "đi thẳng bộ hiểu câu + lập lịch;\nhết hạn mức ngày → báo số phút chờ", ha="center", va="center",
            fontsize=8.2, color=CHU, linespacing=1.35)
    luu(fig, "h3_7_tro_ly_ai.png")


if __name__ == "__main__":
    h3_tro_ly_ai()
    h3_use_case()
    h3_kien_truc()
    h3_luong_4_buoc()
    h3_tuan_tu()
    h3_lap_lich()
    h3_csdl()

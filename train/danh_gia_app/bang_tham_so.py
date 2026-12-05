import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
BANG THAM SO CUA BO LAP LICH (tu doc lap_lich_vn.py) -> results/bang_tham_so.md: ten, gia tri, y nghia (chu thich trong
code) va NGUON GOC cua tung tham so (phan loai tay, trung thuc):
  hoc   : hoc tu du lieu (luu trong models/, khong phai hang so trong code - liet ke rieng o cuoi)
  chon_B: chon bang luoi tren tap B (quy trinh A / B / C, danh_gia_thuc_te.py --tap B)
  val   : chon tren validation o thi nghiem khac
  nguon : co nguon tham khao (gia, quy dinh, toa do)
  quy_uoc: quy uoc / hang so vat ly / thoi gian sinh hoat
  tu_dat: TU DAT theo cam nhan -> can phan tich do nhay (thong_ke_do_nhay)
  khac  : danh sach, nhan hien thi, cau hinh pham vi
CHAY: python bang_tham_so.py
"""
import os
import re

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
NGUON_GOC = {
    "chon_B": ["W_CUNG_NGAY", "W_VUOT_KM", "W_KM", "W_HANH_VI", "HE_SO_KHONG_TOUR", "NGUONG_GIA_TRI", "PHAT_DIEM_THEM",
               "MU_THOI_LUONG", "SOLVER_MS", "CHIEN_LUOC_DAU", "META"],
    "val": ["ALPHA"],
    "nguon": ["THUE_XE_MAY", "XANG_XE_MAY_KM", "NGUOI_MOI_XE_MAY", "XE_RIENG_NGAY", "XE_RIENG_KM", "DIEM_DEN_VE",
              "CO_XE_TUYEN"],
    "du_phong": ["THANG_MUA_MUA", "THANG_NANG", "DUONG_VONG"],
    "quy_uoc": ["NGUONG_NANG_NONG", "MUC_MUA_CANH_BAO", "DI_BO_TOI_DA_KM", "TOC_DO_DI_BO", "BUA", "SO_LOI_GIAI", "GUI_DO_PHUT",
                "GIO_KHOI_HANH", "TU_DO_PHUT", "LAP_TRONG_PHUT"],
    "tu_dat": ["HE_SO_SO_THICH", "TRONG_SO_COSINE", "DU_PHONG", "HE_SO_DIEM_PHU",
               "HE_SO_NGAY_KHONG_SU_KIEN", "HE_SO_TRONG_NHA_MUA_MUA", "DIEM_THEM_TOI_DA",
               "MOT_LOAI_MOI_NGAY", "XA_TRUNG_TAM_KM", "THE_DIA_DIEM", "DOC_BAC", "BIEN_TRANH", "TRANH_NANG_TRUA",
               "NGUONG_BU", "SO_DIEM_XUAT_PHAT", "HE_SO_KHAC_KHU", "TRON_NGAY_PHUT", "HE_SO_TRAN_NGAY",
               "KHU_O", "TREN_DUONG_DN_HUE", "NHOM_TRONG_NHA", "HE_SO_XE_7_CHO"],
}
TEN_LOAI = {"chon_B": "Chọn trên tập B", "val": "Chọn trên validation", "nguon": "Có nguồn tham khảo",
            "quy_uoc": "Quy ước / vật lý", "tu_dat": "**Tự đặt** (cần phân tích độ nhạy)",
            "du_phong": "Dự phòng (chỉ dùng khi thiếu dữ liệu thật OSRM / Open-Meteo)", "khac": "Danh sách / hiển thị"}
HOC = [("Ma trận độ hợp nhau trong ngày s(a, b)", "NPMI có co rút, 614 ngày tour + 451 ngày YFCC",
        "train/huong1_hanh_vi/hoc_cung_ngay.py → models/cung_ngay.npz"),
       ("Trần km / ngày theo vùng", "phân vị 80 (chọn trên B) km ĐƯỜNG BỘ giữa các điểm của ngày tour 1 vùng", "như trên (km_<vùng>)"),
       ("Mô hình hành vi (LightGBM LambdaMART)", "điểm kế tiếp, 19 đặc trưng; siêu tham số chọn trên val (toi_uu_lgbm.md)", "models/lgbm_hanh_vi_app.txt"),
       ("Mức nổi tiếng", "log số ngày tour / số người YFCC, lấy lớn hơn", "tính khi nạp (tinh_noi_tieng)"),
       ("Nhúng câu PhoBERT + reranker", "hướng 2 – cosine với câu người dùng", "models/nhung_phobert_ba_vung_v2"),
       ("Khung giờ buổi tối, thời lượng, điểm cha – con", "học / tổng hợp từ câu tour + tay", "ung_dung/dieu_chinh_dia_diem.csv"),
       ("Hiểu câu (gán nhãn cụm, mỗi người / tổng, nhóm sở thích)", "Logistic Regression trên 10.000 câu sinh",
        "ung_dung/mo_hinh_hieu_cau.joblib"),
       ("Quãng đường đường bộ giữa 206 tọa độ + hệ số vòng theo khoảng cách", "OSRM (OpenStreetMap), 10/2026",
        "thu_thap/osrm_ma_tran.py → ung_dung/du_lieu_osrm.npz"),
       ("Mức mưa to / nắng nóng theo vùng và tháng", "Open-Meteo / ERA5 2015–2024 (ngày)",
        "thu_thap/khi_hau_open_meteo.py → ung_dung/khi_hau_thang.csv")]


def main():
    s = open(os.path.join(HERE, "lap_lich_vn.py"), encoding="utf-8").read().split("\n")
    loai_cua = {t: l for l, ds in NGUON_GOC.items() for t in ds}
    dong = ["# Bảng tham số bộ lập lịch (`ung_dung/lap_lich_vn.py`)", "",
            "Sinh tự động bằng `train/danh_gia_app/bang_tham_so.py` (giá trị và ý nghĩa đọc từ mã; nguồn gốc phân loại tay).", "",
            "| Tham số | Giá trị | Ý nghĩa (chú thích trong mã) | Nguồn gốc |", "|---|---|---|---|"]
    dem = {}
    for i, l in enumerate(s):
        m = re.match(r"^([A-Z][A-Z0-9_]{2,}) = (.*)$", l)
        if not m or m.group(1) in ("GOC",):
            continue
        ten, con = m.group(1), m.group(2)
        gt, _, cmt = con.partition("  #")
        j = i + 1
        while j < len(s) and re.match(r"^\s{20,}#", s[j]):
            cmt += " " + s[j].strip().lstrip("#").strip()
            j += 1
        gt = gt.strip()
        if len(gt) > 60:
            gt = gt[:57] + "…"
        loai = loai_cua.get(ten, "khac")
        dem[loai] = dem.get(loai, 0) + 1
        dong.append(f"| `{ten}` | `{gt.replace('|', '¦')}` | {cmt.strip().lstrip('#').strip().replace('|', '¦')} | {TEN_LOAI[loai]} |")
    dong += ["", "**Tổng hợp:** " + ", ".join(f"{TEN_LOAI[k].replace('**', '')}: {v}" for k, v in sorted(dem.items())), "",
             "## Thành phần học từ dữ liệu (không phải hằng số trong mã)", "", "| Thành phần | Cách học | Lưu ở |",
             "|---|---|---|"] + [f"| {a} | {b} | `{c}` |" for a, b, c in HOC]
    f = os.path.join(os.path.dirname(HERE), "results", "bang_tham_so.md")
    open(f, "w", encoding="utf-8").write("\n".join(dong) + "\n")
    print(f, dem)


if __name__ == "__main__":
    main()

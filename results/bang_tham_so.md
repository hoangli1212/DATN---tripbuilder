# Bảng tham số bộ lập lịch (`ung_dung/lap_lich_vn.py`)

Sinh tự động bằng `train/danh_gia_app/bang_tham_so.py` (giá trị và ý nghĩa đọc từ mã; nguồn gốc phân loại tay).

| Tham số | Giá trị | Ý nghĩa (chú thích trong mã) | Nguồn gốc |
|---|---|---|---|
| `DUONG_VONG` | `1.3` | chi con dung khi KHONG co du_lieu_osrm.npz (xem km_duong) | Dự phòng (chỉ dùng khi thiếu dữ liệu thật OSRM / Open-Meteo) |
| `DI_BO_TOI_DA_KM` | `1.0` |  | Quy ước / vật lý |
| `TOC_DO_DI_BO` | `4.5` |  | Quy ước / vật lý |
| `HE_SO_SO_THICH` | `{0: 0.2, 1: 1.0, 2: 2.5}` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `TRONG_SO_COSINE` | `0.5` | huong 2: trong so do tuong dong cosine voi cau nguoi dung (khi co) | **Tự đặt** (cần phân tích độ nhạy) |
| `ALPHA` | `0.75` | chon tren validation trong tour_lich_trinh.py (5/5 seed chon 0.75) | Chọn trên validation |
| `DU_PHONG` | `0.05` | giu lai 5% ngan sach phong phat sinh | **Tự đặt** (cần phân tích độ nhạy) |
| `NHOM` | `["Di tích lịch sử", "Bảo tàng & nghệ thuật", "Đền, chùa &…` |  | Danh sách / hiển thị |
| `HANG_KS` | `{"tiet_kiem": "Tiết kiệm", "3sao": "3 sao", "4_5sao": "4–…` |  | Danh sách / hiển thị |
| `MUC_AN` | `{"tiet_kiem": "Bình dân", "trung_binh": "Trung bình", "ca…` |  | Danh sách / hiển thị |
| `TEN_THU` | `["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Th…` |  | Danh sách / hiển thị |
| `THU` | `{"T2": 0, "T3": 1, "T4": 2, "T5": 3, "T6": 4, "T7": 5, "C…` |  | Danh sách / hiển thị |
| `BUA` | `{"trua": dict(ten="Ăn trưa", som=11 * 60, muon=14 * 60, p…` |  | Quy ước / vật lý |
| `SOLVER_MS` | `500` | CHON TREN TAP B (results/toi_uu_bo_giai.md): GLS hoi tu truoc 500 ms - 500 / 1000 / 1500 / 3000 ms cho CUNG loi giai; 500 ms nhanh hon 2,7 lan | Chọn trên tập B |
| `CHIEN_LUOC_DAU` | `"PARALLEL_CHEAPEST_INSERTION"` | chon tren B: tong thuong +0,06 (KTC 95% > 0) so voi PATH_CHEAPEST_ARC | Chọn trên tập B |
| `META` | `"GUIDED_LOCAL_SEARCH"` | chon tren B: hon SIMULATED_ANNEALING (giong tour 0,540 / 0,522), TABU (thuong -0,022) | Chọn trên tập B |
| `SO_LOI_GIAI` | `0` | > 0: dung OR-Tools sau N loi giai (tat dinh) thay vi theo thoi gian | Quy ước / vật lý |
| `W_HANH_VI` | `0.5` | thuong = W * diem mo hinh hanh vi + (1 - W) * muc noi tieng (log so nguoi / doan ghe) | Chọn trên tập B |
| `HE_SO_KHONG_TOUR` | `0.25` | diem chua tung co trong lich trinh tour nao (chi anh YFCC chup khi di qua) | Chọn trên tập B |
| `HE_SO_DIEM_PHU` | `0.35` | diem chua tung co ai ghe (YFCC + tour) -> giam thuong (tranh "lap cho") | **Tự đặt** (cần phân tích độ nhạy) |
| `MU_THOI_LUONG` | `0.5` | CHON TREN B (luoi 3x3 voi PHAT_DIEM_THEM, results/luoi_phat_thoi_luong.md); thuong x (phut / 60) ^ mu: diem lon ton thoi gian (Ba Na, Dai Noi) khong thua 6 diem le 15 phut | Chọn trên tập B |
| `SU_KIEN_AM` | `{"Phố cổ Hội An": (14, "Đêm phố cổ (14 âm lịch): tắt đèn …` |  | Danh sách / hiển thị |
| `HE_SO_NGAY_KHONG_SU_KIEN` | `0.5` | vd cau Rong ngay thuong (khong phun lua) -> thuong x 0,5 | **Tự đặt** (cần phân tích độ nhạy) |
| `THANG_MUA_MUA` | `(9, 10, 11, 12)` | CHI DUNG KHI THIEU khi_hau_thang.csv; co du lieu -> muc_mua(vung, thang) lien tuc | Dự phòng (chỉ dùng khi thiếu dữ liệu thật OSRM / Open-Meteo) |
| `NGUONG_NANG_NONG` | `0.10` | >= 10% so ngay (~3 ngay / thang) nang nong -> tranh trua ngoai troi (quy uoc) | Quy ước / vật lý |
| `MUC_MUA_CANH_BAO` | `0.5` | muc_mua >= 0,5 -> canh bao mua mua bao (thang 10-12); 0,25-0,5 -> luu y nhe | Quy ước / vật lý |
| `HE_SO_TRONG_NHA_MUA_MUA` | `1.3` | bao tang (trong nha) uu tien hon trong mua mua | **Tự đặt** (cần phân tích độ nhạy) |
| `DIEM_THEM_TOI_DA` | `2` | gioi han so diem / ngay la MEM: duoc them toi da 2 diem neu con thoi gian ... | **Tự đặt** (cần phân tích độ nhạy) |
| `PHAT_DIEM_THEM` | `0.5` | CHON TREN B (luoi 3x3) ... diem thu 5, 6 bi phat 0,5 (thang thuong: diem tot nhat ngay = 1) -> chi them diem du gia tri | Chọn trên tập B |
| `MOT_LOAI_MOI_NGAY` | `{"chợ đêm": r"chợ đêm", "bãi biển": r"^(biển¦bãi biển¦bãi…` | toi da 1 / ngay | **Tự đặt** (cần phân tích độ nhạy) |
| `TU_DO_PHUT` | `45` | khoang trong >= 45 phut -> danh dau "thoi gian tu do" tren lich | Quy ước / vật lý |
| `THUE_XE_MAY` | `130_000` | dong / xe / ngay: Da Nang 100-150k (muaban.net bang gia Hai Chau T9/2026), Hue 120-150k | Có nguồn tham khảo |
| `XANG_XE_MAY_KM` | `600` | dong / km / xe (khoang 2 l / 100 km) | Có nguồn tham khảo |
| `NGUOI_MOI_XE_MAY` | `2` |  | Có nguồn tham khảo |
| `XE_RIENG_NGAY` | `500_000` | dong / xe 4 cho / ngay toi thieu: Da Nang - Hoi An khu hoi 500k, - Ba Na 550k | Có nguồn tham khảo |
| `XE_BUYT_DN_HA` | `(20_000, 35_000, "5:45–18:00")` | xe buyt lien tinh Da Nang - Hoi An (tuyen LK02): 20-35 nghin / nguoi / luot, 15-30 phut / chuyen (sunparadiseland.com 2025; sggp.org.vn; baomoi.com) | Danh sách / hiển thị |
| `XE_RIENG_KM` | `9_000` | dong / km (tuyen dai ~10.000 d / km) -> chi phi ngay = max(toi thieu, km x gia km) | Có nguồn tham khảo |
| `HE_SO_XE_7_CHO` | `1.15` | xe 7 cho (5-7 nguoi): 650k so voi 550k | **Tự đặt** (cần phân tích độ nhạy) |
| `TEN_PHUONG_TIEN` | `{"taxi": "taxi", "xe_may": "xe máy", "xe_rieng": "xe riêng"}` |  | Danh sách / hiển thị |
| `KHU_O` | `{"da_nang_hoi_an": [("Đà Nẵng", None), ("Hội An", "Phố cổ…` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `DIEM_DEN_VE` | `{"san_bay_da_nang": ("Sân bay Đà Nẵng", 16.0544, 108.2022…` |  | Có nguồn tham khảo |
| `XA_TRUNG_TAM_KM` | `15` | diem cach khach san trung tam vung > 15 km: it taxi quay dau -> chang DON tinh nhu xe chay tu trung tam ra (cuoc GrabCar theo km) - uoc luong, chua co nguon phi cho | **Tự đặt** (cần phân tích độ nhạy) |
| `THE_DIA_DIEM` | `(("nui", r"(núi¦đèo¦bán đảo¦vườn quốc gia¦bà nà¦ngũ hành …` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `DOC_BAC` | `("Lăng Khải Định", "Ngũ Hành Sơn")` | nhieu bac thang / leo doc -> giam uu tien khi di thong tha | **Tự đặt** (cần phân tích độ nhạy) |
| `NGUONG_GIA_TRI` | `0.55` | diem CHUA TUNG CO TRONG TOUR va thuong < 55% diem thu 10 cua VUNG -> khong xep (chi goi y lap khoang trong); ap cho moi diem thi lam hut diem phai di (tap B) | Chọn trên tập B |
| `BIEN_TRANH` | `(10 * 60, 15 * 60)` | bai bien: tam sang som hoac chieu, khong xep cham 10:00-15:00 | **Tự đặt** (cần phân tích độ nhạy) |
| `GUI_DO_PHUT` | `20` | ghe khach san gui hanh ly (ngay den / ngay doi khu khi di taxi, xe may) | Quy ước / vật lý |
| `TRANH_NANG_TRUA` | `("Thánh địa Mỹ Sơn", "Lăng Khải Định", "Lăng Tự Đức", "Lă…` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `CO_XE_TUYEN` | `("Sun World Bà Nà Hills",)` | co dich vu xe tuyen Da Nang <-> Ba Na (Grab) -> khong tinh xe ra don | Có nguồn tham khảo |
| `W_CUNG_NGAY` | `0.3` | chon tren tap B (chia A / B / C can so ngay): 0,3 > 0,45 > 0,6 ve giong tour (co y nghia) | Chọn trên tập B |
| `SO_DIEM_XUAT_PHAT` | `10` | dau ngay: trung binh diem hanh vi khi xuat phat tu 10 diem pho bien nhat | **Tự đặt** (cần phân tích độ nhạy) |
| `W_VUOT_KM` | `0.01` | moi km VUOT tran km / ngay (hoc tu tour) bi phat 0,01 (thang thuong 1e6); chon tren tap B | Chọn trên tập B |
| `W_KM` | `0.001` | phat theo km moi chang (thang thuong 1e6): rat nho, chu yeu SAP THU TU tranh zic zac; muc 0,005-0,01 lam giam phu diem phai di tren tap B (75% so voi 80%) nen khong dung | Chọn trên tập B |
| `NGUONG_BU` | `0.3` | diem co thuong < 30% diem tot nhat chi duoc bu mot phan (khong thanh diem "lap cho") | **Tự đặt** (cần phân tích độ nhạy) |
| `THANG_NANG` | `(4, 5, 6, 7, 8)` | CHI DUNG KHI THIEU khi_hau_thang.csv (xem nang_nong) | Dự phòng (chỉ dùng khi thiếu dữ liệu thật OSRM / Open-Meteo) |
| `LAP_TRONG_PHUT` | `120` | khoang trong >= 2 gio -> goi y diem gan do (khong bat buoc, ghi ro gia) | Quy ước / vật lý |
| `NHOM_TRONG_NHA` | `("Bảo tàng & nghệ thuật", "Chợ & mua sắm")` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `TREN_DUONG_DN_HUE` | `("Đèo Hải Vân", "Vịnh Lăng Cô")` |  | **Tự đặt** (cần phân tích độ nhạy) |
| `HE_SO_KHAC_KHU` | `0.2` | diem gan khach san khu KIA hon -> thuong x 0,2 (van chon duoc neu rat dang di) | **Tự đặt** (cần phân tích độ nhạy) |
| `TRON_NGAY_PHUT` | `300` | diem >= 300 phut (Ba Na, Cu Lao Cham, Bach Ma) = di TRON NGAY, an trua trong khu | **Tự đặt** (cần phân tích độ nhạy) |
| `HE_SO_TRAN_NGAY` | `2.0` | 1 ngay duoc chi toi 2 x muc trung binh con lai (ngay di Ba Na ve dat); TONG chuyen van khong vuot ngan sach vi tien da chi tru dan sau moi ngay | **Tự đặt** (cần phân tích độ nhạy) |
| `CHI_BA_VUNG` | `True` | tap trung 3 vung chinh: Da Nang - Hoi An, Hue (ung_dung/dia_diem_ba_vung.csv) | Danh sách / hiển thị |
| `VUNG_CHINH` | `["da_nang_hoi_an", "hue"]` |  | Danh sách / hiển thị |
| `DAO_VN` | `{"phu_quoc", "con_dao"}` |  | Danh sách / hiển thị |
| `GIO_KHOI_HANH` | `7 * 60 + 30` | ngay chuyen tinh: roi khach san cu luc 7:30 sau bua sang | Quy ước / vật lý |

**Tổng hợp:** Chọn trên tập B: 11, Dự phòng (chỉ dùng khi thiếu dữ liệu thật OSRM / Open-Meteo): 3, Danh sách / hiển thị: 11, Có nguồn tham khảo: 7, Quy ước / vật lý: 10, Tự đặt (cần phân tích độ nhạy): 22, Chọn trên validation: 1

## Thành phần học từ dữ liệu (không phải hằng số trong mã)

| Thành phần | Cách học | Lưu ở |
|---|---|---|
| Ma trận độ hợp nhau trong ngày s(a, b) | NPMI có co rút, 614 ngày tour + 451 ngày YFCC | `train/huong1_hanh_vi/hoc_cung_ngay.py → models/cung_ngay.npz` |
| Trần km / ngày theo vùng | phân vị 80 (chọn trên B) km ĐƯỜNG BỘ giữa các điểm của ngày tour 1 vùng | `như trên (km_<vùng>)` |
| Mô hình hành vi (LightGBM LambdaMART) | điểm kế tiếp, 19 đặc trưng; siêu tham số chọn trên val (toi_uu_lgbm.md) | `models/lgbm_hanh_vi_app.txt` |
| Mức nổi tiếng | log số ngày tour / số người YFCC, lấy lớn hơn | `tính khi nạp (tinh_noi_tieng)` |
| Nhúng câu PhoBERT + reranker | hướng 2 – cosine với câu người dùng | `models/nhung_phobert_ba_vung_v2` |
| Khung giờ buổi tối, thời lượng, điểm cha – con | học / tổng hợp từ câu tour + tay | `ung_dung/dieu_chinh_dia_diem.csv` |
| Hiểu câu (gán nhãn cụm, mỗi người / tổng, nhóm sở thích) | Logistic Regression trên 10.000 câu sinh | `ung_dung/mo_hinh_hieu_cau.joblib` |
| Quãng đường đường bộ giữa 206 tọa độ + hệ số vòng theo khoảng cách | OSRM (OpenStreetMap), 10/2026 | `thu_thap/osrm_ma_tran.py → ung_dung/du_lieu_osrm.npz` |
| Mức mưa to / nắng nóng theo vùng và tháng | Open-Meteo / ERA5 2015–2024 (ngày) | `thu_thap/khi_hau_open_meteo.py → ung_dung/khi_hau_thang.csv` |

# Lập lịch tuần tự (chấm điểm động) ở mức cả ứng dụng – toàn quốc

**Cách làm** (`ung_dung/lap_lich_vn.py`: `lap_ngay`, `diem_dong`): giải 1 ngày như cũ (OR-Tools, mọi ràng buộc giờ, km, ngân sách, an toàn), rồi **chấm lại** điểm mô hình hành vi theo ngữ cảnh lịch vừa lập – điểm ở vị trí j dùng tiền tố j điểm trước nó, điểm chưa chọn được chấm là "điểm tiếp theo" sau cả lịch – trộn với điểm tĩnh theo λ, **giải lại**; lặp tối đa T vòng (dừng khi lịch không đổi).

**Đánh giá** (`train/danh_gia_app/danh_gia_toan_quoc_app.py`): như `danh_gia_toan_quoc_app.md` – lịch 2 và 3 ngày, 3 kiểu sở thích, tháng 6, so với ngày tour thật. Chọn (T, λ) trên **B** (học từ A), **báo cáo một lần trên C** (học từ A+B). Quy tắc đặt trước: chỉ bật nếu giống tour trên B hơn cấu hình hiện tại.

## Lưới trên B

| nhãn | vong | lam | n | giong_tour | phu_phai_di | diem_ngay | km_giua_diem | ngay_it_diem | giay |
|---|---|---|---|---|---|---|---|---|---|
| tuan_tu_v2_l1.0 | 2 | 1.000 | 108 | 0.410 | 0.897 | 4.807 | 55.017 | 0.056 | 3.551 |
| tuan_tu_v1_l1.0 | 1 | 1.000 | 108 | 0.409 | 0.897 | 4.775 | 53.724 | 0.051 | 3.195 |
| tuan_tu_goc | 0 | 0.500 | 108 | 0.407 | 0.897 | 4.801 | 56.086 | 0.051 | 1.636 |
| tuan_tu_v1_l0.5 | 1 | 0.500 | 108 | 0.404 | 0.895 | 4.818 | 55.842 | 0.051 | 3.170 |
| tuan_tu_v2_l0.5 | 2 | 0.500 | 108 | 0.404 | 0.892 | 4.810 | 55.986 | 0.056 | 3.510 |

Chọn: **T = 2, λ = 1.0** (giống tour B 0.410 so với hiện tại 0.407).

## Kết quả trên C (120 lịch mỗi cấu hình)

| Cấu hình | Giống tour | Phủ phải đi | Điểm/ngày | Km giữa điểm/ngày | Ngày ≤ 1 điểm | Giây/lịch |
|---|---|---|---|---|---|---|
| Hiện tại (điểm tĩnh) | 0.443 | 0.887 | 4.772 | 48.698 | 0.021 | 5.252 |
| Chấm điểm động | 0.435 | 0.883 | 4.763 | 45.146 | 0.025 | 10.762 |
| Bỏ mô hình hành vi | 0.440 | 0.890 | 4.706 | 48.476 | 0.033 | 4.564 |
| Chỉ phổ biến + luật | 0.463 | 0.883 | 4.476 | 45.196 | 0.008 | 4.530 |

## Chênh lệch ghép cặp trên C (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0)

| So sánh | Giống tour | Phủ phải đi | Km giữa điểm |
|---|---|---|---|
| Chấm điểm động − Hiện tại (điểm tĩnh) | -0.008 [-0.018; +0.002] | -0.004 [-0.013; +0.003] | -3.551 [-5.836; -1.297]* |
| Chấm điểm động − Chỉ phổ biến + luật | -0.028 [-0.044; -0.011]* | +0.000 [-0.017; +0.017] | -0.050 [-2.836; +2.896] |
| Hiện tại (điểm tĩnh) − Chỉ phổ biến + luật | -0.020 [-0.038; -0.003]* | +0.004 [-0.012; +0.021] | +3.501 [+1.333; +5.852]* |
| Bỏ mô hình hành vi − Hiện tại (điểm tĩnh) | -0.003 [-0.014; +0.008] | +0.003 [-0.010; +0.017] | -0.222 [-2.970; +2.411] |

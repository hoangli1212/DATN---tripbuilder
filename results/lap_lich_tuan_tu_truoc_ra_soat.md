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
| Hiện tại (điểm tĩnh) | 0.435 | 0.888 | 4.681 | 54.197 | 0.067 | 1.648 |
| Chấm điểm động | 0.432 | 0.884 | 4.692 | 54.193 | 0.067 | 3.613 |
| Bỏ mô hình hành vi | 0.435 | 0.908 | 4.622 | 58.714 | 0.100 | 1.644 |
| Chỉ phổ biến + luật | 0.433 | 0.900 | 4.424 | 55.648 | 0.042 | 1.634 |

## Chênh lệch ghép cặp trên C (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0)

| So sánh | Giống tour | Phủ phải đi | Km giữa điểm |
|---|---|---|---|
| Chấm điểm động − Hiện tại (điểm tĩnh) | -0.002 [-0.010; +0.005] | -0.004 [-0.013; +0.003] | -0.004 [-1.252; +1.333] |
| Chấm điểm động − Chỉ phổ biến + luật | -0.000 [-0.014; +0.013] | -0.016 [-0.035; +0.003] | -1.455 [-4.275; +1.406] |
| Hiện tại (điểm tĩnh) − Chỉ phổ biến + luật | +0.002 [-0.010; +0.015] | -0.012 [-0.030; +0.006] | -1.451 [-4.783; +1.234] |
| Bỏ mô hình hành vi − Hiện tại (điểm tĩnh) | +0.001 [-0.013; +0.015] | +0.019 [+0.003; +0.037]* | +4.518 [+2.645; +6.612]* |
## Kết luận

- **Chấm điểm động không cải thiện lịch ở mức cả ứng dụng.** Trên B chênh +0,0025 (trong mức nhiễu); trên C −0,002 [−0,010; +0,005]. 28 % lịch thay đổi, 15 lịch giống tour hơn, 19 lịch kém hơn. Thời gian lập lịch tăng 2,2 lần (1,6 → 3,6 giây).
- **Quyết định:** giữ `SO_VONG_DONG = 0` trong app. Quy tắc đặt trước trên B chọn bật, nhưng C cho thấy mức tăng trên B là nhiễu, còn chi phí thời gian là thật.
- Kết quả này khác thí nghiệm lịch 1 ngày (`lap_lich_dong.md`: tham lam động +0,026* so với LightGBM tĩnh). Ở lịch 1 ngày, điểm thưởng chỉ có mô hình; trong app, điểm mô hình chỉ chiếm 50 % (còn lại là độ nổi tiếng), sau đó nhân với nhiều hệ số luật (thời lượng, mùa, sở thích, khu ở) và bị lọc bởi ràng buộc. Vì vậy thay đổi trong điểm mô hình hiếm khi đổi được tập điểm được chọn.
- **Đóng góp đo được của mô hình hành vi ở mức app là độ gọn của lịch, không phải độ giống tour:** bỏ mô hình làm mỗi ngày đi thêm **+4,5 km [+2,6; +6,6]*** (và tăng tỉ lệ ngày ≤ 1 điểm 6,7 % → 10 %), đổi lại phủ điểm phải đi +0,019*.
- Thước đo "giống tour" (Jaccard lớn nhất với một ngày tour) gần như bão hòa với độ phổ biến: mọi cấu hình nằm trong khoảng 0,432–0,435. Muốn thấy khác biệt do học máy cần thước đo khác (thử nghiệm người dùng so sánh mù, hoặc chỉ số đuôi dài / đa dạng).

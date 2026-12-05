# Mô hình “độ đáng đi” cho điểm chưa có tour (cold-start, nguồn mở)

Vũ trụ ứng viên: `data_vn/toan_quoc/ung_vien_mo.csv` (`xu_ly/mo_rong_danh_muc.py`) – 19482 nút ở 32 vùng (Overture + Wikidata, gộp trùng), 1111 nút có tour. Nhãn: y_chuan = log1p(số ngày tour) / log1p(max của vùng) – đúng đại lượng “mức nổi tiếng” bộ lập lịch dùng. Đặc trưng chỉ từ nguồn mở.

## Độ phủ của nguồn mở (giới hạn trên của mọi cách dùng dữ liệu mở)

- 676/1111 điểm có tour (**61%**) có mặt trong Overture hoặc Wikidata; tính theo số ngày tour: **75%**.

## Cách đánh giá

- 32 vùng chia ngẫu nhiên (seed 42): DEV 16 vùng, TEST 16 vùng.
- Chọn loại mô hình và ngưỡng **chỉ bằng bỏ-một-vùng trong DEV**; báo cáo **một lần** trên TEST (mỗi vùng TEST bị che, học trên 31 vùng còn lại), 3 seed.
- Chỉ số mỗi vùng bị che: NDCG@10 (độ lợi y_chuan), AUC (có tour / không), R-precision (K = số điểm có tour); trung bình theo vùng; chênh lệch ghép cặp theo vùng, bootstrap 2.000 lần.

## Chọn trên DEV

| kieu | tham_so | NDCG10_DEV | AUC_DEV | R_prec_DEV |
|---|---|---|---|---|
| nhi_phan | {'num_leaves': 7} | 0.487 | 0.826 | 0.388 |
| hoi_quy | {'num_leaves': 7} | 0.467 | 0.804 | 0.395 |
| nhi_phan | {'num_leaves': 15} | 0.463 | 0.820 | 0.362 |
| hoi_quy | {'num_leaves': 15} | 0.459 | 0.793 | 0.352 |
| hoi_quy | {'num_leaves': 31, 'min_child_samples': 50} | 0.459 | 0.775 | 0.349 |
| nhi_phan | {'num_leaves': 31, 'min_child_samples': 50} | 0.421 | 0.803 | 0.319 |

Chọn: **nhi_phan {'num_leaves': 7}**.

## Kết quả trên TEST (báo cáo một lần)

| cach | NDCG10 | AUC | R_prec | Chênh NDCG@10 so với trung bình theo nhóm (KTC 95%) |
|---|---|---|---|---|
| Mô hình (chọn trên DEV) | 0.494 | 0.775 | 0.352 | +0.379 [+0.291; +0.466]* |
| tổng tín hiệu (z) | 0.428 | 0.694 | 0.303 | +0.313 [+0.213; +0.419]* |
| số liên kết Wikidata | 0.408 | 0.652 | 0.278 | +0.292 [+0.198; +0.387]* |
| số bản ghi + số nguồn Overture | 0.311 | 0.574 | 0.229 | +0.196 [+0.082; +0.306]* |
| trung bình theo nhóm loại | 0.115 | 0.597 | 0.128 | – |
| ngẫu nhiên | 0.045 | 0.449 | 0.059 | -0.070 [-0.145; +0.001] |

### Theo vùng (NDCG@10)

| vung | n | so_co_tour | Mô hình (chọn trên DEV) | số liên kết Wikidata | trung bình theo nhóm loại |
|---|---|---|---|---|---|
| ca_mau | 56 | 2 | 0.591 | 0.491 | 0.410 |
| can_tho | 487 | 20 | 0.049 | 0.075 | 0.000 |
| cao_bang | 59 | 11 | 0.557 | 0.650 | 0.270 |
| cat_ba | 72 | 7 | 0.729 | 0.578 | 0.000 |
| cat_tien | 401 | 6 | 0.632 | 0.524 | 0.110 |
| da_nang_hoi_an | 1109 | 40 | 0.370 | 0.406 | 0.046 |
| ha_noi | 4425 | 59 | 0.642 | 0.638 | 0.040 |
| ha_tien | 81 | 17 | 0.306 | 0.196 | 0.060 |
| hue | 588 | 24 | 0.656 | 0.364 | 0.341 |
| ly_son | 47 | 6 | 0.292 | 0.498 | 0.150 |
| mai_chau | 163 | 7 | 0.533 | 0.046 | 0.000 |
| my_tho_ben_tre | 373 | 9 | 0.600 | 0.489 | 0.159 |
| phan_thiet | 261 | 27 | 0.358 | 0.306 | 0.075 |
| quy_nhon | 281 | 27 | 0.592 | 0.269 | 0.168 |
| tay_ninh | 296 | 9 | 0.555 | 0.589 | 0.000 |
| tphcm | 4609 | 57 | 0.438 | 0.403 | 0.012 |

## Ngưỡng đưa điểm mới vào ứng dụng

- Chọn trên DEV: ngưỡng nhỏ nhất mà ≥ 50 % nút vượt ngưỡng là điểm có tour → **0.3618** (172 nút DEV, 55% có tour).
- Kiểm tra trên TEST: 126 nút vượt ngưỡng, **47% có tour**; 18% điểm có tour của TEST vượt ngưỡng.

## Độ quan trọng đặc trưng (gain, mô hình cuối, TB 3 seed)

| index | gain |
|---|---|
| viwiki | 0.134 |
| nhom | 0.127 |
| kc_tam | 0.098 |
| an_2000 | 0.086 |
| ov_tin_cay | 0.082 |
| lien_ket | 0.071 |
| o_500 | 0.063 |
| o_2000 | 0.058 |
| mat_do_1km | 0.047 |
| so_ban_ghi_ov | 0.044 |
| an_500 | 0.038 |
| nhom_ten | 0.035 |
| du_lich_2000 | 0.030 |
| wikivoyage | 0.027 |
| du_lich_500 | 0.022 |
| wd_anh | 0.014 |
| wd_commons | 0.009 |
| ov_web | 0.009 |
| co_wd | 0.004 |
| enwiki | 0.002 |
| di_san | 0.000 |
| ov_so_nguon | 0.000 |
| wd_wikivoyage | 0.000 |

## Đưa vào ứng dụng (`xu_ly/them_dia_diem_mo_rong.py` → `ung_dung/dia_diem_app_mo_rong.csv`)

- **89 điểm hiển thị** (bộ lập lịch tự xếp) + **906 điểm ẩn** (chỉ xếp khi người dùng tìm và chọn thêm). 818 điểm cũ giữ nguyên thứ tự.
- Điều kiện hiển thị: điểm mô hình (dự đoán NGOÀI VÙNG – học trên 31 vùng còn lại) ≥ ngưỡng, **và** xác nhận ≥ 2 nguồn (Wikidata + bài Wikipedia / Overture; Overture + Wikivoyage; Overture tổng hợp ≥ 2 nhà cung cấp, tin cậy ≥ 0,8). Vùng có < 12 điểm hiển thị được lấp thêm bằng điểm đã xác nhận có điểm mô hình ≥ 0,08 (top 5 ở vùng thưa: 36 % là điểm có tour, ngẫu nhiên 14 %).
- Mức nổi tiếng dùng trong bộ lập lịch = P(được tour ghé) × 0,46 (y_chuan trung bình của điểm có tour) – mô hình cho xác suất, không phải mức nổi tiếng.
- Lọc trước khi dựng vũ trụ ứng viên: tên doanh nghiệp / trường học / sản phẩm tour; 9.172 tên đơn vị hành chính (Wikidata) – 780 nút chỉ là địa danh bị bỏ; trùng điểm có sẵn (≤ 80 m; cùng vùng ≤ 1 km và tên giống; mọi vùng ≤ 5 km và tên riêng gần trùng).
- Chế độ mặc định TẮT trong `lap_lich_vn.py` (`MO_RONG`); bật ở `web/backend/dich_vu.py`, `ung_dung/app_vn.py` → mọi script đánh giá đã báo cáo chạy y như cũ (kiểm thử hồi quy 15/15 ở cả hai chế độ).

## Hạn chế (kiểm tra bằng mắt)

- Vùng thưa nhất vẫn thưa: Lý Sơn 3 điểm hiển thị (+9 ẩn), Cà Mau 5 – giới hạn thật của dữ liệu mở.
- Mô hình đánh giá thấp một số điểm nổi tiếng ở đảo (Đỉnh Thới Lới, Hải đăng An Vĩnh – để ở trạng thái ẩn) và kém số liên kết Wikidata ở Hà Nội: ở thành phố lớn, độ nổi bật trên Wikidata là tín hiệu mạnh hơn.
- Đặc trưng quan trọng nhất là khoảng cách tới tâm vùng → thiên về điểm gần trung tâm (tour hay đi quanh trung tâm).
- Vài tên địa danh vẫn lọt bộ lọc (vd “Hớn Quản” ở Tây Ninh) – cần rà tay danh sách hiển thị.
- Giá, giờ, thời lượng của điểm mới là ước lượng theo nhóm (ghi rõ trên thẻ “🆕 từ dữ liệu mở”).

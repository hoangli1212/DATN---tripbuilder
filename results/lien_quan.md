# “Người đi điểm này cũng đi” – gợi ý liên quan (item-to-item)

Bài toán bỏ-một: mỗi hành trình thật (1 ngày tour / 1 ngày chụp ảnh) có ≥ 2 điểm app cùng vùng; lần lượt lấy 1 điểm làm truy vấn, xếp các điểm còn lại cùng vùng, đáp án = các điểm khác trong cùng hành trình. Chia theo người (cột `tap` của `hanh_trinh.csv`): đồng xuất hiện tính từ A để chọn tham số trên B; từ A+B để báo cáo **một lần** trên C.

Công thức (lọc cộng tác item-to-item kiểu Amazon – Linden, Smith & York 2003 – cộng nhúng mô tả cho điểm ít dữ liệu): `s(i,j) = C_ij / (n_i^α · n_j^(1−α)) · C_ij / (C_ij + λ) + β · cos(e_i, e_j)`.

- Truy vấn: B 3765, C 3572 (1155 hành trình ở C).
- Tham số chọn trên B: `{'alpha': 1.0, 'lam': 3.0, 'beta': 0.0}`.

## Lưới trên B (5 tốt nhất)

| alpha | lam | beta | NDCG5_B | Recall5_B |
|---|---|---|---|---|
| 1.000 | 3.000 | 0.000 | 0.610 | 0.702 |
| 1.000 | 0.000 | 0.000 | 0.610 | 0.702 |
| 1.000 | 1.000 | 0.000 | 0.610 | 0.702 |
| 1.000 | 0.000 | 0.050 | 0.603 | 0.694 |
| 1.000 | 1.000 | 0.050 | 0.603 | 0.694 |

## Kết quả trên C (báo cáo một lần)

| cach | NDCG5 | Recall5 |
|---|---|---|
| LightGBM (đặc trưng thống kê từ A) | 0.599 | 0.703 |
| P(j | i) (thống kê từ A, cùng dữ liệu với LightGBM) | 0.594 | 0.693 |
| **Lọc cộng tác + nhúng (kham_pha.py)** | 0.596 | 0.694 |
| Xác suất có điều kiện P(j | i) | 0.596 | 0.694 |
| Đồng xuất hiện thô C_ij | 0.596 | 0.695 |
| Chỉ nhúng mô tả (cos) | 0.333 | 0.409 |
| Phổ biến | 0.501 | 0.624 |
| Ngẫu nhiên | 0.143 | 0.210 |

Chênh NDCG@5 so với từng mốc (bootstrap theo hành trình, 2.000 lần, KTC 95 %):

- LightGBM (đặc trưng thống kê từ A): -0.003 [-0.009; +0.003]
- P(j | i) (thống kê từ A, cùng dữ liệu với LightGBM): +0.002 [-0.003; +0.007]
- Xác suất có điều kiện P(j | i): +0.000 [+0.000; +0.000]
- Đồng xuất hiện thô C_ij: -0.000 [-0.001; +0.000]
- Chỉ nhúng mô tả (cos): +0.263 [+0.245; +0.280] *
- Phổ biến: +0.095 [+0.080; +0.110] *
- Ngẫu nhiên: +0.453 [+0.435; +0.471] *

## LightGBM LambdaMART

Đặc trưng `['p_j_i', 'p_i_j', 'log_c_ij', 'cosine_cf', 'cos_mo_ta', 'log_n_j', 'km', 'cung_nhom', 'gia_ve_j']` tính từ thống kê tập A; train trên 70 % hành trình B, chọn tham số + dừng sớm trên 30 % còn lại (`{'num_leaves': 31, 'min_child_samples': 50}`); báo cáo trên C. Chênh NDCG@5 của LightGBM:

- so với P(j | i) (thống kê từ A, cùng dữ liệu với LightGBM): +0.005 [-0.002; +0.012]
- so với **Lọc cộng tác + nhúng (kham_pha.py)**: +0.003 [-0.003; +0.009]
- so với Phổ biến: +0.098 [+0.083; +0.113] *

Độ quan trọng đặc trưng (gain): p_j_i 0.773, log_n_j 0.079, cosine_cf 0.044, km 0.04, cos_mo_ta 0.026, log_c_ij 0.015, p_i_j 0.013, gia_ve_j 0.008, cung_nhom 0.001

**App dùng LightGBM:** không (chỉ khi hơn P(j | i) cùng dữ liệu có ý nghĩa).

Hạn chế: 77 % hành trình là tour (công ty chọn) → “đi cùng” phản ánh tuyến tour phổ biến nhiều hơn sở thích cá nhân; đáp án chỉ gồm điểm đã ghé cùng ngày (điểm hợp nhưng chưa ghé bị tính là sai).
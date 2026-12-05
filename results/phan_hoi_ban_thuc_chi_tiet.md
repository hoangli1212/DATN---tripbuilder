# Mô hình phản hồi – học từ hành vi người dùng trong app

> **DỮ LIỆU BÁN THỰC** (`mo_phong_ban_thuc.py`), **không phải người dùng thật**: sở thích lấy từ điểm người thật (hành trình tập B/C) đã ghé; cách bấm theo mô hình click đã công bố (Joachims và cộng sự 2017; Oosterhuis & de Rijke 2018). Tỉ lệ bấm Không thích, tỉ lệ chốt là giả định. Cấu hình: `du_lieu_train/toan_quoc/ban_thuc/pbm_cau_hinh.json`.

- Nhật ký: `du_lieu_train/toan_quoc/ban_thuc/pbm.db`. Mỗi lần hiển thị (lịch trình / khung gợi ý riêng) là 1 nhóm xếp hạng; nhãn 3 = Thích / Thêm, 2 = nằm trong lịch đã chốt, 1 = hiện nhưng không phản ứng, 0 = Không thích / Đổi. Đặc trưng tính từ hồ sơ chỉ gồm phản hồi **trước** lần hiển thị.
- Chia theo người (mã phiên): `{'A': {'phien': 385, 'lan_hien': 1098, 'dong': 7616}, 'B': {'phien': 134, 'lan_hien': 418, 'dong': 2867}, 'C': {'phien': 124, 'lan_hien': 391, 'dong': 2688}}`.
- Siêu tham số chọn trên B: `{'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 30}`; số cây (dừng sớm, 3 seed): [66, 59, 53].

## Lưới trên B

| num_leaves | learning_rate | min_child_samples | so_cay | NDCG5_B |
|---|---|---|---|---|
| 7 | 0.050 | 30 | 66 | 0.889 |
| 7 | 0.050 | 10 | 86 | 0.888 |
| 15 | 0.050 | 30 | 92 | 0.887 |
| 15 | 0.050 | 10 | 4 | 0.887 |

## Kết quả trên C (báo cáo một lần)

| cach | NDCG5 | Hit1 |
|---|---|---|
| **LightGBM phản hồi** | 0.878 | 0.706 |
| Thứ tự app đã hiển thị | 0.858 | 0.675 |
| Công thức cá nhân hóa hiện tại (Rocchio + Beta) | 0.858 | 0.698 |
| Phổ biến | 0.790 | 0.491 |

Chênh NDCG@5 của LightGBM so với từng mốc (bootstrap ghép cặp 2.000 lần, KTC 95%):

- Thứ tự app đã hiển thị: +0.020 [+0.012; +0.029] *
- Công thức cá nhân hóa hiện tại (Rocchio + Beta): +0.021 [+0.010; +0.032] *
- Phổ biến: +0.088 [+0.069; +0.108] *

## Theo sở thích thật (chỉ có ở dữ liệu bán thực)

Nhãn = 1 nếu người thật đã ghé điểm đó, 0 nếu không; vị trí cố định = 1 như lúc app dùng mô hình. 354/391 lần hiển thị ở C có ít nhất 1 điểm người đó đã ghé.

| cách | NDCG@5 | chênh LightGBM − cách (KTC 95%) |
|---|---|---|
| **LightGBM phản hồi** | 0.858 | |
| Thứ tự app đã hiển thị | 0.714 | +0.144 [+0.117; +0.171] * |
| Công thức cá nhân hóa hiện tại (Rocchio + Beta) | 0.759 | +0.099 [+0.075; +0.124] * |
| Phổ biến | 0.791 | +0.067 [+0.048; +0.088] * |

## Theo loại hiển thị

| loai | so_lan_hien | NDCG5_LightGBM | NDCG5_cong_thuc |
|---|---|---|---|
| hien_lich_trinh | 247 | 0.866 | 0.834 |
| hien_goi_y_rieng | 144 | 0.901 | 0.899 |

## Độ quan trọng đặc trưng (gain)

| dac_trung | gain |
|---|---|
| vi_tri | 0.563 |
| pho_bien | 0.194 |
| da_phan_hoi | 0.122 |
| giong_thich_max | 0.027 |
| loai_hien | 0.022 |
| cos_ho_so | 0.017 |
| giong_che_max | 0.016 |
| km_ks | 0.013 |
| log_he_so | 0.011 |
| log_ve | 0.008 |
| phut | 0.005 |
| so_phan_hoi | 0.004 |
| n_che_nhom | 0.001 |
| p_nhom | 0.000 |
| n_thich_nhom | 0.000 |

**Dùng trong app:** không (cần dữ liệu thật, ≥ 30 phiên ở C và hơn công thức hiện tại có ý nghĩa).
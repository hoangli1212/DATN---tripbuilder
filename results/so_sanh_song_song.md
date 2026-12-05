# Hướng 1 – So sánh nhiều mô hình xếp hạng, chạy song song (joblib)

Dữ liệu tạo một lần bằng các hàm của `train_hanh_vi_toan_quoc.py` (cùng chia A / B / C, thống kê A out-of-fold): A 9112, B 2927, C 2994 lần dự đoán. 4 tiến trình × 3 luồng CPU (XGBoost / CatBoost: 2 tiến trình vì tốn RAM; máy 7,8 GB).

## Thời gian

| Giai đoạn | Số lần train | Thời gian thực (s) | Cộng dồn nếu chạy tuần tự (s) | Nhanh hơn |
|---|---|---|---|---|
| 1 – chọn tham số trên B | 10 | 289 | 519 | ×1.8 |
| 2 – train cuối, chấm C | 24 | 380 | 783 | ×2.1 |
| Tổng (kể cả tạo dữ liệu) | 34 | 704 | | |

## Giai đoạn 1 – chọn siêu tham số trên B (seed 0)

| ho | tham_so | NDCG10_B | so_cay | giay |
|---|---|---|---|---|
| CatBoost | {'depth': 8, 'learning_rate': 0.05} | 0.6350 | 161 | 118.1000 |
| CatBoost | {'depth': 8, 'learning_rate': 0.1} | 0.6338 | 53 | 59.7000 |
| CatBoost | {'depth': 6, 'learning_rate': 0.1} | 0.6337 | 111 | 85.5000 |
| CatBoost | {'depth': 6, 'learning_rate': 0.05} | 0.6315 | 127 | 95.4000 |
| XGBoost | {'max_depth': 4, 'learning_rate': 0.1} | 0.6366 | 168 | 32.2000 |
| XGBoost | {'max_depth': 6, 'learning_rate': 0.1} | 0.6366 | 83 | 22.3000 |
| XGBoost | {'max_depth': 4, 'learning_rate': 0.05} | 0.6353 | 227 | 39.9000 |
| XGBoost | {'max_depth': 6, 'learning_rate': 0.05} | 0.6352 | 149 | 31.8000 |
| XGBoost | {'max_depth': 8, 'learning_rate': 0.05} | 0.6256 | 57 | 20.1000 |
| XGBoost | {'max_depth': 8, 'learning_rate': 0.1} | 0.6217 | 19 | 14.1000 |

Cấu hình chọn: LightGBM {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}; XGBoost {'max_depth': 4, 'learning_rate': 0.1}; CatBoost {'depth': 8, 'learning_rate': 0.05} (LightGBM: lấy từ `hanh_vi_toan_quoc_luoi.csv`).

## Giai đoạn 2 – kết quả trên C (trung bình các seed)

| ho | bien_the | so_seed | NDCG10_C | NDCG10_C_lech | Hit1_C | Hit10_C | MRR_C | so_cay | giay_moi_lan |
|---|---|---|---|---|---|---|---|---|---|
| XGBoost | day du | 5 | 0.6495 | 0.0009 | 0.4265 | 0.8924 | 0.5787 | 163.4000 | 28.3600 |
| CatBoost | day du | 5 | 0.6492 | 0.0021 | 0.4298 | 0.8904 | 0.5791 | 104.0000 | 82.8400 |
| LightGBM | day du | 5 | 0.6491 | 0.0024 | 0.4265 | 0.8936 | 0.5779 | 306.8000 | 21.7400 |
| LightGBM | khong noi dung | 3 | 0.6385 | 0.0036 | 0.4087 | 0.8843 | 0.5670 | 224.0000 | 14.8333 |
| LightGBM | chi hanh vi tap the | 3 | 0.6020 | 0.0067 | 0.3758 | 0.8469 | 0.5330 | 93.6667 | 6.3000 |
| LightGBM | khong thich nghi phien | 3 | 0.6014 | 0.0007 | 0.3821 | 0.8406 | 0.5346 | 323.6667 | 18.2667 |

Ghi chú: LightGBM ở đây chạy với số luồng giới hạn nên có thể lệch rất nhỏ so với `hanh_vi_toan_quoc.md` (thứ tự cộng số thực khác khi đổi số luồng).
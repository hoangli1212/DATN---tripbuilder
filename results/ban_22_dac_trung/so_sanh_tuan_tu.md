# Mô hình tuần tự (SASRec, GRU4Rec) so với LightGBM – gợi ý điểm tiếp theo (toàn quốc)

Cùng bài toán, cùng mẫu, cùng tập ứng viên với `hanh_vi_toan_quoc.md` (A 9112, B 2927, C 2994 lần dự đoán; trung bình 69 ứng viên). Mô hình tuần tự: `train/huong1_hanh_vi/sasrec_diem_tiep.py` (PyTorch, cuda); so sánh: `train/huong1_hanh_vi/so_sanh_tuan_tu.py`. Mọi cấu hình chọn trên B, 3 seed, **C chỉ báo cáo một lần**.

- **SASRec** (Kang & McAuley, 2018): Transformer trên chuỗi điểm đã ghé (lịch sử các ngày trước + hành trình hiện tại, tối đa 30 điểm). **GRU4Rec** (Hidasi et al., 2016): GRU trên cùng chuỗi.
- *Chỉ mã điểm*: bản gốc. *+ nội dung + khoảng cách*: nhúng điểm cộng phép chiếu của vector PhoBERT (câu tour tập A + Wikipedia), 12 thẻ, nhóm; cộng độ lệch học được theo 16 nấc log(km) từ điểm vừa ghé (ý tưởng GeoSAN / STAN).
- Hàm mất mát: cross-entropy trên đúng tập ứng viên lúc đánh giá (điểm cùng vùng chưa ghé).
- **Mô hình lai**: LightGBM 22 đặc trưng + 3 đặc trưng từ SASRec + nội dung + khoảng cách (điểm, xác suất softmax, log hạng trong lần dự đoán). Trên A dùng điểm out-of-fold 5 phần theo nhóm (cùng cách chia với thống kê của LightGBM).

## Kết quả trên C

n = 2994 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 | Chênh NDCG@10 so với LightGBM (KTC 95%) |
|---|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.435 | 0.787 | 0.899 | 0.586 | 0.657 ± 0.005 | +0.010 [+0.005; +0.015]* |
| LightGBM (22 đặc trưng) | 0.638 | 0.428 | 0.778 | 0.894 | 0.580 | 0.651 ± 0.003 | – |
| Markov | – | 0.376 | 0.692 | 0.812 | 0.519 | 0.582 | -0.069 [-0.077; -0.061]* |
| SASRec + nội dung + khoảng cách | 0.585 | 0.368 | 0.693 | 0.821 | 0.512 | 0.579 ± 0.010 | -0.063 [-0.072; -0.053]* |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.362 | 0.695 | 0.825 | 0.508 | 0.577 ± 0.003 | -0.066 [-0.076; -0.056]* |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.236 | 0.578 | 0.747 | 0.394 | 0.467 ± 0.003 | -0.183 [-0.196; -0.171]* |
| SASRec (chỉ mã điểm) | 0.490 | 0.234 | 0.580 | 0.746 | 0.393 | 0.466 ± 0.002 | -0.180 [-0.192; -0.168]* |
| Phổ biến | – | 0.202 | 0.564 | 0.724 | 0.368 | 0.442 | -0.209 [-0.222; -0.196]* |

Dấu * = khoảng tin cậy 95 % (bootstrap ghép cặp theo lần dự đoán, 2.000 lần, điểm trung bình z-score các seed) không chứa 0.

### C – nguồn: tour

n = 2538 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.472 | 0.826 | 0.928 | 0.623 | 0.694 ± 0.005 |
| LightGBM (22 đặc trưng) | 0.638 | 0.465 | 0.820 | 0.924 | 0.617 | 0.688 ± 0.002 |
| Markov | – | 0.412 | 0.740 | 0.850 | 0.557 | 0.622 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.404 | 0.738 | 0.856 | 0.549 | 0.617 ± 0.010 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.397 | 0.738 | 0.859 | 0.544 | 0.614 ± 0.004 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.259 | 0.616 | 0.779 | 0.421 | 0.497 ± 0.003 |
| SASRec (chỉ mã điểm) | 0.490 | 0.257 | 0.618 | 0.778 | 0.421 | 0.496 ± 0.002 |
| Phổ biến | – | 0.217 | 0.604 | 0.768 | 0.392 | 0.472 |

### C – nguồn: yfcc

n = 395 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.236 | 0.580 | 0.749 | 0.387 | 0.462 ± 0.003 |
| LightGBM (22 đặc trưng) | 0.638 | 0.230 | 0.552 | 0.739 | 0.379 | 0.453 ± 0.006 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.180 | 0.461 | 0.657 | 0.321 | 0.387 ± 0.009 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.172 | 0.471 | 0.662 | 0.316 | 0.384 ± 0.008 |
| Markov | – | 0.180 | 0.451 | 0.630 | 0.320 | 0.380 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.123 | 0.394 | 0.604 | 0.258 | 0.323 ± 0.001 |
| SASRec (chỉ mã điểm) | 0.490 | 0.118 | 0.384 | 0.596 | 0.253 | 0.317 ± 0.005 |
| Phổ biến | – | 0.124 | 0.359 | 0.516 | 0.247 | 0.292 |

### C – nguồn: commons

n = 61 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.191 | 0.508 | 0.667 | 0.337 | 0.401 ± 0.007 |
| LightGBM (22 đặc trưng) | 0.638 | 0.169 | 0.525 | 0.650 | 0.331 | 0.393 ± 0.003 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.126 | 0.328 | 0.470 | 0.234 | 0.276 ± 0.003 |
| Markov | – | 0.131 | 0.279 | 0.426 | 0.211 | 0.248 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.077 | 0.333 | 0.421 | 0.203 | 0.241 ± 0.009 |
| SASRec (chỉ mã điểm) | 0.490 | 0.038 | 0.235 | 0.404 | 0.146 | 0.191 ± 0.009 |
| Phổ biến | – | 0.082 | 0.230 | 0.279 | 0.153 | 0.166 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.027 | 0.208 | 0.339 | 0.135 | 0.164 ± 0.018 |

### C – k = 1

n = 1314 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.401 | 0.750 | 0.884 | 0.554 | 0.628 ± 0.004 |
| LightGBM (22 đặc trưng) | 0.638 | 0.390 | 0.734 | 0.882 | 0.543 | 0.619 ± 0.003 |
| Markov | – | 0.358 | 0.655 | 0.795 | 0.496 | 0.559 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.340 | 0.654 | 0.791 | 0.483 | 0.548 ± 0.012 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.334 | 0.656 | 0.792 | 0.479 | 0.546 ± 0.003 |
| SASRec (chỉ mã điểm) | 0.490 | 0.221 | 0.554 | 0.715 | 0.377 | 0.445 ± 0.004 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.221 | 0.552 | 0.712 | 0.376 | 0.444 ± 0.002 |
| Phổ biến | – | 0.200 | 0.535 | 0.700 | 0.360 | 0.430 |

### C – k = 2

n = 746 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.430 | 0.815 | 0.908 | 0.590 | 0.663 ± 0.009 |
| LightGBM (22 đặc trưng) | 0.638 | 0.410 | 0.811 | 0.897 | 0.578 | 0.651 ± 0.002 |
| Markov | – | 0.355 | 0.718 | 0.836 | 0.517 | 0.588 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.360 | 0.714 | 0.840 | 0.512 | 0.584 ± 0.013 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.361 | 0.706 | 0.845 | 0.510 | 0.584 ± 0.004 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.234 | 0.584 | 0.755 | 0.391 | 0.467 ± 0.005 |
| SASRec (chỉ mã điểm) | 0.490 | 0.231 | 0.591 | 0.754 | 0.391 | 0.466 ± 0.004 |
| Phổ biến | – | 0.190 | 0.556 | 0.737 | 0.358 | 0.437 |

### C – k ≥ 3

n = 934 lần dự đoán

| Cách | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|---|
| LightGBM (22 đặc trưng) | 0.638 | 0.497 | 0.815 | 0.909 | 0.633 | 0.696 ± 0.002 |
| LightGBM + SASRec + nội dung + khoảng cách (lai) | 0.647 | 0.487 | 0.817 | 0.913 | 0.629 | 0.694 ± 0.004 |
| SASRec + nội dung + khoảng cách | 0.585 | 0.414 | 0.731 | 0.848 | 0.554 | 0.618 ± 0.005 |
| GRU4Rec + nội dung + khoảng cách | 0.582 | 0.401 | 0.739 | 0.856 | 0.547 | 0.616 ± 0.001 |
| Markov | – | 0.416 | 0.723 | 0.818 | 0.553 | 0.610 |
| GRU4Rec (chỉ mã điểm) | 0.492 | 0.260 | 0.611 | 0.789 | 0.421 | 0.499 ± 0.002 |
| SASRec (chỉ mã điểm) | 0.490 | 0.254 | 0.607 | 0.783 | 0.419 | 0.496 ± 0.002 |
| Phổ biến | – | 0.215 | 0.612 | 0.748 | 0.387 | 0.463 |

## Quyết định (quy tắc đặt trước: chỉ dùng mô hình lai nếu hơn LightGBM trên B)

- NDCG@10 trên B: LightGBM 0.6376, mô hình lai 0.6467 → **dùng mô hình lai**.

## Độ quan trọng đặc trưng của mô hình lai (gain, TB các seed)

| index | gain |
|---|---|
| tt_xac_suat | 0.336 |
| cung_chuyen | 0.216 |
| chuyen | 0.153 |
| da_ghe_truoc | 0.086 |
| tt_hang | 0.046 |
| pho_bien | 0.03 |
| cos_noi_dung | 0.03 |
| cos_max | 0.026 |
| kc_hang | 0.022 |
| kc_km | 0.013 |
| mua_khop | 0.01 |
| chuyen_dem | 0.009 |

## Lưới mô hình tuần tự trên B (seed 0, 10 tốt nhất)

| kieu | thong_tin | d | lop | drop | epoch_tot | NDCG10_B | giay |
|---|---|---|---|---|---|---|---|
| sasrec | day_du | 64 | 1 | 0.2 | 45 | 0.5834 | 35.3 |
| gru | day_du | 64 | 1 | 0.5 | 82 | 0.583 | 47.7 |
| sasrec | day_du | 128 | 1 | 0.5 | 65 | 0.5822 | 44.5 |
| sasrec | day_du | 64 | 1 | 0.5 | 69 | 0.581 | 50.9 |
| gru | day_du | 128 | 1 | 0.5 | 51 | 0.5807 | 33.7 |
| gru | day_du | 128 | 1 | 0.2 | 36 | 0.5776 | 25.4 |
| gru | day_du | 64 | 1 | 0.2 | 55 | 0.5767 | 32.9 |
| sasrec | day_du | 128 | 1 | 0.2 | 44 | 0.574 | 32.5 |
| sasrec | day_du | 64 | 2 | 0.2 | 46 | 0.5716 | 43.7 |
| sasrec | day_du | 128 | 2 | 0.2 | 46 | 0.5589 | 46.9 |

Cấu hình chọn: `{'sasrec_day_du': {'kieu': 'sasrec', 'thong_tin': 'day_du', 'd': 64, 'lop': 1, 'drop': 0.2}, 'gru_day_du': {'kieu': 'gru', 'thong_tin': 'day_du', 'd': 64, 'lop': 1, 'drop': 0.5}, 'gru_id': {'kieu': 'gru', 'thong_tin': 'id', 'd': 64, 'lop': 1, 'drop': 0.5}, 'sasrec_id': {'kieu': 'sasrec', 'thong_tin': 'id', 'd': 64, 'lop': 2, 'drop': 0.2}}`; số epoch dừng sớm: `{'sasrec_day_du_s0': 45, 'sasrec_day_du_s1': 31, 'sasrec_day_du_s2': 45, 'gru_day_du_s0': 82, 'gru_day_du_s1': 84, 'gru_day_du_s2': 81, 'gru_id_s0': 7, 'gru_id_s1': 8, 'gru_id_s2': 13, 'sasrec_id_s0': 13, 'sasrec_id_s1': 7, 'sasrec_id_s2': 7}`.

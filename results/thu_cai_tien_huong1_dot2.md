# Thử cải tiến mô-đun 1 – đợt 2

Cấu hình gốc (33 đặc trưng, chọn trên B): {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}. Học trên A, **chọn trên B**, C báo cáo một lần.

## Trên tập B

| Cách | NDCG@10 B | Số cây (dừng sớm) |
|---|---|---|
| 33 đặc trưng | 0.6440 | [541, 383, 438] |
| 33 đặc trưng + nhãn phân cấp | 0.6433 | [413, 504, 507] |
| Lai SASRec | 0.6490 | [212, 454, 237] |
| Lai SASRec + nhãn phân cấp | 0.6478 | [319, 216, 180] |
| Lai SASRec, chỉnh tham số {'num_leaves': 31, 'learning_rate': 0.03, 'min_child_samples': 100} | 0.6499 | [224, 256, 227] |
| Lai SASRec, chỉnh tham số, TB 5 seed | 0.6497 | [224, 256, 227, 239, 186] |

Lưới cho mô hình lai (seed 0) – tốt nhất: {'num_leaves': 31, 'learning_rate': 0.03, 'min_child_samples': 100}

## Trên tập C (báo cáo một lần)

| Cách | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 | Chênh NDCG@10 so với 33 đặc trưng [KTC 95 %] |
|---|---|---|---|---|---|---|
| 33 đặc trưng (hiện tại) | 0.442 | 0.780 | 0.893 | 0.590 | 0.658 | – |
| Lai SASRec (hiện tại) | 0.449 | 0.784 | 0.894 | 0.596 | 0.663 | +0.0052 [+0.0015; +0.0089] |
| Lai SASRec, chỉnh tham số {'num_leaves': 31, 'learning_rate': 0.03, 'min_child_samples': 100} | 0.446 | 0.782 | 0.896 | 0.595 | 0.663 | +0.0051 [+0.0012; +0.0090] |

## Huấn luyện trên A + B (cấu hình đã chọn trên B, số cây = trung vị dừng sớm × 1,2)

| Cách | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|
| LightGBM 33 đặc trưng, học trên A + B | 0.447 | 0.785 | 0.898 | 0.597 | 0.665 |
| Markov, thống kê A | 0.376 | 0.692 | 0.812 | 0.519 | 0.582 |
| Markov, thống kê A + B | 0.383 | 0.714 | 0.822 | 0.530 | 0.593 |

Chênh NDCG@10 (A + B so với chỉ A, cùng 33 đặc trưng): +0.0074 [+0.0031; +0.0120]
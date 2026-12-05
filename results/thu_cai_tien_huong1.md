# Thử cải tiến mô-đun 1 (gợi ý điểm tiếp theo)

Quy trình: học trên A, **chọn trên B**, báo cáo **C một lần** cho cấu hình gốc và cấu hình được chọn (3 seed).

## Trên tập B (dùng để chọn)

| cau_hinh | NDCG10_B | MRR_B | Hit1_B | Hit10_B |
|---|---|---|---|---|
| goc (22 dac trung) | 0.6346 | 0.5649 | 0.4142 | 0.8771 |
| + 11 dac trung moi | 0.643 | 0.5739 | 0.4241 | 0.8821 |
| + 11 moi, bo [Markov bac 2] | 0.6407 | 0.5716 | 0.4224 | 0.8805 |
| + 11 moi, bo [chuyen tiep theo nhom] | 0.6413 | 0.5725 | 0.4233 | 0.88 |
| + 11 moi, bo [chuyen nguoc] | 0.6421 | 0.5734 | 0.4227 | 0.8801 |
| + 11 moi, bo [cung_max + lift] | 0.6382 | 0.5689 | 0.4167 | 0.8787 |
| + 11 moi, bo [khoang cach mo rong] | 0.6424 | 0.5723 | 0.4217 | 0.8845 |
| + 11 moi, bo [pho bien theo nguon] | 0.6417 | 0.5733 | 0.4259 | 0.8796 |
| + 11 moi, luoi rong {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100} | 0.6445 | 0.5758 | 0.4259 | 0.8827 |
| + 11 moi, luoi rong, rank_xendcg | 0.624 | 0.553 | 0.4018 | 0.8705 |
| + 11 moi, luoi rong, TB 3 seed | 0.6444 | 0.5751 | 0.4247 | 0.8842 |

Lưới rộng (seed 0, đặc trưng mới) – 5 cấu hình tốt nhất:

| num_leaves | learning_rate | min_child_samples | NDCG10_B |
|---|---|---|---|
| 7 | 0.05 | 100 | 0.6465 |
| 31 | 0.05 | 200 | 0.6457 |
| 31 | 0.05 | 100 | 0.6453 |
| 7 | 0.05 | 50 | 0.645 |
| 15 | 0.1 | 50 | 0.6445 |

## Trên tập C (báo cáo một lần)

| Cấu hình | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |
|---|---|---|---|---|---|
| goc (22 dac trung) | 0.425 | 0.776 | 0.892 | 0.577 | 0.648 |
| + 11 moi, luoi rong {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100} | 0.439 | 0.781 | 0.893 | 0.589 | 0.658 |

Chênh NDCG@10 (chọn − gốc) trên C: **+0.0097** [KTC 95 % bootstrap ghép cặp: +0.0055; +0.0137]

## Trần tham khảo

Markov đếm trên **chính tập C** (rò rỉ có chủ đích, không phải mô hình hợp lệ): NDCG@10 = 0.803, Hit@1 = 0.586, Hit@10 = 0.995. Đây là mức mà ngay cả việc nhớ hết chuyển tiếp của tập kiểm tra cũng chỉ đạt được – phản ánh độ ngẫu nhiên vốn có của dữ liệu (cùng một điểm, các tour đi tiếp những nơi khác nhau).
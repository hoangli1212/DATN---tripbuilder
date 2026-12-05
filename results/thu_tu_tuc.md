# Cải thiện mô-đun 1 cho du khách tự túc

Tập A: 4401 hành trình (611 tự túc); thêm Commons 2004–2014: 4491 (701 tự túc). B, C giữ nguyên. Cấu hình LightGBM {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}, 3 seed.

Quy tắc chọn đặt trước: trên B, NDCG@10 nhóm tự túc cao nhất với điều kiện NDCG@10 chung trên B không giảm quá 0,002 so với gốc.

| Phương án | B chung | B tự túc | C chung | C tour | C YFCC | C Commons | C tự túc |
|---|---|---|---|---|---|---|---|
| A, trọng số tự túc w = 1 | 0.6440 | 0.4264 | 0.6579 | 0.6965 | 0.4518 | 0.3868 | 0.4431 |
| A, trọng số tự túc w = 2 | 0.6417 | 0.4269 | 0.6538 | 0.6916 | 0.4514 | 0.3931 | 0.4436 |
| A, trọng số tự túc w = 3 | 0.6405 | 0.4272 | 0.6512 | 0.6884 | 0.4496 | 0.4078 | 0.4440 |
| A, trọng số tự túc w = 5 | 0.6402 | 0.4355 | 0.6494 | 0.6858 | 0.4520 | 0.4125 | 0.4467 |
| A + Commons 2004–2014, trọng số tự túc w = 1 | 0.6414 | 0.4114 | 0.6576 | 0.6957 | 0.4559 | 0.3770 | 0.4453 |
| A + Commons 2004–2014, trọng số tự túc w = 2 | 0.6415 | 0.4184 | 0.6549 | 0.6915 | 0.4605 | 0.3917 | 0.4513 |
| A + Commons 2004–2014, trọng số tự túc w = 3 **(chọn)** | 0.6434 | 0.4287 | 0.6547 | 0.6898 | 0.4677 | 0.4035 | 0.4591 |
| A + Commons 2004–2014, trọng số tự túc w = 5 | 0.6401 | 0.4281 | 0.6502 | 0.6855 | 0.4614 | 0.4047 | 0.4539 |

Phương án chọn trên B: **A + Commons 2004–2014, trọng số tự túc w = 3**. So với gốc trên C (khoảng tin cậy 95 % bootstrap ghép cặp):

- chung – A + Commons 2004–2014, trọng số tự túc w = 1: -0.0004 [-0.0035; +0.0029]
- chung – A + Commons 2004–2014, trọng số tự túc w = 3: -0.0033 [-0.0071; +0.0006]
- chung – A, trọng số tự túc w = 2: -0.0042 [-0.0067; -0.0017] *
- chung – A, trọng số tự túc w = 3: -0.0067 [-0.0101; -0.0036] *
- chung – A, trọng số tự túc w = 5: -0.0085 [-0.0122; -0.0052] *
- tự túc (YFCC + Commons) – A + Commons 2004–2014, trọng số tự túc w = 1: +0.0022 [-0.0094; +0.0135]
- tự túc (YFCC + Commons) – A + Commons 2004–2014, trọng số tự túc w = 3: +0.0160 [+0.0041; +0.0279] *
- tự túc (YFCC + Commons) – A, trọng số tự túc w = 2: +0.0005 [-0.0058; +0.0071]
- tự túc (YFCC + Commons) – A, trọng số tự túc w = 3: +0.0009 [-0.0065; +0.0084]
- tự túc (YFCC + Commons) – A, trọng số tự túc w = 5: +0.0036 [-0.0046; +0.0120]
- tour – A + Commons 2004–2014, trọng số tự túc w = 1: -0.0008 [-0.0039; +0.0023]
- tour – A + Commons 2004–2014, trọng số tự túc w = 3: -0.0067 [-0.0107; -0.0030] *
- tour – A, trọng số tự túc w = 2: -0.0050 [-0.0079; -0.0022] *
- tour – A, trọng số tự túc w = 3: -0.0081 [-0.0117; -0.0044] *
- tour – A, trọng số tự túc w = 5: -0.0107 [-0.0148; -0.0068] *
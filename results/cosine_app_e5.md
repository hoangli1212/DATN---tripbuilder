# Chuyển app sang e5 tinh chỉnh: đo trong đúng cấu hình app (CHƯA ĐO SẠCH)

156 địa điểm 3 vùng, 1 vector / địa điểm (tài liệu D3v), câu tách vế như app, + TF-IDF, + bge-reranker top 15. a, b chọn trên 41 câu dev cho từng mô hình; test 80 câu người thật (đã dùng ở các vòng trước → chưa đo sạch). Δ: bootstrap ghép cặp 2.000 lần so với cấu hình app hiện tại.

| cấu hình                                 |   nDCG@5 dev |   nDCG@5 test |   P@1 test |   MRR test | Δ test so với app          |
|:-----------------------------------------|-------------:|--------------:|-----------:|-----------:|:---------------------------|
| A (a=0.6, b=0.8, chọn trên dev)          |       0.7445 |        0.8287 |     0.725  |     0.8321 | -0.0046 [-0.0239; +0.0120] |
| A không reranker (a=0.6)                 |       0.6879 |        0.7856 |     0.6625 |     0.7761 | -0.0477 [-0.1084; +0.0055] |
| e5-tq (a=0.7, b=0.8, chọn trên dev)      |       0.6955 |        0.8006 |     0.7625 |     0.8433 | -0.0327 [-0.0641; -0.0042] |
| e5-tq không reranker (a=0.7)             |       0.6825 |        0.7149 |     0.625  |     0.7346 | -0.1185 [-0.1930; -0.0536] |
| A – cấu hình app hiện tại (a=0,7, b=0,8) |       0.7464 |        0.8334 |     0.75   |     0.846  | +0.0000 [+0.0000; +0.0000] |
| Chỉ TF-IDF                               |       0.5944 |        0.6231 |     0.4875 |     0.633  | -0.2103 [-0.2814; -0.1442] |

Cấu hình e5 ghi vào `models/cau_hinh_app_e5.json`: a = 0.7, b = 0.8.

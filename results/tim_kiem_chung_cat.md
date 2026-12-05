# Chưng cất e5 thành bộ mã hóa câu chạy trên CPU (dự phòng cho tìm kiếm theo câu)

- Học: 28480 câu **tập train** (câu tour, vế câu, câu tài liệu địa điểm) → vector e5 (giáo viên, `nhung_v3_e5_toan_quoc`). Đặc trưng TF-IDF từ (có dấu) + n-gram ký tự (bỏ dấu) 76166 chiều → SVD → Ridge.
- Đánh giá: giao thức `danh_gia_tim_vung.py` (câu tour ngắn 5–8 từ, bỏ tên vùng, bỏ câu gần trùng train; đáp án = vùng; điểm vùng = TB 3 địa điểm khớp nhất như app). Val 323, test 362 câu, 32 vùng; bootstrap theo 189 nhóm tour.
- Tiêu chí chọn (đặt trước): MRR trung bình của câu val có dấu và cùng câu bỏ dấu (người dùng gõ cả hai).
- Chọn trên val: k = 768, alpha = 1.0, a = 0.5, TF-IDF bỏ dấu (cosine trung bình với vector giáo viên trên val: 0.807). Bản e5 thật chọn cùng tiêu chí: a = 0.5, TF-IDF bỏ dấu.
- Câu **không dấu** khi có máy chủ e5: MRR val chưng cất 0.488, e5 0.466 → app dùng **mô hình chưng cất** cho câu không dấu.

## Lưới trên val (8 tốt nhất)

| k | alpha | a | tf_idf | MRR | MRR_khong_dau | MRR_tb | cos_giao_vien |
|---|---|---|---|---|---|---|---|
| 768 | 1.000 | 0.500 | bỏ dấu | 0.490 | 0.488 | 0.489 | 0.807 |
| 768 | 0.300 | 0.500 | bỏ dấu | 0.490 | 0.487 | 0.489 | 0.807 |
| 768 | 3.000 | 0.500 | bỏ dấu | 0.490 | 0.486 | 0.488 | 0.807 |
| 512 | 3.000 | 0.500 | bỏ dấu | 0.489 | 0.482 | 0.485 | 0.780 |
| 512 | 1.000 | 0.500 | bỏ dấu | 0.488 | 0.481 | 0.485 | 0.781 |
| 512 | 0.300 | 0.500 | bỏ dấu | 0.488 | 0.481 | 0.484 | 0.781 |
| 256 | 3.000 | 0.500 | bỏ dấu | 0.485 | 0.483 | 0.484 | 0.719 |
| 256 | 1.000 | 0.500 | bỏ dấu | 0.484 | 0.482 | 0.483 | 0.719 |

## Kết quả trên test (báo cáo một lần)

`MRR_khong_dau`: cùng câu test nhưng bỏ hết dấu (người dùng gõ không dấu).

| cach | Hit1 | Hit6 | MRR | MRR_khong_dau |
|---|---|---|---|---|
| TF-IDF có dấu (dự phòng hiện tại của app) | 0.287 | 0.591 | 0.418 | 0.250 |
| TF-IDF bỏ dấu | 0.265 | 0.594 | 0.403 | 0.403 |
| **Chưng cất + TF-IDF bỏ dấu** (a=0.5, chọn trên val) | 0.276 | 0.644 | 0.427 | 0.420 |
| Chưng cất một mình | 0.246 | 0.594 | 0.400 | 0.359 |
| e5 thật + TF-IDF có dấu (a=0.7, như app khi có máy chủ) | 0.301 | 0.669 | 0.452 | 0.259 |
| e5 thật + TF-IDF bỏ dấu (a=0.5, chọn trên val) | 0.287 | 0.663 | 0.438 | 0.410 |

Chênh MRR của chưng cất + TF-IDF (KTC 95 %, bootstrap theo nhóm tour):

- so với TF-IDF có dấu (dự phòng hiện tại của app): có dấu +0.009 [-0.009; +0.025] · không dấu +0.170 [+0.133; +0.208] *
- so với TF-IDF bỏ dấu: có dấu +0.024 [+0.004; +0.044] * · không dấu +0.017 [+0.000; +0.035] *
- so với Chưng cất một mình: có dấu +0.026 [-0.006; +0.060] · không dấu +0.061 [+0.026; +0.098] *
- so với e5 thật + TF-IDF có dấu (a=0.7, như app khi có máy chủ): có dấu -0.025 [-0.044; -0.006] * · không dấu +0.160 [+0.118; +0.204] *
- so với e5 thật + TF-IDF bỏ dấu (a=0.5, chọn trên val): có dấu -0.012 [-0.023; -0.002] * · không dấu +0.010 [-0.011; +0.031]

## Câu kiểu người dùng (không có nhãn – chỉ xem bằng mắt, không dùng để chọn)

| cau | tf_idf | chung_cat | e5 |
|---|---|---|---|
| tôi muốn đi biển | phu_yen, sa_pa, hue | nha_trang, phu_quoc, sa_pa | nha_trang, phu_quoc, sa_pa |
| toi muon di bien | ha_noi, tphcm, quy_nhon | phu_quoc, nha_trang, sa_pa | phu_quoc, nha_trang, sa_pa |
| leo núi săn mây | sa_pa, ha_long, moc_chau | sa_pa, ha_long, ha_noi | sa_pa, ha_long, ha_noi |
| khám phá hang động | phong_nha, ha_long, ninh_binh | phong_nha, ha_long, ninh_binh | phong_nha, ha_long, ninh_binh |
| đi chợ nổi miệt vườn | can_tho, da_nang_hoi_an, tphcm | can_tho, my_tho_ben_tre, ha_noi | can_tho, my_tho_ben_tre, sa_pa |
| thành phố sương mù đồi thông | da_lat, tphcm, moc_chau | da_lat, tphcm, hue | da_lat, tphcm, moc_chau |
| tham quan di tích lịch sử chùa cổ | ha_noi, tphcm, quy_nhon | ha_noi, tphcm, quy_nhon | ha_noi, tphcm, quy_nhon |
| nghỉ dưỡng yên tĩnh trên đảo | da_nang_hoi_an, da_lat, phu_quoc | phu_yen, phu_quoc, nha_trang | phu_yen, phu_quoc, nha_trang |

Hạn chế: câu tour không phải câu người dùng gõ; chưa có tập câu người dùng toàn quốc có nhãn vùng.
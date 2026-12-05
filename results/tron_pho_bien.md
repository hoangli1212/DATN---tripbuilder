# Trọng số trộn độ phổ biến cho “Dành cho bạn”

> Dữ liệu **bán thực** (`mo_phong_ban_thuc.py`) – không phải người dùng thật. Sở thích = điểm người thật đã ghé; phản hồi theo mô hình click đã công bố (xem `phan_hoi_ban_thuc.md`).

Mỗi phiên: phát lại toàn bộ phản hồi vào hồ sơ, xếp các điểm chưa phản hồi trong vùng bằng `log hệ số hồ sơ + λ · z(log phổ biến)`; đáp án = điểm người thật đã ghé. NDCG@8. Chia theo phiên: B 121, C 116 phiên (cấu hình chính pbm).

## Lưới trên B

| LAMBDA | NDCG8_B |
|---|---|
| 0.000 | 0.244 |
| 0.250 | 0.354 |
| 0.500 | 0.425 |
| 1.000 | 0.500 |
| 2.000 | 0.536 |
| 4.000 | 0.549 |
| 8.000 | 0.549 |
| 16.000 | 0.557 |
| 64.000 | 0.554 |

Chọn **λ = 16.0** (gần như xếp theo phổ biến, hồ sơ chỉ phân định khi ngang nhau). Phương án thử thêm: lọc cộng tác Σ P(j|i) từ đồng xuất hiện tập A qua các điểm đã thích (trọng số phổ biến μ chọn trên B = 1.0).

## Kết quả trên C (báo cáo một lần)

| cach | NDCG8_C |
|---|---|
| **Trộn, λ = 16.0** | 0.536 |
| Chỉ hồ sơ (λ = 0) | 0.234 |
| λ = 0,5 (đặt tay trước đây) | 0.387 |
| Chỉ phổ biến | 0.544 |
| Lọc cộng tác Σ P(j|i) qua điểm đã thích + 1.0·z(phổ biến) | 0.537 |

Chênh NDCG@8 của cách trộn đã chọn (bootstrap 2.000 lần, KTC 95 %):

- so với Chỉ hồ sơ (λ = 0): +0.302 [+0.247; +0.357] *
- so với λ = 0,5 (đặt tay trước đây): +0.148 [+0.107; +0.189] *
- so với Chỉ phổ biến: -0.009 [-0.020; +0.000]
- so với Lọc cộng tác Σ P(j|i) qua điểm đã thích + 1.0·z(phổ biến): -0.001 [-0.021; +0.018]

## Độ bền trên C của 9 cấu hình hành vi khác (cùng λ)

| cau_hinh | so_phien | tron | chi_ho_so | chi_pho_bien | tron_hon_ho_so | tron_hon_pho_bien |
|---|---|---|---|---|---|---|
| nav | 120 | 0.555 | 0.216 | 0.562 | True | False |
| info | 113 | 0.544 | 0.198 | 0.547 | True | False |
| perfect | 97 | 0.430 | 0.098 | 0.427 | True | False |
| eta05 | 110 | 0.523 | 0.187 | 0.521 | True | False |
| eta2 | 124 | 0.565 | 0.252 | 0.564 | True | False |
| che0 | 123 | 0.570 | 0.241 | 0.571 | True | False |
| che05 | 117 | 0.567 | 0.193 | 0.569 | True | False |
| seed1 | 109 | 0.540 | 0.244 | 0.537 | True | False |
| seed2 | 113 | 0.557 | 0.266 | 0.560 | True | False |

## Theo nguồn người thật (C của cả 10 cấu hình, phiên lặp lại cùng người ở các cấu hình)

| nguon | so_phien | tron | chi_ho_so | chi_pho_bien | tron_tru_pho_bien |
|---|---|---|---|---|---|
| hành trình tour | 830 | 0.625 | 0.251 | 0.628 | -0.003 [-0.007; +0.001] |
| người chụp ảnh (cá nhân) | 312 | 0.317 | 0.119 | 0.315 | +0.001 [-0.003; +0.006] |

**Kết luận:** trên dữ liệu này, hồ sơ cá nhân (Rocchio trên vector mô tả) và lọc cộng tác từ điểm đã thích **không hơn** xếp theo phổ biến – kể cả nhóm người chụp ảnh cá nhân. λ = 0,5 đặt tay trước đây kém rõ. App dùng λ chọn trên B; cá nhân hóa chỉ đáng tin hơn khi có dữ liệu người dùng thật.

Hạn chế: chọn trên dữ liệu bán thực – cần kiểm lại khi có người dùng thật; 77 % “người” là hành trình tour nên sở thích thiên về điểm nổi tiếng (có lợi cho phổ biến).
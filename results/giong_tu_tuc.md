# Thước đo độc lập với tour: giống ngày đi của du khách tự túc

Tạo bởi `train/danh_gia_app/giong_tu_tuc.py` (quy tắc đặt trước trong docstring). Dùng lại các lịch đã lập ở `bao_gom.md` (cột `chu_ky`), so với ngày đi thật của du khách tự túc (YFCC + Commons) cùng vùng, cùng tập đánh giá. Thước đo phụ – không dùng để chọn cấu hình.

## Tập B (12 lịch, 2 vùng có ≥ 5 ngày tự túc; 103 ngày tự túc)

| Cấu hình | Giống tự túc | Phủ điểm tự túc hay đến | Giống tour (tham chiếu) |
|---|---|---|---|
| day_du | 0,324 | 0,722 | 0,356 |
| chi_pho_bien | 0,299 | 0,694 | 0,311 |
| bao_gom_05 | 0,300 | 0,660 | 0,375 |
| bao_gom_10 | 0,305 | 0,583 | 0,366 |

| So sánh (ghép cặp, KTC 95 %) | Giống tự túc | Phủ điểm tự túc hay đến |
|---|---|---|
| bao_gom_10 − day_du | -0,019 [-0,043; +0,001] | -0,139 [-0,236; -0,035]* |
| bao_gom_10 − chi_pho_bien | +0,005 [-0,021; +0,028] | -0,111 [-0,243; +0,014] |
| chi_pho_bien − day_du | -0,025 [-0,049; +0,000] | -0,028 [-0,097; +0,042] |

## Tập C (12 lịch, 2 vùng có ≥ 5 ngày tự túc; 111 ngày tự túc)

| Cấu hình | Giống tự túc | Phủ điểm tự túc hay đến | Giống tour (tham chiếu) |
|---|---|---|---|
| day_du | 0,339 | 0,750 | 0,378 |
| chi_pho_bien | 0,317 | 0,722 | 0,366 |
| bao_gom_05 | 0,319 | 0,701 | 0,422 |
| bao_gom_10 | 0,334 | 0,688 | 0,485 |

| So sánh (ghép cặp, KTC 95 %) | Giống tự túc | Phủ điểm tự túc hay đến |
|---|---|---|
| bao_gom_10 − day_du | -0,004 [-0,047; +0,036] | -0,062 [-0,181; +0,076] |
| bao_gom_10 − chi_pho_bien | +0,017 [-0,019; +0,053] | -0,035 [-0,167; +0,104] |
| chi_pho_bien − day_du | -0,022 [-0,067; +0,014] | -0,028 [-0,069; +0,000] |

**Lưu ý.** Ngày tự túc ít (YFCC 2004–2014, Commons) và thường chỉ 2–3 điểm của app, nên Jaccard thấp và nhiễu hơn “giống tour”; thước đo này bổ sung, không thay thế thử nghiệm với người dùng thật.

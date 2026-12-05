# Giờ đoàn tour đến / giờ vắng hơn theo từng điểm (04/12/2026)

Script: `xu_ly/gio_dong_khach.py` → `ung_dung/gio_dong_khach.csv` (app: thẻ điểm trong lịch, trang chi tiết).

## Dữ liệu
- Giờ đoàn tour đến theo lịch trình tour: **3,768** lượt, 598 điểm.
- Lượt ghé từ ảnh cá nhân (YFCC 2004–2014 + Commons), giờ 6–22: **5,286** lượt, 494 điểm (1 người / ngày / điểm = 1 lượt; bỏ giờ 0–5, 22–24 vì máy ảnh sai múi giờ, bỏ mốc chỉ có ngày).

## Đánh giá chéo
Với mỗi điểm đủ dữ liệu: lấy ngẫu nhiên m lượt thật, dự đoán phân bố 8 khung giờ (6–22h) của **phần còn lại**; 30 lần / điểm. Phân bố chung và theo loại điểm tính **không gồm** điểm đang thử.

**Nguồn giờ đoàn tour** – L1 trung bình (thấp hơn là tốt):

| Lượt thật dùng | Số điểm | Phân bố chung | Theo loại điểm | Dùng thẳng | Co rút K=2 | Co rút K=5 | Co rút K=10 | Co rút K=30 | Co rút K=100 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 38 | 1.027 | 1.038 | 0.659 | 0.619 | 0.672 | 0.761 | 0.901 | 0.984 |
| 10 | 25 | 0.992 | 1.009 | 0.559 | 0.545 | 0.573 | 0.638 | 0.795 | 0.917 |
| 20 | 11 | 1.012 | 1.004 | 0.430 | 0.438 | 0.464 | 0.518 | 0.684 | 0.869 |

**Nguồn giờ chụp ảnh** – L1 trung bình (thấp hơn là tốt):

| Lượt thật dùng | Số điểm | Phân bố chung | Theo loại điểm | Dùng thẳng | Co rút K=2 | Co rút K=5 | Co rút K=10 | Co rút K=30 | Co rút K=100 |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 72 | 0.419 | 0.428 | 1.002 | 0.763 | 0.601 | 0.499 | 0.429 | 0.418 |
| 10 | 57 | 0.406 | 0.417 | 0.738 | 0.647 | 0.564 | 0.491 | 0.416 | 0.402 |
| 20 | 42 | 0.408 | 0.420 | 0.589 | 0.556 | 0.520 | 0.480 | 0.422 | 0.402 |

## Kết luận
- **Giờ chụp ảnh**: dữ liệu riêng của điểm không tốt hơn phân bố chung cả nước kể cả với 20 lượt → chỉ phản ánh nhịp chung trong ngày; **không dùng** cho từng điểm.
- **Giờ đoàn tour**: dữ liệu riêng tốt hơn hẳn loại điểm / phân bố chung ngay từ 5 lượt → app dùng nguồn này, co rút về phân bố chung với **K = 2** (chọn theo bảng trên).
- Mức hiển thị trên 812 điểm app: đủ dữ liệu (≥ 10 lượt tour) **112**, ít dữ liệu (5–9) **80**, không hiện **620**.

## Hạn chế
- Giờ tour là lịch trình công bố (gồm cả giờ ước của bước chuẩn hóa), không phải giờ đến thật; khách tự túc, khách địa phương và ngày lễ không có trong số liệu.
- Chỉ số để **gợi ý né giờ đoàn tour**, không phải đếm người.

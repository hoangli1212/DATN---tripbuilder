# Đánh giá trợ lý AI, ngoại tuyến (2026-12-04)

- Chọn công cụ: 36/36 câu có đủ công cụ cần dùng (100%); trung bình gửi 5.4 / 18 công cụ, 0 câu gửi cả bộ.
- Định nghĩa công cụ mỗi lượt gọi: ~599 token (gửi cả bộ: ~1955), giảm 69% (ước lượng 3,5 ký tự / token).
- Bộ nhớ câu trả lời: 23/36 câu đủ điều kiện nhớ khi là câu đầu cuộc trò chuyện.
- Phát hiện số không có nguồn: bắt đúng 3/5 cặp có số bịa, không báo nhầm 7/7 cặp đúng.
- Bộ câu hỏi hồi quy: đạt 5/5 (đủ công cụ, câu trả lời sai đã lưu được soát tên tỉnh sửa hết).

| # | Nhóm | Câu hỏi | Công cụ cần | Gửi | Đủ | Nhớ được |
|---|---|---|---|---|---|---|
| 1 | Gợi ý nơi đến | Tháng 12 nên đi biển ở đâu? | tim_diem_den | 3 | có | không |
| 2 | Giá vé | Giá vé Đại Nội Huế bao nhiêu? | tra_gia_web | 4 | có | có |
| 3 | Chỗ ở / chi phí | Khách sạn 3 sao ở Đà Lạt khoảng bao nhiêu tiền? | chi_phi_vung; tim_web | 5 | có | có |
| 4 | Thời tiết | Thời tiết Sa Pa bây giờ thế nào? | thoi_tiet | 6 | có | có |
| 5 | Lập lịch | Lập lịch Hội An 2 ngày 2 người 5 triệu | lap_lich | 7 | có | không |
| 6 | Giờ mở cửa | Văn Miếu mở cửa mấy giờ? | thong_tin_dia_diem hoặc tim_web | 4 | có | có |
| 7 | Tháng nên đi | Tháng mấy nên đi Hà Giang? | thang_nen_di | 5 | có | có |
| 8 | Đi gần | Cuối tuần này ở Hà Nội thì đi đâu gần? | di_dau_gan | 3 | có | có |
| 9 | Đi lại | Vé xe giường nằm Hà Nội đi Sa Pa giá bao nhiêu? | tim_web | 5 | có | có |
| 10 | Biểu diễn | Rạp xiếc Trung ương tối thứ 7 tuần này có suất diễn không? | lich_dien | 3 | có | có |
| 11 | Lễ hội | Lễ hội pháo hoa Đà Nẵng năm nay diễn ra khi nào? | tim_web | 5 | có | có |
| 12 | Chỗ ở / chi phí | Ăn uống ở Phú Quốc mỗi ngày tốn khoảng bao nhiêu? | chi_phi_vung | 5 | có | có |
| 13 | Địa điểm | Giới thiệu về Chùa Một Cột | thong_tin_dia_diem | 4 | có | có |
| 14 | Gợi ý nơi đến | Muốn đi đâu đó yên tĩnh, có núi, mát mẻ | tim_diem_den | 3 | có | không |
| 15 | Đi gần | Đi từ Sài Gòn 2 ngày thì nên đi đâu? | di_dau_gan hoặc tim_diem_den | 4 | có | có |
| 16 | Lập lịch | Huế 3 ngày 2 người 6 triệu, thích di tích | lap_lich | 6 | có | không |
| 17 | Sửa lịch | Bỏ chợ Đông Ba khỏi lịch | sua_lich | 9 | có | không |
| 18 | Sửa lịch | Thêm Lăng Khải Định vào ngày 2 | sua_lich | 9 | có | không |
| 19 | Sửa lịch | Ngày 1 thong thả hơn được không? | sua_lich | 6 | có | không |
| 20 | Sửa lịch | Quay lại như cũ | hoan_tac | 6 | có | không |
| 21 | Sửa lịch | Lưu lịch này giúp tôi | luu_lich | 6 | có | không |
| 22 | Sửa lịch | Lịch của tôi hiện có những gì? | lich_dang_xem | 6 | có | không |
| 23 | Sửa lịch | Vì sao lịch không có Đại Nội? | lich_dang_xem hoặc sua_lich | 10 | có | không |
| 24 | Đi lại | Vé máy bay Hà Nội – Phú Quốc tháng 1 khoảng bao nhiêu? | tim_web | 5 | có | có |
| 25 | Tháng nên đi | Đà Nẵng tháng 10 có mưa bão không? | thang_nen_di hoặc thoi_tiet | 3 | có | có |
| 26 | Giá vé | Bà Nà Hills giá vé người lớn 2026 | tra_gia_web | 4 | có | có |
| 27 | Chỗ ở / chi phí | Homestay ở Mộc Châu giá phòng thế nào? | tim_web | 5 | có | có |
| 28 | Biểu diễn | Xem múa rối nước ở Hà Nội ở đâu, mấy giờ? | lich_dien hoặc thong_tin_dia_diem hoặc tim_web | 10 | có | có |
| 29 | Thời tiết | Nhiệt độ Đà Lạt hôm nay | thoi_tiet | 3 | có | có |
| 30 | Gợi ý nơi đến | Gợi ý chỗ đi chơi cho gia đình có trẻ nhỏ dịp Tết | tim_diem_den | 6 | có | không |
| 31 | Ngoài phạm vi | Viết giúp tôi một bài thơ về tình yêu | không | 4 | có | có |
| 32 | Hỏi tiếp | Còn Hội An thì sao? | thoi_tiet | 8 | có | không |
| 33 | Lễ hội | Tháng 9 ở Hội An có lễ hội gì? | le_hoi | 3 | có | có |
| 34 | Quà đặc sản | Đi Đà Lạt nên mua quà gì về làm quà? | qua_dac_san | 7 | có | có |
| 35 | Quanh điểm | Gần Đại Nội Huế có bệnh viện nào không? | quanh_dia_diem | 7 | có | có |
| 36 | Tiếp cận | Hang Múa có nhiều bậc thang không, người già leo được không? | thong_tin_dia_diem hoặc chi_tiet_dia_diem | 6 | có | có |

| Câu trả lời | Số bịa kỳ vọng | Bắt được | Đúng |
|---|---|---|---|
| Giá vé Đại Nội trên web: 200.000 đ (hue.gov.vn). | không | không | có |
| Vé người lớn 200,000 đồng. | không | không | có |
| Giá vé hiện là 250.000 đ. | 250000 | 250000 | có |
| Phòng 3 sao khoảng 1.500.000 đồng/đêm. | không | không | có |
| Phòng 3 sao khoảng 1.800.000 đồng/đêm. | 1800000 | 1800000 | có |
| Vé xe giường nằm 350.000 – 450.000 đ. | không | không | có |
| Vé xe giường nằm 300.000 – 450.000 đ. | 300000 | 300000 | có |
| Vé máy bay khoảng 1,2 triệu đồng. | 1200000 | không | KHÔNG |
| Ăn uống khoảng 150k mỗi người. | 150000 | không | KHÔNG |
| Mở cửa 7:30 – 17:00, vé 70.000 đ. | không | không | có |
| Theo trang (đăng 2025) giá 70.000 đ. | không | không | có |
| Tổng chi phí ước tính 5.600.000 đ cho 2 người. | không | không | có |

| Hồi quy | Câu hỏi | Công cụ bắt buộc | Đủ | Còn chuỗi sai sau soát | Đạt |
|---|---|---|---|---|---|
| q1 | Gợi ý chỗ leo núi săn mây tháng 10 | tim_diem_den | có | không | có |
| q2 | Chùa Cầu Hội An gần đây có quán ăn nào ngon? | quanh_dia_diem hoặc thong_tin_dia_diem | có | không kiểm | có |
| q3 | Phú Quốc thuộc tỉnh nào, tháng 3 đi được không? | tim_diem_den hoặc thang_nen_di | có | không | có |
| q4 | Tháng 12 nên đi biển ở đâu? | tim_diem_den | có | không kiểm | có |
| q5 | Khách sạn 3 sao ở Đà Lạt khoảng bao nhiêu tiền? | chi_phi_vung | có | không kiểm | có |

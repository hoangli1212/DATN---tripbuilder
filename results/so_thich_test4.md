# Hiểu sở thích – TEST4 (120 câu chatbot mới, báo cáo một lần)

Tạo bởi `train/danh_gia_app/danh_gia_test4.py`. TEST4 lấy mẫu (`lay_mau_test4.py`, seed 2029, loại câu đợt 1–3) và gán nhãn (`gan_nhan_cau_doc_lap_test4.py`) **sau khi** đóng băng bản “bỏ tên sản phẩm” (`so_thich_v2_dong_bang_3.md5`) và **trước khi** chạy mô hình; 45 câu có sở thích, 75 câu không. Bản sửa được phát triển trên đợt 1–3 (đã xem) – các số trên đợt đó không dùng để báo cáo.

| Cách | Đúng hoàn toàn | Đúng ở câu có sở thích | Tỉ lệ bịa (câu không có sở thích) | Chênh đúng so với v2 trước [KTC 95 %] |
|---|---|---|---|---|
| Bộ hiểu câu cũ (hieu_cau_ml) | 0,458 | 0,311 | 0,453 | −0,217 [−0,325; −0,108]* |
| Hiểu sở thích v2 (trước khi sửa) | 0,675 | 0,844 | 0,427 | – |
| v2 + bỏ tên sản phẩm (hiện tại) | 0,767 | 0,822 | 0,267 | +0,092 [+0,033; +0,158]* |

## Câu bản hiện tại còn sai

- “Tôi muốn biết thông tin về yêu cầu hồ sơ và giấy tờ cần thiết khi sử dụng dịch vụ du lịch tại Phawana Sweet Hotel.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Nghe hấp dẫn quá, vậy giá cả của những món quà lưu niệm ở đây như thế nào?” → ['Mua sắm'] (nhãn: –)
- “Interstella Hotel Dalat có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Thật tốt khi khách sạn có hồ bơi. Tôi muốn biết thêm về hồ bơi của khách sạn.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thông tin về hồ bơi của Samkhya Villas Ubud!” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Double D Hotel (SHA Extra Plus) có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thêm thông tin về các loại giấy tờ tùy thân và hồ sơ cần thiết để đặt phòng tại Minh Duc Luxury Hotel.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Thật không may, vậy tại Freedom Jungle Resort and Bar có hoạt động giải trí nào không?” → – (nhãn: ['Giải trí về đêm'])
- “Tôi không thấy thông tin về Phụ phí và Yêu cầu về hồ sơ và giấy tờ cần thiết cho chuyến du lịch ngắm hoa anh đào ở Mỹ trong bài viết. Bạn có” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Xin hãy cho tôi biết thời gian di chuyển của Visa Công Tác Mỹ từ Tp.Hồ Chí Minh là bao lâu?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Vậy ở Kubu Indah Dive & Spa Resort có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tên cửa hàng là Quà lưu niệm Núi Bà Đen, địa chỉ là 123 đường Lê Hồng Phong, phường Thới Hòa, thị xã Tân Châu, tỉnh An Giang.” → ['Mua sắm', 'Thiên nhiên & cảnh quan', 'Tâm linh', 'Văn hóa & lịch sử'] (nhãn: –)
- “Tôi thích những món quà lưu niệm độc đáo và có ý nghĩa, đặc biệt là những món đồ thủ công truyền thống của địa phương.” → ['Mua sắm', 'Văn hóa & lịch sử'] (nhãn: ['Mua sắm'])
- “Tại sao thông tin về quà lưu niệm của Thái Lan: Phuket - Đảo Phi Phi & Vịnh Phang Nga lại không được cung cấp?” → ['Mua sắm', 'Thiên nhiên & cảnh quan'] (nhãn: –)
- “Vậy còn phương tiện di chuyển đến Trung tâm Khám phá Singapore thì sao? Có dịch vụ đưa đón nào không?” → – (nhãn: ['Văn hóa & lịch sử'])
- “Một số món quà lưu niệm phổ biến của lễ hội té nước Songkran là gì?” → ['Mua sắm', 'Văn hóa & lịch sử'] (nhãn: ['Mua sắm'])
- “Được rồi, bạn có thể cho tôi biết khách sạn này có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thêm thông tin về các tour du lịch và hoạt động giải trí có sẵn tại Tatak Bunut Villa Nusa Ceningan.” → – (nhãn: ['Giải trí về đêm'])
- “Ồ, vậy hồ sơ và giấy tờ cần thiết để tham gia tour này gồm những gì?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn thêm địa điểm tham quan Động Batu vào lịch trình.” → – (nhãn: ['Thiên nhiên & cảnh quan'])
- “Tuyệt quá! Tôi rất thích bơi lội và tập thể dục, vì vậy tôi chắc chắn sẽ sử dụng hồ bơi và phòng tập thể dục. Bạn có thể cho tôi biết thêm t” → ['Giải trí về đêm', 'Thiên nhiên & cảnh quan', 'Ẩm thực'] (nhãn: ['Giải trí về đêm', 'Ẩm thực'])
- “Được rồi, vậy Quà lưu niệm và Dịch vụ bao gồm của sản phẩm du lịch Khu Vui Chơi Giải Trí Và Trải Nghiệm Học Đường Tại Biển Bồng Sơ là gì?” → ['Mua sắm'] (nhãn: –)
- “Tôi muốn biết lịch sử hình thành Gardens by the Bay” → ['Văn hóa & lịch sử'] (nhãn: ['Thiên nhiên & cảnh quan'])
- “Tôi muốn biết giá cả của những món quà lưu niệm này như thế nào?” → ['Mua sắm'] (nhãn: –)
- “Mình muốn biết về yêu cầu hồ sơ và giấy tờ cần thiết để đặt tour.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thêm thông tin về các tiện nghi của Royal Homestay. Nơi đây có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Cảm ơn bạn đã thông báo cho tôi về lịch trình của Biển Nhớ Homestay - Spa.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Chào bạn, tôi muốn tìm hiểu thông tin về tour du lịch Thái Lan: Bangkok - Pattaya (Vườn lan Nong Nooch, tặng Show Colosseum và Buffet tại Ba” → ['Giải trí về đêm'] (nhãn: –)

**Sau khi xem TEST4** đã sửa lỗi từ khóa “hồ” khớp “hồ sơ / hồ bơi / Hồ Chí Minh” (md5 mới `so_thich_v2_sau_test4.md5`). Bản sửa này **chưa đo trên bộ sạch** – các số trong bảng trên là của bản đóng băng `so_thich_v2_dong_bang_3.md5`. Chạy lại `danh_gia_test4.py` bây giờ sẽ cho số khác và không còn là phép đo độc lập.

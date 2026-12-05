# Hiểu sở thích – TEST5 (120 câu chatbot mới, báo cáo một lần)

Tạo bởi `train/danh_gia_app/danh_gia_test5.py`. TEST5 lấy mẫu (`lay_mau_test5.py`, seed 2030, loại câu đợt 1–4) và gán nhãn (`gan_nhan_cau_doc_lap_test5.py`, md5 `nhan_test5.md5`) **sau khi** đóng băng bản sửa “hồ sơ / hồ bơi” (`so_thich_v2_dong_bang_4.md5`) và **trước khi** chạy mô hình; 37 câu có sở thích, 83 câu không. Bản sửa được làm sau khi xem lỗi TEST4 – số trên TEST4 của nó không dùng để báo cáo.

| Cách | Đúng hoàn toàn | Đúng ở câu có sở thích | Tỉ lệ bịa (câu không có sở thích) | Chênh đúng so với v2 bản TEST4 [KTC 95 %] |
|---|---|---|---|---|
| Bộ hiểu câu cũ (hieu_cau_ml) | 0,425 | 0,297 | 0,518 | −0,325 [−0,425; −0,225]* |
| v2 bản TEST4 | 0,750 | 0,919 | 0,325 | – |
| v2 sửa “hồ sơ / hồ bơi” (hiện tại) | 0,833 | 0,919 | 0,205 | +0,083 [+0,033; +0,133]* |

## Câu bản hiện tại còn sai

- “Tôi muốn biết thêm thông tin về cách chế biến món cháo ếch Singapore” → – (nhãn: ['Ẩm thực'])
- “Chào bạn, mình có thể tham khảo thông tin về tour du lịch Thái Lan: Bangkok - Pattaya (Vườn lan Nong Nooch, tặng Show Colosseum và Buffet tạ” → ['Giải trí về đêm'] (nhãn: –)
- “Tôi rất bực mình khi không biết phương tiện di chuyển của tour du lịch Thái Lan: Bangkok - Pattaya (Vườn lan Nong Nooch, tặng Show Colosseum” → ['Giải trí về đêm'] (nhãn: –)
- “Tôi muốn biết lịch trình chi tiết của tour Pháp - Bỉ - Hà Lan: Trấn cổ Bruges, Lễ hội hoa Tulip Keukenhof (Giá đã bao gồm Lệ phí visa) trong” → ['Văn hóa & lịch sử'] (nhãn: –)
- “Tôi muốn biết thêm về yêu cầu về hồ sơ và giấy tờ cần thiết khi đặt phòng tại Neva Hotel Nha Trang.” → ['Giải trí về đêm', 'Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thêm thông tin về điện áp và ổ cắm ở Hồ Mây Resort.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn hỏi về chương trình du lịch Nha Trang - Chùa Long Sơn - Biển Nhũ Tiên - Vinwonder - Làng Gốm Bàu Trúc - Khám Phá Cao Tốc Mới - Kích” → ['Thiên nhiên & cảnh quan', 'Tâm linh', 'Văn hóa & lịch sử'] (nhãn: –)
- “Tôi muốn biết chi tiết về hồ sơ và giấy tờ cần thiết khi đặt phòng tại Full House Hotel Nha Trang.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thời gian tự do tham quan của vé máy bay giá rẻ đi Đà Lạt từ Sài Gòn” → ['Giải trí về đêm'] (nhãn: –)
- “Giá cho Vé Miễn xếp hàng tham quan Bảo tàng Vatican & nhà nguyện Sistine kèm hướng dẫn thoại là bao nhiêu?” → ['Văn hóa & lịch sử'] (nhãn: –)
- “Tôi rất buồn khi biết rằng khách sạn này không có hồ bơi. Tôi đã rất mong đợi được bơi lội trong hồ bơi.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Chúng tôi đã đến thăm một số ngôi chùa, một khu chợ nổi và một bãi biển. Nhưng tất cả đều rất đông đúc và ồn ào.” → ['Mua sắm', 'Thiên nhiên & cảnh quan', 'Tâm linh'] (nhãn: –)
- “Tôi muốn biết loại hình du lịch của tour Thái Lan: Pattaya - Bangkok (Vườn lan Nong Nooch, tặng Show Colosseum và Buffet tại BaiYoke Sky).” → ['Giải trí về đêm'] (nhãn: –)
- “Tôi muốn biết thêm về yêu cầu về hồ sơ và giấy tờ cần thiết khi đặt phòng tại A25 Hotel - 197 Thanh Nhan” → ['Giải trí về đêm', 'Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi muốn biết thêm thông tin về hồ bơi tại The Secret Con Dao.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “SH Hotel Kota Damansara có hồ bơi không?” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi vẫn còn hơi lo lắng. Tôi đã từng nghe nói rằng có một số công ty du lịch không uy tín, họ thường lừa đảo du khách.” → ['Thiên nhiên & cảnh quan'] (nhãn: –)
- “Tôi rất ngạc nhiên khi thấy chương trình tour du lịch Đà Lạt 3 ngày 3 đêm với giá chỉ 3.050.000đ. Tôi có thể biết thêm thông tin về các hoạt” → ['Mua sắm'] (nhãn: ['Giải trí về đêm', 'Mua sắm'])
- “Cảm ơn bạn! Vậy còn có những địa điểm mua sắm nào ở Phan Thiết - Mũi Né - Hòn Rơm - Đồi Cát Bay?” → ['Mua sắm', 'Thiên nhiên & cảnh quan'] (nhãn: ['Mua sắm'])
- “Ủa, sao tour Thái Lan: Pattaya - Bangkok (Bảo tàng Lighting Art & Vườn khinh khí cầu, tặng Show Alcazar và Buffet tại BaiYoke Sky) lại không” → ['Giải trí về đêm'] (nhãn: –)

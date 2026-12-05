# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)

Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) **3 yêu cầu** (không nêu sở thích / thích văn hóa / thích thiên nhiên): 3 ngày, 2 người, 12 triệu, tháng 11, **chỉ dùng khí hậu trung bình** (tắt dự báo thời tiết thật để kết quả tái lập được); số liệu mỗi vùng là trung bình 3 yêu cầu, khoảng tin cậy bootstrap theo vùng. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − không AI; âm = AI gọn hơn).

| | Trước rà soát | Sau rà soát |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | -1,1 [-4,0; +1,9] | **-1,3** [-4,0; +1,5] |
| trung vị | +0,1 | **-0,2** |
| số vùng AI đi XA hơn > 2 km/ngày | 12 | **11** |
| số vùng AI GỌN hơn > 2 km/ngày | 15 | **14** |
| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | 34 (11 vùng) | **0** |
| số điểm / chuyến (có AI) | 11,4 | 12,7 |
| tổng chi phí TB có AI / không AI (triệu đ) | 10,25 / 10,28 | 9,17 / 9,34 |

**Đọc kết quả:** rà soát dữ liệu loại hết điểm sai khỏi lịch (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, tin bất động sản…) và giảm chi phí ước lượng. Về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật **không khác biệt có ý nghĩa** ở cả hai phiên bản dữ liệu – khớp với ablation trên tập C (`lap_lich_tuan_tu.md`: đầy đủ − chỉ phổ biến + luật không khác biệt; chỉ khi bỏ RIÊNG mô hình hành vi, giữ ma trận cùng ngày, lịch mới đi xa hơn). **Đính chính:** bản trước của phép đo này (1 yêu cầu / vùng, dùng dự báo thời tiết thật lúc chạy) cho −5,7 km/ngày [−10,0; −1,5] – không tái lập được khi dự báo cập nhật và khi đo nhiều yêu cầu hơn; số đó đã bỏ.

| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |
|---|---|---|---|
| hue | -18,2 | -18,2 |  |
| mai_chau | +0,3 | -15,7 |  |
| my_tho_ben_tre | -4,9 | -12,6 | Đền Thờ Vua Hùng |
| cao_bang | +0,2 | -12,0 |  |
| vung_tau | +1,7 | -10,6 |  |
| phong_nha | +7,1 | -9,9 | Hang Sơn Đoòng, Hang Én, Phong Nha Kẻ Bàng |
| nha_trang | -12,4 | -9,3 |  |
| cat_ba | +2,1 | -7,5 |  |
| ha_noi | -5,8 | -5,8 |  |
| cat_tien | -2,7 | -5,5 |  |
| tay_nguyen | +2,6 | -5,0 |  |
| ninh_binh | -6,5 | -3,6 | Vườn Cây |
| moc_chau | -16,8 | -3,5 | Chiềng Khoa, Ngã Ba Pa Háng |
| tay_ninh | -10,6 | -2,4 | Hớn Quản, Lữ Quán Village - Camping Núi Bà Đen |
| da_nang_hoi_an | -9,1 | -1,3 |  |
| ninh_thuan | +3,7 | -0,4 |  |
| chau_doc | -2,5 | +0,0 |  |
| ly_son | +0,0 | +0,0 |  |
| tphcm | -12,9 | +0,6 | Bến Xe Miền Tây, Hồ Bơi, Vườn Hoa |
| quy_nhon | -13,2 | +0,6 |  |
| con_dao | +0,6 | +0,6 |  |
| ca_mau | +4,7 | +2,5 |  |
| tay_bac | +11,7 | +4,4 | Dãy núi Con Voi |
| can_tho | +12,6 | +4,5 |  |
| ha_tien | +3,3 | +4,8 |  |
| phan_thiet | -4,2 | +6,1 | Apec Mandala Wyndham Mũi Né Phan Thiết, Hòn Đỏ Mỹ Hiệp Phan Rang Ninh Thuận |
| da_lat | +6,1 | +6,3 |  |
| ha_giang | +11,6 | +6,4 |  |
| sa_pa | -2,1 | +7,8 | Dãy núi Hoàng Liên Sơn |
| phu_yen | -4,4 | +9,4 | An Chấn |
| ha_long | +19,8 | +12,2 | Biệt Thự Biển Hạ Long - Sun Grand City Feria - Sun Group, Dự Án Căn Hộ Biển Hạ Long -  Trực Tiếp CĐT |
| phu_quoc | +3,2 | +16,5 |  |

## Vùng AI vẫn đi xa hơn sau rà soát

- **phu_quoc** (+16,5 km/ngày): chỉ lịch có AI chọn Hòn Dừa, Hòn Rỏi, Vinwonders Phú Quốc, Đình Thần Nguyễn Trung Trực; chỉ lịch không AI chọn Bãi Vòng, Núi Hàm Ninh, Vinpearl Safari Phú Quốc.
- **ha_long** (+12,2 km/ngày): chỉ lịch có AI chọn Núi Yên Tử, Thiền Viện Trúc Lâm Yên Tử; chỉ lịch không AI chọn Chùa Hoa Yên.
- **sa_pa** (+7,8 km/ngày): chỉ lịch có AI chọn Bãi đá cổ Chapa, Vườn Quốc Gia Hoàng Liên Sơn; chỉ lịch không AI chọn Thác Tình Yêu.
- **da_lat** (+6,3 km/ngày): chỉ lịch có AI chọn Bảo Tàng Lâm Đồng, Chùa Linh Sơn (Đà Lạt); chỉ lịch không AI chọn Thác Cam Ly.
- **phu_yen** (+9,4 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **can_tho** (+4,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn Wat Pătum Wôngsa Som Rông.
- **ca_mau** (+2,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **ha_giang** (+6,4 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **ha_tien** (+4,8 km/ngày): chỉ lịch có AI chọn Hòn Đước; chỉ lịch không AI chọn –.
- **phan_thiet** (+6,1 km/ngày): chỉ lịch có AI chọn Chùa Pháp Hội; chỉ lịch không AI chọn Chùa Thiện Quang.
- **tay_bac** (+4,4 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.

Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour (tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.


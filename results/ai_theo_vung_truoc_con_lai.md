# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)

Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) **3 yêu cầu** (không nêu sở thích / thích văn hóa / thích thiên nhiên): 3 ngày, 2 người, 12 triệu, tháng 11, **chỉ dùng khí hậu trung bình** (tắt dự báo thời tiết thật để kết quả tái lập được); số liệu mỗi vùng là trung bình 3 yêu cầu, khoảng tin cậy bootstrap theo vùng. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − không AI; âm = AI gọn hơn).

| | Trước rà soát | Sau rà soát |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | +1,7 [-0,7; +3,9] | **+0,0** [-3,4; +3,5] |
| trung vị | +1,0 | **+0,0** |
| số vùng AI đi XA hơn > 2 km/ngày | 14 | **10** |
| số vùng AI GỌN hơn > 2 km/ngày | 5 | **12** |
| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | 21 (8 vùng) | **0** |
| số điểm / chuyến (có AI) | 10,7 | 11,7 |
| tổng chi phí TB có AI / không AI (triệu đ) | 9,99 / 9,92 | 8,93 / 8,88 |

**Đọc kết quả:** rà soát dữ liệu loại hết điểm sai khỏi lịch (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, tin bất động sản…) và giảm chi phí ước lượng. Về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật **không khác biệt có ý nghĩa** ở cả hai phiên bản dữ liệu – khớp với ablation trên tập C (`lap_lich_tuan_tu.md`: đầy đủ − chỉ phổ biến + luật không khác biệt; chỉ khi bỏ RIÊNG mô hình hành vi, giữ ma trận cùng ngày, lịch mới đi xa hơn). **Đính chính:** bản trước của phép đo này (1 yêu cầu / vùng, dùng dự báo thời tiết thật lúc chạy) cho −5,7 km/ngày [−10,0; −1,5] – không tái lập được khi dự báo cập nhật và khi đo nhiều yêu cầu hơn; số đó đã bỏ.

| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |
|---|---|---|---|
| mai_chau | +12,1 | -21,2 |  |
| ha_giang | +1,1 | -21,0 |  |
| hue | -18,2 | -18,2 |  |
| vung_tau | -0,9 | -10,8 |  |
| ninh_binh | +9,7 | -7,5 | Vườn Cây |
| my_tho_ben_tre | -5,2 | -7,0 | Đền Thờ Vua Hùng |
| tay_nguyen | +6,1 | -6,8 |  |
| phan_thiet | +3,3 | -5,4 |  |
| sa_pa | +0,5 | -3,6 |  |
| ninh_thuan | +7,4 | -3,4 |  |
| nha_trang | +0,9 | -2,3 |  |
| chau_doc | +5,3 | -2,2 | Núi Sam Châu Đốc An Giang |
| da_nang_hoi_an | -9,1 | -1,3 |  |
| ha_noi | -2,4 | -0,1 |  |
| ca_mau | +0,0 | +0,0 |  |
| ly_son | +0,0 | +0,0 |  |
| moc_chau | +0,0 | +0,0 | Chiềng Khoa |
| tay_bac | +0,0 | +0,0 |  |
| tay_ninh | +0,0 | +0,0 |  |
| tphcm | -12,9 | +0,6 | Bến Xe Miền Tây, Hồ Bơi, Vườn Hoa |
| cat_ba | +0,0 | +0,6 |  |
| phong_nha | +1,7 | +1,1 | Hang Sơn Đoòng, Phong Nha Kẻ Bàng |
| ha_long | +3,7 | +2,8 |  |
| phu_yen | +2,3 | +3,2 | An Chấn |
| con_dao | +4,5 | +4,5 |  |
| can_tho | +8,4 | +10,5 |  |
| da_lat | +10,5 | +10,5 |  |
| cao_bang | +0,2 | +10,8 |  |
| quy_nhon | +15,0 | +12,1 |  |
| phu_quoc | +2,7 | +13,3 |  |
| ha_tien | +9,2 | +16,3 |  |
| cat_tien | +0,0 | +24,6 | Sông Đồng Nai |

## Vùng AI vẫn đi xa hơn sau rà soát

- **phu_quoc** (+13,3 km/ngày): chỉ lịch có AI chọn Hòn Dừa, Hòn Rỏi, Vinwonders Phú Quốc, Đình Thần Nguyễn Trung Trực; chỉ lịch không AI chọn Bãi Vòng, Núi Hàm Ninh, Vinpearl Safari Phú Quốc.
- **ha_long** (+2,8 km/ngày): chỉ lịch có AI chọn Chùa Giải Oan, Thiền Viện Trúc Lâm Yên Tử; chỉ lịch không AI chọn Hòn Gà Chọi.
- **da_lat** (+10,5 km/ngày): chỉ lịch có AI chọn Bảo Tàng Lâm Đồng; chỉ lịch không AI chọn –.
- **quy_nhon** (+12,1 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **phu_yen** (+3,2 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **can_tho** (+10,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn Wat Pătum Wôngsa Som Rông.
- **con_dao** (+4,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **cao_bang** (+10,8 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **cat_tien** (+24,6 km/ngày): chỉ lịch có AI chọn Đức Mẹ Tà Pao; chỉ lịch không AI chọn Đức Mẹ Núi Cúi.
- **ha_tien** (+16,3 km/ngày): chỉ lịch có AI chọn Hòn Đước; chỉ lịch không AI chọn –.

Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour (tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.


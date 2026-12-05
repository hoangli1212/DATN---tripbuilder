# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)

Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) **3 yêu cầu** (không nêu sở thích / thích văn hóa / thích thiên nhiên): 3 ngày, 2 người, 12 triệu, tháng 11, **chỉ dùng khí hậu trung bình** (tắt dự báo thời tiết thật để kết quả tái lập được); số liệu mỗi vùng là trung bình 3 yêu cầu, khoảng tin cậy bootstrap theo vùng. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − không AI; âm = AI gọn hơn).

| | Trước rà soát | Sau rà soát |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | +1,7 [-0,7; +3,9] | **+1,5** [-1,4; +4,4] |
| trung vị | +1,0 | **+0,0** |
| số vùng AI đi XA hơn > 2 km/ngày | 14 | **12** |
| số vùng AI GỌN hơn > 2 km/ngày | 5 | **9** |
| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | 23 (8 vùng) | **0** |
| số điểm / chuyến (có AI) | 10,7 | 11,8 |
| tổng chi phí TB có AI / không AI (triệu đ) | 9,99 / 9,92 | 8,90 / 8,82 |

**Đọc kết quả:** rà soát dữ liệu loại hết điểm sai khỏi lịch (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, tin bất động sản…) và giảm chi phí ước lượng. Về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật **không khác biệt có ý nghĩa** ở cả hai phiên bản dữ liệu – khớp với ablation trên tập C (`lap_lich_tuan_tu.md`: đầy đủ − chỉ phổ biến + luật không khác biệt; chỉ khi bỏ RIÊNG mô hình hành vi, giữ ma trận cùng ngày, lịch mới đi xa hơn). **Đính chính:** bản trước của phép đo này (1 yêu cầu / vùng, dùng dự báo thời tiết thật lúc chạy) cho −5,7 km/ngày [−10,0; −1,5] – không tái lập được khi dự báo cập nhật và khi đo nhiều yêu cầu hơn; số đó đã bỏ.

| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |
|---|---|---|---|
| hue | -18,2 | -18,2 |  |
| vung_tau | -0,9 | -14,4 |  |
| my_tho_ben_tre | -5,2 | -7,0 | Đền Thờ Vua Hùng |
| tay_nguyen | +6,1 | -6,8 |  |
| phan_thiet | +3,3 | -5,4 |  |
| tphcm | -12,9 | -4,5 | Bến Xe Miền Tây, Hồ Bơi, Thành Sài Gòn, Vườn Hoa |
| sa_pa | +0,5 | -3,6 |  |
| ninh_thuan | +7,4 | -3,4 |  |
| nha_trang | +0,9 | -2,3 |  |
| chau_doc | +5,3 | -1,8 | Núi Sam Châu Đốc An Giang |
| ha_noi | -2,4 | -1,7 |  |
| ninh_binh | +9,7 | -1,7 | Vườn Cây |
| da_nang_hoi_an | -9,1 | -1,3 |  |
| ca_mau | +0,0 | +0,0 |  |
| ly_son | +0,0 | +0,0 |  |
| moc_chau | +0,0 | +0,0 | Chiềng Khoa |
| tay_bac | +0,0 | +0,0 |  |
| tay_ninh | +0,0 | +0,0 |  |
| cat_ba | +0,0 | +0,6 |  |
| phong_nha | +1,7 | +1,1 | Hang Sơn Đoòng, Phong Nha Kẻ Bàng |
| mai_chau | +12,1 | +2,7 |  |
| ha_long | +3,7 | +2,8 |  |
| phu_yen | +2,3 | +3,9 | An Chấn |
| con_dao | +4,5 | +4,5 |  |
| ha_giang | +1,1 | +4,8 |  |
| can_tho | +8,4 | +10,5 |  |
| da_lat | +10,5 | +10,5 |  |
| cao_bang | +0,2 | +10,8 |  |
| quy_nhon | +15,0 | +12,1 |  |
| phu_quoc | +2,7 | +15,4 |  |
| ha_tien | +9,2 | +16,3 |  |
| cat_tien | +0,0 | +24,6 | Sông Đồng Nai |

## Vùng AI vẫn đi xa hơn sau rà soát

- **phu_quoc** (+15,4 km/ngày): chỉ lịch có AI chọn Hòn Dừa, Hòn Rỏi; chỉ lịch không AI chọn Bãi Vòng, Vinpearl Safari Phú Quốc.
- **ha_long** (+2,8 km/ngày): chỉ lịch có AI chọn Chùa Giải Oan, Thiền Viện Trúc Lâm Yên Tử; chỉ lịch không AI chọn Hòn Gà Chọi.
- **da_lat** (+10,5 km/ngày): chỉ lịch có AI chọn Bảo Tàng Lâm Đồng; chỉ lịch không AI chọn –.
- **quy_nhon** (+12,1 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **phu_yen** (+3,9 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **can_tho** (+10,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn Wat Pătum Wôngsa Som Rông.
- **con_dao** (+4,5 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **cao_bang** (+10,8 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **cat_tien** (+24,6 km/ngày): chỉ lịch có AI chọn Đức Mẹ Tà Pao; chỉ lịch không AI chọn Đức Mẹ Núi Cúi.
- **ha_giang** (+4,8 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **ha_tien** (+16,3 km/ngày): chỉ lịch có AI chọn Hòn Đước; chỉ lịch không AI chọn –.
- **mai_chau** (+2,7 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.

Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour (tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.

## Cấu hình ứng dụng mới cho lịch nhiều ngày (mô hình “bao gồm”, `bao_gom.md`)

Cùng 32 vùng × 3 yêu cầu, dữ liệu sau rà soát; *có AI* = mô hình bao gồm (w_hv 1, w_cung 0), *không AI* = chỉ độ nổi tiếng + luật.

| | Cấu hình cũ (sau rà soát) | **Mô hình bao gồm** |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 %] | +1,5 [-1,4; +4,4] | **+2,9** [-1,3; +7,1] |
| trung vị | +0,0 | **+0,7** |
| số vùng AI đi XA hơn > 2 km/ngày | 12 | **15** |
| số vùng AI GỌN hơn > 2 km/ngày | 9 | **7** |
| lượt điểm sai dữ liệu được xếp vào lịch | 0 | **0** |
| số điểm / chuyến (có AI) | 11,8 | 11,1 |
| điểm / ngày có AI − không AI [KTC 95 %] | – | -0,15 [-0,25; -0,06] |
| tổng chi phí TB có AI / không AI (triệu đ) | 8,90 / 8,82 | 8,95 / 8,82 |

| Vùng | km/ngày (bao gồm − không AI) |
|---|---|
| tay_nguyen | -24,6 |
| can_tho | -18,0 |
| vung_tau | -14,8 |
| nha_trang | -14,4 |
| ha_tien | -8,2 |
| chau_doc | -7,9 |
| ninh_binh | -3,6 |
| mai_chau | -1,4 |
| ha_giang | -1,1 |
| hue | -0,9 |
| ha_long | -0,3 |
| cat_ba | +0,0 |
| ly_son | +0,0 |
| moc_chau | +0,0 |
| tay_bac | +0,0 |
| ca_mau | +0,2 |
| con_dao | +1,3 |
| tay_ninh | +5,0 |
| cat_tien | +5,1 |
| cao_bang | +5,8 |
| phan_thiet | +6,0 |
| my_tho_ben_tre | +6,6 |
| da_nang_hoi_an | +7,1 |
| ha_noi | +7,6 |
| quy_nhon | +9,7 |
| sa_pa | +12,1 |
| phu_quoc | +12,9 |
| phu_yen | +15,0 |
| ninh_thuan | +15,2 |
| da_lat | +15,6 |
| tphcm | +20,0 |
| phong_nha | +41,4 |


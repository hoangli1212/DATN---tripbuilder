# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)

Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) **3 yêu cầu** (không nêu sở thích / thích văn hóa / thích thiên nhiên): 3 ngày, 2 người, 12 triệu, tháng 11, **chỉ dùng khí hậu trung bình** (tắt dự báo thời tiết thật để kết quả tái lập được); số liệu mỗi vùng là trung bình 3 yêu cầu, khoảng tin cậy bootstrap theo vùng. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − không AI; âm = AI gọn hơn).

| | Trước rà soát | Sau rà soát |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | +1,7 [-0,7; +3,9] | **-1,0** [-4,1; +2,0] |
| trung vị | +1,0 | **+0,0** |
| số vùng AI đi XA hơn > 2 km/ngày | 14 | **12** |
| số vùng AI GỌN hơn > 2 km/ngày | 5 | **11** |
| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | 23 (8 vùng) | **0** |
| số điểm / chuyến (có AI) | 10,7 | 12,1 |
| tổng chi phí TB có AI / không AI (triệu đ) | 9,99 / 9,92 | 8,87 / 9,00 |

**Đọc kết quả:** rà soát dữ liệu loại hết điểm sai khỏi lịch (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, tin bất động sản…) và giảm chi phí ước lượng. Về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật **không khác biệt có ý nghĩa** ở cả hai phiên bản dữ liệu – khớp với ablation trên tập C (`lap_lich_tuan_tu.md`: đầy đủ − chỉ phổ biến + luật không khác biệt; chỉ khi bỏ RIÊNG mô hình hành vi, giữ ma trận cùng ngày, lịch mới đi xa hơn). **Đính chính:** bản trước của phép đo này (1 yêu cầu / vùng, dùng dự báo thời tiết thật lúc chạy) cho −5,7 km/ngày [−10,0; −1,5] – không tái lập được khi dự báo cập nhật và khi đo nhiều yêu cầu hơn; số đó đã bỏ.

| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |
|---|---|---|---|
| mai_chau | +12,1 | -27,5 |  |
| hue | -18,2 | -18,2 |  |
| sa_pa | +0,5 | -14,2 |  |
| vung_tau | -0,9 | -14,2 |  |
| cao_bang | +0,2 | -9,3 |  |
| nha_trang | +0,9 | -8,7 |  |
| my_tho_ben_tre | -5,2 | -7,0 | Đền Thờ Vua Hùng |
| tay_nguyen | +6,1 | -6,8 |  |
| cat_tien | +0,0 | -5,5 | Sông Đồng Nai |
| chau_doc | +5,3 | -3,7 | Núi Sam Châu Đốc An Giang |
| tphcm | -12,9 | -2,4 | Bến Xe Miền Tây, Hồ Bơi, Thành Sài Gòn, Vườn Hoa |
| ha_noi | -2,4 | -2,0 |  |
| da_nang_hoi_an | -9,1 | -1,3 |  |
| cat_ba | +0,0 | -0,3 |  |
| ca_mau | +0,0 | +0,0 |  |
| ly_son | +0,0 | +0,0 |  |
| moc_chau | +0,0 | +0,0 | Chiềng Khoa |
| tay_ninh | +0,0 | +0,0 |  |
| ha_long | +3,7 | +0,4 |  |
| phong_nha | +1,7 | +1,0 | Hang Sơn Đoòng, Phong Nha Kẻ Bàng |
| phu_yen | +2,3 | +3,9 | An Chấn |
| da_lat | +10,5 | +4,0 |  |
| con_dao | +4,5 | +4,1 |  |
| tay_bac | +0,0 | +4,4 |  |
| ninh_binh | +9,7 | +4,8 | Vườn Cây |
| phan_thiet | +3,3 | +5,8 |  |
| can_tho | +8,4 | +5,9 |  |
| ha_giang | +1,1 | +7,0 |  |
| quy_nhon | +15,0 | +8,0 |  |
| ninh_thuan | +7,4 | +11,8 |  |
| phu_quoc | +2,7 | +11,9 |  |
| ha_tien | +9,2 | +16,9 |  |

## Vùng AI vẫn đi xa hơn sau rà soát

- **phu_quoc** (+11,9 km/ngày): chỉ lịch có AI chọn Hòn Gầm Ghì, Hòn Mây Rút, Khu Du Lịch Suối Tranh, Đình Thần Nguyễn Trung Trực; chỉ lịch không AI chọn Hòn Dừa, Hòn Rỏi, Vinpearl Safari Phú Quốc.
- **ninh_binh** (+4,8 km/ngày): chỉ lịch có AI chọn Đàn Kính Thiên; chỉ lịch không AI chọn Vương Cung Thánh Đường Phú Nhai.
- **da_lat** (+4,0 km/ngày): chỉ lịch có AI chọn Chùa Linh Sơn (Đà Lạt), Thác Prenn; chỉ lịch không AI chọn Đồi Chè Cầu Đất.
- **quy_nhon** (+8,0 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **phu_yen** (+3,9 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **can_tho** (+5,9 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn Wat Pătum Wôngsa Som Rông.
- **con_dao** (+4,1 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **ha_giang** (+7,0 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **ha_tien** (+16,9 km/ngày): chỉ lịch có AI chọn Hòn Đước; chỉ lịch không AI chọn –.
- **ninh_thuan** (+11,8 km/ngày): chỉ lịch có AI chọn Vịnh Cam Ranh; chỉ lịch không AI chọn –.
- **phan_thiet** (+5,8 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.
- **tay_bac** (+4,4 km/ngày): chỉ lịch có AI chọn –; chỉ lịch không AI chọn –.

Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour (tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.

## Cấu hình ứng dụng mới cho lịch nhiều ngày (mô hình “bao gồm”, `bao_gom.md`)

Cùng 32 vùng × 3 yêu cầu, dữ liệu sau rà soát; *có AI* = mô hình bao gồm (w_hv 1, w_cung 0), *không AI* = chỉ độ nổi tiếng + luật.

| | Cấu hình cũ (sau rà soát) | **Mô hình bao gồm** |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 %] | -1,0 [-4,1; +2,0] | **+0,1** [-4,5; +4,6] |
| trung vị | +0,0 | **+0,0** |
| số vùng AI đi XA hơn > 2 km/ngày | 12 | **12** |
| số vùng AI GỌN hơn > 2 km/ngày | 11 | **12** |
| lượt điểm sai dữ liệu được xếp vào lịch | 0 | **0** |
| số điểm / chuyến (có AI) | 12,1 | 11,4 |
| điểm / ngày có AI − không AI [KTC 95 %] | – | -0,17 [-0,28; -0,08] |
| tổng chi phí TB có AI / không AI (triệu đ) | 8,87 / 9,00 | 8,99 / 9,00 |

| Vùng | km/ngày (bao gồm − không AI) |
|---|---|
| nha_trang | -26,0 |
| tay_nguyen | -24,6 |
| can_tho | -22,6 |
| vung_tau | -17,2 |
| ha_giang | -17,1 |
| mai_chau | -14,8 |
| sa_pa | -10,1 |
| chau_doc | -7,9 |
| ha_long | -6,0 |
| cat_tien | -4,3 |
| ninh_binh | -3,6 |
| cao_bang | -2,9 |
| hue | -0,9 |
| ca_mau | +0,0 |
| cat_ba | +0,0 |
| ly_son | +0,0 |
| moc_chau | +0,0 |
| con_dao | +0,4 |
| ha_tien | +1,3 |
| quy_nhon | +1,6 |
| tay_ninh | +5,5 |
| my_tho_ben_tre | +6,6 |
| da_nang_hoi_an | +7,1 |
| da_lat | +7,4 |
| ha_noi | +7,8 |
| tay_bac | +13,7 |
| phu_yen | +15,0 |
| phu_quoc | +15,7 |
| phong_nha | +16,5 |
| tphcm | +20,0 |
| phan_thiet | +21,1 |
| ninh_thuan | +23,0 |


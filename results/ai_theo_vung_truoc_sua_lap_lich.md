# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)

Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) một yêu cầu cố định: 3 ngày, 2 người, 12 triệu, không nêu sở thích, khởi hành thứ Hai 16/11/2026. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − không AI; âm = AI gọn hơn). Một yêu cầu mỗi vùng → kết quả từng vùng nhiễu; nhìn tổng thể.

| | Trước rà soát | Sau rà soát |
|---|---|---|
| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | -1,1 [-6,3; +4,1] | **-5,7** [-10,0; -1,5] |
| trung vị | +0,9 | **-1,6** |
| số vùng AI đi XA hơn > 2 km/ngày | 15 | **4** |
| số vùng AI GỌN hơn > 2 km/ngày | 10 | **15** |
| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | 16 (7 vùng) | **0** |
| số điểm / chuyến (có AI) | 11,2 | 12,8 |
| tổng chi phí TB có AI / không AI (triệu đ) | 10,34 / 10,35 | 9,27 / 9,64 |

**Đọc kết quả:** trước rà soát, điểm dữ liệu sai (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, tin bất động sản…) lọt vào lịch ở cả hai cấu hình và làm nhiễu so sánh: một nửa số vùng AI đi xa hơn. Sau rà soát, AI gọn hơn ở đa số vùng – phù hợp kết quả ablation trên tập kiểm tra (Chương 4). Các vùng AI vẫn đi xa hơn được liệt kê dưới đây, đã xem từng điểm khác nhau.

| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |
|---|---|---|---|
| ninh_binh | +15,4 | -32,4 | Vườn Cây |
| tphcm | -15,7 | -30,6 | Bến Xe Miền Tây, Hồ Bơi, Vườn Hoa |
| cao_bang | -22,1 | -25,2 |  |
| cat_tien | -20,6 | -23,1 |  |
| vung_tau | +10,5 | -22,2 |  |
| phu_yen | -36,5 | -18,0 | An Chấn |
| can_tho | +4,8 | -17,5 |  |
| da_nang_hoi_an | -17,3 | -17,3 |  |
| ninh_thuan | +2,4 | -13,0 |  |
| sa_pa | -6,0 | -10,9 |  |
| da_lat | -6,8 | -6,8 |  |
| chau_doc | -1,8 | -5,6 |  |
| cat_ba | +2,7 | -5,6 |  |
| nha_trang | +3,0 | -3,3 |  |
| tay_nguyen | +10,9 | -2,5 |  |
| quy_nhon | +1,7 | -1,8 |  |
| con_dao | -1,4 | -1,4 |  |
| tay_ninh | +14,1 | -0,8 | Lữ Quán Village - Camping Núi Bà Đen |
| ha_noi | -0,7 | -0,6 |  |
| ca_mau | +8,1 | +0,0 |  |
| ha_giang | +6,2 | +0,0 |  |
| ly_son | +0,0 | +0,0 |  |
| mai_chau | -27,1 | +0,0 |  |
| moc_chau | -24,3 | +0,0 | Chiềng Khoa, Ngã Ba Pa Háng |
| tay_bac | +46,0 | +0,0 |  |
| my_tho_ben_tre | +3,5 | +0,2 | Đền Thờ Vua Hùng |
| hue | +0,2 | +0,2 |  |
| phong_nha | +4,5 | +2,0 | Phong Nha Kẻ Bàng |
| ha_tien | +6,6 | +3,7 |  |
| phan_thiet | -0,3 | +6,2 |  |
| ha_long | -3,8 | +19,1 |  |
| phu_quoc | +7,8 | +24,1 |  |

## Vùng AI vẫn đi xa hơn sau rà soát

- **phu_quoc** (+24,1 km/ngày): chỉ lịch có AI chọn Bãi Khem, Di Tích Lịch Sử Nhà Tù Phú Quốc, Hòn Dừa, Hòn Rỏi, Long Beach, Làng Chài Hàm Ninh, Thị trấn Địa Trung Hải (Sunset Town), Vinwonders Phú Quốc, Đình Thần Nguyễn Trung Trực; chỉ lịch không AI chọn Hòn Thơm, Vinpearl Safari Phú Quốc.
- **ha_long** (+19,1 km/ngày): chỉ lịch có AI chọn Chùa Ba Vàng, Hang Luồn; chỉ lịch không AI chọn Chùa Hoa Yên, Núi Yên Tử.
- **ha_tien** (+3,7 km/ngày): chỉ lịch có AI chọn Hòn Một, Hòn Đước; chỉ lịch không AI chọn Hòn Đá Lửa.
- **phan_thiet** (+6,2 km/ngày): chỉ lịch có AI chọn Chùa Pháp Hội, Chùa Thiện Quang, Lâu đài Rượu Vang; chỉ lịch không AI chọn –.

Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour (tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.


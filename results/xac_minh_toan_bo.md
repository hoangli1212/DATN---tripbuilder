# Xác minh toàn bộ danh mục địa điểm

Tạo bởi `xu_ly/xac_minh_toan_bo.py` (tiêu chí ghi trong docstring trước khi chạy). Đối chiếu **mọi** điểm trong bộ lập lịch (1813 điểm, 702 đã bị loại khỏi gợi ý) với Wikidata, GeoNames, OSM, Overture – ngoại tuyến. Chi tiết: `data_vn/toan_quoc/xac_minh_toan_bo.csv`.

## Mức bằng chứng (điểm đang dùng, chưa bị loại)

| Mức | Tự xếp vào lịch | Chỉ hiện khi tìm | Tổng |
|---|---|---|---|
| tay | 155 | 0 | 155 |
| hinh_hoc | 683 | 240 | 923 |
| overture_hv | 2 | 6 | 8 |
| chi_overture | 0 | 24 | 24 |
| chi_hanh_vi | 1 | 0 | 1 |
| khong | 0 | 0 | 0 |
| **tổng** | 841 | 270 | 1111 |

## Cảnh báo (điểm đang dùng)

| Cảnh báo | Tự xếp | Chỉ hiện khi tìm |
|---|---|---|
| lech_toa_do | 0 | 2 |
| xa_vung | 72 | 23 |
| trung_lap | 2 | 0 |
| ten_nghi_ngo | 6 | 0 |
| bien_o_vung_noi_dia | 3 | 2 |

## Điểm TỰ XẾP cần xem (bằng chứng yếu hoặc có cảnh báo)

| Vùng | Điểm | Mức | Cảnh báo | Tour / ảnh | Nguồn xa (tên khớp) |
|---|---|---|---|---|---|
| cat_tien | Biển Lạc | hinh_hoc | bien_o_vung_noi_dia | 0 / 0 |  |
| da_lat | Thác Pongour | hinh_hoc | xa_vung | 64 / 3 |  |
| da_lat | Hòn Giao | hinh_hoc | xa_vung | 14 / 0 |  |
| da_lat | Hòn Bà | hinh_hoc | xa_vung | 1 / 0 |  |
| da_lat | Vườn quốc gia Bidoup Núi Bà | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Chùa Hoa Yên | hinh_hoc | xa_vung | 116 / 0 |  |
| ha_long | Chùa Đồng | hinh_hoc | xa_vung | 59 / 1 |  |
| ha_long | Núi Yên Tử | hinh_hoc | xa_vung | 42 / 0 |  |
| ha_long | Thiền Viện Trúc Lâm Yên Tử | hinh_hoc | xa_vung | 22 / 0 |  |
| ha_long | Chùa Giải Oan | hinh_hoc | xa_vung | 18 / 0 |  |
| ha_long | Sông Bạch Đằng | hinh_hoc | xa_vung | 6 / 0 | gn1591512 (1.00, 18.3 km) |
| ha_long | Bãi Biển Đồ Sơn | hinh_hoc | xa_vung | 2 / 0 |  |
| ha_long | Chợ Hạ Long | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Vườn quốc gia Bái Tử Long | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Tuyệt Tình Cốc | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Nhà Hát Lớn Hải Phòng | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Cao Lương | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_long | Vườn quốc gia Cát Bà | hinh_hoc | xa_vung | 2 / 0 |  |
| ha_long | Hòn Dáu | hinh_hoc | xa_vung | 2 / 0 |  |
| ha_long | Khu dự trữ sinh quyển châu thổ sông Hồng | hinh_hoc | xa_vung | 2 / 0 |  |
| ha_noi | Đền Quán Thánh | hinh_hoc | ten_nghi_ngo | 33 / 16 |  |
| ha_noi | Đền Hùng | hinh_hoc | xa_vung | 19 / 0 |  |
| ha_noi | Động Hương Tích | hinh_hoc | xa_vung | 10 / 0 |  |
| ha_noi | Nhà Thờ Đá Tam Đảo | hinh_hoc | xa_vung | 6 / 0 |  |
| ha_noi | Chùa Vĩnh Nghiêm | hinh_hoc | xa_vung | 3 / 0 |  |
| ha_noi | Chùa Mía | hinh_hoc | xa_vung | 3 / 0 |  |
| ha_noi | Núi Tản Viên | hinh_hoc | xa_vung | 2 / 1 |  |
| ha_noi | Lăng Ngô Quyền | hinh_hoc | xa_vung | 1 / 1 |  |
| ha_noi | Đền Và | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Quảng Trường Hùng Vương | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Viên Sơn | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Chùa Côn Sơn | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Thành Cổ Sơn Tây | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Thiền Viện Trúc Lâm Tây Thiên | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Văn miếu Xích Đằng | hinh_hoc | xa_vung | 2 / 0 |  |
| ha_noi | Văn miếu Mao Điền | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Núi Hàm Lợn | hinh_hoc | xa_vung | 1 / 0 |  |
| ha_noi | Hồ Đại Lải | hinh_hoc | xa_vung | 1 / 0 |  |
| hue | Thung lũng A Sầu | hinh_hoc | xa_vung | 0 / 0 |  |
| hue | Đầm Lập An | tay | xa_vung | 0 / 0 |  |
| hue | Vịnh Lăng Cô | tay | xa_vung | 0 / 0 |  |
| hue | Thác Đỗ Quyên (Bạch Mã) | tay | xa_vung | 0 / 0 |  |
| hue | Vườn quốc gia Bạch Mã | tay | xa_vung | 0 / 0 |  |
| hue | Đầm Cầu Hai | tay | xa_vung | 0 / 0 |  |
| hue | Vọng Hải Đài (Bạch Mã) | tay | xa_vung | 0 / 0 |  |
| hue | Chùa Thánh Duyên | tay | xa_vung | 0 / 0 |  |
| hue | Cầu Tư Hiền | tay | xa_vung | 0 / 0 |  |
| nha_trang | Đảo Bình Ba | hinh_hoc | xa_vung | 50 / 0 |  |
| nha_trang | Dốc Lết | hinh_hoc | xa_vung | 33 / 0 |  |
| nha_trang | Chùa Từ Vân (chùa ốc Cam Ranh) | hinh_hoc | xa_vung | 20 / 0 |  |
| nha_trang | Thác Yang Bay | hinh_hoc | xa_vung | 15 / 1 | Q10825677 (0.96, 30.0 km) |
| nha_trang | Đèo Phượng Hoàng | hinh_hoc | xa_vung | 1 / 0 |  |
| nha_trang | Hòn Lớn | hinh_hoc | xa_vung | 1 / 0 |  |
| ninh_binh | Bãi Biển Sầm Sơn | hinh_hoc | bien_o_vung_noi_dia | 1 / 0 |  |
| phan_thiet | Dinh Thầy Thím | hinh_hoc | xa_vung | 7 / 0 |  |
| phan_thiet | Chùa Pháp Hội | hinh_hoc | xa_vung | 1 / 0 |  |
| phu_quoc | Thị trấn Địa Trung Hải (Sunset Town) | chi_hanh_vi |  | 30 / 1 |  |
| phu_quoc | Dinh Cậu | hinh_hoc | trung_lap | 135 / 4 |  |
| phu_quoc | Chợ Đêm Dinh Cậu | hinh_hoc | trung_lap | 46 / 3 |  |
| quy_nhon | Núi Bà | hinh_hoc | xa_vung | 6 / 0 |  |
| quy_nhon | Núi Ông | hinh_hoc | xa_vung | 2 / 0 |  |
| sa_pa | Núi Hoàng Liên Sơn | hinh_hoc | xa_vung | 30 / 5 |  |
| sa_pa | Dinh Hoàng A Tưởng | hinh_hoc | xa_vung | 22 / 0 |  |
| sa_pa | Chợ Bắc Hà | hinh_hoc | xa_vung | 22 / 0 |  |
| sa_pa | Chợ Cán Cấu | hinh_hoc | xa_vung | 7 / 0 |  |
| sa_pa | Đền Bắc Hà | hinh_hoc | xa_vung | 2 / 0 |  |
| sa_pa | Bãi đá cổ Chapa | hinh_hoc | bien_o_vung_noi_dia | 1 / 0 |  |
| tay_nguyen | Làng Cà Phê Trung Nguyên | hinh_hoc | ten_nghi_ngo | 45 / 1 |  |
| tay_nguyen | Bảo Tàng Thế Giới Cà Phê | hinh_hoc | ten_nghi_ngo | 45 / 0 |  |
| tay_nguyen | Hồ Lắk | hinh_hoc | xa_vung | 39 / 0 |  |
| tay_nguyen | Buôn Jun | hinh_hoc | xa_vung | 30 / 2 |  |
| tay_nguyen | Chư Yang Sin | hinh_hoc | xa_vung | 2 / 0 |  |
| tay_nguyen | Nâm Nung | hinh_hoc | xa_vung | 1 / 0 | Q10801969 (1.00, 14.4 km) |
| tay_nguyen | Vườn Quốc Gia Yok Đôn | hinh_hoc | xa_vung | 1 / 0 | Q286546 (1.00, 16.6 km) |
| tphcm | Địa đạo Củ Chi | hinh_hoc | xa_vung | 64 / 3 |  |
| tphcm | Thác Giang Điền | hinh_hoc | xa_vung | 4 / 5 |  |
| tphcm | Đại Nam Văn Hiến | hinh_hoc | xa_vung | 3 / 6 |  |
| tphcm | Chùa Quán Thế Âm | hinh_hoc | ten_nghi_ngo | 1 / 0 |  |
| tphcm | Hội quán Quỳnh Phủ | hinh_hoc | ten_nghi_ngo | 0 / 6 |  |
| tphcm | Hội quán Ôn Lăng | hinh_hoc | ten_nghi_ngo | 0 / 8 |  |
| vung_tau | Hồ Cốc | hinh_hoc | xa_vung | 31 / 3 |  |
| vung_tau | Rừng Ngập Mặn Cần Giờ | hinh_hoc | xa_vung | 7 / 0 |  |
| vung_tau | Thiền Viện Thường Chiếu | hinh_hoc | xa_vung | 6 / 0 |  |
| vung_tau | Biển Hồ Cốc | hinh_hoc | xa_vung | 1 / 0 |  |

## Quy trình và độ tin cậy của phép đối chiếu

- **Hai lỗi của chính phép đối chiếu, phát hiện khi kiểm mẫu và đã sửa:** (1) 995 điểm mở rộng cùng mã `ma_dd = -1` nên tra theo mã cho xác nhận giả – nay chỉ tra theo mã khi mã hợp lệ và tên khớp; (2) quy tắc “tên ngắn nằm trong tên dài” xác nhận nhầm theo tên thị trấn / tỉnh (“Chợ Đêm Định Quán” ↔ thị trấn Định Quán) và theo tên đền khác (“Đền Trần” ↔ “Đền Trấn Vũ”) – nay khu dân cư / hành chính (GeoNames lớp P, A) chỉ tính khi chính điểm là làng / bản / phố, và “nằm trong” chỉ tính khi tên ngắn phủ ≥ 75 % tên dài. Kiểm mẫu 40 điểm xác nhận (trước khi siết bước 2b): 39 đúng.
- **Đã thử và bỏ:** cờ “tên chứa địa danh hành chính ở xa” – gần như toàn báo nhầm (tên phố / công viên trùng tên địa danh khác: “Chợ Đồng Xuân”, “Công viên Thống Nhất”).
- **Tra trực tuyến** (`xu_ly/xac_minh_truc_tuyen.py`, Wikidata + Nominatim, chỉ gửi tên địa điểm): 44 điểm tự xếp bằng chứng yếu → 14 xác nhận; 7 loại (tên cả vùng, tên chung, trùng, nhà dòng tu); 19 không tìm thấy và chỉ có Overture → **không tự xếp nữa** (trường `an`, nhãn “chưa xác minh vị trí”, vẫn tìm / thêm được); điểm có nhiều tour / ảnh giữ lại.
- **Mẫu 40 điểm ẩn chỉ có Overture** (`xac_minh_truc_tuyen_mau.csv`, seed 11): 9 xác nhận, 3 lệch, 28 không thấy – phần lớn do tên tiếng Anh (“Red Sand Dunes”, “Thang Long Water Puppet Theatre”) không khớp tên tiếng Việt; đọc tay: ~6/40 là rác (tên phố, tên huyện, công ty), ~6–8/40 là bản tiếng Anh trùng điểm đã có. 18 điểm rác (mẫu + duyệt danh sách tên) đã loại.
- **Tra trực tuyến TẤT CẢ điểm còn bằng chứng yếu** (13/11/2026, `xac_minh_truc_tuyen.py --con-lai`, 659 điểm; quy tắc đặt trước khi xem kết quả): 60 xác nhận; 566 điểm ẩn không thấy / lệch > 2 km và **không có tour / ảnh nào → bỏ khỏi danh mục** (đọc mẫu 25: phần lớn là trạm BOT, hồ bơi, nhóm đạo, du thuyền, khách sạn, bản tiếng Anh trùng – vài điểm thật như “Bãi biển Hà My” cũng bị bỏ, chỉ mất khả năng tìm theo tên); 26 điểm ẩn có tour / ảnh giữ lại kèm nhãn “chưa xác minh vị trí”; 7 điểm tự xếp không thấy (tên tiếng Anh): kiểm tay toạ độ 3 điểm khớp vị trí thật (Sunset Town, Long Beach Phú Quốc, Bãi biển Hùng Thắng), 4 điểm còn lại không tự xếp nữa.
- **Trùng tên tiếng Anh / không dấu** (`xu_ly/loc_trung_ten_anh.py`): 12 cặp ứng viên, đọc tay 2 cặp trùng thật (Hang Pắc Bó ↔ Pác Bó, Vườn Hoa Đà Lạt ↔ Vườn Hoa Thành Phố Đà Lạt) → không tự xếp bản trùng; bản tiếng Anh dịch nghĩa (“Red Sand Dunes”) không bắt được bằng so tên, nhưng đã bị bỏ ở bước trên nếu không có bằng chứng.
- `bien_o_vung_noi_dia` tìm ra “Biển Thịnh Long” có toạ độ giữa Hoàn Kiếm (đã loại); các cờ khác là điểm thật (hồ “Biển Lạc”, “Bãi đá cổ Sa Pa”). `xa_vung` phần lớn là điểm đi trong ngày có thật (Yên Tử từ Hạ Long, Củ Chi từ TP.HCM); `ten_nghi_ngo` là báo nhầm (“Đền Quán Thánh”, “Hội quán”); `trung_lap` còn lại: Dinh Cậu / Chợ Đêm Dinh Cậu là hai nơi khác nhau.
- **Giá vé** (13/11/2026): 162 điểm tự xếp có giá “ước lượng theo loại” > 0 được rà lại – 30 điểm có giá từ trang du lịch / báo chí (tra web, ghi URL từng điểm; chưa phải bảng giá chính thức, nhiều nguồn mâu thuẫn), 45 điểm kiểm tay là không bán vé riêng (núi, đài tưởng niệm, đền chùa, công trình ngoài trời), 4 điểm loại / 4 điểm không tự xếp (không mở cửa đón khách, không còn tồn tại, tên đường, tên cả đảo / xã); ~80 điểm còn lại không tìm được giá trên web, vẫn ước lượng. Sai lớn nhất được sửa: VinWonders Phú Quốc 200.000 → 950.000 đ. **Giờ mở cửa** phần lớn vẫn ước lượng theo loại (OSM chỉ có giờ cho 51 / 1.301 điểm); 6 điểm có giờ từ trang du lịch. Mức tin cậy ghi trên từng điểm.

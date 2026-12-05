# Rà soát dữ liệu địa điểm toàn quốc (11/2026)

Tạo bởi `xu_ly/ra_soat_du_lieu_toan_quoc.py`. Danh mục: 1813 điểm / 32 vùng (907 điểm tự xếp, 906 điểm ẩn chỉ thêm khi người dùng tìm). 156 điểm rà soát tay (Đà Nẵng – Hội An – Huế) giữ nguyên. Sửa ghi ở `ung_dung/sua_du_lieu_toan_quoc.csv` (2396 dòng), áp khi nạp bộ lập lịch – dữ liệu gốc không đổi.

## Vì sao rà soát

Ca thử ở Phong Nha: lịch *không AI* xếp **Hang Sơn Đoòng** như một điểm 90 phút, vé 250.000 đ, cách khách sạn 1,8 km – thực tế là tour thám hiểm 4 ngày (~70 triệu đồng), toạ độ lệch 17 km. Kiểm tra toàn quốc cho thấy đây là lỗi hệ thống của bước ước lượng, không phải lỗi đơn lẻ.

## Số lượng sửa theo quy tắc

| Trường | Quy tắc | Số dòng |
|---|---|---|
| an | thu_cong | 26 |
| an | xac_minh_vi_tri | 4 |
| gia_ve | gia_theo_loai | 1355 |
| gia_ve | thu_cong | 122 |
| lat_lon | thu_cong | 7 |
| loai_bo | khong_phai_diem_tham_quan | 84 |
| loai_bo | thu_cong | 50 |
| loai_bo | xac_minh_vi_tri | 566 |
| mo_dong | gio_theo_loai | 114 |
| mo_dong | thu_cong | 6 |
| nhom | nhom_theo_ten | 16 |
| nhom | thu_cong | 1 |
| phut | thoi_luong_theo_loai | 45 |

## 1. Giá vé ước lượng

1604/1657 điểm toàn quốc có giá vé **ước lượng**. Cách cũ: P75 giá có nguồn cùng nhóm → mọi cho / chùa / bãi biển bị gán vé. Cách mới: trung vị giá **có nguồn** cùng *loại* (từ khoá đầu tên, n ≥ 3), loại vào tự do = 0 đ, còn lại trung vị nhóm.

| Loại (từ khoá đầu tên) | Điểm có nguồn | Giá dùng (đ) | Căn cứ |
|---|---|---|---|
| vuon_quoc_gia | 1 | 60.000 | mức vé phổ biến |
| hang_dong | 6 | 125.000 | trung vị 6 điểm có nguồn |
| thac | 6 | 35.000 | trung vị 6 điểm có nguồn |
| thap_cham | 3 | 30.000 | trung vị 3 điểm có nguồn |
| bao_tang | 14 | 30.000 | trung vị 14 điểm có nguồn |
| lang_mo | 8 | 50.000 | trung vị 8 điểm có nguồn |
| dao | 4 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| nui | 3 | 170.000 | trung vị 3 điểm có nguồn |
| tuong_dai | 3 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| cho_dem | 5 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| cho | 10 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| tam_linh | 26 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| bien | 10 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| ho_song | 7 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| cau_pho | 23 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| cong_vien | 8 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |
| nghia_trang | 0 | 0 | miễn phí vào cửa (trung vị điểm có nguồn = 0 đ) |

| Nhóm | Giá ước lượng TB cũ | Giá ước lượng TB mới | Trung vị giá có nguồn |
|---|---|---|---|
| Bảo tàng & nghệ thuật | 50.000 | 29.463 | 30.000 |
| Chợ & mua sắm | 102.500 | 0 | 0 |
| Công viên. hồ & cảnh quan | 0 | 2.416 | 0 |
| Di tích lịch sử | 150.000 | 40.735 | 50.000 |
| Quảng trường. phố & công trình | 80.000 | 0 | 0 |
| Thiên nhiên | 250.000 | 22.302 | 0 |
| Vui chơi giải trí | 675.000 | 216.111 | 200.000 |
| Đền. chùa & nhà thờ | 42.500 | 1.094 | 0 |

Giá mới là **vé vào cửa**; phí đò, cáp treo, xe điện, gửi xe (nếu có) ghi trong lưu ý của điểm.

## 2. Sửa thủ công (có bằng chứng)

| Vùng | Điểm | Sửa | Lý do / bằng chứng |
|---|---|---|---|
| ca_mau | Vườn Quốc Gia U Minh Thượng | gia_ve → 10000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/vuon-quoc-gia-u-minh-thuong-19012 (chỉ vé cổng) |
| can_tho | Kiến An Cung | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| can_tho | Nhà Cổ Bình Thủy | gia_ve → 15000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnambooking.com …/blog-du-lich/nha-co-binh-thuy-can-tho.html (vé do gia chủ thu) |
| can_tho | Sông Hậu | lat_lon → 10.0341;105.7880 | toạ độ cũ ở cửa sông (cách Cần Thơ 74 km); trải nghiệm sông Hậu bắt đầu ở bến Ninh Kiều (lệch 74.3 km) |
| cao_bang | Hang Pắc Bó | an → 1 | Trùng với “Pác Bó” (cùng khu di tích, cách 0,3 km) – không tự xếp, vẫn tìm được. |
| cat_ba | Bãi Xuân Đám | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| cat_ba | Bãi tắm Tùng Thu | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| cat_ba | Hang Quân Y | gia_ve → 80000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/huong-dan-di-hang-quan-y-cat-ba-lich-su-gia-ve-gio-mo-cua-3171 |
| cat_ba | Thung lũng hoa Cát Bà | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| cat_ba | Vườn Quốc Gia Cát Bà | gia_ve → 160000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/cat-ba-national-park |
| cat_ba | Động Trung Trang | gia_ve → 120000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/cat-ba-national-park; sunparadiseland.com (vé chung Ngự Lâm – Kim Giao – Trung Trang) |
| cat_tien | Núi Chứa Chan | gia_ve → 200000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/cap-treo-nui-chua-chan-dong-nai (cáp treo khứ hồi; đi bộ không mất vé cáp) |
| cat_tien | Sông Đồng Nai | loại khỏi gợi ý | Sông chảy qua nhiều tỉnh, toạ độ cách khu Cát Tiên 67 km; qua sông đã gồm khi vào Vườn quốc gia Nam Cát Tiên. |
| cat_tien | Vườn Quốc Gia Nam Cát Tiên | gia_ve → 60000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/vuon-quoc-gia-cat-tien |
| cat_tien | Vạn Thủy Tú | loại khỏi gợi ý | Thuộc Phan Thiết, cách khu Cát Tiên 74 km (gán nhầm vùng). |
| chau_doc | Lâm Viên Núi Cấm | gia_ve → 340000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): xaluannews.com/article/3635127 (cáp treo khứ hồi 320.000 + cổng 20.000; nguồn khác 180.000 – lấy mức cao cho ngân sách) |
| chau_doc | Nhà Mồ Ba Chúc | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| chau_doc | Núi Cô Tô | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| chau_doc | Núi Sam | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| chau_doc | Núi Sam Châu Đốc An Giang | loại khỏi gợi ý | Trùng “Núi Sam” (cùng núi, tên kèm tỉnh). |
| chau_doc | Núi Tà Pạ | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| chau_doc | Vườn quốc gia Tràm Chim | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/vuon-quoc-gia-tram-chim-dong-thap-muoi-thu-nho-mua-nuoc-noi-12162 (vé cổng, bảng 7/2023; thuyền thuê riêng) |
| con_dao | Côn Sơn | an → 1 | Tên cả đảo chính, không phải một điểm – không tự xếp, vẫn tìm được. |
| con_dao | Trại Phú Tường | gia_ve → 50000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-tu-con-dao (vé chung cụm di tích nhà tù, dùng cả ngày) |
| con_dao | Vườn Quốc Gia Côn Đảo | gia_ve → 60000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vnexpress.net/cam-nang-du-lich-con-dao-4445727 |
| da_lat | Bảo Tàng Lâm Đồng | gia_ve → 10000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/bao-tang-lam-dong-da-lat |
| da_lat | Bảo Tàng Lâm Đồng | mo_dong → 07:30-17:00 | giờ theo trang du lịch (vinpearl.com/vi/bao-tang-lam-dong-da-lat): 7:30–11:30, 13:30–17:00 |
| da_lat | Dinh Bảo Đại 1 | gia_ve → 90000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): finhay.com.vn/dia-diem-du-lich-da-lat (2026; vietnambooking 2024 ghi 30.000 đ) |
| da_lat | Thác Cam Ly | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamdrive.com/ticket-prices-to-visit-attractions-in-da-lat |
| da_lat | Thác Prenn | gia_ve → 250000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/bai-viet-du-lich/thac-prenn-da-lat (nguồn cũ ghi 30.000 đ) |
| da_lat | Thác Voi | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): foody.vn/lam-dong/khu-du-lich-thac-voi-da-lat (bình luận người dùng, cũ) |
| da_lat | Vườn Hoa Đà Lạt | an → 1 | Trùng với “Vườn Hoa Thành Phố Đà Lạt” – không tự xếp, vẫn tìm được. |
| da_lat | Vườn quốc gia Bidoup Núi Bà | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamdrive.com/ticket-prices-to-visit-attractions-in-da-lat; QĐ 35/2011/QĐ-UBND Lâm Đồng |
| da_nang_hoi_an | Biển Thống Nhất | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| da_nang_hoi_an | Bảo tàng Gốm sứ Mậu dịch | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Bảo tàng Văn hóa Sa Huỳnh | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Cây Đa Đại Thụ Cay Da Dai Thu | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| da_nang_hoi_an | Hoi An Traditional Art Performance House | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Hải đăng Cửa Đại | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| da_nang_hoi_an | Museum of Folk Culture | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Mân Thái Beach - Chợ Cá Gỗ | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| da_nang_hoi_an | Nhà cổ Phùng Hưng | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Nhà cổ Quân Thắng | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Nhà cổ Đức An | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Phúc Kiên Assembly Hall | gia_ve → 24000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu) |
| da_nang_hoi_an | Thành Điện Hải | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| da_nang_hoi_an | Tượng đài Dũng sĩ Điện Ngọc | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| da_nang_hoi_an | Vinwonders Nam Hội An | lat_lon → 15.7888;108.4108 | toạ độ cũ nằm ở Đà Nẵng; OpenStreetMap (công viên ở Bình Minh, Thăng Bình – đường ven biển 129); trước bị tạm loại khỏi lịch vì sai toạ độ, nay xếp được (lệch 33.2 km) |
| ha_giang | Cây cô đơn Hà Giang | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| ha_giang | Dong van Karst Plateau Geopark | loại khỏi gợi ý | Tên cả công viên địa chất (~2.350 km²), không phải một điểm; trùng “Cao Nguyên Đá Đồng Văn”. |
| ha_giang | Hang Lùng Khúy | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): north-vietnam.com/lung-khuy-cave-ha-giang-quan-ba |
| ha_giang | Km0 Hà Giang | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ha_giang | ĐỀN MẪU CẤM SƠN Linh TỪ HÀ Giang | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| ha_long | Hang Luồn | gia_ve → 290000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/ve-tham-quan-vinh-ha-long (vé tuyến 2 vịnh Hạ Long gồm Sửng Sốt – Ti Tốp – hang Luồn; nguồn khác 310.000) |
| ha_long | Núi Yên Tử | gia_ve → 350000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/huong-dan-va-kinh-nghiem-di-cap-treo-yen-tu-chi-tiet-17277 (khứ hồi cả 2 tuyến cáp treo; nguồn mâu thuẫn 230.000–390.000) |
| ha_long | Vinwonders Vũ Yên | gia_ve → 650000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/gia-ve-vinwonders-vu-yen (250.000–650.000 theo loại vé – lấy mức cao) |
| ha_long | Vườn quốc gia Cát Bà | gia_ve → 160000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/cat-ba-national-park (cùng nguồn với điểm Cát Bà vùng cat_ba; vinpearl.com ghi 80.000) |
| ha_noi | Biển Thịnh Long | loại khỏi gợi ý | Bãi biển Thịnh Long ở Nam Định nhưng toạ độ nằm giữa quận Hoàn Kiếm (Hà Nội); điểm đúng đã có ở vùng Ninh Bình. |
| ha_noi | Bảo tàng Cách mạng Việt Nam | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-cach-mang-viet-nam |
| ha_noi | Bảo tàng Hà Nội | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/tham-quan-bao-tang-ha-noi; thoibaotaichinhvietnam.vn/muc-thu-phi-2-di-tich-pho-co-ha-noi-va-bao-tang-ha-noi-tu-112025-166138.html (có nguồn ghi miễn phí – lấy mức có thu phí) |
| ha_noi | Bảo tàng Phụ nữ Việt Nam | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/bao-tang-phu-nu-viet-nam-diem-du-lich-hap-dan-o-ha-noi |
| ha_noi | Bắc Bộ phủ | loại khỏi gợi ý | 1|Không mở cửa đón khách (nhà khách Chính phủ) – kiểm tay 11/2026. |
| ha_noi | Cây Cô Đơn | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ha_noi | Cột Cờ Hà Nội | mo_dong → 08:00-17:00 | giờ theo trang du lịch (vinpearl.com/vi/cot-co-ha-noi): mở từ 1/1/2025, 8:00–17:00 |
| ha_noi | Dòng Mến Thánh Giá Hà Nội | loại khỏi gợi ý | Nhà dòng tu (nơi ở của nữ tu), không phải điểm tham quan. |
| ha_noi | Lăng Ngô Quyền | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ha_noi | Nhà Hát Lớn Hà Nội | gia_ve → 0 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl / vinwonders: tham quan bên ngoài miễn phí; vào trong theo tour / suất diễn |
| ha_noi | Nhà Sàn Bác Hồ | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/phu-chu-tich-ha-noi-17728 (vé khu Phủ Chủ tịch, mức ghi cho khách quốc tế) |
| ha_noi | Nhà Đấu xảo Hà Nội | loại khỏi gợi ý | 1|Công trình không còn (nay là Cung Văn hóa Hữu nghị) – kiểm tay 11/2026. |
| ha_noi | Vườn Hoa | loại khỏi gợi ý | Tên chung, không xác định được nơi cụ thể. |
| ha_noi | Vườn Quốc Gia Ba Vì | gia_ve → 60000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kinh-nghiem-bay-khinh-khi-cau-ngam-hoa-da-quy-ba-vi-2886 (vé cổng 10.000–60.000 theo tuổi) |
| ha_noi | Ô Quan Chưởng | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ha_noi | Điện Kính Thiên | gia_ve → 100000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/ve-hoang-thanh-thang-long (vé Hoàng thành, 04/2025) |
| ha_noi | Động Hương Tích | gia_ve → 230000 | giá theo báo chí (thoibaotaichinhvietnam.vn, giá dịch vụ Lễ hội Chùa Hương 2025): vé tích hợp tham quan + đò tuyến Hương Tích; cáp treo tính riêng |
| ha_tien | Khu Du Lịch Mũi Nai - Hà Tiên | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| ha_tien | Phù Dung Cổ Tự | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| hue | Duyệt Thị Đường | gia_ve → 200000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-nhac-cung-dinh-hue (vé xem Nhã nhạc) |
| hue | Hổ Quyền | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| hue | Khu Tưởng Niệm Chủ Tịch Hồ Chí Minh | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| hue | Lăng Kiến Phúc | gia_ve → 0 | không bán vé riêng – nằm trong khu lăng Tự Đức (kiểm tay) |
| hue | Minh Linh Group | loại khỏi gợi ý | Tên công ty, không phải điểm tham quan. |
| hue | Trấn Hải Thành | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| mai_chau | Ba Vì District | loại khỏi gợi ý | Tên huyện (đơn vị hành chính), không phải điểm tham quan. |
| mai_chau | Cột Cờ Mai Châu | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| mai_chau | Núi Sau | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| mai_chau | Sân Cột Cờ Đỉnh Đèo Thung Khe | loại khỏi gợi ý | Trùng “Cột Cờ Mai Châu” (cách 0,1 km). |
| mai_chau | Đảo Dừa Hòa Bình | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| mai_chau | Đền Thác Bờ - Văn bia Lê Lợi | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| moc_chau | Chiềng Khoa | loại khỏi gợi ý | Tên xã (đơn vị hành chính), không phải điểm tham quan. |
| moc_chau | Chợ đêm | loại khỏi gợi ý | Tên chung, không xác định được nơi cụ thể (OSM: “Chợ đêm” gần nhất cách > 2 km). |
| moc_chau | Di Tích Lưu Niệm Trung Đoàn 52 Tây Tiến | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| moc_chau | Thác Nàng Tiên | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| moc_chau | Tà Xùa | an → 1 | Tên cả xã / dãy núi, không phải một điểm – không tự xếp, vẫn tìm được. |
| my_tho_ben_tre | Cù Lao | loại khỏi gợi ý | Tên chung ("cù lao" = cồn giữa sông), toạ độ nằm ngoài biển Vũng Tàu, cách vùng 69 km. |
| my_tho_ben_tre | Cầu Cổ Chiên | lat_lon → 10.0287;106.3061 | toạ độ theo Wikidata (Q10752354); dữ liệu cũ lệch 24.3 km |
| my_tho_ben_tre | Đình Nam Chơn - Quận 1 - TPHCM | loại khỏi gợi ý | Ở Quận 1 TP.HCM, gán nhầm vùng Mỹ Tho – Bến Tre. |
| my_tho_ben_tre | Đền Thờ Vua Hùng | loại khỏi gợi ý | Toạ độ trỏ tới đền thờ Vua Hùng trong Thảo Cầm Viên (TP.HCM), cách vùng Mỹ Tho – Bến Tre 61 km. |
| nha_trang | Bảo Tàng Alexandre Yersin | gia_ve → 26000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/bao-tang-alexandre-yersin |
| nha_trang | Fun island Nha Trang - Green Oasis | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| nha_trang | Khu Du Lịch Con Sẻ Tre | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/review-tho-dia-cam-nang-du-lich-con-se-tre-nha-trang-chi-tiet-nhat (vé cổng kèm lều, tắm nước ngọt; chưa gồm thuyền ra đảo) |
| nha_trang | Khu Tưởng Niệm Chiến Sĩ Gạc Ma | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| nha_trang | King's Garden | an → 1 | King's Garden là 1 trong 6 phân khu của VinWonders Nha Trang, dùng chung vé – trùng điểm – không tự xếp, vẫn tìm được (nguồn: vinwonders.com …/bang-gia-ve-vinwonders-nha-trang). |
| nha_trang | Thác Yang Bay | gia_ve → 200000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/du-lich-thac-yang-bay-nha-trang-choi-gi-an-gi-cach-di-chuyen (nguồn khác mia.vn 150.000 – lấy mức cao) |
| nha_trang | Tháp Trầm Hương | gia_ve → 0 | miễn phí theo trang du lịch (tra web 11/2026): vinwonders.com/vi/wonderpedia/news/thap-tram-huong-nha-trang (tham quan bên ngoài miễn phí) |
| nha_trang | Vinwonders Nha Trang | gia_ve → 1050000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/gia-ve-vinwonders-nha-trang (người lớn, trang ngày 03/08/2026) |
| nha_trang | Viện Hải Dương Học | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): momo.vn/blog/vien-hai-duong-hoc-nha-trang-c101dt855 |
| nha_trang | Đường Hòn Chồng | loại khỏi gợi ý | Tên đường phố, không phải điểm tham quan. |
| ninh_binh | Di Sản Tràng An - Ninh Bình | loại khỏi gợi ý | Tên cả quần thể di sản; trùng “Trang An Scenic Landscap Complex” (cách 0,9 km). |
| ninh_binh | Hoa Lư Ninh Bình | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-ninh-binh |
| ninh_binh | Hoang Long Compulex - Thanh Hóa | loại khỏi gợi ý | Khu phức hợp không xác định được, ở Thanh Hoá. |
| ninh_binh | Khu bảo tồn thiên nhiên đất ngập nước Vân Long | gia_ve → 80000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-ninh-binh (cổng 20.000 + thuyền 60.000–100.000) |
| ninh_binh | Lam Kinh | nhom → Di tích lịch sử | khu di tích nhà Hậu Lê (Thanh Hoá), không phải quảng trường |
| ninh_binh | Núi Trường Lệ | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ninh_binh | Núi Đông | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ninh_binh | Tam Cốc -Bích Động | gia_ve → 120000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/tam-coc; mia.vn (vé thuyền 2025, chùa Bích Động miễn phí) |
| ninh_binh | Tháp Phổ Minh | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ninh_binh | Trang An Scenic Landscap Complex | gia_ve → 300000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): baovanhoa.vn/du-lich/gia-ve-tham-quan-ninh-binh-dieu-chinh-cao-nhat-toi-300000-dong-215805.html (từ 1/1/2026, gồm thuyền) |
| ninh_binh | Vườn Cây | loại khỏi gợi ý | Tên chung, không xác định được nơi cụ thể. |
| ninh_binh | Đền Vua Lê | lat_lon → 20.2862;105.9061 | toạ độ cũ trỏ tới Hà Nội (cách vùng 85 km); đền vua Lê Đại Hành ở khu cố đô Hoa Lư (lệch 77.3 km) |
| ninh_binh | Động Am Tiên | gia_ve → 50000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/di-tich-dong-am-tien-hoa-lu-tuyet-tinh-coc-ninh-binh-15644 |
| ninh_binh | Động Am Tiên | mo_dong → 07:00-18:00 | giờ theo trang du lịch (sunparadiseland.com …/di-tich-dong-am-tien) |
| ninh_binh | Động Tam Cốc | gia_ve → 0 | không bán vé riêng – nằm trên tuyến thuyền Tam Cốc (vé tính ở “Tam Cốc - Bích Động”), kiểm tay |
| ninh_thuan | Cổ Thạch | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ninh_thuan | Ninh Chữ | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| ninh_thuan | Núi Chúa | an → 1 | Trùng với “Vườn Quốc Gia Núi Chúa” – không tự xếp, vẫn tìm được. |
| ninh_thuan | Vườn Quốc Gia Núi Chúa | gia_ve → 50000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/vuon-quoc-gia-nui-chua-ninh-thuan-khanh-hoa (20/11/2025) |
| phan_thiet | Dinh Thầy Thím | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phan_thiet | Hòn Đỏ Mỹ Hiệp Phan Rang Ninh Thuận | loại khỏi gợi ý | Tên ghi Phan Rang – Ninh Thuận nhưng toạ độ ở Phan Thiết – không xác định được vị trí thật. |
| phan_thiet | Lâu đài Rượu Vang | gia_ve → 100000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnambooking.com …/blog-du-lich/lau-dai-ruou-vang-phan-thiet.html; momo.vn …/lau-dai-ruou-vang-mui-ne-106 (kèm 1 ly vang) |
| phan_thiet | Muine Beach - Vietnam | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| phan_thiet | Tháp Po Sah Inư | gia_ve → 15000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-phan-thiet; mia.vn …/thap-po-sah-inu-…-7278 (7.000–15.000) |
| phan_thiet | Wonderhill Phan Thiết | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| phong_nha | Hang Pygmy | loại khỏi gợi ý | Chỉ đi được theo tour thám hiểm nhiều ngày có hướng dẫn – không phải điểm tham quan trong ngày. |
| phong_nha | Hang Sơn Đoòng | lat_lon → 17.456944;106.2875 | toạ độ theo Wikidata (Q44889); dữ liệu cũ lệch 17.4 km |
| phong_nha | Hang Sơn Đoòng | loại khỏi gợi ý | Chỉ đi được theo tour thám hiểm 4 ngày 3 đêm (đơn vị được cấp phép duy nhất), giá khoảng 70 triệu đồng/người, phải đặt trước nhiều tháng – không xếp được vào lịch tham quan trong ngày. |
| phong_nha | Hang sơn Đoòng Quảng Bình | loại khỏi gợi ý | Trùng với Hang Sơn Đoòng (tour thám hiểm nhiều ngày). |
| phong_nha | Hang Én | loại khỏi gợi ý | Chỉ đi được theo tour thám hiểm 2–3 ngày có hướng dẫn, phải đặt trước – không phải điểm tham quan trong ngày. |
| phong_nha | Phong Nha Kẻ Bàng | loại khỏi gợi ý | Là tên cả vườn quốc gia (toạ độ ở giữa rừng); các nơi tham quan thật – Động Phong Nha, Hang Thiên Đường, Hang Tối… – đã là điểm riêng. |
| phong_nha | Vũng Chùa Đảo Yến | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phong_nha | Đường Hữu Nghị - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Lê Lợi - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Lý Thường Kiệt - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Nguyễn Hữu Cảnh - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Quang Trung - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Trương Pháp - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phong_nha | Đường Trần Hưng Đạo - TP Đồng Hới - QB | loại khỏi gợi ý | Tên đường phố ở Đồng Hới, không phải điểm tham quan. |
| phu_quoc | Bãi Khem | lat_lon → 10.033333;104.033333 | toạ độ theo Wikidata (Q16481254); dữ liệu cũ lệch 21.6 km |
| phu_quoc | Di Tích Lịch Sử Nhà Tù Phú Quốc | gia_ve → 0 | miễn phí theo trang du lịch (tra web 11/2026): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-tu-phu-quoc; momo.vn/blog/nha-tu-phu-quoc-c101dt860 (miễn phí) |
| phu_quoc | Khu Du Lịch Suối Tranh | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/cap-nhat-nhanh-thong-tin-gia-ve-suoi-tranh-phu-quoc-2026-25912 (đã gồm gửi xe) |
| phu_quoc | Núi Hàm Ninh | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phu_quoc | Phú Quốc Marina Bãi Trường - BIM Group | loại khỏi gợi ý | Dự án bất động sản, không phải điểm tham quan. |
| phu_quoc | Thị trấn Địa Trung Hải (Sunset Town) | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phu_quoc | Vinwonders Phú Quốc | gia_ve → 950000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/update-bang-niem-yet-gia-ve-vinwonders-phu-quoc (bảng niêm yết 2026, khách ≥ 1,4 m) |
| phu_quoc | Vinwonders Phú Quốc | mo_dong → 09:00-19:00 | giờ theo trang du lịch (vinpearl.com …/kinh-nghiem-vui-choi-vinwonders-phu-quoc) |
| phu_yen | An Chấn | loại khỏi gợi ý | Tên xã (đơn vị hành chính), không phải điểm tham quan. |
| phu_yen | Núi Nhạn | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phu_yen | Núi Đá Bia | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| phu_yen | Đập Tam Giang | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| quy_nhon | Hải Giang Merry Land Quy Nhơn | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| quy_nhon | Núi Bà | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| quy_nhon | Núi Xuân Vân | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| quy_nhon | Núi Ông | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| quy_nhon | Tháp Bánh Ít | gia_ve → 15000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/thap-banh-it-net-dep-in-dam-dau-an-champa-co-giua-long-binh-dinh-11791 |
| sa_pa | Dinh Hoàng A Tưởng | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/huong-dan-toan-dien-ve-bac-ha-viet-nam-cho-dan-toc-va-trai-n (nguồn khác vinwonders 20.000) |
| sa_pa | Ky Quan San | loại khỏi gợi ý | Leo núi Kỳ Quan San (Bạch Mộc Lương Tử) mất 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày. |
| sa_pa | Kỳ Quan San - Bạch Mộc Lương Tử | loại khỏi gợi ý | Leo núi 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày. |
| sa_pa | Lào Chai Lookout Reststop 1 | loại khỏi gợi ý | Trạm dừng chân ven đường, không phải điểm tham quan. |
| sa_pa | Pu Ta Leng | loại khỏi gợi ý | Leo núi 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày. |
| sa_pa | Thác Bạc | gia_ve → 20000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/10-dia-diem-du-lich-sapa-ban-khong-the-bo-lo |
| sa_pa | Thác Bạc Sa Pa Lào Cai | loại khỏi gợi ý | Trùng “Thác Bạc” (cùng thác, tên kèm tỉnh). |
| sa_pa | Thác Cát Cát | gia_ve → 150000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): nguoiquansat.vn …/phat-hien-ngoi-lang-co-hon-150-nam-…-306579.html (thác nằm trong bản Cát Cát – vé bản 150.000; nguồn cũ hơn momo.vn 90.000) |
| sa_pa | Thác Tình Yêu | gia_ve → 70000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/thac-tinh-yeu-sa-pa-lao-cai |
| sa_pa | Đường Hoa Tử Đằng - Anya's Home | loại khỏi gợi ý | Lối đi trong một homestay, không phải điểm tham quan. |
| tay_bac | Nhà Tù Sơn La | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/huong-dan-tham-quan-nha-tu-son-la-tu-a-den-z.html |
| tay_nguyen | Bảo Tàng Thế Giới Cà Phê | gia_ve → 70000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/bao-tang-the-gioi-ca-phe-voi-khong-gian-doc-dao-noi-tay-nguyen-gio-long-5620 |
| tay_nguyen | Bảo Tàng Đắk Lắk | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/kham-pha-van-hoa-va-lich-su-cua-cac-dan-toc-tai-bao-tang-daklak.html |
| tay_nguyen | Thác Dray Nur | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): fptshop.com.vn/tin-tuc/danh-gia/thac-dray-nur-182657; mia.vn (12/2023) |
| tay_nguyen | Thác Dray Nur | mo_dong → 06:00-18:00 | giờ theo trang du lịch (fptshop.com.vn …/thac-dray-nur-182657) |
| tay_nguyen | Thác Dray Sap | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kham-pha-tron-ven-cum-3-thac-dray-sap-dray-nur-gia-long-5412 (vé cụm Dray Sap – Gia Long) |
| tay_nguyen | Thác Gia Long | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kham-pha-tron-ven-cum-3-thac-dray-sap-dray-nur-gia-long-5412 (vé cụm Dray Sap – Gia Long) |
| tay_nguyen | Vườn Quốc Gia Yok Đôn | gia_ve → 60000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/vuon-quoc-gia-yok-don (12/2024) |
| tay_ninh | Cu Chi District | loại khỏi gợi ý | Tên huyện (đơn vị hành chính), không phải điểm tham quan. |
| tay_ninh | Hớn Quản | loại khỏi gợi ý | Tên huyện (đơn vị hành chính), không phải điểm tham quan. |
| tay_ninh | Núi Bà Đen | gia_ve → 10000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/ve-cap-nui-ba-den-2025 (vé cổng 10.000 đ; cáp treo Vân Sơn 400.000 đ tùy chọn) |
| tay_ninh | Phật Nằm Núi Bà | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| tay_ninh | Thánh Thất Cao Đài Bàu Năng | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| tphcm | Bảo tàng Lịch sử Thành phố Hồ Chí Minh | gia_ve → 30000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-lich-su-thanh-pho-ho-chi-minh |
| tphcm | Bến Bạch Đằng | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| tphcm | Chùa Hoằng Pháp | lat_lon → 10.9003;106.5818 | toạ độ theo Wikidata (Q4356187); dữ liệu cũ lệch 19.3 km |
| tphcm | CitiGrand - Quận 2 | loại khỏi gợi ý | Dự án căn hộ, không phải điểm tham quan. |
| tphcm | Cảng Sài Gòn | an → 1 | Cảng hàng hóa, không phải điểm tham quan cho khách lẻ – không tự xếp, vẫn tìm được. |
| tphcm | F5E Fighter Aircraft Monument | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| tphcm | Hồ Bơi | loại khỏi gợi ý | Tiện ích khách sạn / khu nghỉ ("hồ bơi" trong lịch tour), không phải điểm tham quan. |
| tphcm | Lăng Lê Văn Duyệt | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| tphcm | Nguyễn Thiên Thuật | loại khỏi gợi ý | 1|Tên đường phố, không phải điểm tham quan – kiểm tay 11/2026. |
| tphcm | Thành Sài Gòn | loại khỏi gợi ý | 1|Thành đã bị phá từ thế kỷ 19, không còn điểm tham quan – kiểm tay 11/2026. |
| tphcm | Thác Giang Điền | gia_ve → 80000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/kham-pha-khu-du-lich-thac-giang-dien-blog-klook.html (ngày thường) |
| tphcm | Văn Miếu Trấn Biên | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| tphcm | Vườn Hoa | loại khỏi gợi ý | Tên chung, không xác định được nơi cụ thể. |
| tphcm | Đại Nam Văn Hiến | gia_ve → 100000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/gia-ve-khu-du-lich-dai-nam-binh-duong-16999 (miễn phí vé cổng đến hết 2026; vườn thú ~100.000) |
| tphcm | Địa đạo Củ Chi | gia_ve → 35000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/gia-ve-dia-dao-cu-chi (04/2025; khách nước ngoài 70.000 đ) |
| vung_tau | Biển Long Hải Bà Rịa Vũng Tàu | an → 1 | Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được. |
| vung_tau | Bạch Dinh | gia_ve → 5000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/tong-hop-chi-phi-di-tu-tuc-cho-cac-ban-tham-quan-tai-vung-tau-1696 |
| vung_tau | Bảo Tàng Bà Rịa Vũng Tàu | gia_ve → 40000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-ba-ria-vung-tau |
| vung_tau | Bảo Tàng Vũ Khí | gia_ve → 70000 | giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/bao-tang-vu-khi-co-robert-taylor-vung-tau (35.000–70.000 đ, lấy mức cao) |
| vung_tau | Bảo Tàng Vũ Khí | mo_dong → 08:00-17:00 | giờ theo trang du lịch (vinwonders.com …/bao-tang-vu-khi-co-robert-taylor-vung-tau) |
| vung_tau | Hải Đăng | gia_ve → 0 | miễn phí theo trang du lịch (tra web 11/2026): mia.vn/cam-nang-du-lich/tong-hop-chi-phi-di-tu-tuc-cho-cac-ban-tham-quan-tai-vung-tau-1696 (miễn phí vào cổng) |
| vung_tau | Lăng Ông Thuỷ Tướng | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| vung_tau | Nhà Lớn | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| vung_tau | Núi Minh Đạm | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |
| vung_tau | Phoenix A | loại khỏi gợi ý | Tên không xác định được nơi cụ thể. |
| vung_tau | Tháp Tam Thắng | gia_ve → 0 | không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web |

## 3. Không phải điểm tham quan (84 điểm, loại khỏi gợi ý và tìm kiếm)

Nguồn mở (Overture) gán nhóm “Di tích lịch sử” / “Thiên nhiên” cho tin bất động sản, quảng cáo kèm số điện thoại, cửa hàng, phòng khám, bến xe, khu nghỉ. Lọc theo mẫu tên (danh sách mẫu trong mã nguồn); 9 điểm trong số này đang được TỰ XẾP vào lịch.

- cat_tien: Phòng Khám Đa Khoa Tâm Y Sài Gòn
- chau_doc: Diamond City An Giang
- da_lat: Căn hộ 606 - Dalat Center
- da_lat: Tada Dalat Apartments
- da_nang_hoi_an: Green Coconut Village
- da_nang_hoi_an: Hoiana Staff Village.
- da_nang_hoi_an: Intercontinental Danang Private Beach
- da_nang_hoi_an: Khu Căn Hộ Sun Home Bà Nà
- da_nang_hoi_an: Kudos Apartments
- da_nang_hoi_an: Đá Phong Thuỷ Non Nước - An Nhiên Shop
- ha_long: Biệt Thự Biển Hạ Long - Sun Grand City Feria - Sun Group
- ha_long: Căn Hộ Cao Cấp - Quảng Ninh
- ha_long: Căn Hộ View Biển Hạ Long - Sun Festo Town
- ha_long: Diamond Beach Club
- ha_long: Dự Án Căn Hộ Biển Hạ Long -  Trực Tiếp CĐT
- ha_long: Green Bay Village
- ha_long: Greenbay Tower Hạ Long
- ha_long: Sun Grand City Feria - Biệt thự biển Hạ Long
- ha_long: Vinhomes Golden City
- ha_long: Vinhomes Hạ Long Xanh
- ha_noi: EcoPark Green City - Thành phố xanh EcoPark
- moc_chau: Ngã Ba Pa Háng
- my_tho_ben_tre: CTy Du Lịch MêKông Tứ Linh.Thành Công-Thuý Kiều.0902753855-0907753855
- my_tho_ben_tre: Hà Trang Shop
- nha_trang: An Vien Village - Nha Trang
- nha_trang: Dự Án Căn Hộ Mặt Biển Nha Trang - Trực Tiếp CĐT
- nha_trang: Nhà phố Biệt thự Bãi Dài Cam Ranh - Sẵn Sổ
- nha_trang: Story Beach Club
- phan_thiet: Apec Mandala Cham Bay Mũi Né
- phan_thiet: Apec Mandala Wyndham Mũi Né Phan Thiết
- phan_thiet: Bảo Hân Quán
- phan_thiet: Coco Beach Camp
- phan_thiet: Mandala Cham Bay Mui Ne
- phan_thiet: Phan Thiết Beach House
- phan_thiet: Sunny Sea - Lagi Beach Village
- phu_quoc: AURA Beach Club
- phu_quoc: Aloha Seafood & Bar
- phu_quoc: Michelia Apartments
- phu_quoc: Novotel Beach
- phu_quoc: Phu Quoc Camping
- quy_nhon: Căn Hộ Cho Thuê Quy Nhơn
- quy_nhon: Căn hộ Biển Quy Nhơn - Hotline 0932853051
- quy_nhon: Căn hộ Cadia 01 Ngô Mây Quy Nhơn
- quy_nhon: Grand Center Quy Nhơn
- quy_nhon: Ngã Ba Quán Cây Xoài Phước Thuận
- quy_nhon: The Sailing Quy Nhơn - Căn hộ hàng hiệu
- sa_pa: A Phủ Mountain House
- sa_pa: Dãy núi Hoàng Liên Sơn
- sa_pa: Ngã ba Bình Lư
- sa_pa: Thị Xã Lai Châu Tỉnh Lai Châu
- sa_pa: Y Ty Lodge
- tay_bac: Dãy núi Con Voi
- tay_bac: Ngã Ba Mường Kim
- tay_nguyen: A23 Khu Biệt Thự Hiệp Phúc Buôn Ma Thuột
- tay_nguyen: Dẫn Chương Trình 0942722589
- tay_ninh: Biệt Thự Sân Golf - West Lakes Golf & Villas
- tay_ninh: Center of Care - tư thất MS Hội Thánh Tin Lành Củ Chi
- tay_ninh: EcoRetreat Long An
- tay_ninh: Golden City Tây Ninh
- tay_ninh: Lữ Quán Village - Camping Núi Bà Đen
- tay_ninh: Vinhomes Green City
- tay_ninh: Vinhomes Hậu Nghĩa
- tay_ninh: West Lakes Golf Villas - CĐT Trần Anh Group
- tay_ninh: Đồng Sến Farmstays - Camping - Sinh Thái Hồ Dầu Tiếng
- tphcm: Bến Xe Miền Tây
- tphcm: Chợ Vinhomes Central Park
- tphcm: Căn HỘ Riva Park
- tphcm: Căn Hộ Bcons City Làng Đại Học Quốc Gia
- tphcm: Căn Hộ Thủ Thiêm Dragon
- tphcm: HQC Plaza
- tphcm: Saigon MIA Center
- tphcm: Serenity Sky Villas
- tphcm: The Emerald Golf View
- tphcm: Vinhomes Grand Park
- tphcm: WEST GATE - căn hộ Trung Tâm Hành Chính Bình Chánh
- vung_tau: Căn Hộ Biển Oasky & Mermaid Seaside Vũng Tàu
- vung_tau: Căn hộ Mermaid Seaview Vũng Tàu
- vung_tau: Căn hộ trung tâm Vũng Tàu Diamond Sea
- vung_tau: Long Hải Beach House
- vung_tau: Mua Bán và Cho Thuê Vũng Tàu - 0902 581 902
- vung_tau: SunShine Bay Retreat
- vung_tau: Suất Ưu Đãi Vinhomes Green Paradise Cần Giờ
- vung_tau: Vinhomes Cần Giờ
- vung_tau: Vung Tau Plaza

## 4. Đã kiểm tra, KHÔNG sửa (cần người xác minh thêm)

**Toạ độ lệch Wikidata > 3 km** (15 điểm; đối chiếu 385 điểm có mã Wikidata). Phần lớn là vật thể lớn (vịnh, hồ, vườn quốc gia) – Wikidata ghi một điểm đại diện, lệch là bình thường:

- Cầu Cổ Chiên (Q10752354): lệch 24.3 km – **đã sửa**
- Vườn Quốc Gia Nam Cát Tiên (Q1421202): lệch 23.3 km
- Bãi Khem (Q16481254): lệch 21.6 km – **đã sửa**
- Vườn Quốc Gia Núi Chúa (Q1320113): lệch 20.9 km
- Chùa Hoằng Pháp (Q4356187): lệch 19.3 km – **đã sửa**
- Hang Sơn Đoòng (Q44889): lệch 17.4 km – **đã sửa**
- Vườn Quốc Gia Yok Đôn (Q286546): lệch 16.6 km
- Hồ Trị An (Q3023420): lệch 15.0 km
- Vịnh Hạ Long (Q190128): lệch 13.3 km
- Hồ Dầu Tiếng (Q10771957): lệch 6.6 km
- Vườn Quốc Gia U Minh Hạ (Q3895714): lệch 6.1 km
- Đầm Thị Nại (Q93120500): lệch 5.1 km
- Cồn Lân (Q16480765): lệch 3.6 km
- Vịnh Cam Ranh (Q11072051): lệch 3.4 km
- Cầu Sài Gòn (Q2290616): lệch 3.1 km

**Điểm tự xếp cách khách sạn trung tâm vùng > 60 km** (17): giữ vì là nơi có thật, bộ lập lịch đã tính thời gian đi đường; Sông Hậu (can_tho, 74 km) – đã xử lý, Sông Đồng Nai (cat_tien, 67 km) – đã xử lý, Chùa Di Đà (cat_tien, 74 km) – đã xử lý, Thác Đambri (cat_tien, 74 km) – đã xử lý, Chùa Trà (cat_tien, 72 km) – đã xử lý, Thác Bobla (cat_tien, 87 km) – đã xử lý, Vạn Thủy Tú (cat_tien, 74 km) – đã xử lý, Bản Nhùng (ha_giang, 61 km) – đã xử lý, Đền Hùng (ha_noi, 66 km) – đã xử lý, Suối Cá Thần Cẩm Lương (mai_chau, 63 km) – đã xử lý, Cù Lao (my_tho_ben_tre, 69 km) – đã xử lý, Đền Thờ Vua Hùng (my_tho_ben_tre, 61 km) – đã xử lý, Đền Vua Lê (ninh_binh, 85 km) – đã xử lý, Lam Kinh (ninh_binh, 64 km) – đã xử lý, Coco Beach Camp (phan_thiet, 61 km) – đã xử lý, Chùa Hoằng Phúc (phong_nha, 66 km) – đã xử lý, Hớn Quản (tay_ninh, 63 km) – đã xử lý.

**Cặp điểm hiện gần nhau (< 300 m) và tên giống nhau** (2): can_tho: Chợ Đêm Cần Thơ / Chợ Cần Thơ; da_lat: Chợ Đà Lạt / Chợ Đêm Đà Lạt.

## Giới hạn

- Giá theo loại vẫn là ước lượng (ghi rõ trong ứng dụng); chỉ 156 điểm được đối chiếu web từng điểm.
- Kiểm tra toạ độ chỉ áp được cho điểm có mã Wikidata; điểm khác chỉ được kiểm tra khoảng cách tới vùng.
- Danh sách tour nhiều ngày lập thủ công theo tên đã biết; có thể còn sót.

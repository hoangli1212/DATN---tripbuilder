# Kiểm tra giá vé toàn bộ 840 điểm (02/12/2026)

Phạm vi: mọi điểm tham quan app đang dùng (840 điểm, 32 vùng). Tra bằng công cụ tìm web của trợ lý lập trình (không dùng hạn mức Tavily của app); ghi vào app như quản trị viên sửa giá (bảng `sua_dia_diem` trong `tai_khoan.db`), không sửa CSV của quy trình dữ liệu.

## Kết quả

| Kết luận | Số điểm | Ghi vào app |
|---|---|---|
| Giá đúng, có nguồn (giữ, thêm nguồn + ngày) | 36 | có |
| Đổi giá theo nguồn | 67 | có |
| Miễn phí, có nguồn | 19 | có |
| Không bán vé riêng – đã gồm trong vé điểm khác | 33 | có (0 đ) |
| Không bán vé – không gian công cộng / nơi thờ tự, **xác định theo loại điểm, không tra web** | 505 | có (0 đ) |
| Đã có nguồn kiểm tra 10–11/2026 hoặc đã kiểm tay “không bán vé” – không tra lại | 148 | không |
| Chưa thấy thông tin thu phí – hạ giá ước lượng (không nguồn) về 0 đ theo duyệt của người dùng (6 điểm núi + 17 điểm khác), hoặc giữ 0 đ sẵn có (8 điểm tự nhiên) | 31 | có (0 đ, vẫn ghi “chưa có nguồn”) |
| Chưa tìm được nguồn đáng tin – giữ nguyên giá cũ | 1 | không |
| **Tổng** | 840 | 694 dòng |

Trạng thái nguồn giá (trang Quản trị → Giá vé cần kiểm tra): chưa có nguồn 630 → 31, có nguồn quá hạn 52 → 0, có nguồn còn hạn 113 → 222, không bán vé 45 → 587 (sau các đợt bổ sung 02/12/2026; 31 điểm còn “chưa có nguồn” đều 0 đ: 30 điểm chưa thấy thông tin thu phí + vịnh Bái Tử Long). Không còn điểm nào có giá > 0 mà chưa có nguồn.

## 111 điểm đổi giá

| Vùng | Điểm | Giá cũ | Giá mới | Lý do / nguồn |
|---|---|---|---|---|
| ca_mau | Vườn Quốc Gia U Minh Hạ | 60.000 đ | 10.000 đ | Bảng giá dịch vụ của Vườn quốc gia U Minh Hạ: vé vào cổng 10.000 đ/người; vỏ lãi tham quan rừng 300.000 đ/chuyến (tối đa 8 người); giá cũ 60.000 đ – https://vuonqgumh.camau.gov.vn/wps/portal/?1dmy&page=tct.chitiet&urile=wcm:path:/vqgumhlibrary/tttdtvqgmcm/dlst/tuan56 |
| can_tho | Chợ Nổi Cái Răng | 100.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 100.000 đ về 0 đ theo duyệt của người dùng 2026-12-02; chợ không bán vé; thuê thuyền tính riêng |
| can_tho | Làng du lịch Mỹ Khánh | 0 đ | 99.000 đ | Finhay (cẩm nang Cần Thơ 2026): làng du lịch Mỹ Khánh vé cổng ~99.000 đ người lớn; chưa gồm trò chơi bên trong; giá cũ 0 đ – https://www.finhay.com.vn/cam-nang-du-lich-can-tho |
| cao_bang | Thác Bản Giốc | 40.000 đ | 45.000 đ | Cẩm nang thác Bản Giốc 2026: vé vào cửa 45.000 đ; giá cũ 40.000 đ – https://www.vietnamtourism.com/vi/cao-bang-en-thac-ban-gioc-cam-nang-du-lich-ay-u-cho-nam-2026 |
| cat_ba | Vịnh Lan Hạ Hải Phòng | 0 đ | 120.000 đ | Vé tham quan vịnh Lan Hạ 2026 (BQL vịnh Lan Hạ): người lớn 120.000 đ, trẻ em 60.000 đ; trẻ em 60.000 đ; phí thắng cảnh; tàu / tour tính riêng; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/kham-pha-vinh-lan-ha-noi-tieng-the-gioi-21220 |
| cat_tien | Suối Mơ | 0 đ | 70.000 đ | Foody: khu du lịch Suối Mơ (Tân Phú, Đồng Nai) 70.000 đ người lớn, ngày thường rẻ hơn cuối tuần; giá cũ 0 đ – https://www.foody.vn/dong-nai/suoi-mo-park |
| cat_tien | Thác Bobla | 35.000 đ | 180.000 đ | Vietnam Coracle – bình luận khách (không ghi ngày): khu du lịch Tea Bobla sau cải tạo thu vé 180.000 đ người lớn (bình luận trước đó 220.000 đ); nguồn là phản hồi của khách, cần kiểm lại; giá cũ 35.000 đ – https://vietnamcoracle.com/?p=10017 |
| cat_tien | Thác Đambri | 35.000 đ | 200.000 đ | MIA.vn: thác Đambri 200.000 đ người lớn, 100.000 đ trẻ em (gồm tiện ích, dịch vụ trong khu); trẻ em 100.000 đ; giá cũ 35.000 đ – https://mia.vn/cam-nang-du-lich/thac-dambri-lac-vao-chon-bong-lai-giua-nui-rung-cao-nguyen-lam-dong-1345 |
| chau_doc | Miếu Bà Chúa Xứ Núi Sam | 40.000 đ | 0 đ | không bán vé – miếu thờ, không bán vé; 40.000 đ cũ không có nguồn trong nước (xác định theo loại điểm) |
| chau_doc | Rừng Tràm Trà Sư | 150.000 đ | 120.000 đ | MIA.vn (cập nhật 2026): vé tham quan Trà Sư 120.000 đ/khách; xuồng máy / xuồng chèo ~60.000 đ mỗi lượt tính riêng; giá cũ 150.000 đ – https://mia.vn/cam-nang-du-lich/bo-tui-kinh-nghiem-di-rung-tram-tra-su-day-du-va-chi-tiet-nhat-8664 |
| chau_doc | Thiên Cấm Sơn | 50.000 đ | 0 đ | không bán vé riêng – đã gồm trong Lâm viên Núi Cấm |
| da_lat | Hồ Than Thở | 0 đ | 20.000 đ | Vinpearl / MIA.vn: Hồ Than Thở 20.000 đ người lớn, 10.000 đ trẻ em, gồm đồi thông Hai Mộ; trẻ em 10.000 đ; giá cũ 0 đ – https://vinpearl.com/vi/ho-than-tho-da-lat |
| da_lat | Làng Cù Lần | 0 đ | 100.000 đ | MIA.vn / Vinwonders: Làng Cù Lần 100.000 đ/người tại cổng; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/lang-cu-lan-da-lat-16228 |
| da_lat | Làng Cổ Tích | 0 đ | 90.000 đ | MIA.vn 07/2026: Dalat Fairytale Land (Làng Cổ Tích, 81D Hoàng Văn Thụ) vé vào cổng người lớn 90.000 đ; trẻ em 40.000 đ; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/bo-tui-kinh-nghiem-vui-choi-tai-dalat-fairytale-land-chi-tiet-nhat-1665 |
| da_lat | Núi Langbiang | 170.000 đ | 50.000 đ | Vietnamtourism 11/2026: vé cổng Langbiang 50.000 đ người lớn, 25.000 đ trẻ em; trẻ em 25.000 đ; xe jeep lên đồi Radar ~120.000 đ/người tính riêng; giá cũ 170.000 đ – https://www.vietnamtourism.com/vi/nui-lang-biang-gan-da-lat-truyen-thuyet-di-bo-hay-di-jeep |
| da_lat | Thung Lũng Tình Yêu | 0 đ | 100.000 đ | Vietnam Airlines: Thung lũng Tình Yêu 100.000–510.000 đ tùy gói (2025); mức thấp nhất của bảng 100.000–510.000 đ (2025); giá cũ 0 đ – https://www.vietnamairlines.com/at/vi/plan-book/travel/travel-guide/thung-lung-tinh-yeu |
| da_lat | Thác Datanla | 30.000 đ | 50.000 đ | Vietnamtourism: Datanla vé vào cửa 50.000 đ, Pongour ~20.000 đ; vé vào cửa; máng trượt tính riêng; giá cũ 30.000 đ – https://www.vietnamtourism.com/vi/nhung-ieu-nen-lam-o-a-lat-thac-nuoc-nong-trai-va-crazy-house |
| da_lat | Vườn Hoa Thành Phố Đà Lạt | 0 đ | 40.000 đ | Vinwonders (giá 2026): Vườn hoa thành phố Đà Lạt 40.000 đ người lớn, 20.000 đ trẻ em; trẻ em 20.000 đ; giá cũ 0 đ – https://vinwonders.com/vi/bai-viet-du-lich/vuon-hoa-thanh-pho-da-lat/ |
| da_lat | Đồi Chè Cầu Đất | 0 đ | 90.000 đ | MIA.vn: Cầu Đất Farm 90.000 đ/vé người lớn, trẻ dưới 1,2 m miễn phí; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/kham-pha-cau-dat-farm-14120 |
| da_lat | Đồi Mộng Mơ | 0 đ | 50.000 đ | Vietnambooking (bảng giá 2024): Đồi Mộng Mơ vé cổng 50.000 đ người lớn, 25.000 đ trẻ em; trẻ em 25.000 đ; gói kèm xe điện, pedalo… 250.000 đ; giá cũ 0 đ – https://www.vietnambooking.com/du-lich/blog-du-lich/cap-nhat-bang-gia-cac-diem-tham-quan-o-da-lat-nam-2023.html |
| da_nang_hoi_an | Bảo tàng Hội An | 30.000 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Bảo tàng Nghệ thuật Di sản vô giá | 30.000 đ | 0 đ | miễn phí; Trang chính thức Réhahn: Precious Heritage Museum (26 Phan Bội Châu) miễn phí hoàn toàn – https://www.rehahnphotographer.com/precious-heritage-museum |
| da_nang_hoi_an | Bảo tàng Y học Cổ truyền Hội An | 30.000 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | CSO Gallery Hoi An | 30.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 30.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| da_nang_hoi_an | Chùa Cầu (Cầu Nhật Bản) | 0 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Hội quán Triều Châu | 0 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Hội quán Trung Hoa (Ngũ Bang) | 0 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Khu Du Lịch Xuân Thiều | 200.000 đ | 0 đ | không bán vé – bãi biển Xuân Thiều (Liên Chiểu) – bãi công cộng; SUP, kayak, phao kéo tính riêng (xác định theo loại điểm) |
| da_nang_hoi_an | Làng đá mỹ nghệ Non Nước | 40.000 đ | 0 đ | không bán vé – làng nghề, cửa hàng; 40.000 đ cũ là vé Ngũ Hành Sơn (xác định theo loại điểm) |
| da_nang_hoi_an | Nhà Cổ Tấn Ký | 0 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Quan Công Miếu (Chùa Ông) | 0 đ | 24.000 đ | Cổng du lịch Đà Nẵng: vé tham quan phố cổ Hội An 2026 – 80.000 đ khách Việt, 120.000 đ khách quốc tế, 5 điểm; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.0… – https://danangfantasticity.com/en/tin-tuc/cap-nhat-ve-tham-quan-khu-pho-co-hoi-an-2026 |
| da_nang_hoi_an | Đình Cẩm Phô | 0 đ | 24.000 đ | Quảng Nam Tourism 01/2026: Đình Cẩm Phô nằm trong danh sách điểm của vé tham quan phố cổ Hội An; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.000 đ/điểm); giá cũ 0 đ – https://quangnamtourism.com.vn/gia-ve-pho-co-hoi-an/ |
| da_nang_hoi_an | Đình Minh Hương | 0 đ | 24.000 đ | Quảng Nam Tourism 01/2026: Tụy Tiên Đường (đình) Minh Hương nằm trong danh sách điểm của vé tham quan phố cổ Hội An; 1 điểm của vé phố cổ 5 điểm – tính như các điểm phố cổ khác trong app (24.000 đ/điểm); giá cũ 0 đ – https://quangnamtourism.com.vn/gia-ve-pho-co-hoi-an/ |
| ha_giang | Nhà Của Pao | 50.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 50.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_giang | Vườn quốc gia Du Già | 60.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 60.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_long | Bảo Tàng Quảng Ninh | 30.000 đ | 40.000 đ | MIA.vn (2026): Bảo tàng Quảng Ninh người lớn 40.000 đ, học sinh – sinh viên 20.000 đ, trẻ từ 1,2 m 10.000 đ; trẻ em 10.000 đ; giá cũ 30.000 đ – https://mia.vn/cam-nang-du-lich/bao-tang-quang-ninh-ha-long-18837 |
| ha_long | Chùa Hoa Yên | 280.000 đ | 320.000 đ | Báo chí 11/2026: cáp treo Yên Tử khứ hồi chặng Giải Oan – chùa Hoa Yên 320.000 đ/người; phí tham quan Yên Tử 0 đ (NQ 101/2026/NQ-HĐND Quảng Ninh); giá là cáp treo lên chùa; giá cũ 2… – https://congly.vn/mien-phi-cap-treo-len-yen-tu-vao-ngay-van-hoa-viet-nam-24-11-547725.html |
| ha_long | Công viên Rồng Hạ Long | 0 đ | 150.000 đ | VTC News 12/03/2026: Công viên Rồng Sun World Hạ Long mở lại, vé 150.000 đ/người, trẻ dưới 1 m miễn phí; giá cũ 0 đ – https://vtcnews.vn/cong-vien-rong-sun-world-ha-long-mo-cua-tro-lai-gia-ve-chi-150-000-dong-ar1007257.html |
| ha_long | Khu dự trữ sinh quyển châu thổ sông Hồng | 60.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 60.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_long | Nhà Hát Lớn Hải Phòng | 30.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 30.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_long | Núi Yên Tử | 350.000 đ | 390.000 đ | Báo chí 11/2026: cáp treo Yên Tử khứ hồi cả 2 tuyến (Giải Oan – Hoa Yên – chùa Đồng) 390.000 đ/người; phí tham quan Yên Tử 0 đ 2026–2028 (NQ 101/2026/NQ-HĐND); giá cũ 350.000 đ – https://congly.vn/mien-phi-cap-treo-len-yen-tu-vao-ngay-van-hoa-viet-nam-24-11-547725.html |
| ha_long | Tuyệt Tình Cốc | 50.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 50.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_long | Vườn quốc gia Bái Tử Long | 60.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 60.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_noi | Cổ Loa | 0 đ | 30.000 đ | Vinpearl: Cổ Loa người lớn 30.000 đ, học sinh / người già 15.000 đ; giá cũ 0 đ – https://vinpearl.com/vi/cam-nang-tham-quan-thanh-co-loa |
| ha_noi | Cột Cờ Hà Nội | 50.000 đ | 20.000 đ | Vinpearl: Cột cờ Hà Nội người lớn 20.000 đ; giá cũ 50.000 đ – https://vinpearl.com/vi/cot-co-ha-noi |
| ha_noi | Hồ Hoàn Kiếm | 30.000 đ | 0 đ | không bán vé – hồ công cộng; 30.000 đ cũ là vé đền Ngọc Sơn (xác định theo loại điểm) |
| ha_noi | Núi Hàm Lợn | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02; một nguồn nói có thu phí cổng nhưng không ghi số tiền |
| ha_noi | Núi Tản Viên | 170.000 đ | 0 đ | không bán vé riêng – đã gồm trong Vườn quốc gia Ba Vì (60.000 đ) |
| ha_noi | Thành Cổ Sơn Tây | 50.000 đ | 0 đ | miễn phí; Dulich.Pro.Vn (2025): thành cổ Sơn Tây không thu vé tham quan; gửi xe 5.000–10.000 đ – https://dulich.pro.vn/thanh-co-son-tay |
| ha_noi | Văn miếu Mao Điền | 50.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 50.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_noi | Văn miếu Xích Đằng | 50.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 50.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_tien | Núi Đá Dựng | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ha_tien | Quần Đảo Hải Tặc | 50.000 đ | 0 đ | không bán vé – quần đảo, đảo tự nhiên, không bán vé riêng – tàu / tour tính riêng (xác định theo loại điểm) |
| ha_tien | Thạch Động | 0 đ | 20.000 đ | Vinpearl / Trung tâm xúc tiến du lịch Hà Tiên: vé vào khu di tích Thạch Động 20.000 đ; giá cũ 0 đ – https://vinpearl.com/vi/thach-dong-ha-tien-dia-diem-du-lich-bi-an-noi-tieng |
| hue | Không Gian Văn Hóa Vọng Lục Bộ Huế | 50.000 đ | 0 đ | miễn phí; Foody: Vọng Lục Bộ là quán cà phê kết hợp không gian nghề truyền thống Huế, không bán vé; đồ uống tính riêng – https://www.foody.vn/hue/vong-luc-bo |
| hue | Nhà trưng bày nông cụ | 30.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 30.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| hue | Nhà vườn Bội Trân | 30.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 30.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| hue | Tháp Phú Diên | 50.000 đ | 0 đ | miễn phí; MIA.vn: tháp Chăm Phú Diên miễn phí, giờ tự do; nhà bảo vệ tháp có lúc khóa – https://mia.vn/cam-nang-du-lich/thap-cham-phu-dien-thap-co-phong-cach-cham-nam-duoi-muc-nuoc-bien-2541 |
| hue | Vườn quốc gia Bạch Mã | 0 đ | 65.000 đ | Kinh nghiệm khám phá Vườn Quốc gia Bạch Mã năm 2026; trẻ em 25.000 đ; giá cũ 0 đ – https://junglebosstours.com/vi/kham-pha/blog-du-lich/vuon-quoc-gia-bach-ma |
| mai_chau | Bản Lác | 50.000 đ | 0 đ | không bán vé – bản làng, không bán vé (xác định theo loại điểm) |
| mai_chau | Suối Cá Thần Cẩm Lương | 0 đ | 20.000 đ | Vinpearl / MIA.vn: suối cá thần Cẩm Lương 20.000 đ người lớn, 10.000 đ trẻ em; trẻ em 10.000 đ; xe điện ~27.000 đ khứ hồi; giá cũ 0 đ – https://vinpearl.com/vi/du-lich-suoi-ca-than-thanh-hoa-hanh-trinh-ly-ky-kham-pha-bi-an-tu-nhien |
| moc_chau | Thác Dải Yếm | 150.000 đ | 50.000 đ | MIA.vn / Mytour: vé tham quan thác Dải Yếm 50.000 đ/người; cầu kính 100.000 đ tính riêng; giá cũ 150.000 đ – https://mia.vn/cam-nang-du-lich/mach-ban-nhung-kinh-nghiem-di-thac-dai-yem-moc-chau-chi-tiet-4038 |
| moc_chau | Vườn quốc gia Xuân Sơn | 60.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 60.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| my_tho_ben_tre | Cồn Phụng | 0 đ | 150.000 đ | MIA.vn: Cồn Phụng nhóm 3–9 khách 150.000 đ/người (nhóm 1–3 người 600.000 đ/nhóm, nhóm trên 20 người 85.000 đ/người); giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/khu-du-lich-con-phung-12810 |
| my_tho_ben_tre | Làng Nổi Tân Lập | 0 đ | 70.000 đ | MIA.vn (cập nhật 2026): vé tham quan Làng nổi Tân Lập 70.000 đ; xuồng ba lá 80.000 đ, vỏ lãi 90.000 đ tính riêng; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/lang-noi-tan-lap-doa-hoa-dai-giua-song-nuoc-dong-thap-muoi-12193 |
| nha_trang | Hòn Miễu | 0 đ | 170.000 đ | Vinwonders (bảng giá 2026): Thủy cung Trí Nguyên trên Hòn Miễu 170.000 đ người lớn, 85.000 đ trẻ em; trẻ em 85.000 đ; tàu / ca-nô ra đảo từ ~150.000 đ tính riêng; giá cũ 0 đ – https://vinwonders.com/vi/wonderpedia/news/thuy-cung-tri-nguyen-kinh-nghiem-kham-pha-chi-tiet/ |
| nha_trang | Hòn Mun | 0 đ | 22.000 đ | MIA.vn: Hòn Mun vé vào khu bảo tồn 22.000 đ/người lớn (chưa gồm tàu); trẻ em 12.000 đ; vé vào khu bảo tồn biển, chưa gồm tàu; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/cap-nhat-gia-ve-cac-diem-tham-quan-co-thu-phi-o-nha-trang-1084 |
| nha_trang | Hòn Tằm | 0 đ | 360.000 đ | MIA.vn 03/2025: vé tham quan Hòn Tằm 360.000 đ người lớn, trẻ dưới 1 m miễn phí; trẻ em 250.000 đ; gói tắm bùn + ăn trưa đến khoảng 1.040.000 đ (Vinpearl); giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/cap-nhat-gia-ve-cac-diem-tham-quan-co-thu-phi-o-nha-trang-1084 |
| ninh_binh | Chùa Bái Đính | 15.000 đ | 0 đ | miễn phí; Vietnamtourism (2026): chùa Bái Đính vào cửa miễn phí; xe điện ~30.000 đ/chiều tính riêng – https://www.vietnamtourism.com/vi/chua-bai-inh-cam-nang-ay-u-ve-quan-the-chua-lon-nhat-viet |
| ninh_binh | Hang Múa | 100.000 đ | 150.000 đ | Hang Múa 150.000 đ từ 01/04/2026 (Sun Paradise Land; Vietnamtourism 10/2026 cùng mức); giá cũ 100.000 đ – https://sunparadiseland.com/SunParadiseLandHaNam/tin-tuc/gia-ve-hang-mua-bao-nhieu-cap-nhat-moi-nhat-va-kinh-nghiem-di-27632 |
| ninh_binh | Lam Kinh | 0 đ | 30.000 đ | Nhân Dân 02/2026: phí tham quan di tích Lam Kinh 30.000 đ người lớn, 15.000 đ trẻ em; miễn phí theo dịp lễ; trẻ em 1… – https://nhandan.vn/thanh-hoa-khong-thu-phi-trong-giu-phuong-tien-cua-nguoi-den-tham-quan-thanh-nha-ho-lam-kinh-den-ba-trieu-den-nua-am-tien-post944878.html |
| ninh_binh | Thành Nhà Hồ | 50.000 đ | 40.000 đ | Nhân Dân 02/2026: phí tham quan di sản Thành nhà Hồ 40.000 đ người lớn, 20.000 đ trẻ em; miễn phí theo dịp lễ; trẻ e… – https://nhandan.vn/thanh-hoa-khong-thu-phi-trong-giu-phuong-tien-cua-nguoi-den-tham-quan-thanh-nha-ho-lam-kinh-den-ba-trieu-den-nua-am-tien-post944878.html |
| ninh_binh | Đàn Kính Thiên | 50.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 50.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ninh_binh | Động Người Xưa | 125.000 đ | 0 đ | không bán vé riêng – đã gồm trong Vườn quốc gia Cúc Phương |
| ninh_thuan | Bảo Tàng Ninh Thuận | 30.000 đ | 15.000 đ | Vinpearl: Bảo tàng Ninh Thuận người lớn 15.000 đ, trẻ em 7.000 đ; trẻ em 7.000 đ; giá cũ 30.000 đ – https://vinpearl.com/vi/bao-tang-ninh-thuan-khanh-hoa |
| ninh_thuan | Tháp Chàm | 30.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 30.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| ninh_thuan | Tháp Pô Klong Garai | 30.000 đ | 20.000 đ | Review Tháp Po Klong Garai (2026): 20.000 đ người lớn, 10.000 đ trẻ em – thu theo NQ 32/2017, 12/2019, 13/2020 HĐND Ninh Thuận; trẻ em 10.000 đ; xe điện 25.000 đ khứ hồi tính riêng; giá cũ 30.000 đ – https://newlifetravel.vn/thap-po-klong-garai/ |
| ninh_thuan | Vịnh Vĩnh Hy | 200.000 đ | 80.000 đ | Vinwonders: tàu đáy kính ngắm san hô ~80.000 đ/người (gồm phí bảo tồn); ca-nô + tắm, lặn 150.000–200.000 đ; giá cũ 200.000 đ – https://vinwonders.com/vi/bai-viet-du-lich/kham-pha-vinh-vinh-hy/ |
| phan_thiet | Di Tích Trường Dục Thanh | 50.000 đ | 0 đ | miễn phí; MIA.vn: khu di tích Trường Dục Thanh miễn phí tham quan – https://mia.vn/cam-nang-du-lich/khu-di-tich-truong-duc-thanh-18852 |
| phan_thiet | Làng Chài Xưa | 0 đ | 100.000 đ | Vinwonders: bảo tàng Làng Chài Xưa 100.000 đ/người, trẻ dưới 1 m miễn phí; giá cũ 0 đ – https://vinwonders.com/vi/wonderpedia/news/lang-chai-phan-thiet/ |
| phan_thiet | Núi Tà Cú | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02; cáp treo tính riêng |
| phong_nha | Hang Thiên Đường | 270.000 đ | 250.000 đ | Động Thiên Đường: giá vé 2026 – 250.000 đ/người; giá cũ 270.000 đ – https://junglebosstours.com/vi/kham-pha/blog-du-lich/dong-thien-duong-quang-binh |
| phong_nha | Hang Tiên | 125.000 đ | 2.000.000 đ | Vinpearl: Hang Tiên chỉ tham quan theo tour Oxalis – tour 1 ngày (HT1) 2.000.000 đ/người; tour Hang Tiên – Tú Làn 5.200.000–5.800.000 đ; giá tour, có thể đã thay đổi; giá cũ 125.000 đ – https://vinpearl.com/en/hang-tien-cave-quang-binh |
| phong_nha | Hang Tám Cô | 125.000 đ | 0 đ | miễn phí; Vietnam Airlines: di tích tưởng niệm, không bán vé (khách có thể đóng góp tùy tâm) – https://www.vietnamairlines.com/go/vi/plan-book/travel/travel-guide/eight-ladies-cave |
| phu_quoc | Sunset Sanato | 0 đ | 100.000 đ | MIA.vn: Sunset Sanato 100.000 đ/lượt (từ 1,3 m), người có hộ khẩu Kiên Giang miễn phí; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/bai-bien-sunset-sanato-21449 |
| phu_quoc | Vườn quốc gia Phú Quốc | 60.000 đ | 0 đ | miễn phí; Vinpearl: vào Vườn quốc gia Phú Quốc miễn phí – https://vinpearl.com/vi/vuon-quoc-gia-phu-quoc |
| phu_yen | Ghềnh Đá Đĩa | 0 đ | 40.000 đ | VnEconomy: Nghị quyết 19/2023/NQ-HĐND Phú Yên – vé Gành Đá Đĩa 40.000 đ/người (gồm bảo hiểm); trẻ em 10.000 đ; giá cũ 0 đ – https://vneconomy.vn/phu-yen-tang-gia-ve-tham-quan-ganh-da-dia-bai-mon-mui-dien.htm |
| phu_yen | Hòn Ông | 160.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 160.000 đ về 0 đ theo duyệt của người dùng 2026-12-02; đảo đi bằng tàu của resort, tính riêng |
| phu_yen | Mũi Điện | 0 đ | 30.000 đ | VnEconomy: Nghị quyết 19/2023/NQ-HĐND Phú Yên – vé danh thắng Bãi Môn – Mũi Điện 30.000 đ/người/lần; giá cũ 0 đ – https://vneconomy.vn/phu-yen-tang-gia-ve-tham-quan-ganh-da-dia-bai-mon-mui-dien.htm |
| phu_yen | Tháp Nhạn | 30.000 đ | 0 đ | miễn phí; Vinpearl / MIA.vn: tháp Nhạn miễn phí tham quan, mở 6:30–23:00 – https://vinpearl.com/vi/thap-nhan-phu-yen-dak-lak |
| quy_nhon | Bãi Kỳ Co | 0 đ | 60.000 đ | MIA.vn: Kỳ Co 60.000 đ/người lớn (+ ca-nô 150.000 đ), Hòn Khô 80.000 đ (+ ca-nô); vé vào bãi; ca-nô tính riêng; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/review-quy-nhon-tron-bo-19089 |
| quy_nhon | Bảo Tàng Bình Định | 30.000 đ | 10.000 đ | Intour: bảng giá vé tham quan Bình Định – Bảo tàng tổng hợp Bình Định 10.000 đ (trang ghi 2026, có thể đăng từ trước); giá cũ 30.000 đ – https://intour.vn/kinh-nghiem-du-lich/update-bang-gia-ve-cac-diem-tham-quan-tai-binh-dinh-moi-nhat-1665.html |
| quy_nhon | Hòn Khô | 0 đ | 80.000 đ | MIA.vn: Kỳ Co 60.000 đ/người lớn (+ ca-nô 150.000 đ), Hòn Khô 80.000 đ (+ ca-nô); vé lên đảo; ca-nô tính riêng; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/review-quy-nhon-tron-bo-19089 |
| quy_nhon | Tháp Dương Long | 30.000 đ | 15.000 đ | Intour: bảng giá vé tham quan Bình Định – Tháp Dương Long 15.000 đ (trang ghi 2026, có thể đăng từ trước); giá cũ 30.000 đ – https://intour.vn/kinh-nghiem-du-lich/update-bang-gia-ve-cac-diem-tham-quan-tai-binh-dinh-moi-nhat-1665.html |
| sa_pa | Cầu Kính Rồng Mây | 0 đ | 500.000 đ | Bảng giá Khu du lịch Cầu kính Rồng Mây: 500.000 đ người lớn (gồm thang máy), 300.000 đ trẻ 1–1,4 m; vẫn hoạt động sau 01/10/2026 (Tiền Phong); trẻ em 300.000 đ; giá cũ 0 đ – https://junglebosstours.com/vi/kham-pha/blog-du-lich/khu-du-lich-cau-kinh-rong-may |
| sa_pa | Núi Hoàng Liên Sơn | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02; lên đỉnh Fansipan bằng cáp treo tính riêng |
| sa_pa | Thác Tiên Sa | 250.000 đ | 0 đ | không bán vé riêng – đã gồm trong vé tham quan bản Cát Cát – thác Cát Cát (150.000 đ; thác Tiên Sa là tên khác của thác Cát Cát theo Tiền Phong) |
| sa_pa | Vườn Quốc Gia Hoàng Liên Sơn | 60.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 60.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| tay_bac | Núi Phu Luông | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| tay_nguyen | Chư Yang Sin | 0 đ | 25.000 đ | MIA.vn / GreenSM (12/2024): vé tham quan VQG Chư Yang Sin ~25.000 đ; BQL khuyến cáo không trekking tự phát; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/hoa-minh-cung-thien-nhien-voi-vuon-quoc-gia-chu-yang-sin-5512 |
| tay_ninh | Vườn quốc gia Lò Gò-Xa Mát | 60.000 đ | 0 đ | miễn phí; Sun World Bà Đen: Vườn quốc gia Lò Gò – Xa Mát miễn phí vào cửa; thuê ghe tham quan tính riêng – https://sunworld.vn/vi/ba-den/an-choi/vuon-quoc-gia-lo-go-xa-mat |
| tphcm | Bảo tàng Lực lượng Vũ trang miền Đông Nam Bộ | 30.000 đ | 0 đ | miễn phí; MIA.vn / GreenSM: miễn phí với khách Việt Nam; khách nước ngoài 40.000 đ; chụp ảnh 10.000 đ – https://mia.vn/cam-nang-du-lich/bao-tang-luc-luong-vu-trang-mien-dong-nam-bo-18234 |
| tphcm | Dinh Thống Đốc Nam Kỳ | 50.000 đ | 30.000 đ | Vietnam Airlines / Thư viện Pháp luật: Bảo tàng TP.HCM (65 Lý Tự Trọng, dinh Gia Long) 30.000 đ, học sinh – sinh viên giảm 50%; giá cũ 50.000 đ – https://www.vietnamairlines.com/hk/vi/plan-book/travel/travel-guide/museum-in-ho-chi-minh |
| tphcm | Dinh Độc Lập | 40.000 đ | 80.000 đ | Trang chính thức Dinh Độc Lập: vé tham quan (Dinh + trưng bày) 80.000 đ, áp dụng từ 01/05/2026; giá cũ 40.000 đ – https://dinhdoclap.gov.vn/en/?p=346 |
| tphcm | Suối Tiên | 0 đ | 180.000 đ | MIA.vn / GreenSM (bảng giá 2025): vé cổng + xe lửa Suối Tiên 180.000 đ người lớn, 90.000–100.000 đ trẻ em; trẻ em 90.000 đ; giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/cong-vien-van-hoa-suoi-tien-12467 |
| tphcm | Tháp Tài chính Bitexco | 0 đ | 240.000 đ | Saigon Skydeck: người lớn 240.000 đ (10/2026); đài quan sát Saigon Skydeck tầng 49; giá cũ 0 đ – https://www.vietnamtourism.com/vi/thap-bitexco-va-saigon-skydeck-lich-su-tam-nhin-ve-va-danh |
| tphcm | Thảo Cầm Viên Sài Gòn | 0 đ | 60.000 đ | Thảo Cầm Viên: người lớn (từ 1,3 m) 60.000 đ, trẻ em 40.000 đ; trẻ em 40.000 đ; giá cũ 0 đ – https://vinpearl.com/vi/tron-bo-kinh-nghiem-di-thao-cam-vien-sieu-thu-vi-danh-cho-ban |
| tphcm | Đầm Sen | 0 đ | 300.000 đ | MIA.vn: CVVH Đầm Sen người lớn 300.000 đ mua tại cổng (01/2026, chưa đối chiếu trang chính thức); giá cũ 0 đ – https://mia.vn/cam-nang-du-lich/dam-sen-kho-13079 |
| vung_tau | Công Viên Nước Vũng Tàu | 0 đ | 199.000 đ | Sun World Vũng Tàu 08/2026: công viên nước Aqua Adventure ngày thường 199.000 đ người lớn; trẻ em 150.000 đ; cuối tuần, lễ 300.000 đ; giá cũ 0 đ – https://sunparadiseland.com/SunParadiseLandVungTau/tin-tuc/ve-sun-world-vung-tau-gia-ve-uu-dai-va-cach-mua-moi-nhat-26049 |
| vung_tau | Núi Thị Vải | 170.000 đ | 0 đ | chưa thấy thông tin thu phí (đã tra web 12/2026) – hạ ước lượng 170.000 đ về 0 đ theo duyệt của người dùng 2026-12-02 |
| vung_tau | Rừng Ngập Mặn Cần Giờ | 0 đ | 60.000 đ | Lại An Gift 2025: vé vào cổng khu du lịch sinh thái Vàm Sát (rừng ngập mặn Cần Giờ) 60.000 đ/người; trại cá sấu, đầm dơi… và đảo Khỉ bán vé riêng; giá cũ 0 đ – https://www.laiangift.com/cap-nhat-gia-ve-tham-quan-du-lich-can-gio-2025.html |

## 1 điểm chưa rõ – cần kiểm tra tay

Giữ nguyên giá đang có trong app. Phần lớn là điểm nhỏ không có bảng giá trên web, khu du lịch tư nhân, giá theo tour / thuyền, hoặc các nguồn ghi khác nhau.

| Vùng | Điểm | Giá đang có | Ghi chú |
|---|---|---|---|
| ha_long | Vịnh Bái Tử Long | 0 đ | có thu phí tham quan vịnh (QĐ 2269/2013/QĐ-UBND Quảng Ninh, chung với vịnh Hạ Long) nhưng chưa tìm được mức phí hiện hành; tàu / tour từ Cái Rồng – Ao Tiên tính riêng |

## Lưu ý

- Nguồn chính thức: Nghị quyết 55/2025/NQ-HĐND TP Huế (luatvietnam.vn), trang Dinh Độc Lập (dinhdoclap.gov.vn), cổng du lịch Đà Nẵng (danangfantasticity.com), báo Nhân Dân / SGGP / CafeF. Phần còn lại là trang du lịch (Vinpearl, MIA.vn, Sun Paradise Land, Vietnamtourism…) – có trang là đại lý bán vé, lý do sửa giá ghi rõ tên trang.
- Điểm phố cổ Hội An tính 24.000 đ/điểm như các điểm phố cổ đã đối chiếu trước đó (120.000 đ khách quốc tế / 5 điểm); khách Việt trả 80.000 đ / 5 điểm.
- “Không bán vé” theo loại điểm (505 điểm: chợ, phố, cầu, quảng trường, bãi biển, sông hồ, đảo tự nhiên, đền chùa nhà thờ…) không phải kết quả tra web; đã rà tay danh sách từng vùng và loại ra các nơi có bán vé (Thảo Cầm Viên, Đầm Sen, Bitexco, Sun World Hạ Long, Vườn hoa Đà Lạt, Cầu kính Rồng Mây, vịnh Lan Hạ…).

## Hoàn tác

- Sao lưu ngay trước khi ghi: `ung_dung/du_lieu_app/sao_luu/tai_khoan_20261202_105842_truoc_kiem_tra_gia.db` (đợt đầu) `tai_khoan_20261202_110806_truoc_kiem_tra_gia.db`, `tai_khoan_20261202_145329_...`, `tai_khoan_20261202_145559_...` và các bản `..._truoc_kiem_tra_gia.db` sau đó (mỗi đợt bổ sung một bản).
- Núi Yên Tử: Nghị quyết 101/2026/NQ-HĐND Quảng Ninh miễn phí tham quan danh thắng Yên Tử 2026–2028; 350.000 đ trong app là cáp treo khứ hồi 2 tuyến nên giữ nguyên.
- Huỷ toàn bộ: `python results/kiem_tra_gia_12_2026/hoan_tac.py --chac_chan` (id sửa trong `da_ghi.csv`; đợt đầu 1–577, các đợt bổ sung 578 trở đi); hoặc huỷ từng dòng ở Quản trị → Địa điểm.
- Tệp: `danh_sach.csv` (840 điểm trước khi sửa), `ket_qua/*.json` (kết luận + nguồn từng vùng), `tong_hop.csv`, `thay_doi.csv`, `da_ghi.csv`.

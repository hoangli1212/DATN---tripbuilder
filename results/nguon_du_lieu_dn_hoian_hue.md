# Nguồn dữ liệu du lịch Đà Nẵng – Hội An – Huế

Khảo sát ngày 17/10/2026. Phạm vi đếm theo khung tọa độ: Đà Nẵng – Hội An (vĩ độ 15.75–16.25, kinh độ 107.80–108.60), Huế (vĩ độ 16.10–16.80, kinh độ 107.20–108.00).

Ký hiệu cột `xac_minh`:
- **Đ (đếm):** đã tự đếm trên dữ liệu thật, gồm dữ liệu có trong máy hoặc truy vấn trực tiếp Overpass / Wikidata.
- **T (trang):** đã mở trang nguồn; con số lấy từ trang đó.
- **K (kết quả tìm kiếm):** chỉ thấy qua kết quả tìm kiếm, chưa mở được trang gốc.

Kiểu truy cập (`truy_cap`):
- **a:** tải về được ngay.
- **b:** phải đăng ký hoặc xin quyền.
- **c:** chỉ lấy được qua API hoặc crawler.

## Bảng A – Danh mục nguồn

| stt | Nguồn | Nhóm | Hướng | Truy cập | Quy mô tổng | Phần thuộc ĐN – HA – Huế | Thời gian | Giấy phép | Mã người dùng | Phù hợp (1–5) | Xác minh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Google Local Reviews (McAuley, UCSD) | N1, N2 | H1, H2 | **không tải được** | Bản 2018: 11.453.845 review, 4.567.431 người dùng, 3.116.785 địa điểm có GPS | **Không lấy được.** Máy chủ cũ jmcauley.ucsd.edu từ chối kết nối (ECONNREFUSED, 17/10/2026). Bản đang phát hành (`mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/`, năm 2021) chỉ có 51 tệp theo bang của Mỹ và một tệp "other". | 2018 / 2021 | Dùng cho nghiên cứu | có | 1 (không có dữ liệu VN) | T |
| 2 | YFCC100M – ảnh có tọa độ (bạn đã có trong máy) | N1 | H1 | a | 100 triệu ảnh toàn cầu | **ĐN – HA: 9.169 ảnh / 517 người; Huế: 7.119 ảnh / 359 người** | 2004–2014 | CC theo từng ảnh | có | 4 | Đ |
| 3 | Foursquare GSCD, Yang 2015 (bạn đã có trong máy) | N1 | H1 | a | 33,3 triệu check-in, 266.909 người dùng, 415 thành phố | **0 check-in.** Phần Việt Nam (16.119 check-in, 811 người) chỉ có TP.HCM. | 2012–2013 | Dùng cho nghiên cứu | có | 1 | Đ |
| 4 | Massive-STEPS | N1 | H1 | a | 15 thành phố, 10 quốc gia | **0.** Không có thành phố Việt Nam nào. | 2017–2018 | Apache-2.0 | có | 1 | T |
| 5 | Semantic Trails (figshare 7429076) | N1 | H1 | a | Check-in Foursquare toàn cầu năm 2013 và 2018, có cột `venue_city` | Chưa đếm. Trang trả về lỗi 403. | 2013, 2018 | chưa rõ | có | 3 | K |
| 6 | Gowalla / Brightkite (SNAP) | N1 | H1 | a | Gowalla: 6.442.890 check-in, 196.591 người; Brightkite: 4.491.143 check-in, 58.228 người | Chưa đếm. Dữ liệu chủ yếu ở Mỹ. | 2008–2010 | Dùng cho nghiên cứu | có | 2 | K |
| 7 | Weeplaces | N1 | H1 | a | 7.658.368 check-in, 15.799 người dùng | Chưa đếm | khoảng 2010–2013 | chưa rõ | có | 2 | K |
| 8 | ViHoRec (github MinhNguyenDS/ViHoRec) | N1, N2 | H1 | a | 17.911 tương tác, 6.822 người dùng, 560 khách sạn (Booking, Traveloka, Ivivu) | Chưa đếm. Có cột `location`, trong đó có Đà Nẵng. | đến 2026 | Dữ liệu: CC BY-NC 4.0 | có (đã ẩn danh) | 4 | T |
| 9 | CX Vietnamese hotel online reviews (Mendeley dp8s59xnb7) | N2 | H2 | a | 20.551 review TripAdvisor, khách sạn 3–5 sao ở 7 thành phố | Trang không nêu danh sách thành phố | xuất bản 07/2023 | CC BY 4.0 | không rõ | 4 | T |
| 10 | VLSP 2018 ABSA – review nhà hàng và khách sạn | N2, N4 | H2 | b (gửi đơn đăng ký) | 2 bộ review mức câu, có gán khía cạnh (aspect); trang không nêu kích thước | Không chia theo thành phố | 2018 | Dùng cho nghiên cứu, theo đơn đăng ký | không | 4 | T |
| 11 | Corpus review Foody + diadiemanuong (Nguyen và cs., 2022) | N2, N4 | H2 | b (liên hệ tác giả) | 236.867 review | Không rõ | 2011–2020 | chưa rõ | không rõ | 3 | K |
| 12 | Ntc-sv (Foody, khoảng 50.000 review) | N2, N4 | H2 | a (theo bài báo) | khoảng 50.000 | Không rõ | — | chưa rõ | không | 3 | K |
| 13 | Overture Maps Places (bạn đã có, bản 2026-09-23.1) | N3 | lập lịch, H2 | a | Toàn Việt Nam | **ĐN – HA: 78.729 địa điểm (2.634 sau lọc du lịch); Huế: 22.385 (1.078 sau lọc du lịch)** | 09/2026 | CDLA-Permissive-2.0 (theme places) | không | 5 | Đ |
| 14 | OpenStreetMap (Geofabrik `vietnam-latest.osm.pbf`) | N3 | lập lịch | a | 315 MB, cập nhật 16/10/2026 | **Thẻ tourism + nhà hàng / quán cà phê / đồ ăn nhanh: ĐN – HA 4.690; Huế 1.272** | liên tục | ODbL 1.0 | không | 5 | Đ (Overpass) |
| 15 | Wikidata | N3, N4 | H2, lập lịch | a (SPARQL) | — | **Mục có tọa độ: ĐN – HA 1.046; Huế 593** | liên tục | CC0 | không | 4 | Đ (SPARQL) |
| 16 | Foursquare Open Source Places | N3 | lập lịch | b (Hugging Face, phải đồng ý điều kiện) | Hơn 100 triệu địa điểm, 263 GB | Chưa đếm | 2025–2026 | Apache 2.0 | không | 4 | T |
| 17 | OpenTripMap API | N3 | lập lịch | c (API) | Hơn 10 triệu đối tượng (lấy từ OSM, Wikidata, Wikipedia) | Chưa đếm | liên tục | ODbL, cho phép lưu đệm | không | 3 | K |
| 18 | Văn bản tour của 11 công ty (bạn đã có, `data_tour/`) | N4 | H2, H1 | c (crawler có kiểm tra robots.txt) | 4.510 trang tour, 3.497 ngày lịch trình | Đã dùng trong đồ án | 10/2026 | Nội dung có bản quyền, chỉ dùng cho nghiên cứu | không | 5 | Đ |
| 19 | Wikivoyage (dump tại dumps.wikimedia.org) | N4, N3 | H2, lập lịch | a | Dump XML từng ngôn ngữ; mục "listing" có giờ mở cửa và giá | Chưa đếm | liên tục | CC BY-SA | không | 4 | K |
| 20 | Tripadvisor Content API | N2, N3 | H2 | c (API) | Theo bên thứ ba: 5.000 lượt gọi miễn phí / tháng | — | — | Chỉ được lưu đệm `location_id`; **cấm lưu trữ dữ liệu khác** | có | 2 | T (caching policy) |
| 21 | Open-Meteo Historical Weather API (ERA5) | N6 | lập lịch | c (API) | Dữ liệu theo giờ, độ phân giải 0,25°, từ năm 1940 | Toàn bộ khu vực | 1940 – nay | Miễn phí cho phi thương mại (theo bên thứ ba) | không | 3 | T |
| 22 | Cổng dữ liệu mở Đà Nẵng (opendata.danang.gov.vn) | N6, N3 | lập lịch | b (phải đăng nhập EGOV) | Báo chí nêu 510 đến 1.400 bộ dữ liệu | Chưa xác nhận có dữ liệu du lịch | — | chưa rõ | không | 2 | T |
| 23 | Số liệu khách du lịch Huế (báo chí, trích Sở Du lịch) | N6 | lập lịch | a | Năm 2024 khoảng 3,9–4 triệu lượt; 10 tháng 2025: 5,39 triệu lượt | Huế | 2024–2025 | — | không | 2 | K |
| 24 | Khảo sát VR du lịch Đà Nẵng (Mendeley, DOI 10.17632/2tg7ffdr56.1) | N6 | — | a | 359 phiếu khảo sát | Đà Nẵng | 2023 | chưa rõ | không | 1 | K |
| 25 | AirDNA / BnBCalc / Airbtics | N5 | lập lịch | c (trả phí) | Chỉ số tổng hợp về giá thuê và công suất phòng | ĐN – HA | 2025–2026 | Thương mại | không | 2 | K |

### Bảng A2 – Nguồn bổ sung (đợt tìm 2, 17/10/2026)

Các nguồn này tìm bằng API tìm kiếm của Hugging Face, GitHub và Zenodo nên tên và đường dẫn đều có thật. Các bộ đánh dấu Đ đã được tải về `D:\DoAnTotNghiep\du_lieu_ngoai\` và đếm trực tiếp.

Cột "Nhắc tên ĐN / HA / Huế" là số dòng có chứa tên "Đà Nẵng", "Hội An", "Huế" (có hoặc không dấu).

| stt | Nguồn (đường dẫn) | Nhóm | Hướng | Quy mô (đếm thật) | Thuộc ĐN – HA – Huế (đếm thật) | Giấy phép | Mã người dùng | Phù hợp | Xác minh |
|---|---|---|---|---|---|---|---|---|---|
| 26 | **TripAdvisor Vietnam Hotel Reviews** – zenodo.org/records/7967494 | N2, N1 | H2, H1 | **62.887 review, 56.836 người dùng, 3.910 khách sạn có tọa độ**, 2005–2022; 15.364 review tiếng Việt; có `tripType`, `stayDate` | **ĐN – HA: 95 khách sạn / 2.870 review / 2.818 người; Huế: 45 khách sạn / 5.497 review / 5.196 người** (đếm theo tọa độ khách sạn). Chỉ 9 người ở ĐN – HA và 154 người ở Huế review từ 2 khách sạn trở lên. | **CC BY 4.0** | có (đã ẩn danh) | 4 | Đ |
| 27 | hienbm/tripadvisor_vietnam (Hugging Face) | N2 | H2 | 23.559 dòng (đã tải phần train: 18.847); review khách sạn đa ngôn ngữ, có nhãn 6 khía cạnh | Nhắc tên: ĐN 425 / HA 857 / Huế 628 dòng (trong phần train) | không ghi | không | 3 | Đ |
| 28 | hienbm/tripadvisor_hotel_review_correction (Hugging Face) | N2 | H2 | 2.652 dòng | Nhắc tên: 29 / 66 / 51 | không ghi | không | 2 | Đ |
| 29 | trungtrandinh/hotel_danang_vietnam (Hugging Face) | N5, N3 | lập lịch | 7.372 cặp hỏi – đáp về khách sạn Đà Nẵng: hạng sao, quận, điểm đánh giá, **giá gốc và giá giảm (VNĐ)**, tiện ích | Nhắc Đà Nẵng: 3.738 dòng | không ghi, không có dataset card | không | 3 (nguồn giá phòng) | Đ |
| 30 | visolex/VLSP2018-ABSA-Hotel (bản sao VLSP 2018 trên Hugging Face) | N2, N4 | H2 | 5.600 review tiếng Việt, 34 nhãn khía cạnh | Nhắc tên: 215 / 61 / 10 | theo VLSP | không | 4 | Đ |
| 31 | visolex/VLSP2018-ABSA-Restaurant (Hugging Face) | N2, N4 | H2 | 4.751 review nhà hàng tiếng Việt, có nhãn khía cạnh | Nhắc tên: 11 / 8 / 0 | theo VLSP | không | 3 | Đ |
| 32 | pqthinh232/vietnamese-restaurant-review-sentiment-dataset (Hugging Face) | N2, N4 | H2 | 32.713 review nhà hàng tiếng Việt, có nhãn cảm xúc | Nhắc tên: 31 / 29 / 5 | không ghi | không | 2 | Đ |
| 33 | P829692/vietnamese_restaurant (Hugging Face) | N2 | H2 | 4.000 dòng có nhãn khía cạnh | gần như không có | không ghi | không | 1 | Đ |
| 34 | jasong03/nhandan_dulich (Hugging Face) – bài báo du lịch của báo Nhân Dân | N4, N6 | H2 | 1.129 bài (tiêu đề, tóm tắt, nội dung, URL, thẻ) | Nhắc tên: ĐN 185 / HA 67 / Huế 15 bài | không ghi; nội dung báo có bản quyền | không | 3 | Đ |
| 35 | MartinDang/travel-dataset-chatbot (Hugging Face) | N4 | H2 | 171.688 hội thoại tiếng Việt về khách sạn và tour; **có thể là dữ liệu sinh tự động**, chưa kiểm tra | Nhắc tên: ĐN 13.164 / HA 7.326 / Huế 490 | không ghi | không | 2 (phải kiểm tra chất lượng) | Đ |
| 36 | myduy/vnexpress_plain_text_du_lich và vnexpress_html_du_lich (Hugging Face) | N4 | H2 | 34,1 MB (text) và 1,55 GB (html); 1.000–10.000 bài | chưa đếm (phải đồng ý điều kiện mới tải được) | không ghi; nội dung VnExpress có bản quyền | không | 3 | T |
| 37 | tsang326/chatbot_dulich (Hugging Face) | N4 | H2 | 60 cặp hỏi – đáp về Đà Lạt | 0 | không ghi | không | 1 | T |
| 38 | GeoNames VN.zip (download.geonames.org) | N3 | H2, lập lịch | 67.144 địa danh Việt Nam, cập nhật 17/10/2026 | **ĐN – HA: 830 (311 là công trình / khu vực / địa hình); Huế: 838 (220)**; 440 và 620 mục có tên gọi khác | **CC BY 4.0** | không | 3 (bổ sung tên gọi khác) | Đ |
| 39 | Wikivoyage (en) – listing trên trang Hoi An | N4, N3, N5 | H2, lập lịch | Trang Hoi An: **74 listing** (26 see, 19 eat, 12 sleep, 11 buy…); 57 có tọa độ, 20 có giờ mở cửa, 27 có giá | Chỉ đếm trang Hội An | CC BY-SA | không | 3 | Đ (API) |
| 40 | Wikimedia Commons – ảnh có tọa độ (API geosearch) | N1 | H1 | Mỗi ảnh có người tải lên và thời gian | Bán kính 10 km quanh Hội An: **≥ 500 ảnh** (chạm giới hạn 500 của một lần truy vấn) | CC theo từng ảnh | có (tên người tải) | 2 | Đ (API) |
| 41 | OpenStreetMap public GPS traces (API trackpoints) | N1 | H1 | Vết GPS công khai kèm tên người dùng và thời gian | Một ô nhỏ trung tâm Hội An: ≥ 12 vết, ≥ 671 điểm (trang đầu) | ODbL; vết "identifiable" gắn với người dùng, cần cân nhắc quyền riêng tư | có | 2 | Đ (API) |
| 42 | GitHub QuanNguyen-da/Tourism-ETL-Pipeline-DaNang | N1, N2 | — | Mô tả có dữ liệu Flickr (ảnh trong khung Đà Nẵng), Booking và Agoda (review khách sạn) | README không ghi kích thước | không ghi | có (Flickr) | 2 (chỉ để tham khảo cách thu thập) | T |
| 43 | GitHub hnfakmal/Sentiment-Analysis-on-Vietnam-Hotels-60k-Reviews- | N2 | H2 | khoảng 60.000 review (theo tên repo); dữ liệu gốc dẫn về Zenodo 7967494 (#26) | — | không ghi | — | trùng với #26 | T |
| 44 | GitHub HongTin2104/VietNam-Travel-Recommendation-System | N3, N4 | H2 | `data.xlsx`: mô tả địa danh của 63 tỉnh | chưa đếm | MIT (mã nguồn) | không | 2 | T |
| 45 | GitHub 1109inc/vietnam-travel-dataset | N2 | H2 | 1 tệp `vietnam_travel_dataset.json`; trang không ghi kích thước | chưa đếm | không ghi | ? | 1 | T |
| 46 | Số liệu khách du lịch Đà Nẵng (Sở Du lịch, qua báo chí) | N6 | lập lịch | Năm 2024 khoảng 10,9 triệu lượt khách cơ sở lưu trú phục vụ (4,1 triệu khách quốc tế) | Đà Nẵng | — | không | 2 | K |
| 47 | Giá vé di tích Huế (báo chí, theo Nghị quyết 14/2019/NQ-HĐND) | N5 | lập lịch | Đại Nội khoảng 200.000 đ; lăng Minh Mạng, Tự Đức, Khải Định khoảng 150.000 đ; một số điểm 50.000 đ | Huế | — | không | 3 (phải kiểm tra lại với Trung tâm Bảo tồn) | K |

**Không tải hoặc mở được ở đợt này:**
- Ba bộ trên Hugging Face: Bach293/dulich_hanoi, ikevinova/vnv-hotel, tsang326/dulichDaLat. Đều thuộc vùng khác nên không ảnh hưởng.
- Trang Kaggle: công cụ tìm kiếm không trả về kết quả nào từ kaggle.com.
- Numbeo: không tìm thấy trang dữ liệu của Đà Nẵng.

## Bảng B – Top 10 nên dùng

1. ~~Google Local Reviews (#1).~~ Đã loại vì bản 2018 không còn tải được, còn bản 2021 chỉ có dữ liệu Mỹ.
   - Thay bằng **TripAdvisor Vietnam Hotel Reviews (#26)**: CC BY 4.0, khoảng 8.400 review về khách sạn ở ĐN – HA – Huế, có mã người dùng và kiểu chuyến đi. Dùng làm văn bản cho H2 (lưu trú).
   - Với H1 thì gần như không dùng được: rất ít người review từ 2 khách sạn trở lên.
2. **Overture Places (#13).** Gần 100 nghìn địa điểm trong 2 khung, sẵn có trong máy. Là nguồn chính cho danh sách địa điểm và quán ăn của phần lập lịch.
   - Cần làm: lọc theo loại hình; cột `tin_cay` dùng để loại địa điểm kém tin cậy.
3. **YFCC100M (#2).** Dữ liệu hành vi thật duy nhất đã xác nhận: 876 người, khoảng 16 nghìn ảnh.
   - Cần làm: dựng hành trình giống `xu_ly/vn_hanh_trinh.py`. Quy mô nhỏ nên phù hợp làm tập đánh giá hơn là tập train.
4. **OpenStreetMap (#14).** Gần 6.000 điểm du lịch và ăn uống.
   - Cần làm: lấy thẻ `opening_hours`, `fee` và `cuisine` để bổ sung giờ mở cửa và giá cho phần lập lịch.
5. **Văn bản tour của bạn (#18).** Nguồn chính của H2 hiện tại. Có thể mở rộng thêm công ty du lịch ở Đà Nẵng và Huế.
6. **ViHoRec (#8).** Tương tác người dùng – khách sạn tại Việt Nam, đã ẩn danh.
   - Cần làm: lọc `location` về Đà Nẵng, Hội An, Huế. Dùng được cho gợi ý khách sạn.
   - Lưu ý: giấy phép NC, chỉ dùng phi thương mại.
7. **CX Vietnamese hotel reviews (#9).** Khoảng 20 nghìn review, CC BY 4.0. Bổ sung văn bản cho H2 về lưu trú.
8. **VLSP 2018 ABSA (#10).** Review nhà hàng và khách sạn tiếng Việt, có gán khía cạnh. Dùng được để tinh chỉnh thêm PhoBERT theo miền ẩm thực và lưu trú.
9. **Wikidata (#15).** Hơn 1.600 mục có tọa độ, kèm **tên gọi khác** (alias).
   - Cần làm: dùng alias để che tên đầy đủ hơn. Đây chính là cách sửa lỗi "Chùa Cầu Nhật Bản" chỉ được che một phần.
10. **Wikivoyage (#19).** Văn bản hướng dẫn du lịch, giấy phép mở, có các mục "listing" kèm giờ mở cửa và giá. Bổ sung tài liệu mô tả cho H2.

## Bảng C – Khoảng trống

| Loại dữ liệu cần | Tình trạng | Cách bù hợp pháp |
|---|---|---|
| Chuỗi hành vi thật (check-in, lịch trình) tại ĐN – HA – Huế, quy mô lớn | **KHÔNG TÌM THẤY** nguồn lớn đã xác nhận. Foursquare GSCD và Massive-STEPS đều có 0 bản ghi; YFCC chỉ có 876 người. | 1) Lọc Google Local theo khung tọa độ. 2) Khảo sát người dùng: biểu mẫu thu "các nơi đã đi theo thứ tự" (cần đồng ý thu thập, ẩn danh). 3) Dùng văn bản tour làm hành vi thay thế (đồ án đang làm). |
| Bộ hỏi – đáp du lịch tiếng Việt | **KHÔNG TÌM THẤY** | Tự tạo bộ câu hỏi người dùng (đã có 120 câu), hoặc sinh từ Wikivoyage / văn bản tour rồi kiểm tra tay. |
| Giá vé tham quan và giá món ăn có cấu trúc | Rải rác, không có bộ dữ liệu tổng hợp | Thẻ `fee` và `charge` của OSM; website ban quản lý di tích; prompt thu thập có nguồn (đã soạn). |
| Lượt khách theo tháng | Chỉ có số liệu quý hoặc năm trên báo chí | Cục Thống kê và Sở Du lịch tỉnh (niên giám thống kê). |
| Review điểm tham quan (không phải khách sạn) bằng tiếng Việt | Không có bộ công khai | Google Local (nếu có phần Việt Nam); Tripadvisor API **cấm lưu trữ** nên không dùng được để làm bộ dữ liệu. |

## Mục D – Nhật ký tìm kiếm

| Nơi tìm | Truy vấn hoặc thao tác | Kết quả |
|---|---|---|
| Web | Vietnam check-in dataset Foursquare Da Nang next POI | 0 bộ dữ liệu hữu ích (chỉ danh sách Foursquare, xMap thương mại) |
| Web | Vietnamese restaurant hotel review dataset aspect-based sentiment VLSP 2018 | VLSP 2018 |
| Web | Hugging Face dataset Vietnamese travel tourism Da Nang Hoi An Hue | 0 |
| Web | Kaggle dataset Vietnam hotels reviews Da Nang Hoi An | ViHoRec, CX hotel reviews, bài TripAdvisor của VKU |
| Web | Foody.vn review dataset Vietnamese sentiment GitHub | Corpus 236.867 review, các bài dùng dữ liệu Foody |
| Web | "Da Nang" tourism dataset Mendeley / Zenodo / Figshare | Khảo sát VR Đà Nẵng (nhỏ); các bộ không thuộc Việt Nam |
| Web | Foursquare Open Source Places | FSQ OS Places |
| Web | Massive-STEPS cities | Có 15 thành phố, không có thành phố Việt Nam |
| Web | Google Local reviews UCSD | Google Local |
| Web | ViHoRec | Xác nhận thông tin |
| Web | Vietnamese tourism QA dataset | 0 |
| Web | Đà Nẵng cổng dữ liệu mở du lịch | Cổng dữ liệu mở (phải đăng nhập) |
| Web | Semantic Trails | figshare 7429076 |
| Web | UIT-ViSFD / UIT-ABSA | Chỉ có review điện thoại, không phải du lịch |
| Web | TripAdvisor reviews Vietnam attractions | Không có bộ nào riêng cho điểm tham quan |
| Web | Wikivoyage dump, OpenTripMap | Cả hai |
| Web | Thống kê khách du lịch Huế | Số liệu năm, quý, lũy kế |
| Web | Gowalla / Brightkite / Weeplaces Vietnam | Bộ dữ liệu toàn cầu, chưa có số liệu riêng Việt Nam |
| Web | HF Vietnamese hotel / foody reviews | Ntc-sv, Vreview |
| Web | Google Maps reviews dataset Vietnam | Chỉ có công cụ scrape, không có bộ dữ liệu |
| Web | Geofabrik Vietnam | Trang tải |
| Web | Open-Meteo historical | API |
| Web | Tripadvisor Content API terms | Chính sách lưu đệm |
| Web | Inside Airbnb Vietnam | Chỉ có trang thương mại |
| Trang đã mở | Mendeley CX; GitHub ViHoRec; GitHub Massive-STEPS; trang dữ liệu McAuley; VLSP resources; Hugging Face FSQ OS Places; Geofabrik; opendata.danang | Như các dòng ở Bảng A |
| Không mở được | figshare (lỗi 403), Mendeley 3yvrvc8s3r (lỗi 503), hrcak.srce.hr (không phân giải được tên miền), máy chủ UCSD (sandbox chặn) | Đánh dấu K hoặc "chưa đếm" |
| Đếm trực tiếp | Overture, YFCC, Foursquare GSCD (dữ liệu trong máy); Overpass (OSM); Wikidata SPARQL | Đánh dấu Đ |

## Tự kiểm tra

- **Số nguồn:** đã xem xét 44 ứng viên, giữ 25 nguồn trong Bảng A.
  - 19 nguồn bị loại vì không thuộc Việt Nam hoặc không phải dữ liệu, ví dụ: Tourism Dataset Indonesia, khảo sát du lịch Trung Quốc trên Zenodo, review Sheikh Zayed, review nhà hàng Thổ Nhĩ Kỳ, UIT-ViSFD và UIT-ViSD4SA (review điện thoại), các công cụ scrape của Apify, xMap, hồ sơ Fiverr, bộ TripAdvisor trên Kaggle không rõ quốc gia, UCI Travel Reviews (Đông Á), bộ đếm theo giờ của UCI.
- **Kiểm tra URL:** **chưa đạt hết**. Các dòng đánh dấu K chưa mở được trang gốc, cần kiểm tra lại trước khi dùng.
- **Số liệu kích thước:** mọi con số đều có nguồn (T), là số tự đếm (Đ), hoặc ghi "chưa đếm" hay "không nêu".
- **Đủ nhóm N1–N6:** có. Phần thiếu ghi ở Bảng C.
- **Nguồn loại (c):** đã ghi điều khoản cho Tripadvisor (cấm lưu trữ), OpenTripMap (ODbL, cho phép lưu đệm), Open-Meteo và văn bản tour (đã kiểm tra robots.txt khi crawl).

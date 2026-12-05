# Ghi chú hạn chế – hệ thống gợi ý và lập lịch trình du lịch Việt Nam

Phạm vi: chỉ dữ liệu và ứng dụng Việt Nam (từ 17/10/2026). Phần thí nghiệm trên dữ liệu Ý (TripBuilder) và Flickr User-POI đã được tách ra, lưu tại `_thung_rac/du_lieu_y/`.

## 1. Mở rộng dữ liệu Việt Nam sang các tỉnh du lịch khác (16/10/2026)
- Đã quét YFCC100M thêm 9 vùng: Huế mở rộng, Hội An mở rộng, Đà Nẵng mở rộng, Cần Thơ, Mỹ Tho–Bến Tre, Mũi Né, Ninh Bình, Vũng Tàu, Phú Quốc (`yfcc_quet.py --vung vn2`). Địa điểm lấy từ Wikidata (`vn_dia_diem.py`) cộng điểm nóng ảnh (`vn_diem_nong.py`). Hành trình được ghép bằng `vn_hanh_trinh.py`.
- Số chuyến có từ 2 điểm trở lên: Huế mở rộng 70, Hội An mở rộng 119, Đà Nẵng mở rộng 4, Cần Thơ 3. Mỹ Tho–Bến Tre, Mũi Né, Ninh Bình, Vũng Tàu và Phú Quốc đều 0.
- Nguyên nhân: YFCC chỉ có ảnh đến năm 2014, và mỗi vùng này chỉ có 400–800 ảnh hợp lệ từ 36–80 người. Wikidata cũng có rất ít địa điểm ở đây (2–7 mỗi vùng). Nếu hạ ngưỡng điểm nóng xuống 3–4 người thì chỉ thêm vài ô, chủ yếu là khách sạn hoặc bãi biển, nên không làm vì sẽ thành nhiễu. Kết luận: YFCC đã cạn cho Việt Nam ngoài Hà Nội, TP.HCM, Hội An và Huế.
- Mô hình chung với Huế và Hội An mở rộng (`results/vn_chung2.csv`, Hit@10 test, trung bình 5 seed; cột trái là mô hình riêng từng thành phố, cột phải là mô hình chung):
  - Hà Nội: 0.519 → 0.534
  - TP.HCM: 0.560 → 0.561
  - Hội An mở rộng: 0.786 → 0.826
  - Huế mở rộng: 0.850 → 0.794
- Hội An mở rộng cho ra cùng các chuyến như bản cũ, nên không có thêm dữ liệu.
- Tập test của Huế chỉ có khoảng 54 mẫu: mỗi mẫu tương ứng 1,8 điểm Hit@10 và kết quả dao động 0.74–0.89 giữa các seed. Vì vậy so sánh giữa các biến thể cho Huế không đáng tin.
- Huế và Hội An bản mở rộng có danh sách địa điểm khác bản cũ (`vn_chung.csv`), nên không so trực tiếp được với các con số cũ.

## 2. Dữ liệu lịch trình tour Việt Nam (thu thập 16/10/2026)
- **Nguồn:** trang tour công khai của 7 công ty: Vietravel, Saigontourist, BestPrice, Bến Thành Tourist, Vietran, Lửa Việt, Exotravel. Danh sách trang lấy từ sitemap.
  - Chỉ đọc các trang robots.txt cho phép với `*`, kiểm tra từng URL. Nghỉ 1,5 giây giữa hai yêu cầu.
  - Các trang chặn thu thập (Du Lịch Việt, iVIVU, Chudu24, TripAdvisor, Viator, GetYourGuide, Traveloka...) không được dùng.
  - Chỉ lưu nội dung lịch trình để trích chuỗi địa điểm phục vụ nghiên cứu; không phát hành lại văn bản mô tả.
- **Quy mô:** 2.849 trang tour, trong đó 2.750 lịch trình khác nhau sau khi bỏ trùng theo nội dung. Ước tính 1.470 tour trong nước với 5.704 ngày lịch trình.
  - Lọc trong nước dựa trên tên địa danh Việt Nam và nước ngoài trong tiêu đề, nên còn sai sót cần kiểm tra lại.
  - Còn các tour gần trùng nhau (cùng chương trình, khác ngày khởi hành hoặc khác giá), nên khi chia tập phải tách theo nhóm tour gần trùng để tránh rò rỉ.
- **Bản chất dữ liệu:** đây là lịch trình do công ty du lịch thiết kế, không phải hành vi thật của từng du khách. Mô hình học được cách sắp xếp lộ trình hợp lý theo kinh nghiệm của ngành, không học được sở thích cá nhân.
  - Thứ tự trong mô tả gần đúng với thứ tự tham quan, nhưng các trang ghi chú rằng thứ tự có thể thay đổi theo thực tế.
- **Tên địa điểm:** từ điển Wikidata toàn Việt Nam (`data_tour/tu_dien_vn.csv`, 4.886 mục, phần lớn là núi) chỉ khớp khoảng 14% số tên in đậm trong tour, nên cần bước trích tên địa điểm riêng.
- **Bổ sung đợt 3:** thêm Hoàng Việt Travel, Golden Tour, G Adventures và Intrepid. Tổng cộng có 3.703 trang có lịch trình từ 11 nguồn. Sau khi bỏ trùng còn khoảng 1.749 tour trong nước với 7.067 ngày lịch trình. Con số này vẫn chỉ là ước tính theo từ khoá; sẽ lọc chính xác bằng toạ độ ở bước trích địa điểm.
- **Bị loại:** Vietnam Travel Group (không tách được lịch trình), Vietlux (sitemap chỉ có trang danh mục), TST Tourist (không tách được lịch trình) và 311 trang Vietran không có lịch trình theo ngày.

## 3. Foursquare Global-scale Check-in (Yang và cs., TIST 2015)
- **Dữ liệu:** check-in Foursquare từ 4/2012 đến 9/2013 ở 415 thành phố. Lưu tại `../foursquare_global/` (bản zip, chưa giải nén). Phải trích dẫn Yang, Zhang, Qu (ACM TIST 2015).
- **Việt Nam:** chỉ có TP.HCM, gồm 16.119 check-in của 811 người tại 4.724 địa điểm (`vn_checkins.csv`, `vn_pois.csv`).
  - Phần lớn là sinh hoạt hằng ngày: nhà riêng, quán cà phê, nhà hàng, văn phòng.
  - Điểm tham quan chỉ có 600 check-in và 54 chuyến có từ 2 điểm trở lên.
  - Sau khi bỏ nhà, công sở, khách sạn, sân bay..., còn 9.898 check-in ăn uống, mua sắm, tham quan và giải trí; 1.816 chuyến có từ 2 điểm trở lên của 294 người, trên 3.533 địa điểm.
- **Ý nghĩa:** đây là dữ liệu hành vi thật duy nhất có được cho Việt Nam ngoài ảnh YFCC, nhưng chỉ có ở TP.HCM.
  - Hợp với sở thích "ẩm thực, mua sắm".
  - Dữ liệu rất thưa: trung bình khoảng 2,8 check-in mỗi địa điểm, một nửa số người chỉ có từ 3 check-in trở xuống.
  - Dữ liệu đã cũ (2012–2013).
  - Thời gian được đổi sang giờ địa phương theo độ lệch múi giờ có trong dữ liệu.

## 4. Overture Maps Places (bản 2026-09-23.1)
- **Nguồn:** kho S3 công khai của Overture Maps Foundation, tổng hợp dữ liệu từ Meta, Microsoft, Foursquare, OSM... Giấy phép CDLA-Permissive-2.0, một phần ODbL tuỳ nguồn.
  - Script `ov_dia_diem.py` chỉ tải các nhóm dòng Parquet có bbox giao khung Việt Nam, không tải cả 11 GB.
- **Quy mô:** 1.573.657 địa điểm có quốc gia = VN (`../overture_vn/ov_vn_2026-09-23.1.parquet`). Lọc theo loại hình còn 57.235 địa điểm du lịch, giải trí và tôn giáo (`ov_vn_du_lich.parquet`).
- **Độ phủ tên địa điểm** trong 300 cụm in đậm phổ biến nhất của tour trong nước: Wikidata khớp 64, Overture phần du lịch 122, Overture toàn bộ 170.
  - Phần lớn các cụm không khớp là chữ giao diện như "giá tour bao gồm", "điều kiện", giờ giấc.
  - Vẫn sót một số điểm nổi tiếng, ví dụ Chùa Cầu Hội An.
- **Hạn chế:**
  - Trường tỉnh/thành trong địa chỉ hầu như trống, nên phải xác định tỉnh theo toạ độ.
  - Phân loại có nhiễu; ví dụ nhóm "garden" lẫn cả cửa hàng vật liệu nên đã phải loại ra.
  - Độ tin cậy (confidence) không đồng đều và có địa điểm trùng nhau giữa các nguồn.

## 5. Trích chuỗi địa điểm từ văn bản tour (`tour_chuoi.py`)
- **Phương pháp:** dò tên trong văn bản theo một từ điển địa danh (gazetteer), dựa trên quy tắc; chưa phải mô hình học máy nhận diện tên.
  - **Từ điển:** gồm tên trong Overture (mọi loại hình) và Wikidata. Chỉ giữ các tên mở đầu bằng từ loại địa điểm (chùa, đền, chợ, hồ, thác...), hoặc thuộc loại hình du lịch, hoặc có trong Wikidata.
  - **Loại bỏ:** tên tỉnh, huyện, thị xã, thị trấn (lấy từ Wikidata) cùng danh sách từ chung.
  - **Khi dò trong văn bản:** chỉ nhận khi khớp nguyên tên, và phải có ít nhất một âm tiết viết hoa ngoài từ loại đứng đầu.
  - **Chọn vị trí khi tên trùng:** vùng chính của ngày là vùng có nhiều tên khớp trong phạm vi 60 km nhất.
  - **Gộp:** các vị trí cách nhau dưới 60 m, cùng tên trong phạm vi 10 km, hoặc tên lồng nhau trong phạm vi khoảng 3 km.
- **Kết quả:**
  - 1.598 tour trong nước (lọc theo từ khoá).
  - 2.195 ngày có từ 2 điểm trở lên, trung bình 3,4 điểm mỗi ngày.
  - 5.228 bước chuyển, 905 địa điểm.
  - 834 nhóm tour gần trùng, gom từ 1.329 tour: tour cùng công ty và có Jaccard tập địa điểm ≥ 0,6. Nếu gom cả giữa các công ty, các tour sẽ nối dây chuyền thành một nhóm 111 tour Đà Nẵng (11% dữ liệu), nên chỉ gom các biến thể của cùng một công ty; việc nhiều công ty chọn cùng một tuyến là tín hiệu thật.
- **Độ chính xác:** do Claude soát thủ công, chưa có người gán nhãn độc lập.
  - Trên mẫu 30 ngày (khoảng 95 lần nhắc tên), độ chính xác khoảng 86% sau 4 vòng sửa (vòng đầu khoảng 73%).
  - Lỗi còn lại: tên trùng nhau bị đặt sai nơi (ví dụ Chùa Bà bị đặt ở Mỹ Tho thay vì Tây Ninh), tên khác nhau của cùng một nơi (đèo Thung Khe / đèo Đá Trắng), và tên tiếng Anh.
  - **Độ phủ** khoảng 50–60%: sót các điểm không có đúng tên trong Overture hoặc Wikidata, như Ngọ Môn, Tam Cốc, Fansipan, đồi A1. Những vùng mà tên điểm du lịch trùng tên huyện (ví dụ Đồng Văn, Mèo Vạc ở Hà Giang) bị mất nhiều dữ liệu.
- **Giờ giả lập:** tour không có giờ cho từng điểm, nên giờ được gán theo thứ tự (8:00 + 90 phút × vị trí). Các đặc trưng liên quan đến giờ vì vậy chỉ phản ánh vị trí của điểm trong ngày.
- **Kết quả huấn luyện** (`tour_train.py`, `results/tour_vn_nhom.csv` và `tour_vn_ngay.csv`; Hit@10 trên test, trung bình 5 seed):

  | Mô hình | Chia theo nhóm tour (kết quả chính) | Chia theo ngày (đối chiếu) |
  |---|---|---|
  | LightGBM | 0.831 ± 0.018 | 0.878 |
  | EASE | 0.774 | 0.774 |
  | Item-CF | 0.757 | 0.786 |
  | Markov | 0.667 | 0.782 |
  | Phổ biến lân cận 15 km | 0.591 | 0.585 |
  | Popularity toàn quốc | 0.126 | 0.164 |

  - Chia theo ngày làm LightGBM tăng thêm 0,047 và Markov tăng 0,115. Đây chính là mức rò rỉ do tour gần trùng, nên chỉ báo cáo cách chia theo nhóm.
  - Theo vùng (chia theo nhóm, Hit@10 của LightGBM): Nha Trang 0.903, Quy Nhơn 0.902, Hà Nội 0.899, Phú Quốc 0.845, Huế 0.842, Ninh Bình 0.832, Cần Thơ 0.825, Sa Pa 0.822, Đà Nẵng 0.795, Đà Lạt 0.757, TP.HCM 0.745 (EASE 0.747), Hạ Long 0.721 (EASE 0.779).
  - Tập test của mỗi vùng chỉ có 20–160 mẫu, nên độ lệch chuẩn của từng vùng khoảng 0,05–0,13.
- **Không so trực tiếp với YFCC hay TripBuilder.** Tour được thiết kế theo khuôn và ít điểm mỗi ngày, nên bài toán dễ hơn hành vi tự do của du khách. Việc LightGBM vượt "phổ biến lân cận" (0.831 so với 0.591) cho thấy mô hình học được thứ tự tuyến, chứ không chỉ chọn điểm nổi tiếng gần đó.
- **Chia tập:** chia train/val/test theo nhóm tour gần trùng (`tour_train.py`). Các fold out-of-fold bên trong tập train vẫn chia theo ngày (dùng `tb_v2` gốc), nên đặc trưng OOF có thể hơi lạc quan; tập test không bị ảnh hưởng.

## 6. Nhận diện tên địa điểm bằng học máy (`tour_ner.py`)
- **Nhãn yếu:** các cụm in đậm mà công ty du lịch đánh dấu trong mô tả.
  - Bỏ cụm có chữ số, cụm IN HOA toàn bộ, buổi/bữa ăn, khách sạn, hãng bay; cắt mỗi cụm về phần tên riêng.
  - Chỉ dùng ngày có từ 2 cụm hợp lệ trở lên: 10.838 ngày (2.528 ngày của tour trong nước), 3,3 triệu âm tiết. Tour nước ngoài cũng được dùng để học.
- **Mô hình:** Logistic Regression gán nhãn B/I/O cho từng âm tiết. Đặc trưng: âm tiết và lân cận ±2, hình dạng chữ, từ loại địa điểm, động từ dẫn, và kết quả dò từ điển. Bỏ các cụm chỉ có 1 âm tiết.
- **Đánh giá:** 436 ngày của tour trong nước được giữ lại, chia theo tour; so với nhãn in đậm.

  | Cách làm | Khớp nguyên cụm (P / R / F1) | Khớp một phần (F1) |
  |---|---|---|
  | Dò từ điển | 0.269 / 0.289 / 0.278 | 0.389 |
  | NER LogReg | 0.456 / 0.419 / 0.437 | 0.602 |
  | NER + Viterbi | 0.773 / 0.155 / 0.259 | không dùng, quá dè dặt |

  Nhãn in đậm không đầy đủ (công ty không in đậm mọi địa điểm), nên precision đo được chỉ là cận dưới.
- **Đưa NER vào dữ liệu huấn luyện** (`tour_chuoi.py --ner` → `data_vn/tour_vn_ner`): gộp tên do từ điển tìm được với tên mới do NER phát hiện, tìm toạ độ gần đúng trong Overture trong phạm vi 40 km.
  - Thu được 2.411 ngày (+10%), 6.222 bước chuyển (+19%), 1.119 địa điểm.
  - Phần toạ độ gần đúng chỉ đúng khoảng 50%: cụm bị cắt cụt và tên trùng ở vùng khác (ví dụ "Linh Ứng Tự" bị đặt ở Hà Nội).
  - Trên bộ này LightGBM đạt Hit@10 0.766 ± 0.020 (EASE 0.721, Markov 0.613).
  - **Kết luận:** bộ dữ liệu chính vẫn là bản dò từ điển (`tour_vn`, độ chính xác khoảng 86%). NER được trình bày như một thành phần học máy nhận diện tên; điểm nghẽn là bước tìm toạ độ cho tên mới.

## 7. Ứng dụng Việt Nam (`ung_dung/app_vn.py`, `lap_lich_vn.py`)
- **Phạm vi:** 5 vùng (Hà Nội, Đà Nẵng – Hội An, Huế, Nha Trang, Phú Quốc), 68 địa điểm nhập tay trong `dia_diem_vn.csv`.
  - Mỗi điểm ghi mức tin cậy: báo chí / trang chính chủ / trang du lịch / ước lượng / chưa xác minh.
  - Toạ độ đối chiếu với Overture; một số điểm được sửa tay vì Overture hoặc dữ liệu tour đặt sai.
  - Tra cứu tháng 10/2026. Nhiều giá vé chưa có nguồn chính thức, ví dụ: Huế chỉ xác nhận được giá vé gộp; Bà Nà chỉ có giá khách nội tỉnh nên dùng mức thận trọng 950 nghìn.
- **Chi phí** (`chi_phi_vn.csv`):
  - Giá phòng và mức ăn uống là ước lượng của tác giả. KAYAK chỉ cho giá thấp nhất; vietnamtourism.com cho khoảng giá món ăn.
  - Taxi theo bảng giá GrabCar 4 chỗ Hà Nội (Grab, 08/07/2026), áp dụng chung cho cả 5 vùng.
  - Chưa gồm vé máy bay/tàu đến nơi, xe máy thuê, tour biển trọn gói và phụ phí mùa cao điểm.
- **Ngân sách do người dùng nhập là ràng buộc không vượt:**
  - Lưu trú và ăn uống trừ trước, giữ lại 5% dự phòng.
  - Vé và taxi mỗi ngày bị chặn bởi chiều chi phí của OR-Tools; tiền chưa dùng chuyển sang ngày sau.
  - Nếu ngân sách không đủ cho phần cố định, ứng dụng báo và gợi ý hạng khách sạn / mức ăn vừa ngân sách.
- **Thời gian di chuyển:** quãng ≤ 1 km đi bộ 4,5 km/h; xa hơn đi taxi 22 km/h trong nội thành, 35 km/h đường dài, cộng 5 phút gọi xe; quãng đường bằng đường chim bay × 1,3. Bữa trưa và bữa tối là khoảng nghỉ (break) trong khung giờ cố định.
- **Mô hình:** LightGBM huấn luyện trên dữ liệu tour (train + test của cách chia nhóm, seed 0, early stopping trên validation), lưu ở `models/ranker_tour_vn.txt`.
  - Trọng số α = 0,75 giữa mô hình và độ phổ biến, chọn trên validation (xem mục 8).
  - Điểm không có trong dữ liệu tour (Chợ Đồng Xuân, Bảo tàng Dân tộc học, bãi biển Mỹ Khê) chỉ có điểm thưởng sàn 0,05 × hệ số sở thích.
  - Các vùng ít điểm (Hà Nội 15 điểm) có thể hết điểm trước khi hết chuyến; ứng dụng báo đó là ngày tự do.

## 8. Mô hình có giúp đề xuất hành trình không? (`tour_lich_trinh.py`, `results/tour_lich_trinh.csv`)
- **Cách đánh giá:** giống `tb_lich_trinh.py` của TripBuilder.
  - Mỗi ngày lịch trình trong tập test (chia theo nhóm tour, 5 seed, 197–252 ngày mỗi seed) cho trước điểm xuất phát, K điểm cần chọn, và quỹ thời gian đủ để đi đúng lộ trình thật theo mô hình di chuyển của ứng dụng.
  - Ứng viên là mọi địa điểm trong 30 km quanh điểm xuất phát, áp dụng chung cho mọi phương pháp. Kết quả được so với lộ trình thật của tour.
- **Kết quả** (trung bình 5 seed):

  | Phương pháp | F1 | pairs-F1 | Khả thi |
  |---|---|---|---|
  | OR + độ phổ biến | 0.321 ± 0.020 | 0.189 | 100% |
  | OR + Markov | 0.333 | 0.202 | 100% |
  | TopK-LightGBM (không tối ưu) | 0.345 | 0.210 | 70% |
  | OR + LightGBM 2 bước | 0.368 | 0.218 | 100% |
  | **OR-Hybrid** | **0.379 ± 0.024** | **0.223** | 100% |

  - OR-Hybrid tốt hơn OR + độ phổ biến khoảng 18% về F1, và cao hơn ở cả 5 seed (seed 1 chỉ hơn sát: 0.344 so với 0.341).
  - α chọn trên validation là 0.75 ở cả 5 seed, nên ứng dụng dùng α = 0.75.
- **Trong ứng dụng, mô hình ít làm thay đổi lịch trình:** so với chỉ dùng độ phổ biến, chỉ khoảng 4/34 điểm khác nhau trên 5 vùng.
  - Nguyên nhân: mỗi vùng có 15–25 địa điểm, nhóm 6–8 điểm nổi tiếng nhất áp đảo, còn ràng buộc thời gian và ngân sách quyết định phần lớn lựa chọn.
  - Khi khác, mô hình thường chọn điểm hay đi kèm trong tour thật (Chợ Hàn, nhà cổ Tấn Ký, Hòn Mun) thay cho khu vui chơi đắt tiền.
- **Danh sách địa điểm của ứng dụng:** thêm 30 điểm tự động từ dữ liệu tour (`tao_dia_diem_tu_dong.py` → `dia_diem_vn_tu_dong.csv`), có lọc tay. Thông tin giá và giờ của các điểm này là ước lượng theo loại; đảo và vịnh tính như tour tàu (3 giờ, khoảng 350 nghìn). Một số điểm bị loại vì toạ độ trong dữ liệu tour sai (Ba Vì, Đường Lâm, Suối Chiếu).

## 9. Quán ăn nổi tiếng (`ung_dung/quan_an_vn.csv`), ưu tiên Đà Nẵng – Hội An – Huế
- **Nguồn:**
  - Đà Nẵng: danh sách MICHELIN Guide Vietnam 2026 (công bố 04/06/2026), lấy qua trang du lịch chính thức của Đà Nẵng (danangfantasticity.com). Đã đối chiếu tên và địa chỉ với Overture.
  - Hội An và Huế: Michelin chưa đánh giá hai thành phố này, nên dùng các quán lâu năm được báo chí và trang du lịch nhắc tới (VnExpress, VinWonders, mytour.vn, mia.vn).
- **Quy mô:** 45 quán, gồm Đà Nẵng 28 (13 Bib Gourmand, 13 Selected, 2 quán lâu năm), Hội An 9, Huế 8.
  - Bỏ các nhà hàng fine-dining và món ngoại, cùng những quán không tìm được toạ độ đáng tin (Mì Quảng Sứa Hồng Vân, Lê Gia Khang, Quán Nhân...).
  - Chè Mợ Tôn Đích và bánh tráng kẹp Dì Hoa được xếp vào nhóm ăn vặt, không gợi ý cho bữa chính.
- **Hạn chế:**
  - Phần lớn giờ mở cửa và khoảng giá là ước lượng theo loại món (đánh dấu "ước lượng giá/giờ").
  - Một số quán có nhiều cơ sở hoặc các nguồn ghi địa chỉ khác nhau (Bún chả cá Hờn, Ăn Thôi, Bún bò Mệ Kéo); đã ghi chú từng trường hợp.
  - Toạ độ của cao lầu Thanh và bánh khoái Lạc Thiện là ước lượng theo con đường.
  - Danh sách quán chỉ dùng để gợi ý trong ứng dụng, không dùng huấn luyện mô hình. Chi phí ăn uống trong ngân sách vẫn tính theo mức người dùng chọn.
- **Cách gợi ý:** với mỗi bữa sáng (gần khách sạn), trưa và tối, chọn quán cùng vùng, có bán bữa đó, mở cửa lúc ăn, giá trung bình ≤ 1,5 × mức chi cho bữa đó, và chưa gợi ý trong chuyến.
  - Xếp hạng theo khoảng cách trong 3 km, có điểm cộng cho Michelin (cộng nhiều hơn nếu người dùng thích ẩm thực / mua sắm).
  - Không có quán nào trong 3 km thì lấy quán gần nhất trong 12 km.
- **Mở rộng 02/12/2026 – làm thử 5 vùng** (`thu_thap/quan_noi_tieng.py`, nhật ký `data_vn/toan_quoc/quan_noi_tieng_khop.csv`):
  - **Quán ăn:** +32 quán ở Hà Nội 9, TP.HCM 6 (đều Michelin Bib Gourmand 2026), Đà Lạt 5, Nha Trang 5, Phú Quốc 7 (bài tổng hợp của VinWonders, MIA.vn, Sun Paradise Land). 44 quán cũ giữ nguyên.
  - **Cà phê** (`ung_dung/ca_phe_vn.csv`, mới): 35 quán ở 7 vùng (cả Đà Nẵng – Hội An, Huế). Chỉ **gợi ý gần điểm**: một dòng dưới điểm trong lịch (≤ 1 km, đang mở lúc rời điểm, tối đa 2 quán / ngày) và mục “Cà phê nổi tiếng gần đây” ở trang chi tiết (≤ 1,5 km). Không xếp vào lịch, không tính tiền.
  - **“Nổi tiếng”** nghĩa là được Michelin, báo hoặc cổng du lịch giới thiệu – **không có số lượt khách thật** (Google Maps, Foody không cho lấy dữ liệu). Bài nguồn từ 2025–2026; giờ và giá nhiều quán là ước lượng theo món (ghi rõ trong `muc_tin_cay`).
  - **Tọa độ:** khớp quán cùng tên trên OpenStreetMap (cùng địa chỉ, hoặc cùng tên và nằm đúng con phố của nguồn), không có thì số nhà từ Nominatim, hoặc giữa con phố nếu **cả phố** ngắn ≤ 600 m (gộp mọi đoạn cùng tên tải từ Overpass). 29/96 quán chỉ có tên một phố dài nên bị **bỏ**, không đoán tọa độ (vd Bún bò Bà Sồi, Cookbook Cafe).
  - **Mở rộng tiếp (02–03/12/2026, 28 vùng):** danh sách quán chuyển ra `data_vn/toan_quoc/quan_noi_tieng_nguon.csv` (293 quán có nguồn, nạp từng lô bằng `thu_thap/quan_noi_tieng_them.py`, lô lưu ở `quan_noi_tieng_lo/`). Định vị được **130/293** quán → app có 125 quán ăn (28 vùng, gồm 44 quán cũ) và 49 quán cà phê (12 vùng). Vùng nhỏ giữ được ít (Phan Thiết 1/11, Buôn Ma Thuột 2/14, Hạ Long 2/11) vì bản đồ mở thiếu số nhà, nguồn chỉ ghi phố dài; Mai Châu, Lý Sơn, Khe Sanh, Cát Tiên, Tây Bắc không có nguồn ghi địa chỉ. Giờ / giá thiếu trong nguồn được ước lượng theo loại món (cột `gio_nguon` / `gia_nguon` = 0).
  - **Tăng độ phủ (03/12/2026):** (1) quán cà phê OpenStreetMap (`thu_thap/ca_phe_osm.py` → `ung_dung/ca_phe_osm.csv`, 4.742 quán ≤ 1,5 km quanh điểm, 32 vùng) dùng khi gần điểm không có quán cà phê nổi tiếng, ghi "OpenStreetMap, chưa rà soát"; (2) ngưỡng "phố ngắn" nới 0,6 → 1 km (`PHO_NGAN_KM`, vị trí có thể lệch ~500 m); (3) thêm nguồn Huế, Hạ Long; quán ăn OSM lấy thêm cho Huế (316) và Khe Sanh. Đà Nẵng – Hội An vẫn chỉ dùng quán rà soát.
  - Vùng có ít quán nổi tiếng (Hà Nội ~9 quán ở phố cổ): bữa ăn không có quán nổi tiếng trong 3 km thì gợi ý **quán OpenStreetMap gần đó** trước khi lấy quán nổi tiếng ở xa. Đà Nẵng – Hội An và Huế không có quán OSM nên vẫn như cũ.

## 10. Mở rộng ứng dụng lên 15 vùng
- **10 vùng mới:** Hạ Long, Ninh Bình, Sa Pa, Đà Lạt, Quy Nhơn, Phú Yên, Cần Thơ, Phong Nha, Côn Đảo, Cao Bằng.
- **Nguồn địa điểm:** lấy tự động từ dữ liệu tour (`tao_dia_diem_tu_dong.py`, mỗi vùng 7–22 điểm), có bán kính riêng cho từng vùng.
  - Gộp các điểm cách nhau dưới 400 m. Có danh sách loại soát tay cho tên trùng hoặc chung chung và toạ độ sai.
  - Điểm cáp treo Fansipan được thêm tay, vì toạ độ trong dữ liệu tour bị đặt giữa thị xã.
- **Giá vé có nguồn** cho các điểm nổi tiếng: Tràng An 250 nghìn, Tam Cốc 120 nghìn, Hang Múa 100 nghìn, Fansipan 800 nghìn, động Phong Nha 150 nghìn, Thiên Đường 250 nghìn, Datanla 30 nghìn, vịnh Hạ Long khoảng 300 nghìn.
  - Phần lớn lấy từ trang du lịch và có thể đã cũ.
  - Các điểm còn lại ước lượng theo loại (ví dụ đảo và vịnh tính 3 giờ, khoảng 350 nghìn).
- **Chi phí ăn ở** của 10 vùng mới là ước lượng của tác giả.
- Hà Giang chưa thêm vì dữ liệu tour chỉ có 7 điểm.

## 11. Lịch trình nhiều thành phố (`lap_tuyen` trong `lap_lich_vn.py`)
- **Chia số ngày** cho từng vùng tỷ lệ với số địa điểm (mỗi vùng ít nhất 1 ngày); người dùng chỉnh được. Đêm cuối của vùng cuối được trừ đi.
- **Di chuyển liên tỉnh** (ước lượng):
  - Đường bộ: quãng đường = khoảng cách đường chim bay × 1,3; tốc độ 55 km/h (nếu trên 150 km) hoặc 45 km/h, cộng 30 phút; giá khoảng 1.100 đ/km/người, tối thiểu 150 nghìn. Đối chiếu: limousine Hà Nội – Sa Pa 250–450 nghìn, 5–6 giờ (vietnamtourism.com).
  - Máy bay: khi quãng đường trên 700 km hoặc đi/đến đảo; tính 4,5 giờ tính từ lúc rời khách sạn đến khi tới nơi, khoảng 1,5 triệu/người (bảng giá Vietnam Airlines 2026: 1,0–1,7 triệu một chiều).
- **Ngày chuyển tỉnh:** rời khách sạn lúc 7:30, tham quan bắt đầu 30 phút sau khi đến; đến sau giờ kết thúc trừ 90 phút thì ngày đó không tham quan.
- **Ngân sách** vẫn là ràng buộc không vượt: chi phí cố định gồm lưu trú, ăn uống và vé di chuyển liên tỉnh.
- **Hạn chế:**
  - Chưa tối ưu thứ tự các vùng; người dùng chọn thứ tự.
  - Chưa tính khách sạn khác nhau theo khu trong cùng vùng.
  - Chưa có lịch tàu, xe hay chuyến bay thật.

## 12. Hiểu câu tiếng Việt bằng học máy (`ung_dung/hieu_cau_ml.py`)
- **Kiến trúc:**
  - Gán nhãn chuỗi B/I/O bằng Logistic Regression trên từ đã bỏ dấu, cho 7 loại cụm: điểm đến, số ngày, số đêm, tiền, số người, thích, không thích. Các cụm thích / không thích liền nhau được gộp, cực tính theo đa số.
  - Bộ phân loại TF-IDF + Logistic Regression cho: nhóm sở thích (thêm nhóm "Khác", ngưỡng tin cậy 0,45), ngân sách mỗi người hay cả nhóm, ngân sách theo ngày, và nhịp đi.
  - Các quy tắc nhỏ dùng để đổi cụm thành giá trị (số bằng chữ, "8tr5", "cuối tuần").
- **Dữ liệu huấn luyện:** 10.000 câu sinh tự động từ mẫu và từ điển cụm.
- **Đánh giá** (cột v2 là bản sau khi bỏ tên các thành phố Ý khỏi từ điển và huấn luyện lại):
  - Hai bộ câu cũ (71 câu, đã bỏ 4 câu về Ý) đã được nhìn thấy trong khi cải tiến bộ sinh dữ liệu, nên kết quả trên đó lạc quan. Bộ luật cũng đã được chỉnh trên chính các câu này.
  - **Bộ câu mới (30 câu, `cau_thu_moi.json`)** được viết trước khi cải tiến và không dùng để chỉnh mô hình. Đây là so sánh công bằng.

  | Chỉ số trên bộ câu mới | Học máy v1 | Học máy v2 | Luật |
  |---|---|---|---|
  | Đúng hoàn toàn cả câu | 53% | 53% | 33% |
  | Điểm đến | 100% | 100% | 67% |
  | Ngân sách | 83% | 93% | 97% |
  | Sở thích | 63% | 63% | 73% |
  | Hỏi lại khi thiếu | 100% | 100% | 67% |

  - Học máy nhận ra được tuyến nhiều điểm đến; bộ luật chỉ lấy điểm đầu tiên.
  - Bộ luật thua chủ yếu vì từ điển chưa có các vùng mới. Học máy yếu hơn ở phân nhóm sở thích (cụm mơ hồ như "phố cổ", "dạo phố", "vui chơi").
  - Bộ câu thử do chính tác giả viết, nên chưa phản ánh đầy đủ cách người dùng thật diễn đạt.
- **Kết quả lưu:** `results/hieu_cau_danh_gia.json` (bộ cũ), `results/hieu_cau_moi.json` (bộ mới); mô hình ở `ung_dung/mo_hinh_hieu_cau.joblib`.

## 13. Hướng 2 – So khớp câu người dùng với địa điểm bằng độ tương đồng cosine (`tour_tai_lieu.py`, `tour_cosine.py`, `tour_cosine_cau.py`)
- **Tài liệu mô tả địa điểm:** ghép các câu trong văn bản tour có nhắc tên địa điểm. Chỉ xét những địa điểm có trong lịch trình của chính ngày đó, nên khớp chính xác. Mỗi tài liệu gồm tên, loại và tối đa 12 câu.
  - Chia theo nhóm tour: 70% train, 10% val, 20% test (seed 0). Tài liệu chỉ dựng từ câu của tour train.
  - Có 7.978 câu mô tả; 663/905 địa điểm có tài liệu.
- **Bài đánh giá tự động:** câu mô tả thật trong tour test được che tên địa điểm (thay bằng "[địa điểm]") và bỏ tên tỉnh, thành phố. Mô hình phải tìm đúng địa điểm bằng cosine. Có 1.143 câu test sau khi bỏ trùng.
- **Mô hình nhúng câu** (chạy trong `venv_sthgcn` có GPU, đã cài thêm `sentence-transformers` 3.3.1, `pyvi`, `datasets`, `accelerate`; PyTorch và transformers giữ nguyên):
  - `intfloat/multilingual-e5-base`
  - `bkai-foundation-models/vietnamese-bi-encoder` (PhoBERT, tách từ bằng pyvi)
  - Mốc so sánh: TF-IDF.
  - Tinh chỉnh bằng MultipleNegativesRankingLoss trên cặp (câu đã che tên, tài liệu ngắn của địa điểm gồm 2 câu train khác), 2 epoch, chọn epoch theo val. Mô hình lưu ở `models/nhung_e5`, `models/nhung_phobert`.
- **Kết quả trên câu mô tả trong tour** (MRR, cùng vùng / toàn quốc):

  | Phương pháp | Cùng vùng | Toàn quốc |
  |---|---|---|
  | TF-IDF | 0.665 | 0.455 |
  | e5 dùng nguyên | 0.528 | 0.269 |
  | e5 tinh chỉnh | 0.631 | 0.379 |
  | PhoBERT dùng nguyên | 0.474 | 0.210 |
  | PhoBERT tinh chỉnh | 0.609 | 0.356 |

  - Tinh chỉnh tăng MRR 20–29%.
  - TF-IDF vẫn cao nhất ở bài này, vì câu hỏi và tài liệu cùng lấy từ văn bản tour nên trùng từ nhiều.
- **Kết quả trên 40 câu kiểu người dùng** (`cau_hoi_nguoi_dung.json`, 10 vùng, nhãn địa điểm phù hợp do tác giả gán; xếp hạng trong cùng vùng):

  | Phương pháp | nDCG@5 | P@1 | MRR |
  |---|---|---|---|
  | TF-IDF | 0.835 | 0.80 | 0.882 |
  | e5 dùng nguyên | 0.814 | – | – |
  | e5 tinh chỉnh | 0.832 | – | – |
  | PhoBERT dùng nguyên | 0.831 | – | – |
  | **PhoBERT tinh chỉnh (tốt nhất)** | **0.887** | **0.85** | **0.910** |

  - PhoBERT tinh chỉnh được chọn cho ứng dụng (`ung_dung/vector_dia_diem.npz`).
  - Hạn chế: bộ chỉ có 40 câu, nhãn do tác giả gán, nên chênh lệch giữa các phương pháp chưa đủ ý nghĩa thống kê.
- **Trong ứng dụng:**
  - Máy chủ `ung_dung/nhung_cau_server.py` (venv_sthgcn, cổng 8765) biến câu thành vector. Ứng dụng (.venv) tính cosine với vector địa điểm.
  - Câu nhiều ý được tách theo dấu câu và các từ "và", "với", "rồi"; mỗi địa điểm lấy cosine lớn nhất.
  - Điểm thưởng địa điểm = 0,5 × cosine (chuẩn hoá) + 0,5 × [hành vi LightGBM + độ phổ biến], nhân hệ số sở thích, rồi OR-Tools lập lịch.
  - Nếu máy chủ chưa chạy, ứng dụng dùng TF-IDF.
  - Trọng số 0,5 đặt cố định, chưa tinh chỉnh.
- **Nâng cấp PhoBERT (`tour_cosine_v2.py`, 17/10/2026; kết quả `results/cosine_v2.csv`, hình `bao_cao/hinh/vn8_cosine_nang_cap.png`):**
  - **Bộ đánh giá mới:** 40 câu cũ chuyển thành tập DEV, chỉ dùng để chọn tham số. Thêm 80 câu mới (`cau_hoi_nguoi_dung_test.json`, 8 câu/vùng × 10 vùng, có câu không dấu) làm tập TEST để báo cáo. Tập test khó hơn: cùng một cách, nDCG@5 trên dev khoảng 0,91 nhưng trên test khoảng 0,85.
  - Trọng số kết hợp (a, b) được chọn trên tập val câu tour hoặc 40 câu dev, không dùng tập test.

  | Bước | MRR câu tour test | nDCG@5 người dùng test |
  |---|---|---|
  | TF-IDF (mốc) | 0,684 | 0,705 |
  | PhoBERT tinh chỉnh v1, 1 vector/địa điểm (app cũ) | 0,592 | 0,830 |
  | B1 nhiều vector/địa điểm (max cosine theo câu) | **0,734** | 0,826 |
  | B2 v1 + TF-IDF (a = 0,9 với câu người dùng) – **dùng trong app** | 0,698 | 0,850 |
  | B3 huấn luyện lại trên dữ liệu sạch (bỏ 13% câu giờ giấc, ăn uống, khách sạn, điểm hẹn, câu trùng) | 0,700 | 0,786 |
  | B4 + âm khó cùng vùng/cùng loại, CachedMNRL, lô 64 | 0,700 | 0,800 |
  | B5 + 6 epoch, lô không trùng địa điểm (lr 2e-5 tốt hơn 3e-5) | 0,722 | 0,783 |
  | B6 + câu hỏi giả lập kiểu người dùng (20% bỏ dấu) | 0,717 | 0,821 |
  | B7 B1/B2 + xếp lại top-10 bằng cross-encoder PhoBERT tự huấn luyện | 0,729 | **0,861** |

  - **Kết luận:**
    - Nhiều vector cho mỗi địa điểm (B1) giúp rõ với câu mô tả tour, MRR tăng từ 0,592 lên 0,734.
    - Kết hợp với TF-IDF (B2) giúp với câu người dùng, nDCG@5 tăng từ 0,830 lên 0,850, gần như không tốn chi phí, nên được đưa vào ứng dụng.
    - Huấn luyện lại (B3–B6) chưa vượt bản v1. Câu giả lập kiểu người dùng (B6) là thay đổi có ích nhất trong nhóm này: nDCG@5 người dùng tăng từ 0,783 lên 0,821.
    - Cross-encoder dùng một mình kém (nDCG@5 0,647). Khi kết hợp chỉ tăng thêm khoảng 0,011, xấp xỉ 1 câu trong 80, nhưng tốn thêm một mô hình và thời gian suy luận, nên chưa đưa vào ứng dụng.
  - **Hạn chế:**
    - B3–B6 khác v1 cùng lúc ở nhiều yếu tố: tài liệu ứng viên đã lọc sạch, kích thước lô, loss (Cached MNRL), cặp huấn luyện. Vì vậy so sánh với v1 chưa thật sự tách được từng yếu tố.
    - Mỗi cấu hình chỉ chạy 1 seed.
    - Tập test chỉ có 80 câu do tác giả viết và gán nhãn; chênh lệch dưới khoảng 0,02 có thể chỉ do 1–2 câu.
    - Câu không dấu vẫn yếu.
  - **Bước 8 – mô hình nền lớn hơn `BAAI/bge-m3`** (XLM-R large, 568 triệu tham số, tải 17/10/2026 với sự đồng ý của người dùng):
    - Tinh chỉnh theo cấu hình B6 nhưng chỉ mở 4 lớp trên cùng (50M/568M tham số), vì GPU chỉ có 4 GB. Chạy 4 epoch, lr 2e-5, mô hình lưu ở `models/nhung_bge_m3_mo4`.
    - Với câu người dùng, mỗi mô hình lấy biến thể có điểm dev cao nhất.

    | Mô hình | MRR câu tour test (nhiều vector, max) | nDCG@5 người dùng test |
    |---|---|---|
    | bge-m3 dùng nguyên | 0,735 | 0,703 |
    | bge-m3 tinh chỉnh 4 lớp | **0,749** (cao nhất mọi bước) | 0,748 |
    | PhoBERT v1 + TF-IDF (app) | 0,698 | **0,850** |

    - **Kết luận:** bge-m3 khớp câu mô tả tour tốt nhất, nhưng với câu kiểu người dùng lại kém PhoBERT rõ rệt, kém 0,10 nDCG@5. Vì vậy ứng dụng vẫn dùng PhoBERT. Có thể do PhoBERT được huấn luyện riêng cho tiếng Việt có tách từ, trong khi bge-m3 chỉ được tinh chỉnh 4 lớp.
    - Dùng bge-m3 cũng tốn hơn: vector 1024 chiều so với 768, và chạy chậm hơn khoảng 3 lần.
  - **Ứng dụng:** `app_vn.py` dùng điểm lai = 0,9 × z(cosine PhoBERT) + 0,1 × z(cosine TF-IDF), z tính trong các vùng đang xét, rồi đưa về [0, 1]. Câu được tách vế theo cả từ nối không dấu (va, voi, roi, cung).

## 15. Tập trung 3 vùng chính: Đà Nẵng – Hội An – Huế (17–18/10/2026)

- **Dữ liệu ngoài:**
  - Khảo sát 47 nguồn: `results/nguon_du_lieu_dn_hoian_hue.md`.
  - Tiền xử lý bằng `xu_ly/tien_xu_ly_ngoai.py`, kết quả ở `data_vn/ngoai/` (xem `BAO_CAO.md`).
  - Đã kiểm tra: Google Local 2018 không còn tải được; Foursquare GSCD và Massive-STEPS không có dữ liệu ở 3 vùng.
- **Danh sách địa điểm** (`du_lieu_train/ba_vung/`):
  - Sửa tay bằng `sua_dia_diem.csv`, mỗi dòng có lý do và nguồn tọa độ: gộp 33 điểm, bỏ 4 điểm, sửa 37 điểm.
  - Tìm thêm từ 5 nguồn bằng `xu_ly/tim_dia_diem_ba_vung.py`.
  - Tách 3 chùa Linh Ứng.
  - Kết quả: **158 điểm tham quan**, chưa có quán ăn và khách sạn.
- **Câu mô tả hướng 2** (`train/huong2_cosine/tao_cap_ngoai.py`): tổng **5.967 câu** (train 3.611 / val 744 / test 1.612), 122/158 điểm có câu.
  - Nguồn: tour, Wikipedia (đã kiểm tra tiêu đề, loại và vùng; bỏ bài có tiêu đề là tên chung), iVIVU, báo Nhân Dân, review, Wikivoyage.
  - Lọc câu khoảng cách, giá, giờ, đặt phòng và lịch trình liệt kê.
  - Chia tập theo tài liệu gốc.
- **Train lại** (`train/huong2_cosine/train_ba_vung.py`, `results/cosine_ba_vung.csv`), xếp hạng trong cùng vùng, trên 80 câu người dùng test (`cau_hoi_nguoi_dung_ba_vung.json`):

  | Cấu hình (1 vector + TF-IDF) | nDCG@5 | P@1 |
  |---|---|---|
  | TF-IDF | 0,649 | 0,56 |
  | PhoBERT v1 (toàn quốc) | 0,726 | 0,70 |
  | PhoBERT gốc tinh chỉnh 3 vùng | 0,765 | 0,66 |
  | v1 tinh chỉnh tiếp 3 vùng | 0,765 | 0,69 |
  | **v1 tinh chỉnh tiếp 3 vùng + review khách sạn (dùng trong app)** | **0,772** | **0,725** |

  - MRR trên câu tour test (318 câu): tăng từ 0,601 (v1) lên 0,696.
  - Câu test nguồn ngoài, phần lớn là câu lịch sử trong Wikipedia, khó đoán địa điểm: MRR chỉ khoảng 0,37.
- **Ứng dụng:**
  - `ung_dung/dia_diem_ba_vung.csv`: 35 điểm giữ thông tin nhập tay; 123 điểm có giờ mở cửa và giá vé **ước lượng theo loại**, đã ghi rõ trong app.
  - `vector_dia_diem.npz`: mô hình C+KS, a = 0,7.
  - App chỉ còn 2 vùng (`CHI_BA_VUNG` trong `lap_lich_vn.py`).
  - **Gợi ý khách sạn:** đúng hạng sao, giá ≤ mức giá phòng đã tính trong ngân sách người dùng nhập.
- **Hạn chế:**
  - 36 điểm chưa có câu mô tả.
  - Câu người dùng do tác giả viết và gán nhãn; chênh lệch 0,046 nDCG trên 80 câu chưa đủ ý nghĩa thống kê; mỗi cấu hình chỉ chạy 1 seed.
  - Chỉ 20 khách sạn có từ 5 review, nên khách sạn chưa so khớp bằng cosine.
  - Giá khách sạn chỉ có ở Đà Nẵng (511 khách sạn, nguồn Hugging Face, không rõ ngày thu thập). Huế và Hội An mới hiện khách sạn TripAdvisor, chưa lọc theo giá.
  - Mô hình hành vi LightGBM chỉ nối được với 60/158 điểm có mã tour. Các điểm còn lại dựa vào cosine và độ phổ biến bằng 0.
  - Bộ hiểu câu (`hieu_cau_ml.py`) đôi khi đọc sai số người và sở thích; chưa train lại cho 3 vùng.

## 16. Bổ sung câu cho mọi địa điểm + file train gộp (18/10/2026)
- **File gộp:** `du_lieu_train/ba_vung/du_lieu_train_cosine.jsonl` / `.csv`, gồm 10.048 câu (train 6.135 / val 1.330 / test 2.583). Mô tả cột và thống kê ở `du_lieu_train_cosine.md`; số câu theo từng điểm ở `so_cau_theo_dia_diem.csv`.
- **Nguồn mới, đều là văn bản nguyên văn (không viết thêm câu, không dùng phần tóm tắt của công cụ tìm kiếm):**
  - `thu_thap/thu_nhac_ten_wiki.py`: tìm toàn văn mọi tên gọi trên Wikipedia và Wikivoyage vi/en, được 1.477 bài. Chỉ giữ bài về địa danh, bỏ bài cả thành phố, nhân vật, sự kiện, phường/quận. Kết quả 555 câu.
  - `thu_thap/thu_trang_web_dia_diem.py`: 93 URL tìm thủ công cho các điểm thiếu câu (`trang_web_dia_diem.csv`). Chỉ lấy chữ trong thẻ `<p>`. Mỗi trang phải chứa từ khóa kiểm tra; ví dụ trang về nhà lưu niệm Bác Hồ ở Dương Nỗ, hay bảo tàng nông cụ ở Vĩnh Long, đã bị loại. Kết quả 2.029 câu. Phần lớn là blog du lịch thương mại (vinpearl, vinwonders, mia, mytour, vietnambooking), ngoài ra có báo Văn hóa, Pháp luật, VnExpress, Vietnamnet, danangfantasticity. Bản quyền thuộc các trang này, chỉ dùng cho nghiên cứu, không phân phối lại.
- **Sửa tên gọi:**
  - `bo_ten_khac.csv`: bỏ 11 nhóm bí danh sai hoặc quá chung, ví dụ "Phú Xuân" và "Cố đô Huế" của cầu Phú Xuân, "chợ đêm", "Chùa Ông", "Hưng Miếu" của Thế Miếu.
  - `them_ten_khac.csv`: thêm tên tiếng Việt cho điểm mang tên tiếng Anh, ví dụ Hội quán Triều Châu.
  - `che_them.csv`: che thêm tên rút gọn như "helio", "non nước". Sau khi che, chỉ còn khoảng 2–3% câu web chứa tên rút gọn, chủ yếu là nội dung như "Quan Công", "người Quảng Đông".
- **Kết quả bổ sung:** số điểm có câu tăng từ 122 lên 143; số điểm có ≥ 5 câu tăng từ 102 lên 135. Một số câu liệt kê nhiều điểm (tour iVIVU) bị loại vì sau khi thêm bí danh, câu nhắc > 3 điểm.
- **Hạn chế:**
  - 15 điểm vẫn chưa có câu, 8 điểm có dưới 5 câu, chủ yếu là chợ dân sinh, công viên nhỏ, cầu, và Nhà thờ Tin Lành (chỉ có hồ sơ PDF).
  - **ĐÃ SỬA (19/10/2026)** 3 lỗi danh sách địa điểm, bằng `sua_dia_diem.csv`. Bảng này nay chạy 2 lần trong `tao_du_lieu_ba_vung.py`: trước và sau bước mở rộng. Danh sách còn 156 điểm (Đà Nẵng – Hội An 88, Huế 68).
    - "Hải Vọng Đài" đổi thành "Vọng Hải Đài (Bạch Mã)", vùng chuyển sang Huế, loại chuyển sang Thiên nhiên.
    - Bỏ "An Bang" (Wikidata Q31645002, địa danh trong đất liền).
    - Gộp "Museum of Hoi An History and Culture" vào "Bảo tàng Hội An".
    - Nhãn câu người dùng sửa 2 câu. File app `ung_dung/dia_diem_ba_vung.csv` và `vector_dia_diem.npz` đã tạo lại. Bản cũ lưu trong `_thung_rac`.
  - Câu blog có văn phong quảng bá và đôi khi nêu mẹo du lịch; đã lọc mẹo, giá vé, đi lại nhưng vẫn còn sót.
  - **Tập test thay đổi**, nên kết quả ở mục 15 (nDCG@5 0,772...) không so trực tiếp được với mô hình train trên file mới; cần train và đánh giá lại.

## 17. Train lại trên file gộp + thử cách chấm / kết hợp khác (19/10/2026)
- **Train lại** bằng `colab/train_cosine_colab.ipynb`: PhoBERT bkai, MNRL, 5.758 bộ ba, 6 epoch.
  - Máy cá nhân: chọn epoch 6, val MRR 0,376. Trên Colab, đỉnh ở epoch 4 (val MRR 0,378) rồi giảm, tức đã overfit.
  - Trên 80 câu người dùng test: nDCG@5 0,804 (đã train + TF-IDF), so với 0,760 (gốc + TF-IDF) và 0,694 (chỉ TF-IDF).
- **Thử 19 cách chấm / kết hợp** (`train/huong2_cosine/thu_thuat_toan.py`, kết quả ở `results/thu_thuat_toan.csv`), không train lại PhoBERT:
  - Cách chấm thử: centroid (trung bình vector mọi câu), trung bình top-3, cosine với tiêu đề, BM25 trên văn bản tách từ pyvi, RRF, ghép 3 đặc trưng.
  - Thêm LambdaMART (LightGBM lambdarank, 16 đặc trưng), học trên VAL hoặc VAL + USER DEV.
  - Kết quả:
    - Câu người dùng: không cách nào vượt "1 vector + TF-IDF" (nDCG@5 0,810). Centroid + TF-IDF đạt 0,771; BM25 thay TF-IDF 0,766; RRF 0,766; LambdaMART 0,690–0,698.
    - LambdaMART chỉ tốt hơn trên câu mô tả nguồn ngoài (MRR 0,378 so với 0,357). Nó học thiên về độ phổ biến (số câu của điểm), không hợp với câu người dùng vì kiểu câu khác.
  - Kết luận: điểm nghẽn nằm ở **mô hình nhúng và kiểu dữ liệu train** (câu mô tả đã che tên, khác câu người dùng), không nằm ở cách kết hợp điểm.
- **Thử mô hình lớn ở chế độ zero-shot** (`train/huong2_cosine/thu_mo_hinh_lon.py`, kết quả ở `results/thu_mo_hinh_lon.csv`). Người dùng đồng ý tải 2 mô hình, mỗi mô hình 2,2 GB, vào `hf_cache`.
  - **B. `AITeamVN/Vietnamese_Embedding`** (gốc bge-m3, 568 triệu tham số):
    - Dùng riêng kém PhoBERT đã train: nDCG@5 0,435 khi mã hóa cả tài liệu, 0,536 khi lấy max theo câu.
    - Ghép VE + PhoBERT + TF-IDF đạt 0,817, tức +0,007 so với hiện tại, nằm trong mức nhiễu. Muốn hơn cần tinh chỉnh; notebook `colab/train_cosine_colab.ipynb` nay nhận `BASE` khác PhoBERT, tự bỏ tách từ và bật gradient checkpointing.
  - **A. Reranker `BAAI/bge-reranker-v2-m3`**, xếp hạng lại top 20 của PhoBERT + TF-IDF, trọng số trộn chọn trên dev/val:

    | | Trước | Sau |
    |---|---|---|
    | nDCG@5, 80 câu người dùng test | 0,810 | **0,833** |
    | P@1 | 0,713 | 0,738 |
    | MRR | 0,811 | 0,845 |
    | MRR câu tour | 0,678 | 0,691 |
    | MRR câu nguồn ngoài | 0,357 | 0,371 |

    - Chấm theo câu (lấy max) đạt 0,822; dùng riêng reranker, không trộn điểm cũ, đạt 0,788.
    - Hạn chế: chậm. Trên RTX 3050 mất khoảng 4 giây cho mỗi câu người dùng (20 tài liệu × 512 token). Đưa vào app cần giảm top K hoặc độ dài tài liệu.
    - Notebook tinh chỉnh reranker: `colab/train_reranker_colab.ipynb`, train listwise với 1 tài liệu đúng (bỏ chính câu hỏi khỏi tài liệu) và 7 âm khó cùng vùng. Cần GPU T4 trên Colab.
- **Tinh chỉnh reranker trên máy** (21/10/2026): chỉ train 6 lớp trên cùng (76,6 / 567,8 triệu tham số), nạp fp16 cho vừa GPU 4 GB.
  - Đỉnh ở epoch 1 (val MRR 0,428 trên 400 câu), sau đó giảm (0,422, 0,416) nên dừng sớm.
  - Kết quả trên test:

    | | Câu người dùng nDCG@5 | MRR câu tour | MRR câu nguồn ngoài |
    |---|---|---|---|
    | Không rerank | 0,810 | 0,678 | 0,357 |
    | Reranker gốc | **0,838** | 0,691 | **0,371** |
    | Reranker đã tinh chỉnh | 0,823 | **0,712** | 0,359 |

  - Tinh chỉnh trên câu mô tả đã che tên làm reranker lệch theo kiểu câu mô tả: câu tour tốt hơn, câu người dùng kém đi. **Với câu người dùng nên dùng reranker gốc.**
- **PhoBERT train 10 epoch** (dừng sớm sau 3 epoch không cải thiện), lưu ở `colab/mo_hinh_cosine_10ep`:
  - val MRR tăng gần như đều đến epoch 10: 0,348 → 0,390, so với 0,376 khi train 6 epoch. Loss giảm từ 3,32 xuống 0,58.
  - Kết quả test (1 vector + TF-IDF), bản 10 epoch so với bản 6 epoch:
    - câu tour: 0,698 so với 0,680;
    - câu nguồn ngoài: 0,361 so với 0,360;
    - câu người dùng: nDCG@5 0,790 so với 0,804, P@1 0,725 so với 0,700, MRR 0,810 so với 0,805.
  - Kết luận: train lâu hơn giúp câu mô tả (giống dữ liệu train), còn câu người dùng gần như không đổi. Chênh lệch nằm trong mức nhiễu của 80 câu.
- **Train các mô hình khác PhoBERT trên máy** (`colab/chay_mo_hinh_khac.sh`), cùng dữ liệu, cùng hàm mất mát, cùng cách đánh giá:
  - `intfloat/multilingual-e5-base`: đóng băng bảng từ vựng, train 85,6 / 278 triệu tham số, có tiền tố query/passage. Tốt nhất ở epoch 5, val MRR 0,373.
  - `AITeamVN/Vietnamese_Embedding`: nạp fp16, chỉ train 6 lớp trên cùng (75,6 / 568 triệu). Tốt nhất ở epoch 4, val MRR 0,363.
  - Bảng so sánh (mỗi mô hình lấy cách chấm tốt nhất có kèm TF-IDF):

    | Mô hình | nDCG@5 người dùng | MRR câu tour | MRR câu ngoài | val MRR |
    |---|---|---|---|---|
    | PhoBERT, 6 epoch | **0,804** | 0,694 | 0,360 | 0,376 |
    | PhoBERT, 10 epoch | 0,790 | **0,700** | 0,361 | **0,390** |
    | e5-base | 0,764 | 0,694 (riêng: 0,712) | 0,364 | 0,373 |
    | Vietnamese_Embedding (6 lớp) | 0,759 | 0,690 | **0,371** | 0,363 |

  - Kết luận: PhoBERT vẫn tốt nhất cho câu người dùng tiếng Việt, nhờ tiền huấn luyện riêng cho tiếng Việt và tách từ. Hai mô hình đa ngôn ngữ chỉ nhỉnh hơn ở câu mô tả nguồn ngoài.
  - Hạn chế: Vietnamese_Embedding chỉ được train 6/24 lớp vì GPU 4 GB, nên chưa phải so sánh hoàn toàn công bằng. Train toàn bộ cần Colab.
  - Trên GPU 4 GB, khi chỉ train vài lớp, lúc mã hóa câu phải bật autocast fp16, nếu không sẽ lỗi lệch kiểu số Half/Float. Lỗi này đã sửa trong notebook.
- **Giới hạn trên của câu nguồn ngoài:** nhiều câu không có thông tin riêng của điểm, ví dụ "được xây dựng năm 1845", "kiến trúc kết hợp Việt – Hoa". Câu như vậy đến người đọc cũng không đoán được điểm, nên MRR khoảng 0,36–0,38 phần nào là giới hạn của dữ liệu.

## 18. Hướng 1 – Gợi ý điểm tiếp theo theo hành vi, 3 vùng (22/10/2026)
- **Script:** `train/huong1_hanh_vi/train_hanh_vi_ba_vung.py`. Kết quả ở `results/hanh_vi_ba_vung.csv` và `_tom_tat.csv`; mô hình seed 0 ở `models/lgbm_hanh_vi_ba_vung.txt`.
- **Dữ liệu:** 662 chuyến có ≥ 2 điểm trên 156 điểm.
  - YFCC: 187 chuyến của 193 người thật, năm 2004–2014.
  - Tour: 475 ngày tour của 96 nhóm tour; giờ ghé là giả lập theo thứ tự.
  - Chuỗi review TripAdvisor chỉ có khách sạn trên toàn quốc, nên không dùng được cho điểm tham quan.
- **Bài toán:** biết các điểm đã ghé trong chuyến và các chuyến trước của cùng người, xếp hạng các điểm cùng vùng chưa ghé; điểm đúng là điểm ghé tiếp theo.
  - Chia 70/10/20 theo người, chạy 5 seed.
  - Thống kê (xác suất chuyển, cùng chuyến, giờ, độ phổ biến) chỉ tính trên tập train. Với chính các mẫu train, thống kê tính out-of-fold (5 phần chia theo người).
  - Khi nhiều điểm bằng điểm nhau, dùng hạng kỳ vọng (giữa nhóm hòa) để không thổi phồng các mốc đơn giản.
- **TripAdvisor** (`xu_ly/tao_hanh_vi_tripadvisor.py` → `du_lieu_train/ba_vung/ba_vung-tripadvisor-nhac.csv`):
  - Chuỗi review chỉ có khách sạn, nên mỗi review khách sạn được coi là một chuyến của người thật, có ngày ở thật. Điểm tham quan được dò từ những gì người viết nhắc tới trong nội dung review (cùng bộ tên với hướng 2).
  - Bỏ tên trần "Lăng Cô": review của resort Lăng Cô bị đếm nhầm thành "Vịnh Lăng Cô" vì chữ "lăng" bị hiểu là từ chỉ loại.
  - Kết quả rất thưa: chỉ 101/8.359 review (98 người) nhắc tới 25 điểm, và chỉ 10 review nhắc ≥ 2 điểm. Review không kể theo thứ tự, nên chỉ dùng làm thống kê ngoài (độ phổ biến, cùng được nhắc, mùa), không dùng làm hành trình train/test.
- **Đặc trưng (19):**
  - Độ phổ biến; xác suất và số lần chuyển từ điểm vừa ghé; cùng chuyến.
  - Độ khớp khung giờ; **độ khớp mùa** (quý, tính từ YFCC và ngày ở thật trên TripAdvisor; tour không có vì ngày giả lập).
  - Thời gian ở lại (YFCC); **thời gian tham quan ước lượng** (có cho mọi điểm).
  - Khoảng cách (km và hạng); tỉ lệ loại điểm trong lịch sử; cùng loại với điểm vừa ghé; đã ghé ở chuyến trước.
  - Cosine PhoBERT hướng 2 (trung bình và max); **TripAdvisor: độ phổ biến và mức cùng được nhắc**.
  - Nguồn dữ liệu; vị trí trong chuyến.
- **Kết quả (NDCG@10, trung bình ± độ lệch qua 5 seed):**

  | Cách | Tất cả | YFCC (hành vi thật) | Tour |
  |---|---|---|---|
  | Mốc: phổ biến | 0,300 ± 0,024 | 0,321 ± 0,074 | 0,300 ± 0,044 |
  | Mốc: gần nhất | 0,333 ± 0,021 | 0,401 ± 0,045 | 0,298 ± 0,008 |
  | Mốc: cosine nội dung (hướng 2) | 0,335 ± 0,042 | 0,200 ± 0,027 | 0,395 ± 0,039 |
  | Mốc: Markov (chuyển tiếp) | 0,513 ± 0,029 | 0,407 ± 0,037 | 0,567 ± 0,040 |
  | LightGBM, không dùng lịch sử chuyến trước | 0,568 ± 0,037 | 0,450 ± 0,047 | 0,623 ± 0,025 |
  | LightGBM, không cosine | 0,588 ± 0,030 | 0,452 ± 0,049 | 0,652 ± 0,016 |
  | LightGBM, đầy đủ (hành vi + TripAdvisor + cosine) | 0,586 ± 0,040 | 0,454 ± 0,040 | 0,647 ± 0,032 |
  | **LightGBM, không TripAdvisor** | **0,598 ± 0,047** | **0,463 ± 0,054** | **0,658 ± 0,036** |

  - Hit@10 của LightGBM khoảng 0,86 (tất cả), 0,77 (YFCC), 0,90 (tour).
- **Nhận xét:**
  - Mọi cấu hình LightGBM (0,57–0,60) vượt rõ mọi mốc. Với hành vi thật YFCC, LightGBM đạt khoảng 0,45–0,46 so với 0,41 của Markov và 0,32 của độ phổ biến.
  - Các cấu hình LightGBM chênh nhau tối đa 0,03, nằm trong độ lệch giữa các seed (± 0,04–0,05). Không nên kết luận đặc trưng nhỏ nào (TripAdvisor, cosine, mùa) là "có giúp".
  - Đặc trưng quan trọng nhất (gain): cùng chuyến 47%, chuyển tiếp 13%, đã ghé ở chuyến trước 9%, khoảng cách 9%, độ phổ biến 7%, cosine 5%, mùa 3%, giờ 2%. TripAdvisor chỉ khoảng 1%, vì quá ít dữ liệu.
- **Hạn chế:**
  - Lịch sử chuyến trước giúp tour tăng khoảng 0,03–0,04, một phần do "nhóm tour" gồm các đoàn khác nhau đi cùng tuyến, nên chuyến trước gần như là bản sao lịch trình.
  - Tập test nhỏ: khoảng 113 mẫu YFCC mỗi seed. Dữ liệu YFCC cũ (2004–2014). 44/156 điểm không có lượt ghé nào, chỉ có thể gợi ý nhờ cosine hoặc độ phổ biến.
  - Thời gian ở lại thật chỉ có ở YFCC; nhiều điểm chỉ có 1 ảnh nên bằng 0. Mùa không có cho tour. TripAdvisor gần như không đóng góp.

## 19. Ghi hành vi trong ứng dụng và thử nghiệm với người dùng (22/10/2026)
- **Ghi nhật ký** (`ung_dung/ghi_hanh_vi.py`, lưu vào SQLite `ung_dung/du_lieu_app/hanh_vi.db`):
  - Chỉ ghi khi người dùng tick ô đồng ý ở đầu trang; mỗi phiên chỉ có một mã ngẫu nhiên, không thu thông tin cá nhân.
  - Sự kiện ghi lại: nhập câu, gợi ý hiển thị (kèm thứ hạng), tạo lịch, lịch trình hiển thị, 👍 Thích, 🔁 Đổi điểm khác, ❌ Không thích, ✅ chốt lịch trình, chấm sao, và phiếu khảo sát trong app (10 câu SUS, 4 câu thang 1–5, câu mong muốn tự viết).
  - Hai nút Đổi và Không thích thêm điểm vào danh sách `tranh` rồi lập lại lịch trình, nên vừa là tính năng vừa là nhãn âm.
  - Bản gốc `app_vn.py` trước khi sửa lưu trong `_thung_rac/app_vn_truoc_ghi_hanh_vi.py`.
- **Chuyển nhật ký thành dữ liệu** (`train/huong1_hanh_vi/tao_du_lieu_tu_app.py`):
  - Lịch trình đã chốt → hành trình nguồn "app", cùng định dạng YFCC.
  - Phản hồi: +1 Thích hoặc nằm trong lịch đã chốt; −0,5 Đổi; −1 Không thích; 0 được gợi ý mà không chọn.
  - Câu mong muốn → `cau_nguoi_dung_that.csv`, để gán nhãn cho hướng 2.
  - Thống kê, gồm điểm SUS → `thong_ke_app.json`.
  - `train_hanh_vi_ba_vung.py` tự ghép dữ liệu app (chia theo người), thêm đặc trưng `app_thich`, `app_bo` tính chỉ từ người dùng tập train, và báo cáo nhóm "app". Khi chưa có dữ liệu app, kết quả giữ nguyên như mục 18.
- **Kiểm thử bằng Streamlit AppTest**, ghi vào file `.db` tạm, không lẫn dữ liệu thật:
  - Luồng đồng ý → tạo lịch → Không thích một điểm: lịch trình được lập lại và không còn điểm đó.
  - Luồng chốt → khảo sát: điểm SUS tính đúng (75 với các câu trả lời mẫu).
  - Ô chấm sao (`st.feedback`) chưa kiểm thử tự động được.
- **Kế hoạch thử nghiệm:** `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`, gồm kịch bản 20 phút, thông báo đồng ý, phiếu khảo sát dự phòng, các chỉ số báo cáo và hạn chế.
- **Chưa có dữ liệu thật:** cần tổ chức thử nghiệm với 15–30 người.

## 20. Đưa mô hình mới vào ứng dụng (22/10/2026)
- **Mô hình nhúng:** `models/nhung_phobert_ba_vung_v2`, tức PhoBERT bkai tinh chỉnh 6 epoch trên `du_lieu_train_cosine.csv`; nDCG@5 trên 80 câu người dùng test là 0,804.
  - Thay mô hình C+KS cũ (0,772); file vector cũ lưu trong `_thung_rac/vector_dia_diem_C_KS.npz`.
  - Không dùng bản 10 epoch vì trên câu người dùng nó không tốt hơn (0,790).
- **Xếp hạng lại:** `BAAI/bge-reranker-v2-m3` bản gốc, fp16, chạy trong `ung_dung/nhung_cau_server.py` (yêu cầu `{"rerank": ...}`).
  - App lấy top K = 15 theo PhoBERT + TF-IDF (a = 0,7), rồi trộn điểm b·z(reranker) + (1−b)·z(điểm cũ) với b = 0,8, chỉ đổi chỗ các giá trị điểm trong top K để giữ thang 0–1 cho bộ lập lịch.
  - K và b chọn trên 41 câu dev (K = 5 / 10 / 15 / 20 cho dev 0,693 / 0,712 / **0,751** / 0,748). Kết quả test tương ứng: nDCG@5 0,839, P@1 0,750, so với 0,810 / 0,713 khi không xếp hạng lại.
  - Thời gian xếp hạng lại 15 tài liệu trên RTX 3050: khoảng 0,4–0,7 giây (lần đầu khoảng 2 giây). Nếu máy chủ chưa nạp reranker, app tự dùng điểm cũ.
- `train/huong2_cosine/tao_vector_ung_dung.py` lưu thêm `reranker`, `rr_k`, `rr_b` vào `vector_dia_diem.npz`. Máy chủ và app đọc cấu hình từ đây.
- Đã kiểm thử bằng AppTest với 2 câu (Đà Nẵng, Huế): app dùng đúng `nhung_phobert_ba_vung_v2` cùng reranker, và lập được lịch trình.
- **Mô hình hành vi mới trong bộ lập lịch** (cùng ngày):
  - `train_hanh_vi_ba_vung.py` có hàm dùng chung `dac_trung(...)` cho cả train và app. Đã kiểm tra: ma trận đặc trưng giống hệt bản trước khi tách (138.773 × 19).
  - Thêm bước `luu_cho_app`: train trên toàn bộ dữ liệu, số cây bằng trung vị số cây tốt nhất qua 5 seed (124 cây). Kết quả lưu ở `models/lgbm_hanh_vi_app.txt` và `models/hanh_vi_app_thong_ke.npz`.
  - `train/huong1_hanh_vi/mo_hinh_hanh_vi.py` (lớp `MoHinhHanhVi`) chấm điểm ứng viên khi biết các điểm đã ghé, giờ và mùa.
  - `lap_lich_vn.py` dùng mô hình này cho đủ 156 điểm, không nạp mô hình tour cũ nữa, nên khởi động khoảng 7 giây thay vì khoảng 30 giây. Mô hình cũ chỉ còn làm dự phòng khi thiếu file.
    - Ngữ cảnh là 3 điểm vừa ghé. Đầu chuyến thì lấy điểm có lượt ghé gần khách sạn nhất.
    - Thêm trường `thang` (tháng đi) để tính mùa. Lý do gợi ý mới: "Mô hình hành vi…" và "Được N người / đoàn ghé".
  - Kết quả trên 5 seed sau khi vector đổi sang PhoBERT v2: NDCG@10 0,587–0,589, lệch nằm trong ± 0,04 so với mục 18.
- **Sửa lỗi từ dữ liệu tự thử:**
  - Câu có từ 2 người trở lên thì app hiện lựa chọn "Tổng cho cả nhóm / Mỗi người" cho số tiền, mặc định theo bộ hiểu câu. Đổi lựa chọn thì lịch trình được lập lại, và app ghi sự kiện `sua_ngan_sach`; đây là nhãn sửa sai thật cho bộ hiểu câu.
  - Kết quả hiểu câu được lưu trong phiên, nên vẫn hiện sau mỗi lần trang chạy lại.
  - Khi xuất dữ liệu, chấm sao chỉ lấy lần cuối cho mỗi lịch trình.
  - Kiểm thử bằng AppTest với câu "2 người, 6 triệu": lần đầu lập lịch với 12 triệu; đổi sang Tổng thì lập lại với 6 triệu, tổng chi 5,68 triệu.
- Nhật ký tự thử của tác giả đã chuyển vào `_thung_rac/du_lieu_app_thu/`. App sẵn sàng cho thử nghiệm với người thật.

## 21. Làm lịch trình sát thực tế hơn (22/10/2026)
- **Vấn đề phát hiện** khi so lịch của app với 614 ngày lịch trình tour thật:
  - Thiếu điểm "phải đi": Đà Nẵng 3 ngày không có Bà Nà; Huế không có lăng vua.
  - Tách điểm con ra khỏi điểm lớn: đi Đại Nội rồi hôm sau lại đi Thế Miếu; đi phố cổ Hội An rồi thêm 8 điểm lẻ trong phố cổ.
  - Nhiều điểm phụ (công viên, cầu) mỗi điểm 15–45 phút; 6 điểm/ngày, trong khi tour trung bình 3,36.
  - Không có hoạt động buổi tối: Cầu Rồng xếp lúc 13:18.
- **Nguyên nhân:**
  - OR-Tools tối đa hóa tổng điểm thưởng; điểm phụ vẫn có điểm sàn, nên nhiều điểm ngắn có lợi hơn một điểm lớn.
  - Bắt buộc chèn nghỉ trưa 11:00–14:00, nên điểm trọn ngày (Bà Nà 7 giờ) thành không khả thi.
  - Trần chi tiêu chia đều theo ngày, không đủ cho ngày đi Bà Nà.
  - Độ nổi tiếng không cộng lượt ghé của điểm con (Ngũ Hành Sơn chỉ 7 ngày tour, vì tour ghi "chùa Linh Ứng Non Nước"); ảnh YFCC chụp nhiều ở công viên trung tâm, là nơi đi qua chứ không phải nơi đến.
- **Sửa** (chế độ "thực tế" trong `lap_lich_vn.py`, bật/tắt bằng `dat_che_do`):
  - `ung_dung/dieu_chinh_dia_diem.csv` (62 dòng, có lý do): thời lượng ước lượng theo tour (Bà Nà, Cù Lao Chàm 420 phút; Đại Nội, phố cổ 180; lăng 75–90…); khung giờ học từ câu tour (Cầu Rồng 100%, sông Hàn 98%, sông Hương 100% là buổi tối; phố cổ 74% buổi tối); biển buổi chiều; chợ đêm; 39 quan hệ điểm cha–con.
  - Điểm con không xếp riêng (trừ khi người dùng chọn bắt buộc); thẻ điểm cha ghi "Gồm: …". Điểm cha nhận điểm khớp câu cao nhất của các điểm con.
  - Điểm thưởng = (0,5 × mô hình hành vi + 0,5 × mức nổi tiếng) × hệ số. Mức nổi tiếng = 0,6 × log số ngày tour + 0,4 × log số người YFCC, có gộp điểm con. Điểm chưa ai ghé × 0,35; điểm chưa có trong tour × 0,5; hệ số thời lượng (phút/60)^0,5 chỉ khi thời lượng đáng tin.
  - Điểm trọn ngày (≥ 300 phút): giải thêm phương án ăn trưa trong khu + điểm buổi tối, giữ phương án có tổng thưởng cao hơn.
  - Trần chi tiêu một ngày ≤ 2 × mức trung bình còn lại; tổng chuyến vẫn không vượt ngân sách.
  - App mặc định 4 điểm/ngày (nhịp thong thả / vừa phải / dày đặc = 3 / 4 / 6).
- **Đánh giá** (`train/danh_gia_app/danh_gia_thuc_te.py` → `results/danh_gia_thuc_te.csv`; 24 yêu cầu = 8 tuyến/số ngày × 3 kiểu sở thích; so với tour thật):

  | Chỉ số | Cũ | Thực tế |
  |---|---|---|
  | Điểm/ngày (tour 3,36) | 6,0 | 4,0 |
  | % điểm "phải đi" (top 8 tour của vùng) | 74,5% | 87,3% |
  | % điểm chưa ai ghé | 4,5% | 0% |
  | Cặp cha–con trùng / lịch | 5,5 | 0 |
  | % điểm buổi tối xếp từ 17:00 | 3,9% | 85,6% |
  | Jaccard với ngày tour thật gần nhất | 0,487 | 0,577 |

  - Theo vùng: Huế 0,445 → 0,619; tuyến 2 vùng 0,464 → 0,564; Đà Nẵng – Hội An 0,545 → 0,544, độ phủ điểm "phải đi" 73% → 85%.
- **Hạn chế:**
  - Các trọng số (0,5; 0,6; 0,35; 0,5; mũ 0,5; trần × 2) được chọn bằng cách xem lịch mẫu và bộ đo này, chưa tách tập riêng để chọn, nên có nguy cơ khớp với chính bộ đo.
  - "Giống tour" không đồng nghĩa với "tốt cho mọi người"; cần đánh giá với người dùng thật (mục 19).
  - Thời lượng và khung giờ là ước lượng.
  - Tour Huế ít nhắc lăng Minh Mạng (1 ngày) và lăng Tự Đức (6 ngày), nên khi người dùng không nêu sở thích, app ít gợi ý hai lăng này.

## 22. Bảy bước sửa cho sát thực tế (22/10/2026)
1. **Sự kiện theo thứ trong tuần:** cầu Rồng phun lửa (T7–CN 21:00) và show Teh Dar (nghỉ T2, T6). Nếu chuyến còn ngày có sự kiện, lịch dời điểm sang ngày đó. *Hạn chế:* chuyến không có cuối tuần vẫn có thể xếp cầu Rồng vào ngày thường (thưởng × 0,5, có ghi chú).
2. **Mùa mưa bão (tháng 9–12):** biển, đảo × 0,25; núi, đèo × 0,6; bảo tàng × 1,3; có cảnh báo. *Hạn chế:* hệ số chọn tay, chưa dùng dữ liệu thời tiết thật.
3. **Số điểm mỗi ngày là giới hạn mềm** (thêm tối đa 2 điểm, có phạt), và khoảng trống ≥ 45 phút được ghi là "thời gian tự do".
4. **Phương tiện:** taxi; xe máy thuê khoảng 130 nghìn/xe/ngày + xăng 600 đ/km, 2 người/xe; xe riêng có tài xế tối thiểu khoảng 500 nghìn/ngày hoặc khoảng 9 nghìn/km (× 1,15 cho xe 7 chỗ). Tiền thuê xe được trừ vào trần chi mỗi ngày nên không vượt ngân sách. *Hạn chế:* giá lấy từ trang cho thuê (10/2026), tốc độ di chuyển là ước lượng.
5. **Khách sạn theo khu Đà Nẵng / Hội An:**
   - Số đêm ở mỗi khu tỷ lệ với điểm thưởng của các điểm có khả năng được đi nhất ở khu đó (gồm mô hình hành vi, độ nổi tiếng, sở thích, câu nhập).
   - Điểm ở khu kia: thưởng × 0,2.
   - Ngày chuyển khu: điểm ở khu cũ phải xong trước 17:00.
   - Ví dụ chuyến 3 ngày: ngày chuyển khu đi 42 km thay vì 100 km.
   - *Hạn chế:*
     - Không có dữ liệu khách sạn có giá ở Hội An, nên giá phòng dùng mức chung của vùng.
     - Tọa độ "khu Hội An" lấy theo tọa độ Phố cổ Hội An trong dữ liệu.
     - Chuyến 1 đêm vẫn có thể chạy qua lại giữa hai khu.
6. **Ngày đến / ngày về:**
   - Có 4 điểm: sân bay Đà Nẵng, ga Đà Nẵng, sân bay Phú Bài, ga Huế.
   - Ra khỏi sân bay mất 30 phút (ga 10 phút); có mặt trước giờ bay 90 phút (trước giờ tàu 30 phút).
   - Đến muộn hoặc về sớm thì đêm đầu / đêm cuối ở khu gần sân bay, ga.
   - Bỏ các bữa ăn đã qua khi đến muộn, và các bữa sau giờ ra sân bay.
   - *Hạn chế:* tiền ăn cố định vẫn tính đủ mọi ngày (thiên về an toàn cho ngân sách); chưa tính chi phí gửi hành lý.
7. **Đối chiếu giá vé và giờ mở cửa** (`ung_dung/xac_minh_gia_gio.csv`, 22 điểm, tra cứu 22/10/2026, mỗi dòng có nguồn):
   - **Giá đã sửa:**
     - Ngũ Hành Sơn 0 → 70.000 đ (vé + thang máy).
     - Mỹ Sơn 50.000 → 150.000 đ.
     - Bà Nà 950.000 → 1.000.000 đ.
     - Lăng Gia Long 50.000 → 150.000 đ.
     - Bảo tàng Chăm 30.000 → 60.000 đ.
     - Núi Thần Tài 0 → 430.000 đ.
     - Teh Dar 200.000 → 700.000 đ.
     - Ký ức Hội An 200.000 → 480.000 đ (nghỉ thứ Ba).
     - Cù Lao Chàm 350.000 → 400.000 đ.
   - **Giá tính theo thuyền:** thuyền rồng sông Hương 700.000 đ/thuyền; thuyền thúng rừng dừa 200.000 đ/thúng 2 người.
   - Khi các nguồn lệch nhau, lấy giá cao và khung giờ hẹp, để ngân sách không bị thiếu.
   - *Hạn chế:*
     - Phần lớn nguồn là trang du lịch hoặc trang bán vé, không phải bảng giá chính thức; vài nguồn từ 2023–2024.
     - Các điểm còn lại vẫn là ước lượng theo loại.
     - VinWonders Nam Hội An bị tạm loại khỏi lịch: tọa độ trong dữ liệu (16.018, 108.212) sai, và chưa có tọa độ đáng tin.
     - Helio Center tạm đóng cải tạo từ 9/2025; chưa rõ đã mở lại chưa.
- **Đo lại sau 7 bước** (danh_gia_thuc_te.py, 24 yêu cầu; cột "cũ" cũng thay đổi vì giá vé mới áp dụng cho cả hai chế độ):

  | Chỉ số | Trước 7 bước | Sau 7 bước |
  |---|---|---|
  | Số điểm mỗi ngày (tour thật 3,36) | 4,0 | 3,98 |
  | Giống tour (Jaccard) | 0,577 | 0,586 |
  | Phủ điểm "phải đi" | 87,3% | 82,8% |
  | Điểm buổi tối xếp sau 17:00 | 85,6% | 84,0% |

  - (Xem mục 23 cho đợt sửa tiếp theo.)
  - Riêng Đà Nẵng – Hội An, độ phủ điểm phải đi giảm từ 85% xuống 72%. Nguyên nhân: ngày ở Hội An giảm thưởng các điểm Đà Nẵng (Sông Hàn, cầu quay), và giá Bà Nà, Ngũ Hành Sơn tăng. Đây là đánh đổi có chủ ý giữa "ít chạy qua lại" và "đi đủ điểm nổi tiếng". Bộ đo hiện chưa có chỉ số quãng đường mỗi ngày, nên chưa phản ánh phần lợi này.

## 23. Đợt sửa thứ hai: hành lý, nắng trưa, khoảng trống, giá theo đối tượng, đường đèo (22/10/2026)
- **Gửi hành lý:** ngày đến (đi taxi hoặc xe máy) và ngày đổi khu đều ghé khách sạn mới gửi đồ trước (taxi + 20 phút), rồi mới đi chơi quanh khu mới. Xe riêng thì hành lý để trên xe nên không cần ghé.
- **Khu khác sau 17:00:** điểm ở khu kia không được xếp sau 17:00, để không phải chạy 30 km về ban đêm.
- **Bữa ăn đã qua:** bỏ bữa đã qua nếu ngày bắt đầu muộn hơn giờ muộn nhất của bữa đó (ngày đến, ngày chuyển vùng).
- **Tránh nắng trưa (tháng 4–8):** Mỹ Sơn và các lăng Khải Định, Tự Đức, Minh Mạng, Gia Long không bị xếp chạm khung 11:00–14:00. Danh sách điểm này do người làm chọn.
- **Gợi ý lấp khoảng trống ≥ 2 giờ:**
  - Gợi ý tối đa 2 điểm chưa có trong cả chuyến, cách ≤ 6 km, mở cửa và đủ thời gian, vừa tiền còn lại của ngày.
  - Buổi trưa ưu tiên điểm trong nhà.
  - Đây chỉ là gợi ý, chưa tính vào chi phí.
- **Giá vé theo đối tượng:**
  - Phố cổ: 80.000 đ khách Việt / 120.000 đ khách quốc tế.
  - Mỹ Sơn: 100.000 đ / 160.000 đ.
  - Chưa có giá trẻ em và người cao tuổi.
- **Xe riêng Đà Nẵng ↔ Huế:** đi đường đèo, ghé đèo Hải Vân và vịnh Lăng Cô. Hai điểm này không xếp vào ngày khác. Giá tính theo km như xe riêng, tốc độ khoảng 40 km/h. Nếu đi taxi hoặc xe máy thì vẫn đi limousine như cũ.
- **Bộ đo thêm 3 chỉ số:** km giữa các điểm, km mỗi ngày (gồm chặng khách sạn), và tỷ lệ điểm ngoài trời bị xếp vào nắng trưa.

  | Chỉ số (chế độ thực tế) | Sau 7 bước | Sau đợt 2 |
  |---|---|---|
  | Giống tour (Jaccard) | 0,586 | 0,567 |
  | Phủ điểm "phải đi" | 82,8% | 83,0% |
  | Km giữa các điểm / ngày (tour thật: Đà Nẵng – Hội An 30,1; Huế 43,4) | – | 25,5 |
  | Km mỗi ngày gồm chặng khách sạn | – | 41,3 (Đà Nẵng – Hội An 57,4) |
  | Điểm ngoài trời chạm 11:00–14:00 (tháng 6) | – | 0% |

  - Giống tour giảm nhẹ ở Đà Nẵng – Hội An (0,552 → 0,514). Nguyên nhân: tour thật vẫn hay kết hợp Hội An ban ngày với Đà Nẵng buổi tối (tour thường có xe đưa đón), nên luật "khu khác không quá 17:00" làm lịch khác tour hơn.
  - Km/ngày ở Đà Nẵng – Hội An vẫn cao (57 km), do Bà Nà, Hải Vân, Mỹ Sơn ở xa.
  - Chưa đo lại km cho phiên bản trước đợt 2, vì chỉ số này mới được thêm.

## 24. Đợt sửa thứ ba: trẻ em, tiền ăn theo bữa, điểm xa, điểm bắt buộc theo khu (22/10/2026)
- **Trẻ em:**
  - Thêm 2 ô nhập: số trẻ 6–11 tuổi và số trẻ dưới 6 tuổi (tính trong số người). Trẻ dưới 6 tuổi ngủ chung phòng.
  - Chỉ những nơi có nguồn giá trẻ em mới được giảm: Đại Nội, Bà Nà, phố cổ Hội An, Ngũ Hành Sơn, Bảo tàng Chăm, Bảo tàng Cổ vật, Bảo tàng Mỹ thuật Đà Nẵng, show Ký ức Hội An, lăng Thiệu Trị. Nơi chưa có nguồn tính như người lớn (an toàn cho ngân sách).
  - Show Teh Dar không nhận trẻ dưới 5 tuổi nên bị loại khi có trẻ nhỏ.
  - *Hạn chế:* chưa có giá cho người cao tuổi (Huế mở rộng miễn giảm từ 2026 nhưng chưa rõ mức), tiền ăn của trẻ vẫn tính như người lớn.
- **Tiền ăn theo bữa thực tế:**
  - Trước khi lập lịch vẫn giữ tiền ăn đủ mọi ngày để kiểm tra ngân sách.
  - Sau khi lập lịch, trả lại tiền các bữa không ăn (đến sau giờ ăn, hoặc đã ra sân bay).
  - Ví dụ gia đình 4 người: trừ bữa sáng ngày đến và bữa tối ngày về, tổng 910.000 đ.
- **Taxi ở điểm xa** (cách khu ở gần nhất > 15 km, như Mỹ Sơn, Bà Nà, Hải Vân):
  - Chặng rời điểm đó tính như gọi xe từ trung tâm ra đón (cước GrabCar theo km), có ghi chú "nên hẹn tài xế trước".
  - *Hạn chế:* đây là giả định, vì không tìm được nguồn phí chờ taxi. Với Bà Nà (nhiều xe đón ở chân cáp treo) mức này có thể cao hơn thực tế.
- **Điểm bắt buộc theo khu:**
  - Điểm bắt buộc ở khu kia được để dành cho ngày ở đúng khu (ví dụ Mỹ Sơn để sang ngày ở Hội An).
  - Phương án "trọn ngày" (như Bà Nà) được chọn nếu nó giữ được điểm bắt buộc, kể cả khi tổng thưởng thấp hơn.
  - Trước đây Mỹ Sơn bị dồn vào ngày đầu (chạy 56 km) và Bà Nà bị bỏ.
- **Xe riêng:** không áp quy tắc "khu khác trước 17:00", vì có tài xế đưa về.
- **Ngày không lập được lịch** (thường do tiền còn lại không đủ cho chặng bắt buộc) giờ hiện lời giải thích, không làm app bị lỗi.
- **Đối chiếu thêm 4 điểm** (tổng 26 điểm):
  - Bảo tàng Mỹ thuật Đà Nẵng 40.000 đ (Nghị quyết 47/2026).
  - Bảo tàng Đà Nẵng 50.000 đ.
  - Lăng Thiệu Trị 50.000 đ (quy định từ 2020).
  - Chùa Thiên Mụ: miễn phí, 8:00–17:00.
- **Chưa làm được:** giá khách sạn khu Hội An. KAYAK chỉ công bố giá thấp nhất (3 sao từ khoảng 150–240 nghìn), không có giá trung bình, nên vẫn dùng mức chung của vùng.

## 25. Học "độ hợp nhau trong ngày" và sửa ngữ cảnh mô hình hành vi (22/10/2026)
- **Học từ dữ liệu** (`train/huong1_hanh_vi/hoc_cung_ngay.py` → `models/cung_ngay.npz`):
  - s(a, b) là NPMI dương của việc a và b xuất hiện cùng một ngày, học từ 614 ngày tour và 451 ngày YFCC. Điểm con được gộp vào điểm cha.
  - Co về giá trị tiên nghiệm theo lượng bằng chứng: s = (c_ab·npmi + 2·prior·e^(−E)) / (c_ab + 2), với E = c_a·c_b/N.
  - prior = 0,226 (trung vị NPMI của các cặp đi cùng ngày ≥ 2 lần). Cặp ít dữ liệu thì s gần prior; cặp đều phổ biến mà chưa từng đi cùng ngày thì s gần 0.
- **Dùng trong bộ giải OR-Tools:**
  - Mỗi chặng nối hai điểm i → j bị phạt W·(1 − s).
  - Mỗi điểm được ghé được bù W·min(1, thưởng/(0,3·thưởng lớn nhất)). Phần bù chỉ áp cho điểm ở đúng khu ở, để điểm ít giá trị không thành "lấp chỗ".
- **Sửa lỗi lệch phân phối của mô hình hành vi:**
  - Mô hình LightGBM được huấn luyện để dự đoán điểm tiếp theo trong cùng một ngày (`tien` = điểm đã đi trong ngày, `truoc` = điểm của các ngày trước).
  - Bộ lập lịch trước đây đưa điểm của ngày hôm trước vào `tien`, nên gợi ý các điểm "đi dạo gần đó" (ví dụ ngày 2 ở Huế toàn công viên).
  - Nay đầu mỗi ngày `tien` là điểm gần khách sạn nhất, còn điểm các ngày trước được đưa vào đúng `truoc`.
- **Thêm Đại Nội vào danh sách tránh nắng trưa.** Bà Nà không còn tính "xe ra đón" vì Grab có tuyến riêng Đà Nẵng ⇔ Bà Nà.
- **Chọn tham số không rò rỉ:**
  - Chia 96 tour thành A (70%) và B (30%; 29 tour, 301 ngày).
  - Ma trận dùng để chọn được học từ A cộng YFCC; chỉ đo trên ngày tour của B; điểm "phải đi" tính từ A.
  - Lưới thử W_hành_vi ∈ {0,5; 0,25} × W_cùng_ngày ∈ {0; 0,3}.

  | Trên tập B | 0,5 / 0 (cũ) | 0,5 / 0,3 | 0,25 / 0 | **0,25 / 0,3 (chọn)** |
  |---|---|---|---|---|
  | Giống tour | 0,543 | 0,559 | 0,543 | **0,614** |
  | Đà Nẵng – Hội An | 0,508 | 0,542 | 0,522 | **0,644** |
  | Phủ điểm phải đi | 75,2% | 76,9% | 75,7% | **77,4%** |
  | Km giữa các điểm / ngày (tour thật 30–43) | 26,5 | 27,3 | 32,0 | 28,3 |

- **Đo trên toàn bộ dữ liệu** (ma trận học từ tất cả, nên kết quả lạc quan hơn): giống tour 0,567 → 0,625 (Đà Nẵng – Hội An 0,514 → 0,659). Phủ điểm phải đi lại giảm 83,0% → 78,3%, khác với tập B (tăng 75,2% → 77,4%). Nên báo cáo số trên tập B.
- **Hạn chế:**
  - Mô hình hành vi (LightGBM) vẫn được huấn luyện trên tất cả các tour, nên tập B không hoàn toàn độc lập với phần thưởng nền.
  - Lưới chỉ có 4 điểm.
  - Huế ngày 2 vẫn có điểm lấp chỗ (trung tâm nghệ thuật Điềm Phùng Thị, công viên Thương Bạc) và kết thúc sớm. Lăng Khải Định và Minh Mạng ít được chọn, vì tour ít ghé lăng Minh Mạng và luật tránh nắng làm khung giờ hẹp.
  - Km/ngày tính cả chặng về khách sạn ở Đà Nẵng – Hội An tăng lên 60 km.

## 26. Sửa các điểm chưa ổn của mục 25 – đánh giá hoàn toàn không rò rỉ (22/10/2026)
- **Lỗi gốc đã sửa – chuẩn hóa điểm hành vi:**
  - `chuan(x) = x / max(x)` chỉ đúng khi x ≥ 0, nhưng LightGBM xếp hạng trả điểm thô có thể âm. Phép chia làm méo, thậm chí đổi dấu điểm hành vi, rồi `max(base, 0,05)` cắt phần lớn các điểm về sàn.
  - Nay dùng min–max. Lỗi có từ khi đưa mô hình hành vi mới vào app (mục 20), nên các kết quả chế độ thực tế trước đây bị ảnh hưởng.
- **Điểm hành vi đầu ngày:** lấy trung bình có trọng số các dự đoán khi xuất phát từ 10 điểm phổ biến nhất chưa đi, thay vì từ một điểm gần khách sạn (mô hình đoán "điểm kế tiếp", đặc trưng khoảng cách mạnh nên thiên về điểm gần đó).
- **Mức nổi tiếng** = số lớn hơn giữa nguồn tour và nguồn YFCC (trước là 0,6·tour + 0,4·YFCC). Lăng Khải Định có 44 ngày tour nhưng 0 ảnh YFCC nên trước đây bị kéo xuống.
- **Phạt theo km** W_km = 0,001 (thang thưởng 1e6) để sắp thứ tự đi, tránh zíc zắc.
- **Đánh giá không rò rỉ trên tập B** (29 tour, 301 ngày): ma trận cùng ngày, mô hình hành vi (`train/huong1_hanh_vi/train_hanh_vi_tap_A.py` → `models/lgbm_hanh_vi_tap_A.txt`, cùng 124 cây) và mức nổi tiếng đều chỉ học từ tập A cộng YFCC.

  | Cấu hình trên tập B | Giống tour | Phủ phải đi | Km giữa điểm/ngày (tour 30–43) |
  |---|---|---|---|
  | Không ma trận (W_cùng_ngày = 0) | 0,460 | 73,3% | 39,1 |
  | W_cùng_ngày = 0,3 | 0,520 | 79,9% | 34,2 |
  | + điểm chưa có tour × 0,25 (thay 0,5) | 0,560 | 80,4% | 33,5 |
  | + phạt km 0,005 | 0,560 | 75,0% | 22,9 |
  | + phạt km 0,01 | 0,570 | 75,5% | 19,9 |
  | **+ phạt km 0,001 (chọn)** | **0,561** | **81,4%** | 33,2 |

  - W_hành_vi gần như không ảnh hưởng (0,1 / 0,25 / 0,5 cho 0,518 / 0,521 / 0,520); chọn 0,5 vì ít km nhất.
  - Phạt km mạnh làm hụt điểm "phải đi", và quãng đường tour thật cũng khoảng 30–43 km, nên chỉ dùng mức rất nhỏ để sắp thứ tự.
  - Đo trên toàn bộ dữ liệu (ứng dụng học từ tất cả, nên lạc quan): giống tour 0,692 (chế độ cũ 0,490), phủ điểm phải đi 84,5%, Huế 0,786, Đà Nẵng – Hội An 0,643; km giữa các điểm 29,6 km/ngày.
  - Con số 0,614 ở mục 25 là **lạc quan do rò rỉ** (mô hình hành vi và mức nổi tiếng học cả tập B). Số đáng tin là 0,561.
- **Lịch mẫu:**
  - Đà Nẵng – Hội An 4 ngày: Bà Nà + cầu sông Hàn buổi tối / Ngũ Hành Sơn → Sơn Trà → Mỹ Khê → chợ Hàn / Thu Bồn → rừng dừa → phố cổ / Cù Lao Chàm.
  - Huế: Khải Định → Thiên Mụ → Đại Nội → sông Hương; cụm lăng Minh Mạng → Tự Đức → Khải Định.
- **Còn hạn chế:**
  - Huế 3 ngày: ngày 3 đi đầm Lập An → vịnh Lăng Cô (khoảng 60 km) rồi quay lại biển Thuận An, tổng khoảng 165 km. Huế ngày 2 còn đi phá Tam Giang (bắc) trước rồi mới tới cụm lăng (nam).
  - Lưới chọn tham số nhỏ (6 + 6 + 1 cấu hình); chỉ đo bằng mức giống tour công ty.
  - Còn ngẫu nhiên nhẹ do OR-Tools chạy theo giới hạn thời gian (cùng cấu hình lệch khoảng 0,003).
  - Chưa có đánh giá của người dùng thật.

## 27. Sửa triệt để: trần km/ngày học từ tour, lưới lớn hơn, đối chiếu thêm giá (23/10/2026)
- **Bộ giải ổn định:** chạy lặp lại cùng yêu cầu cho cùng giá trị mục tiêu. Dừng theo số lời giải (`SO_LOI_GIAI`) chậm hơn 4–5 lần mà không tốt hơn, nên giữ dừng theo thời gian. Chênh lệch nhỏ trước đây là do chạy song song nhiều tiến trình.
- **Trần km/ngày học từ tour thật** (`hoc_cung_ngay.py` → `cung_ngay.npz`):
  - Trần = phân vị 90 của km giữa các điểm liên tiếp trong ngày tour một vùng (bỏ ngày chuyển vùng Đà Nẵng → Huế), × 1,3 đường vòng.
  - Đà Nẵng – Hội An 66 km, Huế 24 km (tập A: 72 / 24).
  - Bộ giải dùng một chiều "km_ngay" (chỉ chặng giữa các điểm, không tính chặng khách sạn), vượt trần bị phạt W_vượt mỗi km.
  - Trước đó Huế có ngày 82 km và 165 km (đầm Lập An → Lăng Cô → Thuận An); nay các ngày Huế 13–17 km, riêng ngày thứ 3 (điểm còn lại) 54 km.
- **Lưới trên tập B (không rò rỉ):**

  | W_cùng_ngày / W_vượt_km | Giống tour | Phủ phải đi | Km giữa điểm |
  |---|---|---|---|
  | 0,3 / 0 (mục 26) | 0,561 | 81,4% | 33,2 |
  | 0,2 / 0,01 | 0,555 | 79,3% | 24,6 |
  | 0,2 / 0,03 | 0,552 | 78,3% | 23,5 |
  | 0,3 / 0,01 | 0,568 | 79,3% | 23,8 |
  | 0,3 / 0,03 | 0,555 | 79,3% | 23,1 |
  | 0,45 / 0,01 | 0,585 | 78,5% | 21,7 |
  | 0,45 / 0,03 | 0,570 | 78,5% | 21,0 |
  | 0,6 / 0,01 | 0,583 | 76,0% | 20,4 |
  | **0,45 / 0,005 (chọn)** | **0,583** | **79,9%** | **23,3** |

  - So với mục 26: giống tour 0,561 → 0,583, km giữa các điểm 33 → 23 (tour thật: trung vị 12–18, trung bình 30–43), phủ điểm phải đi giảm nhẹ 81,4% → 79,9%.
  - So với trước khi dùng ma trận cùng ngày (mục 25 sau sửa lỗi): 0,460 / 73,3%.
- **Đo trên toàn bộ dữ liệu** (lạc quan): giống tour 0,711 (chế độ cũ 0,490); Huế 0,810, Đà Nẵng – Hội An 0,670; phủ điểm phải đi 85,1%; km giữa các điểm 24,9; điểm buổi tối đúng giờ 85,5%; không xếp điểm ngoài trời vào nắng trưa.
- **Đối chiếu thêm 3 điểm** (tổng 29):
  - Sông Thu Bồn: thuyền 150.000 đ/chuyến 15 phút cho 1–3 khách, theo quy định của Hội An (trước đây tính 0 đ).
  - Bán đảo Sơn Trà: miễn phí, mở 7:30–17:30 (tháng 10–2) hoặc 7:30–18:30 (tháng 3–9). Xe tay ga không được lên quá chùa Linh Ứng; app cảnh báo khi đi xe máy.
  - Đồi Vọng Cảnh: miễn phí.
  - Phá Tam Giang và đầm Chuồn chưa có bảng giá thuyền.
- **Còn hạn chế (không sửa được bằng code hoặc dữ liệu hiện có):**
  - "Hợp lý" vẫn chỉ đo bằng mức giống tour công ty; chưa có người dùng thật.
  - Thiếu giá khách sạn Hội An, giá cho người cao tuổi, giá thuyền phá Tam Giang; khoảng 100 điểm nhỏ vẫn dùng giá và giờ ước lượng theo loại.
  - Ngày cuối của chuyến dài ở một vùng (điểm còn lại) có thể vượt trần km (ví dụ Huế ngày 3: 54 km).

## 28. Thử app thật và sửa các điểm bất hợp lý (23/10/2026)
- **Cách thử:** 14 kịch bản lập lịch, mỗi kịch bản được soát tự động bằng một loạt luật kiểm tra (giờ chồng nhau, ngoài giờ mở cửa, trùng điểm, vượt ngân sách, quán đóng cửa hoặc xa, về khách sạn muộn, mùa bão, trẻ nhỏ, km/ngày). Thêm 3 câu tiếng Việt chạy qua giao diện thật (AppTest), có bấm nút Đổi.
- **Hiểu câu** (`hieu_cau_ml.py`, huấn luyện lại trên câu sinh):
  - "Mỗi người" hay "tổng": thay bộ phân loại cả câu bằng bộ phân loại học máy trên **cửa sổ từ quanh số tiền** cộng số người trong câu. Thêm mẫu "X triệu cho N người" (N ≥ 2) mang nghĩa tổng. Chỉ hiểu là "mỗi người" khi độ tin ≥ 0,75. Trước đây "tổng 6 triệu cho 4 người" thành 24 triệu, "2 người, 8 triệu" thành 16 triệu.
  - Cụm sở thích được tách theo "và", dấu phẩy… rồi phân loại từng phần. Thêm bộ phân loại con trong nhóm thiên nhiên (biển / núi / chung), để "không thích leo núi" không còn loại luôn biển. Các cụm thuộc phương tiện, sự kiện ("xe **máy**", "phun **lửa**") hoặc tên điểm cụ thể không bị tính là sở thích.
  - Kết quả trên bộ câu thử: đúng hoàn toàn 81% → 85% (47 câu) và 75% → 79% (24 câu độc lập); ngân sách 97,9% → 100% và 91,7% → 95,8%.
- **Đọc thêm từ câu** (`doc_cau_them.py`): tên điểm khớp theo tên và tên khác (482 tên, bỏ tên chung nhiều điểm) thành điểm bắt buộc, hoặc điểm tránh nếu có phủ định; nhận phương tiện (xe máy / xe riêng / taxi); nhận thứ tự vùng ("từ Đà Nẵng ra Huế" → tuyến Đà Nẵng – Hội An → Huế).
- **Ẩm thực** không còn đẩy lịch vào chợ mà chỉ ưu tiên quán ngon. **Nhịp thong thả** (người già, trẻ nhỏ): tối đa 3 điểm/ngày, không cộng điểm thêm, giảm ưu tiên lăng Khải Định và Ngũ Hành Sơn (nhiều bậc thang), có cảnh báo. **Cảnh báo mùa mưa** chỉ nhắc Hội An / Cù Lao Chàm khi tuyến có vùng đó.
- **Lịch trình:**
  - Phố cổ Hội An bắt đầu 16:00 (trước 15:00, rời đi 18:00 đúng lúc lên đèn). Thử 16:30 thì trùm hết khung ăn tối nên phố cổ bị bỏ khỏi mọi lịch; đã phát hiện và sửa.
  - Bãi biển tắm sáng sớm (từ 6:00) hoặc chiều, tránh 10:00–15:00 (trước chỉ xếp được 15:00–19:00).
  - Điểm **chưa từng có trong tour** mà thưởng < 55% điểm thứ 10 của vùng thì không xếp, chỉ gợi ý lấp khoảng trống. Trên tập B: không đổi giống tour / phủ (0,584 / 79,9% so với 0,583 / 79,9%). Áp cho mọi điểm thì phủ giảm còn 75,5%, nên không làm vậy.
  - Tối đa 1 chợ ban ngày mỗi ngày. Điểm con của điểm bị tránh cũng bị tránh (bỏ Bà Nà thì không xếp Cầu Vàng).
  - "Không xếp được điểm bắt buộc" chỉ báo khi cả chuyến không xếp; có cảnh báo khi điểm sự kiện người dùng muốn xem rơi vào ngày không có sự kiện.
  - Quán ăn chọn gần điểm sắp đến nếu gần hơn. Khi không có quán, app ghi "ăn tại khu tham quan hoặc dọc đường".
- **Dữ liệu:**
  - Helio Center tạm loại (chưa rõ đã mở lại sau cải tạo).
  - Núi Thần Tài: 90 → 240 phút (ước lượng: khu tắm khoáng thường đi nửa ngày).
  - Phố cổ: khi chọn mức khách sạn hoặc ăn tiết kiệm thì không tính vé (đi dạo không bắt buộc vé, theo vietnamtourism.com).
- **Còn hạn chế:**
  - Chưa có lựa chọn xe buýt giá rẻ Đà Nẵng ↔ Hội An (chưa có nguồn giá).
  - Phân bổ ngân sách theo ngày kiểu tham lam: ngày chi nhiều (Đại Nội + thuyền rồng 700k) làm ngày cuối thiếu tiền và ít điểm.
  - Hiểu câu vẫn sai một số sở thích (bộ thử: sở thích 83–87%).
  - Đọc tên điểm và phương tiện dùng từ điển tên (tên khác) và mẫu cụm từ, không phải mô hình học.

## 29. Rà soát học thuật: chia A / B / C, ablation, lập lịch cả chuyến, độ nhạy (23/10/2026)
- Chi tiết đầy đủ: **`results/danh_gia_hoc_thuat.md`**. Bảng số: `ablation_tap_C.md`, `so_sanh_ca_chuyen.md`, `do_nhay_tap_B.md`, `bang_tham_so.md`.
- Chia tour 3 phần cân theo số ngày (A 368 / B 123 / C 123); mọi thứ học từ dữ liệu được học lại theo phần; bộ đo 48 yêu cầu; khoảng tin cậy bootstrap ghép cặp.
- Chọn lại trên B: W_cùng_ngày 0,3 (trước 0,45, chọn trên tập B cũ bị rò rỉ và lệch), W_vượt_km 0,01.
- **Ablation trên C:**
  - Ma trận cùng ngày +0,028 giống tour (có ý nghĩa).
  - Lớp luật quyết định tính thực tế (điểm tối đúng giờ 87% so với 19%).
  - Trần km −7,6 km/ngày.
  - **Mô hình hành vi không có đóng góp đo được ở cấp lịch ngày**, nên đã chuyển sang gợi ý điểm thay thế khi bấm "Đổi" (đúng bài toán điểm kế tiếp mà nó được huấn luyện).
- **Lập lịch cả chuyến một lần** (`lap_ca_chuyen.py`): khi giải được thì ngang tham lam và ít km hơn, nhưng 20–25% yêu cầu ra lịch rỗng, nên giữ cách theo ngày.
- **Độ nhạy:** `PHAT_DIEM_THEM` và `MU_THOI_LUONG` nhạy; 3 tham số khác gần như không ảnh hưởng.
- **Kiểm thử hồi quy** 11/11; xóa hằng số thừa `W_TOUR`; sửa chú thích `PHAT_DIEM_THEM`.
- Các con số "giống tour" ở mục 25–27 (0,561 / 0,583 / 0,614) thuộc cách chia cũ, **thay bằng mục 29**.

## 30. Gợi ý theo hành vi người dùng trong app (23/10/2026)
- **Mã nguồn:**
  - `ung_dung/ca_nhan_hoa.py`: lớp `HoSo` (hồ sơ cá nhân) và `CongDong` (người dùng khác).
  - Tích hợp vào `app_vn.py`.
  - Bộ lập lịch nhận `YeuCauVN.ca_nhan`.
- **Hồ sơ cá nhân (học ngay trong phiên):**
  - Trọng số các thao tác: Thích +1, Không thích −1, Đổi −0,5, Thêm +1, Chốt +0,3 cho mỗi điểm trong lịch, chấm sao (sao − 3)/2 × 0,3.
  - Vector Rocchio trong không gian nhúng PhoBERT, sau khi trừ trung bình theo vùng, kết hợp với hậu nghiệm Beta(2, 2) theo nhóm điểm.
  - Hệ số thưởng = exp(γ·cos) · (2p)^δ, cắt trong [1/5; 5].
- **Hiển thị trong app:**
  - Khung "🎯 Gợi ý riêng cho bạn", mỗi gợi ý có lý do ("giống X bạn đã thích") và nút "➕ Thêm vào lịch".
  - Lịch mới ghi lý do "Hợp với lựa chọn của bạn trong app".
- **Lưu hồ sơ:** chỉ khi người dùng đồng ý; khóa là mã ngẫu nhiên trong đường dẫn `?u=`; chỉ lưu tên điểm và trọng số.
- **Phần cộng đồng** ("người chọn X cũng hay chọn Y") trộn vào ma trận cùng ngày, **chỉ bật khi có ≥ 20 phiên có đồng ý**. Hiện chưa có dữ liệu nên chưa bật.
- **Hai lỗi do phép thử hồi quy phát hiện:**
  - **Trừ trung bình toàn bộ:** thích 2 chùa Huế làm gần như mọi điểm Huế nhận hệ số 2,5–3, vì nhúng mã hóa vùng mạnh hơn loại điểm. Đã đổi sang trừ trung bình **theo vùng**.
  - **Lọc "điểm quá yếu"** (`so_tour` = 0) bỏ cả điểm hồ sơ cho là hợp gu. Nay được miễn khi hệ số cá nhân ≥ 1,3.
  - Sau khi sửa, đã chọn lại γ = 3, δ = 1, trần 5 trên DEV.
- **Đánh giá (`results/mo_phong_ca_nhan_hoa.md`):**
  - Cách đo: 20 người mô phỏng DEV để chọn tham số, 40 người TEST để báo cáo.
  - So với "chỉ tránh điểm bị chê":
    - Mức hợp gu TB +0,053*.
    - Tỷ lệ điểm hợp gu +0,107*.
    - Riêng điểm **mới** (chưa từng được đánh giá): +0,055, khoảng tin cậy chứa 0, **chưa đủ ý nghĩa thống kê**.
- **Hạn chế:**
  - **Người dùng mô phỏng**, không phải người thật. Khẩu vị ẩn chỉ dựng từ nhóm điểm và thẻ biển / núi, cộng nhiễu.
  - Hồ sơ chỉ học trong một vùng. Gu học ở Đà Nẵng có chuyển sang Huế hay không thì chưa được đo.
  - Trọng số các thao tác là tự đặt.
  - Phần cộng đồng chưa được kiểm chứng vì chưa có dữ liệu.
- **Kiểm thử hồi quy:** 12/12 đạt (thêm phép thử cá nhân hóa).
- **Sửa khung "Gợi ý riêng cho bạn" sau khi thử app:**
  - **Xếp hạng:** trước xếp chỉ theo hệ số hồ sơ, nên điểm ít ai đi (nhà thờ nhỏ, chợ đêm Hòa Khánh) lên đầu. Nay xếp theo **điểm thưởng của bộ lập lịch có hệ số cá nhân** (`ca_nhan_hoa.goi_y_rieng`).
  - **Lọc khả thi:** dùng cùng bộ lọc với bộ lập lịch (mùa bão, trẻ nhỏ, giờ mở cửa, nhóm hoặc thẻ bị tắt). Mỗi nhóm tối đa 2 điểm.
  - **Lý do gợi ý:**
    - "giống X" chỉ so với điểm **cùng nhóm**, với ngưỡng = phân vị 95 của độ tương đồng giữa các cặp khác nhóm (0,25). Trước đó ngưỡng đặt tay 0,2 cho ra "Cầu Rồng giống Mỹ Khê" và "Chợ Đêm Sơn Trà giống Bán đảo Sơn Trà".
    - Điểm không có lý do thì không được gợi ý.
  - **Hiển thị:** thêm thời lượng, khoảng cách và giá vé. Câu "App hiểu là bạn hay thích / ít thích…" thay cho các con số.
  - **Đo trên 40 người mô phỏng TEST** (`results/danh_gia_goi_y_rieng.md`), cách cũ so với cách mới:

    | Chỉ số | Cũ | Mới |
    |---|---|---|
    | Tỷ lệ hợp gu | 0,475 | 0,609 |
    | Tỷ lệ trái gu | 0,215 | 0,141 |
    | Tỷ lệ điểm từng có trong tour | 0,30 | 0,67 |
    | Số gợi ý trung bình | 5 | 1,9 |
    | Người không có gợi ý nào | 0% | 18% |

    Đánh đổi: ít gợi ý hơn nhưng đúng gu và đáng đi hơn.
- **Lỗi lớn đã sửa – thao tác làm xáo trộn cả lịch:**
  - Thêm 1 điểm làm đổi 8 điểm (mất cả phố cổ và Mỹ Sơn), vì app lập lại cả chuyến với hồ sơ mới.
  - Nay **thay đổi tối thiểu**: các điểm đang có được giữ làm bắt buộc. Thêm thì chỉ thay điểm cùng khu, kém hợp gu nhất và chưa được Thích. Không thích hoặc Đổi chỉ thay đúng điểm đó.
  - Đổi thử lần lượt 3 điểm do mô hình hành vi gợi ý và giữ điểm đầu tiên xếp được. Trước đây app báo "→ Cầu Rồng" dù Cầu Rồng không xếp được.
  - Toast báo đúng điểm nào vào, điểm nào ra.
  - Đã kiểm tra bằng AppTest: mỗi thao tác chỉ đổi 1 điểm.

## 31. Bổ sung dữ liệu thật: đường bộ, khí hậu, giá vé (23/10/2026)
- **Đường bộ thật (OSRM / OpenStreetMap):**
  - Script `thu_thap/osrm_ma_tran.py` → `ung_dung/du_lieu_osrm.npz`: ma trận km đường bộ giữa 206 tọa độ cố định (156 điểm, 2 khách sạn trung tâm, 4 sân bay / ga, 44 quán ăn). Nguồn là máy chủ OSRM công khai, hồ sơ ô tô, lấy ngày 23/10/2026.
  - Bộ lập lịch dùng hàm `km_duong` ở cả 7 chỗ trước đây tính "chim bay × 1,3".
  - 11 điểm bị gắn vào đường bộ cách hơn 1 km (Bà Nà đi cáp treo, Cù Lao Chàm là đảo, các đầm phá) dùng chim bay × **hệ số vòng trung vị theo khoảng cách, đo từ chính ma trận**: 1,46 (< 2 km), 1,38 (2–5 km), 1,30 (5–40 km), 1,21 (> 40 km).
  - **Sai số của cách cũ** (19.265 cặp < 60 km): trung vị 8,4%, P90 26,9%; 11,5% số cặp sai hơn 25%.
  - **Hạn chế:**
    - Tốc độ đi vẫn là mô hình ước lượng (22 / 35 km/h), vì OSRM cho tốc độ đường vắng (39–67 km/h) và không có dữ liệu kẹt xe.
    - Đường thủy (Cù Lao Chàm, thuyền sông Hương) chưa có.
- **Khí hậu thật (Open-Meteo / ERA5, dữ liệu ngày 2015–2024):**
  - Script `thu_thap/khi_hau_open_meteo.py` → `ung_dung/khi_hau_thang.csv` và `data_vn/khi_hau_ngay_*.csv`.
  - **Thay** tập tháng mùa mưa (9–12) và tháng nắng (4–8) đặt tay:
    - **Mức mưa** của tháng = tỷ lệ ngày mưa to ≥ 20 mm so với tháng mưa nhiều nhất của vùng. Hệ số mưa của điểm áp theo mức này: tháng 10 áp đủ, tháng 9 khoảng 1/3, tháng 1 khoảng 1/4 (trước: tháng 9 ngang tháng 10, tháng 1 bằng 0).
    - **Nắng nóng** = tỷ lệ ngày Tmax ≥ 35 °C (định nghĩa của Trung tâm Dự báo KTTV quốc gia) ≥ 10%. Kết quả: Đà Nẵng – Hội An tháng 5–8, Huế tháng 4–8 (trước: tháng 4 cả hai vùng).
  - Cảnh báo trong app ghi số liệu thật (lượng mưa trung bình, % ngày mưa to, % ngày nắng nóng).
  - **Hạn chế:**
    - ERA5 là lưới khoảng 10–25 km, Tmax thường thấp hơn trạm đo đô thị.
    - Ngưỡng 10% ngày nắng nóng và mức cảnh báo 0,5 là quy ước.
    - Đây là khí hậu trung bình, không phải dự báo cho ngày đi.
- **Giá vé đối chiếu thêm** (`xac_minh_gia_gio.csv`, nay 37 dòng, mỗi dòng có link nguồn):
  - Huế (bảng giá 2025):
    - Lăng Dục Đức 50.000 đ (thu từ 01/01/2025).
    - **Điện Hòn Chén 50.000 đ** (trước tính 0 đ).
    - Cầu ngói Thanh Toàn 20.000 đ.
    - Bảo tàng Lịch sử 30.000 đ.
    - Bảo tàng Hồ Chí Minh miễn phí.
    - **Trẻ em ở lăng Tự Đức / Minh Mạng / Khải Định 30.000 đ** (trước tính giá người lớn).
  - Đà Nẵng:
    - **Bảo tàng tranh 3D 200.000 đ** (trước 30.000 đ).
    - Nhà trưng bày Hoàng Sa và Bảo tàng Phật học miễn phí.
  - Các nhà cổ, hội quán, bảo tàng trong phố cổ Hội An là điểm con của "Phố cổ", **không tính vé riêng** (vé phố cổ 80.000 / 120.000 đ dùng cho 3 / 5 điểm).
  - **Còn ước lượng:** khoảng 25 điểm thu vé ít khi được xếp (Xuân Thiều, Hải đăng Cửa Đại, các điểm nhỏ ở Huế). Nguồn chủ yếu là trang du lịch thương mại, giá có thể đã đổi.
- **Đánh giá lại trên tập C** (48 yêu cầu, tháng 6 và 10; `results/danh_gia_C_osrm_khi_hau.csv`), so với dòng "Đầy đủ" của ablation:

  | Chỉ số | Trước | Sau |
  |---|---|---|
  | Giống tour | 0,428 | 0,429 |
  | Phủ điểm phải đi | 0,858 | 0,845 |
  | Điểm tối đúng giờ | 0,872 | 0,873 |
  | Điểm / ngày | 3,88 | 3,86 |
  | Km giữa điểm / ngày | 25,6 | 24,1 |
  | Chi / ngân sách | 0,644 | 0,651 |

  Các chỉ số gần như không đổi, nghĩa là dữ liệu thật làm khoảng cách, chi phí và cảnh báo **đúng hơn** mà không làm lịch kém đi.
- **App:** khung "📚 Nguồn dữ liệu của lịch trình này" ghi số điểm đã đối chiếu giá, nguồn quãng đường và số liệu thời tiết của tháng đi.
- **Kiểm thử hồi quy:** 12/12 đạt.

## 32. Giảm hạn chế: ngân sách theo ngày, điểm con theo giờ mở cửa, nghỉ trưa, xe buýt, độ nhạy (23/10/2026)
- **Danh sách hạn chế gộp, trạng thái hiện tại:** `results/han_che_hien_tai.md`. File này thay cho việc đọc nhật ký từ đầu.
- **Phân bổ ngân sách theo ngày:**
  - Khi có ngày sau chỉ còn < 1/2 mức trung bình ban đầu, hoặc có ngày trống, bộ lập lịch lập thêm 2 phương án:
    - chia đều ngân sách (trần = trung bình còn lại);
    - ở 1 khu (không tốn tiền taxi và hành lý chuyển khu).
  - Giữ phương án có **tổng điểm thưởng** cao nhất (không thêm tham số mới).
  - Ví dụ: Huế 3 ngày / 3,2 triệu: 4/2/0 → 4/2/1 điểm.
- **Điểm con theo giờ mở cửa:** điểm con chỉ gộp vào điểm cha nếu kịp thăm sau giờ cha mở (giờ đóng của con > giờ mở của cha + thời lượng thăm con).
  - 8 nhà cổ, hội quán, bảo tàng phố cổ Hội An (đóng 17:00, phố cổ thăm từ 16:00) được tách ra.
  - Chúng được xếp ban ngày hoặc hiện ở gợi ý lấp khoảng trống.
  - Chưa từng có trong tour nên thường chỉ là gợi ý (bộ lọc điểm yếu giữ nguyên).
- **Nghỉ trưa:** cột `nghi_trua` trong `xac_minh_gia_gio.csv`; lượt tham quan không được chạm khung nghỉ. Hiện có dữ liệu cho Nhà trưng bày Hoàng Sa 11:30–13:30.
- **Xe buýt Đà Nẵng ↔ Hội An** (tuyến LK02): 20–35 nghìn đ/người/lượt, 5:45–18:00 (sunparadiseland.com, sggp.org.vn, baomoi.com). Hiện thành ghi chú khi đi taxi.
- **Độ nhạy thêm 10 tham số tự đặt** (tập B, mỗi tham số 2 mức; `results/do_nhay_tap_B_2.md`):
  - Mọi thay đổi đều nhỏ: |Δ giống tour| ≤ 0,014, |Δ phủ điểm phải đi| ≤ 0,028.
  - 4 tham số không ảnh hưởng gì: `DU_PHONG`, `NGUONG_NANG_NONG`, `TRON_NGAY_PHUT`, `XA_TRUNG_TAM_KM` (chỉ đổi chi phí).
  - Tính cả mục 29: 15/24 tham số tự đặt đã kiểm tra; chỉ `PHAT_DIEM_THEM` và `MU_THOI_LUONG` nhạy rõ.
- **Đánh giá lại trên C** (`results/danh_gia_C_dot_32.csv`), so với mục 31 (chênh lệch ghép cặp):

  | Chỉ số | Mục 31 | Mục 32 | Chênh lệch |
  |---|---|---|---|
  | Giống tour | 0,429 | 0,416 | −0,013* |
  | Điểm / ngày | 3,86 | 3,94 | +0,08* |
  | Km giữa điểm / ngày | 24,1 | 23,5 | −0,5* |
  | Phủ điểm phải đi | 0,845 | 0,839 | −0,005 (không ý nghĩa) |

  - Giống tour giảm chủ yếu do cách đo. Chỉ số này gộp điểm con vào điểm cha, nhưng 8 điểm vừa tách không còn được gộp, mà tour gần như không ghi tên riêng các điểm này.
- **Kiểm thử hồi quy:** 12/12 đạt.

## 33. Tối ưu: tốc độ, cấu hình bộ giải, tham số nhạy, hệ số C của hiểu câu (23/10/2026)
- **Thời gian lập lịch giảm 2,6 lần:**

  | Yêu cầu | Trước | Sau |
  |---|---|---|
  | Đà Nẵng – Hội An 3 ngày | 9,6 giây | 3,7 giây |
  | Huế 2 ngày | 6,3 giây | 2,3 giây |
  | Tuyến 5 ngày | 15,7 giây | 6,0 giây |

  - **Callback Python → ma trận số nguyên** (`RegisterTransitMatrix`): ở chế độ tất định cho cùng lịch, cùng giá trị mục tiêu (đã kiểm chứng).
  - **Bỏ các lần giải thừa** cho phương án trọn ngày (điểm đã có trong lịch, hoặc vé vượt tiền còn lại của ngày).
  - **Thời gian bộ giải 1500 → 500 ms**: chọn trên tập B, xem dưới.
- **Chọn cấu hình OR-Tools trên tập B** (`results/toi_uu_bo_giai.md`; 16 cấu hình = thời gian 500 / 1000 / 1500 / 3000 ms × GLS / SA / TABU × lời giải đầu):
  - GLS hội tụ trước 500 ms: 4 mức thời gian cho cùng lời giải.
  - SA làm giống tour giảm (0,522); TABU cho tổng thưởng thấp hơn.
  - **Chọn PARALLEL_CHEAPEST_INSERTION + GLS + 500 ms:** tổng thưởng (hàm mục tiêu) +0,06*, giống tour 0,546 (trước 0,540).
  - Trước đây cấu hình này đặt tay và chưa từng được kiểm tra.
- **Lưới 3×3 cho 2 tham số nhạy** `PHAT_DIEM_THEM` × `MU_THOI_LUONG` trên B (`results/luoi_phat_thoi_luong.md`):
  - Giá trị đang dùng (0,5; 0,5) tốt nhất hoặc ngang tốt nhất. Ứng viên gần nhất (0,5; 0,75) chỉ +0,003 giống tour, không có ý nghĩa thống kê.
  - Giữ nguyên giá trị; hai tham số này chuyển từ "tự đặt" sang "chọn trên B".
- **Hệ số điều chuẩn C của 7 bộ phân loại hiểu câu** (`toi_uu_hieu_cau.py` → `results/toi_uu_hieu_cau.md`; trước đặt tay):
  - Chọn trên dữ liệu sinh độc lập (seed 1). Nhóm sở thích và thẻ biển / núi chọn bằng kiểm định chéo theo cụm gốc (đo trên cụm chưa gặp).
  - Nhóm sở thích và thẻ: C 10 → 1. Gán nhãn: C 2 → 0,25. Phân loại cả câu: C 4 → 16–32.
  - Trên câu do người viết (đo một lần sau khi chọn):

    | Bộ câu | Đúng hoàn toàn | Sở thích |
    |---|---|---|
    | cau_thu (47 câu) | 85,1% → 87,2% | 87,2% → 91,5% |
    | cau_thu_doc_lap (24 câu) | 79,2% → 83,3% | 83,3% → 91,7% |
    | cau_thu_moi (30 câu) | 60% → 60% | 63,3% → 63,3% |

  - *Hạn chế:* hai bộ câu đầu đã từng được dùng khi sửa luật hiểu câu. 3 bộ phân loại cả câu có C tốt nhất ở biên lưới (32): dữ liệu sinh từ mẫu nên dễ "nhớ mẫu".
- **Đánh giá cuối trên C** (`results/danh_gia_C_dot_33.csv`): không có chênh lệch nào có ý nghĩa so với mục 32 (giống tour +0,001); thời gian trung bình 4,1 giây / yêu cầu.
- **Kiểm thử hồi quy:** 12/12 đạt.
- Tham số tự đặt còn lại: 22 (trước 24). Tính cả hai lần phân tích độ nhạy, 15 tham số đã được kiểm tra và đều ổn định.

## 34. Bổ sung dữ liệu: giờ mở cửa OpenStreetMap, sự kiện âm lịch, đối chiếu thêm giá (23/10/2026)
- **Giờ mở cửa từ OpenStreetMap** (`thu_thap/gio_mo_cua_osm.py` → `ung_dung/gio_mo_cua_osm.csv`, mỗi dòng có link phần tử OSM):
  - Lấy 1.059 phần tử OSM có thẻ `opening_hours` (Đà Nẵng – Hội An 809, Huế 250).
  - Khớp chặt với điểm của app: cách ≤ 200 m **và** tên giống ≥ 0,85, hoặc tên này chứa tên kia và dài ≥ 60% tên kia. Lần khớp lỏng đầu tiên (giống ≥ 0,6) cho kết quả sai, ví dụ "Văn chỉ Minh Hương" ↔ tiệm bánh mì, "Chợ Hội An" ↔ chợ vải, nên đã siết.
  - Chỉ đọc các dạng giờ đơn giản. Hai khung giờ trong ngày → giờ nghỉ trưa; ngày không được liệt kê → ngày nghỉ.
  - Áp cho **11 điểm chưa đối chiếu web**. Ví dụ: Bảo tàng Hội An 7:30–17:30, nghỉ 11:30–13:30; CSO Gallery nghỉ thứ Hai; Boi Tran Garden nghỉ thứ Bảy, Chủ nhật; Trung tâm Điềm Phùng Thị nghỉ trưa.
  - Thứ tự ưu tiên: đối chiếu web > khung giờ học từ tour > OSM > ước lượng theo loại. Ví dụ Cầu Rồng ghi "24/7" trên OSM nhưng vẫn giữ khung buổi tối học từ tour.
  - *Hạn chế:* dữ liệu OSM do cộng đồng nhập. "Bảo tàng Y học cổ truyền" chỉ ghi 07:00–11:00, có thể thiếu khung chiều.
- **Sự kiện theo âm lịch** (`ung_dung/am_lich.py`, thuật toán thiên văn của Hồ Ngọc Đức, tự viết, không cần thư viện ngoài):
  - Kiểm tra đúng Tết 2024, 2025, 2026 và Trung thu 2025.
  - Đêm 14 âm lịch hằng tháng phố cổ Hội An tắt đèn điện, thắp đèn lồng, thả hoa đăng (madmonkeyhostels.com, vinwonders.com, vnexpress.net).
  - Khi người dùng nhập ngày đi (`YeuCauVN.ngay_bat_dau`), phố cổ được để dành cho đêm 14 âm lịch nếu chuyến có đêm đó ở vùng Đà Nẵng – Hội An. Cơ chế giống sự kiện theo thứ trong tuần (cầu Rồng).
  - Có cảnh báo ngày đêm phố cổ trong chuyến, hoặc ngày gần nhất nếu không trùng.
  - Thêm phép thử hồi quy: chuyến 21–23/10/2026 → phố cổ vào ngày 3 (23/10 = 14/9 âm lịch).
- **Giá:** Điện Hòn Chén – các nguồn lệch nhau về giá trẻ em (miễn phí / 50.000 đ cho trẻ cao trên 1,2 m) → lấy mức cao. Các điểm nhỏ ở Huế (Hổ Quyền, Văn Miếu, Trấn Hải Thành, lăng Kiến Phúc, Bảo tàng Lê Bá Đảng) không có trên các bảng giá tìm được.
- **Đã thử, không dùng được:**
  - **Thời lượng tham quan từ thời điểm chụp ảnh YFCC:** khoảng giữa ảnh đầu và ảnh cuối chỉ là cận dưới của thời gian lưu lại (Sông Hương trung vị 0 phút, Đại Nội 32 phút), và chỉ có 5–41 lượt mỗi điểm. Không thay thời lượng ước lượng bằng số liệu này.
  - **VinWonders Nam Hội An:** OSM có tọa độ đúng (15.7888, 108.4108), nhưng điểm này không có trong 156 điểm của mô hình. Thêm vào phải huấn luyện lại mô hình hành vi và ma trận cùng ngày.
  - **Helio Center:** chưa có xác nhận đã mở lại sau cải tạo (danangfantasticity.com), nên vẫn tạm loại.
- **Kiểm thử hồi quy:** 13/13 đạt. Đánh giá trên C không đổi (bộ đo không truyền ngày; giờ OSM chỉ áp cho các điểm ít được xếp).

## 35. Tối ưu các phần học máy còn đặt tay: LightGBM, ma trận cùng ngày, trần km (23/10/2026)
- **Siêu tham số LightGBM của mô hình hành vi** (`train/huong1_hanh_vi/toi_uu_lgbm.py` → `results/toi_uu_lgbm.md`):
  - Lưới 18 cấu hình đo NDCG@10 trên **val** (chia theo người, 3 seed).
  - Chọn num_leaves 7, learning_rate 0,1, min_child_samples 50 (trước đặt tay 15 / 0,03 / 20).
  - Trên **test** (5 seed): NDCG@10 0,587 → 0,592, Hit@10 0,859 → 0,867. Chênh lệch nằm trong độ lệch giữa các seed, nhưng mô hình gọn hơn: 71 cây so với 124.
  - Đã học lại mô hình cho app và cho tập A, AB.
- **Trần km / ngày tính bằng km đường bộ thật** (OSRM, cùng thước đo với bộ lập lịch). Trước đây tính bằng chim bay × 1,3, lệch thước đo sau khi bộ lập lịch chuyển sang OSRM.
- **Hằng số co rút K × phân vị trần km** (`results/toi_uu_cung_ngay.md`, 9 cấu hình trên B):
  - K gần như không ảnh hưởng. P95 làm giống tour giảm (*).
  - **P80** giữ nguyên giống tour và độ phủ, km −0,8/ngày (*) → chọn K = 2, P80. Trần trên tập A+B: Đà Nẵng – Hội An 53 km, Huế 19 km.
- **Đánh giá cuối trên C** (`danh_gia_C_dot_35.csv`, so với mục 34):

  | Chỉ số | Chênh lệch |
  |---|---|
  | Km giữa điểm / ngày | −1,3* |
  | Điểm tối đúng giờ | +0,025* |
  | Giống tour | +0,006 (không ý nghĩa) |
  | **Phủ điểm phải đi** | **−0,010*** |
  | Chi / ngân sách | −0,011* |

  - Đánh đổi: ít km hơn, mất khoảng 1% độ phủ điểm phải đi. Không chỉnh lại theo C để tránh rò rỉ.
- **Kiểm thử hồi quy:** 13/13 đạt.

## 36. Gợi ý theo thời tiết thực tế và giá vé được kiểm tra liên tục (24/10/2026)
- **Dự báo thời tiết thực tế** (`ung_dung/thoi_tiet.py`):
  - Nguồn: Open-Meteo Forecast (16 ngày: mưa, khả năng mưa, nhiệt độ, gió, mã thời tiết) và Marine (7 ngày: độ cao sóng). Miễn phí, không cần khóa.
  - Lưu đệm 3 giờ trong `du_lieu_app/thoi_tiet_cache.json`. Mất mạng → dùng bản cũ; ngày ngoài tầm dự báo → khí hậu trung bình 2015–2024.
  - **Áp theo TỪNG NGÀY** khi người dùng nhập ngày đi:
    - Mức mưa ngày = khả năng mưa × min(1, lượng mưa / 20 mm).
    - Ngày **mưa to** (mức mưa ≥ 0,5): không xếp tắm biển, ra đảo, đi thuyền trên sông / đầm / rừng dừa (trừ khi người dùng chọn bắt buộc).
    - Mọi điểm ngoài trời giảm ưu tiên theo mức mưa (hệ số 0,6, như núi / đèo); bảo tàng ưu tiên hơn; điểm trong nhà được miễn lọc "điểm yếu".
    - Ngày **nắng nóng** (Tmax ≥ 35 °C, định nghĩa của KTTV): tránh 11:00–14:00 cho Mỹ Sơn / lăng / Đại Nội.
    - Ngày **biển động** (gió ≥ 39 km/h, tức cấp 6, hoặc sóng ≥ 2 m): không xếp đảo. Không tìm được ngưỡng chính thức cho tàu ra Cù Lao Chàm (biên phòng cấp phép theo dự báo, vnexpress.net), nên dùng ngưỡng "biển động" theo phân cấp KTTV và ghi rõ là quy ước.
  - **Ví dụ** chuyến 26–29/10/2026 (dự báo ngày 28–29: mưa rào 17–22 mm, khả năng 83–94%):

    | | 28/10 | 29/10 |
    |---|---|---|
    | Trước (khí hậu TB) | thuyền sông Thu Bồn, rừng dừa | biển Cửa Đại |
    | Sau (dự báo thật) | Mỹ Sơn, hội quán Phúc Kiến, phố cổ, chợ đêm | các nhà cổ, bảo tàng trong nhà ở Hội An |

  - **App:** mỗi ngày hiện dòng dự báo (thời tiết, mưa, nhiệt độ, gió, sóng) và các điều chỉnh đã làm; phần cảnh báo ghi số ngày có dự báo và giờ cập nhật.
  - *Hạn chế:* Mỹ Sơn và các lăng Huế vẫn có thể được xếp vào ngày mưa (chỉ giảm ưu tiên; Huế ít điểm trong nhà). Ngưỡng 20 mm, 0,5, hệ số 0,6 là quy ước. Dự báo thay đổi, nên app nhắc lập lại lịch trước ngày đi.
- **Giá vé thực tế, kiểm tra liên tục:**
  - `thu_thap/kiem_tra_gia.py` mở lại từng trang nguồn và tìm đúng con số giá đã ghi (200.000 / 200,000 / 200k…). Kết quả ghi vào `ung_dung/kiem_tra_gia.csv`.
  - Lần chạy 24/10/2026: **25/27 khớp**. Hai giá cần đối chiếu lại: Ngũ Hành Sơn 70.000 đ (gộp vé + thang máy nên không có nguyên con số) và Bảo tàng Đà Nẵng 50.000 đ.
  - Script không tự sửa giá.
  - **App:** cạnh giá hiện "✔ đối chiếu nguồn, kiểm tra lại dd/mm: nguồn vẫn ghi giá này", "⚠ nguồn không còn ghi giá này – hãy hỏi trước", hoặc "giá ước lượng theo loại điểm". Có thêm tổng vé cả nhóm khi đi nhiều người.
  - **Nút "✏️ Báo giá / giờ sai"** trên mỗi điểm: lưu vào bảng `bao_sai` (chỉ khi người dùng bấm gửi). Người quản trị đối chiếu rồi mới sửa `xac_minh_gia_gio.csv`.
- **Cập nhật định kỳ:** `thu_thap/cap_nhat_du_lieu.py` làm mới dự báo; `--gia` kiểm tra lại giá (nên chạy hằng tuần); `--osm` lấy lại giờ mở cửa OSM (hằng tháng); in ra các báo sai mới.
- **Giá xăng:** trang Petrolimex tải giá bằng JavaScript (không đọc được trực tiếp), PVOIL chặn truy cập (403). Giữ giá xăng cập nhật tay; ảnh hưởng nhỏ (khoảng 600 đ/km đi xe máy).
- **Kiểm thử hồi quy:** 14/14 đạt (thêm phép thử ngày mưa to + biển động bằng dự báo giả lập). Đánh giá C không đổi (bộ đo không truyền ngày).

## 37. Thời tiết động: dự báo theo giờ, thời tiết hiện tại, tự phát hiện dự báo thay đổi (24/10/2026)
- **API động Open-Meteo** (`ung_dung/thoi_tiet.py`):
  - Thêm dự báo **theo giờ** (lượng mưa, khả năng mưa, nhiệt độ, nhiệt độ cảm nhận; 16 ngày × 24 giờ) và thời tiết **hiện tại** (cập nhật 15 phút / lần).
  - Lưu đệm **1 giờ** (trước 3 giờ). Bản đệm cũ thiếu dữ liệu theo giờ thì tải lại.
- **Giờ mưa** = các giờ có lượng mưa ≥ 1 mm/giờ **và** khả năng mưa ≥ 70% (quy ước; mốc 1 mm/giờ nằm giữa mưa nhỏ và mưa vừa, WMO lấy 2,5 mm/giờ làm mốc mưa vừa).
- **Áp dụng:** biển, đảo, điểm thiên nhiên, công viên **không được xếp chạm giờ mưa**; nếu giờ mưa phủ kín khung giờ của điểm → bỏ điểm hôm đó (trừ khi người dùng chọn bắt buộc).
  - Di tích và phố (phố cổ, Đại Nội, lăng) **không** áp quy tắc giờ mưa: thực tế vẫn đi được khi mưa (mái che, ô, tour vẫn chạy); chỉ giảm ưu tiên theo mức mưa cả ngày.
  - Lần thử đầu áp cho mọi điểm ngoài trời làm phố cổ Hội An bị bỏ khỏi cả chuyến (mưa 17–23h), nên đã thu hẹp.
  - Ví dụ ngày 28/10/2026 (mưa 8–14h, 17–23h): Mỹ Sơn được xếp vào khoảng tạnh 14:00–16:30, buổi sáng mưa vào bảo tàng.
- **App:**
  - Đầu trang hiện "Thời tiết bây giờ" của Đà Nẵng – Hội An và Huế.
  - Mỗi ngày: dòng dự báo, giờ mưa, dải mưa theo giờ 7h–22h (🟦 / 🟨 / ⬜) và các điều chỉnh đã làm.
  - **Tự phát hiện dự báo thay đổi:** mỗi lần mở lại lịch, so dự báo lúc lập lịch với dự báo mới nhất (mức mưa lệch ≥ 0,3, giờ mưa đổi ≥ 2 giờ, hoặc bật / tắt nắng nóng, biển động). Nếu có thay đổi → cảnh báo kèm chi tiết từng ngày và nút **"Lập lại lịch theo dự báo mới"**.
  - Đã thử bằng AppTest với dự báo giả lập bị đổi: cảnh báo hiện ra, bấm nút thì lịch được lập lại và cảnh báo biến mất.
- **Kiểm thử hồi quy:** 14/14 đạt.

## 38. Big update giao diện: dễ dùng các chức năng AI (24/10/2026)
- **Thanh bên "⚙️ Thiết lập chuyến đi"** dùng chung cho mọi cách lập lịch: ngày bắt đầu, khách sạn, ăn uống, phương tiện, đối tượng khách, giờ bay / tàu, trẻ em, đồng ý ghi nhận.
  - Sửa lỗi: trước đây lập lịch **bằng câu** luôn lấy ngày đi = hôm nay + 7 và hạng khách sạn / ăn uống mặc định, bỏ qua lựa chọn của người dùng.
- **Hai thẻ "💬 Nói với AI" và "📋 Tự chọn"** thay cho một trang dài.
  - Thẻ AI có **4 câu mẫu** bấm là điền: gia đình có trẻ nhỏ, phượt xe máy tiết kiệm, cặp đôi 3 vùng, văn hóa – lịch sử.
- **Xuất lịch** (`ung_dung/xuat_lich.py`):
  - File lịch **.ics** (mỗi điểm / bữa ăn là một sự kiện có giờ, giá vé, lý do gợi ý, tọa độ) để nhập vào Google Calendar / điện thoại.
  - **Bản văn bản** (Markdown) để chia sẻ qua Zalo / email.
  - Nút **"🗺️ Mở đường đi ngày này trên Google Maps"** cho từng ngày.
  - Tổng quan có thêm "Ngày có mưa đáng kể (dự báo)".
- **Lỗi hiểu câu phát hiện nhờ câu mẫu:**
  - "Gia đình 4 người có **1** bé 4 tuổi … tổng 12 triệu" bị hiểu ngân sách = 1.000.000 đ: bộ gán nhãn nhận nhầm "1" là cụm tiền, và chương trình lấy cụm tiền đầu tiên.
  - Nay ưu tiên cụm tiền **có đơn vị** (triệu / tr / k / nghìn / đ…). Kết quả trên 3 bộ câu thử không đổi (87% / 83% / 60%).
- **Đọc trẻ em từ câu** (`doc_cau_them.tre_em`, quy tắc): "1 bé 4 tuổi" → 1 trẻ dưới 6 tuổi; "2 con 3 và 8 tuổi" → 1 + 1; "em bé" / "bé 18 tháng" → trẻ nhỏ.
  - "trẻ em" không có tuổi → không đoán.
  - Dùng khi thanh bên để 0; hiện trong "Hệ thống hiểu" → áp giá vé trẻ em, quy định trẻ nhỏ (Teh Dar), ngủ chung phòng.
- **Kiểm thử:** AppTest cả hai luồng (câu mẫu → AI hiểu → lịch 3 ngày, 2 nút tải về, 3 link bản đồ; thẻ Tự chọn); phép thử hồi quy **15/15** đạt.

## 39. Bộ dữ liệu toàn quốc data_vn/toan_quoc (25/10/2026)

Mô tả đầy đủ ở `data_vn/toan_quoc/README.md`.

**Quy mô:**
- 33 vùng, 1.008 địa điểm.
- 6.289 hành trình (tour 3.482, YFCC 2.807), 13.328 lượt ghé, 7.039 lần chuyển điểm.
- Chia A/B/C theo nhóm, không rò rỉ.
- 7.848 câu mô tả; 454 bài Wikipedia cho 305 điểm.
- Khí hậu và ma trận OSRM cho 33 vùng.
- 7.091 lượt chuỗi vùng TripAdvisor của 3.217 người.

**Hạn chế:**
- **Phát hiện lỗi cũ của tour_vn:** 36 điểm tour có tọa độ ghép nhầm nơi cùng tên ở tỉnh khác, ví dụ "Chùa Ông" Đà Nẵng đặt ở TP.HCM, "Hồ Tiêu Phú Quốc" đặt ở TP.HCM.
  - Đã loại bằng kiểm tra nhất quán với lịch trình (`dia_diem_loai.csv`); 22 điểm được sửa nhãn vùng.
  - Lỗi này cũng có trong các mô hình cũ train trên `tour_vn`. Ba vùng chính không bị ảnh hưởng vì dùng bộ đã rà soát tay.
  - Kiểm tra này loại oan vài điểm thật (La Vang, Đồi Đức Mẹ Giang Sơn), cần rà soát tay.
- **OSM ghép được 306/1.008 điểm, nhưng chỉ 47 điểm có giờ mở cửa** (OSM Việt Nam ít ghi giờ). Giá vé ngoài 3 vùng chính vẫn chưa có, và không tự điền.
- **Wikipedia chỉ lấy phần mở đầu bài.** Wikimedia trả HTTP 429 khi lấy toàn văn từng bài, nên đổi sang gọi theo lô.
- **YFCC lệch mạnh về Hà Nội và TP.HCM** (khoảng 2.000/2.807 hành trình). 9 vùng không có YFCC. Điểm lớn (vịnh, bán đảo) khó gán ảnh.
- **TripAdvisor Zenodo hầu như không có Hà Nội, TP.HCM, Đà Nẵng.**
- **Chưa thu thập thêm tour mới.** Chạy lại bộ trích tour (`tour_chuoi.py`) sẽ đổi toàn bộ mã điểm tour mà bộ ba vùng đã rà soát tay đang tham chiếu. Nên làm sau, kèm bước ánh xạ mã.

## 40. Thu thập thêm dữ liệu toàn quốc từ nhiều nguồn (25/10/2026)

**Nguồn mới:**
- **Tour từ 4 công ty mới**, thu theo robots.txt và sitemap, bỏ sẵn tour nước ngoài theo URL: Đất Việt Tour (+1.804 trang), PYS Travel (+643), Vietnam Booking (+655), Viettourist (+336). Du Lịch Việt bị robots.txt cấm nên bỏ. 11 nguồn cũ chỉ thêm 15 tour.
  - Bộ trích mới `du_lieu_train/tour_vn2` (biến môi trường `TEN_BO_TOUR`, không ghi đè `tour_vn`): 3.913 tour trong nước, 9.714 ngày, 1.500 địa điểm, 25.482 câu mô tả.
- **Wikimedia Commons:** 4.293 ảnh có tọa độ, chụp 2015–2026, của 317 người → 683 hành trình (166 có ≥ 2 điểm).
- **Wikivoyage:** 65 bài cẩm nang cho 31/33 vùng (thiếu Lý Sơn, Mai Châu).
- **Overture** (dữ liệu đã tải sẵn): ghép 744 điểm; số quán ăn, quán cà phê, chỗ ở, điểm tham quan quanh mỗi điểm.

**Bộ toàn quốc sau khi thu thập thêm:**
- 1.546 địa điểm.
- 13.349 hành trình (tour 9.677, YFCC 2.989, Commons 683).
- 17.867 lần chuyển điểm, chia A/B/C là 10.775 / 3.701 / 3.391.
- 25.183 câu mô tả.

**Hạn chế:**
- **Tọa độ tour vùng núi thô** (Bà Nà lệch khoảng 5,6 km). Ghép điểm mới vào bộ đã rà soát dùng bán kính 6 km khi tên này chứa trọn tên kia.
  - Còn 39 điểm tour mới trong 3 vùng chưa rà soát tay, như "Tượng Phật Ngọc" hay "Asia Park" (tọa độ trùng khu Helio).
  - Kiểm tra tọa độ theo lịch trình loại 64 điểm và sửa vùng 44 điểm.
- **Commons lệch về vài người đóng góp lớn và tài khoản tổ chức.** Wikimedia giới hạn tốc độ (HTTP 429), nên dùng gọi theo lô và nghỉ theo `Retry-After`.
- **Các bộ trên Hugging Face đáng dùng bị khóa** (VnExpress du lịch, VLAI tourism): cần người dùng tự đăng nhập và chấp nhận điều khoản. Không lấy TripAdvisor hay Google Maps vì điều khoản cấm thu thập.
- **Mô hình và ứng dụng cũ train trên `tour_vn` / `ba_vung`**: phải train lại trên bộ mới thì số liệu mới so sánh được.

## 41. Làm sạch và làm giàu bộ toàn quốc (25/10/2026)

**Bối cảnh:** người dùng đánh giá dữ liệu "còn quá thô sơ".

**Kết quả đo trước khi làm:**
- 81% địa điểm có thời gian tham quan là giá trị mặc định theo nhóm.
- Phân loại chỉ có 8 nhóm thô.
- 28% điểm không có nguồn ngoài nào xác nhận.
- Có tên chung chung, tên đặt sai vùng.
- Không có buổi, giờ hay mùa.

**Làm sạch** (`tao_du_lieu_toan_quoc.lam_sach`):
- Chấm số nguồn xác nhận độc lập cho mỗi điểm.
- Loại 187 điểm: 167 không có nguồn nào, 20 có tên chứa địa danh vùng khác nhưng tọa độ không ở đó. 11 điểm được sửa vùng theo tên.
- Còn 1.359 điểm, mất 3% lần chuyển điểm.

**Làm giàu** (`xu_ly/lam_giau_dia_diem.py`):
- Thời gian lưu lại đo từ ảnh: 190 điểm.
- Buổi trong ngày từ mô tả tour: 307 điểm.
- Giờ chụp ảnh: 240 điểm.
- Mùa theo vùng: 15 vùng.
- Tỉnh: 993 điểm.
- 12 thẻ học máy cho mọi điểm. Macro-F1 kiểm định chéo 0,694 so với 0,487 của luật 8 nhóm; mô hình bằng hoặc hơn luật ở từng thẻ.

**Hạn chế:**
- Số đo thật phủ ít, và thời gian lưu lại từ ảnh chỉ là cận dưới.
- Nhãn Overture nhiễu ("historic_site" chung chung). Vì vậy thẻ cuối dùng dự đoán mô hình cộng tiền tố tên, không dùng thẳng nhãn Overture.
- Ngưỡng chọn trên dự đoán kiểm định chéo nên F1 hơi lạc quan.
- 167 điểm bị loại vì "không có nguồn" có thể gồm điểm thật nhỏ ít người biết (Làng mộc Kim Bồng, Đèo Gia Bắc). Danh sách ở `dia_diem_loai.csv`.

## 42. Bổ sung dữ liệu cho 4 điểm yếu (25/10/2026)

### 1. Giờ mở cửa và giá vé

- **Tra web có nguồn** (`data_vn/toan_quoc/gia_gio_tra_web.csv`): 33 mục, trong đó 21 từ nguồn chính thức:
  - nghị quyết HĐND Hà Nội 12/2023, sửa NQ 06/2020, 10 di tích;
  - NQ 16/2017/NQ-HĐND TP.HCM, 6 bảo tàng;
  - NQ 20/2022/NQ-HĐND Khánh Hòa;
  - Thông tư 182/2016 (Dinh Độc Lập);
  - Cục Du lịch Quốc gia.
  - Các mục còn lại là báo hoặc trang du lịch, có ghi mâu thuẫn giữa các nguồn.
- **Mục liệt kê Wikivoyage** (`gia_gio_wikivoyage.csv`): ghép được 45 điểm. Giá chỉ nhận khi cập nhật từ 2022 trở đi, vì nhiều mục có lastedit 2016–2020.
- **Hợp nhất** (`xu_ly/gop_gia_gio.py`), mỗi giá trị ghi nguồn. Thứ tự ưu tiên: đối chiếu tay 3 vùng > tra web chính thức > tra web khác > Wikivoyage > OSM.
- **Hạn chế:**
  - Giá và giờ vẫn chỉ phủ dưới 10% điểm. Hầu hết chùa, chợ, bãi biển không có nguồn ghi rõ "miễn phí", nên để trống.
  - Nhiều tỉnh không có nghị quyết phí còn hiệu lực trên mạng: Ninh Bình, Lâm Đồng (sau sáp nhập), Quảng Ninh (bảng mức thu gốc NQ 62/2017 chưa đọc được).
  - Giá từ trang du lịch thường lệch nhau 10–30%.

### 2. Hành vi cá nhân lệch vùng

- Đã quét lại toàn bộ YFCC100M (65 GB, khoảng 2,5 giờ) với khung mới cho 18 vùng ít ảnh. Thêm 43.278 ảnh trong khung, nhưng gần như không có ảnh nào gần điểm tham quan.
- Hành trình YFCC của các vùng này vẫn khoảng 0–20: Cà Mau 0, Lý Sơn 0, Cao Bằng 1, Tây Ninh 14.
- **Kết luận:** dữ liệu Flickr 2004–2014 thật sự không có ở các vùng này. Commons cũng thưa. Đây là hạn chế của dữ liệu công khai, không khắc phục được bằng cách thu thập thêm. Cần dữ liệu người dùng thật của app, hoặc phải báo cáo kết quả theo từng vùng.

### 3. Giờ thật trong tour

- Tách mốc giờ ghi rõ ("07h30", "14:00", "8h" đầu dòng) đứng trước tên điểm, trong phạm vi 250 ký tự.
- Thu được 1.078 lượt ghé tour có giờ lịch trình thật (`luot_ghe_gio_tour.csv`), và 126 điểm có giờ trung vị.
- **Hạn chế:**
  - Phủ khoảng 4% lượt ghé tour.
  - Mốc giờ đứng trước có thể là giờ của hoạt động trước đó (ví dụ Chợ nổi Cái Răng có giờ trung vị 11:15, n = 3, nghi sai).
  - Với chỗ không có giờ, giờ giả lập vẫn được giữ.

### 4. Rà soát điểm bị loại và điểm mới chưa rà soát

- `xu_ly/ra_soat_dia_diem.py` tra 3 nguồn độc lập cho mỗi điểm: Wikidata, OSM qua Nominatim (≤ 1 yêu cầu/giây), và Overture.
- Kết quả cho điểm bị loại: 30 khôi phục (sửa tọa độ và vùng), 120 giữ loại, 121 cần xem tay. Điểm mới trong 3 vùng: 12 xác nhận, 9 cần xem tay, 5 chưa xác nhận. Chi tiết ở `ra_soat_dia_diem.csv` và `results/ra_soat_dia_diem.md`.
- **Làm sạch thêm:**
  - Gộp điểm trùng viết khác nhau, theo tên lõi (bỏ "khu du lịch", "quần thể", tên tỉnh…) và bí danh Wikidata. Ví dụ Bản Giốc / Bản Dốc, Tràng An (5 biến thể), Phong Nha Kẻ Bàng / National Park, Hạ Long Bay.
  - Loại điểm có tên trùng khớp một mục Wikidata duy nhất nhưng tọa độ lệch hơn 30 km, chỉ khi không có nguồn OSM / Overture / Wikipedia tại chỗ. Ví dụ Chùa Thiên Mụ hay Hồ Xuân Hương bị gắn TP.HCM.
- **Hạn chế:**
  - Còn khoảng 130 điểm "cần xem tay".
  - Vài điểm sai vẫn sót, như "Chùa Bái Đính Tràng An" có tọa độ ở Hà Nội và "Hồ Gươm Hồ Hoàn Kiếm" gắn Ninh Bình, vì tên ứng với nhiều mục Wikidata nên luật "duy nhất" không áp dụng.

## 43. Train lại mô hình gợi ý trên bộ toàn quốc (25/10/2026)

**Thiết lập** (`train/huong1_hanh_vi/train_hanh_vi_toan_quoc.py`, kết quả ở `results/hanh_vi_toan_quoc.md`):
- LightGBM LambdaMART, 22 đặc trưng.
- Học trên A (thống kê out-of-fold 5 phần theo nhóm), chọn siêu tham số trên B (lưới 18 cấu hình), báo cáo một lần trên C.
- Tham số chọn: num_leaves 15, learning_rate 0,05, min_child_samples 100. Dừng sớm, 238–345 cây.
- Số lần dự đoán: A 9.112, B 2.927, C 2.994. Trung bình 69 ứng viên mỗi lần.

**Kết quả trên C (NDCG@10):**
- Mô hình đầy đủ 0,651, so với Markov 0,582, phổ biến 0,442, gần nhất 0,279.
- Bỏ thích nghi trong phiên thì còn 0,603. Phần này đóng góp nhiều hơn khi biết nhiều điểm: k ≥ 3 đạt 0,700 so với 0,643.
- YFCC (hành vi cá nhân thật): 0,449 so với Markov 0,380.
- Mô hình hơn Markov ở cả 9 vùng lớn.

**Hạn chế:**
- Commons chỉ có 61 mẫu test; trên tập này mốc "gần nhất" (0,426) hơn mô hình (0,411).
- Với YFCC, phần thích nghi phiên gần như không thêm gì (0,449 so với 0,446).
- Tour chiếm 85% mẫu test, nên chỉ số chung phản ánh chủ yếu hành vi tập thể.
- Độ tương đồng nội dung dùng TF-IDF, chưa phải PhoBERT, vì PhoBERT mới có vector cho 156 điểm.
- Các cấu hình trên lưới chỉ chênh nhau 0,634–0,641 trên B, nên kết quả ổn định theo siêu tham số.

**Cập nhật (train lại có nhật ký từng bước):**
- Phát hiện lỗi: `lam_giau_dia_diem.py` đọc nhầm bộ tour cũ (`tour_vn`) vì không đặt `TEN_BO_TOUR`. Hậu quả là giờ và buổi theo tour tính sai, chỉ 69/1.071 lượt khớp.
  - Đã sửa: bộ tour được ghi trong `thong_ke.json` (`bo_tour`), và `hanh_trinh.csv` có thêm `trail_goc`.
  - Sau khi sửa: 3.877 lượt tour có giờ thật; 547 điểm (42%) có tỷ lệ buổi. Ví dụ Chợ nổi Cái Răng có giờ trung vị 5:30.
- Train lại:
  - Tham số chọn trên B: num_leaves 7, learning_rate 0,05, min_child_samples 50. Số cây 285–507; bản ứng dụng dùng 404 cây.
  - Trên C: NDCG@10 0,651 ± 0,003, Hit@10 0,894; Markov 0,582. Mô hình hơn Markov ở 26/32 vùng.
  - Nhật ký đầy đủ ở `results/hanh_vi_toan_quoc_nhat_ky.md` / `.json`, đường học ở `_duong_hoc.csv`, cấu hình ở `models/lgbm_hanh_vi_toan_quoc_cau_hinh.json`.

## 44. Mô hình gợi ý vùng đến (25/10/2026)

**Thiết lập** (`train/huong1_hanh_vi/train_goi_y_vung.py`; kết quả `results/goi_y_vung.md`, nhật ký `_nhat_ky.md`):
- Dữ liệu: 7.646 lần chọn vùng của 4.234 người thật (TripAdvisor có ngày và kiểu chuyến đi; ảnh YFCC / Commons). Chia theo người 60/20/20.
- LightGBM LambdaMART trên 33 vùng, 33 đặc trưng: phổ biến chung / theo tháng / theo kiểu chuyến đi; chuyển vùng; cùng người; khoảng cách; khí hậu tháng; thành phần thẻ; lượng tour.
- Tham số chọn trên tập val: num_leaves 7, learning_rate 0,1, min_child_samples 20. Số cây 160–338.

**Kết quả trên tập test (NDCG@10):**
- Mô hình 0,495 (Hit@1 0,223, Hit@5 0,638), so với Markov 0,432, phổ biến theo kiểu chuyến đi 0,399, phổ biến 0,373.
- Lần chọn vùng đầu tiên (người mới hoàn toàn): 0,491 so với 0,436.

**Hạn chế:**
- Khí hậu gần như không đóng góp: bỏ đi vẫn còn 0,492. Một phần vì TripAdvisor chủ yếu là kỳ nghỉ biển, đảo; một phần vì ngày ở là ngày viết đánh giá.
- TripAdvisor (Zenodo) hầu như không có Hà Nội, TP.HCM, Đà Nẵng; ngược lại, dữ liệu ảnh lại lệch về Hà Nội và TP.HCM.
- Mô hình chưa dùng sở thích trong câu nói của người dùng, vì dữ liệu không có câu nói. Trong app, nên kết hợp với khớp nội dung (thẻ và cẩm nang Wikivoyage).

## 45. Ablation với bộ lập lịch trên bộ toàn quốc (26/10/2026)

**Thiết lập** (`train/huong1_hanh_vi/danh_gia_lap_lich_toan_quoc.py`, kết quả `results/lap_lich_toan_quoc.md`):
- Với mỗi ngày đi thật có ≥ 3 điểm (tập C: 820 ngày), biết điểm đầu và số điểm n, bộ lập lịch OR-Tools chọn và xếp n−1 điểm.
- Bộ lập lịch dùng đường bộ OSRM, điểm thưởng theo từng cách, trọng số đi lại W chọn trên 400 ngày của tập B.
- Lưu ma trận cùng ngày toàn quốc ở `models/cung_ngay_toan_quoc.npz` (học từ 4.401 ngày tập A).

**Kết quả trên C** (Jaccard với ngày thật; chênh lệch so với "phổ biến", khoảng tin cậy 95% bootstrap ghép cặp):

| Cách | Jaccard | Chênh lệch | Km TB |
|---|---|---|---|
| Phổ biến | 0,256 | — | 26 |
| Markov | 0,289 | +0,033* | 85 |
| NPMI cùng ngày | 0,229 | −0,027* (kém hơn) | 94 |
| **LightGBM** | **0,326** | **+0,069*** | **43** |
| LightGBM + NPMI | 0,288 | +0,032* | 86 |
| LightGBM chọn lần lượt (không tối ưu) | 0,358 | +0,102* | 64 |

**Nhận định:**
- Khác với ablation cũ trên 3 vùng (bỏ mô hình hành vi gần như không đổi), trên bộ toàn quốc **mô hình gợi ý làm lịch sát ngày thật hơn một cách có ý nghĩa thống kê**: Jaccard tăng 27% so với phổ biến, và hơn Markov trong khi đi ít km hơn.
- Chọn lần lượt bằng LightGBM (cập nhật ngữ cảnh sau mỗi điểm) còn sát hơn, nhưng không tối ưu đường đi.
- Hướng tiếp: đưa cách chấm điểm động vào bộ lập lịch (lập lại điểm thưởng sau mỗi điểm được chọn).

**Hạn chế:**
- Ngày tour thật dài (trung vị 48 km, TB 112 km, có cả di chuyển liên tỉnh), nên "km" không phải mục tiêu cần khớp.
- Thí nghiệm giữ cố định số điểm n và điểm đầu (lấy từ ngày thật), nên đo khả năng chọn điểm chứ chưa đo toàn bộ lịch trình nhiều ngày có ngân sách.
- NPMI đứng một mình đề cao cặp hiếm, nên kéo kết quả xuống.

## 46. Lập lịch với điểm gợi ý động, và train lại hướng 2 trên toàn quốc (26/10/2026)

### Lập lịch động

Script `train/huong1_hanh_vi/lap_lich_dong.py`, kết quả `results/lap_lich_dong.md`. Cùng 820 ngày tập C, W chọn trên B.

| Cách | Jaccard | Km |
|---|---|---|
| Tham lam động (LightGBM chấm lại sau mỗi điểm, trừ W × thời gian đi) | 0,351 | 51 |
| Chùm động | 0,343 | 51 |
| OR-Tools cuộn | 0,293 | 46 |
| LightGBM tĩnh | 0,326 | 43 |
| LightGBM chọn lần lượt (không tối ưu) | 0,358 | 64 |

- Tham lam động hơn LightGBM tĩnh 0,026 (có ý nghĩa thống kê). Nó chưa vượt cách chọn lần lượt, nhưng đi ít hơn 12 km mỗi ngày.
- Đề xuất cho app: chấm điểm động kiểu tham lam, sau đó OR-Tools xếp lại thứ tự và kiểm tra ràng buộc.

### Hướng 2 toàn quốc

Script `train/huong2_cosine/train_toan_quoc.py`, kết hợp ở `ket_hop_toan_quoc.py`, kết quả `results/cosine_toan_quoc.csv`.
- Dữ liệu: 14.968 câu train, val 3.000, test 3.634 (chia theo nhóm tour). Câu Wikipedia chỉ đưa vào tài liệu.
- B (từ PhoBERT gốc) và C (từ v1) train tối đa 4 epoch; C chọn epoch 3 (val MRR 0,743).

**Kết quả trên câu test toàn quốc** (nhiều vector, MRR): A (mô hình 3 vùng) 0,652; B 0,730; **C 0,731**; TF-IDF 0,641.

**Kết quả trên 80 câu người dùng thật của 3 vùng** (nDCG@5, tốt nhất mỗi cấu hình khi có TF-IDF):

| Cấu hình | nDCG@5 |
|---|---|
| A | 0,616 |
| B | 0,585 |
| C | 0,597 |
| **A + C + TF-IDF** (trọng số 0,6 / 0,2 / 0,2, chọn trên dev) | **0,620** |
| TF-IDF | 0,498 |

- Bản kết hợp A + C + TF-IDF đạt MRR 0,710 trên câu test toàn quốc.

**Hạn chế:**
- Tinh chỉnh trên câu tour toàn quốc giỏi kiểu câu mô tả tour, nhưng không chuyển được sang cách người dùng tự viết.
- Câu người dùng chỉ có ở 3 vùng (80 câu test), nên chênh lệch 0,004 giữa A và A + C nằm trong mức nhiễu.
- Cần thêm câu người dùng thật cho các vùng khác để đánh giá đúng.
- Con số nDCG@5 khoảng 0,80 trước đây đo trên bộ 3 vùng, với tài liệu và danh sách điểm khác, nên không so trực tiếp được.
- Khi chạy liên tiếp, cấu hình C bị chậm do bộ nhớ GPU không được giải phóng (4 GB); chạy lại trong tiến trình riêng thì bình thường.

## 47. Thử các mô hình khác cho cả hai hướng (26/10/2026)

**Hướng 1** (`train/huong1_hanh_vi/so_sanh_mo_hinh.py`, `results/so_sanh_mo_hinh.md`): cùng 22 đặc trưng, cùng mẫu A/B/C; mỗi mô hình chọn tham số trên B, chạy 3 seed trên C. NDCG@10 trên C:
- XGBoost rank:ndcg 0,653; ensemble LightGBM + XGBoost 0,654; LightGBM LambdaMART (hiện tại) 0,651; CatBoost YetiRank 0,648; XGBoost pairwise 0,647; LightGBM phân loại từng điểm 0,643; MLP 0,630; hồi quy logistic 0,608.
- Chênh lệch giữa XGBoost và LightGBM chỉ +0,004 (khoảng tin cậy 95 % [+0,000; +0,007]), không đáng kể trong thực tế.
- Giữ LightGBM vì train nhanh hơn (11 giây so với 38 giây) và đã gắn vào app.
- Nhận xét: các mô hình cây tăng cường cho kết quả gần như bằng nhau. Giới hạn nằm ở đặc trưng và dữ liệu, không nằm ở thuật toán.

**Hướng 2** (`train/huong2_cosine/so_sanh_mo_hinh_toan_quoc.py`, `results/cosine_so_sanh_mo_hinh.md`):
- Dùng nguyên, không tinh chỉnh: bge-m3, AITeamVN Vietnamese_Embedding, multilingual-e5-base, bkai. MRR câu tour test 0,68–0,70, đều thấp hơn C (0,731). nDCG@5 câu người dùng 0,41–0,51, đều thấp hơn A (0,557).
- e5 tinh chỉnh toàn quốc (đóng băng embedding từ vựng, 86 triệu tham số train, 4 epoch, 25 phút): MRR tour 0,735, ngang C. nDCG@5 người dùng 0,531.
- Kết hợp thêm vào bộ chấm câu tour (C + AITeamVN 0,7/0,3 hoặc C + bge-m3) tăng MRR câu tour từ 0,731 lên 0,750. Mức tăng có ý nghĩa thống kê: +0,020, khoảng tin cậy bootstrap [+0,014; +0,026].
- Với câu người dùng, trọng số chọn trên dev đều bằng 0 cho mô hình mới, nên không có cải thiện (vẫn 0,620).
- Xếp hạng lại bằng bge-reranker-v2-m3 trên top-10: dev chọn w = 0, tức là không dùng.
  - Chỉ dùng reranker thì cho 0,640 với câu người dùng test, nhưng chỉ đạt 0,632 với câu tour, và đây là kết quả nhìn trên test. Không được chọn theo con số này vì sẽ rò rỉ dữ liệu.
  - Reranker chậm: khoảng 13 phút cho 36 nghìn cặp trên RTX 3050.

**Hạn chế:**
- Không tinh chỉnh được bge-m3 / AITeamVN (568 triệu tham số) trên GPU 4 GB.
- 41 câu dev người dùng quá ít để chọn trọng số tin cậy, nên các chênh lệch dưới khoảng 0,03 về nDCG@5 người dùng đều nằm trong mức nhiễu.

## 48. Gắn mô hình toàn quốc vào ứng dụng (26/10/2026)

**Hướng 1: đã gắn.**
- App dùng `models/lgbm_hanh_vi_toan_quoc_app.txt` qua lớp `MoHinhHanhViToanQuoc` (`train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py`). Lớp này có cùng giao diện với mô hình 3 vùng cũ nên bộ lập lịch không phải đổi.
- Thống kê hành vi được tính trên toàn bộ 7.250 hành trình có ít nhất 2 điểm, lưu ở `models/hanh_vi_toan_quoc_app_thong_ke.npz`.
- Nối điểm app với bộ toàn quốc (`xu_ly/noi_toan_quoc.py` → `anh_xa_toan_quoc.csv`):
  - 150/156 điểm nối được: 149 trùng tên chính; "Sun World Bà Nà Hills" nối với Cầu Vàng qua bí danh ghi rõ trong bộ toàn quốc.
  - Đã bỏ luật "tên chứa nhau" vì nó khớp nhầm điểm con vào điểm cha (Thái Tổ Miếu → Đại Nội).
  - Hai điểm bị bộ toàn quốc gộp nhầm được tách ra bằng rà soát tay: Sông Hàn (khác cầu sông Hàn) và Cầu Phú Xuân (khác Đại Nội).
  - 6 điểm không nối được: Sông Hàn, Cầu Phú Xuân, Bảo tàng Hội An, Bảo tàng Văn hóa Sa Huỳnh, Văn chỉ Minh Hương, Bảo tàng Lịch sử Thừa Thiên Huế. Các bảo tàng này đã bị gộp vào Phố cổ trong bộ toàn quốc. Những điểm này không có điểm mô hình: bộ lập lịch điền trung vị như trước, và số người ghé lấy từ bản 3 vùng.
- Kiểm thử hồi quy của app đạt 15/15.
- So với mô hình cũ trên 18 yêu cầu (6 tuyến × 3 kiểu sở thích), Jaccard tập điểm trung bình là 0,876. Đa số lịch giống nhau vì bộ lập lịch còn dùng mức nổi tiếng, sở thích và các ràng buộc.
- Có thể tắt bằng `HANH_VI_TOAN_QUOC=0`.

**Hướng 2: giữ nguyên bản app cũ** (A, tài liệu 3 vùng, 1 vector, TF-IDF a = 0,7, reranker top 15 b = 0,8).
- Đo trong đúng bối cảnh app (`train/huong2_cosine/chon_cau_hinh_app.py`): 156 điểm, câu tách vế như app, 41 câu dev / 80 câu test.
- Bản app hiện tại: dev 0,746, test 0,833.
- Cấu hình tốt nhất trên dev (A + C nhiều vector, tài liệu gộp 3 vùng + toàn quốc, reranker b = 0,4): dev 0,767 nhưng test 0,819. Chênh lệch trên dev nằm trong mức nhiễu, nên không đổi.
- Tài liệu toàn quốc chỉ có trung bình 7,1 câu mỗi điểm, so với 20,6 câu của tài liệu 3 vùng (có thêm iVIVU, báo, review). Dùng riêng tài liệu toàn quốc cho kết quả kém nhất (test 0,72–0,77).
- Khác với thí nghiệm toàn quốc (mục 47), trong bối cảnh app thì reranker giúp rõ: test tăng 0,05–0,08 ở mọi cấu hình. Lý do là tài liệu 3 vùng dài và giàu hơn.

**Hạn chế:**
- Chưa đánh giá được lịch trình của app với mô hình toàn quốc so với tour thật mà không rò rỉ dữ liệu: bản app học trên toàn bộ dữ liệu, còn chia A/B/C của bộ toàn quốc khác cách chia 3 vùng mà `danh_gia_thuc_te.py` dùng. Các bước tham số của app (W_HANH_VI = 0,5, …) vẫn là giá trị đã chọn với mô hình cũ. → Đã đánh giá không rò rỉ ở mục 51.4 (tham số chọn lại trên B trùng giá trị đang dùng).
- Mức nổi tiếng (`so_tour`, `so_yfcc`) và ma trận cùng ngày trong app vẫn lấy từ bộ 3 vùng.
- App vẫn chỉ phục vụ 3 vùng: mở rộng ra 33 vùng cần giá phòng, ăn uống và taxi theo vùng (hiện `chi_phi_vn.csv` có 15 vùng) cùng giờ mở cửa và giá vé có nguồn (bộ toàn quốc mới có 61 điểm có giá, 91 điểm có giờ). → Đã làm ở mục 49.

## 49. Mở ứng dụng ra toàn quốc (26/10/2026)

**Đã làm.** App phục vụ 32 vùng (Đà Nẵng và Hội An gộp làm một vùng như trước), tổng 832 điểm. Tắt bằng `APP_TOAN_QUOC=0`.
- **Đà Nẵng – Hội An và Huế giữ nguyên.** 156 điểm rà soát tay đứng ở chỉ số 0..155. Ma trận cùng ngày, ma trận OSRM cũ và vector câu của 3 vùng giữ nguyên, nên lịch ở 3 vùng trùng với bản trước. Kiểm thử hồi quy đạt 15/15.
- **Điểm của 30 vùng còn lại** lấy từ `dia_diem_day_du.csv`, dựng bằng `xu_ly/tao_dia_diem_toan_quoc_app.py` → `dia_diem_app_toan_quoc.csv`:
  - Giờ mở cửa ưu tiên nguồn tra web / Wikivoyage, rồi đến OSM, cuối cùng là giờ phổ biến nhất của cùng nhóm trong bảng 156 điểm.
  - Giá vé ưu tiên giá có nguồn, rồi đến OSM `fee=no`. Nếu không có cả hai thì tạm tính **P75 giá đã xác minh cùng nhóm trên toàn quốc**, cố ý ước lượng cao để không vượt ngân sách.
  - Thời lượng tham quan lấy trung vị cùng nhóm.
  - Mô hình hành vi toàn quốc chấm điểm trực tiếp theo `ma_dd`. Mức nổi tiếng = số lượt tour và số người chụp ảnh (YFCC + Commons). Ma trận cùng ngày lấy từ `cung_ngay_toan_quoc.npz`. Trần km/ngày = P90 km của ngày tour theo vùng, như bản 3 vùng.
- **Rà soát tọa độ** (`xu_ly/ra_soat_toa_do_app.py`, dùng cùng quy tắc khớp với `ra_soat_dia_diem.py`):
  - Nhiều điểm tour bị geocode nhầm. Ví dụ "Cu Chi Tunnels", "Khu Du Lịch Madagui", "Hồ Cốc" đều nằm ở Quận 1; "Miếu Bà Chúa Xứ" (thuộc Châu Đốc) nằm ở TP.HCM. Overture cũng có bản ghi sai cùng tên, nên không dùng Overture để xác nhận.
  - Tra 651 điểm chưa có Wikidata/OSM: 99 xác nhận, 135 phải sửa tọa độ (lệch trung vị 15 km), 417 không tìm thấy.
  - Vì **58% điểm kiểm được có tọa độ sai > 2 km**, app **không dùng** 417 điểm không tìm thấy.
  - Sau đó gộp trùng: 22 cặp cùng mã Wikidata/OSM, 2 cặp tên Anh/Việt.
- **Chi phí 17 vùng chưa có trong `chi_phi_vn.csv`** (`chi_phi_vung_them.csv`):
  - Phòng và ăn uống lấy **mức cao nhất** của các vùng đã có (đất liền, hoặc vùng đảo cho đảo). Khách sạn đặt ở tâm vùng. App hiện cảnh báo khi tuyến có vùng này.
  - Tàu ra đảo không có sân bay lấy mức cao trong các nguồn: Lý Sơn 237.000 đ/người/lượt (plo.vn), Cát Bà 350.000 đ/người/lượt (sunparadiseland.com).
  - Khí hậu lấy từ `khi_hau_vung_thang.csv` (ERA5, tâm vùng). Dự báo thời tiết lấy tại khách sạn trung tâm.
- **Hiểu câu:** thêm 16 vùng vào phần luật khớp địa danh (`DIEM_THEM`), không đưa vào đặc trưng của mô hình gán nhãn nên không cần train lại. "Sài Gòn" ánh xạ sang `tphcm`. Thứ tự tuyến ("từ Cần Thơ lên Châu Đốc rồi Hà Tiên") đọc đúng.
- **Hướng 2:** vector cho các điểm mới dùng cùng mô hình (PhoBERT ba_vung_v2). Tài liệu gồm tên, loại và tối đa 40 câu tập train. Sau rà soát tay và làm sạch: 654 điểm, trong đó 498 có câu, 156 chỉ có tên + loại.

**Hạn chế:**
- **Giá vé phần lớn là ước lượng:** 631/654 điểm mới. Tạm tính P75 (ví dụ chùa 50.000 đ, thiên nhiên 250.000 đ) thường cao hơn thực tế, nên lịch có thể bỏ bớt điểm vì tưởng thiếu tiền. Ngân sách vẫn không bị vượt.
- **Giờ mở cửa có nguồn chỉ có ở 29/654 điểm mới**; thời lượng tham quan đều là ước lượng theo nhóm.
- **Bỏ 417 điểm có thể đúng nhưng chưa kiểm được**, trong đó 70 điểm có ≥ 20 lượt tour. Danh sách ở `results/app_toan_quoc_diem_can_xem_tay.csv`; cột `ra_soat_tay` ghi kết quả rà soát tay bên dưới. Vùng nhỏ còn rất ít điểm (Cà Mau 2, Lý Sơn 3, Tây Bắc 4, Mộc Châu 4, Tây Ninh 5). Tuyến nhiều vùng không giao cho vùng nào quá ceil(n/3) ngày; nếu vẫn còn ngày trống (ví dụ đi một mình Cà Mau 2 ngày) thì app cảnh báo và gợi ý bớt ngày hoặc ghép vùng lân cận.
- **Rà soát tay 80 điểm ≥ 16 lượt tour** (`xu_ly/ra_soat_tay_app.py` → `data_vn/toan_quoc/ra_soat_tay_app.csv`). Lý do bị loại chủ yếu là tên trong tour khác tên chính thức. Người rà soát đặt tên chính thức để tra, ví dụ "Tháp Bà" → "Tháp Bà Ponagar", "Notre Dame" → "Nhà thờ Đức Bà Sài Gòn", "Chùa Đất Sét" → "Bửu Sơn Tự". Tọa độ vẫn chỉ lấy từ Wikidata/OSM với cùng quy tắc khớp tên.
  - **Lấy lại 32 điểm**, có 11 điểm gộp trùng khóa, ví dụ 3 bản "Fansipan" và "Đèo Thung Khe" = "Đèo Đá Trắng". App tăng từ 676 lên **697 điểm mới**. Nha Trang có thêm Tháp Bà Ponagar, Chợ Đầm, Nhà thờ Núi, Viện Hải dương học, Tháp Trầm Hương. Sa Pa có thêm Mường Hoa, Fansipan, Thác Tiên Sa.
  - Vài điểm có tọa độ tour sai vùng hẳn và đã sửa về vùng đúng: Miếu Bà Chúa Xứ ghi vùng TP.HCM/Cần Thơ → Núi Sam (Châu Đốc); Hồ Cốc ghi Quận 1 → Vũng Tàu.
  - Có 4 điểm OSM khớp đúng tên nhưng loại hình nằm ngoài danh sách mặc định. Người rà soát đã xem và chấp nhận riêng từng điểm: Chợ Đầm (shop=mall), Viện Hải dương học (research_institute), Tháp Trầm Hương và Thiền viện Hộ Quốc (building).
  - Hai tên tra quá ngắn đã khớp nhầm ("Gò Kén" → một con mương, "Điệp Sơn" → một tác phẩm), nên đã bỏ hai tên này và để hai điểm đó tiếp tục bị loại.
  - **Bỏ hẳn 12 điểm** vì là tên chung hoặc tên khu vực: "Vườn Nho", "Chùa Khmer", "Mũi Né Phan Thiết", "Lào Cai Sapa", "Thiền Viện Trúc Lâm" (ghi Hà Nội)…
  - **36 điểm không có trên Wikidata (P625) / OSM theo tên → tìm bằng 2 nguồn độc lập (27/10/2026).** Tọa độ tour cũ của các điểm này đều chép từ **1 bản ghi Overture nguồn Meta** (trang do người dùng tạo), nhiều bản đặt sai: Đồi Cát Bay lệch 9,6 km, Nhà thờ Tắc Sậy 7,7 km, Bãi Đá Ông Địa 3,9 km, Con Sẻ Tre 3,2 km; "Công Viên Phù Đổng Nha Trang" nằm ở Cam Ranh. Vì vậy không dùng một nguồn.
    - `xu_ly/tim_toa_do_con_thieu.py` gom ứng viên từ 3 nguồn mở: Overture bản đầy đủ đã tải (bỏ loại hình thương mại), Nominatim theo phần tên riêng và tên khác (≤ 1 yêu cầu/giây), ảnh Wikimedia Commons có tọa độ. Ghép tự động bắt nhầm phường, đường, nhà nghỉ trùng chữ nên **người rà soát đối chiếu tay** (bảng `HAI_NGUON` trong `xu_ly/ra_soat_tay_app.py`, ghi mã OSM / tên file Commons / bản ghi Overture cho từng điểm).
    - Chỉ nhận khi **≥ 2 nguồn khác nhau cách nhau ≤ 1 km**. Lấy được **16 điểm** (14 điểm sau gộp 3 bản Mỹ Khánh): Bến Ninh Kiều, Đồi Cát Bay Mũi Né, Bò Sữa Long Thành, Nhà thờ Tắc Sậy (Mộ Cha Diệp), Chợ Cốc Lếu, Sunset Sanato, Làng du lịch Mỹ Khánh, Thị trấn Địa Trung Hải (Sunset Town), Làng Chài Mũi Né, Chùa Linh Phong (Chùa Ông Núi), Con Sẻ Tre, Bãi Đá Ông Địa, Làng Chài Xưa, Chùa Từ Vân (chùa ốc Cam Ranh).
    - **Vẫn bỏ 20 điểm** vì chỉ có 1 bản ghi Overture (Meta) hoặc không có ứng viên: Chợ Tình Sa Pa (sự kiện tối thứ Bảy, không có địa điểm cố định), Công Viên Phù Đổng, Làng Hoa Vạn Thành, Thung Lũng Mận Nà Ka, Chùa Một Mái, Chợ Đêm Sa Pa, Chùa Gò (mơ hồ: chùa Gò TP.HCM hay chùa Gò Kén Tây Ninh), Đảo Điệp Sơn (cảng ra đảo thuộc Khánh Hòa), Suối Hoa Lan, Cầu Kính Tình Yêu, Bãi Nồm, Quảng Trường Quy Nhơn, Hồ Kỳ Lân, Typhoon Water Park, Chùa Chén Kiểu, Chợ Đêm Tuy Hòa, Chợ Đêm Cà Mau, Đền Đôi Cô, Đồi Cát Quang Phú, Hồ Suối Chiếu. Overpass API (OSM) quá tải (502/504) trong lúc làm nên chưa tra được theo biểu thức tên; có thể chạy lại `tim_toa_do_con_thieu.py` khi máy chủ rảnh. → Đã tra lại qua Overpass ở mục 65.
    - Bỏ thêm 2 bản trùng phát hiện khi đánh dấu điểm đi tàu: "Vinpearl Land" (= VinWonders Nha Trang, tọa độ Wikidata nằm ngoài biển) và "Hòn Thơm Phú Quốc" (= Hòn Thơm).
  - 3 vùng Đà Nẵng – Hội An, Huế không đổi: 156 dòng đầu, khối ma trận cùng ngày và trần km giống hệt bản trước.
- **Làm sạch dữ liệu app (26/10/2026, `lam_sach` trong `xu_ly/tao_dia_diem_toan_quoc_app.py`).** Từ 697 xuống **654 điểm mới**, tổng 810 điểm. Mọi quyết định dựa trên loại thực thể Wikidata/OSM đã xác nhận tọa độ, không dựa trên tên:
  - **Bỏ 33 điểm không phải điểm tham quan.** Gồm đơn vị hành chính hoặc đô thị ("Mộc Châu Sơn La" là place=city; "Long Hải", "Bãi Cháy", "Đông Nam" là xã/phường), khách sạn trùng tên ("Mekong River", "Thành Nam") và cả vùng đồng bằng ("Red River Delta", "Đồng Tháp Mười").
    - Có Wikidata thì xét theo mô tả Wikidata, vì tọa độ ưu tiên Wikidata. OSM ghi rõ là điểm tham quan thì giữ, ví dụ Hang Múa bị Wikidata khớp nhầm khách sạn trùng tên. Làng, bản, buôn luôn giữ.
  - **Vùng đảo:** bỏ điểm nằm sau khoảng trống > 15 km tính từ cụm điểm của đảo. Lý Sơn bỏ 4 điểm đất liền Quảng Ngãi (Khu Chứng Tích Sơn Mỹ, Bãi biển Mỹ Khê…). Phú Quốc bỏ quần đảo Nam Du. Cát Bà bỏ Quan Lạn.
  - **19 tên tiếng Anh đổi sang tên tiếng Việt có nguồn** (nhãn vi trên Wikidata, `name:vi`/`name` trên OSM): "Hỏa Lò Prison" → "Nhà tù Hỏa Lò", "Long Bien Bridge" → "Cầu Long Biên", "Cu Chi Tunnels" → "Địa đạo Củ Chi"…
  - **Đổi nhóm 79 điểm.**
    - Lý do: luật đoán nhóm theo tên của tour mặc định là "Di tích lịch sử" khi không đoán được, nên Đèo Mã Pì Lèng, Thác Bản Giốc, Hang Sơn Đoòng, Vịnh Hạ Long đều thành di tích.
    - Cách sửa: dùng tiền tố tên có dấu theo quy ước của 156 điểm (sông, hồ, biển → Thiên nhiên; làng, bản, cầu → công trình). Không có tiền tố thì dùng nhãn mô hình `the_p_*` khi xác suất ≥ 0,5.
  - **Trần km/ngày** trước đây tính trên tọa độ gốc chưa xác nhận, nên Cà Mau ra 1.351 km, Tây Bắc 561 km. Giờ chỉ lấy ngày tour mà mọi điểm thuộc app và cùng vùng, rồi lấy P90.
    - Kết quả: Hà Nội 16 km, Sa Pa 48 km, Nha Trang 85 km.
    - Vùng có dưới 20 ngày tour thì dùng P90 gộp, là 75 km.
- **Đảo và điểm phải đi tàu (27/10/2026, `xu_ly/diem_can_tau.py` → `data_vn/toan_quoc/diem_can_tau.csv`).** Trước đây Hòn Mun, Bình Ba, các hòn quanh Phú Quốc, Hà Tiên, Côn Đảo… được tính như đi taxi tới tọa độ đảo.
  - Nhận diện bằng dữ liệu, không theo từng điểm: tuyến OSRM từ tâm vùng có bước phà; hoặc tọa độ cách đường ô tô gần nhất > 1 km kèm Wikidata P31 là đảo (hoặc tên Hòn/Đảo/Cù Lao/Cồn ở vùng có đảo, P31 không phải núi); hoặc cách đường > 5 km giữa vịnh ở vùng có đảo (Hang Sửng Sốt, Hang Luồn, vịnh Lan Hạ). Phà chỉ tính khi bản thân điểm là đảo, vì OSRM có thể chọn phà làm đường tắt (chùa, miếu Vũng Tàu). Điểm đi cáp treo đã gồm trong vé (VinWonders, Hòn Thơm) không tính tàu. 3 vùng cũ giữ nguyên (Cù Lao Chàm đã là tour cả ngày, giá gồm ca nô). Kết quả: **54 điểm**.
  - Quãng biển = max(phà OSRM, min(cách đường bộ, cách điểm đường bộ gần nhất cùng vùng)), ví dụ Hòn Mun 8,6 km, Đảo Bé 4,9 km (không phải 25 km tới đất liền).
  - Bộ lập lịch: chặng chạm đảo = taxi tới bờ + tàu 20 km/h + 20 phút chờ; **mỗi lượt tàu 300.000 đ/người** (mức cao: ca nô Cầu Đá – Hòn Mun ~300.000 đ, tàu 250.000 đ theo vinwonders.com; ca nô Bình Ba 100.000 đ, tàu gỗ 25.000–40.000 đ theo vnexpress.net 12/4/2022), nên ngân sách không bị vượt. Phải rời đảo trước **16:00** (chuyến về cuối ~16:00–16:30, vnexpress.net). Lịch ghi "taxi + tàu / ca nô" và tiền tàu riêng.
  - An toàn: điểm phải đi tàu dùng cùng quy tắc biển động / mùa bão như Cù Lao Chàm. **Khách quốc tế không được xếp Đảo Bình Ba** (đảo quân sự, vnexpress.net).
- **Sửa thêm dữ liệu (27/10/2026):**
  - **Chợ đêm** chưa có giờ có nguồn từng lấy giờ chung của nhóm chợ (06:00–18:00), nên Chợ Đêm Nha Trang bị xếp 12:15, Chợ Đêm Dinh Cậu 08:39. Giờ lấy theo chợ đêm trong 156 điểm rà tay (17:00–23:00).
  - **31 cầu giao thông** (Wikidata P31 chỉ là cầu / cầu đường bộ / cầu dây văng…: Cầu Trần Phú, Rạch Miễu, Bãi Cháy, Thị Nại…) được đánh dấu "chỉ đi qua" như cột `chi_di_qua` ở 3 vùng. Cầu Thê Húc (cầu đi bộ) và Cầu Long Biên (cầu đường sắt lịch sử) vẫn là điểm tham quan.
  - **Gộp tên có đuôi tên vùng** trùng điểm khác cùng vùng ≤ 2 km ("Bãi Sao Phú Quốc" = "Bãi Sao").
  - Sau các bước trên: **819 điểm** (156 + 663), 30 vùng mới.
- **Giá / giờ có nguồn cho điểm hay được chọn (30/10/2026).** Thêm 12 điểm vào `data_vn/toan_quoc/gia_gio_tra_web.csv` (mỗi dòng có URL, loại nguồn, ngày): Tháp Bà Ponagar 30.000 đ (NQ 20/2022/NQ-HĐND Khánh Hòa), Chùa Long Sơn / Chùa Linh Phước / Chùa Một Cột / Quảng trường Lâm Viên miễn phí, Tràng An 300.000 đ (gồm đò, Báo Văn Hóa 2026), Chợ nổi Cái Răng 100.000 đ, Langbiang 170.000 đ (vé + jeep), cáp treo Hòn Thơm 850.000 đ, Fansipan 850.000 đ, Phong Nha 500.000 đ (vé + thuyền, nhóm 2 người), Hoa Yên 280.000 đ (cáp treo). Nguồn lệch nhau -> giá lấy mức cao, giờ lấy phần giao. App: giá có nguồn 21 -> 34 điểm, giờ có nguồn 29 -> 34.
  - Phát hiện: giá ước lượng theo **nhóm** làm nơi công cộng bị tính vé (Bãi biển Nha Trang, Đèo Ô Quy Hồ 250.000 đ theo P75 nhóm Thiên nhiên; Chợ Đà Lạt 75.000 đ). Giá đã xác minh theo từng loại chi tiết quá ít (1–2 điểm / loại) nên chưa suy được "loại này thường miễn phí"; cần tra nguồn tiếp cho các điểm còn lại.
- **Giao diện (30/10/2026):** khung tóm tắt dưới chỉ số ngân sách: (1) cam kết tổng chi ≤ ngân sách (ràng buộc cứng của bộ tối ưu) và số tiền dự phòng; (2) bao nhiêu điểm trong lịch có giá theo nguồn, bao nhiêu điểm đang tính mức cao (liệt kê); (3) các điểm đã tránh vì an toàn kèm lý do.
  - Sửa lỗi: quy tắc mùa bão / biển động ghi lý do bỏ của MỌI điểm vào `bat_buoc_bi_bo`, nên app báo "Không xếp được …" cả với điểm người dùng không chọn. Nay tách sang `tranh_an_toan`.
- **Sửa lỗi bộ lập lịch (26/10/2026):**
  - **Quán ăn gợi ý xa 8,6–9,2 km** (Huế, 3 trường hợp). Khi trong 3 km không còn quán chưa gợi ý, hàm nhảy sang quán chưa gợi ý trong 12 km. Giờ thử dùng lại quán đã gợi ý trong 3 km trước, và không gợi ý quán xa hơn 6 km; khi đó app ghi "ăn tại khu tham quan". Lịch tham quan của 3 vùng không đổi.
  - **An toàn đi đảo:** dự báo Open-Meteo không có số liệu sóng cho một số ngày, khi đó app bỏ qua quy tắc theo khí hậu và xếp Cù Lao Chàm vào tháng 11. Giờ nếu thiếu số liệu sóng mà tháng đó là mùa mưa bão thì không xếp điểm phải đi tàu.
  - Mẫu `DI_THUYEN` khớp nhầm "Bán đảo Sơn Trà" (đi đường bộ), đã sửa.
  - **27/10/2026 làm chặt 2 mục trước đây để mềm:**
    - **Tắm biển mùa mưa bão:** tháng có mức mưa ≥ 0,5 mà chưa có dự báo sóng thì không xếp bãi tắm (hệ số mưa ≤ 0,25 hoặc bãi biển) và điểm phải đi tàu, trừ khi người dùng bắt buộc. Trước chỉ giảm ưu tiên, nên Biển Cửa Đại vẫn vào tháng 10, Vịnh Lăng Cô tháng 11.
    - **Trần km/ngày cứng = 2 × P90** km của ngày tour thật (ngoài phần phạt mềm từ P90), bỏ qua khi có điểm bắt buộc. Ngày Phá Tam Giang 35 km > 2 × 17 không còn.
  - Phép thử hồi quy đạt 15/15. AppTest với 6 câu (Nha Trang, Hà Nội – Sa Pa, Quy Nhơn – Lý Sơn và 3 câu 3 vùng) không lỗi.
- **Chi phí 17 vùng không phải giá thật của vùng** (mức cao nhất của các vùng khác). Giá phòng của 15 vùng cũ vốn cũng là ước lượng của tác giả.
- **Tọa độ đã sửa không có trong ma trận OSRM**, nên km dùng chim bay × hệ số vòng. Đặc trưng khoảng cách của mô hình hành vi vẫn tính theo tọa độ gốc của bộ dữ liệu. → Ma trận OSRM theo tọa độ app: đã làm ở mục 51.1; tọa độ gốc lệch vùng của bộ train: xem mục 65.
- **Chưa đánh giá lịch trình ở các vùng mới so với tour thật**; tham số bộ lập lịch vẫn là giá trị đã chọn trên tập B của 3 vùng. Hướng 2 cũng chưa đo ở các vùng mới. → Lịch trình: đã đánh giá ở mục 51.4; hướng 2 vẫn chỉ có câu người dùng 3 vùng.
- **Còn 13 tên không dấu**, chủ yếu là tên thương hiệu: Vinpearl Land, Grand World, Bitexco Financial Tower, Diamond Plaza…
- **Tàu ra đảo** dùng một mức giá cao chung (300.000 đ/người/lượt) và tốc độ 20 km/h cho mọi vùng; tour thật thường đi nhiều đảo trên cùng một ca nô thuê nên chi phí thật thấp hơn. Bến tàu không được mô hình riêng (tính từ điểm đường bộ gần nhất). → Tiền tàu theo chuyến (nhiều đảo một chuyến): đã sửa ở mục 51.2.
- **Cầu giao thông** xác định theo P31 Wikidata, nên một vài cầu có giá trị ngắm cảnh (Cầu Ánh Sao, Cầu Tình Yêu Hạ Long) cũng bị coi là "chỉ đi qua"; người dùng vẫn chọn được bằng câu nhập hoặc điểm bắt buộc.
- **Chưa có:** quán ăn gợi ý, khách sạn cụ thể, sân bay/ga đến – về cho vùng ngoài 3 vùng. → Quán ăn và khu ở từ OSM: đã làm ở mục 51.6; khách sạn cụ thể và sân bay/ga vẫn chưa có.

## 50. Lớp ngôn ngữ (LLM), thí nghiệm so sánh, bằng chứng AI (30/10/2026)

**Đã làm:**
- **`ung_dung/lop_llm.py` – LLM chỉ làm giao tiếp, không tự lập lịch.**
  - (1) *Sửa lịch bằng lời*: LLM dịch câu ("ngày 2 nhẹ hơn", "bỏ Hòn Mun, thêm Chợ Đầm") thành thao tác có cấu trúc theo lược đồ JSON (structured outputs): thêm bắt buộc, tránh, mức sở thích, nhịp, số điểm mỗi ngày, ngân sách. Tên địa điểm được khớp với cơ sở dữ liệu của tuyến (ngưỡng 0,85), tên bịa bị loại và báo lại. Lịch mới vẫn do `lap_tuyen` lập, nên ràng buộc giữ nguyên.
  - (2) *Giải thích lịch*: chỉ dùng dữ liệu có trong kết quả.
  - Backend: Claude qua SDK chính thức `anthropic` (mặc định claude-opus-5-5, effort thấp, fallbacks "default"), hoặc Ollama trên máy (OLLAMA_MODEL, mặc định qwen2.5:7b). Không có backend thì app ẩn chức năng.
  - **Chưa cài SDK, chưa có khóa nên chưa chạy với LLM thật.** Đã thử bằng câu trả lời giả lập: bỏ Hòn Mun, thêm Chợ Đầm và Tháp Bà, loại tên bịa, lịch vẫn trong ngân sách.
- **`ung_dung/danh_gia_llm.py` – thí nghiệm LLM tự lập lịch / hệ thống / kết hợp** trên 12 yêu cầu (có tháng mùa bão, ngân sách chặt, gia đình có trẻ nhỏ).
  - Cả ba nhánh chấm bằng cùng bộ kiểm tra trên dữ liệu app: điểm không có thật, vượt ngân sách (chi phí tính lại), sai giờ, không kịp di chuyển, mất an toàn, trùng điểm.
  - Nhánh hệ thống: 12/12 yêu cầu không có lỗi nào.
  - `--thu` (câu trả lời LLM giả lập) xác nhận bộ kiểm tra bắt được điểm bịa, đến trước giờ mở, ra đảo mùa bão, không kịp di chuyển.
  - **Chưa có số liệu nhánh LLM**, vì cần backend.
- **`results/bang_chung_ai.md`:** tổng hợp số liệu đã có để chứng minh phần học máy có tác dụng (NDCG@10 0,651 so với Markov 0,582 và phổ biến 0,442; Jaccard lịch 1 ngày +0,069, khoảng tin cậy 95% không chứa 0), nêu rõ chỗ mô hình không hơn mốc.
- **`results/kich_ban_thu_nguoi_dung.md`:** kịch bản thử với người thật (mỗi người dùng cả hai công cụ, thứ tự đảo cân bằng, 12–20 người), phiếu SUS và độ tin cậy, cách phân tích.
- **Dữ liệu:**
  - Thêm 8 giá có nguồn: Hàm Rồng 70.000 đ; Grand World, Dinh Cậu, Bãi Sao miễn phí; Vịnh Nha Trang 600.000 đ (tour 4 đảo); Ngườm Ngao 40.000 đ; Trà Sư 150.000 đ (vé + xuồng). Giá có nguồn trong app: 41 điểm.
  - Gộp trùng khi tên bỏ dấu, bỏ khoảng trắng giống nhau, và giữ tọa độ chính xác hơn: "Thác Yangbay" (Wikidata làm tròn về đúng tâm Nha Trang, lệch 30 km) gộp vào "Thác Yang Bay" (OSM).
- Kiểm thử hồi quy 15/15; AppTest 3 câu không lỗi.

**Hạn chế:**
- Chưa có kết quả thí nghiệm LLM và chưa thử với người dùng thật.
- Giá vé vẫn ước lượng ở 620/662 điểm mới.

## 51. Tối ưu theo thứ tự 1 → 6 (31/10/2026)

1. **Ma trận OSRM theo đúng tọa độ app** (`thu_thap/osrm_app.py` → `data_vn/toan_quoc/osrm_app/<vùng>.npz`). Tính cho 30 vùng mới, gồm cả điểm đã sửa tọa độ và vị trí khách sạn của vùng. Bộ lập lịch đọc ma trận này trước, nên chặng giữa các điểm và chặng từ/về khách sạn đều theo đường thật. Không thiếu tuyến nào. Ba vùng cũ giữ ma trận cũ.
2. **Tàu ra đảo tính theo chuyến:** lượt ra đảo và lượt về bờ mỗi lượt 300.000 đ/người; đảo sang đảo trong cùng chuyến chỉ tốn thời gian (khớp giá tour 4 đảo khoảng 600.000 đ). Nhãn "tàu / ca nô" dựa trên cờ chặng có đi tàu, không dựa trên tiền tàu.
3. **Thêm giá có nguồn:** đợt 30–31/10 thêm 33 điểm. Giá có nguồn trong app tăng từ 21 lên 52 điểm, giờ có nguồn lên 36. Đáng chú ý: Vinpearl Safari 850.000 đ (thông báo của đơn vị vận hành, 07/01/2026), Hang Thiên Đường 270.000 đ (trang Vườn quốc gia), Tòa Thánh Tây Ninh và Ghềnh Ráng miễn phí. Còn 609 điểm ước lượng.
4. **Đánh giá ở mức cả ứng dụng cho 30 vùng mới, không rò rỉ** (`danh_gia_toan_quoc_app.py`, `BoLapLichVN.dat_tap_toan_quoc`). Kết quả ở `results/danh_gia_toan_quoc_app.md`.
   - Tham số chọn trên B trùng giá trị đang dùng.
   - **Trên C, bỏ mô hình hành vi hay ma trận cùng ngày đều không đổi độ giống tour một cách có ý nghĩa.** Đây là hạn chế quan trọng của luận đề, cần trình bày thẳng.
5. **Lập lịch cả chuyến: không đưa vào app.** Trên tập C của 3 vùng, cách này kém hơn rõ (Jaccard −0,08*, ngày 0–1 điểm tăng từ 0% lên 20–25%). Ở 30 vùng mới, ngày 0–1 điểm của cách tham lam chỉ khoảng 5–7%.
6. **Quán ăn và khu ở từ OSM:**
   - *Quán ăn* (`thu_thap/quan_an_osm.py` → `ung_dung/quan_an_osm.csv`): 6.824 quán có tên trong 2 km quanh điểm app, 932 quán có giờ. Bộ lập lịch gợi ý quán gần (≤ 1,5 km) ở vùng chưa có quán rà tay, ghi "OpenStreetMap, chưa rà soát"; giờ hoặc giá không có thì ghi "chưa rõ". Không dùng Overture vì nhà hàng ở đó gần như chỉ có một nguồn là Meta.
   - *Khu ở* (`thu_thap/khu_o_osm.py` → `ung_dung/khu_o_osm.csv`): chọn chỗ ở OSM có nhiều chỗ ở khác trong 1 km và gần các điểm hay đi, trong 10 km quanh tâm 5 điểm nhiều tour nhất. Áp cho 15/17 vùng chưa có giá riêng; Cát Tiên và Mộc Châu ít chỗ ở trên OSM nên giữ tâm vùng.
   - Sửa trong quá trình làm: lần đầu, Mỹ Tho – Bến Tre chọn nhà khách ở TP.HCM, cách 57 km; Mai Châu trước đó đặt khách sạn ngay trên Đèo Thung Khe.

Kiểm thử hồi quy 15/15; AppTest 3 câu không lỗi.

## 14. Môi trường thực nghiệm
- Máy cá nhân: Intel i5-11400H, RAM 8 GB, GPU RTX 3050 4 GB. Seed cố định cho mọi lần chia và huấn luyện.
- Phần Việt Nam chạy trong `massive_steps/.venv` (scikit-learn, LightGBM, OR-Tools, pandas/pyarrow); mô hình nhúng câu (hướng 2) chạy trong `massive_steps/external/venv_sthgcn` (PyTorch 2.6 + CUDA, RTX 3050 4 GB, sentence-transformers 3.3.1). Mô hình tải về lưu tại `D:\DoAnTotNghiep\hf_cache`.

## 52. Bỏ phần LLM (30/10/2026)

- Theo yêu cầu, bỏ toàn bộ lớp mô hình ngôn ngữ lớn: `ung_dung/lop_llm.py` (sửa lịch bằng lời, giải thích lịch), `ung_dung/danh_gia_llm.py` và `results/danh_gia_llm.*` chuyển vào `_thung_rac/bo_llm_2026-10-30`. App không còn khung "Sửa lịch bằng lời". Mục 50 phần LLM chỉ còn giá trị lịch sử.
- Giữ bộ kiểm tra lỗi thực tế của lịch (điểm không có thật, vượt ngân sách, sai giờ, không kịp di chuyển, mất an toàn, trùng điểm) thành `ung_dung/kiem_tra_lich.py`, không phụ thuộc LLM, dùng cho kịch bản thử người dùng.
- Người dùng sửa lịch bằng các cách sẵn có: câu nhập (hiểu bằng `hieu_cau_ml.py`), điểm bắt buộc / tránh, mức sở thích.

## 53. Học từ hành vi người dùng trong app (30/10/2026)

**Đã làm (đường ống sẵn sàng, chờ dữ liệu thật):**
- App ghi thêm sự kiện `hien_goi_y_rieng` (các điểm đã hiện trong khung "Gợi ý riêng", kèm hạng, ghi 1 lần mỗi bộ gợi ý) để có cả điểm bị bỏ qua, không chỉ điểm được bấm "Thêm".
- `train/huong1_hanh_vi/tao_du_lieu_tu_app.py` chuyển sang bộ toàn quốc (mặc định): khớp (tên, vùng app) → `ma_dd` qua `dia_diem_app_toan_quoc.csv`; ra `du_lieu_train/toan_quoc/app/hanh_trinh_app.csv`, `luot_ghe_app.csv` (cùng cột với bộ gốc, cột `tap` chia theo mã phiên 60/20/20), `phan_hoi_app.csv`. Bản 3 vùng giữ bằng `--ba-vung`. 6 điểm app chưa có trong bộ toàn quốc (`ma_dd = -1`) không vào hành trình.
- `train_hanh_vi_toan_quoc.py --app`: ghép lịch đã chốt trong app vào dữ liệu train mô hình gợi ý điểm tiếp theo; kết quả ghi `*_co_app`, không đè số liệu đã báo cáo.
- `train/huong1_hanh_vi/train_phan_hoi_app.py` – **mô hình phản hồi**: mỗi lần hiển thị (lịch trình / gợi ý riêng) là một nhóm xếp hạng; nhãn 3 Thích/Thêm, 2 nằm trong lịch đã chốt, 1 hiện nhưng không phản ứng, 0 Không thích/Đổi. 15 đặc trưng (`ca_nhan_hoa.dac_trung_phan_hoi`, dùng chung với app) tính từ hồ sơ **chỉ gồm phản hồi trước lần hiển thị** (phát lại sự kiện theo thứ tự). Chia theo người A/B/C; mốc: thứ tự app đã hiện, công thức cá nhân hóa hiện tại, phổ biến; NDCG@5 + bootstrap.
- App chỉ dùng mô hình (xếp lại khung gợi ý riêng) khi `models/phan_hoi_app.json` có `dung_trong_app = true`: dữ liệu thật, ≥ 30 phiên ở C, hơn công thức hiện tại có ý nghĩa. Hiện chưa có file → app dùng công thức cũ.
- `train/huong1_hanh_vi/mo_phong_nhat_ky_app.py`: sinh nhật ký giả (400 phiên) **chỉ để kiểm tra đường ống**. Đã chạy hết chuỗi mô phỏng → chuyển dữ liệu → train → app; không báo cáo số liệu mô phỏng (sở thích ẩn đặt trong cùng không gian nhúng với đặc trưng nên kết quả lạc quan).

**Hạn chế:**
- Nhật ký thật hiện chỉ có 10 phiên có sự kiện (phần lớn là chạy thử) → **chưa train được**; cần khoảng 300–500 phiên có phản hồi.
- Phản hồi chỉ có trên điểm app đã hiện (thiên lệch hiển thị); mới khử một phần bằng đặc trưng vị trí, chưa chèn ngẫu nhiên điểm ngoài top.
- Giờ trong lịch app là giờ dự kiến, không phải giờ đi thật; mã phiên không nối được các lần quay lại trừ khi người dùng bật "ghi nhớ sở thích".

## 54. Thí nghiệm bán thực cho mô hình phản hồi (30/10/2026)

- Chưa có người dùng thật đủ nhiều → sinh nhật ký app **bán thực** (`train/huong1_hanh_vi/mo_phong_ban_thuc.py`,
  dữ liệu `du_lieu_train/toan_quoc/ban_thuc/`, báo cáo `results/phan_hoi_ban_thuc.md`). Sở thích lấy từ điểm người thật đã
  ghé (hành trình tập B/C); cách bấm theo mô hình click đã công bố (Joachims và cộng sự 2017; Oosterhuis & de Rijke 2018).
- **Không phải dữ liệu người dùng thật**, không thay buổi thử người dùng; mô hình học từ đó không bật trong app.
- Giả định không có nguồn: tỉ lệ Không thích (0,2), tỉ lệ chốt (0,75), lịch ban đầu theo phổ biến → đã chạy độ nhạy.
- Mô hình click công bố cho tìm kiếm web, có thể khác hành vi trong app du lịch; 77 % "người" là hành trình tour nên
  sở thích thiên về điểm nổi tiếng.
- Phát hiện: chấm theo sở thích thật, công thức Rocchio + Beta hiện tại kém xếp theo phổ biến ở 9/10 cấu hình → nếu
  dữ liệu thật xác nhận, nên trộn độ phổ biến vào công thức (hoặc dùng mô hình phản hồi).

## 55. Trang Khám phá – gợi ý kiểu Shopee / YouTube (30/10/2026)

- Thẻ đầu tiên của app: gõ điều muốn ("tôi muốn đi biển") → 6 điểm đến hợp nhất (nhúng câu PhoBERT + TF-IDF trên mô tả
  địa điểm, điểm vùng = trung bình 3 địa điểm khớp nhất; bỏ reranker cho nhanh) → thẻ địa điểm có nút Lưu →
  "Dành cho bạn", "Vì bạn đã lưu X", "Được ghé nhiều nhất" → lập lịch với các điểm đã lưu (bắt buộc ghé, không vượt ngân sách).
- **Chưa có tập đánh giá cho tìm điểm đến theo câu** (không có nhãn "câu → vùng đúng"); chỉ kiểm tra bằng mắt vài câu.
  Không có máy chủ nhúng câu thì chỉ còn TF-IDF và kết quả kém rõ ("đi biển" ra cả Sa Pa) – app hiện cảnh báo.
  → Tập đánh giá: đã có ở mục 57; dự phòng khi không có máy chủ: mô hình chưng cất chạy CPU ở mục 63 – 64.
  Thử cộng điểm theo nhãn biển / núi của mô hình hiểu câu: làm kết quả "núi" tệ hơn (regex tên) → không dùng.
- "Người đến đây cũng đi" = lọc cộng tác item-to-item trên hành trình thật (results/lien_quan.md): P(j|i) hơn phổ biến
  rõ trên C; LightGBM và nhúng mô tả không hơn có ý nghĩa → app dùng P(j|i). "Đi cùng" phản ánh tuyến tour nhiều hơn
  sở thích cá nhân (77 % hành trình là tour).
- "Dành cho bạn" = log hệ số hồ sơ + 0,5 · z(log phổ biến): trọng số 0,5 **đặt tay** dựa trên phát hiện ở §54, chưa
  chọn trên dữ liệu – chờ dữ liệu thật (sự kiện hien_kham_pha / luu / bo_luu đã được ghi và đưa vào train_phan_hoi_app.py).
- Ảnh: Wikimedia Commons có giấy phép mở (ghi tác giả, giấy phép, link) – chỉ 208/818 điểm có ảnh.
- Chi phí tham khảo trên thẻ vùng lấy từ bảng chi phí vùng của app (ks 3 sao, ăn trung bình), không phải giá đặt phòng thật.

## 56. "Nên đi đâu vào tháng này" trên trang Khám phá (30/10/2026)

- Dùng mô hình gợi ý vùng đã train (`train/huong1_hanh_vi/train_goi_y_vung.py`, `results/goi_y_vung.md`): LightGBM xếp 33 vùng
  theo tháng đi, kiểu chuyến đi (Cặp đôi / Gia đình / Bạn bè / Một mình / Công tác), khí hậu tháng. Trường hợp app
  (lần đầu, chưa biết vùng đã đến) trên C: NDCG@10 0,491 so với phổ biến 0,405, phổ biến theo kiểu chuyến đi 0,436.
- Tách phần tính đặc trưng thành `dac_trung_mot` / `dac_trung_tinh` dùng chung cho train và app; train lại cho mô hình
  và bảng kết quả **giống hệt từng byte** bản cũ. App dùng thống kê từ tập A như lúc đánh giá trên C.
- Hạn chế: dữ liệu chủ yếu khách TripAdvisor (nhiều khách quốc tế) → thiên về vùng khách quốc tế hay đến; khí hậu
  gần như không thêm độ chính xác (bản không khí hậu 0,490) nên mô hình **vẫn gợi ý vùng đang mùa mưa nếu nhiều người
  vẫn đi** (vd Nha Trang tháng 11) – app hiện cảnh báo mùa mưa từ dữ liệu khí hậu thay vì giấu. Hai vùng Đà Nẵng và
  Hội An của mô hình gộp thành một vùng app (lấy điểm cao hơn). Lý do hiển thị ("nhiều gia đình chọn", "khô ráo") lấy
  trực tiếp từ đặc trưng, không phải giải thích của mô hình.

## 57. Tối ưu hai mô hình trang Khám phá (30/10/2026)

**"Dành cho bạn"** (`train/huong1_hanh_vi/chon_tron_pho_bien.py`, `results/tron_pho_bien.md`): trọng số trộn phổ biến λ chọn
trên B dữ liệu bán thực = 16 (thay 0,5 đặt tay). Trên C: λ = 0,5 cũ kém rõ (−0,148 NDCG@8); hồ sơ Rocchio và cả lọc cộng
tác từ điểm đã thích **không hơn** xếp theo phổ biến, kể cả nhóm người chụp ảnh cá nhân → app giờ gần như xếp theo phổ
biến, hồ sơ chỉ phân định khi ngang nhau; nhãn "hợp gu bạn" chỉ hiện khi hồ sơ có bằng chứng ("giống X bạn đã thích").
Hạn chế: dữ liệu bán thực, 77 % là tour → thiên phổ biến; cần kiểm lại khi có người dùng thật.

**Tìm điểm đến theo câu** (`train/huong2_cosine/danh_gia_tim_vung.py`, `results/tim_vung.md`): lần đầu có tập đánh giá – câu mô
tả tour thật (đã che tên điểm + tên vùng / bí danh, bỏ câu gần trùng câu train). Cấu hình thắng trên câu dài (a = 0,5, K = 1)
làm hỏng câu ý định ("tôi muốn đi biển" → Sa Pa); trên câu ngắn 5–8 từ, cấu hình chọn trên val không hơn app có ý nghĩa
→ **giữ cấu hình app** (a = 0,7, K = 3, λ = 0). Bài học: câu tour ≠ câu người dùng; cần câu người dùng thật có nhãn.

## 58. Sở thích người dùng chọn + hiển thị "✓ Hợp sở thích" (30/10/2026)

- Bước "⭐ Bạn thích gì?" (12 chủ đề) ở đầu trang Khám phá. Bằng chứng "hợp sở thích" = **nhãn chủ đề thật** của địa điểm
  (`dia_diem_day_du.csv`, cột `the`, 812/818 điểm app) cộng nhãn suy từ nhóm app khi nhóm rõ nghĩa (Di tích → Lịch sử, di tích;
  Chùa → Tâm linh; Bảo tàng; Chợ; Vui chơi) – 13 điểm nhóm "Di tích lịch sử" thiếu nhãn gốc.
- Thẻ vùng: "✓ Hợp sở thích: 15 điểm biển, đảo · 3 điểm lịch sử"; thẻ điểm và điểm trong lịch: "✓ Hợp sở thích: Biển, đảo";
  lịch trình: "5/8 điểm trong lịch hợp sở thích của bạn". Sở thích đưa vào bộ lập lịch qua nhóm ưu tiên + thẻ biển / núi.
- Thay đổi XẾP HẠNG do sở thích là **luật, chưa đánh giá**: vùng theo tháng giữ thứ tự mô hình nhưng đưa lên trước vùng có
  ≥ 5 điểm mang nhãn đã chọn, hoặc ≥ 20 % số điểm (tối thiểu 3). (Bản đầu chỉ dùng tỉ lệ ≥ 20 % → loại Đà Nẵng – Hội An khi
  chọn Biển: 9 điểm biển / 86 điểm = 10 %; người dùng phát hiện, đã sửa 30/10/2026.) danh sách điểm đưa tối đa 5 điểm mang nhãn đã chọn lên trước (nhiều nhãn trùng
  trước, rồi phổ biến). Lọc theo nhãn người dùng tự chọn đúng theo định nghĩa, nhưng chưa đo người dùng có hài lòng hơn không
  → hỏi trong buổi thử người dùng. Nhãn chủ đề do quy trình gán tự động (`the_nguon`) – có thể sai lẻ tẻ.

## 59. Dọn dẹp và tổ chức lại project (30/10/2026)

- Chuyển vào `_thung_rac/don_dep_2026-10-30/` (khôi phục được, danh sách trong `DANH_SACH.txt`): 8 mô hình nhúng thử nghiệm
  (PhoBERT v1, ba_vung_B/C/C_KS, toan_quoc_B/C, e5, e5_toan_quoc), mô hình Colab (`mo_hinh_cosine` trùng mã băm với
  `models/nhung_phobert_ba_vung_v2`), bộ nhớ đệm (`__pycache__`, `catboost_info`, `checkpoints`, `results/_diem_cosine`)
  và nhật ký chạy thử `hanh_vi.db` (app tạo nhật ký mới khi người dùng đồng ý). 10,7 GB → 924 MB. Dữ liệu gốc giữ nguyên.
- Script train / đánh giá gom vào `train/` (`huong1_hanh_vi`, `huong2_cosine`, `colab`, `danh_gia_app`); script tạo dữ liệu
  app chuyển sang `xu_ly/`. Đã kiểm tra: app chạy đủ luồng, 15/15 phép thử, 121/125 script nạp được (4 còn lại: script
  Colab cần môi trường Colab / GPU, demo cần máy chủ nhúng – không do dời file); `train_goi_y_vung.py`, `danh_gia_tim_vung.py`
  cho kết quả giống hệt trước khi dời.
- Phát hiện khi kiểm tra: `danh_gia_lien_quan.py` cho LightGBM khác nhau giữa các lần chạy (thứ tự `set` chuỗi đổi theo
  PYTHONHASHSEED) → đã sắp xếp cố định + `deterministic=True`. Kết luận không đổi (LightGBM +0,005, không ý nghĩa; app dùng P(j|i)).
  Các script cũ khác có thể có cùng vấn đề – chưa rà soát hết.

## 60. Tách dữ liệu train ra `du_lieu_train/` (30/10/2026)

- Chuyển từ `data_vn/` sang `du_lieu_train/`: `ba_vung/`, `tour_vn/`, `tour_vn2/`, hành trình YFCC 6 thành phố (`yfcc/`), và
  trong `toan_quoc/`: `hanh_trinh.csv`, `luot_ghe.csv`, `luot_ghe_gio_tour.csv`, `chuoi_vung_tripadvisor.csv`,
  `cau_mo_ta.jsonl`, `tai_lieu_dia_diem.jsonl`, `ban_thuc/`. `data_vn/` còn dữ liệu app tra cứu + thô / trung gian.
- Sửa đường dẫn trong 40 file (thêm `TQ_TRAIN`, `RA_TRAIN`, `D_TRAIN`; hàm `doc()` của 2 script xử lý tìm ở `du_lieu_train`
  trước). Kiểm tra: không còn chỗ nào trỏ vị trí cũ (quét tĩnh); app chạy đủ luồng, mở đúng 102 file như trước (7 file nay ở
  `du_lieu_train`); 15/15 phép thử; 122/125 script nạp được (3 script Colab cần môi trường Colab); chạy lại
  `train_goi_y_vung.py`, `danh_gia_lien_quan.py`, `chon_tron_pho_bien.py`, `danh_gia_tim_vung.py` → kết quả **giống hệt**;
  `train_phan_hoi_app.py --ban-thuc` → cùng số (0,858 / 0,878).
- Sửa kèm: 10 docstring có `train\huong…` một gạch (cảnh báo `\h` từ lần tổ chức lại trước).
- Lưu ý: app vẫn đọc 7 file trong `du_lieu_train/` để tính thống kê tập thể – đây là dữ liệu train được app dùng trực tiếp.

## 61. Hiển thị gợi ý theo hàng có lý do (31/10/2026)

- Bước 1: các hàng "🔎 Hợp với câu tìm", "👥 Vì bạn đã xem X", "⭐ Nhiều điểm đúng sở thích", "🔥 Tháng này nhiều người chọn".
  "Vì bạn đã xem X" dùng mô hình gợi ý vùng với đặc trưng *vùng trước* = X (trên C, nhóm có vùng trước: NDCG@10 0,501 so với
  phổ biến 0,334 – `results/goi_y_vung.md`). **Khác biệt:** mô hình học "vùng đã ĐẾN", app dùng "vùng đã XEM" – xấp xỉ, chưa
  đánh giá trên hành vi app. Số "N du khách đến X cũng đến đây" = số người tập A đến cả 2 vùng (vùng gộp: lấy cặp lớn nhất).
- Bước 2: hàng "👥 Vì bạn chọn X" (P(j|i), `results/lien_quan.md`) hiện ngay khi chọn một điểm, kèm "N lịch trình có cả 2
  điểm"; "🔥 có trong N ngày tour" = số ngày tour có điểm đó; "🧭 Đi thêm nơi khác" (mô hình vùng, vùng trước = nơi đang
  xem) → thêm vùng vào tuyến.
- Bước 4: "➕ Gợi ý thêm cho lịch này" = tổng P(j|i) từ các điểm đang có trong lịch, nút thêm thẳng vào lịch.
- Mọi nhãn lý do lấy từ số liệu thật (đếm, nhãn chủ đề, khí hậu), không phải câu giải thích do mô hình sinh. Thứ tự các hàng
  và số thẻ mỗi hàng là thiết kế giao diện, chưa đo hiệu quả với người dùng.
- Sửa lỗi kèm theo: sở thích / tháng / "đi cùng ai" bị mất khi sang bước khác (Streamlit xoá trạng thái ô nhập không hiển
  thị) → lưu ở khoá riêng; thông báo (toast) gọi ngay trước khi chạy lại trang bị mất → hiện ở lần chạy sau.

## 62. Ảnh địa điểm bị gắn nhầm và giao diện web mới (04/11/2026)

- **Lỗi đã sửa:** `KhamPha._anh` (ung_dung/kham_pha.py) ghép ảnh Wikimedia Commons theo cột `ma_dd` của
  `commons_anh.csv`, nhưng mã này là mã CŨ trước khi đánh số lại địa điểm (bước tạo dữ liệu đã ghi chú phải gán lại theo
  tọa độ) → nhiều địa điểm hiện ảnh của nơi khác (vd Chợ nổi Cái Răng mang ảnh Lăng Bác, Phú Quốc mang ảnh Hà Nội). Bản
  Streamlit cũng bị.
- **Cách sửa:** ghép theo TỌA ĐỘ (≤ 1 km, ≤ 2 km với công viên / thiên nhiên) và CHỈ nhận ảnh có tên tệp trùng ≥ 2 từ
  riêng với tên địa điểm (bỏ từ chung: chùa, chợ, biển, Hà Nội …). Lấy ảnh gần nhất không lọc tên cho nhiều ảnh không liên
  quan (món ăn, tòa nhà bên cạnh, ảnh sinh vật iNaturalist).
- **Hạn chế còn lại:** 155 / 818 địa điểm của app có ảnh (trước 257 nhưng nhiều ảnh sai); kiểm tra bằng mắt 25 ảnh ngẫu
  nhiên: ~20 đúng, vài ảnh lệch nhẹ (khớp nhầm một từ chung như “Bạch”, “Hòa Bình”). Địa điểm không có ảnh hiện nền màu +
  biểu tượng loại. Chưa có ảnh cho nơi chưa có ảnh Commons đặt tên rõ.
- **Giao diện mới** `web/` (ViteJS + React, FastAPI) dùng lại nguyên mô hình và bộ lập lịch của `ung_dung/`; số liệu đánh
  giá của các mô hình không đổi.

## 63. Tìm kiếm theo câu: mô hình chưng cất chạy CPU + câu gõ không dấu (04/11/2026)

- **Vấn đề:** (1) khi máy chủ PhoBERT không chạy, app chỉ so khớp TF-IDF – “tôi muốn đi biển” → Sa Pa (khớp “biển mây”);
  (2) câu gõ **không dấu** hỏng với mọi cách vì TF-IDF và PhoBERT đều học trên chữ có dấu (“toi muon di bien” → Hà Nội,
  TP.HCM).
- **Cách làm** (`train/huong2_cosine/chung_cat_tim_kiem.py`): chưng cất PhoBERT thành bộ mã hóa tuyến tính chạy CPU
  (TF-IDF từ có dấu + n-gram ký tự bỏ dấu → SVD 768 → Ridge sang vector PhoBERT), học trên 28.480 câu **tập train**;
  thêm TF-IDF **bỏ dấu cả hai phía**. Chọn (k, alpha, a, kiểu TF-IDF) trên val theo tiêu chí đặt trước: MRR trung bình
  câu có dấu + cùng câu bỏ dấu. Câu không dấu khi có PhoBERT: so trên val (chưng cất 0,462 > PhoBERT 0,451) → dùng
  chưng cất.
- **Kết quả test** (giao thức `danh_gia_tim_vung.py`, 362 câu tour ngắn, báo cáo một lần): app sau thay đổi – có PhoBERT,
  câu có dấu 0,429 (không đổi), câu không dấu **0,268 → 0,418**; không có PhoBERT, câu có dấu 0,418 → 0,416 (ngang),
  câu không dấu **0,250 → 0,418**. Chi tiết: `results/tim_kiem_chung_cat.md`.
- **Hạn chế:** thước đo là câu mô tả tour, không phải câu người dùng (chưa có tập câu người dùng toàn quốc có nhãn
  vùng); với câu có dấu, chưng cất chỉ ngang TF-IDF trên thước đo này (cải thiện thấy ở câu kiểu người dùng khi xem bằng
  mắt, ví dụ “tôi muốn đi biển”: TF-IDF Phú Yên, Sa Pa, Huế → chưng cất Phú Quốc, Nha Trang, Sa Pa) nhưng không có nhãn để
  khẳng định; “biển mây” (Sa Pa) vẫn lọt top 3 cho “toi muon di bien”.
- **Vận hành:** backend web tự bật máy chủ PhoBERT (nếu có `venv_sthgcn`), trong lúc chờ dùng mô hình chưng cất; bản
  Streamlit dùng chung logic qua `ung_dung/tim_kiem_cau.py`.

## 64. Kiểm chứng mô hình chưng cất trên câu người dùng thật (04/11/2026)

- `train/huong2_cosine/danh_gia_chung_cat_nguoi_dung.py`: 121 câu người dùng có nhãn địa điểm (dev 41 / test 80), 156 địa
  điểm app ba vùng, dùng chính lớp `ung_dung/tim_kiem_cau.py`; không chỉnh tham số trên tập này; không xếp hạng lại.
- **Test nDCG@5** – có dấu: TF-IDF cũ 0,623 · chưng cất 0,718 (+0,095 [+0,047; +0,148]) · PhoBERT 0,790. Không dấu:
  TF-IDF cũ 0,251 · PhoBERT 0,610 · chưng cất **0,674** (+0,065 [+0,020; +0,111] so với PhoBERT). App sau thay đổi:
  0,791 (có dấu) / 0,674 (không dấu). Chi tiết: `results/chung_cat_nguoi_dung.md`.
- Hạn chế: 80 câu, chỉ ba vùng; khi có máy chủ, câu có dấu vẫn cần PhoBERT (chưng cất kém 0,072).

## 65. Rà và khắc phục các hạn chế còn mở (04/11/2026)

Rà lại toàn bộ mục 1–64. Mỗi hạn chế sửa được đã được sửa hoặc thử theo đúng giao thức: chọn trên B, chỉ báo cáo trên C. Bản sửa không tốt hơn trên B thì không đưa vào, và ghi lại kết quả.

**Đã khắc phục:**
- **Ảnh địa điểm (mục 55, 62):** thêm ảnh **Wikidata P18** (`thu_thap/anh_wikidata_p18.py` → `data_vn/toan_quoc/anh_p18.csv`). Đây là ảnh do cộng đồng Wikidata chọn cho đúng thực thể, chỉ nhận giấy phép mở (CC / PD), ghi tác giả.
  - `KhamPha._anh` ưu tiên P18 trước ảnh Commons gần tọa độ.
  - Số điểm app có ảnh: **155 → 355 / 818**.
  - 443 điểm có mã Wikidata, 280 có P18, 279 có giấy phép mở.
- **Thiên lệch hiển thị trong dữ liệu phản hồi (mục 53):**
  - *Phát hiện:* giao diện web mới **không ghi lượt hiện** (chỉ bản Streamlit ghi), nên dữ liệu từ web thiếu hẳn nhãn âm. Đã sửa: backend ghi `hien_kham_pha` (kệ, hạng) mỗi lần một bộ thẻ được hiện.
  - *Khám phá ngẫu nhiên:* kệ "Được ghé nhiều nhất" có xác suất `EPS_KHAM_PHA` = 0,25 đặt ở ô cuối một điểm ngẫu nhiên đều trong vùng. Thẻ có nhãn "🎲 khám phá thêm", và sự kiện ghi `ngau_nhien = 1` + `xac_suat` để ước lượng không lệch (IPS) khi có dữ liệu thật.
  - 0,25 là lựa chọn thiết kế, chưa chọn trên dữ liệu.
  - Thử bằng CSDL tạm (`HANH_VI_DB`): 14/40 lần có ô ngẫu nhiên, mỗi lượt hiện được ghi kèm xác suất.
- **Kết quả phụ thuộc PYTHONHASHSEED (mục 59):** rà mọi script trong `train/`, `ung_dung/`, `xu_ly/`, `thu_vien/`.
  - Các vòng lặp trên `set` còn lại chỉ dùng để đếm, tính trung bình hoặc kiểm tra thuộc tập, nên không phụ thuộc thứ tự.
  - Mọi mô hình LightGBM / XGBoost / CatBoost đều có seed.
  - Không còn chỗ nào làm kết quả đổi giữa các lần chạy.
- **Đánh dấu "→ đã làm ở mục …"** cho các hạn chế cũ đã được giải quyết ở mục sau: ma trận OSRM theo tọa độ app (51.1), đánh giá lịch vùng mới (51.4), tiền tàu theo chuyến (51.2), quán ăn / khu ở (51.6), tập đánh giá tìm theo câu (57), dự phòng khi không có PhoBERT (63–64).

**Đã thử, không cải thiện, giữ bản cũ** (siêu tham số cố định đã chọn trên B, 3 seed, chỉ đổi khi hơn trên B quá 2 độ lệch chuẩn):
- **Nội dung PhoBERT thay TF-IDF trong mô hình gợi ý điểm tiếp theo (mục 43)** – `train/huong1_hanh_vi/thu_noi_dung_phobert.py`, `results/noi_dung_phobert.md`.
  - Vector PhoBERT cho cả 1.301 điểm, cùng tài liệu với TF-IDF (câu tour tập A + Wikipedia), lưu ở `models/vector_noi_dung_toan_quoc.npz`.
  - NDCG@10 trên B: TF-IDF 0,6376 · PhoBERT 0,6377 · TF-IDF + PhoBERT 0,6371, tức là ngang nhau.
  - Trên C, PhoBERT −0,004 [−0,009; +0,001] so với TF-IDF.
  - Kết luận: giới hạn không nằm ở cách biểu diễn nội dung. Phù hợp với mục 47: đặc trưng nội dung chỉ đóng góp ít so với hành vi tập thể.
- **Tọa độ lệch vùng của bộ train (mục 42.4: "Chùa Bái Đính Tràng An" ở Hà Nội, "Hồ Gươm Hồ Hoàn Kiếm" gắn Ninh Bình).**
  - Quét có hệ thống: 24 điểm gần vùng khác hơn vùng được gán ≥ 30 km (185 / 23.759 lượt tour, 0,8 %). 20 điểm trong số đó có tọa độ không được Wikidata/OSM xác nhận.
  - Thử coi khoảng cách tới 20 điểm này là thiếu (NaN): NDCG@10 trên B giảm (0,6339). Trên C −0,004 [−0,006; −0,002], kém hơn có ý nghĩa.
  - Lý do: tọa độ "sai" vẫn mang thông tin, vì phần lớn là ngày tour liên tỉnh (Hà Nội – Ninh Bình, TP.HCM – Mỹ Tho), và điểm thật sự được ghé ở thành phố xuất phát.
  - Không sửa bộ train. App không dùng 20 điểm này (chưa xác nhận tọa độ, mục 49).
- **Giờ tour lấy nhầm mốc của hoạt động trước (mục 42.3)** – `train/huong1_hanh_vi/thu_gio_tour.py`, `results/gio_tour_sua.md`.
  - Cách sửa: bỏ mốc giờ khi giữa mốc giờ và tên điểm có tên một điểm khác của cùng ngày.
  - Cách này bỏ 20 % nhãn giờ (3.877 → 3.111 lượt).
  - NDCG@10 trên B: 0,6339 so với 0,6376.
  - Giữ cách cũ; bản sửa để dưới cờ `BO_MOC_DIEM_KHAC = False` trong `xu_ly/lam_giau_dia_diem.py`.
- **Tra lại 20 điểm còn thiếu tọa độ qua Overpass (mục 49)** – `xu_ly/tim_toa_do_con_thieu.py --overpass`.
  - Tìm theo tên riêng, không phân biệt dấu, trong bán kính ≤ 25 km quanh tâm vùng.
  - **Không thêm được điểm nào.** OSM không có các điểm này; tên chỉ khớp "Sa Pa", "Kinh Gò Kén", bến phà Đảo Hoa Lan…
  - Bằng chứng thêm cho quy tắc "≥ 2 nguồn": Overture (Meta) đặt "Suối Hoa Lan" giữa TP Nha Trang, trong khi OSM có bến phà Khu du lịch Đảo Hoa Lan cách ~17 km.
  - Tổng vẫn 16/36. Kết quả chi tiết: `data_vn/toan_quoc/ung_vien_toa_do_con_thieu_overpass.csv`.
- **Cầu ngắm cảnh (mục 49):** sau bước Wikidata P31, `xu_ly/tao_dia_diem_toan_quoc_app.py` đối chiếu thêm thẻ OSM của đường cầu (highway=pedestrian/footway/path hoặc tourism=attraction/viewpoint, Overpass có chờ lùi + máy chủ dự phòng). 1 cầu được giữ là điểm tham quan thay vì "chỉ đi qua": **Cầu Ánh Sao** (TP.HCM). Ngoài cột `chi_di_qua` của dòng này, dữ liệu app không đổi. Riêng Cầu Cần Thơ Overpass lỗi cả 7 lần nên giữ nhãn theo Wikidata (cầu đường bộ, nhãn này vẫn đúng).

**Chưa khắc phục được (cần dữ liệu / nguồn chưa có):**
- **Helio Center:** vẫn chỉ có thông báo tạm dừng từ 5/9/2025 để cải tạo (danangfantasticity.com), không có nguồn xác nhận đã mở lại, nên vẫn tạm loại.
- **Giá vé ước lượng P75 theo nhóm** (bãi biển, đèo, chợ bị tính vé) là lựa chọn an toàn cho ngân sách. Muốn đổi cần nguồn ghi rõ "miễn phí" cho từng điểm; dự đoán "miễn phí" bằng mô hình có thể làm chi phí thật vượt ngân sách.
- **Chấm điểm động trong bộ lập lịch (mục 46):** chưa đưa vào app. Ở mức cả ứng dụng (mục 51.4), bỏ hẳn mô hình hành vi cũng không đổi độ giống tour có ý nghĩa, nên lợi ích dự kiến nhỏ so với rủi ro thay đổi bộ lập lịch.
- Các hạn chế cần người dùng thật (mục 53, 54, 57, 58, 61), khí hậu ít đóng góp cho mô hình vùng (mục 44), dữ liệu ảnh thưa ở vùng nhỏ (mục 42.2): không khắc phục được bằng dữ liệu công khai hiện có.

Kiểm thử hồi quy 15/15.

## 66. Mốc mô hình tuần tự SASRec / GRU4Rec và mô hình lai (11/11/2026)

`train/huong1_hanh_vi/sasrec_diem_tiep.py` (PyTorch, `venv_sthgcn`) + `so_sanh_tuan_tu.py` (`.venv`) → `results/so_sanh_tuan_tu.md`. Cùng mẫu, cùng tập ứng viên với LightGBM (assert khớp y, g); lưới 32 cấu hình chọn trên B; 3 seed; C báo cáo một lần.
- SASRec / GRU4Rec chỉ mã điểm: NDCG@10 C 0,466 / 0,467 (≈ phổ biến 0,442), quá khớp sau 7–13 epoch.
- Thêm thông tin phụ (vector PhoBERT câu tour tập A + Wikipedia, 12 thẻ, nhóm) và độ lệch theo 16 nấc log(km) từ điểm vừa ghé: 0,579 / 0,577 (≈ Markov 0,582), vẫn kém LightGBM 0,651 có ý nghĩa.
- **Mô hình lai** LightGBM + 3 đặc trưng SASRec (điểm, xác suất softmax, log hạng; trên A out-of-fold): B 0,647 so với 0,638 → chọn theo quy tắc đặt trước; C **0,657, +0,010 [+0,005; +0,015]***. Hơn rõ ở YFCC (0,462 so với 0,453) và k = 1, 2; ngang ở k ≥ 3.
- Bản app (`--app`): SASRec học trên A + B + C, 45 epoch (trung vị dừng sớm); LightGBM lai 403 cây. Suy luận NumPy `ung_dung/sasrec_numpy.py` khớp PyTorch 5,4·10⁻⁶. Softmax / hạng tính trên **toàn vùng của hành trình** (như lúc train), không trên tập con của nút "Đổi". Chỉ dùng ở `goi_y_thay_the`; bộ lập lịch vẫn dùng LightGBM cũ.

## 67. Lập lịch tuần tự (chấm điểm động) ở mức cả ứng dụng (11/11/2026)

`lap_lich_vn.BoLapLichVN.lap_ngay / diem_dong`; đánh giá `train/danh_gia_app/danh_gia_toan_quoc_app.py --cau_hinh dong --vong --lam`, tổng hợp `bao_cao_lap_lich_tuan_tu.py` → `results/lap_lich_tuan_tu.md`.
- Lưới B: T ∈ {1, 2} × λ ∈ {0,5; 1}; tốt nhất T = 2, λ = 1 (0,410 so với 0,407 – trong mức nhiễu).
- C: −0,002 [−0,010; +0,005]; 28 % lịch đổi (15 tốt hơn, 19 kém hơn); 1,6 → 3,6 giây/lịch. **Giữ tắt** (`SO_VONG_DONG = 0`).
- Lý do khác thí nghiệm 1 ngày (mục 46, +0,026*): trong app điểm mô hình chỉ chiếm 50 % phần thưởng rồi nhân nhiều hệ số luật.
- **Phát hiện:** bỏ mô hình hành vi → +4,5 km/ngày [+2,6; +6,6]*, ngày ≤ 1 điểm 6,7 % → 10 %. Đóng góp đo được của mô hình ở mức app là **độ gọn** của lịch.

## 68. Thử nghiệm so sánh mù trên web + phiếu khảo sát (11/11/2026)

- Tab "⚖️ So sánh hai lịch" (`web/frontend/src/SoSanh.jsx`, `KhaoSat.jsx`; `web/backend/dich_vu.py` `so_sanh_tao / so_sanh_chon / the_cham`; API `/api/so_sanh/*`, `/api/khao_sat`). Bảng `so_sanh` trong `hanh_vi.db`; chỉ ghi khi đồng ý.
- Thí nghiệm 1: đầy đủ / chỉ phổ biến + luật. Thí nghiệm 2: có / không hồ sơ (`HoSo` từ ~10 điểm đa dạng nhóm người dùng đánh dấu 👍 / 👎), ghi số điểm đã đánh dấu nằm trong mỗi lịch để tách hiệu ứng trực tiếp / khái quát.
- Phân tích `train/danh_gia_app/phan_tich_so_sanh.py`: Wilson, kiểm định dấu chính xác (theo lượt và **theo người**), bootstrap theo người, Wilcoxon, thiên lệch vị trí. Lực (tính bằng nhị thức): 60 lượt có chọn → 74 % (tỷ lệ thật 68 %), 84 % (70 %).
- **Sửa lỗi đồng thời có sẵn:** `BoLapLichVN` dùng chung giữa các phiên và `lap_tuyen` ghi trạng thái lên nó → thêm `DichVu.khoa_lap` cho mọi endpoint lập lịch. Đánh đổi: các yêu cầu lập lịch chạy lần lượt (2–3 người cùng lúc là hợp lý).
- Kế hoạch thử nghiệm viết lại theo web: `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md` (dùng `HANH_VI_DB` riêng cho thử nghiệm).

## 69. Hiểu câu trên bộ câu độc lập, đo lại; Chương 4 (11/11/2026)

- `cau_thu_moi.json` (30 câu, không dùng để chỉnh mô hình), mô hình hiện tại: **đúng hoàn toàn 60 %** (bản 16/10: 53 %); thành phố, số ngày, số đêm, ngân sách, số người, nhịp đều 100 %; **sở thích 63,3 %**, không thích 86,7 %. Hai bộ câu cũ (đã dùng khi sửa): 87,2 % / 83,3 %.
- Báo cáo: `bao_cao/tao_chuong_4.py` → `Chuong_4_Thu_nghiem_danh_gia.docx` (15 bảng; mục 4.8 chờ kết quả thử nghiệm người dùng).
- Sửa mâu thuẫn tài liệu: `han_che_hien_tai.md` (phạm vi toàn quốc, dự báo 16 ngày, số liệu hiểu câu, mục E), `danh_gia_hoc_thuat.md` (15/15), `bang_chung_ai.md` (mục 3 bổ sung, 4b).

Kiểm thử hồi quy 15/15.

## 70. Danh mục mở rộng từ nguồn mở + mô hình cold-start (11/11/2026)

- **Chẩn đoán:** ngoài 3 vùng rà tay, mọi điểm của app đều là điểm từng có trong tour / ảnh YFCC → 11/32 vùng có < 15 điểm (Cà Mau, Lý Sơn 3; Mộc Châu, Tây Bắc 4); 88 % điểm có giá / giờ ước lượng theo loại.
- `thu_thap/wikidata_vn_poi.py`: 5.144 thực thể Wikidata loại du lịch / di sản (SPARQL nhẹ + `wbgetentities` theo lô 50, tôn trọng `Retry-After`; lọc theo khoảng mã Q bị 504 nên bỏ) + 9.172 tên đơn vị hành chính.
- `xu_ly/mo_rong_danh_muc.py`: vũ trụ ứng viên 19.482 nút (Overture lọc loại + tên, Wikidata), gộp trùng, nhãn = số ngày tour của điểm đã có (0 nếu không nối được). Độ phủ nguồn mở: 61 % điểm có tour, 75 % theo số ngày tour.
- `train/huong1_hanh_vi/mo_hinh_cold_start.py` → `results/cold_start.md`: 32 vùng chia DEV / TEST, chọn trên bỏ-một-vùng trong DEV, báo cáo một lần trên TEST: NDCG@10 **0,494** (AUC 0,775) so với tổng tín hiệu đơn giản 0,428, số liên kết Wikidata 0,408, trung bình theo nhóm 0,115 (+0,379 [+0,291; +0,466]*).
- `xu_ly/them_dia_diem_mo_rong.py` → 89 điểm hiển thị + 906 ẩn; `tao_vector_ung_dung.py --mo-rong` → vector cho điểm mới. Lỗi phát hiện khi kiểm tra bằng mắt và đã sửa: tên hành chính ("Lý Sơn", "Yên Minh"), doanh nghiệp / trường học / sản phẩm tour, trùng điểm có sẵn do tọa độ lệch > 1 km và vùng chồng nhau, "Quảng Tây, Trung Quốc" lọt do cắt tên sau dấu phẩy trước khi lọc, mẫu "phủ" khớp nhầm "Phú Quốc", nhóm Overture sai (thác → di tích).

## 71. Sửa kết quả hiểu câu bằng chip (11/11/2026)

- Trang "một câu": chip "Ứng dụng hiểu là" sửa được tại chỗ (điểm đến, số ngày, số người, ngân sách, sở thích ✓ / ✗, nhịp); tự mở khi còn thiếu thông tin. API `mot_cau` nhận `sua`; ghi sự kiện `sua_hieu_cau` (câu + bản máy hiểu + bản người sửa) = nhãn đúng để cải thiện phân loại sở thích (63 % trên bộ câu độc lập).

## 72. Ghép tuyến cho vùng ít điểm + tìm và thêm nơi bất kỳ (11/11/2026)

- `goi_y_ghep`: khi tổng điểm của tuyến < 3 × số ngày **hoặc** lịch có ngày ≤ 1 điểm → đề xuất ≤ 2 vùng cách ≤ 300 km, ≥ 5 điểm, xếp bằng mô hình gợi ý vùng (biết vùng đã chọn) + số du khách đến cả 2 nơi; nút "➕ Ghép thêm" lập lại lịch. Vd Mộc Châu 3 ngày (ngày 3 trống) → Hà Nội / Mai Châu.
- `tim_diem` + ô tìm ở bước chọn điểm: tìm theo tên (bỏ dấu, khớp mờ) mọi điểm của vùng kể cả điểm ẩn; điểm chọn thành bắt buộc (`_lap_ngay` xét điểm ẩn khi bắt buộc).

## 73. Chế độ trong chuyến (11/11/2026)

- `lap_lai_hom_nay`: đánh dấu điểm đã đi, chọn tình huống (trễ / mưa / mệt) → lập lại phần còn lại của ngày từ vị trí + giờ hiện tại; giữ ràng buộc giờ mở cửa, ngân sách còn lại của ngày, về khách sạn; tổng chi cả chuyến không tăng; các ngày khác giữ nguyên. Mưa: tránh MỌI điểm ngoài trời của vùng (bản đầu chỉ tránh điểm đang có trong lịch → bộ lập lịch lấy điểm ngoài trời khác thay vào); mệt: tối đa 3 điểm. Cờ `khong_gui_do` tắt chặng "về khách sạn gửi hành lý".
- Kiểm thử: hồi quy 15/15 (MO_RONG = 0 và 1); API đầu cuối trên cơ sở dữ liệu tạm cho mọi tính năng mới.


## 74. Hiểu sở thích v2 + bộ câu độc lập mới (11/11/2026)

- **Bộ câu độc lập:** câu người dùng từ HuggingFace `MartinDang/travel-dataset-chatbot` (viết độc lập với đồ án). Đợt 1: 160 câu (gán nhãn trước khi chạy mô hình) → dùng phát triển; đợt 2 (TEST2, 120 câu) và đợt 3 (TEST3, 120 câu) lấy mẫu và gán nhãn **sau khi đóng băng** mã nguồn / tham số (md5 trong `du_lieu_train/hieu_cau/so_thich_v2_dong_bang*.md5`). Một người gán nhãn, quy tắc ghi trong tệp.
- **Phát hiện về tính độc lập:** người viết bộ từ khóa đã đọc cả 160 câu đợt 1 khi gán nhãn → đợt 1 không dùng làm TEST; lấy đợt mới.
- **Lần thử đầu** (chọn tham số chỉ trên câu chatbot): TEST2 47,5 % → 79,2 % nhưng câu chuyến đi `cau_thu.json` **tụt 91,5 % → 70,2 %** (bỏ hẳn mô hình cũ) → không dùng.
- **Bản cuối** (`ung_dung/so_thich_v2.py`): kết hợp THEO LOẠI CÂU – câu chuyến đi giữ mô hình cũ + thêm nhóm từ khóa chắc chắn + bỏ nhóm trong vế phủ định; câu hỏi tự do dùng từ khóa + chặn câu hỏi thủ tục. Chọn trên DEV hai miền (chatbot 43,1 % → 81,2 %; chuyến đi 91,5 % → 93,0 %).
- **TEST3 sạch (báo cáo một lần, `results/so_thich_v2.md`):** đúng hoàn toàn 50,0 % → **66,7 %** (+16,7 [+6,7; +26,7]*); ở câu có sở thích 38,5 % → **94,9 %**; F1 0,43 → 0,63. **Chưa giảm** tỉ lệ bịa sở thích ở câu hỏi thủ tục (44 % → 47 %). Câu chuyến đi `cau_thu_moi.json`: 63,3 % → 76,7 % (chưa có ý nghĩa, 30 câu).
- **Kết quả âm:** đối chiếu với địa điểm thật (mô hình nhúng chưng cất) không cải thiện phân loại → trọng số 0, chỉ dùng làm bằng chứng giải thích.

## 75. Nhìn thấy AI hoạt động (11/11/2026)

- **Hiểu câu:** chip sở thích kèm độ tin cậy; khung "🔍 Vì sao AI hiểu như vậy" (loại câu, từ khóa, mô hình, địa điểm giống, cảnh báo câu hỏi thủ tục). Nhóm chỉ từ mô hình học máy ghi "theo mô hình học máy" (không ghi 0 %).
- **Mỗi điểm trong lịch:** trường `ai` = số liệu bộ lập lịch THẬT dùng: hạng điểm thưởng trong ứng viên của ngày, phân vị điểm mô hình hành vi trong vùng, mức nổi tiếng (thật / ước lượng cold-start), độ khớp câu, hệ số cá nhân hóa.
- **"🤖 AI đã giúp gì cho lịch này?"** (`/api/ai_giup_gi`): lập lại cùng chuyến không dùng AI (chỉ độ nổi tiếng + luật) và so sánh km / ngày, số điểm, điểm đúng sở thích, ngày trống, chi phí, điểm khác nhau – chỉ nêu khác biệt đo được.
- **"❓ Vì sao lịch không có nơi tôi muốn?"** (`/api/vi_sao/{ma}`): kiểm tra lần lượt lý do thật (khác vùng, người dùng tránh, không thích nhóm, đóng cửa các ngày đi, gộp vào điểm khác, an toàn, vé vượt mức chi ngày, điểm ẩn) – không có lý do cứng thì nêu hạng điểm thưởng so với điểm thấp nhất đã chọn và khoảng cách; nút "Vẫn thêm".
- **Tab "🔬 AI"** (`/api/ai_tong_quan`, `models/ai_tong_quan.json` từ `train/danh_gia_app/tao_ai_tong_quan.py`): 6 thẻ thành phần AI – bài toán, cách làm, kết quả trên tập kiểm tra so với mốc (thanh ngang), hạn chế, tệp nguồn – + số liệu thử nghiệm so sánh mù cập nhật trực tiếp.
- Sửa khi kiểm thử: tìm theo tên quá lỏng ("Bà Nà" khớp "Cửa Ngăn") → ngưỡng chặt hơn cho tên ngắn; nhận xét "đổi lấy điểm hợp hơn" không có căn cứ → bỏ.
- Kiểm thử hồi quy 15/15 (MO_RONG = 0 và 1); API đầu cuối trên cơ sở dữ liệu tạm.


## 76. Rà soát dữ liệu địa điểm toàn quốc (11/11/2026)

- **Phát hiện:** người dùng thử Phong Nha thấy lịch có AI đi xa hơn 11,5 km/ngày; lịch không AI lại xếp **Hang Sơn Đoòng** như điểm 90 phút / 250.000 đ cách khách sạn 1,8 km (thực tế: tour thám hiểm 4 ngày ~70 triệu, toạ độ lệch 17,4 km theo Wikidata). Kiểm tra toàn quốc → lỗi HỆ THỐNG ở bước ước lượng và ở danh mục mở rộng.
- **Lỗi tìm thấy:** (1) giá vé ước lượng = P75 giá có nguồn cùng nhóm → chợ 102.500 đ, quảng trường 80.000 đ, chùa 42.500 đ, bãi biển / thác 250.000 đ trong khi trung vị giá CÓ NGUỒN của chính các loại đó là 0 / 0 / 0 / 0 / 35.000 đ; (2) toạ độ sai (Sơn Đoòng, Bãi Khem, Chùa Hoằng Pháp, Cầu Cổ Chiên lệch 17–24 km so với Wikidata; Đền Vua Lê trỏ về Hà Nội; Sông Hậu ở cửa sông 74 km); (3) điểm không đi trong ngày được (Sơn Đoòng, Hang Én, Pygmy, Kỳ Quan San, Pu Ta Leng); (4) tên cả vùng / hành chính / chung chung (Phong Nha Kẻ Bàng, Dãy núi Con Voi, Hớn Quản, Cù Lao, Vườn Hoa, Hồ Bơi); (5) **danh mục mở rộng (Overture) lẫn tin bất động sản, quảng cáo kèm số điện thoại, khách sạn, quán, phòng khám, bến xe** gắn nhóm "Di tích lịch sử" – 9 điểm loại này đang được tự xếp vào lịch.
- **Sửa** (`xu_ly/ra_soat_du_lieu_toan_quoc.py` → `ung_dung/sua_du_lieu_toan_quoc.csv`, áp khi nạp `lap_lich_vn.ap_sua_du_lieu`; dữ liệu gốc không đổi, tắt bằng `SUA_DU_LIEU=0`): giá theo trung vị giá có nguồn cùng *loại* (từ khoá đầu tên, n ≥ 3), loại vào tự do = 0 đ – chỉ ghi đè trường đang là ước lượng; thời lượng / giờ cho vườn quốc gia, tượng đài, chợ đêm, không gian mở; nhóm sai theo tên; 6 toạ độ (Wikidata / địa danh đã biết); 105 điểm loại khỏi gợi ý (có lý do hiển thị). Tìm theo tên một điểm bị loại → hiện lý do (vd "Sơn Đoòng: tour thám hiểm 4 ngày…") thay vì không ra gì. Báo cáo: `results/ra_soat_du_lieu.md`.
- **Tác dụng AI theo từng vùng** (`train/danh_gia_app/ai_theo_vung.py`, `results/ai_theo_vung.md`; 32 vùng × 1 yêu cầu 3 ngày): km/ngày có AI − không AI **−1,1 [−6,3; +4,1] → −5,7 [−10,0; −1,5]**; số vùng AI đi xa hơn > 2 km/ngày 15 → 4; lượt điểm sai được xếp 16 → 0. Dữ liệu sai đã che mất tác dụng làm gọn lịch của mô hình. 4 vùng AI vẫn đi xa hơn (Phú Quốc, Hạ Long, Phan Thiết, Hà Tiên): AI chọn điểm có thật, nhiều tour ghé – hạn chế của mô hình học từ tour.
- **Sự cố khi làm:** mẫu regex `\b` bị ghi thành ký tự backspace khi vá tệp qua heredoc → 19 mẫu không khớp; phát hiện nhờ kiểm thử trường hợp biên ("Coco Beach Camp" không bị lọc), sửa ở mức byte rồi chạy lại toàn bộ.
- Kiểm thử hồi quy: MO_RONG = 1 và 0, lập lịch / tìm theo tên / "Vì sao" / "AI đã giúp gì" qua `DichVu` thật – đạt.
- **Chưa làm:** các số liệu Chương 4 mục 4.6.3 (ablation 20 vùng tập C) đo trước rà soát – chưa chạy lại.

## 77. Chạy lại mức cả ứng dụng (Chương 4 mục 4.6.3) trên dữ liệu đã rà soát (11/11/2026)

- Chạy lại `danh_gia_toan_quoc_app.py --tap C --nhan tuan_tu` (MO_RONG = 0, 20 vùng, 120 lịch mỗi cấu hình, T = 2, λ = 1 như cũ) sau mục 76; bản cũ giữ ở `danh_gia_toan_quoc_app_C_tuan_tu_truoc_ra_soat.csv` / `lap_lich_tuan_tu_truoc_ra_soat.md`.
- **Bỏ mô hình hành vi − đầy đủ:** km/ngày **+3,1 [+1,4; +4,8]*** (trước +4,5 [+2,6; +6,6]*); giống tour +0,001 [−0,011; +0,012]; phủ phải đi +0,010 [−0,005; +0,024] (trước +0,019*); ngày ≤ 1 điểm 3,3 % so với 3,8 % (trước 6,7 % so với 10 %). → Tác dụng làm gọn lịch **vẫn có ý nghĩa nhưng nhỏ hơn**; các khác biệt về ngày ít điểm và phủ điểm phải đi trước đây một phần do điểm dữ liệu sai, nay không còn.
- Chấm điểm động − đầy đủ: +0,000 [−0,005; +0,006] → vẫn tắt. Mọi cấu hình 0,436 → thước đo giống tour bão hòa.
- Đã cập nhật Chương 4 (Bảng 4.6.3, mục 4.6.5, bảng 4.9.1), `han_che_hien_tai.md`, `bang_chung_ai.md`, kế hoạch thử nghiệm người dùng.

## 78. Tháng 11 vẫn gợi ý đi biển: sửa bộ lập lịch, gợi ý vùng theo tháng, hiểu câu (11/11/2026)

- **Phát hiện** (người dùng hỏi “sao tháng 11 vẫn đề xuất đi biển”): (1) gợi ý vùng theo tháng xếp THUẦN theo mô hình LightGBM (học từ lựa chọn thật – du khách vẫn đi Đà Nẵng, Nha Trang tháng 11), mưa chỉ là nhãn ⚠ không ảnh hưởng thứ hạng; thích biển → Nha Trang, Đà Nẵng ở top; (2) tìm “đi biển tháng 11”: cụm “tháng 11” khớp nhầm tour Fansipan → Sa Pa; câu ngắn “đi biển” ra Ninh Bình, Cát Tiên; trang Khám phá không gửi tháng; (3) hiểu câu bỏ qua tháng; “gia đình đi Quy Nhơn … 12 triệu” → 1 người, 12 triệu MỖI NGƯỜI; “tháng mười hai” → 2 người; (4) bộ lập lịch: **phương án “chia đều ngân sách” không bao giờ chạy ở vùng không chia khu ở** (điều kiện `(khu_ is None and not khu)` viết cho phương án “một khu” cũng khớp phương án chia đều) → Hạ Long 3 ngày: ngày 1 taxi 3,9 triệu đi Yên Tử, ngày 3 trống; luật an toàn biển mùa mưa bão chỉ bắt tên “biển / bãi biển / bãi tắm” (Bãi Kỳ Co, Bãi Xép, Soi Beach lọt); điểm biển 29 vùng toàn quốc không giảm ưu tiên khi mưa (hệ số mưa chỉ có cho 3 vùng gốc); giới hạn 1 bãi biển / ngày cũng chỉ bắt các tên đó (Phú Quốc 4 bãi ở hai đầu đảo trong 1 ngày); mức mưa chia cho tháng mưa nhất CỦA VÙNG → Phan Thiết tháng 11 (5 % số ngày mưa to) bị coi như đỉnh mùa mưa, ngang Huế (24 %); câu cảnh báo giá vé còn ghi “P75”.
- **Sửa:** `lap_lich_vn.py`: `P_MUA_THAM_CHIEU = 0,15` (mức mưa = p / max(p tháng mưa nhất, 0,15)); `danh_gia_thang` (mưa lớn ≥ 15 % số ngày mưa to, mùa mưa tương đối, bão miền Trung T9–12, điều kiện tắm biển tốt / nước lạnh (trưa < 27 °C) / mưa rào / động; vùng biển = ≥ 2 điểm biển); `HE_SO_BIEN_MUA_MUA = 0,4` cho điểm biển (núi 0,6) khi chỉ có khí hậu TB; `BAI_BIEN_AN_TOAN` cho luật an toàn và giới hạn bãi biển (1 / ngày, 2 nếu thích biển); nhãn “biển” không nhận “biển mây”, nhận “beach”; chọn phương án ngân sách theo (ít ngày trống, tổng thưởng) và sửa điều kiện bỏ qua. `hieu_cau_ml.py`: trường `thang` (“tháng 11”, “tháng mười hai”, “20/11”; không nhầm “bé 8 tháng”), bỏ cụm số người / tiền nằm trong cụm tháng, số người mặc định khi chỉ nói kiểu nhóm (gia đình / nhóm 4, vợ chồng / cặp đôi 2; có ghi chú; “một mình” giữ 1; không dùng “đoàn” vì “đoạn đường”). `dich_vu.py`: xếp tầng khí hậu (`xep_theo_thang`), tìm theo câu bỏ cụm tháng trước khi so khớp + lọc vùng có ≥ 2 điểm biển / núi khi câu muốn biển / núi (luật từ khóa dự phòng), một câu dùng tháng / ngày trong câu, gợi ý nơi hợp tháng khi câu chưa nói đi đâu, cảnh báo + nơi thay thế khi thích biển mà nơi chọn đang mưa bão / nước lạnh. Giao diện: chip tháng, ghi chú, nút gợi ý nơi; Khám phá gửi tháng khi tìm.
- **Cái giá của xếp tầng khí hậu** (`train/danh_gia_app/xep_tang_khi_hau.py` → `xep_tang_khi_hau.md`, cùng mẫu tập C của mô hình gợi ý vùng, 1.532 lần chọn): bản đầu đẩy mọi vùng mùa mưa (mức tương đối) → NDCG@10 0,494 → 0,407 (−0,087 [−0,101; −0,072]), 26 % lựa chọn thật bị đẩy xuống – quá mạnh (mưa rào miền Nam); ngưỡng tuyệt đối ≥ 15 % → −0,050; **chọn theo rủi ro an toàn: không nêu sở thích chỉ đẩy mùa mưa bão miền Trung T9–12 → −0,011 [−0,016; −0,006], 4,7 %**; thích biển: xếp theo điều kiện tắm biển. Quy tắc chọn theo ý nghĩa, không tối ưu trên C.
- **Đo lại** (code sau sửa): ablation tập C (`lap_lich_tuan_tu.md`): bỏ riêng mô hình hành vi +2,0 km/ngày [+0,3; +3,8]* (trước +3,1); đầy đủ − chỉ phổ biến + luật +0,4 [−1,8; +2,6] (không khác); giống tour 0,427–0,437. Theo vùng (`ai_theo_vung.md`): **sửa phép đo** – tắt dự báo thời tiết thật (chuyến 16/11 nằm trong 16 ngày dự báo → kết quả đổi theo bản dự báo lúc chạy), 3 yêu cầu / vùng; script cũ còn lỗi ghi tệp bằng đường dẫn tương đối sau `chdir` (lần chạy lại đầu không ghi được, báo cáo đọc tệp cũ – đã sửa). Kết quả: có AI − không AI −0,1 [−2,6; +2,4] trước rà soát, −1,1 [−4,2; +2,2] sau; điểm sai được xếp 33 → 0.
- **ĐÍNH CHÍNH mục 76:** “−5,7 km/ngày [−10,0; −1,5]*, số vùng AI đi xa hơn 15 → 4” KHÔNG tái lập được (1 yêu cầu / vùng + dự báo thật) → bỏ; kết luận đúng: rà soát loại hết điểm sai khỏi lịch, còn AI đầy đủ so với chỉ phổ biến + luật không khác biệt về quãng đường. Đã sửa Chương 4 (4.6.3, 4.6.5, 4.9.1), `han_che_hien_tai.md`, `bang_chung_ai.md`.
- Kiểm thử: `kiem_thu_hoi_quy.py` 18/18 (thêm: khí hậu tháng; chia đều ngân sách ở vùng không chia khu – bản cũ cho ngày 3 trống, bản mới 5 / 3 / 3 điểm – và giới hạn bãi biển; hiểu tháng / số người ngầm); kiểm thử rà soát MO_RONG = 1 / 0 đạt; 3 bộ câu thử hiểu câu không đổi (87,2 / 83,3 / 60,0 % đúng hoàn toàn).
- **Còn lại:** “leo núi săn mây” ở chế độ rút gọn (không máy chủ PhoBERT) vẫn ra Cát Tiên, Vũng Tàu; ngân sách rất eo hẹp (vd Hạ Long 7 triệu / 2 người / 3 ngày) vẫn có thể có 1 ngày trống vì điểm chính (tour thuyền) vượt mức tiền một ngày – lịch có gợi ý lấp chỗ trống; điểm phải đi thuyền không có “đảo” trong tên (Hòn Khô) chưa được luật mưa bão bắt.

## 79. Sửa 3 điểm còn lại của mục 78 (11/11/2026)

- **Tìm theo câu muốn núi** (“leo núi săn mây”, “ruộng bậc thang”) ra Cát Tiên, Vũng Tàu, Châu Đốc: điểm so khớp bị chi phối bởi chữ trong tên (“Cù lao Mây”, “Núi Mây Tào”, “Căn hộ … Ngô Mây”), đếm chữ “núi” trong tên cũng sai (Châu Đốc 5 > Sa Pa 4). Nay ưu tiên **vùng núi cao theo khí hậu** (`dich_vu.vung_nui`: nhiệt độ trưa TB năm ERA5 ≤ 25,7 °C và không phải vùng biển → Hà Giang, Sa Pa, Cao Bằng, Tây Bắc, Đà Lạt, Mộc Châu, Mai Châu); 4 câu thử đều chỉ ra vùng núi cao.
- **Đảo nhỏ phải đi thuyền không có chữ “đảo”** (Hòn Khô, Hòn Một, Hòn Mát…): `HON_DI_THUYEN` (trừ “Hòn” trên đất liền: Hòn Chén, Hòn Chồng, Hòn Đất, Hòn Bà, Hòn La; thêm tour Vịnh Nha Trang / Vĩnh Hy) coi là đi thuyền **chỉ khi** dự báo biển động hoặc mùa mưa bão miền Trung (`mua_bao`: tháng 9–12, ≥ 15 % số ngày mưa to) – không chặn tour vịnh Hạ Long mùa hè.
- **Ngày trống khi ngân sách eo hẹp:** ngày còn tiền nhưng 0 điểm vì điểm rẻ bị lọc “giá trị thấp” → lập lại ngày đó không lọc (Hạ Long 7 triệu / 2 người / 3 ngày: 4 / 0 / 3 → 4 / 1 / 3 điểm).
- Kiểm thử hồi quy 19/19 (thêm phép thử Quy Nhơn T11 không đảo nhỏ / bãi biển, Hạ Long 7 triệu không ngày trống); kiểm thử rà soát MO_RONG = 1 / 0 đạt.
- **Đo lại với code cuối:** tập C – bỏ riêng mô hình hành vi +1,6 km/ngày [+0,1; +3,1]*, đầy đủ − chỉ phổ biến + luật +0,4 [−1,8; +2,5], chấm điểm động gọn hơn 1,8 km/ngày* (giống tour +0,005, n.s.), giống tour 0,430–0,438; theo 32 vùng × 3 yêu cầu: có AI − không AI −1,4 [−4,0; +1,4] trước rà soát, −1,8 [−4,9; +1,7] sau; điểm sai được xếp 32 → 0. Chương 4, `han_che_hien_tai.md`, `bang_chung_ai.md` đã cập nhật.

## 80. Cải thiện các hạn chế còn sửa được bằng code (11/11/2026)

- **Bộ giải OR-Tools:** đo 10 yêu cầu × 2 lần: dừng theo 500 ms cho cùng lịch 10/10 khi chạy riêng (thưởng 98,93; 29 s), dừng theo 150 lời giải 99,00 (105 s), 50 lời giải 98,88 (69 s). Lệch số liệu chỉ do nhiều tiến trình tranh CPU → ứng dụng giữ 500 ms; `SO_LOI_GIAI` đọc biến môi trường, script đánh giá đặt 150 (tất định).
- **Đề xuất “lập cả chuyến, khởi đầu bằng lịch tham lam” (ở lượt tư vấn trước) là SAI:** đã thử từ trước (`so_sanh_ca_chuyen.md`) – vẫn kém tham lam (giống tour −0,079*, 20 % ngày ≤ 1 điểm) vì hàm mục tiêu cả chuyến ưu tiên bớt điểm. Thay bằng chọn lại trọng số theo độ gọn.
- **Chọn lại trọng số AI theo độ gọn** (`chon_trong_so_gon.py`, quy tắc đặt trước trong docstring; lưới 4 × 3 trên B, tất định): chọn w_hv = 2, w_cung = 0 (B: km 58,9 → 49,2, giống tour 0,397 → 0,420, phủ phải đi 0,889 → 0,789). C một lần: so với chỉ phổ biến + luật −7,9 km/ngày [−10,1; −5,8]*, giống tour −0,007 (n.s.), **phủ phải đi −0,123***. Nhận xét: w_cung > 0 luôn làm lịch xa hơn trên B; w_hv cao làm gọn. **Chưa đổi mặc định** (đánh đổi trải nghiệm – chờ quyết định).
- **Kho bộ lập lịch** (`dich_vu.py`): `self.b` theo luồng, `khoa_lap` mượn 1 trong `SO_BO_LAP` (mặc định 3) bản sao (deepcopy 1,1 s, ~180 MB / bản); bản gốc chỉ đọc. Kiểm thử 6 phiên song song: lịch giống hệt tuần tự 6/6, kho trả đủ.
- **Hiểu sở thích – bỏ tên sản phẩm** (`so_thich_v2.py`: `bo_ten_san_pham`; tên = đoạn sau “tour / sản phẩm / khu nghỉ dưỡng / du thuyền / khách sạn…” có chữ hoa hoặc dấu phân cách, dừng ở dấu câu / “thích”; chỉ giữ nhóm có bằng chứng NGOÀI tên). Phát triển trên đợt 1–3 (đã xem): đoán bừa 25 → 11, 33 → 6, 37 → 4. Đóng băng (`so_thich_v2_dong_bang_3.md5`) → lấy TEST4 (`lay_mau_test4.py`, seed 2029, 120 câu mới; bộ lọc gốc không được lưu nên dựng lại bằng danh sách từ chung) → gán nhãn (`gan_nhan_cau_doc_lap_test4.py`) → đo một lần (`danh_gia_test4.py`): đúng hoàn toàn 0,458 (cũ) / 0,675 (v2 trước) / **0,767** (+0,092 [+0,033; +0,158]*), câu có sở thích 0,844 → 0,822, đoán bừa 0,427 → **0,267**. Sau khi xem TEST4: sửa “hồ” khớp “hồ sơ / hồ bơi / Hồ Chí Minh” (chưa đo sạch). Sự cố: lại gặp `\b` thành backspace khi vá qua heredoc (4 byte) và khoảng `À-Ỹ` chứa cả chữ thường có dấu – phát hiện bằng thử trường hợp biên, đã sửa.
- **Độ nhạy ngưỡng khí hậu** (`do_nhay_khi_hau.md`): P_MUA_THAM_CHIEU 0,10 / 0,15 / 0,20 → cái giá NDCG −0,024 / −0,011 / −0,005, Phú Quốc + Vũng Tàu luôn hợp tắm biển T11; TMAX_TAM_BIEN 27 = 28 °C, 26 °C thêm Hạ Long T11; TMAX_VUNG_NUI 25,7 = 26,5 °C, 25 °C bỏ Mộc Châu, Mai Châu.
- **VinWonders Nam Hội An:** đã có mã trong dữ liệu tour (không cần huấn luyện lại như ghi ở mục cũ); toạ độ OSM 15.7888, 108.4108 thêm vào danh sách sửa tay của rà soát, bỏ cờ tạm loại trong `xac_minh_gia_gio.csv` → xếp được. Tệp hiệu chỉnh 1.748 dòng (con số “1.739” nêu ở lượt trước là nhầm; trước đó 1.747).
- Kiểm thử: hồi quy 19/19; rà soát MO_RONG = 1 / 0 đạt; 3 bộ câu thử hiểu câu không đổi.

## 81. Tối ưu di chuyển cho lịch nhiều ngày (11/11/2026)

- **Vấn đề:** lập tham lam từng ngày chọn điểm thưởng cao nhất ở bất kỳ đâu → điểm gần nhau bị tách ngày, ngày chạy qua lại. Chỉ số mới (`danh_gia_toan_quoc_app.py`): `km_tong` (km cả ngày gồm chặng khách sạn / quán ăn), `zic` (đường giữa các điểm / đường ngắn nhất qua cùng các điểm, vét cạn ≤ 8 điểm), `sai_ngay` (tỷ lệ điểm gần tâm ngày khác hơn ngày mình). Cách cũ trên C: **32 % điểm lệch cụm**, km cả ngày 101.
- **Cài đặt** (`lap_lich_vn.py`, `chien_luoc_ngay` / biến môi trường `CHIEN_LUOC_NGAY`, mặc định `goc`): `cum` – `cum_theo_ngay`: M = số ngày × (tối đa điểm + 2) ứng viên thưởng cao nhất → k-means giới hạn kích thước (tâm có trọng số thưởng, khởi tạo tất định), ngày chỉ xét cụm của mình (< 2 điểm → xếp tự do); `cum_mem` – điểm ngoài cụm × 0,5 thưởng (`HE_SO_NGOAI_CUM`); `chia_lai` – `chia_lai_theo_ngay`: tập điểm của cách gốc → OR-Tools nhiều xe (mỗi ngày 1 xe từ khách sạn, km đường bộ, giới hạn số điểm / ngày, thời gian, ngày nghỉ / sự kiện qua biến xe), lập lại từng ngày với tập được giao, chỉ nhận khi không mất điểm và tổng km giảm. Sự cố: `SetAllowedVehiclesForIndex` không nhận list ở bản OR-Tools này → dùng `VehicleVar(i).SetValues([-1] + ngay)`.
- **So sánh** (`so_sanh_chien_luoc_ngay.py`, quy tắc đặt trước trong docstring, tất định): B – gốc km 98,4 / lệch cụm 34 %; cum 83,6 / 10 % / giống tour 0,456 nhưng −0,6 điểm/ngày; chia_lai 92,8 (áp dụng 31 %); W_KM 0,003: 92,0; 0,01: 66,7 (mất phủ −0,039); 0,03: 28,9 (phủ 0,705); cum_mem (vòng 2, thêm sau khi xem B, trước khi xem C) 91,2 / 22 % nhưng −0,27 điểm/ngày. Hợp lệ: gốc, chia_lai, W_KM 0,003 → **chọn W_KM 0,003**. C: −6,8 km/ngày [−9,5; −4,5]*, phủ −0,008*, còn lại n.s. Thăm dò trên C (không chọn): chia_lai −4,9* km, lệch cụm −5,9 %*, không mất điểm; **cum giống tour +0,055* [+0,038; +0,072]**, km −16,2*, lệch cụm 32 → 10 %, nhưng điểm/ngày −0,62*, phủ −0,029*.
- **Đổi mặc định W_KM 0,001 → 0,003**; đo lại Chương 4 (tất định): tập C – **chỉ phổ biến + luật giống tour 0,453 so với 0,433 (−0,020*) và gọn hơn 2,4 km/ngày* so với ứng dụng đầy đủ**; bỏ riêng mô hình hành vi +0,4 km (n.s.); chấm điểm động gọn hơn 2,5 km*; theo 32 vùng −1,3 [−4,0; +1,5]; điểm sai 34 → 0. → Kết luận Chương 4 sửa: học máy không giúp ở mức lịch nhiều ngày; ma trận cùng ngày (w_cung) làm lịch xa hơn.
- Kiểm thử hồi quy 19/19 với mặc định mới.
- **Chưa làm (cần quyết định):** bật gom cụm như tùy chọn “đi thong thả, ít di chuyển”; thử w_cung = 0 làm mặc định (lưới B gợi ý, chưa đo C với W_KM mới); kết hợp chia_lai + W_KM 0,003.

## 82. Tối ưu di chuyển – vòng 2 và tùy chọn “ít di chuyển” (12/11/2026)
- **Vòng 2** (`so_sanh_chien_luoc_ngay.py --luoi2/--chon2/--c2/--bao-cao2`, quy tắc ghi trong docstring trước khi chạy B; mốc = mặc định W_KM 0,003, tái lập đúng 92,04 km trên B). B: w_cung0 85,0 km nhưng −0,30 điểm / ngày → không hợp lệ; chia_lai 87,2 km, không mất điểm → **chọn**; chia_lai_w_cung0 80,9 (không hợp lệ); cum 79,8 (chỉ mô tả). C: chia_lai **−4,1 km/ngày [−6,0; −2,4]***, sai_ngay −5,1 %*, giống tour +0,009 (n.s.), zic +0,024* (thứ tự trong ngày hơi kém tối ưu hơn). **Đổi mặc định `chien_luoc_ngay` = "chia_lai"**. Ghi chú: ý tưởng bỏ w_cung đến từ C mục 4.6.3 – nó không qua bước B nên không có kiểm C nào phụ thuộc.
- **Đo lại Chương 4** với chia_lai (bản cũ `*_truoc_chia_lai.*`): day_du 0,443 / 48,7 km; chi_pho_bien 0,461 / 45,3 km → day_du − chi_pho_bien giống tour −0,018*, km +3,4*; bo_hv − day_du −0,4 km (n.s.); tuần tự −3,7 km*. Theo vùng: trước rà soát +1,7 [−0,7; +3,9], sau −0,1 [−3,5; +3,4]; điểm sai 19 → 0. Kết luận không đổi.
- **Tùy chọn người dùng “Đi thong thả, ít di chuyển”** (`YeuCauVN.it_di_chuyen`; API `lap_lich.it_di_chuyen`, `SuaHieuCau.it_di_chuyen`; ô chọn ở Khám phá, nút ở phần sửa câu; hiểu câu `hieu_cau_ml.it_di_chuyen_trong_cau` – “ít di chuyển”, “các điểm gần nhau”, “không muốn ngồi xe nhiều”, không bắt “không ngại đi xa”). Bản đầu dùng thẳng gom cụm → thử tay thấy Đà Lạt 38 → 61, Sa Pa 78 → 101 km/ngày (cụm xa khách sạn) → sửa: thử phạt km 0,01 (+ chia lại) và gom cụm, nhận phương án ít km nhất nếu ít hơn lịch thường, không thêm ngày trống, giữ ≥ 75 % điểm; vùng chia khu chỉ phạt km. C so với mặc định mới: −24,3 km/ngày*, giống tour +0,022*, −0,41 điểm / ngày*, phủ −0,040*, 0/120 lịch xa hơn. Kết quả hiển thị cho người dùng (km trước → sau, số điểm) hoặc lý do không áp dụng.
- Kiểm thử hồi quy 20/20 (thêm phép thử tùy chọn: không bao giờ xa hơn, giảm thật ≥ 2/4 vùng – Phú Quốc 3 ngày lịch thường đã gọn nhất).
- **Thời gian lập** (chế độ ứng dụng, giới hạn 500 ms, 6 vùng × 3 ngày): gốc 2,9 s → chia_lai 5,2 s; bật tùy chọn 9,4 s. Chưa tối ưu.
- Sự cố: `python` trong Bash là Python 3.12 không có lightgbm → tiến trình con chết im lặng (stdout bị bỏ) → chạy bằng `massive_steps/.venv`.

## 83. Tốc độ lập lịch và TEST5 hiểu sở thích (12/11/2026)
- **Hồ sơ thời gian** (6 vùng × 3 ngày, chế độ ứng dụng): mỗi lần giải 1 ngày ~0,6 s (GLS luôn chạy hết giới hạn); lịch thường 6,7 lần giải, bật “ít di chuyển” 16 lần; bài toán nhiều xe luôn hết 1 s.
- **Tăng tốc** (`lap_lich_vn.py`): (1) `chia_lai_theo_ngay` trả None nếu cách chia mới trùng cách cũ hoặc ước tính không giảm ≥ 3 % km (`NGUONG_CHIA_LAI`) → không lập lại 3 ngày; kiểm trên B tất định: **108/108 lịch giống hệt**, −1,2 s/lịch; (2) bài toán nhiều xe 300 ms (`CHIA_LAI_MS`); (3) ngày đã giao sẵn tập điểm 250 ms (`SOLVER_MS_GIAO`). Lịch thường 5,8 → 4,6 s, tùy chọn 13,3 → 9,5 s.
- **Giới hạn bộ giải / ngày** (`chon_solver_ms.py`, quy tắc đặt trước, B tuần tự, nhiễu nền 500 vs 500: 95,4 % lịch giống hệt): 350 ms thưởng −0,0075 (ngưỡng −0,005), 250 / 150 ms số điểm / ngày giảm * → **giữ 500 ms**. Chạy tuần tự: 2,7 s/lịch trên B – số 5–6 s trước đo khi tranh CPU.
- **TEST5 hiểu sở thích**: bản TEST4 dựng lại đúng md5 `dong_bang_3` (`train/danh_gia_app/so_thich_v2_ban_test4.py`); đóng băng bản sửa “hồ sơ / hồ bơi” (`so_thich_v2_dong_bang_4.md5`) → lấy mẫu 120 câu mới (`lay_mau_test5.py`, seed 2030, loại đợt 1–4) → gán nhãn trước khi chạy (`gan_nhan_cau_doc_lap_test5.py`, 37 câu có sở thích, md5 `nhan_test5.md5`) → đo một lần (`danh_gia_test5.py`): **83,3 % so với 75,0 %** (+8,3 [+3,3; +13,3]*), đoán bừa 32,5 → 20,5 %; bộ cũ 42,5 %. Lỗi còn lại (không sửa trên TEST5): tên tour có “Show …” → Giải trí, “hồ bơi” vẫn → Thiên nhiên ở 3 câu, câu kể lại chuyến đi, “cách chế biến món …” không nhận Ẩm thực.
- Kiểm thử hồi quy 20/20.

## 84. Xác minh toàn bộ danh mục địa điểm (12/11/2026)
- **Trước đó chưa kiểm hết**: rà tay 156 điểm (3 vùng), rà soát có bằng chứng các nhóm điểm bị loại / điểm nổi tiếng thiếu toạ độ / 105 điểm sai rõ (mục 76–78); 995 điểm mở rộng từ nguồn mở (786 từ Overture) chưa đối chiếu từng điểm.
- **`xu_ly/xac_minh_toan_bo.py`** – đối chiếu MỌI điểm trong bộ lập lịch (1 813) với Wikidata (5 144 điểm VN), GeoNames (67 143 mục + tên khác), OSM (đã ghép), Overture (57 235 mục du lịch) – ngoại tuyến; mức bằng chứng tay / hinh_hoc / overture_hv / chi_overture / chi_hanh_vi / khong; cờ lech_toa_do, xa_vung, trung_lap, ten_nghi_ngo, bien_o_vung_noi_dia.
- **Lỗi của phép đối chiếu (bắt được khi kiểm mẫu, đã sửa)**: lần 1 ra 100 % xác nhận – 995 điểm mở rộng cùng `ma_dd = -1` nên tra theo mã ăn theo nhau; lần 2 quy tắc “nằm trong” xác nhận nhầm theo tên thị trấn / tỉnh (“Chợ Đêm Định Quán”, “Vinh Long Square”, “Thủ đô Hà Nội”) và tên đền khác (“Đền Trần” ↔ “Đền Trấn Vũ”) → GeoNames P / A chỉ tính cho làng / bản / phố, “nằm trong” cần phủ ≥ 75 %. Kiểm mẫu 40 điểm: 39 đúng. Thử cờ “tên chứa địa danh hành chính ở xa” → gần như toàn báo nhầm → bỏ.
- **`xu_ly/xac_minh_truc_tuyen.py`** (Wikidata + Nominatim, cùng hàm / bộ đệm / ≤ 1 yêu cầu/giây của rà soát cũ; chỉ gửi tên địa điểm): 44 điểm TỰ XẾP bằng chứng yếu → 14 xác nhận. Quyết định (`ra_soat_du_lieu_toan_quoc.py` THU_CONG, có lý do từng dòng): loại 7 (Dong Van Geopark, Di Sản Tràng An – tên cả vùng, trùng; “Chợ đêm” Mộc Châu – tên chung; Dòng Mến Thánh Giá – nhà dòng; 3 bản trùng: Thác Bạc Sa Pa Lào Cai, Núi Sam Châu Đốc An Giang, Sân Cột Cờ Thung Khe); **19 điểm chỉ có Overture, không tìm thấy → trường mới `an`** (không tự xếp, vẫn tìm / thêm được, nhãn “Chưa xác minh vị trí”); điểm có ≥ 2 tour / ảnh giữ (Sunset Town 30 tour).
- **Điểm ẩn**: mẫu 40 / 648 chỉ có Overture → 9 xác nhận, 3 lệch, 28 không thấy (phần lớn tên tiếng Anh); đọc tay ~15 % rác, ~15–20 % bản tiếng Anh trùng. Loại 18 điểm rác (7 tên phố Đồng Hới, Đường Hòn Chồng, 2 tên huyện, 3 công ty / dự án, trạm dừng, lối đi homestay, 2 tên không xác định) + “Biển Thịnh Long” toạ độ ở Hoàn Kiếm (cờ bien_o_vung_noi_dia). Tệp sửa 1 748 → 1 792 dòng.
- **Kết quả**: 855 điểm tự xếp – **848 (99,2 %) xác nhận vị trí** (155 rà tay + 693 nguồn bản đồ), 7 chỉ có tour / ảnh + Overture; 826 điểm ẩn – 174 xác nhận, 648 chỉ Overture (chưa xác minh từng điểm; ước tính từ mẫu ~15 % rác, ~15–20 % trùng tiếng Anh). Giá / giờ vẫn phần lớn ước lượng theo loại.
- Hồi quy 20/20. Đo lại Chương 4 sau khi đổi danh mục (bản cũ `*_truoc_xac_minh.*`).


- Đã đo lại sau khi dọn danh mục (C, 120 lịch): đầy đủ 0,444 / 48,7 km; chỉ phổ biến + luật 0,463 / 45,2 km (−0,019*, +3,5 km*); 32 vùng: AI − không AI +0,0 [−3,4; +3,5] km/ngày, 0 điểm sai được xếp. Chương 4 (4.6.3, 4.6.5, 4.9.1) đã cập nhật.

## 85. Khắc phục triệt để các hạn chế còn lại của danh mục (13/11/2026)

- **Vị trí**: tra trực tuyến (Wikidata + Nominatim, `xu_ly/xac_minh_truc_tuyen.py --con-lai`) MỌI điểm còn bằng chứng yếu (659 điểm). Quy tắc đặt trước: điểm tự xếp không xác minh được → ẩn; điểm ẩn không xác minh được và không có tour / ảnh → loại. Kết quả: 60 xác nhận; **566 điểm loại**; 4 điểm tự xếp → ẩn; 3 điểm tự xếp kiểm tay toạ độ (Sunset Town, Long Beach – Phú Quốc; bãi Hùng Thắng – Hạ Long). Nay **841/841 điểm tự xếp đã xác minh** (155 tay, 683 nguồn bản đồ, 3 kiểm tay toạ độ); 24 điểm chỉ hiện khi tìm còn chỉ khớp Overture nhưng có tour / ảnh → giữ nhãn “chưa xác minh vị trí”. Danh mục dùng: 1.111 điểm (1.813 − 702 loại).
- **Trùng tên tiếng Anh / không dấu**: `xu_ly/loc_trung_ten_anh.py` (bỏ dấu, bỏ từ chỉ loại, cùng vùng ≤ 1,5 km, giống ≥ 0,9) → 12 cặp, kiểm tay 2 cặp trùng thật (Hang Pắc Bó ↔ Pác Bó; Vườn Hoa Đà Lạt ↔ Vườn Hoa Thành Phố Đà Lạt) → ẩn bản yếu. Giới hạn: tên DỊCH nghĩa (“Red Sand Dunes”) không bắt được bằng quy tắc; phần lớn đã bị loại ở bước vị trí vì chỉ có Overture.
- **Giá / giờ**: 162 điểm tự xếp có giá ước lượng > 0 → 30 giá tra web kèm URL (vd VinWonders Phú Quốc 200.000 → 950.000 đ; ghi “chưa phải bảng giá chính thức” khi nguồn là trang du lịch), 45 kiểm tay không bán vé, 4 loại + 4 ẩn, 6 khung giờ tra web; **~80 điểm vẫn ước lượng theo loại** (nguồn thưa / mâu thuẫn, vd cáp treo Prenn 30k vs 250k). Giờ mở cửa: OSM chỉ 51/1.301 điểm – phần lớn vẫn ước lượng. Nhãn tin cậy bỏ chữ “giá” / “giờ” khỏi “ước lượng theo loại (…)” khi đã tra (`lap_lich_vn._bo_uoc`). Phần còn lại xử lý bằng **báo lỗi của người dùng + quản trị viên sửa trực tiếp** (mục 86).
- Sửa lỗi: tên trong dữ liệu một phần là Unicode NFD → so khớp THU_CONG chuẩn hoá NFC.
- **Đo lại** (C, 120 lịch; SO_LOI_GIAI = 150; bản trước `*_truoc_con_lai.*`): đầy đủ 0,443 / 48,7 km; chỉ phổ biến + luật 0,463 / 45,2 km → đầy đủ − pb **−0,020 [−0,038; −0,003]***, **+3,5 km [+1,3; +5,9]***; bỏ riêng mô hình hành vi −0,2 km [−3,0; +2,4]; chấm động −3,6 km* nhưng chậm 2,0×. 32 vùng: AI − không AI **+1,5 [−1,4; +4,4]** km/ngày (12 vùng xa hơn, 9 gọn hơn > 2 km), 0 lượt điểm sai được xếp (trước rà soát: 23 lượt / 8 vùng – tăng từ 21 vì danh sách điểm sai nay dài hơn), chi phí 8,90 / 8,82 triệu. Kết luận không đổi. Hồi quy 20/20. Chương 4 (4.6.3, 4.6.5, 4.9.1, đoạn xác minh + đoạn giá / giờ) đã cập nhật.

## 86. Tài khoản người dùng và trang quản trị (13/11/2026)

- `web/backend/tai_khoan.py` (CSDL riêng `ung_dung/du_lieu_app/tai_khoan.db`, tách khỏi `hanh_vi.db` để dữ liệu thử nghiệm ẩn danh không gắn email), route `/api/tk/*` và `/api/qt/*` trong `main.py`; giao diện `tai_khoan.jsx`, `TrangTaiKhoan.jsx`, `QuanTri.jsx`; nút “💾 Lưu vào tài khoản” và “⚠️ Báo sai thông tin” trong lịch trình.
- Người dùng: đăng ký / đăng nhập / đăng xuất (mọi thiết bị), lưu lịch → mở lại ở máy khác và sửa tiếp / xuất .ics → cập nhật; đổi tên, xóa lịch; báo lỗi địa điểm + xem phản hồi; hồ sơ sở thích theo tài khoản (gộp với phiên khi đăng nhập); đổi tên, đổi mật khẩu, xóa hồ sơ sở thích, xóa tài khoản.
- Quản trị: tổng quan, người dùng (tìm, cấp / bỏ quyền, khóa, đặt lại mật khẩu tạm, xóa), báo lỗi, sửa địa điểm (giá, giờ, thời lượng, ẩn, loại, hiện lại, hủy) **áp dụng ngay** cho bộ lập lịch gốc và các bản sao trong kho, nhật ký thao tác, xuất CSV.
- Bảo mật: PBKDF2-SHA256 200.000 vòng; token ngẫu nhiên trong cookie HttpOnly SameSite=Lax (CSDL lưu bản băm), 30 ngày; tạm khóa 5 phút sau 5 lần sai; quản trị viên đầu tiên tạo bằng `tao_quan_tri.py`; luôn còn ≥ 1 quản trị viên.
- Kiểm thử: `web/backend/kiem_thu_tai_khoan.py` 52/52 qua API thật với CSDL tạm; chạy thử giao diện bằng Chromium headless (đăng ký → lập lịch → lưu → báo lỗi → mở lại → cập nhật; quản trị: sửa giá từ báo lỗi, đặt lại mật khẩu, lọc địa điểm, nhật ký).
- Giới hạn: không gửi email (quên mật khẩu → quản trị viên cấp mật khẩu tạm); không có xác minh email; cookie `Secure` chỉ bật khi đặt `COOKIE_SECURE=1` (chạy sau HTTPS).

## 87. Tiện ích chuyến đi tham khảo các ứng dụng du lịch phổ biến (13/11/2026)

Đối chiếu chức năng với TripAdvisor, Google Maps, Wanderlog, Splitwise, PackPoint, TripIt; xây phần ứng dụng còn thiếu (`web/backend/tien_ich_chuyen_di.py`, `ChiTietDiaDiem.jsx`, `ChuyenDi.jsx`, `TrangChiaSe.jsx`):

| Tham khảo | Chức năng thêm |
|---|---|
| TripAdvisor / Google Maps | Trang chi tiết địa điểm (vé, giờ, ngày nghỉ, thời lượng, mức tin cậy + nguồn, cảnh báo vị trí chưa xác minh, chỉ đường), **đánh giá 1–5 sao + nhận xét** (mỗi người 1 đánh giá / điểm, sửa / xóa được, phân bố sao), “người đến đây cũng đi”, địa điểm gần (≤ 3 km đường bộ) |
| Google Maps “Đã lưu” | **Yêu thích** – danh sách theo vùng trong trang tài khoản |
| Wanderlog | **Chia sẻ link chỉ xem** `/chia-se/<mã>` (không lộ email / chi tiêu / đặt chỗ), tạo link mới để thu hồi link cũ, tắt chia sẻ; người nhận **chép vào tài khoản** |
| Splitwise / Wanderlog | **Sổ chi tiêu** theo chuyến: thành viên nhóm, khoản chi (hạng mục, người trả, chia cho ai), thực tế so với dự kiến của lịch theo hạng mục, **ai trả ai** (số giao dịch tối thiểu kiểu tham lam, làm tròn 1.000 đ) |
| PackPoint | **Hành lý gợi ý** theo số ngày, vùng biển / núi cao, khí hậu tháng (mưa ≥ 150 mm, nóng ≥ 32 °C, lạnh), dự báo trong lịch, trẻ em / trẻ nhỏ, xe máy, có chùa / di tích; tick, thêm, xóa; gợi ý lại không nhân đôi, giữ dấu tick |
| TripIt | **Đặt chỗ & ghi chú**: vé máy bay / tàu / xe, khách sạn, tour, thuê xe – mã đặt chỗ, giờ, địa chỉ (mở Google Maps), số tiền, ghi chú; xếp theo thời gian |
| – | Số khẩn cấp toàn quốc 113 / 114 / 115 / 112 (không thêm số địa phương vì không có nguồn kiểm chứng) |
| Quản trị | Kiểm duyệt đánh giá (ẩn / hiện / xóa, ghi nhật ký); tổng quan thêm số đánh giá, yêu thích, lịch chia sẻ, khoản chi |

- Kiểm thử: `kiem_thu_tai_khoan.py` 79/79 (thêm 27 phép: đánh giá, yêu thích, chia sẻ + thu hồi + quyền, chi tiêu + tính ai trả ai, hành lý, đặt chỗ, kiểm duyệt); chạy thử giao diện Chromium headless toàn bộ luồng.
- Giới hạn: hành lý là quy tắc cố định, không học; đánh giá của người dùng chưa đưa vào mô hình gợi ý (cần đủ dữ liệu thật); chưa có chỉnh sửa chung nhiều người theo thời gian thực, thông báo đẩy, chế độ ngoại tuyến (PWA), đặt phòng / vé trực tiếp (cần hợp tác đối tác).

## 88. Sửa các hạn chế sửa được bằng code (13/11/2026)

- **Môi trường riêng**: `requirements.txt` (app), `requirements-train.txt`, `requirements-gpu.txt` (phiên bản = bản đã chạy); `tripbuilder\.venv` dựng mới từ `requirements.txt` → **88/88 + 20/20 phép thử đạt** trên môi trường mới. `cai_dat.bat` (tạo .venv + build giao diện), `chay_ung_dung.bat`; `chay_thu_nghiem.bat` / `xem_ket_qua_thu_nghiem.bat` ưu tiên `.venv`, lùi về môi trường cũ. Máy chủ PhoBERT: `NHUNG_PYTHON` → `.venv_gpu` → `massive_steps\external\venv_sthgcn`. Mã dự án không đọc dữ liệu / mã nào từ `massive_steps`.
- **Quên mật khẩu qua email** (SMTP, tắt khi chưa cấu hình): token 30 phút, 1 lần, lưu bản băm; không lộ email đã đăng ký; 3 yêu cầu / giờ; đặt lại → đăng xuất mọi thiết bị. 9 phép thử (gửi thư giả lập).
- **Gán nhãn lần hai** (`train/danh_gia_app/gan_nhan_lan_hai.py`): trang HTML gán nhãn độc lập (xáo thứ tự, không lộ nhãn gốc), Cohen's κ từng nhóm, đánh giá lại mô hình theo nhãn người 2 và nhãn đồng thuận; xuất câu người dùng thật (chỉ phiên đồng ý) từ CSDL thử nghiệm. Đã kiểm code bằng nhãn GIẢ rồi xóa kết quả – **chưa có số đồng thuận thật** (cần người gán thứ hai). Trang cho người B: `results/gan_nhan/test3_B.html`.
- **Chưa làm (cần quyết định / người thật):** lịch nhiều ngày – học máy không giúp (mục 85); ~80 giá vé ước lượng (tra web, không phải sửa code); thử nghiệm người dùng thật.

## 89. Lịch nhiều ngày: hướng a (mô hình “bao gồm”) và hướng b (chỉ phổ biến) (13/11/2026)

- Quy tắc đặt trước trong docstring `train/huong1_hanh_vi/mo_hinh_bao_gom.py` (viết trước khi chạy). Mô hình: LightGBM LambdaMART, nhóm = 1 ngày tour thật, nhãn = điểm có trong ngày, đặc trưng tĩnh (số ngày tour leave-one-out, số người chụp ảnh, phân vị, nhóm, thẻ, thời lượng, giá, km tới tâm vùng). NDCG@10 trên ngày tour B: mô hình 0,666; số ngày tour 0,657; **công thức nổi tiếng hiện tại 0,623** (nguồn ảnh kéo xuống).
- B (4 cấu hình): chọn **bao_gom_10** (giống tour 0,466 so với hiện tại 0,415, chỉ phổ biến 0,435; km 45,1). C một lần: bao_gom_10 − hiện tại giống tour **+0,053***, phủ **+0,039***, km **−3,8***; so với chỉ phổ biến **+0,033***, phủ **+0,043***, km −0,3 (n.s.); **điểm/ngày −0,34*** (ít điểm hơn). Chi tiết `results/bao_gom.md`.
- **Đã áp dụng**: lịch ≥ 2 ngày trong ứng dụng web dùng bao_gom_10 (`dich_vu.NHIEU_NGAY`, `_lap`; `models/bao_gom_app.json` học trên mọi ngày tour, cùng tham số; tắt bằng `BAO_GOM=0`). Lịch 1 ngày, nút “Đổi”, gợi ý: giữ mô hình hành vi. “AI đã giúp gì?” so lịch này với chỉ phổ biến + luật. Hướng b (bỏ hẳn học máy) **không** được chọn vì kém hướng a trên B. Kiểm thử 88/88.
- Hạn chế: ít điểm hơn mỗi ngày; điểm danh mục mở rộng (ma_dd = −1, không có trong dữ liệu đánh giá) nhận điểm thấp nhất → hầu như không được tự xếp trong lịch nhiều ngày; app Streamlit cũ chưa dùng cấu hình mới (`ai_theo_vung.py` đã đo lại, xem dòng dưới); thước đo vẫn là “giống tour”.
- **Đo lại 32 vùng (mục 4.6.5) với cấu hình mới** (`results/ai_theo_vung/bao_gom.json`, `ai_theo_vung.md`): km/ngày bao gồm − chỉ phổ biến **+2,9 [−1,3; +7,1]** (n.s.; trung vị +0,7; 15 vùng xa hơn / 7 gọn hơn > 2 km/ngày), điểm/ngày −0,15 [−0,25; −0,06]*, 0 điểm sai, chi phí 8,95 / 8,82 triệu. Khớp C (km ngang). Đã sửa lỗi trùng tên biến trong `bao_cao()` (lần chạy đầu đo xong nhưng lỗi khi ghi báo cáo).

## 90. Thước đo độc lập với tour cho lịch nhiều ngày (13/11/2026)

- `train/danh_gia_app/giong_tu_tuc.py` (quy tắc đặt trước trong docstring) → `results/giong_tu_tuc.md`. Dùng lại các lịch đã lập ở mục 89 (cột `chu_ky`), so với **ngày đi thật của du khách tự túc** (YFCC + Commons, cùng tập, cùng vùng): giống tự túc (Jaccard lớn nhất), phủ điểm tự túc hay đến (đếm trên tập học). Thước đo phụ, không dùng để chọn cấu hình.
- Kết quả: chỉ **2/30 vùng mới** có ≥ 5 ngày tự túc (12 lịch mỗi tập) – dữ liệu tự túc tập trung ở 3 vùng cũ. C: bao_gom_10 − chỉ phổ biến giống tự túc +0,017 [−0,019; +0,053], phủ −0,035 [−0,167; +0,104] (không khác biệt). B: bao_gom_10 phủ điểm tự túc hay đến **kém cách đầy đủ −0,139 [−0,236; −0,035]*** – dấu hiệu mô hình bao gồm nghiêng về lựa chọn của công ty tour.
- Kết luận: không có bằng chứng mô hình bao gồm làm lịch kém hơn với du khách tự túc trên C, nhưng sức kiểm định thấp; đe dọa “giống tour ≠ tốt cho người dùng” chỉ giảm được bằng thử nghiệm người dùng thật.

## 91. Giá vé – đợt tra web thứ hai (13/11/2026)

- 92 điểm tự xếp còn giá “ước lượng theo loại” > 0 → tra WebSearch (chỉ gửi tên địa điểm công khai). **48 điểm có nguồn**: 47 giá (3 miễn phí: Tháp Trầm Hương – bên ngoài, Hải Đăng Vũng Tàu, Nhà tù Phú Quốc) + King's Garden **ẩn** (phân khu của VinWonders Nha Trang, dùng chung vé). Ghi trong `THU_CONG` của `xu_ly/ra_soat_du_lieu_toan_quoc.py`, mỗi dòng có URL. Nguồn mâu thuẫn → lấy mức cao (an toàn cho ngân sách), ghi cả mức thấp trong lý do.
- Sai lệch lớn: VinWonders Nha Trang 200.000 → **1.050.000**; VinWonders Vũ Yên 200.000 → 650.000; Tràng An 50.000 → 300.000 (từ 1/1/2026, gồm thuyền); Hang Luồn 125.000 → 290.000 (vé tuyến 2 vịnh Hạ Long); Lâm Viên Núi Cấm 200.000 → 340.000; Núi Yên Tử 170.000 → 350.000 (cáp treo). Nhiều điểm nhỏ thấp hơn ước lượng (Bạch Dinh 5.000; Bảo tàng Lâm Đồng 10.000; Nhà cổ Bình Thủy 15.000).
- **Còn 44 điểm** vẫn ước lượng (không tìm thấy nguồn: U Minh Hạ, Cúc Phương, Thành Nhà Hồ, Pô Klong Garai, Rạp Xiếc Trung ương, Núi Tà Cú, …; hoặc chỉ đi theo tour trọn gói: Hang Tiên, Hang Tám Cô). Mọi nguồn là trang du lịch / báo, chưa phải bảng giá chính thức. Giờ mở cửa không tra thêm đợt này.
- **Sửa lỗi phụ thuộc vòng** trong bước 4b của `ra_soat_du_lieu_toan_quoc.py`: quy tắc “điểm tự xếp không xác minh được → ẩn” đọc `tu_xep` từ `xac_minh_toan_bo.csv`, nhưng file này sinh SAU khi đã áp sửa → chạy lại làm **mất cờ ẩn của 4 điểm** (Empty Wall Gallery, Đèo Đá Trắng, Soi Beach, Trang An Garden). Nay dùng thêm trạng thái của danh mục gốc (trừ điểm đã ẩn tay). Đối chiếu trước / sau: chỉ khác 47 dòng giá + 1 dòng ẩn.
- Kiểm thử: hồi quy 20/20 (một lần đầu 19/20 – phép thử “ít di chuyển” dao động do bộ giải dừng theo thời gian, 3 lần chạy lại đều đạt), tài khoản 88/88. Lịch đánh giá Chương 4 (`MO_RONG = 0`, đo độ giống tour / km) không dùng giá vé làm chỉ số chính nên không chạy lại; phép đo 32 vùng (mục 4.6.5) **đã chạy lại với giá mới** (bản cũ lưu ở `results/ai_theo_vung/truoc_gia_web/`): cấu hình sau rà soát AI − không AI −1,0 [−4,1; +2,0] km/ngày (trước +1,5 [−1,4; +4,4]), chi phí 8,87 / 9,00 triệu (trước 8,90 / 8,82); mô hình bao gồm +0,1 [−4,5; +4,6] km/ngày (trước +2,9 [−1,3; +7,1]), trung vị 0,0, 12 vùng xa hơn / 12 gọn hơn, điểm/ngày −0,17 [−0,28; −0,08]* (trước −0,15*), chi phí 8,99 / 9,00 triệu (trước 8,95 / 8,82), 0 điểm sai. Giá đổi làm bộ lập lịch chọn điểm khác ở một số vùng nên km theo vùng dao động lớn (Phong Nha +41,4 → +16,5; Nha Trang −14,4 → −26,0), nhưng kết luận không đổi: không khác biệt có ý nghĩa về km, ít điểm hơn có ý nghĩa. Chương 4 mục 4.6.5 đã cập nhật.

## 92. Giá vé theo ngày / mùa và đánh dấu giá cần kiểm tra lại (13/11/2026)

- **Hạn chế cũ:** mỗi điểm chỉ có một giá cố định, không đổi theo mùa / cuối tuần / lễ Tết; không biết giá nào đã cũ. Không có API công khai cho giá vé tham quan ở Việt Nam (API của các sàn bán vé cần đăng ký đối tác, chỉ phủ điểm có bán vé) → chọn cách bảng giá có thời hạn hiệu lực + công cụ cập nhật, **không** tự sinh hệ số mùa ước lượng.
- **Bộ lập lịch** (`lap_lich_vn.py`): `dd[k]["gia_mua"]` = các dòng (từ ngày, đến ngày, loại ngày `tat_ca | ngay_thuong | cuoi_tuan | le`, giá người lớn / trẻ em / quốc tế, nguồn, ngày kiểm tra). `gia_theo_ngay` chọn dòng theo **ngày đi thật** (`dat_am_lich` đặt `ngay_gia` cho từng ngày; trước vòng ngày = ngày bắt đầu); nhiều dòng khớp → khoảng ngắn hơn trước (đợt lễ / cao điểm nhập riêng), rồi lễ > cuối tuần / ngày thường > mọi ngày, rồi dòng mới hơn. Không khớp / không biết ngày → giá cơ bản như trước (đánh giá Chương 4 không có dòng giá mùa nên **không đổi**). Ngày lễ theo Bộ luật Lao động 2019 điều 112: 1/1, 30 tháng Chạp – mùng 5 Tết, Giỗ Tổ 10/3 âm lịch, 30/4, 1/5, 2/9 + 1/9 (quy ước); nghỉ bù theo năm nhập bằng khoảng ngày. Mỗi điểm trong lịch có `ghi_chu_gia` (vd “Giá ngày lễ 01/01–31/12 (kiểm tra 2026-11-13)”), hiện thành chip trên giao diện.
- **Quản trị** (`tai_khoan.db` bảng `gia_mua`; API `/api/qt/gia_mua`, `/api/qt/gia_can_kiem_tra`; trang Quản trị → 💰 Giá vé và mục “Giá theo mùa” trong hộp sửa địa điểm): bắt buộc ghi nguồn, khoảng ≤ 3 năm, giá 0–50 triệu; áp ngay cho mọi bản sao bộ lập lịch (cùng cơ chế với sửa địa điểm), có nhật ký, hủy được.
- **Đánh dấu giá cũ** (`ung_dung/gia_ve_mua.py`, `xu_ly/kiem_tra_gia_cu.py` → `results/gia_can_kiem_tra.md`): ngày kiểm tra gần nhất lấy từ nhãn nguồn, `kiem_tra_gia.csv`, sửa giá và bảng giá mùa của quản trị. Lúc tạo (13/11/2026, hạn 180 ngày, 840 điểm đang dùng): 630 chưa có nguồn (trong đó **56 có giá ước lượng > 0 đ**, còn lại 0 đ), 52 có nguồn nhưng quá hạn, 113 còn hạn, 45 không bán vé. `--tai-lai`: tải lại trang nguồn (URL công khai đã ghi), so tập số dạng giá với lần trước (`du_lieu_app/van_tay_trang_gia.json`) → `trang_doi`, và báo khi giá đang lưu không còn trên trang. **Không tự sửa giá.** Thử 3 trang: Tháp Bà Ponagar – giá đang lưu không còn trên trang nguồn (cần xem lại).
- **Kiểm thử:** chọn giá theo ngày 8/8 trường hợp (thường, cuối tuần, Giỗ Tổ, đợt 28/4–3/5 trùng cuối tuần và 30/4, ngoài khoảng); lập lịch có ngày đi dùng đúng giá + ghi chú, không ngày → giá cơ bản; phân loại lễ đúng Tết 2027 (05–10/02), Giỗ Tổ 2026 (26/4), 2027 (16/4); hồi quy bộ lập lịch 20/20; tài khoản + quản trị **100/100** (thêm 12 phép thử giá mùa, CSDL tạm); trích giá bỏ số điện thoại / năm / script.
- **Còn lại:** chưa có dòng giá mùa thật nào – cần quản trị viên nhập từ bảng giá có nguồn; bộ phát hiện đổi trang dựa trên số dạng giá nên trang hiển thị bằng JavaScript hoặc ảnh thì không đọc được.

## 93. Dự báo thời tiết cho 32 vùng + hạn dự báo; sửa lỗi các chức năng AI phụ (13/11/2026)

- **Lỗi lớn – dự báo chỉ chạy ở 2/32 vùng:** `thoi_tiet.DIEM` chỉ có Đà Nẵng – Hội An và Huế (từ bản 3 vùng); 30 vùng còn lại **âm thầm** dùng khí hậu trung bình dù người dùng chọn ngày đi. Sửa: toạ độ dự báo = khu khách sạn trong bảng chi phí (cùng điểm tính taxi); sóng (Open-Meteo Marine) tại chính điểm đó. Thử thật: **32/32 vùng có dự báo, 14 vùng ven biển có sóng** (Huế giữ điểm ngoài khơi). Thêm thử lại khi API sóng lỗi (trước: lần lỗi thoáng qua bị lưu đệm 1 giờ không có sóng – gặp ở Phú Quốc, Hạ Long khi thử).
- **Hạn dự báo (quy ước, không chọn trên dữ liệu đánh giá):** giờ mưa từng giờ chỉ dùng khi ngày đi cách hôm nay ≤ 2 ngày; mức mưa cả ngày ≤ 7 ngày (xa hơn → khí hậu trung bình, vẫn hiện dự báo để tham khảo + nhắc cập nhật gần ngày đi); biển động / sóng ≤ 3 ngày (xa hơn → quy tắc an toàn theo khí hậu). Trước: dự báo ngày thứ 16 được tin như ngày mai.
- **Mức mưa ban ngày:** khi có dự báo theo giờ, mức mưa tính trên 7–21 h (ngưỡng mưa to 20 mm/ngày quy theo số giờ). Trước: Sa Pa mưa 0–4 h sáng bị coi là ngày mưa (0,44 → 0,06), lịch né điểm ngoài trời không cần thiết.
- **“Vui chơi giải trí” tránh giờ mưa:** Suối Tranh (Phú Quốc) từng được xếp 14:58 trong khung dự báo dông 14–16 h; nay dời 08:31.
- **Kiểm tra lập lịch có / không dự báo** (13/11/2026, dự báo thật): Phú Quốc ngày dông → bỏ Hòn Rỏi, Hòn Dừa, Bãi Sao (thuyền / biển), thay chùa, di tích, khu du lịch buổi sáng; Hạ Long mưa to 6–10 h → bảo tàng buổi sáng, Vịnh Hạ Long 10:00; ngày đi cách 10 ngày → lịch trùng khí hậu TB (đúng hạn dự báo).
- **AI phụ – thử 8 câu mới + câu biến thể** (không thuộc tập huấn luyện / đánh giá). Đúng: tháng, ngân sách (“4 củ”, “25tr”, “mỗi người”), tuyến nhiều điểm, nhịp, “không muốn đi tàu ra đảo” chỉ tránh biển / đảo (thẻ con), tìm kiếm theo nghĩa (thiền → thiền viện, trẻ con → khu vui chơi, hoàng hôn → Sunset Sanato). Sửa:
  - Số người: “mình với vợ”, “với người yêu” → 2 (trước 1); “có người già đi cùng” → 2; “đi cùng bố mẹ” → 3; “vợ chồng với 2 con”, “bố mẹ và 3 con” → 2 người lớn + số trẻ (trước 2 / 4). Luôn hiện ghi chú để người dùng sửa.
  - “thích bản làng và đèo” thiếu Thiên nhiên → thêm “đèo”, “săn tuyết” vào từ khóa sở thích v2 (sau TEST4 – **chưa đo sạch**; hồi quy: 0/741 câu có sẵn đổi kết quả).
  - **Nơi xuất phát:** “cuối tuần đi đâu gần Sài Gòn” trước lập lịch Ở Sài Gòn. Nay tên vùng chỉ đứng sau “gần / quanh / xung quanh / từ / xuất phát từ / cách” là nơi đi: không có điểm đến → gợi ý vùng trong 250 km đường chim bay (quy ước), xếp theo khí hậu tháng rồi khoảng cách (Sài Gòn → Mỹ Tho, Vũng Tàu, Tây Ninh, Cát Tiên; quanh Hà Nội → Mai Châu, Ninh Bình, Hạ Long, Cát Bà); “từ Hà Nội đi Sapa” → điểm đến Sapa.
  - Hồi quy hiểu câu: `cau_thu.json` / `cau_thu_doc_lap.json` giữ nguyên mọi chỉ số (87,2 % / 83,3 % đúng hoàn toàn).
- **Kiểm thử:** hồi quy bộ lập lịch 20/20; tài khoản + quản trị 100/100; giao diện build được.
- **Chưa sửa (hạn chế dữ liệu):** tìm “đồi chè xanh” chỉ có Đồi Chè Cầu Đất – danh mục thiếu đồi chè Mộc Châu; các kết quả sau là khớp chữ “đồi” (Hòn Đồi Mồi). “Sầm Sơn” (Thanh Hóa) nằm trong vùng Ninh Bình của danh mục.
- **Thời tiết hiện tại** (bổ sung cùng ngày): API `/api/thoi_tiet/{vung}` đã có nhưng giao diện không gọi; số “hiện tại” lấy từ bản lưu đệm dự báo 1 giờ (thử lúc 21:39 còn hiện số 20:45) và ban đêm hiện “☀️ quang”. Sửa: `thoi_tiet.hien_tai` tải riêng (Open-Meteo `current` + `minutely_15` 3 giờ tới), lưu đệm 15 phút trong bộ nhớ, biểu tượng đêm theo `is_day`, cờ `dang_mua` / `sap_mua`; chế độ “Tôi đang đi chuyến này” hiện thời tiết bây giờ (tự làm mới 15 phút) và gợi ý bấm “🌧️ Trời mưa” khi đang / sắp mưa. Lưu ý: “hiện tại” của Open-Meteo là số phân tích của mô hình (lưới ~ vài km), không phải trạm đo; mưa 15 phút ở Việt Nam là nội suy từ dự báo theo giờ.

## 94. Hoàn thiện ứng dụng: dễ dùng hơn + chức năng còn thiếu cho người dùng và quản trị (13/11/2026)

Rà soát các chức năng: phía người dùng đã có khám phá, một câu, lịch trình, chế độ đang đi, tài khoản, lưu / chia sẻ / chi tiêu / hành lý / đặt chỗ, đánh giá, báo lỗi; phía quản trị có tổng quan, người dùng, báo lỗi, địa điểm, giá vé, đánh giá, nhật ký. Thiếu và đã làm:
- **Đường dẫn cho từng trang** (`App.jsx`): `/`, `/mot-cau`, `/tai-khoan/<mục>`, `/quan-tri`, `/huong-dan`, `/quyen-rieng-tu`, `/dieu-khoan`… – nút Quay lại / Tiến của trình duyệt, tải lại trang, gửi link đều đúng trang; tiêu đề tab theo trang; liên kết “Bỏ qua tới nội dung” cho bàn phím / trình đọc màn hình.
- **Menu gọn:** Khám phá · Một câu · Chuyến đi của tôi · Hướng dẫn; chức năng nghiên cứu (So sánh hai lịch, AI) và trang pháp lý vào “⋯ Thêm”. Menu cuộn ngang trên điện thoại.
- **Trang Hướng dẫn + Câu hỏi thường gặp, Chính sách quyền riêng tư, Điều khoản** (`TrangThongTin.jsx`) – viết theo đúng mã nguồn: mã phiên ngẫu nhiên, ghi ẩn danh chỉ khi đồng ý và lưu tách khỏi tài khoản, mật khẩu băm PBKDF2, cookie HttpOnly 30 ngày, Open-Meteo chỉ nhận toạ độ vùng, OSM / Wikimedia tải trực tiếp từ trình duyệt, xóa tài khoản xóa dây chuyền (báo lỗi giữ lại nhưng bỏ liên kết).
- **Tải dữ liệu của tôi** (`/api/tk/xuat_du_lieu`, JSON): mọi bảng có `id_nd` hoặc `id_lich` của người dùng (tự dò bảng); không xuất băm mật khẩu, phiên, trạng thái nội bộ.
- **In / Lưu PDF lịch trình:** bản in riêng gồm **mọi ngày** (giao diện chỉ hiện 1 ngày), giờ, điểm, vé, giờ mở cửa, giá theo mùa, quán ăn gợi ý, thời tiết, chi phí ngày.
- **Chuyến sắp tới:** người đã đăng nhập thấy chuyến đã lưu bắt đầu trong 30 ngày (còn N ngày, nhắc cập nhật dự báo khi ≤ 7 ngày).
- **Quản trị – 📢 Thông báo** (bảng `thong_bao`): thông tin / cảnh báo, chung (băng đầu trang, người dùng đóng được) hoặc theo vùng (hiện trong lịch trình có vùng đó), có khoảng ngày hiển thị, gỡ được, ghi nhật ký.
- **Quản trị – 🏨 Chi phí vùng** (bảng `sua_chi_phi`): sửa giá phòng 3 mức, ăn uống 3 mức, taxi theo vùng; bắt buộc lý do / nguồn; áp ngay cho mọi bản sao bộ lập lịch (cùng cơ chế sửa địa điểm), hủy → về giá gốc của dữ liệu.
- **Kiểm thử:** tài khoản + quản trị **112/112** (thêm 12: thông báo – quyền, kiểm tra, thứ tự cảnh báo trước, thông báo tương lai chưa hiện, gỡ; chi phí – quyền, bắt buộc lý do, bản sao bộ lập lịch dùng giá mới, hủy về gốc; tải dữ liệu – có lịch / đánh giá, không có băm mật khẩu, cần đăng nhập); 8 đường dẫn trang trả về ứng dụng; giao diện build được. **Chưa kiểm tra bằng trình duyệt thật** (hiển thị, bản in).
- **Chưa làm:** quản trị **thêm địa điểm mới** – điểm mới cần vector tìm kiếm, điểm mô hình gợi ý / bao gồm, thời lượng, ước lượng giá để bộ lập lịch dùng như điểm cũ; hiện thêm qua quy trình dữ liệu (`xu_ly/`) rồi khởi động lại. Chế độ tối, ứng dụng ngoại tuyến (PWA) chưa có.

## 95. Quản trị thêm địa điểm mới (14/11/2026)

- **Lưu:** bảng `dia_diem_them` (tai_khoan.db): vùng, tên, loại, tọa độ, thời lượng, giờ mở / đóng, ngày nghỉ, giá vé, mô tả, **nguồn bắt buộc**, mức nổi tiếng (ít / trung bình / nổi tiếng), vector mô tả. Kiểm tra: tọa độ trong Việt Nam và không xa tâm vùng quá max(60 km, 1,3 × điểm xa nhất hiện có); không trùng tên (bỏ dấu) trong vùng; đóng sau mở, khung giờ ≥ thời lượng; không nghỉ cả tuần. Biểu mẫu có bản đồ bấm chọn vị trí, gợi ý thời lượng / giờ = trung vị các điểm cùng loại trong vùng, cảnh báo điểm đã có trong 500 m.
- **Vào bộ lập lịch khi NẠP** (khởi động hoặc nút "Nạp lại dữ liệu" – chạy nền ~15 s với 1 bản sao bộ lập lịch, tạm thêm 1 bộ nhớ bộ lập lịch, không tắt máy chủ). Điểm nối vào **cuối** danh mục (`lap_lich_vn._noi_diem_them`, `ma_dd = -1` như điểm mở rộng) → chỉ số điểm cũ không đổi → phiên người dùng giữ nguyên, hồ sơ cá nhân dựng lại với vector mới. Gỡ điểm: loại khỏi gợi ý ngay, lần nạp sau không còn.
- **Giá trị mặc định (LỰA CHỌN THIẾT KẾ, chưa chọn trên dữ liệu):** mức nổi tiếng = phân vị 25 / 50 / 75 % số lượt tour của các điểm đang hiện cùng vùng (`PHAN_VI_NOI_TIENG`); mô hình hành vi / ma trận cùng ngày: giá trị trung tính như điểm mở rộng; vector = mã hóa "tên. Loại: nhóm. mô tả" bằng cùng mô hình của tệp vector (máy chủ nhúng, chế độ tài liệu) – máy chủ không chạy → trung bình vector cùng loại trong vùng (đánh dấu "vector tạm", lần nạp sau mã hóa bù). Mô hình chỉ học thật về điểm mới ở lần tạo lại dữ liệu / huấn luyện lại (`xu_ly/`, `train/`).
- **Không ảnh hưởng số liệu đã báo cáo:** mặc định không có điểm thêm (`BoLapLichVN(diem_them=None)`), đường đi cũ y nguyên; `vector_app()` trả đúng tệp vector khi không có điểm thêm.
- **Kiểm thử:** `web/backend/kiem_thu_dia_diem_moi.py` **29/29** trên CSDL tạm (9 trường hợp từ chối, thêm, trùng khi chờ nạp, nạp lại + chặn nạp chồng, phiên giữ nguyên, điểm vào lịch / trang chi tiết / tìm theo tên / tìm theo câu, gỡ → loại ngay, nhật ký, quyền); kiểm thử bộ lập lịch: chỉ số cũ không đổi, ma trận 1815 × 1815, ngày nghỉ được tôn trọng, lịch Hà Nội không đổi. Tài khoản + quản trị vẫn 112/112. Chưa thử trong trình duyệt thật.

## 96. Tìm theo câu: vùng rất khớp bị ẩn vì mưa bão (14/11/2026)

- Ca người dùng báo: "Tôi muốn đi khám phá ẩm thực và văn hóa di tích" (tháng 11) không có Huế. Theo độ khớp Huế hạng 5, Đà Nẵng – Hội An hạng 3; quy tắc khí hậu (mục xếp tầng, results/xep_tang_khi_hau.md) đưa vùng mưa bão miền Trung xuống sau mọi vùng khác nên cả hai rơi khỏi 6 thẻ.
- Sửa (giao diện, KHÔNG đổi 6 thẻ đã đánh giá): `dich_vu.tim` trả thêm `mua_bao` = vùng trong 6 hạng đầu theo độ khớp nhưng bị đẩy ra vì mưa bão tháng đó; trang Khám phá hiện chúng dưới 6 thẻ kèm cảnh báo.
- Hạn chế còn lại (không sửa vì cấu hình xếp hạng đã chọn trên val / báo cáo test, results/tim_vung.md; cần câu người dùng thật có nhãn): điểm vùng = trung bình 3 địa điểm khớp nhất → vùng có vài đình / văn miếu khớp chữ (Cần Thơ: Đình Bình Thủy 1,00) vượt vùng di sản lớn; "ẩm thực" gần như không đóng góp vì danh mục tham quan không có quán ăn.

## 97. Mở rộng chức năng người dùng + quản trị (14/11/2026)

Người dùng:
- **(1) Nhãn câu tìm kiếm thật**: sự kiện `chon_vung_tim` (chỉ khi đồng ý ghi, chỉ nhận câu khớp lần tìm gần nhất của phiên). `train/huong2_cosine/nhan_cau_nguoi_dung.py`: nhãn mạnh = bấm vùng rồi lập lịch có vùng đó trong 60 phút. **Quy tắc đặt trước** (docstring): đánh giá khi ≥ 200 nhãn mạnh từ ≥ 100 phiên; dev / test 50/50 theo phiên; chọn (a, K, λ) trên dev, test một lần, bootstrap 2.000; chỉ *đề nghị* đổi khi cận dưới KTC > 0. Lệch chọn: người dùng chủ yếu bấm vùng đã hiện. Hiện **0 nhãn** (results/nhan_cau_nguoi_dung.md). Nhánh đánh giá đã thử chạy trên dữ liệu giả lập (không báo cáo).
- **(2) Ẩm thực**: câu tìm nhắc ăn uống → mỗi thẻ vùng thêm chip số liệu thật (số quán Michelin / báo chí đã rà soát, hoặc số quán OSM; % câu mô tả tour có trải nghiệm ẩm thực, `xu_ly/thong_ke_am_thuc_vung.py` → `ung_dung/am_thuc_vung.json`). KHÔNG đổi xếp hạng. Đã thử trích món đặc sản từ câu tour → nhiễu ("núi rừng", "sầm uất trên sông") nên **không dùng**. Tỷ lệ câu tour đo mức tour nhấn mạnh ăn uống, không phải chất lượng ẩm thực (Huế 2,9 %).
- **(3) Trang AI**: thêm thẻ "Tìm điểm đến theo câu" (số từ results/tim_vung.md) và mục "Chức năng dùng luật – không phải học máy".
- **(4) Chỉnh lịch bằng câu** (`web/backend/sua_bang_cau.py`, LUẬT): bỏ / đổi / giữ / thêm điểm, bớt / ưu tiên loại điểm, "ngày N thong thả hơn" (giới hạn số điểm ngày đó = hiện có − 1, tạm đặt trên bộ lập lịch `gioi_han_ngay`), nhịp cả chuyến. Câu có dấu so trên chữ có dấu (tránh chợ/chỗ, chùa/chưa, đền/đến, bỏ/bộ). Phần không hiểu báo lại nguyên văn. Hạn chế: không hỗ trợ "chuyển sang buổi chiều / sang ngày khác"; thêm điểm thì bộ lập lịch tự chọn ngày; lập lại có thể đổi cả ngày khác.
- **(5) Bình chọn nhóm**: qua link chia sẻ, không cần tài khoản, nhập tên, 👍/👎 từng điểm (1 phiếu / người / điểm theo mã ngẫu nhiên trình duyệt, tối đa 50 người / lịch); chủ lịch thấy tổng hợp. Chia tiền / chi tiêu theo thành viên **đã có từ trước** (mục 6 – không làm lại).
- **(7) Dự báo đổi**: lịch đã lưu, ngày trong 7 ngày tới: so dự báo lúc lập với dự báo mới (`thoi_tiet.thay_doi`) hoặc báo mưa to (≥ 0,5) / biển động / nắng nóng nếu lúc lập còn xa → nhắc ở trang đầu + lịch đã lưu, nút "Lập lại theo dự báo mới" (giữ tuyến, ngân sách, điểm người dùng chọn; xem rồi mới lưu).
- **(9) PWA + chế độ tối**: manifest, biểu tượng, service worker (khung app; API lịch đã lưu / chia sẻ / thời tiết mạng-trước, mất mạng dùng bản lưu; ô bản đồ OSM đã xem ≤ 400; đăng xuất xóa bản lưu API). Backend đặt MIME rõ ràng cho .js / .webmanifest, chặn đường dẫn ra ngoài dist. Chế độ tối theo máy hoặc chọn tay.
- **(10) Tiếng Anh**: khung trang + 286 chuỗi một dòng của các trang chính (Khám phá, Một câu, Lịch trình, Tài khoản, Chuyến đi, Chi tiết địa điểm, Chia sẻ). **Chưa dịch**: chuỗi nhiều dòng / trộn số liệu, trang Hướng dẫn / Quyền riêng tư / Điều khoản, trang quản trị, và mọi nội dung máy chủ sinh ra (lý do gợi ý, cảnh báo, tên địa điểm). Câu tìm kiếm / một câu vẫn cần tiếng Việt.

Quản trị:
- **(8) Chuyến liên vùng có nguồn** (bảng `chuyen_lien_vung`): máy bay / tàu / xe khách / tàu thủy, giá, thời gian, giờ khởi hành, ngày chạy, nguồn bắt buộc; hai chiều tùy chọn. Lịch dùng chuyến có nguồn (ưu tiên cùng loại với ước lượng, rẻ nhất), giờ rời khách sạn theo giờ khởi hành; hiện nhãn "giá có nguồn" / "ước lượng" và các lựa chọn khác. **Chưa nhập chuyến thật nào** – mọi chặng vẫn ước lượng tới khi quản trị nhập.
- **(11) Nghi vấn dữ liệu** (`web/backend/kiem_du_lieu.py`, luật): lưu trú / bất động sản, cơ sở kinh doanh, xa vùng (> 1,5 × phân vị 95), trùng (≤ 60 m, tên giống), thời lượng > giờ mở; bỏ qua điểm đã loại; "không phải lỗi" lưu bảng `nghi_van_bo_qua`. Trên dữ liệu hiện tại: 6 nghi vấn ở điểm đang hiện. **Đính chính**: điểm "Dự Án Căn Hộ Biển Hạ Long" mà tôi báo là đang hiện thực ra **đã bị loại khỏi gợi ý** từ rà soát trước (`sua_du_lieu_toan_quoc.csv`); cột `an = 0` không phản ánh việc loại.
- **(12) Chất lượng**: theo vùng – lịch tạo, lượt điểm hiện, bỏ / đổi, tỷ lệ bỏ (khi hiện ≥ 5), báo lỗi chờ, nghi vấn, giá cần kiểm; điểm hay bị bỏ. Chỉ số mô tả, không có nhóm đối chứng.
- **(13) Sao lưu / khôi phục** `tai_khoan.db`: SQLite backup API; tự động khi khởi động + mỗi 6 giờ kiểm tra (bản mới nhất > 24 giờ → tạo); giữ 30 bản; tải về; khôi phục phải gõ lại tên bản, kiểm tra toàn vẹn + có quản trị viên, tự sao lưu bản hiện tại trước, rồi nạp lại bộ lập lịch.

Kiểm thử (CSDL tạm): `kiem_thu_nguoi_dung_mo_rong.py` **28/28**, `kiem_thu_quan_tri_mo_rong.py` **31/31**, `kiem_thu_dia_diem_moi.py` 29/29, `kiem_thu_tai_khoan.py` 112/112; giao diện build được. **Chưa thử trong trình duyệt thật**: giao diện tối, PWA ngoại tuyến / cài đặt, bản đồ, tiếng Anh.

## 98. Mô hình gợi ý của APP thiên về du khách tự túc (01/12/2026) – CHỈ ứng dụng, báo cáo không đổi

- **Lý do.** App gọi mô hình module 1 với `nguon_that = 1` (du khách tự đi). Đây là nhóm yếu nhất: trên C, NDCG@10 nhóm tự túc khoảng 0,44, nhóm tour khoảng 0,70, vì 72 % hành trình là tour.
- **Tìm thêm dữ liệu.** Không có nguồn lớn miễn phí không cần tài khoản: Flickr API chỉ cấp khóa cho tài khoản Pro; Semantic Trails 2018 không có tọa độ; FSQ OS Places bị khóa trên HF. Phần thu được: 90 hành trình (≥ 2 điểm) dựng lại từ ảnh Wikimedia Commons chụp 2004–2014 đã có trong bộ nhớ đệm.
  - Script: `xu_ly/them_commons_truoc_2015.py`.
  - Bỏ ảnh trùng YFCC (cùng giây chụp, ≤ 300 m).
  - Người đã thuộc B / C bị bỏ; người mới vào A.
- **Chọn phương án.**
  - Script: `train/huong1_hanh_vi/thu_tu_tuc.py`. Lưới gồm {A, A + Commons} × trọng số tự túc w ∈ {1, 2, 3, 5}, 3 seed.
  - Quy tắc đặt trước: trên B, chọn NDCG@10 tự túc cao nhất với điều kiện NDCG@10 chung trên B không giảm quá 0,002.
  - Phương án được chọn: **A + Commons, w = 3**.
- **Kiểm lại 5 seed** (`thu_tu_tuc_kiem_lai.py`, `results/thu_tu_tuc_kiem_lai.md`), trên C:

  | Nhóm | Gốc | Phương án | Chênh [KTC 95 %] |
  |---|---|---|---|
  | Tự túc (456 lần) | 0,4422 | 0,4577 | **+0,0155 [+0,0043; +0,0266]*** |
  | Chung | | | −0,0034* |
  | Tour | | | −0,0068* |

  Cả 5 seed đều tăng ở nhóm tự túc. Trên B, nhóm tự túc chỉ +0,0051 (không ý nghĩa), nên mức tăng trên C cần đọc thận trọng. Vì số chung giảm nhẹ, **báo cáo vẫn dùng mô hình cũ** (`lgbm_hanh_vi_toan_quoc.txt`); chỉ bản app đổi.
- **Bản app** (`train/huong1_hanh_vi/ban_app_tu_tuc.py`, làm như bước 7):
  - Số cây = trung vị dừng sớm 5 seed: 319 (235–409); bản cũ 438.
  - Train lại trên 7.340 hành trình (1.127 tự túc), 15.223 lần dự đoán.
  - Bảng thống kê app (`mo_hinh_hanh_vi_toan_quoc.py`) đọc `du_lieu_them` trong `_cau_hinh.json` nên tính cả hành trình Commons.
  - Bản cũ sao lưu ở `models/ban_truoc_tu_tuc/`.
  - Mô hình lai của nút "Đổi" (`lai_app` + `sasrec_app`) **không đổi**, vì chưa đánh giá phương án này cho mô hình lai. Nó vẫn đọc bảng thống kê mới (thêm khoảng 1,2 % hành trình).
- **Ảnh hưởng lên lịch** (135 yêu cầu: 15 vùng × 3 ngân sách × 2–4 ngày, cấu hình mặc định):

  | | Mô hình cũ | Mô hình mới |
  |---|---|---|
  | Lịch giống hệt | 97/135 | |
  | Yêu cầu có tập điểm khác | | 26 |
  | Độ trùng tập điểm (Jaccard TB) | | 0,967 |
  | Tổng số điểm | 1.723 | 1.717 |
  | Ngày ≤ 1 điểm | 39 | 44 |
  | Vượt ngân sách | 0 | 0 |
  | Chi TB (triệu) | 7,100 | 7,093 |

  Chạy lặp lại: mô hình cũ ra 135/135 lịch giống hệt, mô hình mới 133/135, nên khác biệt là do mô hình chứ không phải dao động OR-Tools. Năm ngày ≤ 1 điểm tăng thêm (Sa Pa, Hà Giang, Phong Nha) **không phải ngày bị bỏ đói ngân sách**: trần ngày ≥ 0,39 × mức trung bình/ngày và chi thực < trần. Chúng là điểm xa bị tách riêng (Thác Tiên Sa, Cầu Kính Rồng Mây, Đèo Ngang) hoặc điểm được chia lại giữa các ngày.
- **Kiểm thử** (chạy tuần tự): hồi quy `kiem_thu_hoi_quy.py` 21/21 (gồm ca Hạ Long không bỏ đói ngày); `kiem_thu_tien_ich` 48/48; `kiem_thu_nguoi_dung_mo_rong` 29/29; `kiem_thu_quan_tri_mo_rong` 31/31; `kiem_thu_tai_khoan` 112/112; `kiem_thu_tro_ly_ai` 58/58; `kiem_thu_phan_tich_hanh_vi` 66/66.
- **Lưu ý bảo trì.** Chạy lại `train_hanh_vi_toan_quoc.py` sẽ ghi đè bản app bằng cách cũ (đã ghi chú ở bước 7). Sau đó cần chạy lại `ban_app_tu_tuc.py`, rồi `mo_hinh_hanh_vi_toan_quoc.py`.
- **Hạn chế.**
  - Mức tăng nhỏ: +0,0155 NDCG@10 ở nhóm tự túc, phải đổi lấy −0,0068 ở nhóm tour.
  - Bản app train trên cả C nên không đo lại được; con số trên là của mô hình học trên A + Commons.
  - Không có đánh giá với người dùng thật.

## 99. "Đi tiếp đâu?" + theo dõi mô hình gợi ý khi dùng thật (01/12/2026)

- **🧭 Đi tiếp đâu?** (`gan_toi.di_tiep`, `POST /api/di_tiep`, hộp "Gần tôi") dùng mô hình module 1 **đúng bài toán của nó**: biết các điểm đã đi, xếp hạng điểm kế tiếp.
  - App gọi mô hình với `nguon_that = 1`, tức nhóm vừa được cải thiện ở mục 98.
  - Lịch sử gồm điểm đang đứng (≤ 250 m) và các điểm người dùng bấm "Đã đến" hôm nay. Danh sách "Đã đến" chỉ lưu trên trình duyệt.
  - Ứng viên: hôm nay mở cửa, tới nơi chờ ≤ 30 phút, còn đủ giờ tham quan, trong 2,5 km (đi bộ) hoặc 10 km (xe).
  - Đang đứng tại một điểm: xếp thuần theo điểm mô hình, vì mô hình đã có khoảng cách từ điểm cuối. Không đứng ở điểm nào: hạng phân vị của mô hình trừ phạt thời gian đi.
  - Chưa có lịch sử: xếp theo độ nổi tiếng + gần, và nói rõ điều đó.
  - Lý do lấy từ thống kê của chính dữ liệu học, ví dụ "49 hành trình đi thẳng từ Văn Miếu tới đây"; chỉ hiện khi ≥ 2 hành trình.
- **Ví dụ** (09:30 thứ Tư):

  | Đứng tại | Gợi ý theo thứ tự |
  |---|---|
  | Văn Miếu | Hồ Hoàn Kiếm, Chùa Một Cột, Hồ Tây, Chùa Trấn Quốc, Hồ Văn |
  | Đại Nội | Thế Miếu, Duyệt Thị Đường, Điện Kiến Trung, Chợ Đông Ba / Chùa Thiên Mụ (khi đi xe) |
  | Chùa Cầu | Các nhà cổ Tấn Ký, Đức An, Phùng Hưng |

- **Chưa đánh giá riêng.** Mô hình được đánh giá ngoại tuyến ở bài toán điểm kế tiếp (mục 98). Bộ lọc giờ mở cửa / bán kính và cách xếp khi không đứng ở điểm nào là **luật**, chưa được đo.
- **Ghi phiên bản mô hình vào nhật ký** (`ghi_hanh_vi.ghi_lich_trinh` → `mo_hinh`; `hien_di_tiep`; `chon_di_tiep` ghi hạng gợi ý được chọn).
  - Trang quản trị có mục "Mô hình gợi ý" (`phan_tich_hanh_vi.theo_mo_hinh`).
  - Theo từng phiên bản: tỷ lệ điểm bị bỏ / đổi (trên điểm ở lần hiện **đầu** của mỗi lịch), tỷ lệ chốt, sao trung bình, tỷ lệ chọn gợi ý "Đi tiếp đâu?" và MRR thực tế.
  - Nhận định chỉ xuất hiện khi 2 bản đều có ≥ 5 lịch, và ghi rõ là **so sánh trước / sau, không phải thử nghiệm ngẫu nhiên** (khác thời điểm, khác người dùng).
- **Riêng tư.** Vị trí không lưu. Nhật ký "Đi tiếp đâu?" (chỉ khi đồng ý ghi) **không có tọa độ, không có tên nơi**, chỉ có số gợi ý, cách xếp, phiên bản và hạng được chọn.
- **Kiểm thử.**
  - `web/backend/kiem_thu_dot7.py` **48/48**.
  - Kiểm thử giao diện: 91 phép cũ đạt; bước 25 mới đạt **7/7** khi chạy riêng (ban ngày, trình duyệt Edge thật).
  - Chạy lại các bộ liên quan, đều đạt: `kiem_thu_phan_tich_hanh_vi` 66/66, `kiem_thu_tinh_nang_moi` 66/66, `kiem_thu_dot4` 34/34, `kiem_thu_quan_tri_mo_rong` 31/31, `kiem_thu_nguoi_dung_mo_rong` 29/29.
- **Hạn chế.**
  - Lịch sử "Đã đến" phụ thuộc người dùng tự bấm; app không tự nhận điểm đã đi trong chế độ này.
  - Bán kính là đường chim bay.
  - Giờ mở cửa theo dữ liệu của app.
  - Chưa có người dùng thật, nên bảng theo phiên bản hiện trống.

## 100. Năm chức năng phụ ngoài lập lịch và gợi ý (03/12/2026)

Trước khi làm, đã rà lại các chức năng đã có từ trước: bình chọn điểm trong nhóm, chia tiền, lượng CO₂, xuất .ics, chế độ thong thả cho người già / trẻ em, nghe giới thiệu ở trang chi tiết. Các chức năng này giữ nguyên.

- **Thuyết minh khi tới nơi** (`LichTrinh.jsx`, `ThuyetMinh`). Trong ngày đang đi, mỗi điểm có nút "Nghe thuyết minh". Khi app nhận ra người dùng tới điểm, có thể bật tự đọc. Nội dung là tóm tắt của điểm, thiếu thì lấy đoạn giới thiệu Wikipedia. Đọc bằng giọng tiếng Việt có sẵn của trình duyệt; máy không có giọng tiếng Việt thì nút ẩn.
- **Thiết yếu gần tôi** (`thu_thap/tien_ich_osm.py` → `ung_dung/tien_ich_osm.csv`; `gan_toi.tien_ich_gan`; thẻ "Thiết yếu" trong "Gần tôi").
  - 10.700 nơi lấy từ OpenStreetMap trong 3 km quanh điểm của app: ATM / ngân hàng 5.117, nhà thuốc 1.461, cây xăng 1.265, y tế 1.252, nhà vệ sinh 810, công an 584, trạm sạc 211.
  - Xem tất cả: mỗi loại 3 nơi gần nhất. Lọc một loại: 8 nơi. Có trạng thái mở cửa nếu OSM ghi giờ.
  - **Hạn chế.** Chỉ có dữ liệu quanh điểm của app, ra xa hơn 3 km thì trống. OSM ở Việt Nam thiếu nhiều: Cà Mau và Mộc Châu 0 nơi (điểm của app ở xa thị trấn), Lý Sơn 2, Cao Bằng 8. Chưa rà soát tay; tên và giờ theo người đóng góp OSM.
- **Lễ hội trong chuyến** (`data_vn/toan_quoc/le_hoi.csv`, `web/backend/le_hoi.py`; trường `le_hoi` của lịch trình; khối "Lễ hội, sự kiện trong chuyến").
  - 17 dòng có nguồn, chủ yếu theo lịch lễ hội của Tổng cục Du lịch. Gồm 6 ngày lễ toàn quốc (Tết, Phật Đản, Vu Lan, Trung Thu, Quốc khánh, Tết Dương lịch) và lễ hội riêng của 9 vùng.
  - Từng ngày của chuyến được đổi sang âm lịch (thuật toán Hồ Ngọc Đức) rồi so. Ví dụ Trung Thu rơi vào 25/09/2026, Tết là 06/02/2027.
  - Festival Hoa Đà Lạt chỉ có vào năm lẻ. Festival Huế 2026 và lễ hội sầu riêng Đắk Lắk 2026 theo ngày cụ thể đã công bố.
  - **Hạn chế.** Danh sách chưa đầy đủ. Ngày cụ thể của các lễ hội thay đổi theo năm cần cập nhật tay mỗi năm. Tháng nhuận âm lịch bị bỏ qua.
- **"Đây là đâu?" – nhận diện địa danh qua ảnh** (`web/backend/nhan_dien_anh.py`, `POST /api/nhan_dien_anh`; mục trong "Gần tôi").
  - Lớp 1: tọa độ GPS trong EXIF của ảnh → các điểm của app trong 1 km.
  - Lớp 2: CLIP ViT-B/32 (bản ONNX lượng tử hóa, 89 MB, chạy bằng onnxruntime, không cần GPU). Ảnh được so với 703 ảnh Commons của 207 điểm (`thu_thap/anh_nhan_dien.py` → `models/clip/chi_muc_anh.npz`). Ngưỡng độ giống là 0,75.
  - Có cả GPS và ảnh: GPS lọc ứng viên, khoảng cách chiếm 0–0,5 điểm. Phần hình chỉ cộng khi độ giống vượt ngưỡng, để điểm không có ảnh Commons không bị điểm bên cạnh vượt lên.
  - **Đo thử.** Bỏ ra từng ảnh trong chỉ mục, tìm trong các ảnh còn lại (654 ảnh của các điểm có ≥ 2 ảnh). Đúng ngay vị trí đầu 48%, đúng trong 5 gợi ý 67%. Ở ngưỡng 0,75 có 11% ảnh không được gợi ý. Vì vậy khi chỉ dựa vào hình, giao diện ghi "có thể nhầm, hãy đối chiếu".
  - **Riêng tư.** Ảnh chỉ xử lý trong bộ nhớ, không lưu, không ghi nhật ký; giới hạn 8 MB, 20 lần / phút.
  - **Hạn chế.** Chỉ 207 / 827 điểm có ảnh để so. Ảnh Commons nhiều cảnh bên trong và cận cảnh. Chưa đo trên ảnh người dùng chụp thật.
- **Quà đặc sản mang về** (`data_vn/toan_quoc/dac_san_qua.csv`, `web/backend/dac_san_qua.py`; trường `qua_dac_san`; khối thu gọn trong lịch trình). 26 món của 14 vùng, mỗi vùng tối đa 3 món. Có nơi mua, giá tham khảo nếu bài viết ghi, và nguồn (cẩm nang du lịch Vinpearl / VinWonders, Mia, Sun Group, VnExpress). Giá theo bài viết, không phải giá niêm yết. 19 vùng chưa có dữ liệu thì khối ẩn.
- **Kiểm thử.**
  - Bộ mới `web/backend/kiem_thu_tinh_nang_12_2026.py` **29/29**, dùng CSDL tạm và ảnh tạo trong bộ nhớ, có thêm một ảnh Commons thật.
  - Chạy lại các bộ liên quan, đều đạt: `quan_noi_tieng` 12/12, `chi_tiet_dia_diem` 29/29, `vung_khe_sanh` 19/19, `tinh_nang_moi` 66/66, `cong_cu_moi` 77/77, `dot3` 36/36, `dot4` 34/34, `dot5` 24/24, `dot7` 48/48, `tien_ich` 48/48, `noi_di` 20/20, `tro_ly_ai` 83/83.

## 101. Hoàn thiện năm chức năng phụ và cùng sửa lịch (03/12/2026)

- **Quà đặc sản đủ 33 vùng.** `dac_san_qua.csv` tăng từ 26 món / 14 vùng lên 68 món / 33 vùng (thêm 19 vùng, có cả Khe Sanh). Mỗi món có nơi mua và nguồn; giá chỉ ghi khi bài viết có. Nhiều vùng nhỏ (Mai Châu, Cao Bằng, Phong Nha) nguồn không ghi giá hay địa chỉ cửa hàng cụ thể nên chỉ ghi chợ / khu bán.
- **Xếp lễ hội vào đúng ngày** (`dich_vu.them_vao_ngay`, hành động `them_ngay`).
  - 7 lễ hội gắn với một điểm trong app (cột `diem_app`: Phố cổ Hội An, Sông Hàn, Động Hương Tích, Đại Nội, Tháp Pô Klong Garai). Khối lễ hội có nút "Xếp … vào ngày N".
  - Cách làm: thêm điểm như "Thêm vào lịch"; nếu điểm rơi sang ngày khác thì chuyển về ngày lễ hội bằng ràng buộc `phan_ngay` của kéo thả; ngày đã kín thì thử đổi chỗ 1 điểm ít nổi tiếng hơn.
  - Lễ hội ở xa (Chùa Hương cách Hà Nội ~1 giờ 45 phút) không vừa cách trên → **dành ngày đó** cho điểm lễ hội; các điểm cũ của ngày được đưa sang các ngày khác cùng vùng, bộ lập lịch giữ điểm giá trị hơn. Ví dụ Hà Nội 20/02/2027: Văn Miếu, Lăng Bác, Hồ Hoàn Kiếm chuyển sang ngày 2–3, bỏ các điểm ít nổi tiếng hơn. Thông báo liệt kê điểm bị bỏ; có Hoàn tác.
  - Điểm đã nằm ở một ngày lễ hội (của lễ này hoặc lễ khác cùng điểm) thì chỉ báo "đã có", không đề nghị chuyển (tránh kéo Phố cổ khỏi đêm Trung Thu sang "Đêm phố cổ").
- **Bệnh viện, nhà thuốc từng ngày + trong khối khẩn cấp** (`gan_toi.thiet_yeu_quanh`). Mỗi ngày của lịch có bệnh viện (ưu tiên tên "Bệnh viện" vì OSM gộp bệnh viện / phòng khám / bác sĩ) và nhà thuốc gần nhất trong 5 km quanh tâm các điểm của ngày, có link chỉ đường. Khối "Số khẩn cấp" của chuyến đi có nút "Bệnh viện, nhà thuốc gần tôi" (bệnh viện, nhà thuốc, công an quanh vị trí, 5 km). Hạn chế như mục 100: chỉ có dữ liệu trong 3 km quanh điểm app.
- **Gợi ý đi bộ** (`carbon.dau_chan` → `di_bo`). Chặng 1–2 km đang đi xe (≤ 1 km bộ lập lịch đã cho đi bộ) → số phút đi bộ (4,5 km/h), tiền xe và CO₂ tiết kiệm; chỉ gợi ý, không đổi lịch.
- **Điểm phải leo bậc / dốc** (`data_vn/toan_quoc/doc_bac.csv`, `lap_lich_vn.doc_bac`). Thay danh sách 2 tên viết cứng bằng 17 điểm có nguồn (Hang Múa 486–500 bậc, Tượng Chúa Kitô 811 bậc, Fansipan ~600 bậc từ ga cáp treo, Yên Tử hơn 6.000 bậc…), kèm phương tiện hỗ trợ (cáp treo, thang máy, tàu leo núi). Thẻ điểm trong lịch hiện số bậc; nhịp thong thả giảm ưu tiên ×0,5 (`nhieu`) / ×0,75 (`vua`) và cảnh báo liệt kê từng điểm. Số bậc theo bài viết du lịch, các nguồn có thể lệch nhau (ghi khoảng).
- **Cùng sửa lịch** (`tai_khoan.py`: bảng `lich_thanh_vien`, `lich_moi_sua`, `lich_phien_ban`; API `/api/tk/lich/{id}/cung_sua`, `/api/cung_sua/{ma}`; trang `/cung-sua/<mã>`; khối "Cùng sửa lịch" ở thẻ Chia sẻ).
  - Chủ lịch tạo link mời; người đã đăng nhập mở link thành người cùng sửa (tối đa 10). Người cùng sửa mở lịch, sửa bằng mọi công cụ của app, lưu đè vào cùng lịch, dùng chung chi tiêu, hành lý, đặt chỗ, nhật ký. Chỉ chủ: tắt / đổi link, xóa người, đổi tên / xóa lịch, link chia sẻ chỉ xem. Người cùng sửa tự rời được.
  - **Xung đột:** mỗi lần lưu tăng số phiên bản (kiểm tra và ghi trong một giao tác `BEGIN IMMEDIATE`). Lưu dựa trên phiên bản cũ → 409, báo ai lưu, lúc nào, đổi gì; giao diện cho chọn "Mở bản mới nhất" hoặc "Lưu thành lịch mới". **Không gộp tự động** hai bản sửa và không cập nhật trực tiếp theo thời gian thực: người thứ hai phải mở lại bản mới rồi sửa lại.
  - **Lịch sử:** mỗi lần lưu ghi người lưu, thời điểm, tóm tắt (thêm / bỏ điểm nào, hoặc đổi ngày / thứ tự).
  - Sửa kèm: cập nhật lịch đã lưu với tên trống giữ tên cũ (trước đổi về tên mặc định).
- **Kiểm thử.** `web/backend/kiem_thu_tinh_nang_12_2026.py` thêm các phép cho 5 mục trên và độ phủ quà đặc sản (tổng 66 phép), dùng CSDL tạm, 3 tài khoản thử.

## 102. Sửa lỗi: "thêm 2 ngày ở Huế" và phượt xe máy (03/12/2026)

- **Lỗi người dùng gặp.** Lập "phượt xe máy từ Đà Nẵng đến Quảng Bình, 2 người, 10 triệu, 3 ngày" rồi nhắn "kết hợp thêm 2 ngày ở Huế" / "sau 3 ngày ở Quảng Bình thêm 2 ngày ở Huế":
  - Bộ sửa lịch bằng câu (`sua_bang_cau.py`) chỉ có thao tác trên ĐIỂM của các vùng đang có, nên câu rơi vào "không hiểu". Trợ lý hỏi lại nhiều lần, rồi báo "Lịch đã được cập nhật… thêm 2 ngày ở Huế" trong khi thẻ lịch vẫn là Quảng Bình 3 ngày.
  - Chặng Đà Nẵng ↔ Quảng Bình tính vé xe khách (~1,43 triệu) và còn cộng tiền thuê xe máy theo ngày, dù người dùng tự chạy xe máy.
- **Sửa.**
  - Thao tác mới `them_vung` (`sua_bang_cau.tach_them_vung` + `dich_vu.them_vung`): câu nhắc một vùng CHƯA có trong tuyến kèm "N ngày" hoặc động từ thêm / kết hợp / ghép / đi tiếp. Chèn vào cuối (mặc định) hoặc trước vùng được nhắc kèm "trước". Lập lại cả tuyến với số ngày từng vùng cũ giữ nguyên; giữ số người, ngân sách tổng, phương tiện, nơi đi, sở thích, điểm người dùng chọn; có Hoàn tác. Không nói số ngày → 2 ngày (ghi rõ); mỗi lần 1–7 ngày, chuyến tối đa 14 ngày. Ví dụ trên → Quảng Bình 3 ngày → Huế 2 ngày (Đại Nội, các lăng, Thiên Mụ, sông Hương, chợ Đông Ba), ~7,5 / 10 triệu.
  - Trợ lý: mô tả công cụ `sua_lich` và quy tắc 7 nói rõ thêm ngày ở vùng khác → gọi ngay `sua_lich`, không hỏi lại; kết quả công cụ trả `diem_den_sau_khi_sua`, `so_ngay` và dặn chỉ nói những việc có trong `da_lam`.
  - `xe_may_tu_chay` (`YeuCauVN`): câu có "phượt", "tự chạy", "đi / bằng xe máy từ …" với phương tiện xe máy → chặng giữa các tỉnh tính TIỀN XĂNG (600 đ/km/xe, 2 người/xe, ~40 km/h + nghỉ 15 phút / 100 km; không áp cho chặng ra đảo) và bỏ tiền thuê xe theo ngày. Đà Nẵng ↔ Quảng Bình: ~0,39 triệu thay vì 1,43 triệu + 390 nghìn thuê xe.
- **Hạn chế.** Chỉ thêm vùng MỚI; "thêm 1 ngày ở <vùng đang có>" chưa hỗ trợ (vẫn báo chưa hiểu). Chèn vào giữa tuyến chỉ theo "trước / sau <vùng>", không theo "sau ngày 2". Tốc độ và tiền xăng xe máy đường dài là ước lượng.
- **Kiểm thử.** Thêm 18 phép vào `kiem_thu_tinh_nang_12_2026.py` (các cách nói, phượt xe máy, ghép Huế, hoàn tác; bộ này 84/84); chạy lại `tai_khoan` 112/112, `tro_ly_ai` 83/83, `noi_di`, `cong_cu_moi`, `tinh_nang_moi`, `tien_ich`, `dot7`, `nguoi_dung_mo_rong` đều đạt; không gọi Groq thật.

## 103. Đợt phát triển 04/12/2026: kiểm thử giao diện, sửa lịch theo vùng, giờ đoàn tour, cùng sửa trực tiếp, nhận diện ảnh, xe lăn, tiếng Hàn / Trung

- **Kiểm thử giao diện** (`web/kiem_thu_giao_dien.py`, Edge thật). Thêm 4 bước:
  - bước 27: lễ hội + nút xếp ngày, quà đặc sản, bệnh viện / nhà thuốc từng ngày, leo bậc, giờ đoàn tour, Gần tôi → Thiết yếu, "Đây là đâu?";
  - bước 28: cùng sửa lịch bằng 2 trình duyệt (link mời, xung đột, dải "vừa lưu"), khẩn cấp;
  - bước 29: tiếng Hàn / Trung.
  - Chạy riêng từng bước đều đạt (13/13, 14/14, 5/5); chạy cả bộ 29 bước: **136/136**. Backend: 19 bộ đều đạt (919 phép, bộ mới 111/111). Ảnh chụp lộ lỗi ô link chia sẻ bị ép hẹp: `.o-mk` bị định nghĩa lại cho ô mật khẩu, lỗi có từ trước. Đã thêm `.o-link`.
- **Sửa lịch theo vùng bằng câu** (`web/backend/sua_vung.py`; `dich_vu.tuyen_nmv`, `_lap_lai_tuyen`, `doi_ngay_vung`, `bo_vung`, `doi_thu_tu_vung`).
  - Các câu hiểu được: "thêm / bớt N ngày ở <vùng đang có>", "thêm 1 ngày nữa" (vùng cuối chuyến, ghi rõ), "không đi <vùng> nữa", "đi <A> trước rồi <B>" / "<A> sau <B>". Thứ tự vùng xét trên cả câu, vì bộ tách vế cắt ở "rồi".
  - Thêm vùng mới "sau ngày N" / "trước ngày N" → chèn sau / trước vùng chứa ngày N.
  - Lệnh không làm được (bớt khi vùng còn 1 ngày, bỏ vùng duy nhất) báo lý do và **không ghi bước hoàn tác rỗng**. Sửa chung cho mọi câu sửa không đổi lịch.
- **Giờ đoàn tour đến / giờ vắng hơn** (`xu_ly/gio_dong_khach.py` → `ung_dung/gio_dong_khach.csv`, `web/backend/gio_tour.py`, đánh giá ở `results/gio_dong_khach.md`).
  - Đánh giá chéo hai nguồn (cho m lượt, dự đoán phần còn lại, L1):
    - **giờ chụp ảnh** (YFCC + Commons): dữ liệu riêng của điểm không hơn phân bố chung cả nước, kể cả với 20 lượt (độ ổn định chia đôi người dùng r = 0,21) → **không dùng**;
    - **giờ đoàn tour**: 5 lượt riêng đã tốt hơn hẳn (L1 0,66 so với 1,03) → dùng, co rút Bayes K = 2 (chọn theo đánh giá chéo).
  - Có gợi ý ở 112 điểm (≥ 10 lịch trình tour) + 80 điểm ít dữ liệu (5–9).
  - Thẻ điểm: "Giờ đoàn tour hay đến (theo N lịch trình tour). Vắng hơn: …" khi giờ đến rơi vào khung ≥ 60 % khung cao nhất; khung vắng chọn trong giờ mở cửa. Trang chi tiết: biểu đồ 8 cột 6–22h.
  - **Hạn chế:** giờ tour là lịch trình công bố, không gồm khách tự túc / khách địa phương / ngày lễ; là gợi ý né đoàn tour, không đếm người.
- **Cùng sửa gần thời gian thực.** Đang sửa lịch → trình duyệt hỏi `/api/tk/lich/{id}/cung_sua?gon=true` mỗi 20 giây (chỉ khi tab đang hiện). Có bản mới của người khác → dải "<người> vừa lưu lịch này lúc … (đổi gì)" + nút "Tải bản mới". Không dùng WebSocket; vẫn **không gộp tự động** hai bản sửa.
- **"Đây là đâu?" phủ rộng hơn** (`thu_thap/anh_nhan_dien.py`).
  - Thêm ảnh đại diện Wikidata P18 và ảnh Commons trong 500 m quanh điểm chưa có ảnh, **tên tệp phải chứa tên điểm** (`khop_ten`). Chỉ mục: 1.164 ảnh / **487 điểm** (trước 703 / 207); cột `nguon` ghi commons / p18 / geo.
  - **Đánh đổi** (bỏ ra 1 ảnh, tìm trong phần còn lại):
    - trên đúng tập ảnh thử cũ, đúng ngay vị trí đầu 48 % → 41 % (thêm 280 điểm dễ nhầm);
    - ảnh của 280 điểm mới trước không nhận ra được, nay đúng ngay vị trí đầu 25 %, trong 5 gợi ý 40 %.
    - Giao diện vẫn ghi "có thể nhầm, hãy đối chiếu" khi chỉ dựa vào hình.
- **Thông tin xe lăn** (`thu_thap/xe_lan_osm.py` → `ung_dung/xe_lan_osm.csv`, `ve_sinh_xe_lan.csv`; `lap_lich_vn.muc_xe_lan`).
  - Thẻ `wheelchair` của OSM ghép với điểm app **chỉ theo tên** (trùng ≥ 80 % từ tên ngắn và ≥ 50 % từ tên dài, trong 300 m), hoặc đối tượng không tên là di tích / điểm tham quan trong 30 m.
  - Lần ghép đầu theo vị trí 60 m cho kết quả sai ("Hoàng Thành Thăng Long" = một quán cà phê, "Phố cổ Hội An" = "Bảo tàng Hội An") → đã siết luật. Kết quả: **16 điểm** (5 đi được, 5 một phần, 6 khó) + 23 nhà vệ sinh cho xe lăn.
  - Không có thẻ OSM mà có trong bảng leo bậc → "khó cho xe lăn" (ghi rõ suy từ leo bậc). Còn lại: "chưa có dữ liệu".
  - Câu lập lịch có "xe lăn" → hệ số ưu tiên (OSM yes ×1,1, limited ×0,7, no ×0,15; leo bậc nhiều ×0,2, vừa ×0,5) + cảnh báo "N/M điểm có thông tin tiếp cận".
  - **Hạn chế:** dữ liệu xe lăn của OSM ở Việt Nam rất ít (16 / 812 điểm).
- **Tiếng Hàn, tiếng Trung giản thể** (`web/frontend/src/locales/ko.json`, `zh.json`).
  - 1.220 chuỗi giao diện, dịch tay từ bản tiếng Anh / tiếng Việt; giữ nguyên chỗ giữ chỗ `{x}` và biểu tượng đầu chuỗi. Nút ngôn ngữ VI / EN / 한 / 中 trong menu.
  - Tên tháng theo từng ngôn ngữ (`tenThang`: "Tháng 12" / "December" / "12월" / "十二月"; trước ghép "월 12"). Tiếng Hàn `word-break: keep-all`. Quy đổi tiền mặc định KRW / CNY.
  - Bổ sung 5 chuỗi trước đây chưa có bản tiếng Anh.
  - **Hạn chế:** tên địa điểm, mô tả, thông báo từ máy chủ và trợ lý AI vẫn bằng tiếng Việt; bản dịch chưa được người bản ngữ rà.

## 104. Trợ lý AI đổi được mô hình / nhà cung cấp, có dự phòng tùy chọn (04/12/2026)

- **Cấu hình trung tính** (`tro_ly_ai.nha_cung_cap`): `TRO_LY_KEY`, `TRO_LY_MODEL`, `TRO_LY_URL`. Tên cũ `GROQ_API_KEY` / `GROQ_MODEL` vẫn nhận. Mọi nhà cung cấp có API tương thích OpenAI dùng được không sửa mã: Groq, OpenRouter, Google Gemini, Cerebras, Ollama… Hạn mức token đọc từ `TRO_LY_HAN_MUC_NGAY` (đã có từ trước).
- **Nhà cung cấp dự phòng** (`TRO_LY_DU_PHONG_URL/_KEY/_MODEL`), **mặc định tắt**, chỉ bật khi đặt đủ 3 biến.
  - Chuyển sang dự phòng khi nhà chính hết lượt (429), quá tải, lỗi máy chủ (5xx) hoặc mất kết nối. Luồng trả lời dần thử lại nhà chính 1 lần trước khi chuyển.
  - Lỗi do yêu cầu (vd 401 sai khóa) **không** chuyển. Cả hai nhà lỗi → báo lỗi của nhà chính.
  - Kết quả ghi nhà nào đã trả lời (`nha_cung_cap` trong kết quả `/api/chat`).
- **Tên nhà cung cấp lấy từ cấu hình** (`/api/tro_ly/nha_cung_cap`, chỉ trả tên + mô hình, không trả khóa) cho các chỗ hiển thị: câu cảnh báo dưới ô hỏi đáp (4 ngôn ngữ), trang Hướng dẫn, trang Quyền riêng tư, mục "Trợ lý AI" ở quản trị. Trước ghi cứng "Groq".
- **An toàn kiểm thử:** mọi bộ kiểm thử và máy chủ tạm của kiểm thử giao diện gỡ thêm `TRO_LY_KEY`, `TRO_LY_DU_PHONG_KEY`, để không gọi mô hình thật khi máy có đặt khóa mới.
- **Kiểm thử:** `kiem_thu_tro_ly_ai.py` thêm 13 phép (giả lập máy chủ AI: biến mới / cũ, 429 / 503 / mất kết nối → dự phòng, 401 không chuyển, cả hai lỗi, luồng trả lời dần, API không lộ khóa) → 96/96. Chạy lại 12 bộ liên quan và bước giao diện 26 (trợ lý) đều đạt.
- **Chưa làm:** so sánh chất lượng giữa các mô hình bằng `danh_gia_tro_ly.py --that` (tốn token thật, chờ người dùng đồng ý).

## 105. Bốn cải thiện trợ lý AI (04/12/2026)

- **Công cụ cho dữ liệu mới của app** (18 công cụ, trước 15):
  - `le_hoi`: lễ hội theo vùng + ngày / tháng. Chỉ hỏi tháng thì lấy lần tới của tháng đó (hỏi "tháng 6" lúc 12/2026 → 6/2027).
  - `qua_dac_san`: quà đặc sản có nguồn.
  - `quanh_dia_diem`: bệnh viện / nhà thuốc, tiện ích (OSM), quán ăn, cà phê nổi tiếng quanh một điểm.
  - `thong_tin_dia_diem` thêm tỉnh, giờ đoàn tour, thông tin bậc thang / xe lăn, quán nổi tiếng gần. `tim_diem_den`, `chi_phi_vung` thêm tên tỉnh.
  - Tìm điểm theo tên ưu tiên trùng tên chính / cả cụm: sửa lỗi "Chùa Cầu" → "Chùa Dâu", "Cầu sông Hàn" → "Cầu Ông Lãnh".
- **Soát tên tỉnh** (`kiem_dia_ly.py`, bảng `data_vn/toan_quoc/vung_tinh.csv` theo 34 tỉnh từ 1/7/2025, ghi kèm tên tỉnh cũ):
  - Câu trả lời có "<vùng / điểm> (<tỉnh>)" hoặc "<vùng / điểm> thuộc / ở / tại <tỉnh>" sai tỉnh → sửa và ghi chú "Đã sửa tên tỉnh theo dữ liệu ứng dụng".
  - Chỉ sửa khi biết chắc: tên là vùng của app hoặc điểm đã có tỉnh trong dữ liệu. Tên tỉnh cũ (Bình Định, Quảng Nam…) coi là đúng.
  - **Hạn chế:** không bắt được các cách viết khác ("Mộc Châu – một huyện của Thanh Hóa"); điểm chưa có tỉnh trong dữ liệu không được soát. Danh mục mở rộng có "Vườn quốc gia Xuân Sơn" xếp trong cụm Mộc Châu, thực tế ở Phú Thọ (chưa sửa dữ liệu).
- **Mức suy luận thích ứng:** câu khó (so sánh / lựa chọn, ≥ 2 vùng, câu rất dài), từ vòng gọi thứ 3, hoặc công cụ vừa báo lỗi → `reasoning_effort` = `TRO_LY_REASONING_KHO` (mặc định medium). Câu dễ giữ `low`. Tốn thêm token ở câu khó; chưa đo trên mô hình thật.
- **Học từ phản hồi "Chưa đúng":**
  - Ở bước chọn lý do có hộp **tự chọn** "Gửi câu hỏi và câu trả lời này cho quản trị". Câu hỏi có thông tin cá nhân → không lưu. Câu trả lời bị ẩn email / số điện thoại / đường dẫn. Không lưu mã phiên, tài khoản, IP; tối đa 500 mẫu (`TRO_LY_PHAN_HOI`).
  - Quản trị → "Phản hồi trợ lý AI": đưa mẫu vào **bộ câu hỏi hồi quy** (`web/backend/bo_cau_hoi_quy.json`, công cụ bắt buộc + cụm không được xuất hiện) hoặc bỏ qua.
  - `danh_gia_tro_ly.py` nạp bộ hồi quy. Ngoại tuyến: kiểm chọn công cụ + soát tỉnh trên câu trả lời sai đã lưu. `--that`: chạy lại qua mô hình thật.
  - Bộ đánh giá thêm 4 câu cho công cụ mới (36 câu). Ngoại tuyến: 36/36 đủ công cụ, gửi trung bình 5,6 / 18 công cụ, hồi quy 5/5 (sau khi thêm q4, q5).
- **Kiểm thử:** `kiem_thu_tro_ly_ai.py` thêm mục 13 (công cụ mới, chọn công cụ, soát tỉnh, mức suy luận gửi đi kể cả trả lời dần, phản hồi + quản trị + bộ hồi quy, không ghi tệp thật) → 148/148. Bước giao diện 26 thêm hộp đồng ý + mục quản trị → 16/16. Chạy lại `tro_ly_web` 45/45, `cong_cu_moi` 77/77, `tinh_nang_12_2026` 111/111, `quan_tri_mo_rong` 31/31, `phan_tich_hanh_vi` 66/66, `dot3` 36/36.
- **Đánh giá với mô hình thật** (`danh_gia_tro_ly.py --that --chi 10`, 04/12/2026, Groq `openai/gpt-oss-120b`, tổng 107.448 token cho 2 lần chạy, CSDL chép sang thư mục tạm):
  - Sửa lỗi kịch bản: chế độ `--that` chưa từng chạy được (chờ dữ liệu mà không nạp) → tự nạp dữ liệu khi chạy ngoài máy chủ. Thêm `--ma 1,3,6` để chạy lại từng câu.
  - Lần 1 nghỉ 2 giây giữa các câu: 5/10 câu bị Groq báo quá tải theo phút (gói miễn phí ~8.000 token / phút, mỗi câu ~5.000). Nay nghỉ 30 giây, quá tải thì chờ 65 giây rồi hỏi lại 1 lần.
  - Gộp 2 lần: 8/10 câu trả lời dùng được (giá vé Đại Nội, thời tiết Sa Pa, lập lịch Hội An, Văn Miếu, tháng nên đi Hà Giang, đi gần Hà Nội, vé xe Sa Pa, lịch diễn rạp xiếc); không có số bịa lọt qua bộ kiểm số.
  - Lỗi thật đã sửa sau đánh giá:
    - Tên điểm kèm tên vùng ("Chùa Cầu Hội An") tìm nhầm sang "Chùa Hội Khánh" (TP.HCM) → nay tìm trong vùng đó; vùng ghi bằng tên tỉnh ("Quảng Nam") → đổi ra vùng.
    - Mô hình trả tên tỉnh cũ ("Phú Quốc thuộc tỉnh Kiên Giang") → bộ soát ghi thêm "(nay thuộc An Giang)"; `thang_nen_di` trả kèm tỉnh. Chạy lại: "Phú Quốc hiện thuộc tỉnh An Giang (trước 7/2025 là Kiên Giang)".
    - "Tháng 12 nên đi biển ở đâu?": mô hình gọi `thang_nen_di` cho từng vùng (3 lần, ~8.600 token, quá tải) → câu chưa nêu vùng không gửi công cụ này nữa.
    - "Khách sạn 3 sao ở Đà Lạt": chỉ tra web, nêu "1.000–1.999 đồng/đêm" từ bài ghi "1.xxx" (đã bị gắn cảnh báo) → quy tắc mới: hỏi giá theo hạng thì gọi cả `chi_phi_vung`, web không có số rõ ràng thì dùng giá theo hạng của ứng dụng.
  - Bộ hồi quy 3/3 đạt ở cả 2 lần; thêm q4 (biển tháng 12), q5 (khách sạn 3 sao) → 5 câu mẫu. Hai sửa đổi cuối (q4, q5) mới kiểm ngoại tuyến, chưa chạy lại với mô hình thật.
  - Kết quả: `web/backend/ket_qua_danh_gia_tro_ly/that_2026-12-04_lan1.*` (10 câu) và `that_2026-12-04.*` (5 câu chạy lại + hồi quy).
  - Kiểm lại q1, q3 với mô hình thật sau hai sửa đổi cuối (`that_2026-12-04_q1_q3.*`, 11.291 token):
    - q1 "Tháng 12 nên đi biển ở đâu?": hết vòng lặp `thang_nen_di` (6.084 token, không quá tải), nhưng mô hình gọi `tim_web` thay vì `tim_diem_den` và nêu Phú Yên tháng 12 "ít mưa" (sai: duyên hải Nam Trung Bộ mưa nhiều tháng 9–12). Chưa đạt.
    - q3 "Khách sạn 3 sao ở Đà Lạt": hết lỗi "1.000–1.999 đồng"; mô hình chỉ gọi `chi_phi_vung`, trả ~700.000 đ/đêm và ghi rõ là ước lượng của ứng dụng, chưa kiểm trên web. Trả lời dùng được nhưng chưa tra web như quy tắc yêu cầu.
  - Sửa sau lần kiểm này (máy chủ **gọi trước** công cụ, kết quả đưa vào hội thoại như mô hình tự gọi; `ke_hoach_goi_truoc` trong `tro_ly_ai.py`):
    - Gợi ý nơi đến chung (chưa nêu vùng, không hỏi giá / tin mới, không có công cụ chuyên biệt khác) → chỉ gửi công cụ dữ liệu ứng dụng (không `tim_web`) và gọi trước `tim_diem_den` kèm tháng trong câu. Lần thật thứ hai chỉ thu hẹp công cụ thì mô hình không gọi gì, trả "không có dữ liệu" → mới thêm gọi trước.
    - Hỏi giá phòng theo hạng ở một vùng ("3 sao", "giá rẻ", "cao cấp"...) → gọi trước `chi_phi_vung` + `tim_web` (loại lưu trú). Câu có thông tin cá nhân thì không gọi trước.
    - Chạy thật lại: q3 đạt (`that_2026-12-04_q1_q3_lan2.*`, gọi cả hai công cụ, 3.645 token; mô hình vẫn nêu giá ước lượng ~700.000 đ/đêm của ứng dụng); q1 đạt (`that_2026-12-04_q1_lan3.*`, 3.305 token): Vũng Tàu, Phú Quốc, Phan Thiết kèm tỉnh mới, không còn nêu vùng đang mùa mưa.
    - Kiểm thử: `kiem_thu_tro_ly_ai.py` 160/160 (thêm mục 14); ngoại tuyến chỉ q1 đổi (gửi 3 công cụ thay vì 6), hồi quy 5/5.
  - q3 gọi đủ công cụ nhưng chỉ nêu giá của ứng dụng. Nguyên nhân: web có giá rõ (700.000–1.000.000, 600.000–2.500.000 đ/đêm) nhưng
    - quy tắc 3 có lối thoát "web không có số rõ ràng → dùng giá ứng dụng", mà trang Facebook ghi "7xxK" → mô hình bỏ cả kết quả web;
    - các trang không ghi ngày đăng nên bộ lọc 1 năm rỗng, ghi chú "tìm rộng hơn… giá có thể đã cũ" làm mô hình mất tin;
    - `trich_gia` chỉ lấy số đứng cạnh đơn vị → "700.000 – 1.000.000 VNĐ" mất đầu dưới; 5 trích đoạn lộn xộn so với 1 con số gọn của ứng dụng.
  - Sửa: `tra_web.khoang_gia_luu_tru` gom giá phòng / đêm theo trang (lấy cả hai đầu khoảng, chỉ 150.000 đ – 20 triệu đ, số ẩn "7xxK" tự bỏ), `tim_web` loại lưu trú trả thêm `khoang_gia_web`; quy tắc 3 viết lại: nêu giá web trước kèm tên trang, rồi giá ứng dụng để đối chiếu, chỉ bỏ TỪNG số mơ hồ; ghi chú "tìm rộng hơn" nói rõ nhiều trang không ghi ngày.
  - Chạy thật lại q3 (`that_2026-12-04_q3_lan3.*`, 4.529 token, dùng lại kết quả web đã lưu đệm nên không tốn lượt Tavily): nêu "500.000 – 2.500.000 đ/đêm" theo web, ghi newlifetravel.vn 700.000–1.000.000, azgotravel.vn, rồi ước lượng ứng dụng 700.000 đ/đêm. `kiem_thu_tro_ly_ai.py` 165/165 (thêm 14f), `kiem_thu_tro_ly_web.py` 45/45.

## 106. Tìm vé xe, tàu, máy bay (04/12/2026)

- **Chức năng**: hộp "Tìm vé xe, tàu, máy bay" (menu "Thêm" + nút ở phần chi phí lịch trình). Chọn nơi đi, nơi đến, ngày, khứ hồi, số người → theo từng loại phương tiện (máy bay, tàu hỏa, xe khách, tàu / phà ra đảo):
  - sân bay / ga gần nhất mỗi vùng (22 sân bay có chuyến nội địa thường lệ, 19 ga khách chính);
  - giá có nguồn do quản trị nhập (bảng `chuyen_lien_vung`) + giá ước lượng của ứng dụng (cùng số với lịch trình);
  - đường dẫn sang trang đặt vé: Google Flights, Skyscanner (điền sẵn sân bay + ngày + số người), trang 4 hãng bay, dsvn.vn, Vexere, FUTA, Google Maps chỉ đường xe công cộng;
  - "Tra giá trên web" (Tavily, trích đoạn chưa kiểm chứng);
  - **tùy chọn** "Xem giá máy bay hiện tại": Google Flights qua SerpApi, chỉ bật khi đặt `SERPAPI_KEY`.
- **Hạn chế**:
  - Ứng dụng **không bán vé, không giữ chỗ**, không biết còn chỗ hay không. Giá và chỗ thật phải xem ở trang đặt vé.
  - Đường dẫn Google Flights / Skyscanner theo định dạng của bên thứ ba, không có cam kết; họ đổi định dạng thì trang mở ra có thể không điền sẵn hành trình. dsvn.vn, Vexere, FUTA không có API công khai → chỉ mở trang chủ, người dùng tự nhập hành trình. Không tự lấy dữ liệu (scrape) trang nào.
  - Sân bay / ga gần nhất tính theo **đường chim bay** từ khách sạn trung tâm của vùng (sân bay ≤ 130 km, ga ≤ 50 km), không theo đường bộ. Sân bay trên đảo (Phú Quốc, Côn Đảo) chỉ dùng cho chính đảo đó. Vài vùng có thể còn cách đi hợp lý hơn (vd. sân bay xa hơn nhưng nhiều chuyến hơn) mà hộp không nêu.
  - Danh sách sân bay / ga nhập tay theo tình hình 12/2026; sân bay mới (vd. Long Thành) hay tuyến ngừng chạy cần sửa trong `web/backend/tim_ve.py`.
  - Giá máy bay hiện tại: dữ liệu Google Flights qua dịch vụ trung gian SerpApi (gói miễn phí 250 lượt / tháng; ứng dụng tự đặt trần 200 và lưu đệm 6 giờ). Luôn hỏi **1 người lớn, một chiều, hạng phổ thông**; tổng cho nhiều người là nhân lên, chưa tính giá trẻ em, hành lý, phí chọn chỗ. Hết lượt trong tháng thì nút báo lỗi và người dùng dùng đường dẫn Google Flights / Skyscanner.
  - Giá trên web (Tavily) là trích đoạn bài viết, có thể cũ hoặc là giá khuyến mãi; chỉ để tham khảo.
- **Kiểm thử**: `web/backend/kiem_thu_tim_ve.py` **77/77** (SerpApi và Tavily đều giả lập, không gọi mạng; CSDL, lưu đệm tạm); giao diện bước 30 (17 kiểm tra, trả lời giả qua Playwright) → toàn bộ `web/kiem_thu_giao_dien.py` **154/154**. Chạy lại: trợ lý 148/148, tính năng 12/2026 111/111, công cụ mới 77/77, đợt 3 36/36, nơi đi 20/20.

## 107. Cập nhật báo cáo v5 + sửa lỗi gọi trước với câu hỏi theo mã điểm (04/12/2026)

- **Lỗi do mục 105 gây ra.** Lượt chạy toàn bộ kiểm thử bắt được `kiem_thu_cong_cu_moi` 76/77: câu "điểm 78 có gì?" bị coi là gợi ý nơi đến chung, nên máy chủ gọi trước `tim_diem_den`. Đã sửa: câu nhắc một điểm cụ thể theo mã ("điểm 78", "mã 12", "điểm số 5") không bị thu hẹp công cụ và không gọi trước (`_DIEM_CU_THE` trong `tro_ly_ai.py`).
- **Báo cáo** `bao_cao/Bao_cao_do_an_tot_nghiep_da_sua_v5.docx` (v4 giữ nguyên), cập nhật các mục 99–106:
  - Bảng 3.1 thêm CN17–CN21, Bảng 3.2 thêm QT8;
  - mục 3.3.1 thêm "Đi tiếp đâu?";
  - mục 3.3.7 thêm các module hỗ trợ mới;
  - mục 3.3.10 viết lại cho đúng mã hiện tại: Bảng 3.4 đủ 18 công cụ, 8 tin nhắn (trước ghi sai 12), 11 quy tắc;
  - Hình 3.6 vẽ lại bằng `bao_cao/ve_hinh_chuong_3.py`;
  - mục 4.1.2 và 4.1.3 cập nhật số phép thử, bộ câu hỏi đánh giá, đánh giá với mô hình thật;
  - phần Kết luận cập nhật;
  - tài liệu tham khảo thêm [93] Hồ Ngọc Đức, [94] CLIP, [95] SerpApi.
- Hình 3.1 (use case) chưa vẽ lại: phần chữ ghi rõ CN17–CN21 cũng do du khách dùng.
- **Chụp lại kịch bản thử nghiệm (mục 4.2) trên giao diện mới "Biển chỉ đường"** (04/12/2026, máy chủ tạm có cơ sở dữ liệu riêng, e5 + WeatherAPI thật):
  - Hình 4.1–4.5 thay bằng ảnh mới, lưu ở `bao_cao/hinh_chuong_4/kich_ban_giao_dien_moi/`; ảnh cũ giữ nguyên.
  - Bảng 4.2 cập nhật kết quả thực tế: 6 vùng gợi ý, tháng 12, ba mức chi tiêu 4,5 / 8 / 15 triệu, dự kiến chi 7.536.000 đ (94 %).
  - Ngày thử nghiệm đổi thành 04/12/2026.
- **Bỏ khoảng trống cuối trang trước hình:**
  - Hình 2.13 chuyển vào mục lập lịch nhiều ngày (trước "Phương án ngân sách").
  - Đoạn văn sau Hình 3.4, 3.5 và 4.4 đưa lên trước hình.
  - Khoảng trống còn lại chỉ ở cuối chương (ngắt trang chương, như v4) và 1,6 cm ở trang trước Hình 3.1.

## 108. Bổ sung ảnh và mô tả cho các điểm còn thiếu (05/12/2026)

- **Trước:** 797 điểm đang hiển thị; 456 điểm không có ảnh nào, 492 điểm không có đoạn giới thiệu.
- **Bộ thu thập** `thu_thap/bo_sung_anh_mo_ta.py` chỉ dùng API chính thức của Wikimedia (giấy phép mở, ghi nguồn từng mục).
  - Ảnh, theo thứ tự hiển thị:
    1. ảnh đầu bài Wikipedia (chỉ nhận tệp trên Commons);
    2. danh mục Commons của chính thực thể Wikidata (P373);
    3. ảnh Commons quanh tọa độ, tên tệp phải trùng tên riêng;
    4. ảnh Commons tìm theo tên, kèm điều kiện khoảng cách.
  - Mô tả:
    1. bài Wikipedia vi/en quanh tọa độ hoặc tìm theo tên;
    2. mục liệt kê Wikivoyage.
  - Đầu ra: `data_vn/toan_quoc/anh_bo_sung.csv` và `data_vn/toan_quoc/mo_ta_bo_sung.jsonl`.
  - App đọc dữ liệu này trong `kham_pha.py`, chỉ nối sau dữ liệu sẵn có. Điểm thêm tĩnh (ma_dd = −1) ghép theo (vùng, tên).
  - Trang chi tiết ghi đúng nguồn (Wikipedia / Wikivoyage).
- **Kiểm tra đúng điểm** (siết sau 3 lượt xem mẫu bằng mắt):
  - Bỏ nguyên cụm tên tỉnh/vùng khỏi tên điểm. Lượt đầu, "Bảo tàng Bà Rịa Vũng Tàu" nhận ảnh đồi biển, "Cầu Sài Gòn" nhận ảnh tòa tháp.
  - Bỏ tên chung chung (như "Nhà thờ Chánh Tòa").
  - Loại công trình phải khớp. Đã chặn các ca: "Biển Cửa Đại" → bài cầu, "Đèo Ngang" → bài hầm, "Tháp Chàm" → bài nhà ga, "Đầm Thị Nại" → bài cảng, "Ngũ Hành Sơn" → bài sân bay quân sự.
  - Bỏ bài về xã/phường.
  - Tiêu đề có thêm tên riêng thì bài phải nằm ngay tại điểm (≤ 500 m).
  - Bỏ mục Wikivoyage phụ thuộc ngữ cảnh ("As above…").
  - Thêm `("Hồ Bán Nguyệt", "Khu đô thị Phú Mỹ Hưng")` vào `WIKI_SAI`.
- **Sau:** có ảnh 490 / 797 điểm (trước 341); có giới thiệu 369 / 797 (trước 305).
  - Bổ sung 1.806 ảnh cho 370 điểm.
  - Bổ sung mô tả cho 64 điểm: 42 bài Wikipedia (28 tiếng Việt) và 22 mục Wikivoyage (tiếng Anh).
- **Giới hạn:**
  - Còn khoảng 307 điểm chưa có ảnh và 428 điểm chưa có giới thiệu. Đây chủ yếu là điểm nhỏ mà Commons, Wikipedia và Wikivoyage không có nội dung khớp đúng. Không cào web, không tự viết mô tả.
  - Vài ảnh đúng nơi nhưng không đẹp làm ảnh đại diện (xe buýt ở bến, bưu thiếp cổ).
  - Mô tả Wikivoyage và phần lớn bài Wikipedia tìm thêm là tiếng Anh.
- **Kiểm thử:**
  - `web/backend/kiem_thu_anh_mo_ta_bo_sung.py`: 19/19.
  - `kiem_thu_chi_tiet_dia_diem.py` chạy với `KHAM_PHA_BO_SUNG=0` để vẫn kiểm cơ chế tìm ảnh lúc mở trang trên dữ liệu gốc: 29/29.

## 109. Viết mô tả tổng hợp cho điểm chưa có giới thiệu (05/12/2026)

- **Yêu cầu:** viết mô tả cho các điểm còn thiếu (428 điểm đang hiện mà Wikipedia / Wikivoyage không có bài khớp).
- **Cách làm** (`thu_thap/tra_mo_ta_web.py`):
  - Mỗi điểm 1 lượt Tavily Search: "<tên> <vùng> giới thiệu", 5 kết quả. Kết quả thô lưu ở `data_vn/toan_quoc/_tra_mo_ta_web_cache.json`.
  - 15 điểm không có kết quả hoặc kết quả kém được tra lại 1 lượt bằng câu khác (`thu_lai`), câu mới ghi trong cache (`cau_tim_lai`).
  - Đoạn mô tả được viết lại bằng tay từ các trích đoạn, mỗi đoạn ghi số thứ tự kết quả dùng làm nguồn; URL lấy tự động từ cache, không gõ tay.
  - Đầu ra: `data_vn/toan_quoc/mo_ta_tong_hop_web.jsonl` (ma_dd, tên, vùng, nội dung, danh sách nguồn, ngày tra, cách = tavily_viet_lai).
- **Nguyên tắc viết:**
  - Chỉ dùng sự kiện có trong trích đoạn; số liệu mâu thuẫn giữa các nguồn thì bỏ hoặc ghi khoảng/con số thận trọng.
  - Không ghi giá vé, giờ mở cửa; hạn chế tên quận/phường vì địa giới đổi năm 2025, tỉnh cũ ghi "(cũ)".
  - Bỏ qua điểm khi trích đoạn nói về nơi khác cùng tên, tọa độ không khớp, chỉ có Facebook / trang danh bạ, hoặc tên quá chung.
  - Soát lại từng lô sau khi viết; câu nào không có trong trích đoạn thì xóa trước khi ghi.
- **App:**
  - `kham_pha.py` chỉ dùng mô tả tổng hợp khi điểm chưa có bài Wikipedia / Wikivoyage; `KHAM_PHA_BO_SUNG=0` tắt.
  - API trả `nguon = "Tổng hợp"`, `nguon_ds` (danh sách trang nguồn) và `ngay_tra`; không ghi giấy phép CC.
  - Trang chi tiết hiện "Tổng hợp từ" kèm liên kết từng nguồn và "(tra cứu 05/12/2026)"; thêm chuỗi dịch vi/en/ko/zh.
- **Lượt 2 (cùng ngày, theo yêu cầu "viết tiếp cho 102 điểm còn lại"):**
  - Tra ngược tọa độ 102 điểm bằng Nominatim (OpenStreetMap, 1 yêu cầu/giây) để biết điểm thật sự nằm ở đâu; nhiều điểm hóa ra là nơi khác cùng tên (vd "Phước Hải" TP.HCM = chùa Ngọc Hoàng 73 Mai Thị Lựu, "Sông Ngô Đồng" ở Giao Thủy, "Chùa Phước Hải" vùng Vũng Tàu nằm ở Cần Giờ).
  - Tra lại 92 điểm bằng câu có kèm khu vực (`thu_lai`), viết thêm 40 đoạn.
  - Tên duy nhất nhưng tọa độ sai (Vườn quốc gia Ba Vì nằm ở Đống Đa, Cồn Phụng ở Trà Vinh, Vườn quốc gia Núi Chúa ở Phan Rang): vẫn viết mô tả cho đúng nơi mang tên đó; tọa độ đã sửa ở mục 110.
- **Sau:** có giới thiệu 735 / 797 điểm (trước 369): 347 Wikipedia, 22 Wikivoyage, 366 tổng hợp.
- **Giới hạn:**
  - Còn 62 điểm không có giới thiệu: tên chung chung (Tượng Phật, Chợ Trung Tâm, Vườn Sinh Thái…), đảo/núi nhỏ không có trang nào nói riêng, chùa nhỏ chỉ có Facebook / danh bạ, hoặc nguồn mâu thuẫn (năm lập chùa, địa chỉ).
  - Dữ liệu điểm cần xem lại: tọa độ sai của Vườn quốc gia Ba Vì, Cồn Phụng, Vườn quốc gia Núi Chúa, Hòn Bà (Đà Lạt) → đã xử lý ở mục 110. Chợ Hạ Long, Linh Sơn Cổ Tự, Chùa Vạn Phước, Miếu Ngũ Hành, Chùa Phước Hải trước đây bị ghi nhầm là "tọa độ sai"; kiểm lại trên OSM thì đó là nơi thật cùng tên trong vùng, nên giữ nguyên. "Cây Cô Đơn" (Hồ Tây) đã bị chặt năm 2022.
  - Mô tả tổng hợp dựa trên trang du lịch, báo, blog; độ tin cậy thấp hơn Wikipedia, nên trang chi tiết luôn ghi nguồn và ngày tra để người đọc tự kiểm.
  - Mô tả chỉ có tiếng Việt.
- **Kiểm thử:** `web/backend/kiem_thu_anh_mo_ta_bo_sung.py` thêm 9 phép thử (28/28):
  - trường dữ liệu, độ dài, URL nguồn đều có trong cache, không chỉ nguồn Facebook, không có giá / giờ mở cửa;
  - không đè điểm đã có Wikipedia; API trả nguồn "Tổng hợp" + danh sách nguồn; độ phủ > 650 (thực tế 735).

## 110. Sửa tọa độ điểm bị dò tự động khớp nhầm (05/12/2026)

- **Yêu cầu:** "sửa tọa độ các điểm sai".
- **Nguyên nhân:** khi mở app ra toàn quốc (mục 49), `xu_ly/ra_soat_toa_do_app.py` dò lại tọa độ cho điểm chưa có Wikidata / OSM bằng cách khớp tên (bỏ dấu). Bước này đã dời tọa độ 135 điểm, trong đó 101 điểm còn trong app. Nhiều điểm đúng (Địa đạo Củ Chi, Thác Pongour, Đèo Mã Pì Lèng, Hang Múa…), nhưng một số khớp nhầm:
  - nơi khác trùng tên, kể cả trùng khi bỏ dấu: "Đền Trần" → Đền Trấn Vũ (Long Biên); "Sông Ngô Đồng" → sông Sò ở Giao Thủy; "Buôn Jun" → ranh giới một buôn khác ở Krông Năng;
  - tượng, cổng, địa danh hành chính trùng chữ: "Phật Thích Ca", "Tượng Phật Di Lặc" → tượng trong chùa ở TP.HCM; "Chợ Đêm Phú Quốc" → một cổng ở Grand World; "Núi Hoàng Liên Sơn" → một địa danh ở Lai Châu.
- **Cách soát** (101 điểm, thêm các điểm có tọa độ sai đã thấy ở mục 109): so tọa độ gốc trong dữ liệu tour với tọa độ hiện tại; tra ngược cả hai bằng Nominatim (1 yêu cầu/giây); xem nhãn và loại đối tượng trên Wikidata / OSM; tìm điểm trùng tên trong cùng vùng.
- **Sửa tọa độ (5 điểm, `lat_lon` thủ công):**
  - Vườn quốc gia Ba Vì: theo Wikidata Q1134517 (trước nằm ở Đống Đa, lệch 49,1 km).
  - Vườn quốc gia Núi Chúa: theo Wikidata Q1320113 (trước ở Phan Rang, lệch 20,9 km).
  - Cồn Phụng: cù lao giữa sông Tiền theo OpenStreetMap (trước là một cồn trùng tên ở Trà Vinh cũ, lệch 52,7 km).
  - Buôn Jun: bên hồ Lắk, lấy lại tọa độ gốc của dữ liệu tour (lệch 74,3 km).
  - Sông Ngô Đồng: Tam Cốc (bến Văn Lâm), lấy lại tọa độ gốc (lệch 45 km).
- **Loại khỏi gợi ý (11 điểm, `loai_bo` thủ công)** vì không xác định được nơi thật hoặc trùng điểm khác:
  - Hà Nội: Đền Trần, Đền Hạ, Đền Thờ Mẫu, Chợ Trung Tâm.
  - Ninh Bình: Sông Hồng.
  - Phú Quốc: Chợ Đêm Phú Quốc (trùng Chợ Đêm Dinh Cậu).
  - Sa Pa: Núi Hoàng Liên Sơn (tên cả dãy núi; đã có Đỉnh Fansipan, Vườn Quốc Gia Hoàng Liên Sơn).
  - TP.HCM: Phật Thích Ca, Tượng Phật Thích Ca Mâu Ni, Tượng Phật Di Lặc.
  - Đà Lạt: Hòn Bà (Wikidata có ít nhất 7 núi / đảo cùng tên; tọa độ là một ngọn núi GeoNames ở Ninh Sơn).
- **Giữ nguyên:** những điểm bị dời sang một nơi thật cùng tên, có tọa độ đúng với nơi đó, ví dụ Chùa Bà (= Chùa Bà Thiên Hậu), Phước Hải (= Chùa Ngọc Hoàng), Đền Vua Hùng (đền trong Thảo Cầm Viên), Chùa Vạn Linh (Biên Hòa), Chùa Ông Cần Thơ (Ninh Kiều), Đền Bến Dược (Củ Chi). Số lượt tour của các điểm này có thể tính từ tour ở vùng khác, nên mức nổi tiếng chỉ mang tính tương đối.
- **Ghi vào:**
  - `ung_dung/sua_du_lieu_toan_quoc.csv` (16 dòng `thu_cong`, lý do ghi rõ nguồn và độ lệch);
  - danh sách `THU_CONG` của `xu_ly/ra_soat_du_lieu_toan_quoc.py`, để chạy lại vẫn ra cùng kết quả. `ap_sua_du_lieu` trong `lap_lich_vn.py` áp khi khởi động, không cần dựng lại `dia_diem_app_toan_quoc.csv`.
- **Mô tả:**
  - Viết lại mô tả Sông Ngô Đồng cho đúng Tam Cốc (lượt 2 ở mục 109 viết theo tọa độ sai, nói về sông ở Giao Thủy).
  - Viết thêm mô tả Buôn Jun (bên hồ Lắk).
  - Cả hai dùng kết quả Tavily của câu tìm gốc (đã lưu), không tốn thêm lượt tra.
- **Sau:** app hiện 786 điểm (trước 797), trong đó 734 điểm có giới thiệu. Hai điểm bị loại có sẵn mô tả (Sông Hồng ở Ninh Bình, Núi Hoàng Liên Sơn); Buôn Jun có mô tả mới. Số điểm chưa có giới thiệu còn 52.
- **Kiểm thử:** chạy lại lần lượt 21 bộ kiểm thử backend, tất cả đều đạt (anh_mo_ta 28/28, chi_tiet 29/29, dia_diem_moi 29/29, tinh_nang_12_2026 111/111, tro_ly_ai 165/165…).
- **Ma trận OSRM (cùng ngày, theo yêu cầu "chạy lại ma trận OSRM cho các điểm đã sửa"):**
  - `thu_thap/osrm_app.py` trước đây tính theo tọa độ trong `dia_diem_app_toan_quoc.csv`, chưa áp các dòng `lat_lon` của tệp sửa dữ liệu. Vì vậy cả 6 điểm sửa từ tháng 11 (Sông Hậu, Hang Sơn Đoòng, Bãi Khem, Chùa Hoằng Pháp, Cầu Cổ Chiên, Đền Vua Lê) cũng đang tính đường theo chim bay × hệ số. Script nay áp `lat_lon` trước khi tính (tắt bằng `SUA_DU_LIEU=0`, giống bộ lập lịch).
  - Tính lại 9 vùng có tọa độ đổi: Cần Thơ, Hà Nội, Mỹ Tho – Bến Tre, Ninh Bình, Ninh Thuận, Phong Nha, Phú Quốc, Tây Nguyên, TP.HCM. Dùng máy chủ OSRM công khai như trước, khoảng 20 lượt gọi, không thiếu tuyến nào. 23 vùng còn lại giữ nguyên ma trận cũ.
  - Ví dụ khách sạn trung tâm → điểm: VQG Ba Vì 60,0 km (trước 4,0 km vì tọa độ ở Đống Đa); Cồn Phụng 7,1 km (trước 76,6 km); Sông Ngô Đồng 0,7 km (trước 66,2 km); Sông Hậu 0,2 km (trước 89,8 km).
  - Hang Sơn Đoòng cách đường ô tô gần nhất 3,2 km nên vẫn tính chim bay × hệ số (như các điểm đảo, giữa vịnh).
  - **Chỉ thay hàng / cột của điểm đã sửa, các cặp khác giữ số cũ (`gop_cu`).** Lần đầu thay cả ma trận vùng bằng bản tính mới. Khi đó bản đồ OSM đã cập nhật làm đổi cả quãng đường giữa các điểm không sửa: ở Hà Nội 393 cặp lệch hơn 0,5 km, lớn nhất 16 km (Đền Đô → Đền Và). Lịch Hà Nội vì vậy đổi theo, và phép thử "dành ngày 1 cho Động Hương Tích" trong `kiem_thu_tinh_nang_12_2026.py` hỏng (108/111). Chạy lại với ma trận Hà Nội cũ thì đạt 111/111.
    - Vì vậy `osrm_app.py` nay mặc định giữ ma trận cũ cho cặp điểm không đổi tọa độ. Các ma trận đã tải được gộp lại, không phải gọi máy chủ thêm.
    - File npz ghi `ngay_lay` (ngày của ma trận gốc, 30/10/2026) và `ngay_lay_diem_doi` (05/12/2026).
    - `--lam-lai` vẫn tính mới cả vùng; khi dùng phải chấp nhận lịch các vùng đó có thể thay đổi.
  - Vinwonders Nam Hội An (vùng Đà Nẵng – Hội An) vẫn dùng ma trận cũ của 3 vùng, giữ nguyên để kết quả đã đánh giá không đổi; điểm này tính chim bay × hệ số.
  - Ma trận cũ và bản tính mới toàn bộ đều được sao lưu ngoài dự án.
  - Kiểm thử sau khi gộp: 21 bộ backend đều đạt, gồm `kiem_thu_tinh_nang_12_2026.py` 111/111.
- **Giới hạn:**
  - Ma trận OSRM ban đầu tính theo tọa độ cũ; đã chạy lại (xem "Ma trận OSRM" bên dưới).
  - Vùng của điểm vẫn theo kết quả dò cũ. Ví dụ Đền Bến Dược thuộc vùng Tây Ninh dù nằm ở Củ Chi, vì tâm vùng gần hơn.
  - 417 điểm "không tìm thấy" trong bước dò tọa độ vẫn không dùng (mục 49).

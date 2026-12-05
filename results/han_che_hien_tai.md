# Hạn chế hiện tại của hệ thống (cập nhật 11/11/2026)

`ghi_chu_han_che.md` là nhật ký theo thời gian (31 mục). Nhiều hạn chế ghi ở mục trước đã được sửa ở mục sau. File này là **danh sách gộp duy nhất**, ghi lại trạng thái hiện tại của từng hạn chế.

## A. Đã khắc phục (không còn là hạn chế)

| # | Hạn chế cũ | Cách khắc phục | Bằng chứng |
|---|---|---|---|
| 1 | Quãng đường = chim bay × 1,3 (đặt tay) | Ma trận đường bộ thật (OSRM / OpenStreetMap) cho 206 tọa độ. Điểm lên bằng cáp treo / thuyền dùng hệ số vòng đo từ dữ liệu | Cách cũ sai trung vị 8,4%, 11,5% số cặp sai > 25% (mục 31) |
| 2 | Mùa mưa (tháng 9–12) và mùa nắng (tháng 4–8) đặt tay | Khí hậu Open-Meteo / ERA5 2015–2024: mức mưa to và tỷ lệ ngày ≥ 35 °C theo vùng, theo tháng | Tháng 9 giảm còn khoảng 1/3 mức tháng 10; tháng 4 ở Đà Nẵng – Hội An không còn tính là mùa nắng (mục 31) |
| 3 | Giá sai: Hòn Chén 0 đ, trẻ em ở 3 lăng tính giá người lớn, bảo tàng 3D 30.000 đ | Đối chiếu web, mỗi dòng có link nguồn (37 điểm) | `xac_minh_gia_gio.csv` |
| 4 | Chia ngân sách theo ngày kiểu tham lam: ngày đầu tiêu nhiều, ngày cuối hết tiền | Khi phát hiện ngày thiếu tiền hoặc ngày trống, lập thêm phương án chia đều và phương án ở 1 khu, giữ phương án có tổng điểm thưởng (mục tiêu của bộ lập lịch) cao nhất | Huế 3 ngày / 3,2 triệu: số điểm 4/2/0 → 4/2/1; Đà Nẵng – Hội An ngân sách rất hẹp: hết ngày trống do tiền chuyển khu (mục 32) |
| 5 | Nhà cổ / bảo tàng phố cổ Hội An (mở 8:00–17:00) bị gộp vào lượt thăm phố cổ buổi tối, nên không bao giờ đi được | Điểm con chỉ được gộp vào điểm cha khi giờ mở cửa cho phép; 8 điểm được tách ra để xếp ban ngày hoặc gợi ý lấp khoảng trống | Mục 32 |
| 6 | Không mô hình giờ nghỉ trưa của bảo tàng | Cột `nghi_trua` (vd Hoàng Sa 11:30–13:30); lượt tham quan không được chạm khung đó | Mục 32 |
| 7 | Không có lựa chọn xe buýt Đà Nẵng ↔ Hội An | Ghi chú tuyến LK02, giá 20–35 nghìn đ, 5:45–18:00 (có nguồn) | Mục 32 |
| 8 | Chuyến 1 đêm chạy qua lại giữa hai khu | Kiểm tra lại: chuyến 1 đêm ở một khu | Mục 32 |
| 9 | Chọn tham số trên chính bộ đo (rò rỉ) | Chia tour A / B / C: chọn trên B, báo cáo một lần trên C, có khoảng tin cậy bootstrap | Mục 29 |
| 10 | 24 tham số tự đặt chưa kiểm tra | Phân tích độ nhạy 15 tham số (mỗi tham số 2 mức, tập B). Chỉ `PHAT_DIEM_THEM` và `MU_THOI_LUONG` nhạy rõ; 13 tham số còn lại làm giống tour đổi ≤ 0,014 | `do_nhay_tap_B.md`, `do_nhay_tap_B_2.md` |
| 11 | Mô hình hành vi không đóng góp ở cấp lịch ngày | Ablation trên C xác nhận; mô hình được dùng đúng bài toán của nó (gợi ý điểm thay thế khi bấm Đổi) | Mục 29 |
| 12 | Ngày đi 82–165 km (Huế) | Trần km/ngày học từ tour (phân vị 90) | Mục 27 |
| 13 | "Tổng 6 triệu cho 4 người" bị hiểu thành 24 triệu | Bộ phân loại học máy trên cửa sổ quanh số tiền | Mục 28; kiểm thử hồi quy |
| 14 | Thêm / Bỏ / Đổi một điểm làm xáo trộn cả lịch | Thay đổi tối thiểu (giữ các điểm khác) | Mục 30, AppTest |
| 15 | Gợi ý riêng xếp chỉ theo hệ số, lý do sai | Xếp theo điểm thưởng của bộ lập lịch + lọc khả thi + lý do so với điểm cùng nhóm | Hợp gu 0,48 → 0,61 (mô phỏng) |
| 16 | Cấu hình bộ giải OR-Tools (thời gian, thuật toán) đặt tay | Chọn trên B: 500 ms + GLS + PARALLEL_CHEAPEST_INSERTION | Thưởng +0,06*, nhanh gấp 2,6 lần (mục 33) |
| 17 | `PHAT_DIEM_THEM`, `MU_THOI_LUONG` (2 tham số nhạy) đặt tay | Lưới 3×3 trên B: giá trị hiện tại là tốt nhất | Mục 33 |
| 18 | Hệ số C của 7 bộ phân loại hiểu câu đặt tay | Chọn trên dữ liệu sinh độc lập / CV theo cụm gốc | Đúng hoàn toàn 85→87% và 79→83% (mục 33) |
| 19 | Lập lịch chậm (6–16 giây) | Ma trận thay callback, bỏ lần giải thừa, 500 ms | 2,3–6,0 giây (mục 33) |
| 20 | Giờ mở cửa ước lượng theo loại | 11 điểm lấy giờ từ OpenStreetMap (gồm giờ nghỉ trưa, ngày nghỉ); khớp chặt theo tọa độ và tên | Mục 34 |
| 21 | Không biết sự kiện theo âm lịch (đêm phố cổ 14 âm lịch) | Tự viết bộ đổi âm lịch; để dành phố cổ cho đêm 14 âm lịch, có cảnh báo | Mục 34, phép thử hồi quy |
| 22 | Siêu tham số LightGBM đặt tay | Lưới 18 cấu hình trên val | NDCG@10 test 0,587 → 0,592; 124 → 71 cây (mục 35) |
| 23 | Trần km học bằng chim bay × 1,3 trong khi bộ lập lịch dùng OSRM; K co rút và phân vị đặt tay | Trần km tính bằng đường bộ thật; K, phân vị chọn trên B | Km −1,3/ngày trên C, phủ −1% (mục 35) |
| 24 | Thời tiết chỉ là khí hậu trung bình tháng | Dự báo thực tế Open-Meteo theo từng ngày (16 ngày), sóng biển 7 ngày; mưa to → không biển / thuyền; biển động → không ra đảo | Mục 36, phép thử hồi quy |
| 25 | Giá vé đối chiếu một lần, không biết đã đổi chưa | Script kiểm tra lại nguồn định kỳ; app hiện trạng thái; người dùng báo sai | 25/27 khớp ngày 24/10 (mục 36) |
| 26 | Dữ liệu toàn quốc / mở rộng: giá ước lượng P75 (chợ, chùa, bãi biển bị tính vé), toạ độ sai, tour nhiều ngày xếp như điểm 90 phút, tin bất động sản / khách sạn lẫn vào danh mục | Rà soát toàn quốc: giá theo trung vị có nguồn cùng loại, 6 toạ độ theo Wikidata, 105 điểm loại khỏi gợi ý có lý do | `ra_soat_du_lieu.md`; điểm sai được xếp vào lịch 32 → 0 (`ai_theo_vung.md`; số −5,7 km/ngày ghi ở mục 76 đã đính chính ở mục 78) |
| 27 | Gợi ý vùng theo tháng xếp thuần theo mô hình: tháng 11 thích biển vẫn ra Nha Trang, Đà Nẵng (mưa chỉ là nhãn) | Xếp tầng theo khí hậu ERA5: không nêu sở thích → chỉ đẩy xuống mùa mưa bão miền Trung T9–12; thích biển → theo điều kiện tắm biển (tốt / nước lạnh / mưa rào / động) | Cái giá trên tập C: NDCG@10 −0,011 [−0,016; −0,006] (bản đầu −0,087 đã bỏ) – `xep_tang_khi_hau.md`, mục 78 |
| 28 | Ngày trống: phương án "chia đều ngân sách" không bao giờ chạy ở vùng không chia khu ở (điều kiện viết sai); ngày còn tiền nhưng điểm rẻ bị lọc "giá trị thấp" | Sửa điều kiện; chọn phương án ít ngày trống trước; ngày trống thì lập lại không lọc | Hạ Long 12 triệu: 6 / 4 / 0 → 5 / 5 / 3; 7 triệu: 4 / 0 / 3 → 4 / 1 / 3 (mục 78–79, phép thử hồi quy) |
| 29 | Biển / đảo mùa mưa bão: luật an toàn và giới hạn 1 bãi / ngày chỉ bắt tên "biển / bãi biển"; điểm biển 29 vùng không giảm ưu tiên khi mưa; đảo nhỏ "Hòn …" không bị chặn; mức mưa tương đối (Phan Thiết T11 bị coi là đỉnh mùa mưa) | `BAI_BIEN_AN_TOAN`, `HON_DI_THUYEN` (chỉ khi mưa bão miền Trung / biển động), hệ số mưa cho điểm biển / núi toàn quốc, ngưỡng tuyệt đối `P_MUA_THAM_CHIEU` | Mục 78–79, 2 phép thử hồi quy |
| 30 | Hiểu câu bỏ qua tháng; "gia đình / vợ chồng" không nêu số → 1 người, ngân sách mỗi người; "tháng mười hai" → 2 người; tìm "đi biển tháng 11" ra Sa Pa, "leo núi săn mây" ra Cát Tiên, Vũng Tàu | Trường tháng / ngày đi; số người mặc định có ghi chú; bỏ cụm tháng trước khi so khớp; lọc vùng biển (≥ 2 điểm biển) / ưu tiên vùng núi cao theo khí hậu | 3 bộ câu thử không đổi; phép thử hồi quy; mục 78–79 |
| 31 | VinWonders Nam Hội An bị tạm loại vì toạ độ sai (nằm ở Đà Nẵng) | Toạ độ OpenStreetMap (15.7888, 108.4108) trong `sua_du_lieu_toan_quoc.csv`; điểm đã có mã trong dữ liệu tour nên không cần huấn luyện lại | Xếp được vào lịch (mục 80) |
| 32 | Câu hỏi về sản phẩm tour có tên bị đoán ra sở thích từ tên tour (“tour Châu Đốc – Núi Cấm – Rừng Tràm” → Thiên nhiên) | Bỏ tên sản phẩm trước khi tìm bằng chứng sở thích | TEST4 sạch: đúng hoàn toàn 67,5 → 76,7 % (+9,2 [+3,3; +15,8]*), đoán bừa 42,7 → 26,7 % (`so_thich_test4.md`) |
| 33 | Các ngưỡng khí hậu tự đặt chưa kiểm tra | Độ nhạy: đổi từng ngưỡng ± – kết luận chính không đổi, chỉ vùng ở biên đổi nhãn | `do_nhay_khi_hau.md` |
| 34 | Lịch nhiều ngày “ngược đường”: 32 % điểm gần tâm của ngày khác hơn ngày của mình; phạt quãng đường trong bộ giải đặt tay (0,001) | Thử 4 hướng (phạt km, gom cụm, gom cụm mềm, chọn rồi chia lại bằng bài toán nhiều xe), chọn trên B theo quy tắc đặt trước: W_KM 0,003 | C: −6,8 km/ngày [−9,5; −4,5]*, phủ phải đi −0,008*; gom cụm (thăm dò) giống tour +0,055*, lệch cụm 32 → 10 %, nhưng −0,6 điểm / ngày (`chien_luoc_ngay.md`, mục 81). **Vòng 2 (mục 82):** mặc định thêm “chọn rồi chia lại” – C −4,1 km/ngày*, không mất điểm; bỏ w_cung không hợp lệ (−0,3 điểm / ngày); tùy chọn người dùng “ít di chuyển” −24,3 km/ngày*, −0,4 điểm / ngày, 0/120 lịch đi xa hơn. Tốc độ (mục 83): bỏ lập lại vô ích (kết quả giống hệt 108/108), lịch thường 2,7 giây khi chạy riêng; giới hạn 500 ms / ngày giữ nguyên (thấp hơn làm giảm thưởng – `chon_solver_ms.md`); bật tùy chọn ~9 giây |

| 35 | Điểm chỉ có trong danh bạ Overture chưa xác minh; trùng tên tiếng Anh | Tra trực tuyến mọi điểm bằng chứng yếu: 566 loại, 841/841 điểm tự xếp đã xác minh vị trí; lọc trùng tên (2 cặp thật) | `xac_minh_toan_bo.md`, ghi chú mục 85 |
| 36 | Không có tài khoản / quản trị: dữ liệu sai chỉ sửa được bằng tệp CSV | Tài khoản người dùng (lưu / mở lại lịch, báo lỗi) + trang quản trị (sửa giá / giờ / ẩn điểm áp dụng ngay) | ghi chú mục 86 |

## B. Còn mở – do không có dữ liệu công khai (đã tìm, không bịa số)

| Hạn chế | Đã thử | Cách xử lý trong app |
|---|---|---|
| Giá khách sạn theo hạng ở khu Hội An | KAYAK chỉ công bố giá thấp nhất / trung bình mọi hạng | Dùng mức chung của vùng Đà Nẵng – Hội An (có nguồn KAYAK) |
| ~80 điểm tự xếp có giá vé ước lượng theo loại; giờ mở cửa phần lớn ước lượng (OSM 51/1.301) | Tra web 162 điểm: 30 có giá, 45 không bán vé, 8 loại / ẩn; nguồn còn lại thưa / mâu thuẫn | Ghi “ước lượng” từng điểm; người dùng báo lỗi, quản trị viên sửa trực tiếp |
| Giá thuyền phá Tam Giang, đầm Chuồn | Không có bảng giá công bố | Ghi "ước lượng" |
| Khoảng 25 điểm nhỏ có thu vé (ít khi được xếp) | Đã tra thêm các bảng giá Huế 2025–2026: không có Hổ Quyền, Văn Miếu, Trấn Hải Thành, lăng Kiến Phúc… | Giá theo loại điểm, ghi rõ "ước lượng"; khung "Nguồn dữ liệu" đếm số điểm đã đối chiếu |
| Giá vé người cao tuổi | Huế có chủ trương miễn giảm nhưng chưa công bố mức | Tính như người lớn (an toàn cho ngân sách) |
| Thời lượng tham quan thực tế | Thử lấy từ ảnh YFCC: chỉ là cận dưới, quá ít lượt | Giữ ước lượng theo tour / loại điểm |
| Giá xăng trực tiếp | Petrolimex tải bằng JavaScript, PVOIL chặn | Cập nhật tay (ảnh hưởng ~600 đ/km) |
| Kẹt xe, tốc độ thực tế, đường thủy | OSRM chỉ có tốc độ đường vắng | Tốc độ nội thành ước lượng 22 / 35 km/h |

## C. Còn mở – cần người dùng thật (không làm được bằng code)

| Hạn chế | Kế hoạch |
|---|---|
| "Lịch tốt" hiện chỉ đo bằng mức giống tour công ty – thước đo này đã **bão hòa** (mọi cấu hình 0,433–0,453, `lap_lich_tuan_tu.md`) | **Công cụ đã sẵn sàng, chờ chạy:** thử nghiệm so sánh mù trên web (tab "So sánh hai lịch", thí nghiệm 1: đầy đủ / chỉ phổ biến + luật) + SUS; kế hoạch `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`, phân tích `train/danh_gia_app/phan_tich_so_sanh.py` |
| Cá nhân hóa mới chỉ đánh giá bằng người dùng mô phỏng; trên dữ liệu bán thực, hồ sơ còn kém xếp theo phổ biến (`tron_pho_bien.md`) | **Công cụ đã sẵn sàng:** thí nghiệm 2 của trang so sánh – có / không có hồ sơ dựng từ ~10 điểm 👍 / 👎, tách hiệu ứng trực tiếp và khái quát |
| Gợi ý theo cộng đồng chưa bật (cần ≥ 20 phiên) | Tự bật khi đủ dữ liệu |
| Bộ câu thử hiểu câu do tác giả viết | Phiếu khảo sát trên web thu 2–3 câu mô tả chuyến đi của mỗi người tham gia → bộ thử độc lập, chỉ đo một lần |

## D. Giới hạn phạm vi (chấp nhận, nêu trong báo cáo)

- Phạm vi: **toàn quốc 32 vùng app**; 818 điểm từ dữ liệu hành vi + **89 điểm hiển thị và 906 điểm ẩn từ nguồn mở** (Overture, Wikidata – mục 70; `results/cold_start.md`). Vùng thưa nhất vẫn ít điểm (Lý Sơn 3, Cà Mau 5) – giới hạn của dữ liệu mở; app đề xuất ghép tuyến khi lịch có ngày gần như trống. 156 điểm của 3 vùng Đà Nẵng – Hội An – Huế được rà tay về giá, giờ, thời lượng; các vùng khác dùng giá / giờ ước lượng theo loại, ghi rõ mức tin cậy.
- Hiểu sở thích: bản v2 + bỏ tên sản phẩm (mục 80) trên **TEST4** (120 câu người dùng mới, gán nhãn sau khi đóng băng) đúng hoàn toàn **76,7 %** (v2 trước 67,5 %, bộ cũ 45,8 %), tỉ lệ đoán bừa sở thích ở câu không có sở thích **26,7 %** (trước 42,7 %); lỗi “hồ sơ / hồ bơi” đã sửa và đo một lần trên **TEST5** (120 câu mới, mục 83): **83,3 %** so với 75,0 % của bản TEST4 (+8,3 [+3,3; +13,3]*), đoán bừa 20,5 %; lỗi còn lại: tên tour có “Show …”, “hồ bơi” ở vài câu, câu kể lại chuyến đi. Các trường có cấu trúc (nơi đến, số ngày, ngân sách, số người) đúng 100 % trên bộ 30 câu độc lập. Đọc tên điểm dùng từ điển tên.
- **Xác thực địa điểm** (mục 84, `xac_minh_toan_bo.md`): 848/855 điểm tự xếp vào lịch (99,2 %) được xác nhận vị trí bằng rà tay hoặc Wikidata / GeoNames / OSM; 7 còn lại có nhiều tour / ảnh. **648/826 điểm ẩn** (chỉ hiện khi tìm) chỉ có trong danh bạ Overture, chưa xác minh từng điểm – mẫu 40 điểm cho thấy ~15 % rác và ~15–20 % bản tiếng Anh trùng điểm đã có; điểm ẩn mang nhãn mức tin cậy.
- Dự báo thời tiết theo ngày chỉ có cho 16 ngày tới (sóng biển 7 ngày, mục A.24); chuyến đi xa hơn dùng khí hậu trung bình nhiều năm.
- Lập lịch tham lam theo ngày. Bản lập cả chuyến một lần cho lịch rỗng ở 20–25% yêu cầu nên không dùng. Chấm điểm động (chấm lại theo lịch vừa lập rồi giải lại) không cải thiện độ giống tour ở mức cả ứng dụng (−0,008; gọn hơn 3,7 km/ngày*) và chậm 2,3 lần nên tắt (`SO_VONG_DONG = 0`).
- OR-Tools dừng theo thời gian (500 ms): chạy riêng cho cùng lịch (10/10), lệch khi nhiều tiến trình tranh CPU. Script đánh giá đặt `SO_LOI_GIAI=150` (tất định, chậm ~3,5 lần, thưởng ngang) – mục 80.

## E. Kết quả mới (04–11/11/2026)

| Nội dung | Kết quả | Bằng chứng |
|---|---|---|
| Mốc mô hình tuần tự SASRec / GRU4Rec cho gợi ý điểm tiếp theo | Chỉ mã điểm: 0,466 (≈ phổ biến 0,442); + nội dung + khoảng cách: 0,579 (≈ Markov 0,582); đều kém LightGBM 0,651 có ý nghĩa | `so_sanh_tuan_tu.md` |
| Mô hình lai LightGBM + 3 đặc trưng SASRec | 0,657, **+0,010 [+0,005; +0,015]*** so với LightGBM; dùng cho nút "Đổi" (suy luận NumPy, khớp PyTorch 5·10⁻⁶) | `so_sanh_tuan_tu.md`, `ung_dung/sasrec_numpy.py` |
| Lập lịch tuần tự (chấm điểm động) ở mức cả app | Không cải thiện; tắt | `lap_lich_tuan_tu.md` |
| Đóng góp đo được của mô hình hành vi ở mức app | **Không có ở mức lịch nhiều ngày** (đo cuối, W_KM 0,003 + chọn rồi chia lại, mục 82): chỉ phổ biến + luật giống tour hơn +0,018* và gọn hơn 3,4 km/ngày* so với ứng dụng đầy đủ; bỏ riêng mô hình hành vi −0,4 km (n.s.); theo 32 vùng −0,1 [−3,5; +3,4]. Cải thiện độ gọn đến từ tối ưu di chuyển (`chien_luoc_ngay.md`) | `lap_lich_tuan_tu.md` |
| Lỗi đồng thời trong backend web (bộ lập lịch dùng chung giữa các phiên) | Đã sửa: **kho 3 bộ lập lịch** (`SO_BO_LAP`, bản sao ~180 MB), mỗi yêu cầu lập lịch mượn 1 bản – nhiều người lập lịch cùng lúc (trước: khóa chung, chờ lần lượt); 6 phiên song song cho lịch giống hệt chạy tuần tự | `web/backend/dich_vu.py` (`khoa_lap`), mục 80 |
| Báo cáo | Chương 4 (thử nghiệm và đánh giá) | `bao_cao/tao_chuong_4.py` |
| Danh mục phụ thuộc dữ liệu tour (vùng ít tour có 3–8 điểm) | Vũ trụ ứng viên từ nguồn mở + mô hình cold-start đánh giá bỏ-một-vùng: TEST NDCG@10 0,494 (AUC 0,775) so với 0,115 (trung bình theo nhóm); thêm 89 điểm hiển thị + 906 ẩn | `cold_start.md`, nhật ký mục 70 |
| Hiểu câu sai không sửa được (phải viết lại câu) | Chip sửa tại chỗ; ghi lại bản sửa làm nhãn | mục 71 |
| Vùng ít điểm cho lịch thưa; không thêm được nơi ngoài gợi ý | Đề xuất ghép tuyến; tìm và thêm nơi bất kỳ (kể cả điểm ẩn) | mục 72 |
| App chỉ dùng trước chuyến đi | Chế độ trong chuyến: lập lại phần còn lại hôm nay khi trễ / mưa / mệt | mục 73 |
| Hiểu sở thích yếu (63 %), đo trên bộ câu đã dùng khi sửa | Hiểu sở thích v2 + 4 đợt câu độc lập (đóng băng trước khi đo): TEST3 66,7 % so với 50,0 %*; bản bỏ tên sản phẩm TEST4 76,7 % so với 67,5 %* | `so_thich_v2.md`, `so_thich_test4.md`, mục 74, 80 |
| Người dùng không thấy AI làm gì | Độ tin cậy + bằng chứng hiểu câu; số liệu AI trên từng điểm; "AI đã giúp gì?"; "Vì sao không có X?"; tab "AI" | mục 75 |

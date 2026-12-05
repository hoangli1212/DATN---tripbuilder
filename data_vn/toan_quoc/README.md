# Bộ dữ liệu du lịch toàn quốc – TripBuilder VN

Tài liệu mô tả (datasheet) cho bộ dữ liệu dùng để train và đánh giá hệ gợi ý và lập lịch trình du lịch. Bộ gồm 33 vùng du lịch Việt Nam.

- Tạo ngày 25/10/2026. Toàn bộ dựng lại được bằng các script ở mục 5.
- Số liệu cuối cùng nằm ở `thong_ke_day_du.json`.

## 1. Mục đích

| Bài toán | Tệp dùng |
|---|---|
| Gợi ý địa điểm kế tiếp / trong ngày theo hành vi (LambdaMART, Markov, NPMI cùng ngày) | `hanh_trinh.csv`, `luot_ghe.csv`, `dia_diem.csv` |
| Thích nghi trong phiên: biết k điểm đầu, đoán phần còn lại, trên hành trình thật | như trên; YFCC và Commons có người dùng và giờ thật |
| Khớp câu nói với địa điểm (PhoBERT, reranker) | `cau_mo_ta.jsonl`, `tai_lieu_dia_diem.jsonl`, `wikipedia_dia_diem.jsonl` |
| Đặc trưng ngữ cảnh: dịch vụ quanh điểm | `dia_diem_overture.csv` |
| Gợi ý vùng đến theo mùa, kiểu chuyến đi | `vung.csv`, `khi_hau_vung_thang.csv`, `chuoi_vung_tripadvisor.csv`, `wikivoyage_vung.jsonl` |
| Lập lịch: đi lại, giờ mở cửa | `osrm/<ma_vung>.npz`, `dia_diem_osm.csv`, `dia_diem_day_du.csv` |

## 2. Các tệp

| Tệp | Một dòng là | Cột chính |
|---|---|---|
| `vung.csv` | 1 vùng (33 vùng) | `ma_vung`, `ten_vung`, tâm `lat`/`lon`, `ban_kinh_km`, `vung_app`, số địa điểm / ngày tour / hành trình YFCC |
| `dia_diem.csv` | 1 địa điểm tham quan | `ma_dd`, `ten`, `nhom` (8 nhóm), tọa độ, `time` (giây; phần lớn là mặc định theo nhóm, xem `anh_phut_*` để có số đo thật), `vung`, `tour_clus`, `wikidata`, `ten_khac`, `nguon`, `so_lan_nhac_tour`, `so_cong_ty`, **`so_nguon_xac_nhan`**, `nguon_xac_nhan`, `so_luot_tour`, `so_nguoi_yfcc`, `so_nguoi_commons` |
| `dia_diem_day_du.csv` | như trên, thêm thuộc tính | + `opening_hours`, `gio_mo_osm`, `gio_dong_osm`, `ngay_nghi_osm`, `thu_phi_osm`, `website`, `co_wiki_vi`/`en`, `so_cau_mo_ta`, `so_luot_tap_A` |
| `dia_diem_loai.csv` | địa điểm **bị loại** | tọa độ mâu thuẫn với lịch trình; tên chứa địa danh vùng khác nhưng tọa độ không ở đó; không có nguồn nào xác nhận. Kèm lý do; cần rà soát tay |
| `dia_diem_lam_giau.csv` | 1 địa điểm | `tinh`; thời gian lưu lại đo từ ảnh (`anh_phut_trung_vi`, `anh_phut_p75`, `anh_so_luot_do_duoc`); tỷ lệ giờ chụp sáng / trưa / chiều / tối (`anh_ty_le_*`); tỷ lệ buổi trong lịch trình tour (`tour_ty_le_*`); 12 thẻ chi tiết (`the`, xác suất `the_p_*`, `the_nguon`) |
| `gia_gio_tra_web.csv` | 1 điểm tra trên web | giá người lớn, ghi chú miễn giảm, giờ mở / đóng, ngày nghỉ, URL nguồn, loại nguồn (chính thức / báo / trang du lịch), ngày nguồn, mâu thuẫn |
| `gia_gio_wikivoyage.csv`, `wikivoyage_listing.csv` | mục liệt kê Wikivoyage | giờ, giá (chuỗi gốc), số tiền VND khi ghi rõ, lastedit, URL |
| `luot_ghe_gio_tour.csv` | 1 lượt ghé tour có giờ thật | `trail_id`, `ma_dd`, `gio_lich_trinh` (giờ thập phân) |
| `ra_soat_dia_diem.csv`, `ra_soat_tu_dong.csv` | 1 điểm được rà soát | nguồn tìm thấy (Wikidata / OSM / Overture), mã, tọa độ và vùng đề xuất, đề xuất (khôi phục / giữ loại / cần xem tay / xác nhận) |
| `vung_thang_anh.csv` | 1 vùng × 1 tháng | tỷ lệ ngày-người chụp ảnh theo tháng (mùa đông khách), `so_ngay_nguoi` |
| `hanh_trinh.csv` | 1 hành trình (1 ngày tour, hoặc 1 chuyến của 1 người YFCC / Commons) | `trail_id`, `nguon` (tour/yfcc/commons), `nhom` (khóa chia tập), `nguoi_dung`, `cong_ty`, `url`, `vung`, `so_diem`, `ngay_that`, **`tap` (A/B/C)** |
| `luot_ghe.csv` | 1 lượt ghé | `trail_id`, `thu_tu`, `ma_dd`, `t_dau`, `t_cuoi`, `so_anh` |
| `cau_mo_ta.jsonl` | 1 câu mô tả địa điểm trích từ tour, đã che tên | `ma_dd`, `cau_che`, `cau_goc`, `tap` (train/val/test = A/B/C theo nhóm tour), `nhom_tour` |
| `tai_lieu_dia_diem.jsonl` | 1 tài liệu ghép cho mỗi địa điểm có câu | `ma_dd`, `tai_lieu` |
| `wikipedia_dia_diem.jsonl` | 1 bài Wikipedia (vi/en) của 1 địa điểm | `ma_dd`, `trang`, `tieu_de`, `url`, `cach` (wikidata / tim_ten), `noi_dung` |
| `dia_diem_overture.csv` | 1 địa điểm | ghép Overture (`ov_loai`, `ov_dia_chi`, `ov_website`, `ov_tin_cay`, `ov_so_nguon`); số quán ăn, quán cà phê, chỗ ở, điểm tham quan trong 500 m và 1 km |
| `cho_o_overture.csv` | 1 chỗ ở (khách sạn / homestay / resort…) trong ≤ 25 km quanh khu khách sạn trung tâm của 1 vùng app (22/11/2026; 19.593 chỗ, 32 vùng) | `vung`, `ten`, `loai` (Overture), `hang` (`tiet_kiem` / `tam_trung` / `cao_cap` – **đoán theo tên + loại**, Overture không có hạng sao hay giá), `lat`/`lon`, `dia_chi`, `website`, `tin_cay`, `ov_id`, `km_tam`. Lọc: tên có từ chỉ chỗ ở và không có từ loại trừ (phòng khám, bất động sản, karaoke…), hoặc loại hotel / resort / inn / B&B tin cậy ≥ 0,85; tin cậy ≥ 0,6; bỏ trùng tên trong ~200 m. Dùng cho mục "🏨 Gợi ý chỗ ở" của web app |
| `commons_anh.csv` | 1 ảnh Commons chụp từ 2015 | `pageid`, `tep`, `nguoi`, `chup_luc`, `lat`, `lon`, `giay_phep` |
| `wikivoyage_vung.jsonl` | 1 bài cẩm nang Wikivoyage (vi/en) của 1 vùng | `ma_vung`, `trang`, `tieu_de`, `url`, `noi_dung` |
| `chuoi_vung_tripadvisor.csv` | 1 lần ở khách sạn của 1 người | `user_id`, `ngay`, `vung_du_lich`, `khach_san`, `rating`, `kieu_chuyen_di` |
| `khi_hau_vung_thang.csv` | 1 vùng × 1 tháng (33 vùng của `vung.csv` + vùng thêm tay của app) | lượng mưa TB, tỷ lệ ngày mưa ≥ 20 / 50 mm, Tmax/Tmin TB, ngày nắng nóng ≥ 35 °C, cảm giác ≥ 40 °C, ngày rét ≤ 15 °C, gió |
| `khi_hau_ngay/<ma_vung>.csv` | 1 ngày, 2015–2024 | số liệu ngày gốc |
| `osrm/<ma_vung>.npz` | ma trận của 1 vùng | `ma_dd` (−1 = tâm vùng), `km`, `phut` đường bộ, `bat_m` (khoảng cách điểm bị bắt vào đường) |
| `sua_danh_muc.csv` | 1 sửa đổi danh mục của app | `vung`, `ten`, `truong` (`loai_bo` / `doi_nhom`), `gia_tri`, `ly_do` – áp khi web app nạp (ví dụ ẩn 18 điểm tên tiếng nước ngoài trùng điểm tiếng Việt, 20/11/2026) |
| `dia_diem_them_tinh.csv` | 1 điểm thêm có nguồn, nối vào CUỐI danh mục app (chỉ số điểm cũ không đổi) | như điểm quản trị thêm + `don_vi` (`thuyen` = giá cả thuyền), `suc_chua`, `an` (1 = chỉ xếp khi người dùng chọn), `thay_cho` (chọn điểm này thì không xếp điểm tên đó), `ly_do`, `tin_cay` (nhãn tin cậy riêng, trống = "đã đối chiếu web"). 21/11/2026: tách "Sông Hương" thành dạo bờ sông (miễn phí, điểm cũ) + "Đi thuyền rồng trên sông Hương" (700.000 đ/thuyền). 02/12/2026: **vùng thêm tay `khe_sanh` (Khe Sanh – Quảng Trị)** – 10 điểm chỉ có ở tệp này + 1 dòng `ung_dung/chi_phi_vung_them.csv`; ma trận đường `osrm_app/khe_sanh.npz`, khí hậu trong `khi_hau_vung_thang.csv` (tại khách sạn trung tâm); không có trong `vung.csv` nên không vào mô hình gợi ý vùng |
| `dia_diem_them_tinh_vec.json` | vectơ e5 của điểm thêm tĩnh | khóa = tài liệu mô tả; tự mã hóa lại khi đổi mô tả |
| `le_hoi.csv` | 17 lễ hội / sự kiện có nguồn (03/12/2026), app báo khi rơi vào ngày của chuyến | `vung` (`*` = toàn quốc), `ten`, `lap` (`nam_am` / `nam_duong` / `nam_le_duong` / `thang_am` / `hang_tuan` / `mot_lan`), `bd`, `kt`, `dia_diem`, `mo_ta`, `nguon`, `ghi_chu`. Âm lịch đổi bằng `ung_dung/am_lich.py`; bỏ qua tháng nhuận; `diem_app` = tên điểm trong app để nút “Xếp … vào ngày N” (7 lễ hội có) |
| `dac_san_qua.csv` | 68 món quà đặc sản, đủ 33 vùng (03/12/2026), hiện trong lịch trình | `vung`, `ten`, `mo_ta`, `gia` (giá tham khảo theo bài viết, có thể trống), `mua_o`, `nguon` |
| `doc_bac.csv` | 17 điểm phải leo bậc / dốc, có nguồn (03/12/2026) | `ten`, `vung`, `muc` (`nhieu` ≥ khoảng 300 bậc hoặc leo lâu / `vua`), `ghi_chu` (số bậc, thời gian leo), `ho_tro` (cáp treo, thang máy…), `nguon`. Thẻ điểm trong lịch hiện thông tin này; nhịp thong thả giảm ưu tiên ×0,5 / ×0,75 |
| `_tien_ich_osm_cache.json`, `_xe_lan_osm_cache.json`, `_anh_geo_cache.json`, `_anh_nhan_dien_cache/` | bộ nhớ đệm khi tải (Overpass; ảnh thu nhỏ Commons đặt tên theo md5 tên tệp) | chạy lại không tải lại |

## 3. Nguồn và giấy phép

| Nguồn | Dùng cho | Giấy phép / điều kiện |
|---|---|---|
| Lịch trình tour của 15 công ty: Bến Thành Tourist, BestPrice, Vietravel, Hoàng Việt, Vietran, Saigontourist, Golden Tour, G Adventures, Intrepid, Exotravel, Lửa Việt, và từ 25/10/2026 thêm Đất Việt Tour, PYS Travel, Vietnam Booking, Viettourist (bộ trích `data_vn/tour_vn2`) | hành vi tập thể, câu mô tả | chỉ trích chuỗi địa điểm cho nghiên cứu; không phát hành lại văn bản; thu thập theo `robots.txt` và sitemap |
| YFCC100M (ảnh Flickr 2004–2014) | hành vi cá nhân thật | Creative Commons (theo từng ảnh); chỉ dùng mã người dùng ẩn danh, giờ chụp, tọa độ |
| Wikidata | tên, tên khác, tọa độ, mã | CC0 |
| Wikipedia vi/en (phần mở đầu), Wikivoyage vi/en (toàn văn) | mô tả địa điểm, mô tả vùng | CC BY-SA 4.0 (ghi `url` từng bài) |
| Wikimedia Commons (ảnh có tọa độ, chụp từ 2015) | hành vi cá nhân gần đây | CC / PD theo từng tệp (`giay_phep`) |
| Overture Maps Places (bản 2026-09-23, tải sẵn) | thuộc tính, ngữ cảnh dịch vụ, danh sách chỗ ở gợi ý | CDLA-Permissive-2.0 / ODbL tùy nguồn |
| OpenStreetMap (Overpass) | giờ mở cửa, thu phí, website | ODbL – © người đóng góp OpenStreetMap |
| OSRM (router.project-osrm.org, bản đồ OSM) | km và phút đường bộ | dịch vụ demo công khai, gọi với mức sử dụng nhẹ |
| Open-Meteo Historical (ERA5) | khí hậu 2015–2024 | CC BY 4.0 |
| Zenodo 7967494 (TripAdvisor) | chuỗi vùng của người dùng thật | CC BY 4.0 |

## 4. Quy trình tiền xử lý

1. **Vùng.** Lấy 33 vùng theo nhãn ngày tour.
   - Tâm vùng là trung vị tọa độ các điểm tour.
   - Bán kính là phân vị 90 của khoảng cách tới tâm, kẹp trong khoảng 10–60 km.
2. **Địa điểm.**
   - Đà Nẵng – Hội An – Huế dùng bộ 156 điểm **đã rà soát tay** (`data_vn/ba_vung`).
   - Nơi khác dùng điểm tour.
   - **Kiểm tra tọa độ theo lịch trình:** với mỗi ngày tour có ghé điểm, đo khoảng cách tới điểm gần nhất khác trong ngày, rồi lấy trung vị qua các ngày.
     - Nếu trung vị lớn hơn 60 km **và** tọa độ nằm ngoài vùng của nhãn thì **loại**. Đây thường là tên chung bị ghép nhầm nơi cùng tên ở tỉnh khác, như "Chùa Ông" Đà Nẵng bị đặt ở TP.HCM.
     - Nếu tọa độ nhất quán với lịch trình nhưng nhãn vùng sai thì **sửa vùng** theo tọa độ.
   - Gắn mã Wikidata khi cùng tên (bỏ dấu) và cách nhau ≤ 3 km.
   - Thêm điểm Wikidata (từ điển, cùng danh sách riêng Hà Nội và TP.HCM) nằm trong khung quét YFCC, với các điều kiện:
     - bỏ tọa độ làm tròn đến 0,01° (sai số khoảng 1 km);
     - gộp nếu trùng tên với điểm đã có trong phạm vi 1 km;
     - chỉ giữ điểm có **từ 2 người chụp ảnh trở lên** ghé (YFCC + Commons).
   - Bộ tour mới (`tour_vn2`) có mã khác bộ cũ: mã trong bộ rà soát tay được đổi sang mã mới (cùng tên trong 300 m, hoặc trùng vị trí trong 50 m). Điểm tour **mới** trong 3 vùng được ghép vào điểm đã rà soát nếu trùng tên (kể cả tên khác): tên gần giống trong 2 km, hoặc tên này chứa trọn tên kia trong 6 km. Không ghép được thì giữ như điểm tour thường.
3. **Hành trình.**
   - **Tour:** mỗi ngày lịch trình là một hành trình. Giờ là giờ giả lập (08:00 + thứ tự).
   - **YFCC:** dùng ảnh 2004–2014 có `accuracy ≥ 13`.
     - Gán ảnh vào địa điểm gần nhất trong 100 m (250 m với công viên và thiên nhiên).
     - Tách chuyến khi hai ảnh cách nhau quá 8 giờ.
     - Gộp các ảnh liên tiếp cùng điểm thành một lượt.
   - **Commons:** ảnh chụp từ 2015 (không trùng giai đoạn với YFCC), lấy quanh từng địa điểm. Gán lại địa điểm theo tọa độ với cùng quy tắc như YFCC. Người = tác giả (Artist), không có thì là người tải lên; bỏ tài khoản bot.
4. **Chia tập không rò rỉ.**
   - Chia theo `nhom`: mỗi nhóm tour gần trùng, hoặc mỗi người dùng YFCC, nằm trọn trong một tập.
   - Tỷ lệ 60/20/20 theo số hành trình, chia riêng từng nguồn, seed 42.
   - Câu mô tả dùng cùng cách chia (A = train, B = val, C = test).
   - **Quy ước:** chọn tham số trên B, báo cáo **một lần** trên C. Đặc trưng độ phổ biến chỉ tính từ A (`so_luot_tap_A`).
5. **Làm sạch theo độ tin cậy.**
   - Mỗi điểm được chấm số nguồn **độc lập** xác nhận: Wikidata, OSM, Overture, Wikipedia, từ 2 người chụp ảnh trở lên, tour "mạnh" (≥ 5 lần nhắc, hoặc ≥ 2 lần từ ≥ 2 công ty).
   - Loại điểm không có nguồn nào: thường là cụm từ chung bị bắt nhầm, như "Hồ Bơi", "Vườn Dừa".
   - Tên chứa địa danh của vùng khác: nếu tọa độ ở đúng vùng trong tên thì sửa vùng; nếu không thì loại vì tọa độ sai ("Halong Bay" gắn Hà Nội). Bỏ qua tên riêng đặt theo địa danh, như phố, công viên, quảng trường, tượng.
6. **Làm giàu** (`xu_ly/lam_giau_dia_diem.py`), chỉ dùng dữ liệu thật:
   - thời gian lưu lại đo từ ảnh (cận dưới);
   - buổi trong ngày lấy từ mốc Sáng / Trưa / Chiều / Tối trong mô tả tour;
   - giờ chụp ảnh, và mùa đông khách theo vùng;
   - tỉnh của mục Wikidata gần nhất (≤ 15 km);
   - **12 thẻ chi tiết gán bằng học máy**: TF-IDF + Logistic Regression, nhãn từ loại hình có cấu trúc OSM / Overture, cộng tiền tố tên rõ nghĩa. Kết quả ở `results/the_dia_diem_danh_gia.md`: macro-F1 0,694 so với 0,487 của luật 8 nhóm (kiểm định chéo 5 phần).
7. **Chuỗi vùng TripAdvisor.** Gán mỗi khách sạn vào vùng gần nhất, nếu nằm trong 1,5 × bán kính vùng.

## 5. Dựng lại (chạy từ thư mục `tripbuilder`)

```
TEN_BO_TOUR=tour_vn2 python xu_ly/tour_chuoi.py && TEN_BO_TOUR=tour_vn2 python huong2_cosine/tour_tai_lieu.py
TEN_BO_TOUR=tour_vn2 python xu_ly/tao_du_lieu_toan_quoc.py   # vùng, địa điểm, hành trình, chia tập, văn bản, chuỗi vùng
python thu_thap/commons_toan_quoc.py && TEN_BO_TOUR=tour_vn2 python xu_ly/tao_du_lieu_toan_quoc.py   # thêm Commons
python thu_thap/wikivoyage_vung.py && python xu_ly/overture_toan_quoc.py
python thu_thap/khi_hau_vung.py            # Open-Meteo
python thu_thap/wiki_toan_quoc.py          # Wikipedia (có cache)
cd thu_thap && python osrm_toan_quoc.py && python osm_toan_quoc.py && cd ..
python xu_ly/ra_soat_dia_diem.py           # rà soát điểm bị loại / điểm mới (Wikidata, Nominatim, Overture) -> chạy lại tao_du_lieu_toan_quoc.py
python thu_thap/wikivoyage_gia_gio.py      # giờ / giá từ mục liệt kê Wikivoyage
python xu_ly/lam_giau_dia_diem.py          # thời gian, buổi, giờ thật trong tour, giờ chụp, mùa, tỉnh, thẻ (học máy)
python xu_ly/hoan_thien_toan_quoc.py       # ghép thuộc tính, kiểm tra toàn vẹn, thống kê
python xu_ly/loc_cho_o_overture.py         # chỗ ở gợi ý cho web app (cho_o_overture.csv, không gọi mạng)
```

Chạy lại `tao_du_lieu_toan_quoc.py` sẽ đổi `ma_dd`. Sau đó phải chạy lại OSRM. OSM và Wikipedia được `hoan_thien_toan_quoc.py` gán lại mã theo cặp (tên, vùng), nên không cần tải lại.

## 6. Hạn chế (ghi vào báo cáo)

- **Tour là hành vi tập thể do công ty thiết kế, không phải lựa chọn của từng khách.** Giờ trong tour là giờ giả lập. Nhiều tour của cùng công ty lặp tuyến; chia tập theo nhóm tour gần trùng để tránh rò rỉ.
- **Commons ít và lệch về người chụp nhiều:** vài người đóng góp phần lớn số ảnh, có cả tài khoản tổ chức.
- **YFCC cũ (2004–2014)** và chỉ phủ khoảng 30 khung tọa độ. Lệch mạnh về Hà Nội và TP.HCM. Nhiều vùng gần như không có YFCC: Phú Yên, Cao Bằng, Tây Nguyên, Ninh Thuận…
- **Mất cân bằng vùng:** Hà Nội và Đà Nẵng có hơn 340 ngày tour, Lý Sơn và Hà Tiên dưới 10. Cần báo cáo kết quả theo từng vùng.
- **Điểm lớn khó gán ảnh**, như vịnh, bán đảo, sông: tọa độ chỉ là một điểm nên số lượt YFCC bị thấp. Ví dụ Vịnh Hạ Long và Bà Nà có 0 người YFCC.
- **Bước kiểm tra tọa độ loại oan vài điểm thật** có tour đi xa trong ngày, như La Vang hay Đồi Đức Mẹ Giang Sơn. Danh sách ở `dia_diem_loai.csv`, cần rà soát tay.
- **Còn vài "địa điểm" là cụm từ chung** do bước trích tên tour bắt nhầm, ví dụ "Bình An", "Nông Sản". Chỉ những cụm có tọa độ mâu thuẫn mới bị loại.
- **Bộ TripAdvisor (Zenodo) hầu như không có Hà Nội, TP.HCM, Đà Nẵng**, nên phân bố vùng trong `chuoi_vung_tripadvisor.csv` lệch về các vùng nhỏ và biển đảo.
- **Số đo thật còn phủ ít:** thời gian lưu lại đo được ở 14% điểm (và chỉ là cận dưới), buổi trong ngày từ tour ở 23%, giờ chụp ảnh ở 18%, mùa ở 15 vùng. Các điểm còn lại để trống, không điền mặc định.
- **Thẻ học máy còn sai** ở điểm phức hợp (Phố cổ Hội An gắn "Tâm linh"), và thẻ "Ngắm cảnh" chỉ có 10 nhãn. Ngưỡng thẻ được chọn trên chính dự đoán kiểm định chéo nên F1 hơi lạc quan.
- **Giá vé chưa có cho vùng ngoài 3 vùng chính.** Không tự điền giá; OSM chỉ có cờ `fee` khi người đóng góp đã ghi.

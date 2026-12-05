# Dữ liệu ngoài đã tiền xử lý – Đà Nẵng, Hội An, Huế

Tạo bằng `xu_ly/tien_xu_ly_ngoai.py` ngày 17/10/2026.

- **Dữ liệu thô:** `D:\DoAnTotNghiep\du_lieu_ngoai\`. Script chỉ đọc, không sửa file gốc.
- **Số dòng từng bước:** xem `bao_cao_tien_xu_ly.csv`.
- **Mã vùng:** dùng giống ứng dụng, gồm `da_nang_hoi_an` và `hue`.
- **Khung tọa độ:**
  - Đà Nẵng – Hội An: vĩ độ 15.75–16.25, kinh độ 107.80–108.60.
  - Huế: vĩ độ 16.10–16.80, kinh độ 107.20–108.00.

## Các bước làm sạch chung

1. Chuẩn hóa Unicode NFC, giải mã HTML, bỏ thẻ HTML và ký tự `\n` thừa, gộp khoảng trắng.
2. Bỏ dòng quá ngắn: review dưới 30 ký tự (nhà hàng dưới 20), bài báo dưới 200 ký tự, trang web dưới 300 ký tự.
3. Bỏ trùng theo khóa là 200 ký tự đầu, đã bỏ dấu câu và chuyển chữ thường.
4. Gán vùng:
   - Dữ liệu có tọa độ: gán theo tọa độ.
   - Dữ liệu chỉ có văn bản: gán theo tên Đà Nẵng / Hội An / Cù Lao Chàm / Huế, có hoặc không dấu. Cột `khu` liệt kê các tên được nhắc.

## Các tệp kết quả

| Tệp | Số dòng | Nội dung | Nguồn – giấy phép | Dùng cho |
|---|---|---|---|---|
| `tripadvisor_khach_san.csv` | 140 | Khách sạn có tọa độ, số review, điểm trung bình | Zenodo 7967494 – CC BY 4.0 | lập lịch, H2 |
| `tripadvisor_review.csv` | 8.359 (Huế 5.493, ĐN – HA 2.866; 657 tiếng Việt) | Review: người dùng, điểm, ngày viết, ngày ở, kiểu chuyến đi, ngôn ngữ, tiêu đề, nội dung | Zenodo 7967494 – CC BY 4.0 | H2 (văn bản lưu trú), cá nhân hóa theo kiểu chuyến đi |
| `tripadvisor_chuoi_nguoi_dung.csv` | 8.142 lượt của 3.320 người (cả Việt Nam; 698 người có khách sạn trong 2 khung), trung bình 2,5 khách sạn mỗi người | Chuỗi khách sạn mỗi người đã ở, sắp theo ngày | Zenodo 7967494 – CC BY 4.0 | H1, chuỗi hành vi thật (ở cấp khách sạn) |
| `review_khia_canh_hienbm.csv` | 1.551 | Review nhắc tên 3 nơi, 6 khía cạnh (cleanliness, location, rooms, service, sleep_quality, value) | hienbm/tripadvisor_vietnam – không ghi giấy phép | H2, khía cạnh |
| `vlsp2018_absa.csv` | 10.351 (khách sạn 5.600, nhà hàng 4.751) | Review tiếng Việt, cột `khia_canh` dạng `ASPECT#CAT=tich_cuc;…`, giữ nguyên tập train/dev/test | VLSP 2018 (bản trên HF của visolex) – chỉ dùng cho nghiên cứu | Tinh chỉnh PhoBERT theo miền, hiểu sở thích chi tiết |
| `review_nha_hang.csv` | 31.483 | Review nhà hàng tiếng Việt, `nhan_goc` 0/1/2 (thẻ dữ liệu không ghi ý nghĩa) | pqthinh232/… – không ghi giấy phép | Văn bản ẩm thực cho H2 |
| `khach_san_da_nang_gia.csv` | 511 khách sạn | Tên, hạng sao, phường, quận, điểm, số đánh giá, tiện nghi, **giá gốc và giá khuyến mãi (VNĐ)**, ưu đãi. Giá khuyến mãi trung vị khoảng 691.000 VNĐ | trungtrandinh/hotel_danang_vietnam – không ghi giấy phép, không rõ thời điểm thu thập | Chi phí lưu trú trong lập lịch |
| `bai_bao_du_lich.csv` | 246 bài | Bài du lịch báo Nhân Dân nhắc tên 3 nơi: tiêu đề, tóm tắt, nội dung, URL, ngày, thẻ | jasong03/nhandan_dulich – nội dung báo có bản quyền | Mô tả địa điểm cho H2 (chỉ dùng cho nghiên cứu) |
| `trang_ivivu.csv` | 2.825 trang (lưu trú 2.036, tour 556, khác 233) | Trang tour và khách sạn iVIVU nhắc tên 3 nơi; đã bỏ thanh menu và form đăng nhập; có `gia_tu` khi tìm thấy | MartinDang/travel-dataset-chatbot (trang crawl từ iVIVU) – không ghi giấy phép | Văn bản tour bổ sung cho H2 |
| `geonames_dia_danh.csv` | 1.637 | Địa danh: tên, tên ASCII, tên gọi khác, loại (fclass, fcode), tọa độ | GeoNames – CC BY 4.0 | Từ điển địa danh |
| `ten_khac_dia_diem.csv` | 25 / 90 địa điểm tour | Tên gọi khác của địa điểm tour (`clus`), lấy từ Wikidata và GeoNames trong bán kính 300 m, tên phải trùng từ đặc trưng | Wikidata (CC0), GeoNames (CC BY 4.0) | Che tên đầy đủ hơn khi tạo câu hỏi cho H2 |

## Đã loại, kèm lý do

- **171.688 cặp hỏi – đáp của MartinDang:** sinh tự động. Chỉ giữ 30.363 trang gốc, sau khi lọc theo 3 khu vực còn 2.825 trang.
- **6.815 dòng hỏi – đáp sinh tự động của trungtrandinh:** chỉ giữ 557 hồ sơ đầy đủ, bỏ trùng còn 511.
- **hienbm/tripadvisor_hotel_review_correction:** review được viết lại tự động, không phải lời khách thật.
- **P829692/vietnamese_restaurant:** nhãn theo từng từ, định dạng không rõ.
- **Bach293/dulich_hanoi, ikevinova/vnv-hotel, tsang326/dulichDaLat:** không tải được, và đều thuộc vùng khác.

## Hạn chế cần ghi trong báo cáo

- **`ten_khac_dia_diem.csv` cần rà soát tay trước khi dùng.** Vẫn còn vài cặp ghép nhầm, như "chợ đêm sơn trà" với "Sơn Trà", và tên lỗi kiểu "mqds my swn" lấy từ GeoNames.
- **Dữ liệu chuỗi TripAdvisor là chuỗi khách sạn, không phải chuỗi điểm tham quan.** Mỗi người trung bình chỉ có 2,5 khách sạn.
- **Nhiều bộ Hugging Face không ghi giấy phép.** Chỉ dùng cho nghiên cứu và trích dẫn nguồn.
- **Giá khách sạn Đà Nẵng không rõ thời điểm thu thập.** Nên ghi là "giá tham khảo".

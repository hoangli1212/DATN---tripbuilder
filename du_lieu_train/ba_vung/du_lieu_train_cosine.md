# Dữ liệu train mô hình cosine – Đà Nẵng · Hội An · Huế

File: `du_lieu_train_cosine.jsonl` (và bản `.csv` mở bằng Excel) — **9.992 câu**, mỗi dòng là 1 câu mô tả gắn với
1 địa điểm tham quan hoặc 1 khách sạn. Tạo bởi `huong2_cosine/tong_hop_du_lieu_cosine.py`.

## Các cột

| Cột | Ý nghĩa |
|---|---|
| loai | `dia_diem` (điểm tham quan) hoặc `khach_san` |
| ma | mã địa điểm (`clus` trong ba_vung-dia-diem.csv) hoặc `ks<id>` của khách sạn |
| ten, vung, nhom_dd | tên, vùng (da_nang_hoi_an / hue), loại địa điểm |
| cau_goc | câu gốc lấy từ nguồn (không sửa nội dung) |
| cau_che | câu đã chuẩn hoá chữ thường, **tên địa điểm thay bằng `[địa điểm]`**, bỏ tên tỉnh / thành → dùng để train |
| ngon_ngu | vi / en |
| nguon | nguồn câu (bảng dưới) |
| tai_lieu | tài liệu gốc (bài Wikipedia, trang web, tour, review…) — **tập chia theo cột này** |
| tap | train / val / test (70 / 10 / 20 theo tài liệu gốc → câu cùng một tài liệu không rơi vào 2 tập) |

## Tổng quan

| | Số |
|---|---|
| Tổng số câu | 9.992 |
| train / val / test | 6.150 / 1.276 / 2.566 |
| Câu địa điểm / câu khách sạn | 8.137 / 1.855 |
| Tiếng Việt / tiếng Anh | 8.368 / 1.624 |
| Địa điểm tham quan | 156 (Đà Nẵng – Hội An 88, Huế 68) |
| Địa điểm có ≥ 1 câu / ≥ 5 / ≥ 10 / ≥ 20 câu | 142 / 134 / 121 / 104 |
| Địa điểm có ≥ 1 câu train | 133 |
| Khách sạn | 20 |

## Theo nguồn

| Nguồn | train | val | test | Tổng |
|---|---|---|---|---|
| Wikipedia – bài riêng của địa điểm | 1.645 | 421 | 465 | 2.531 |
| trang web mô tả (du lịch, báo) | 1.157 | 264 | 556 | 1.977 |
| lịch trình tour (11 công ty) | 964 | 108 | 882 | 1.954 |
| review khách sạn TripAdvisor | 1.239 | 253 | 363 | 1.855 |
| Wikipedia / Wikivoyage – bài khác có nhắc tên | 376 | 102 | 76 | 554 |
| trang tour iVIVU | 303 | 56 | 76 | 435 |
| trang lưu trú iVIVU | 240 | 43 | 62 | 345 |
| báo Nhân Dân | 136 | 11 | 43 | 190 |
| Wikivoyage – mô tả listing | 68 | 11 | 20 | 99 |
| review TripAdvisor | 21 | 7 | 22 | 50 |
| review hienbm | 1 | 0 | 1 | 2 |

## Theo loại địa điểm (câu)

| Loại | Số câu |
|---|---|
| Thiên nhiên | 2.143 |
| Khách sạn | 1.855 |
| Đền, chùa & nhà thờ | 1.420 |
| Di tích lịch sử | 1.401 |
| Quảng trường, phố & công trình | 1.265 |
| Bảo tàng & nghệ thuật | 823 |
| Chợ & mua sắm | 489 |
| Vui chơi giải trí | 466 |
| Công viên, hồ & cảnh quan | 130 |

## Địa điểm còn ít câu (< 5) — 22 điểm

Không tìm được câu mô tả thật trong các nguồn đã thu thập; KHÔNG tự viết câu. Danh sách đầy đủ: `so_cau_theo_dia_diem.csv`.

Nhà thờ Tin Lành Hội An (0), Văn chỉ Minh Hương (0), Cây Đa Đại Thụ Cay Da Dai Thu (0), Bảo tàng Phật Giáo (Buddhist Museum) (0), Công Viên Thanh Bình (0), Công Viên Hồ Nghinh (0), Chợ Thanh Bình - Đà Nẵng (0), Chợ hoà Mỹ,quận Liên Chiểu,tp Đà Nẵng (0), Cầu Vĩ Dạ (0), Chợ Thuận Hòa (0), Boi Tran Garden (0), Chợ Phú Bình (0), Khu Tưởng Niệm Chủ Tịch Hồ Chí Minh (0), Không Gian Văn Hóa Vọng Lục Bộ Huế (0), Hải đăng Cửa Đại (1), Trung tâm Nghệ thuật Điềm Phùng Thị (1), Công viên Nguyễn Văn Trỗi (1), Nhà trưng bày nông cụ (1), Cầu Lăng Cô (2), Chợ Tân Hiệp (4), Cầu Chợ Dinh (4), Le Ba Dang Art Museum (4)

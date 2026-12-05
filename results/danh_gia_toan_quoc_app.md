# Đánh giá ở mức cả ứng dụng trên 30 vùng mới (31/10/2026)

Script: `train/danh_gia_app/danh_gia_toan_quoc_app.py`. Kết quả chi tiết từng lịch nằm ở `results/danh_gia_toan_quoc_app_*.csv`.

## Cách đánh giá (không rò rỉ dữ liệu)

- **Dữ liệu:** bộ toàn quốc, đã chia theo nhóm thành A, B, C (một công ty tour hoặc một người chụp ảnh chỉ nằm trong một tập).
- **Chọn tham số trên B:** mọi thứ học từ A, gồm:
  - mô hình hành vi `lgbm_hanh_vi_toan_quoc.txt` (học trên A) và thống kê hành vi tập A;
  - ma trận cùng ngày `s_tqA`;
  - trần km tính từ các ngày tour của A;
  - mức nổi tiếng chỉ đếm hành trình của A.

  Lịch được so với các ngày tour thật thuộc tập B. Hàm `BoLapLichVN.dat_tap_toan_quoc("A")`.
- **Báo cáo một lần trên C:** học từ A+B. Mô hình hành vi vẫn là bản học trên A, dừng sớm theo B. So với ngày tour C.
- **Yêu cầu chạy thử:** mọi vùng có ít nhất 8 ngày tour đánh giá (B: 18 vùng, C: 20 vùng). Mỗi vùng chạy lịch 2 và 3 ngày, với 3 kiểu sở thích (trung tính, văn hóa, thiên nhiên), tháng 6, ngân sách 5 triệu/ngày cho 2 người.
- **Chỉ số:**
  - *Giống tour*: với mỗi ngày trong lịch, lấy Jaccard lớn nhất so với các ngày tour thật cùng vùng, rồi lấy trung bình.
  - *Phủ điểm phải đi*: tỷ lệ của min(8, 2 × số ngày) điểm được đi nhiều nhất (tính trên tập học) có mặt trong lịch.
  - Số điểm mỗi ngày, km đường bộ giữa các điểm, tỷ lệ ngày chỉ có 0–1 điểm (không tính ngày 1).

## Chọn tham số trên B (lưới 3 × 3, 108 lịch mỗi ô)

| w_cung \ w_hv | 0,25 | 0,5 | 0,75 |
|---|---|---|---|
| 0,15 | 0,403 | 0,402 | 0,399 |
| **0,3** | 0,401 | **0,405** | 0,399 |
| 0,45 | 0,396 | 0,387 | 0,391 |

Ô tốt nhất là **w_cung = 0,3, w_hv = 0,5**, trùng với giá trị đang dùng (đã chọn trên tập B của 3 vùng). Các ô chỉ chênh 0,018, nên app không nhạy với hai tham số này.

## Báo cáo một lần trên C (20 vùng, 120 lịch mỗi cấu hình)

| Cấu hình | Giống tour | Phủ điểm phải đi | Điểm/ngày | Km giữa điểm/ngày | Ngày ≤ 1 điểm |
|---|---|---|---|---|---|
| Đầy đủ | 0,435 | 0,888 | 4,68 | 54,2 | 6,7% |
| Bỏ mô hình hành vi (w_hv = 0) | 0,435 | 0,908 | 4,63 | 58,4 | 9,6% |
| Bỏ ma trận cùng ngày (w_cung = 0) | 0,433 | 0,883 | 4,48 | 54,4 | 2,9% |
| Chỉ độ phổ biến + luật | 0,433 | 0,900 | 4,42 | 55,7 | 4,2% |

Chênh lệch ghép cặp so với cấu hình đầy đủ (bootstrap 2.000 lần; dấu * = khoảng tin cậy 95% không chứa 0):

- Bỏ mô hình hành vi: giống tour +0,000 [−0,014; +0,015]; phủ điểm phải đi **+0,019 [+0,003; +0,035]***.
- Bỏ ma trận cùng ngày: giống tour −0,002 [−0,014; +0,010]; phủ điểm phải đi −0,005 [−0,018; +0,008].
- Chỉ phổ biến + luật: giống tour −0,002 [−0,016; +0,011]; phủ điểm phải đi +0,012 [−0,006; +0,030].

## Kết luận (nói đúng như số liệu)

- **Ở mức cả ứng dụng (lịch nhiều ngày), các thành phần học máy không làm lịch giống tour thật hơn so với chỉ dùng độ phổ biến cộng luật.** Kết quả này giống với kết quả ở 3 vùng (`ablation_tap_C.md`). Bỏ mô hình hành vi thậm chí phủ thêm điểm nổi tiếng một chút.
- Học máy chỉ có tác dụng rõ ở hai bài toán hẹp hơn. Ở **gợi ý điểm tiếp theo**, NDCG@10 đạt 0,651 so với 0,442 của cách xếp theo độ phổ biến. Ở **lịch 1 ngày khi đã biết điểm đầu**, Jaccard tăng +0,069, có ý nghĩa thống kê. Cả hai số liệu ở `bang_chung_ai.md`.
- Cách giải thích hợp lý: khi xếp lịch nhiều ngày với tối đa 4 điểm mỗi ngày, các điểm nổi tiếng luôn được chọn trước. Các ràng buộc giờ, km và ngân sách quyết định phần lớn lịch, nên tín hiệu thêm của mô hình bị lấn át. Thước đo "giống tour" cũng có lợi cho điểm nổi tiếng.
- **Hướng có thể cải thiện:** dùng mô hình ở chỗ nó mạnh (gợi ý thay thế, sửa lịch trong phiên, cá nhân hóa) thay vì lấy nó làm điểm thưởng chính khi chọn điểm cho lịch nhiều ngày; hoặc đánh giá bằng người dùng thật, vì thước đo giống tour không đo được mức hợp với từng người.
- **Hạn chế:** chỉ chạy tháng 6; 120 lịch / 20 vùng; vị trí khách sạn của 15 vùng đổi sang khu ở OSM sau khi đã chọn tham số trên B (dữ liệu, không phải tham số).

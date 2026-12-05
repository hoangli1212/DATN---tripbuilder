# Bằng chứng phần AI có tác dụng (tổng hợp cho phần bảo vệ)

Mọi số liệu dưới đây đều theo cùng một quy trình chống rò rỉ dữ liệu: **học trên tập A, chọn tham số trên tập B, báo cáo một lần trên tập C**. Tập được chia theo nhóm (cùng một công ty tour hoặc cùng một người chụp ảnh nằm trọn trong một tập). Số liệu chép từ các file kết quả gốc ghi ở mỗi mục.

## 1. Gợi ý điểm tiếp theo cho du khách mới (cold-start)

File: `results/hanh_vi_toan_quoc.md`. Tập C gồm 2.994 lần dự đoán, trung bình 69 ứng viên mỗi lần, trên 33 vùng.

| Cách | NDCG@10 | Hit@10 | Hit@1 |
|---|---|---|---|
| **LightGBM đầy đủ** | **0,651** | **0,894** | **0,428** |
| Mốc Markov (điểm hay đi tiếp) | 0,582 | 0,812 | 0,376 |
| Mốc phổ biến | 0,442 | 0,724 | 0,202 |
| Mốc nội dung (cosine TF-IDF) | 0,407 | 0,667 | 0,204 |
| Mốc gần nhất | 0,279 | 0,485 | 0,118 |

Kết quả bỏ bớt từng thành phần (ablation) cho thấy thành phần nào cũng đóng góp:

| Biến thể | NDCG@10 | Chênh so với đầy đủ |
|---|---|---|
| Bỏ thích nghi trong phiên | 0,601 | −0,050 |
| Chỉ dùng hành vi tập thể | 0,602 | −0,049 |
| Bỏ đặc trưng nội dung | 0,638 | −0,013 |

Cần nói trung thực: với nguồn ảnh Commons (61 mẫu), LightGBM **không** hơn mốc "gần nhất" (0,393 so với 0,426).

## 2. Lịch một ngày do bộ tối ưu xếp, có và không có mô hình

File: `results/lap_lich_toan_quoc.md`. Tập C gồm 820 ngày đi thật. Bộ tối ưu OR-Tools xếp n−1 điểm còn lại, biết điểm đầu tiên, rồi so với ngày đi thật.

| Điểm thưởng đưa vào bộ tối ưu | Jaccard với ngày thật | Độ phủ |
|---|---|---|
| Phổ biến | 0,256 | 0,344 |
| **LightGBM** | **0,326** (+0,069; khoảng tin cậy 95% [+0,050; +0,089]) | **0,437** (+0,092) |

Kết luận: khi đưa điểm của mô hình học máy vào bộ tối ưu, lịch giống hành trình thật hơn so với chỉ dùng độ phổ biến, và chênh lệch có ý nghĩa thống kê.

## 3. Ở mức cả ứng dụng (3 vùng, 48 chuyến, tập C)

File: `results/ablation_tap_C.md`.

- **Bỏ mô hình hành vi:** Jaccard gần như không đổi (−0,001). Với 156 điểm đã rà tay, độ phổ biến cộng các luật thực tế đã đủ tốt. Khi mở rộng ra toàn quốc, kết quả ở mức cả ứng dụng vẫn như vậy (mục 3b). Mô hình chỉ tạo khác biệt ở bài toán hẹp hơn (mục 1–2).
- **Bỏ ma trận cùng ngày** (học từ tour): Jaccard −0,028, có ý nghĩa thống kê.
- **Bỏ lớp luật thực tế:** tỷ lệ điểm buổi tối xếp đúng giờ giảm từ 0,872 xuống 0,186, và mỗi ngày đi thêm 16,9 km.

## 3b. Ở mức cả ứng dụng trên 30 vùng mới (tập C, 20 vùng, 120 lịch; `danh_gia_toan_quoc_app.md`)

Kết quả giống mục 3. Bỏ mô hình hành vi: giống tour +0,000 [−0,014; +0,015]. Bỏ ma trận cùng ngày: −0,002 [−0,014; +0,010]. **Ở mức lịch nhiều ngày, học máy không tạo khác biệt có ý nghĩa so với độ phổ biến cộng luật.** Tham số chọn trên B (w_cung = 0,3, w_hv = 0,5) trùng với giá trị đang dùng.

**Cách trình bày khi bảo vệ:** đóng góp học máy được chứng minh ở bài toán gợi ý điểm tiếp theo (mục 1) và lịch 1 ngày (mục 2). Ở lịch nhiều ngày, phần quyết định chính là tối ưu ràng buộc cùng dữ liệu (giá, giờ, km, an toàn). Nên nói thẳng như vậy, không nói quá.

**Bổ sung 11/11/2026 (`lap_lich_tuan_tu.md`, chạy lại trên C):** ở mức lịch nhiều ngày, mô hình hành vi **có** đóng góp đo được, nhưng về **độ gọn** chứ không về độ giống tour: [đo cuối 11/11, W_KM 0,003, mục 81: **học máy không giúp** – chỉ phổ biến + luật giống tour hơn +0,020* và gọn hơn 2,4 km/ngày*; bỏ riêng mô hình hành vi +0,4 km (n.s.). Các số dưới đây là lần đo trước] bỏ **riêng** mô hình làm mỗi ngày đi thêm **+1,6 km [+0,1; +3,1]*** (số cuối, sau rà soát dữ liệu và sửa lỗi bộ lập lịch – mục 78; các lần đo trước +4,5 rồi +3,1). Tuy vậy ứng dụng đầy đủ so với *chỉ phổ biến + luật* không gọn hơn (+0,4 [−1,8; +2,5]; theo 32 vùng × 3 yêu cầu −1,8 [−4,9; +1,7]). Chấm điểm động: giống tour +0,005 [−0,002; +0,013], gọn hơn 1,8 km/ngày*, chậm 2,1 lần → tắt. Mọi cấu hình 0,430–0,438: thước đo giống tour bão hòa.

## 4. Vai trò của từng phần trong hệ thống

Hệ thống không dùng mô hình ngôn ngữ lớn (LLM); câu người dùng được hiểu bằng mô hình học máy riêng (`hieu_cau_ml.py`).

| Phần | Làm gì | Bằng chứng |
|---|---|---|
| Học máy (LightGBM, ma trận cùng ngày) | Chọn điểm hợp, đi cùng nhau hợp lý | Mục 1–3 |
| Tối ưu ràng buộc (OR-Tools) | Không vượt ngân sách, đúng giờ mở cửa, kịp di chuyển, an toàn | Ràng buộc cứng; kiểm thử hồi quy 15/15 |

## 4b. So với mô hình tuần tự học sâu (`so_sanh_tuan_tu.md`, cập nhật 11/11/2026)

Cùng mẫu, cùng ứng viên, chọn trên B, báo cáo trên C (3 seed):

| Cách | NDCG@10 | Chênh so với LightGBM |
|---|---|---|
| **LightGBM + 3 đặc trưng SASRec (lai)** | **0,657** | **+0,010 [+0,005; +0,015]*** |
| LightGBM (22 đặc trưng) | 0,651 | – |
| SASRec + nội dung + khoảng cách | 0,579 | −0,063* |
| GRU4Rec + nội dung + khoảng cách | 0,577 | −0,066* |
| SASRec chỉ mã điểm | 0,466 | −0,180* |

Câu trả lời khi bị hỏi "sao không dùng mô hình tuần tự / học sâu": đã thử; với ~9.000 mẫu và 1.301 điểm, SASRec / GRU4Rec chỉ ngang Markov, nhưng điểm của SASRec bổ sung được cho LightGBM → app dùng mô hình lai cho nút "Đổi".

## 5. Còn phải đo

- **Người dùng thật:** công cụ đã sẵn sàng – trang so sánh mù trên web (thí nghiệm 1: đầy đủ / chỉ phổ biến + luật; thí nghiệm 2: có / không có hồ sơ cá nhân) + phiếu SUS; kế hoạch `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`; phân tích `train/danh_gia_app/phan_tich_so_sanh.py` → `results/so_sanh_nguoi_dung.md`.
- Ablation ở mức cả ứng dụng cho 30 vùng mới: **đã làm** (mục 3b).

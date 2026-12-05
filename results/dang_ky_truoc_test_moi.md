# Đăng ký trước: tập test mới (câu người thật, toàn quốc) để đo sạch A so với A-tq

**Viết ngày 16/11/2026, TRƯỚC khi có bất kỳ câu nào của tập này. Không sửa sau khi đã thu dữ liệu.**
Mọi thay đổi (nếu bắt buộc) phải ghi thêm ở cuối file kèm ngày và lý do, không xoá nội dung cũ.

## 1. Mục đích

Các kết quả vòng 2–3 (`cosine_vong2_ktc.md`, `cosine_vong3_tong_hop.md`) là **chưa đo sạch**:
- chúng đo trên tập test đã đóng băng và đã được xem kết quả;
- 15 mô hình được so trên cùng tập đó.

Tập test mới này dùng để kiểm định **một** câu hỏi đã chọn trước, **một lần**:

> Mô hình A-tq (`models/nhung_v3_phobert_A_toan_quoc`) có tốt hơn, hoặc ít nhất không kém, mô hình đang dùng A
> (`models/nhung_phobert_ba_vung_v2`) khi tìm địa điểm theo câu người dùng thật trên toàn quốc hay không?

## 2. Dữ liệu

- **Người viết:** người thật, không phải tác giả mô hình và không phải mô hình ngôn ngữ. Người viết không được xem kết quả của mô hình nào. Thu bằng form `du_lieu_train/test_moi/form_cau_hoi.html`.
- **Mỗi câu gồm:**
  - vùng: 1 trong 33 vùng của `data_vn/toan_quoc/dia_diem.csv`, bỏ vùng "Khác";
  - câu hỏi tự do;
  - 1–5 địa điểm phù hợp, do chính người viết chọn trong danh sách địa điểm của vùng đó.
- **Loại câu (tự động, theo thứ tự):**
  1. câu có dưới 4 từ;
  2. câu chứa nguyên văn tên một địa điểm đã chọn (so sánh không dấu, không phân biệt hoa thường);
  3. câu trùng lặp (cùng vùng, cùng câu sau chuẩn hoá);
  4. câu thứ 31 trở đi của cùng một người.
- **Điều kiện tối thiểu để chạy:** từ 100 câu hợp lệ, từ 5 người viết, phủ từ 10 vùng trở lên. Chưa đủ thì không chạy.

## 3. Mô hình và cách chấm (cố định từ trước)

- **Chỉ so 2 mô hình là A và A-tq.** Không thêm mô hình khác vào phép so chính.
- **Cách chấm điểm:** dùng "nhiều vector (max)", cùng tài liệu địa điểm như `vong3_tong_hop.py`. Ứng viên là mọi địa điểm cùng vùng với câu hỏi.
- **Trộn với TF-IDF:** dùng trọng số đã chọn trên 41 câu dev người thật ở vòng 3, **không chọn lại**:
  - A: a = 0,8
  - A-tq: a = 0,9
- **Thước đo chính:** nDCG@5 (+ TF-IDF).
- **Thước đo phụ:** P@1, MRR, nDCG@5 không TF-IDF.

## 4. Kiểm định và quy tắc kết luận

- Δ = nDCG@5(A-tq) − nDCG@5(A).
- Khoảng tin cậy 95 % bằng bootstrap ghép cặp theo câu, 2.000 lần, seed 0.
- Phân tích độ nhạy: bootstrap theo người viết, cũng 2.000 lần.
- **Kết luận chính:**
  - Cận dưới KTC > 0 → "A-tq tốt hơn A".
  - Cận dưới KTC > −0,03 nhưng không lớn hơn 0 → "A-tq không kém A" (biên không kém 0,03).
  - Cận dưới KTC ≤ −0,03 → "không chứng minh được A-tq không kém A".
- **Báo cáo mọi kết quả, kể cả khi A-tq thua.** Không đổi thước đo, biên hay trọng số sau khi thấy kết quả.

## 5. Chạy một lần

- Script `train/huong2_cosine/danh_gia_test_moi.py` gộp các file đã nộp, áp quy tắc loại câu, rồi kiểm tra điều kiện tối thiểu.
- Khi đủ điều kiện, script ghi mã SHA-256 của tập đã gộp vào `results/test_moi_khoa.json` và chạy đánh giá.
- Nếu file khoá đã tồn tại, script **từ chối chạy lại**.
- Kết quả ghi vào `results/test_moi_ket_qua.md`.
- Câu người dùng là dữ liệu cá nhân ẩn danh. File gộp nằm ở `du_lieu_train/test_moi/`; báo cáo chỉ có số đếm và điểm.

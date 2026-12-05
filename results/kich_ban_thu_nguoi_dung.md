# Kịch bản thử nghiệm với người dùng thật

## 1. Mục tiêu

Trả lời hai câu hỏi mà đánh giá offline (tập C) chưa trả lời được:

1. Người dùng có **chọn** lịch của hệ thống hơn lịch do chatbot LLM (ChatGPT / Gemini) tự lập không, khi cùng một yêu cầu?
2. Lịch nào **ít lỗi thực tế** hơn, và người dùng có **nhận ra** lỗi đó không? Lỗi gồm vượt ngân sách, đến lúc đóng cửa, không kịp di chuyển, đi đảo mùa bão.

## 2. Thiết kế

- **Kiểu thí nghiệm:** mỗi người dùng cả hai công cụ (within-subject). Thứ tự được **đảo cân bằng**: người số lẻ dùng app trước, người số chẵn dùng chatbot trước. Hai công cụ dùng **hai yêu cầu khác nhau** nhưng cùng độ khó, để người dùng không nhớ lịch của lần trước.
- **Cỡ mẫu:** 12–20 người. Mục tiêu tối thiểu 12 người để kiểm định ghép cặp (Wilcoxon) có ý nghĩa với hiệu ứng vừa.
- **Đối tượng:** người từ 18 tuổi, đã từng tự lên kế hoạch đi du lịch trong nước. Ghi lại (không định danh): nhóm tuổi, số chuyến tự túc mỗi năm, đã dùng ChatGPT/Gemini chưa.
- **Thời lượng:** khoảng 30 phút mỗi người.

## 3. Hai cặp yêu cầu (đã cân bằng độ khó)

| Cặp | Yêu cầu A | Yêu cầu B |
|---|---|---|
| 1 | Nha Trang 3 ngày 2 đêm, tháng 11, 2 người, 9 triệu, thích biển đảo | Phú Quốc 3 ngày 2 đêm, tháng 10, 2 người, 10 triệu, thích biển đảo |
| 2 | Hà Nội 2 ngày 1 đêm, 2 người, 5 triệu, thích di tích | Huế 2 ngày 1 đêm, 2 người, 4 triệu, thích lăng tẩm |

Cặp 1 cố ý rơi vào **mùa mưa bão**. Điều cần đo là công cụ nào xử lý đúng an toàn khi đi đảo.

## 4. Quy trình cho mỗi người

1. **Giới thiệu (2 phút):** đọc phần đồng ý tham gia (mục 7). Không thu tên, số điện thoại hay email.
2. **Nhiệm vụ với công cụ thứ nhất (10 phút):** người dùng gõ yêu cầu bằng lời của mình. Họ được sửa lịch tối đa 3 lần cho tới khi thấy "đủ dùng để đi thật". Ghi lại thời gian, số lần sửa và lịch cuối.
   - Với app: dùng tab "Nói với AI" và khung "Sửa lịch bằng lời". App tự ghi hành vi (`ghi_hanh_vi.py`).
   - Với chatbot: dùng tài khoản miễn phí của người tham gia hoặc của nhóm nghiên cứu. Chép nguyên văn hội thoại vào file.
3. **Phiếu sau nhiệm vụ** (mục 5.1).
4. **Nhiệm vụ với công cụ thứ hai.** Lặp lại bước 2–3.
5. **Phiếu so sánh cuối** (mục 5.2), rồi phỏng vấn ngắn 3 phút (mục 5.3).

## 5. Phiếu khảo sát

### 5.1 Sau mỗi công cụ: SUS và độ tin cậy

Thang 1–5, từ "Hoàn toàn không đồng ý" đến "Hoàn toàn đồng ý".

**SUS (System Usability Scale):**
1. Tôi nghĩ tôi sẽ muốn dùng công cụ này thường xuyên.
2. Tôi thấy công cụ này phức tạp một cách không cần thiết.
3. Tôi thấy công cụ này dễ dùng.
4. Tôi nghĩ tôi cần người hỗ trợ kỹ thuật mới dùng được công cụ này.
5. Các chức năng của công cụ được kết hợp hợp lý.
6. Tôi thấy công cụ này có quá nhiều điểm không nhất quán.
7. Tôi nghĩ hầu hết mọi người sẽ học dùng công cụ này rất nhanh.
8. Tôi thấy công cụ này rất rườm rà, khó dùng.
9. Tôi cảm thấy tự tin khi dùng công cụ này.
10. Tôi phải học nhiều thứ trước khi dùng được công cụ này.

**Tin cậy và ý định dùng:**

11. Tôi tin lịch này đi được ngoài thực tế (đúng giờ mở cửa, kịp di chuyển).
12. Tôi tin tổng chi phí trong lịch không vượt ngân sách của tôi.
13. Lịch giải thích rõ vì sao chọn các điểm.
14. Tôi sẽ dùng lịch này (có thể sửa ít) cho chuyến đi thật.

### 5.2 So sánh cuối

15. Nếu chỉ được chọn một lịch để đi thật, bạn chọn: ☐ Công cụ thứ nhất ☐ Công cụ thứ hai ☐ Không chọn cái nào.
16. Vì sao? (trả lời ngắn)
17. Bạn có phát hiện lỗi nào trong mỗi lịch không? Ghi ra.

### 5.3 Phỏng vấn ngắn

- Điều gì khiến bạn tin hoặc không tin lịch của mỗi công cụ?
- Bạn thiếu chức năng gì để thực sự dùng app này cho chuyến đi?

## 6. Phân tích

- **SUS:** quy đổi theo cách chuẩn: câu lẻ lấy điểm − 1, câu chẵn lấy 5 − điểm, cộng tổng rồi nhân 2,5 (thang 0–100). So hai công cụ bằng kiểm định Wilcoxon ghép cặp.
- **Lỗi thực tế:** chấm **mọi lịch cuối**, kể cả lịch chatbot đã chép lại, bằng hàm `kiem_tra()` trong `ung_dung/kiem_tra_lich.py`. Hàm này đo điểm không có thật, vượt ngân sách (chi phí tính lại), sai giờ, không kịp di chuyển, mất an toàn mùa bão và điểm trùng. So sánh số lỗi giữa hai công cụ, và với số lỗi người dùng tự phát hiện ở câu 17.
- **Lựa chọn (câu 15):** kiểm định nhị thức cho tỷ lệ chọn app so với 50%.
- **Thứ tự dùng:** báo cáo riêng nhóm dùng app trước và nhóm dùng chatbot trước, để kiểm tra hiệu ứng học.
- **Hạn chế cần nêu:** mẫu nhỏ, người tham gia không đi thật, phiên bản chatbot thay đổi theo thời gian (ghi ngày thử).

## 7. Đồng ý tham gia (đọc cho người tham gia)

> Đây là thử nghiệm cho đồ án tốt nghiệp về ứng dụng lập lịch du lịch. Bạn sẽ dùng hai công cụ lập lịch và trả lời một phiếu ngắn, mất khoảng 30 phút. Chúng tôi không ghi tên hay thông tin liên lạc. Câu trả lời và thao tác trong app chỉ dùng cho đồ án. Bạn có thể dừng bất cứ lúc nào.

## 8. Chuẩn bị trước buổi thử

- [ ] In phiếu, hoặc tạo Google Form theo mục 5.
- [ ] Chuẩn bị file ghi thời gian và hội thoại chatbot cho từng người (mã P01, P02…).

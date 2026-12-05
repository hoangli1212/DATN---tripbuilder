# Mời tham gia thử ứng dụng lập lịch du lịch

## Tin nhắn mời (gửi qua Zalo / Messenger)

> Chào bạn, mình đang làm đồ án tốt nghiệp về **ứng dụng gợi ý và lập lịch du lịch Việt Nam**. Bạn có thể dành **khoảng 20 phút** thử ứng dụng giúp mình không? Bạn chỉ cần xem vài cặp lịch trình, chọn lịch mình thích hơn và trả lời một phiếu ngắn. Không cần biết gì về công nghệ, và ứng dụng **không hỏi tên, email hay số điện thoại**. Bạn rảnh lúc nào thì báo mình nhé. Cảm ơn bạn nhiều!

## Hướng dẫn cho người tham gia (đưa hoặc đọc cho người tham gia)

1. Mở địa chỉ mình đưa (trên máy tính hoặc điện thoại cùng Wi-Fi).
2. Ở đầu trang, tick ô **“Cho phép ghi ẩn danh để cải thiện gợi ý”**. Nếu không muốn, bạn vẫn dùng được, chỉ là kết quả không được lưu.
3. Chọn tab **⚖️ So sánh hai lịch**.
4. **Phần 1 – “🧭 Hai cách lập lịch” (3 lượt):**
   - Nhập một chuyến đi bạn có thể đi thật: nơi đến, số ngày, số người, ngân sách, sở thích. Lượt 2 và 3 có thể bấm **🎲 Kịch bản ngẫu nhiên**.
   - Bấm **Lập hai lịch để so sánh**, đợi khoảng 10 giây.
   - Xem kỹ cả hai lịch, chấm sao từng lịch, rồi chọn lịch bạn **muốn đi hơn**. Nếu thấy như nhau thì chọn **Như nhau**.
5. **Phần 2 – “✨ Theo gu của bạn” (3 lượt):**
   - Chọn nơi muốn đi, bấm **Tiếp**, đánh dấu 👍 / 👎 ít nhất 3 địa điểm theo đúng cảm nhận của bạn.
   - Lập hai lịch, chấm sao và chọn như phần 1.
6. Bấm **📝 Làm phiếu khảo sát cuối buổi** và trả lời hết. Ở câu cuối, hãy viết 2–3 câu mô tả chuyến đi bạn mong muốn, như đang kể với bạn bè.

Không có câu trả lời đúng hay sai: hãy chọn theo đúng cảm nhận của bạn.

## Thông báo đồng ý (đọc trước khi bắt đầu)

> Đây là thử nghiệm cho đồ án tốt nghiệp. Ứng dụng chỉ ghi lại **thao tác** của bạn (yêu cầu chuyến đi, lịch được chọn, số sao, lý do, câu trả lời khảo sát) kèm một **mã ngẫu nhiên**. Ứng dụng **không** ghi tên, email, số điện thoại hay vị trí. Dữ liệu chỉ dùng cho nghiên cứu, lưu trên máy của người thực hiện, không chia sẻ cho bên thứ ba. Bạn có thể dừng bất cứ lúc nào hoặc không tick ô đồng ý.

## Ghi nhớ cho người thực hiện

- **Trước buổi đầu:** chạy `chay_thu_nghiem.bat`, tự làm thử một lượt trên điện thoại để chắc mạng và tường lửa ổn.
  - Lượt tự làm thử **không** tick đồng ý, để không lẫn vào dữ liệu thật.
  - Nếu lỡ tick, xóa `ung_dung\du_lieu_app\thu_nghiem_nguoi_dung.db` trước khi mời người thật.
- **Đổi thứ tự hai phần:** người số lẻ làm phần 1 trước, người số chẵn làm phần 2 trước.
- **Không nói lịch nào có AI**, kể cả khi được hỏi. Có thể giải thích sau khi kết thúc toàn bộ thử nghiệm.
- **Tối đa 2–3 người cùng lúc**, vì máy lập lịch từng yêu cầu một.
- **Mục tiêu:** 20–30 người. Xem tiến độ tại `http://localhost:8000/api/so_sanh/thong_ke`.
- **Phân tích:** chạy `xem_ket_qua_thu_nghiem.bat`, kết quả nằm ở `results\so_sanh_nguoi_dung.md`. Điền vào mục 4.8 của Chương 4.

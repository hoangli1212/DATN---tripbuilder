# Nhãn câu tìm kiếm của người dùng thật – trạng thái

Cập nhật 14/11/2026. Quy tắc đặt trước 14/11/2026 (docstring `train/huong2_cosine/nhan_cau_nguoi_dung.py`): đánh giá khi ≥ 200 nhãn mạnh từ ≥ 100 phiên; chia dev / test theo phiên; báo cáo test một lần.

- Lượt bấm thẻ vùng sau khi tìm: **0**
- Nhãn mạnh (bấm rồi lập lịch có vùng đó trong 60 phút): **0** từ 0 phiên

**Chưa đủ nhãn – chưa đánh giá** (không chạy lưới để tránh chọn trên dữ liệu quá ít).

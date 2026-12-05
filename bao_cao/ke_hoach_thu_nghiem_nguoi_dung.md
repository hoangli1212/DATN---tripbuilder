# Kế hoạch thử nghiệm với người dùng

Ứng dụng gợi ý và lập lịch trình du lịch Việt Nam – **giao diện web** (ViteJS + FastAPI, `web/`), tab **⚖️ So sánh hai lịch**.

## 1. Mục tiêu
1. **Trả lời câu hỏi chính mà đánh giá offline không trả lời được:** người dùng có thích lịch do các thành phần học máy lập hơn không. Thước đo offline "giống tour" đã bão hòa (mọi cấu hình 0,433–0,453, `results/lap_lich_tuan_tu.md`), nên cần **so sánh mù** với người thật:
   - **Thí nghiệm 1 – Mô hình hành vi:** cùng yêu cầu, lịch của app hiện tại so với lịch "chỉ phổ biến + luật" (bỏ mô hình hành vi và ma trận cùng ngày).
   - **Thí nghiệm 2 – Cá nhân hóa:** người dùng đánh dấu 👍 / 👎 khoảng 10 địa điểm; lịch có hồ sơ cá nhân so với lịch không có hồ sơ.
2. **Đánh giá độ dễ dùng** bằng thang SUS và 4 câu về mức hài lòng, hợp sở thích, hợp ngân sách, khả năng dùng thật.
3. **Thu câu mô tả chuyến đi do người khác viết** để làm bộ thử độc lập cho phần hiểu câu và tìm kiếm theo câu (hiện bộ thử do tác giả viết).

## 2. Người tham gia
- Cần **20–30 người**, từ 18 tuổi trở lên; đa dạng: sinh viên, người đi làm, đi một mình, cặp đôi, gia đình. Không cần biết gì về AI.
- Mỗi người khoảng **20–25 phút**, làm **3 lượt mỗi thí nghiệm**.
- Cỡ mẫu: 25 người × 3 lượt ≈ 75 lượt mỗi thí nghiệm (trừ lượt "như nhau" còn khoảng 60). Lực của kiểm định dấu (α = 0,05, hai phía): 74 % nếu tỷ lệ chọn thật là 68 %, 84 % nếu 70 % (tính bằng phân phối nhị thức).

## 3. Chuẩn bị (máy của người thực hiện)
Dùng một **cơ sở dữ liệu riêng cho thử nghiệm** (biến môi trường `HANH_VI_DB`), để dữ liệu chạy thử trước đó trong `ung_dung\du_lieu_app\hanh_vi.db` không lẫn vào:

```bat
cd D:\DoAnTotNghiep\tripbuilder\web\frontend
npm run build

cd ..\backend
set HANH_VI_DB=D:\DoAnTotNghiep\tripbuilder\ung_dung\du_lieu_app\thu_nghiem_nguoi_dung.db
..\..\..\massive_steps\.venv\Scripts\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
```

- Backend tự bật máy chủ hiểu nghĩa câu PhoBERT nếu có môi trường PyTorch; nạp mô hình mất khoảng 30 giây.
- **Người tham gia dùng máy của bạn:** mở `http://localhost:8000`, chọn tab **⚖️ So sánh hai lịch**.
- **Dùng điện thoại hoặc máy khác cùng Wi-Fi:** mở `http://<địa chỉ IP máy bạn>:8000` (lệnh `ipconfig`, dòng *IPv4 Address*); có thể phải cho phép Python qua Windows Firewall.
- **Trước buổi đầu tiên:** tự làm thử một lượt mỗi thí nghiệm **với `HANH_VI_DB` trỏ tới một tệp khác**, rồi mới chạy lệnh trên.
- Mỗi lượt lập hai lịch mất khoảng 7–12 giây. Các yêu cầu lập lịch được xử lý lần lượt, nên khi nhiều người làm cùng lúc người sau phải chờ: nên tổ chức **tối đa 2–3 người cùng lúc**.
- Xem nhanh số liệu trong buổi: `http://localhost:8000/api/so_sanh/thong_ke` (chỉ số đếm, không có dữ liệu từng người).

## 4. Kịch bản một buổi (khoảng 20–25 phút)

| Bước | Thời gian | Người thực hiện nói hoặc làm | Ứng dụng ghi lại |
|---|---|---|---|
| 0. Giới thiệu và xin đồng ý | 2 phút | Đọc phần "Thông báo đồng ý" (mục 6), mời tick ô **"Cho phép ghi ẩn danh…"** ở đầu trang | bảng `phien` |
| 1. Thí nghiệm 1 (3 lượt) | 8 phút | Chọn **🧭 Hai cách lập lịch**. "Hãy nhập một chuyến đi anh/chị có thể đi thật: nơi, số ngày, số người, ngân sách, sở thích." Lượt 2–3 có thể bấm 🎲 **Kịch bản ngẫu nhiên**. Mỗi lượt: xem hai lịch, chấm sao từng lịch, chọn lịch muốn đi | bảng `so_sanh` (`cau_hinh` = `day_du` / `chi_pho_bien`) |
| 2. Thí nghiệm 2 (3 lượt) | 8 phút | Chọn **✨ Theo gu của bạn**. Chọn nơi muốn đi, bấm **Tiếp**, đánh dấu 👍 / 👎 ít nhất 3 địa điểm theo đúng cảm nhận, rồi lập hai lịch và chọn như trên | bảng `so_sanh` (`ca_nhan` / `khong_ca_nhan`, kèm số điểm 👍 / 👎 nằm trong mỗi lịch) |
| 3. Phiếu khảo sát | 4 phút | Bấm **📝 Làm phiếu khảo sát cuối buổi**: 10 câu SUS, 4 câu về gợi ý, **2–3 câu mô tả chuyến đi mong muốn** | bảng `khao_sat` |
| 4. Phỏng vấn ngắn (tùy chọn) | 2 phút | "Lượt nào anh/chị thấy hai lịch khác nhau rõ nhất? Vì sao chọn lịch đó?" Ghi tay | — |

**Lưu ý khi hướng dẫn:**
- Không nói lịch nào do cách nào lập, kể cả sau buổi (người sau có thể biết qua người trước). Có thể giải thích sau khi kết thúc toàn bộ thử nghiệm.
- Đổi thứ tự hai thí nghiệm giữa các người tham gia (người số lẻ làm thí nghiệm 1 trước, số chẵn làm thí nghiệm 2 trước) để giảm ảnh hưởng của mệt mỏi và học hỏi.
- Không gợi ý nên chọn lịch nào; nếu người tham gia thấy hai lịch như nhau thì chọn "Như nhau" là hợp lệ.

## 5. Sau buổi thử nghiệm
1. **Phân tích hai thí nghiệm so sánh:**
   ```bat
   cd D:\DoAnTotNghiep\tripbuilder
   set HANH_VI_DB=D:\DoAnTotNghiep\tripbuilder\ung_dung\du_lieu_app\thu_nghiem_nguoi_dung.db
   ..\massive_steps\.venv\Scripts\python.exe train\danh_gia_app\phan_tich_so_sanh.py
   ```
   Kết quả ở `results/so_sanh_nguoi_dung.md`: tỷ lệ chọn (KTC Wilson, kiểm định dấu) theo lượt và **theo người**, chênh lệch sao (bootstrap theo người, Wilcoxon), thiên lệch vị trí, theo vùng; riêng thí nghiệm 2 tách hiệu ứng trực tiếp (lịch có thêm điểm vừa 👍) và khái quát.
2. **Điểm SUS và câu mong muốn:** bảng `khao_sat` (`ghi_hanh_vi.diem_sus` tính điểm SUS).
3. **Gán nhãn câu thật cho phần tìm kiếm / hiểu câu:**
   - Hai người gán nhãn **độc lập** vùng và các điểm phù hợp cho từng câu mong muốn; tính độ đồng thuận (Cohen's kappa hoặc tỉ lệ trùng top 3); câu bất đồng thì thảo luận thống nhất.
   - Dùng làm bộ thử **chỉ đo một lần** cho `hieu_cau_ml.py` và tìm kiếm theo câu.

## 6. Thông báo đồng ý (đọc cho người tham gia)
> Đây là thử nghiệm cho đồ án tốt nghiệp. Ứng dụng chỉ ghi lại **thao tác** của anh/chị (yêu cầu chuyến đi, lịch được chọn, số sao, lý do, câu trả lời khảo sát) kèm một **mã ngẫu nhiên**. Ứng dụng **không** ghi tên, email, số điện thoại hay vị trí. Dữ liệu chỉ dùng cho nghiên cứu, lưu trên máy của người thực hiện, không chia sẻ cho bên thứ ba. Anh/chị có thể dừng bất cứ lúc nào, hoặc không tick ô đồng ý; ứng dụng vẫn dùng bình thường nhưng không ghi gì.

Cách làm này phù hợp tinh thần Nghị định 13/2023/NĐ-CP về bảo vệ dữ liệu cá nhân: có sự đồng ý, thu tối thiểu, ẩn danh, đúng mục đích.

## 7. Phiếu khảo sát
Đã có sẵn trong ứng dụng. Bản giấy dưới đây dùng dự phòng.

**Phần 1: SUS.** Chấm mỗi câu từ 1 (rất không đồng ý) đến 5 (rất đồng ý).
1. Tôi nghĩ tôi sẽ muốn dùng ứng dụng này thường xuyên.
2. Tôi thấy ứng dụng phức tạp không cần thiết.
3. Tôi thấy ứng dụng dễ sử dụng.
4. Tôi nghĩ tôi cần người hỗ trợ kỹ thuật mới dùng được ứng dụng này.
5. Tôi thấy các chức năng của ứng dụng được kết hợp tốt với nhau.
6. Tôi thấy ứng dụng có quá nhiều điểm không nhất quán.
7. Tôi nghĩ hầu hết mọi người sẽ học cách dùng ứng dụng này rất nhanh.
8. Tôi thấy ứng dụng rất rườm rà, khó dùng.
9. Tôi cảm thấy rất tự tin khi dùng ứng dụng.
10. Tôi cần học nhiều thứ trước khi có thể dùng ứng dụng này.

**Cách tính điểm SUS (0–100):**
- Với câu lẻ (1, 3, 5, 7, 9), lấy điểm trừ 1. Với câu chẵn, lấy 5 trừ điểm.
- Cộng tất cả lại rồi nhân 2,5.
- Diễn giải: khoảng 68 là mức trung bình; trên 80 là tốt.

**Phần 2.** Chấm từ 1 (rất kém) đến 5 (rất tốt):
- Mức hài lòng chung với lịch trình.
- Mức hợp sở thích của các điểm gợi ý.
- Mức hợp ngân sách đã nhập.
- Khả năng dùng ứng dụng cho chuyến đi thật.

**Phần 3.**
- Viết 2–3 câu mô tả chuyến đi mong muốn, mỗi câu một dòng.
- Góp ý thêm.

## 8. Chỉ số báo cáo trong đồ án

| Chỉ số | Cách tính | Nguồn |
|---|---|---|
| Số người tham gia, số lượt mỗi thí nghiệm | đếm | `results/so_sanh_nguoi_dung.md` |
| **Thí nghiệm 1:** tỷ lệ chọn lịch của app hiện tại so với "chỉ phổ biến + luật" | tỷ lệ trong các lượt có chọn, KTC Wilson, kiểm định dấu; **theo người** | như trên |
| Thí nghiệm 1: chênh số sao | trung bình ghép cặp, KTC bootstrap theo người, Wilcoxon | như trên |
| **Thí nghiệm 2:** tỷ lệ chọn lịch có hồ sơ cá nhân | như thí nghiệm 1; tách hiệu ứng trực tiếp / khái quát | như trên |
| Điểm SUS | trung bình ± độ lệch chuẩn | bảng `khao_sat` |
| Hài lòng, hợp sở thích, hợp ngân sách, sẽ dùng | trung bình trên thang 1–5 | bảng `khao_sat` |
| Hiểu câu / tìm kiếm trên câu thật | đúng hoàn toàn (hiểu câu); nDCG@5, P@1 (tìm kiếm) | đánh giá lại sau khi gán nhãn |

**Hạn chế cần ghi trong báo cáo:**
- Số người tham gia nhỏ, chọn theo kiểu thuận tiện (người quen), nên có thể thiên lệch.
- Người tham gia biết mình đang được quan sát; chọn lịch "muốn đi" chưa chắc là lịch họ sẽ đi thật.
- Hai cấu hình ở thí nghiệm 1 chỉ khác nhau khoảng 20 % số điểm (Jaccard trung bình khoảng 0,8), nên nhiều lượt khó phân biệt; kết quả "không khác biệt" cũng cần được báo cáo.
- Thí nghiệm 2 đo hồ sơ dựng từ khoảng 10 lần đánh dấu trong vài phút, chưa phải hồ sơ tích lũy qua nhiều lần dùng.

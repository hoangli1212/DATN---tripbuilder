# Đánh giá học thuật hệ thống lập lịch trình du lịch (Đà Nẵng – Hội An – Huế)

Cập nhật 23/10/2026. Mọi số liệu dưới đây có thể chạy lại bằng các script được nêu tên trong từng mục.

## 1. Phát biểu lại đóng góp cho đúng với dữ liệu

| Trước đây (dễ bị bắt bẻ) | Nên phát biểu |
|---|---|
| "Cá nhân hóa dựa trên **hành vi người dùng**" | Gợi ý dựa trên **hành vi tập thể** (614 ngày tour của 96 tour + 451 ngày đi thật của du khách YFCC 2004–2014) kết hợp **sở thích khai báo** và **độ khớp câu nhập** (cosine PhoBERT + reranker). App có ghi hành vi (có đồng ý) để học cá nhân hóa về sau, nhưng **chưa có dữ liệu người dùng thật**. |
| "Hệ thống AI lập lịch" | Hệ thống gồm 3 phần: **(1) thành phần học từ dữ liệu**, **(2) bộ tối ưu ràng buộc** (OR-Tools, orienteering có cửa sổ thời gian), **(3) lớp ràng buộc tri thức miền** (giờ mở cửa, sự kiện, mùa, đi lại). Mỗi phần được đánh giá và có ablation riêng (mục 4). |

Thành phần học từ dữ liệu: ma trận độ hợp nhau trong ngày (NPMI có co rút), trần km/ngày, mô hình hành vi LightGBM LambdaMART (điểm kế tiếp), nhúng câu PhoBERT tinh chỉnh + reranker, mô hình hiểu câu (Logistic Regression trên câu sinh). Danh sách đầy đủ: `results/bang_tham_so.md`.

## 2. Quy trình đánh giá (không rò rỉ)

- **Chia 3 phần theo nhóm tour** (mọi ngày của 1 tour vào cùng 1 phần), **cân theo số ngày** 60/20/20, seed 42 (`train/huong1_hanh_vi/hoc_cung_ngay.py`): A = 57 tour / 368 ngày, B = 20 tour / 123 ngày, C = 19 tour / 123 ngày.
  - Một nhóm tour chiếm 184/614 ngày, nên cách chia cũ theo số tour đã làm tập B chiếm 49% số ngày. Đã sửa.
- **Mọi thứ học từ dữ liệu đều học lại theo phần:** ma trận cùng ngày, trần km, mô hình hành vi (`train_hanh_vi_tap_A.py --tap A|AB`), độ nổi tiếng, danh sách "điểm phải đi".
  - Chọn tham số: học trên A, đo trên B.
  - **Báo cáo: học trên A+B, đo một lần trên C.**
- **Bộ đo** (`train/danh_gia_app/danh_gia_thuc_te.py`): 48 yêu cầu = 8 tuyến/độ dài (Đà Nẵng – Hội An 2/3/4 ngày, Huế 1/2/3 ngày, tuyến 2 vùng 4/5 ngày) × 3 kiểu sở thích × 2 tháng (6 và 10, mùa mưa). Các chỉ số:
  - giống tour (Jaccard lớn nhất với ngày tour thật của phần đánh giá);
  - phủ "điểm phải đi" (top 8 điểm của phần học);
  - điểm buổi tối đúng giờ;
  - số điểm/ngày, km giữa các điểm, tỷ lệ ngày ≤ 1 điểm, chi/ngân sách.
- **Thống kê** (`train/danh_gia_app/thong_ke_danh_gia.py`): khoảng tin cậy 95% bootstrap theo yêu cầu (2.000 lần); **chênh lệch ghép cặp** (cùng yêu cầu, khác cấu hình), có dấu * khi khoảng tin cậy không chứa 0.

## 3. Chọn tham số trên tập B (`results/` + scratch, 6 cấu hình × 48 yêu cầu)

| W_cùng_ngày / W_vượt_km | Giống tour | Phủ phải đi | Km giữa điểm |
|---|---|---|---|
| **0,3 / 0,01 (chọn)** | **0,543** [0,502; 0,587] | 0,845 | 25,8 |
| 0,45 / 0,005 | 0,524 | 0,836 | 26,8 |
| 0,6 / 0,005 | 0,515 | 0,822 | 27,7 |

- 0,3 tốt hơn 0,45 **có ý nghĩa thống kê**: +0,019 [+0,009; +0,030].
- Giá trị 0,45 chọn trước đây được làm trên tập B cũ (bị rò rỉ, lệch số ngày), nay bỏ.

## 4. Ablation trên tập C – báo cáo một lần (`results/ablation_tap_C.md`)

| Cấu hình (n = 48) | Giống tour | Phủ phải đi | Tối đúng giờ | Điểm/ngày | Km giữa điểm |
|---|---|---|---|---|---|
| **Đầy đủ** | **0,428** [0,393; 0,466] | 0,858 | 0,872 | 3,88 | 25,6 |
| Bỏ mô hình hành vi | −0,001 | −0,010 | +0,024* | −0,03* | +1,0 |
| Bỏ ma trận cùng ngày | **−0,028\*** | −0,005 | −0,006 | +0,03 | −0,1 |
| Bỏ trần km | −0,001 | −0,005 | 0 | +0,04* | **+7,6\*** |
| Bỏ lọc điểm yếu | **−0,016\*** | 0 | 0 | +0,09* | +0,5 |
| Chỉ độ phổ biến + luật | −0,014 | −0,015 | +0,018 | 0 | **+9,5\*** |
| Bỏ lớp luật thực tế (chế độ cũ) | −0,026 | **−0,073\*** | **−0,683\*** | +2,12* | **+16,9\*** |

**Kết luận:**
- **Ma trận độ hợp nhau trong ngày** (học từ dữ liệu) là thành phần học máy có đóng góp **đo được** vào việc lịch giống tour thật.
- **Lớp ràng buộc tri thức miền** quyết định tính thực tế: thiếu nó, chỉ 19% điểm buổi tối được xếp đúng giờ, phủ điểm phải đi giảm 7 điểm phần trăm, đi thêm 17 km/ngày.
- **Trần km** giảm 7,6 km/ngày mà không làm giảm các chỉ số khác.
- **Mô hình hành vi không có đóng góp đo được ở cấp lịch cả ngày.**
  - Nó được huấn luyện cho bài toán **điểm kế tiếp** và tốt ở bài toán đó (NDCG@10 0,598 so với Markov 0,513; mục 18 của ghi chú).
  - Nhưng khi chọn cả ngày, độ nổi tiếng và các ràng buộc lấn át.
  - Đã chuyển mô hình sang **đúng vai trò của nó trong app**: gợi ý điểm thay thế khi người dùng bấm "Đổi" (`BoLapLichVN.goi_y_thay_the`), biết các điểm đã đi trước đó trong ngày.
- Giống tour trên C (0,428) thấp hơn trên B (0,543): tour của C khác phân phối (mỗi công ty một kiểu). Không nên so số giữa các tập.

## 5. Lập lịch cả chuyến một lần so với tham lam từng ngày (`train/danh_gia_app/lap_ca_chuyen.py`, `so_sanh_ca_chuyen.py`, `results/so_sanh_ca_chuyen.md`)

- **Cách thử:** mô hình team orienteering, mỗi ngày là một xe, trục thời gian chung, ngân sách tổng cả chuyến, nghỉ ăn mỗi ngày. So trên 36 yêu cầu 1 vùng ở tập C, cùng điều kiện (1 khách sạn, taxi).

| | Tham lam từng ngày | Cả chuyến (khởi tạo rỗng) | Cả chuyến (khởi tạo từ tham lam) |
|---|---|---|---|
| Lịch rỗng (bộ giải thất bại) | 0/36 | 9/36 | 7/36 |
| Giống tour, 24 yêu cầu cả 3 cách đều ra lịch | 0,465 | 0,459 | 0,455 |
| Phủ phải đi (24 yêu cầu) | 0,877 | 0,887 | 0,880 |
| Km giữa điểm (24 yêu cầu) | 32,9 | **28,5** | 29,6 |
| Thời gian (giây) | 8,0 | 6,2 | 14,2 |

- **Kết luận:**
  - Khi tìm được lời giải, lập lịch cả chuyến ngang bằng tham lam và đi ít km hơn. Nhưng nó **thiếu tin cậy**: 20–25% số yêu cầu ra lịch rỗng trong giới hạn thời gian.
  - Chiến lược khởi tạo PATH_CHEAPEST_ARC còn tệ hơn; PARALLEL_CHEAPEST_INSERTION ổn định hơn.
  - Vì vậy giữ cách chia theo ngày trong app. Lập lịch cả chuyến (ví dụ tìm kiếm lân cận lớn) để ở hướng phát triển.

## 6. Độ nhạy các tham số tự đặt (tập B, `results/do_nhay_tap_B.md`)

| Tham số (giá trị dùng) | Thử | Ảnh hưởng tới giống tour |
|---|---|---|
| `PHAT_DIEM_THEM` (0,5) | 0,25 / 1,0 | **−0,066\*** (thêm 0,6 điểm/ngày) / +0,007 |
| `MU_THOI_LUONG` (0,5) | 0,25 / 0,75 | **−0,040\*** / +0,006 |
| `HE_SO_KHAC_KHU` (0,2) | 0,1 / 0,4 | ≈ 0 |
| `HE_SO_TRAN_NGAY` (2,0) | 1,5 / 3,0 | ≈ 0 (ngân sách thử 4 triệu/ngày nên trần ít khi chạm) |
| `HE_SO_DIEM_PHU` (0,35) | 0,15 / 0,6 | ≈ 0 |

- Hai tham số nhạy (`PHAT_DIEM_THEM`, `MU_THOI_LUONG`) nên được nêu trong báo cáo.
- Giá trị đang dùng nằm ở vùng tốt; tăng thêm không cải thiện có ý nghĩa.
- 25 tham số tự đặt còn lại mới thử 5; bảng đầy đủ ở `results/bang_tham_so.md`.

## 7. Hiểu câu (`ung_dung/hieu_cau_ml.py`)

- **Đã sửa:**
  - Ngân sách "mỗi người / tổng" dùng bộ phân loại theo cửa sổ quanh số tiền.
  - Tách cụm sở thích; thêm thẻ biển / núi.
  - Bỏ các cụm thuộc phương tiện, sự kiện và tên điểm.
- **Kết quả trên 2 bộ câu cũ** (47 + 24 câu): đúng hoàn toàn 81% → 85% và 75% → 79%.
- **Đe dọa tính hợp lệ:**
  - Hai bộ này **đã được dùng nhiều lần khi sửa**.
  - Bộ câu công bằng duy nhất là 30 câu (`cau_thu_moi.json`); lần đo gần nhất trên bộ này, học máy chỉ đúng hoàn toàn 53%.
  - Cần một bộ câu **mới, do người khác viết**, chỉ dùng để đo một lần.
  - Phần đọc tên điểm và phương tiện (`doc_cau_them.py`) là từ điển và mẫu cụm từ, không phải học máy.

## 8. Đe dọa tính hợp lệ (nên có trong báo cáo)

1. **Thước đo đại diện:** "giống tour công ty" không phải "tốt cho người dùng". Cần thử nghiệm người dùng (A/B, SUS) theo `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`.
2. **Dữ liệu:**
   - Khoảng 100/156 điểm có giá, giờ mở cửa và thời lượng ước lượng theo loại (29 điểm đã đối chiếu web).
   - YFCC cũ (2004–2014).
   - Giá khách sạn chỉ có ở Đà Nẵng.
3. **Câu thử cosine** (80 câu) và **câu thử hiểu câu** do tác giả viết, một người gán nhãn.
4. **Bộ giải OR-Tools dừng theo thời gian**: kết quả ổn định khi chạy một mình; khi chạy song song nhiều tiến trình có thể lệch nhẹ.
5. **Mô hình hành vi** được huấn luyện trên điểm kế tiếp của tour (gần như sao chép lịch công ty), chưa có hành vi người dùng app.

## 9. Kiểm thử và tái lập

- `ung_dung/kiem_thu_hoi_quy.py`: 12 phép thử cho các lỗi đã gặp (mất phố cổ, chồng giờ, vượt ngân sách, điểm con của điểm bị tránh, trẻ nhỏ, biển và nắng trưa, mùa bão, cầu Rồng cuối tuần, ngày đến, ngân sách trong câu, đọc tên điểm). Thêm phép thử cá nhân hóa. **12/12 đạt** lúc viết (23/10); bộ hiện tại có **15 phép thử, 15/15 đạt** (11/11/2026).
- `train/danh_gia_app/bang_tham_so.py` → `results/bang_tham_so.md`: 59 tham số, gồm 25 tự đặt, 6 chọn trên B, 8 có nguồn, 10 quy ước, 1 chọn trên validation, 9 danh sách hiển thị.
- Chạy lại toàn bộ đánh giá:
  - `hoc_cung_ngay.py`
  - `train_hanh_vi_tap_A.py --tap A` và `--tap AB`
  - `danh_gia_thuc_te.py --tap B|C --thang 6,10 [--w --w_hv --w_vuot --nguong --dat ...]`
  - `thong_ke_danh_gia.py`
  - `so_sanh_ca_chuyen.py`

## 10. Gợi ý theo hành vi người dùng trong app (`ung_dung/ca_nhan_hoa.py`, `results/mo_phong_ca_nhan_hoa.md`)

- **Hồ sơ cá nhân học ngay trong phiên** từ các thao tác Thích / Không thích / Đổi / Thêm / Chốt / chấm sao:
  - Vector Rocchio trên nhúng PhoBERT của điểm (trừ trung bình theo vùng), kết hợp hậu nghiệm Beta theo nhóm điểm.
  - Ra hệ số thưởng nhân vào bài toán orienteering.
  - Có giải thích ("giống X bạn đã thích").
- **Phần cộng đồng** (đồng xuất hiện trong phiên) chỉ trộn vào ma trận cùng ngày khi có ≥ 20 phiên.
- **Đánh giá bằng người dùng mô phỏng:**
  - Khẩu vị ẩn **không** dựng trên không gian nhúng, tránh đánh giá vòng tròn.
  - Tham số chọn trên DEV, báo cáo trên 40 người TEST.

| So với "chỉ tránh điểm bị chê" | Chênh lệch ghép cặp |
|---|---|
| Mức hợp gu TB | +0,053* |
| Tỷ lệ điểm hợp gu | +0,107* |
| Hợp gu – điểm mới | +0,055 (chưa có ý nghĩa) |

- Kết hợp nhúng + nhóm tốt hơn từng thành phần riêng.
- **Hạn chế:** chỉ là mô phỏng. Cần thử với người dùng thật theo `bao_cao/ke_hoach_thu_nghiem_nguoi_dung.md`: nhóm có / không có hồ sơ, đo tỷ lệ Thích và Chốt.
- **Khung gợi ý riêng** (`goi_y_rieng`):
  - Cách xếp: điểm thưởng của bộ lập lịch × hệ số cá nhân, cùng bộ lọc khả thi; lý do so với điểm cùng nhóm, ngưỡng lấy từ dữ liệu.
  - Trên 40 người TEST (`results/danh_gia_goi_y_rieng.md`), so với xếp chỉ theo hệ số:
    - tỷ lệ hợp gu 0,61 so với 0,48;
    - tỷ lệ trái gu 0,14 so với 0,22;
    - đánh đổi: trung bình 1,9 gợi ý so với 5.
- **Thao tác Thêm / Bỏ / Đổi** dùng thay đổi tối thiểu: giữ các điểm khác, chỉ thay 1 điểm.


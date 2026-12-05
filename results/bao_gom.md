# Mô hình “bao gồm” cho lịch nhiều ngày (hướng a)

Tạo bởi `train/huong1_hanh_vi/mo_hinh_bao_gom.py` (quy tắc đặt trước trong docstring). Mỗi nhóm = 1 ngày tour thật; xếp hạng mọi điểm của vùng; nhãn = điểm có trong ngày.

Ngày tour A 2593, B 670.

## Lưới trên B (NDCG@10 xếp hạng điểm của ngày tour B)

| num_leaves | min_child_samples | số cây | NDCG@10 B |
|---|---|---|---|
| 7 | 20 | 51 | 0.6620 |
| 7 | 50 | 14 | 0.6663 |
| 15 | 20 | 7 | 0.6595 |
| 15 | 50 | 3 | 0.6629 |

Mốc trên B: mức nổi tiếng hiện tại (nt) 0.6227 · chỉ số ngày tour (lt) 0.6573 · chỉ số người chụp ảnh (la) 0.4418.

**Chọn:** num_leaves 7, min_child_samples 50, 14 cây (NDCG@10 B 0.6663).

Độ quan trọng (gain, bản AB): lt_ph 40851, lt 13371, nt 9579, la_ph 212, la 130, gia 108, n_vung 49, nhom 46, the 0, phut 0, km_tam 0, ngay_vung 0

## Mức lịch nhiều ngày – tập B (chọn, 108 lịch mỗi cấu hình; chia_lai, SO_LOI_GIAI = 150, MO_RONG = 0)

| Cấu hình | Giống tour | Phủ phải đi | Điểm/ngày | Km giữa điểm/ngày | Ngày ≤ 1 điểm |
|---|---|---|---|---|---|
| day_du (hiện tại) | 0,415 | 0,887 | 4,89 | 49,6 | 1,4 % |
| chi_pho_bien (hướng b) | 0,435 | 0,877 | 4,54 | 45,6 | 0,9 % |
| bao_gom_05 (w_hv 0,5, w_cung 0,3) | 0,441 | 0,907 | 4,73 | 51,6 | 0,0 % |
| **bao_gom_10 (w_hv 1, w_cung 0)** | **0,466** | **0,909** | 4,24 | **45,1** | 0,5 % |

Cả 4 hợp lệ (phủ ≥ day_du − 0,02; ngày ≤ 1 điểm ≤ day_du + 0,02). Theo quy tắc: **chọn bao_gom_10** → mặc định cho lịch ≥ 2 ngày
của ứng dụng (`web/backend/dich_vu.py`: `NHIEU_NGAY`, `models/bao_gom_app.json` học trên mọi ngày tour, cùng tham số).

## Tập C – báo cáo một lần (120 lịch mỗi cấu hình)

| Cấu hình | Giống tour | Phủ phải đi | Điểm/ngày | Km giữa điểm/ngày | Ngày ≤ 1 điểm |
|---|---|---|---|---|---|
| day_du (hiện tại) | 0,443 | 0,887 | 4,77 | 48,7 | 2,1 % |
| chi_pho_bien (hướng b) | 0,463 | 0,883 | 4,48 | 45,2 | 0,8 % |
| bao_gom_05 | 0,460 | 0,912 | 4,61 | 50,2 | 3,8 % |
| **bao_gom_10 (đã chọn)** | **0,496** | **0,926** | 4,13 | **44,9** | 1,2 % |

Chênh lệch ghép cặp (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):

| So sánh | Giống tour | Phủ phải đi | Điểm/ngày | Km giữa điểm/ngày |
|---|---|---|---|---|
| bao_gom_10 − day_du | +0,053 [+0,033; +0,074]* | +0,039 [+0,023; +0,057]* | −0,64 [−0,74; −0,54]* | −3,8 [−7,1; −0,5]* |
| bao_gom_10 − chi_pho_bien | +0,033 [+0,016; +0,051]* | +0,043 [+0,025; +0,062]* | −0,34 [−0,43; −0,26]* | −0,3 [−3,7; +2,8] |
| bao_gom_05 − day_du | +0,017 [+0,002; +0,031]* | +0,025 [+0,010; +0,040]* | −0,16 [−0,22; −0,10]* | +1,5 [−1,1; +4,1] |
| chi_pho_bien − day_du | +0,020 [+0,003; +0,037]* | −0,004 [−0,022; +0,012] | −0,30 [−0,37; −0,22]* | −3,5 [−5,9; −1,2]* |

**Đọc kết quả.** Mô hình học trực tiếp “điểm có trong ngày tour của vùng” làm lịch nhiều ngày **giống tour hơn và phủ các
điểm phải đi tốt hơn** cả cách hiện tại lẫn “chỉ phổ biến + luật”, quãng đường ngang “chỉ phổ biến”. Lần đầu tiên học máy
có lợi ở mức lịch nhiều ngày; nguyên nhân trước đó là **mục tiêu học lệch** (mô hình cũ học “điểm ghé NGAY SAU”).
**Lưu ý trung thực:** (1) lịch chọn có **ít điểm hơn** (4,13 so với 4,48 điểm/ngày*) – Jaccard có lợi khi số điểm gần cỡ
ngày tour, nên một phần mức tăng “giống tour” có thể đến từ đây; “phủ phải đi” cũng tăng (+0,043*) dù ít điểm hơn nên không
chỉ do cỡ tập. (2) Mô hình gần như chỉ dùng số ngày tour (độ quan trọng lt_ph, lt, nt) – thực chất là **độ phổ biến theo
tour được học lại cho đúng mục tiêu**, khác công thức hiện tại max(tour, ảnh) mà nguồn ảnh kéo xuống (NDCG@10 B: nt 0,623 <
lt 0,657 < mô hình 0,666). (3) day_du / chi_pho_bien trên C đã được xem ở các lần đo trước (số trùng khớp → bộ đo tất
định); bao_gom_* là mới. (4) Thước đo vẫn là “giống tour”, chưa phải “tốt cho người dùng”.

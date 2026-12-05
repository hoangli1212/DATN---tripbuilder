# Thí nghiệm bán thực (semi-synthetic): mô hình phản hồi trong app

> **Không phải dữ liệu người dùng thật.** Đây là nhật ký app sinh tự động, dùng để đánh giá mô hình phản hồi
> trước khi có người dùng thật. Không dùng để thay khảo sát / buổi thử người dùng. Mô hình học từ dữ liệu này
> **không** được bật trong app (`dung_trong_app = false`).

## Cách sinh dữ liệu (`train/huong1_hanh_vi/mo_phong_ban_thuc.py`)

| Thành phần | Lấy từ đâu |
|---|---|
| Sở thích người dùng | **Người thật**: 775 cặp (người, vùng) trong `hanh_trinh.csv` toàn quốc, tập B/C, đã ghé ≥ 3 điểm có trong app (600 hành trình tour, 150 người chụp ảnh YFCC, 25 Commons). Điểm liên quan R = 1 nếu người đó đã ghé thật. Độ phổ biến trong app chỉ đếm từ tập A nên không rò rỉ. |
| Cách xem / bấm (mặc định `pbm`) | Mô hình thiên lệch vị trí của [Joachims, Swaminathan, Schnabel (WSDM 2017)](https://ar5iv.labs.arxiv.org/html/1608.04468): xem vị trí r với xác suất (1/r)^η, η = 1; đã xem thì bấm với ε+ = 1 nếu R = 1, ε− = 0,1 nếu R = 0. |
| Biến thể cách bấm | Mô hình thác *perfect / navigational / informational*, Bảng 2 của [Oosterhuis & de Rijke (CIKM 2018)](https://ar5iv.labs.arxiv.org/html/1809.08415) (R = 0 → mức 0, R = 1 → mức 4 của bảng). |
| "Bấm" | Trên lịch trình = **Thích**; trên khung gợi ý riêng = **Thêm**. |
| **Giả định không có nguồn** | Xác suất bấm *Không thích* một điểm đã xem mà không hợp (p_che = 0,2; 30 % trong đó là *Đổi*); tỉ lệ chốt 0,75; lịch ban đầu = 8 điểm rút theo độ phổ biến; tối đa 3 vòng sửa; không sinh chấm sao. Chạy độ nhạy cho p_che và η. |

Dữ liệu: `du_lieu_train/toan_quoc/ban_thuc/*.db` (cùng lược đồ `hanh_vi.db`), kèm `*_cau_hinh.json` (tham số) và
`*_so_thich.json` (điểm người thật đã ghé theo từng phiên). Cấu hình chính: `pbm.db` – 775 phiên, 11.510 lượt hiện
lịch, 6.441 lượt hiện gợi ý riêng, 1.787 Thích, 848 Thêm, 311 Không thích, 108 Đổi, 571 phiên chốt lịch (4.524 lượt điểm).

## Hai cách chấm trên tập C (chia theo phiên, chọn siêu tham số trên B)

1. **Theo click** (như sẽ làm với dữ liệu thật): nhãn 3/2/1/0 từ phản hồi; NDCG@5.
2. **Theo sở thích thật** (chỉ làm được với dữ liệu bán thực): nhãn = điểm người thật đã ghé; vị trí cố định = 1
   như lúc app dùng mô hình, nên mô hình không ăn điểm nhờ học thiên lệch vị trí.

## Kết quả

Chênh NDCG@5 của LightGBM so với mốc, bootstrap ghép cặp 2.000 lần, KTC 95 %, \* = có ý nghĩa.

| Cấu hình | Click: LGB − công thức | Sở thích thật: LGB | công thức hiện tại | phổ biến | LGB − công thức | LGB − phổ biến |
|---|---|---|---|---|---|---|
| **pbm, η=1, p_che=0,2 (chính)** | +0,021 [+0,010; +0,032]\* | **0,858** | 0,759 | 0,791 | +0,099\* | +0,067\* |
| navigational | +0,033 [+0,024; +0,044]\* | 0,861 | 0,720 | 0,795 | +0,141\* | +0,066\* |
| informational | +0,024 [+0,017; +0,032]\* | 0,821 | 0,681 | 0,797 | +0,139\* | +0,023\* |
| perfect | +0,071 [+0,056; +0,086]\* | 0,903 | 0,805 | 0,788 | +0,097\* | +0,114\* |
| pbm η=0,5 | +0,023 [+0,010; +0,036]\* | 0,843 | 0,733 | 0,782 | +0,110\* | +0,061\* |
| pbm η=2 | +0,015 [+0,001; +0,031]\* | 0,806 | 0,732 | 0,808 | +0,074\* | −0,002 [−0,027; +0,025] |
| p_che = 0 | +0,012 [+0,004; +0,021]\* | 0,843 | 0,785 | 0,795 | +0,057\* | +0,048\* |
| p_che = 0,5 | +0,021 [+0,011; +0,033]\* | 0,798 | 0,706 | 0,807 | +0,092\* | −0,009 [−0,030; +0,011] |
| seed 1 | +0,011 [+0,002; +0,020]\* | 0,818 | 0,779 | 0,785 | +0,039\* | +0,033\* |
| seed 2 | +0,005 [−0,005; +0,016] | 0,833 | 0,759 | 0,817 | +0,073\* | +0,016 [−0,008; +0,038] |

Chi tiết cấu hình chính (lưới B, theo loại hiển thị, độ quan trọng đặc trưng): `phan_hoi_ban_thuc_chi_tiet.md`.

## Đọc kết quả

- **Mô hình phản hồi hơn công thức cá nhân hóa hiện tại ở cả 10 cấu hình** khi chấm theo sở thích thật
  (+0,04 đến +0,14, đều có ý nghĩa); theo click thì hơn ở 9/10.
- **Phát hiện quan trọng:** chấm theo sở thích thật, **công thức hiện tại (Rocchio + Beta) thường kém hơn chỉ xếp theo
  phổ biến** (9/10 cấu hình). Công thức đẩy mạnh điểm *giống* điểm đã thích trong không gian nhúng, bỏ qua độ phổ biến,
  trong khi người thật (nhất là hành trình tour) chủ yếu đi điểm nổi tiếng. LightGBM học được cách kết hợp hai tín hiệu.
- So với phổ biến, LightGBM hơn có ý nghĩa ở 7/10 cấu hình, hòa ở 3 (η = 2: người dùng gần như chỉ xem mục đầu; p_che = 0,5;
  seed 2) – lợi thế cá nhân hóa phụ thuộc vào lượng phản hồi người dùng để lại.

## Hạn chế (cũng ghi ở `ghi_chu_han_che.md` §54)

- Phản ứng là **mô phỏng**: mô hình click được công bố cho tìm kiếm web, không phải app du lịch; tỉ lệ Không thích và
  chốt là giả định. Con số tuyệt đối không phản ánh người dùng thật; chỉ nên đọc **chiều và độ bền** của so sánh.
- "Sở thích thật" = điểm đã ghé; 77 % là hành trình tour (công ty chọn, khách mua), nên thiên về điểm nổi tiếng –
  một phần lý do phổ biến mạnh.
- Lịch ban đầu rút theo phổ biến, không gọi bộ lập lịch đầy đủ của app.
- Mỗi người chỉ 1 phiên, không mô phỏng người quay lại.

## Chạy lại

```
python train/huong1_hanh_vi/mo_phong_ban_thuc.py --db du_lieu_train/toan_quoc/ban_thuc/pbm.db              # [--kieu navigational|informational|perfect] [--eta 2] [--p-che 0.5] [--seed 1]
python train/huong1_hanh_vi/train_phan_hoi_app.py --db du_lieu_train/toan_quoc/ban_thuc/pbm.db --ban-thuc --ra du_lieu_train/toan_quoc/ban_thuc/kq_pbm
```

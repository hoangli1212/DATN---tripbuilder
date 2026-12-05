# Hướng 2 – vòng 3: kết quả từng mô hình (cho báo cáo)

> **Chưa đo sạch**: chạy sau khi tập test đã đóng băng và đã xem kết quả các vòng trước. Câu tổng hợp do Claude viết, **không phải người thật**. Chỉ dùng mô tả, không thay kết luận vòng 1.

Dữ liệu: câu tour train toàn quốc + 171 câu tổng hợp train (lặp 4 lần); dev tổng hợp 69 câu, test tổng hợp 103 câu (30 vùng, chia theo địa điểm đích); 80 câu người thật test (3 vùng); 3634 câu tour test (33 vùng).
Công thức tinh chỉnh chung: CachedMultipleNegativesRankingLoss, lô 32, lr 2e-5, đóng băng embedding từ vựng, tối đa 10 epoch, dừng sớm 2 epoch; chọn epoch theo trung bình (val MRR tour, nDCG@5 dev tổng hợp). nDCG@5 dev người thật chỉ theo dõi, không dùng để chọn.
Kết quả test: mọi mô hình + TF-IDF (trọng số chọn trên dev tương ứng); Δ so với A (mô hình đang dùng), KTC 95 % bootstrap ghép cặp 2.000 lần; \* = có ý nghĩa.

## PhoBERT 3 vùng + tinh chỉnh toàn quốc (`A-tq`)

- Mô hình gốc: `D:\DoAnTotNghiep\tripbuilder\models\nhung_phobert_ba_vung_v2`; lưu tại `models\nhung_v3_phobert_A_toan_quoc`
- Tham số được train: 85.8 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **7** / 9 epoch đã chạy; thời gian train 60 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,718 | 0,823 | 0,770 | 0,601 |
| 2 | 0,730 | 0,817 | 0,773 | 0,594 |
| 3 | 0,736 | 0,807 | 0,772 | 0,568 |
| 4 | 0,739 | 0,809 | 0,774 | 0,569 |
| 5 | 0,745 | 0,813 | 0,779 | 0,567 |
| 6 | 0,745 | 0,803 | 0,774 | 0,573 |
| **7** | 0,749 | 0,821 | **0,785** | 0,545 |
| 8 | 0,747 | 0,815 | 0,781 | 0,533 |
| 9 | 0,752 | 0,815 | 0,783 | 0,542 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,544 | 0,616 | +0,009 [−0,036; 0,052] |
| Câu tổng hợp – nDCG@5 | 0,762 | 0,788 | +0,023 [−0,006; 0,053] |
| Câu tour – MRR | 0,734 | 0,734 | +0,038 [0,028; 0,048] \* |

Câu tour (không TF-IDF): R@1 0,618, R@5 0,879, R@10 0,935 (A: 0,509 / 0,832 / 0,909).

## multilingual-e5 tinh chỉnh (`e5-tq`)

- Mô hình gốc: `intfloat/multilingual-e5-base`; lưu tại `models\nhung_v3_e5_toan_quoc`
- Tham số được train: 86.0 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **5** / 7 epoch đã chạy; thời gian train 51 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,721 | 0,789 | 0,755 | 0,568 |
| 2 | 0,735 | 0,802 | 0,768 | 0,569 |
| 3 | 0,739 | 0,825 | 0,782 | 0,567 |
| 4 | 0,743 | 0,816 | 0,779 | 0,546 |
| **5** | 0,746 | 0,826 | **0,786** | 0,531 |
| 6 | 0,746 | 0,806 | 0,776 | 0,508 |
| 7 | 0,749 | 0,801 | 0,775 | 0,514 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,595 | 0,618 | +0,010 [−0,052; 0,072] |
| Câu tổng hợp – nDCG@5 | 0,771 | 0,771 | +0,006 [−0,047; 0,058] |
| Câu tour – MRR | 0,741 | 0,741 | +0,045 [0,035; 0,055] \* |

Câu tour (không TF-IDF): R@1 0,629, R@5 0,881, R@10 0,934 (A: 0,509 / 0,832 / 0,909).

## PhoBERT bkai tinh chỉnh (`bkai-tq`)

- Mô hình gốc: `bkai-foundation-models/vietnamese-bi-encoder`; lưu tại `models\nhung_v3_bkai_toan_quoc`
- Tham số được train: 85.8 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **8** / 10 epoch đã chạy; thời gian train 66 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,711 | 0,815 | 0,763 | 0,531 |
| 2 | 0,723 | 0,805 | 0,764 | 0,549 |
| 3 | 0,728 | 0,818 | 0,773 | 0,575 |
| 4 | 0,733 | 0,811 | 0,772 | 0,585 |
| 5 | 0,732 | 0,824 | 0,778 | 0,550 |
| 6 | 0,741 | 0,822 | 0,782 | 0,550 |
| 7 | 0,742 | 0,832 | 0,787 | 0,538 |
| **8** | 0,746 | 0,833 | **0,789** | 0,559 |
| 9 | 0,745 | 0,803 | 0,774 | 0,558 |
| 10 | 0,754 | 0,815 | 0,785 | 0,545 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,539 | 0,556 | −0,052 [−0,116; 0,008] |
| Câu tổng hợp – nDCG@5 | 0,767 | 0,779 | +0,014 [−0,023; 0,051] |
| Câu tour – MRR | 0,734 | 0,734 | +0,038 [0,028; 0,048] \* |

Câu tour (không TF-IDF): R@1 0,620, R@5 0,878, R@10 0,934 (A: 0,509 / 0,832 / 0,909).

## Halong tinh chỉnh (`halong-tq`)

- Mô hình gốc: `hiieu/halong_embedding`; lưu tại `models\nhung_v3_halong_toan_quoc`
- Tham số được train: 86.0 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **5** / 7 epoch đã chạy; thời gian train 53 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,722 | 0,789 | 0,756 | 0,554 |
| 2 | 0,732 | 0,773 | 0,752 | 0,544 |
| 3 | 0,733 | 0,786 | 0,759 | 0,523 |
| 4 | 0,734 | 0,791 | 0,762 | 0,518 |
| **5** | 0,741 | 0,789 | **0,765** | 0,525 |
| 6 | 0,739 | 0,777 | 0,758 | 0,539 |
| 7 | 0,741 | 0,773 | 0,757 | 0,517 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,563 | 0,601 | −0,006 [−0,068; 0,053] |
| Câu tổng hợp – nDCG@5 | 0,755 | 0,738 | −0,027 [−0,067; 0,011] |
| Câu tour – MRR | 0,738 | 0,738 | +0,042 [0,032; 0,052] \* |

Câu tour (không TF-IDF): R@1 0,624, R@5 0,879, R@10 0,933 (A: 0,509 / 0,832 / 0,909).

## gte-multilingual tinh chỉnh (`gte-tq`)

- Mô hình gốc: `Alibaba-NLP/gte-multilingual-base`; lưu tại `models\nhung_v3_gte_toan_quoc`
- Tham số được train: 113.3 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **6** / 8 epoch đã chạy; thời gian train 67 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,700 | 0,781 | 0,741 | 0,614 |
| 2 | 0,720 | 0,785 | 0,752 | 0,586 |
| 3 | 0,723 | 0,794 | 0,758 | 0,597 |
| 4 | 0,726 | 0,797 | 0,761 | 0,575 |
| 5 | 0,729 | 0,796 | 0,763 | 0,566 |
| **6** | 0,730 | 0,798 | **0,764** | 0,569 |
| 7 | 0,734 | 0,774 | 0,754 | 0,577 |
| 8 | 0,732 | 0,774 | 0,753 | 0,565 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,514 | 0,570 | −0,037 [−0,106; 0,028] |
| Câu tổng hợp – nDCG@5 | 0,754 | 0,764 | −0,001 [−0,036; 0,036] |
| Câu tour – MRR | 0,728 | 0,728 | +0,031 [0,021; 0,041] \* |

Câu tour (không TF-IDF): R@1 0,609, R@5 0,878, R@10 0,934 (A: 0,509 / 0,832 / 0,909).

## dangvantuan tinh chỉnh (`dvt-tq`)

- Mô hình gốc: `dangvantuan/vietnamese-embedding`; lưu tại `models\nhung_v3_dvt_toan_quoc`
- Tham số được train: 85.8 triệu; 10610 bộ ba huấn luyện
- Epoch chọn: **7** / 9 epoch đã chạy; thời gian train 56 phút

| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |
|---|---|---|---|---|
| 1 | 0,691 | 0,817 | 0,754 | 0,482 |
| 2 | 0,710 | 0,832 | 0,771 | 0,501 |
| 3 | 0,723 | 0,830 | 0,776 | 0,505 |
| 4 | 0,726 | 0,833 | 0,779 | 0,497 |
| 5 | 0,727 | 0,843 | 0,785 | 0,516 |
| 6 | 0,732 | 0,847 | 0,789 | 0,461 |
| **7** | 0,737 | 0,845 | **0,791** | 0,467 |
| 8 | 0,740 | 0,832 | 0,786 | 0,476 |
| 9 | 0,738 | 0,812 | 0,775 | 0,471 |

| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |
|---|---|---|---|
| Câu người thật – nDCG@5 | 0,458 | 0,591 | −0,017 [−0,072; 0,032] |
| Câu tổng hợp – nDCG@5 | 0,745 | 0,762 | −0,003 [−0,041; 0,035] |
| Câu tour – MRR | 0,730 | 0,730 | +0,034 [0,023; 0,044] \* |

Câu tour (không TF-IDF): R@1 0,614, R@5 0,869, R@10 0,928 (A: 0,509 / 0,832 / 0,909).

## Bảng tổng: 15 mô hình (mọi mô hình + TF-IDF)

| Mô hình | Loại | Người thật nDCG@5 | Tổng hợp nDCG@5 | Tour MRR |
|---|---|---|---|---|
| multilingual-e5 tinh chỉnh | tinh chỉnh | 0,618 | 0,771 | 0,741 |
| Halong tinh chỉnh | tinh chỉnh | 0,601 | 0,738 | 0,738 |
| PhoBERT 3 vùng + tinh chỉnh toàn quốc | tinh chỉnh | 0,616 | 0,788 | 0,734 |
| PhoBERT bkai tinh chỉnh | tinh chỉnh | 0,556 | 0,779 | 0,734 |
| dangvantuan tinh chỉnh | tinh chỉnh | 0,591 | 0,762 | 0,730 |
| gte-multilingual tinh chỉnh | tinh chỉnh | 0,570 | 0,764 | 0,728 |
| bge-m3 | không tinh chỉnh | 0,578 | 0,738 | 0,698 |
| PhoBERT tinh chỉnh 3 vùng (mô hình chính) | đang dùng | 0,608 | 0,765 | 0,696 |
| PhoBERT gốc bkai | không tinh chỉnh | 0,584 | 0,756 | 0,696 |
| AITeamVN Embedding v1 | không tinh chỉnh | 0,559 | 0,697 | 0,692 |
| Halong embedding | không tinh chỉnh | 0,552 | 0,710 | 0,690 |
| multilingual-e5-base | không tinh chỉnh | 0,573 | 0,719 | 0,689 |
| AITeamVN Embedding v2 | không tinh chỉnh | 0,558 | 0,735 | 0,688 |
| gte-multilingual-base | không tinh chỉnh | 0,571 | 0,708 | 0,684 |
| dangvantuan vietnamese-embedding | không tinh chỉnh | 0,581 | 0,759 | 0,681 |
| Chỉ TF-IDF | mốc | 0,498 | 0,642 | 0,641 |

## Hình đi kèm (bao_cao/hinh_so_sanh/)

- `h2_vong3_cot_mo_hinh_chinh.png` – cột, 7 mô hình × 3 thước đo
- `h2_vong3_cot_cau_tour.png` – cột, chỉ câu tour
- `h2_vong3_cau_tour.png` – chấm, câu tour trước / sau tinh chỉnh
- `h2_vong3_cac_mo_hinh.png` – cột ngang, 15 mô hình × 3 thước đo
- `h2_vong3_chenh_ktc.png` – chênh so với mô hình đang dùng, KTC 95 %
- `h2_vong3_duong_epoch.png` – điểm theo epoch khi tinh chỉnh

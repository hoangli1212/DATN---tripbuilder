# Nhật ký train mô hình gợi ý vùng đến

Chạy lúc 2026-10-31 11:27:44. Mỗi bước ghi tham số, số liệu và thời gian chạy.

## Bước 0 – Cấu hình

_Thời gian: 0.2 s (tổng 0 s)_

**Tham số:**

- `python`: 3.12.6
- `lightgbm`: 4.7.0
- `mo_hinh`: LGBMRanker (lambdarank)
- `luoi`: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50]}
- `co_dinh`: {'objective': 'lambdarank', 'n_estimators': 1500, 'subsample': 0.8, 'subsample_freq': 1, 'colsample_bytree': 0.8, 'reg_lambda': 1.0, 'verbose': -1}
- `seeds`: [0, 1, 2]
- `dac_trung`: ['pho_bien', 'pho_bien_thang', 'pho_bien_kieu', 'chuyen_vung', 'cung_nguoi', 'kc_vung_truoc', 'da_den', 'mua_tb_mm', 'ngay_mua_lon', 'tmax_tb', 'ngay_nang_nong', 'ngay_ret', 'ngay_gio_manh', 'mua_lech', 'the_bien_dao', 'the_nui_deo', 'the_thac_hang', 'the_song_ho', 'the_tam_linh', 'the_lich_su', 'the_bao_tang', 'the_cho', 'the_vui_choi', 'the_cong_vien', 'the_ngam_canh', 'the_cong_trinh', 'log_so_dia_diem', 'log_so_ngay_tour', 'co_kieu', 'nguon_anh', 'thang', 'so_vung_truoc']
- `chia`: theo người 60/20/20 (seed 42): train / val (chọn tham số) / test (báo cáo một lần)
- `md5`: {'chuoi_vung_tripadvisor.csv': 'bafa08e3ead4', 'hanh_trinh.csv': 'f5ffe23112bb', 'khi_hau_vung_thang.csv': '11d9ec05a2e8', 'vung.csv': '77b74bc2680b'}

## Bước 1 – Nạp dữ liệu và chia tập

_Thời gian: 0.2 s (tổng 0 s)_

**Tham số:**

- `nguon`: TripAdvisor (Zenodo 7967494) + ảnh YFCC / Commons
- `ung_vien`: 33 vùng

**Kết quả:**

- `so_lan_chon_vung`: 7646
- `so_nguoi`: 4234
- `theo_nguon`: {'tripadvisor': 5981, 'anh': 1665}
- `theo_tap`: {'A': 4601, 'C': 1532, 'B': 1513}
- `co_kieu_chuyen_di`: 5111
- `lan_chon_co_vung_truoc`: 3412

## Bước 2 – Tạo mẫu

_Thời gian: 10.5 s (tổng 11 s)_

**Tham số:**

- `moi_mau`: 1 lần chọn vùng, xếp hạng 33 vùng
- `thong_ke_train`: out-of-fold 5 phần theo người

**Kết quả:**

- `so_mau`: {'A': 4601, 'B': 1513, 'C': 1532}
- `so_dac_trung`: 32

## Bước 3 – Chọn siêu tham số trên B

_Thời gian: 18.7 s (tổng 30 s)_

**Tham số:**

- `luoi`: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50]}
- `tieu_chi`: NDCG@10 (≈ NDCG@5 vì 33 ứng viên) trên B

**Kết quả:**

- `chon`: {'num_leaves': 7, 'learning_rate': 0.1, 'min_child_samples': 20}
- `chenh_lech`: 0.0087

```
    num_leaves  learning_rate  min_child_samples  so_cay  NDCG5_B
0            7           0.10                 20     338   0.4806
1           15           0.10                 50      87   0.4790
2           31           0.05                 50     142   0.4782
3            7           0.05                 50     208   0.4780
4           31           0.10                 20      11   0.4774
5           15           0.05                 50     362   0.4774
6           31           0.05                 20      23   0.4770
7           15           0.05                 20     120   0.4768
8            7           0.10                 50     195   0.4759
9            7           0.05                 20     170   0.4752
10          31           0.10                 50      43   0.4738
11          15           0.10                 20     137   0.4719
```

## Bước 4 – Train cuối (3 seed) và đánh giá MỘT LẦN trên C

_Thời gian: 9.9 s (tổng 40 s)_

**Tham số:**

- `tham_so`: {'num_leaves': 7, 'learning_rate': 0.1, 'min_child_samples': 20}
- `seeds`: [0, 1, 2]

**Kết quả:**

- `so_cay`: [338, 160, 172]
- `mo_hinh`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_goi_y_vung.txt

```
--- C / tat ca ---
                                   Hit@1  Hit@5    MRR  NDCG@10  so_mau
cach                                                                   
LightGBM day du                    0.223  0.638  0.409    0.495  1532.0
LightGBM khong khi hau             0.216  0.635  0.405    0.492  1532.0
moc: Markov vung truoc             0.167  0.548  0.339    0.432  1532.0
moc: pho bien theo kieu chuyen di  0.136  0.515  0.309    0.399  1532.0
moc: pho bien                      0.129  0.460  0.290    0.373  1532.0
moc: pho bien theo thang           0.119  0.435  0.283    0.363  1532.0
moc: it mua nhat thang do          0.031  0.129  0.119    0.132  1532.0

--- C / TripAdvisor ---
                                   Hit@1  Hit@5    MRR  NDCG@10  so_mau
cach                                                                   
LightGBM day du                    0.192  0.603  0.375    0.463  1180.0
LightGBM khong khi hau             0.188  0.594  0.372    0.460  1180.0
moc: Markov vung truoc             0.191  0.519  0.353    0.436  1180.0
moc: pho bien theo kieu chuyen di  0.172  0.494  0.333    0.410  1180.0
moc: pho bien                      0.163  0.423  0.308    0.377  1180.0
moc: pho bien theo thang           0.146  0.424  0.300    0.371  1180.0
moc: it mua nhat thang do          0.037  0.125  0.126    0.138  1180.0

--- C / anh ---
                                   Hit@1  Hit@5    MRR  NDCG@10  so_mau
cach                                                                   
LightGBM day du                    0.327  0.755  0.526    0.604   352.0
LightGBM khong khi hau             0.309  0.773  0.516    0.596   352.0
moc: Markov vung truoc             0.088  0.645  0.293    0.420   352.0
moc: pho bien                      0.017  0.585  0.228    0.360   352.0
moc: pho bien theo kieu chuyen di  0.017  0.585  0.228    0.360   352.0
moc: pho bien theo thang           0.031  0.474  0.227    0.337   352.0
moc: it mua nhat thang do          0.011  0.139  0.098    0.115   352.0

--- C / lan dau (khong vung truoc) ---
                                   Hit@1  Hit@5    MRR  NDCG@10  so_mau
cach                                                                   
LightGBM day du                    0.218  0.635  0.407    0.491   846.0
LightGBM khong khi hau             0.217  0.631  0.407    0.490   846.0
moc: pho bien theo kieu chuyen di  0.155  0.583  0.337    0.436   846.0
moc: Markov vung truoc             0.143  0.518  0.311    0.405   846.0
moc: pho bien                      0.143  0.518  0.311    0.405   846.0
moc: pho bien theo thang           0.130  0.481  0.303    0.394   846.0
moc: it mua nhat thang do          0.027  0.134  0.116    0.132   846.0

--- C / co vung truoc ---
                                   Hit@1  Hit@5    MRR  NDCG@10  so_mau
cach                                                                   
LightGBM day du                    0.229  0.642  0.412    0.501   686.0
LightGBM khong khi hau             0.215  0.640  0.403    0.493   686.0
moc: Markov vung truoc             0.197  0.586  0.374    0.466   686.0
moc: pho bien theo kieu chuyen di  0.114  0.431  0.275    0.352   686.0
moc: pho bien                      0.112  0.389  0.264    0.334   686.0
moc: pho bien theo thang           0.106  0.379  0.258    0.325   686.0
moc: it mua nhat thang do          0.036  0.122  0.123    0.133   686.0

--- do quan trong (gain) ---
pho_bien            0.234
cung_nguoi          0.123
pho_bien_kieu       0.121
pho_bien_thang      0.096
nguon_anh           0.086
chuyen_vung         0.069
kc_vung_truoc       0.052
the_cong_trinh      0.045
the_bao_tang        0.037
log_so_dia_diem     0.019
log_so_ngay_tour    0.019
mua_tb_mm           0.011
tmax_tb             0.010
mua_lech            0.010
da_den              0.009
```

# Nhật ký train mô hình gợi ý – bộ dữ liệu toàn quốc

Chạy lúc 2026-10-31 11:22:05. Mỗi bước ghi tham số, số liệu và thời gian chạy.

## Bước 0 – Cấu hình

_Thời gian: 0.0 s (tổng 0 s)_

**Tham số:**

- `python`: 3.12.6
- `lightgbm`: 4.7.0
- `scikit_learn`: 1.9.1
- `mo_hinh`: LightGBM LGBMRanker (LambdaMART, objective = lambdarank)
- `luoi_sieu_tham_so`: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50, 100]}
- `tham_so_co_dinh`: {'objective': 'lambdarank', 'n_estimators': 1500, 'subsample': 0.8, 'subsample_freq': 1, 'colsample_bytree': 0.8, 'reg_lambda': 1.0, 'verbose': -1}
- `dung_som`: 50 vòng không tăng NDCG@10 trên B
- `seeds`: [0, 1, 2]
- `chia_tap`: A = train, B = chọn tham số + dừng sớm, C = báo cáo một lần (cột tap của bộ dữ liệu, chia theo nhóm)
- `dac_trung`: ['pho_bien', 'chuyen', 'chuyen_dem', 'cung_chuyen', 'gio_khop', 'o_lai', 'mua_khop', 'kc_km', 'kc_hang', 'loai_ty_le', 'cung_loai', 'da_ghe_truoc', 'cos_noi_dung', 'cos_max', 'the_khop', 'thoi_gian_uoc', 'so_xac_nhan', 'dv_an_uong', 'dv_tham_quan', 'co_wiki', 'nguon_that', 'vi_tri']
- `dac_trung_phien`: ['cung_chuyen', 'loai_ty_le', 'da_ghe_truoc', 'cos_noi_dung', 'cos_max', 'the_khop']
- `dac_trung_noi_dung`: ['cos_noi_dung', 'cos_max', 'the_khop', 'loai_ty_le', 'cung_loai']
- `md5_du_lieu`: {'dia_diem_day_du.csv': 'a026b87f5bda', 'luot_ghe.csv': '00312344a2a3', 'hanh_trinh.csv': 'f5ffe23112bb', 'luot_ghe_gio_tour.csv': '4f603439b06b', 'tai_lieu_dia_diem.jsonl': '04597660516e', 'wikipedia_dia_diem.jsonl': '9c7723577210'}

## Bước 1 – Nạp dữ liệu

_Thời gian: 8.6 s (tổng 9 s)_

**Tham số:**

- `thu_muc`: D:\DoAnTotNghiep\tripbuilder\data_vn\toan_quoc

**Kết quả:**

- `so_dia_diem`: 1301
- `so_vung`: 34
- `so_luot_ghe`: 30193
- `so_hanh_trinh`: 13122
- `hanh_trinh_theo_nguon`: {'tour': 9476, 'yfcc': 2992, 'commons': 654}
- `hanh_trinh_ge2_diem_theo_tap`: {'A': 4401, 'B': 1424, 'C': 1425}
- `so_nhom_theo_tap`: {'A': 1271, 'B': 417, 'C': 428}
- `luot_tour_co_gio_that`: 3877

## Bước 2 – Ma trận nội dung và khoảng cách

_Thời gian: 1.2 s (tổng 10 s)_

**Tham số:**

- `noi_dung`: TF-IDF (ngram 1-2, min_df 2, max_df 0,5, sublinear_tf) trên tên + nhóm + thẻ + tài liệu tour (câu tập A) + Wikipedia (800 ký tự / bài)
- `khoang_cach`: haversine (km)
- `the`: 12 xác suất thẻ (xu_ly/lam_giau_dia_diem.py)

**Kết quả:**

- `cosine_tb_ngoai_duong_cheo`: 0.0406
- `cosine_p95`: 0.1077
- `so_vung`: 34
- `ung_vien_lon_nhat_mot_vung`: 160

## Bước 3 – Tạo mẫu

_Thời gian: 24.1 s (tổng 34 s)_

**Tham số:**

- `moi_mau`: 1 lần dự đoán = biết k điểm đã ghé, xếp hạng mọi điểm cùng vùng chưa ghé; nhãn 1 = điểm ghé tiếp theo
- `thong_ke_mau_A`: out-of-fold 5 phần theo nhóm trong A (seed 42)
- `thong_ke_mau_B_C`: tính trên toàn bộ A

**Kết quả:**

- `so_lan_du_doan`: {'A': 9112, 'B': 2927, 'C': 2994}
- `so_dong`: {'A': 584847, 'B': 200260, 'C': 206673}
- `A_theo_phan_out_of_fold`: {'phan_0': 2254, 'phan_1': 1661, 'phan_2': 1925, 'phan_3': 1612, 'phan_4': 1660}
- `ung_vien_moi_lan`: {'trung_binh': 64.2, 'nho_nhat': 4, 'lon_nhat': 160}
- `C_theo_nguon`: {'tour': 2538, 'yfcc': 395, 'commons': 61}

```
                 mean     std    min       max  thieu_%
pho_bien        1.240   1.052  0.000     4.844      0.0
chuyen          0.003   0.011  0.000     0.299      0.0
chuyen_dem      0.125   0.433  0.000     4.344      0.0
cung_chuyen     0.005   0.013  0.000     0.226      0.0
gio_khop        0.136   0.075  0.005     0.833     62.2
o_lai           3.371  16.774 -1.000   235.550      0.0
mua_khop        0.249   0.092  0.018     0.767     74.2
kc_km          25.363  71.477  0.022  1379.262      0.0
kc_hang        46.154  39.220  0.000   159.000      0.0
loai_ty_le      0.186   0.223  0.000     1.000      0.0
cung_loai       0.188   0.391  0.000     1.000      0.0
da_ghe_truoc    0.057   0.232  0.000     1.000      0.0
cos_noi_dung    0.081   0.062  0.000     0.948      0.0
cos_max         0.099   0.085  0.000     0.990      0.0
the_khop        0.329   0.306  0.004     1.000      0.0
thoi_gian_uoc   0.824   0.567  0.250     3.000      0.0
so_xac_nhan     2.405   1.340  1.000     7.000      0.0
dv_an_uong      3.032   2.206  0.000     6.799      0.0
dv_tham_quan    2.603   1.671  0.000     5.434      0.0
co_wiki         0.269   0.443  0.000     1.000      0.0
nguon_that      0.258   0.437  0.000     1.000      0.0
vi_tri          2.273   1.873  1.000    19.000      0.0
```

## Bước 4 – Chọn siêu tham số trên B (lưới, seed 0)

_Thời gian: 126.8 s (tổng 161 s)_

**Tham số:**

- `luoi`: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50, 100]}
- `tieu_chi`: NDCG@10 trên B (không chạm C)

**Kết quả:**

- `so_cau_hinh`: 18
- `cau_hinh_chon`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}
- `NDCG10_B_tot_nhat`: 0.6421
- `NDCG10_B_kem_nhat`: 0.6335
- `chenh_lech`: 0.0086

```
    num_leaves  learning_rate  min_child_samples  so_cay_tot_nhat  NDCG10_B  giay
0            7           0.05                 50              507    0.6421  12.2
1           31           0.05                 50              227    0.6401   7.9
2           15           0.10                100              201    0.6394   6.1
3           15           0.05                100              271    0.6394   8.1
4           15           0.10                 50              207    0.6392   6.3
5           15           0.05                 50              258    0.6388   8.2
6           31           0.05                100              239    0.6387   8.0
7            7           0.10                 50              223    0.6384   6.9
8            7           0.05                 20              384    0.6382  10.1
9            7           0.10                100              159    0.6380   5.4
10          31           0.10                 50               72    0.6368   3.8
11          31           0.10                 20               73    0.6362   3.9
12          31           0.10                100              107    0.6359   4.7
13          15           0.05                 20              208    0.6357   6.8
14           7           0.10                 20              208    0.6349   5.7
15          31           0.05                 20              113    0.6348   5.4
16          15           0.10                 20               96    0.6339   4.2
17           7           0.05                100              163    0.6335   5.1
```

## Bước 5 – Train cuối với tham số đã chọn (học trên A, dừng sớm trên B)

_Thời gian: 87.3 s (tổng 248 s)_

**Tham số:**

- `tham_so`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}
- `seeds`: [0, 1, 2]
- `bien_the`: ['LightGBM day du', 'LightGBM khong thich nghi phien', 'LightGBM khong noi dung', 'LightGBM chi hanh vi tap the']

**Kết quả:**

- `so_cay_mo_hinh_day_du`: [507, 404, 285]
- `mo_hinh_luu`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc.txt

```
                           bien_the  seed  so_dac_trung  so_cay  giay  NDCG10_B  NDCG10_C
0                   LightGBM day du     0            22     507  11.7    0.6421    0.6543
1                   LightGBM day du     1            22     404   9.5    0.6347    0.6499
2                   LightGBM day du     2            22     285   7.5    0.6360    0.6481
3   LightGBM khong thich nghi phien     0            16     348   7.9    0.6066    0.6018
4   LightGBM khong thich nghi phien     1            16     356   7.9    0.6084    0.6015
5   LightGBM khong thich nghi phien     2            16     268   6.7    0.6071    0.6006
6           LightGBM khong noi dung     0            17     293   7.4    0.6342    0.6424
7           LightGBM khong noi dung     1            17     235   5.8    0.6316    0.6377
8           LightGBM khong noi dung     2            17     144   4.0    0.6271    0.6353
9      LightGBM chi hanh vi tap the     0            11      34   1.8    0.5993    0.5984
10     LightGBM chi hanh vi tap the     1            11     214   4.9    0.6091    0.6098
11     LightGBM chi hanh vi tap the     2            11      33   1.8    0.5986    0.5979
```

## Bước 6 – Đánh giá MỘT LẦN trên C

_Thời gian: 0.9 s (tổng 249 s)_

**Tham số:**

- `chi_so`: ['Hit@1', 'Hit@5', 'Hit@10', 'MRR', 'NDCG@10']
- `nhom`: ['tat ca', 'nguon: tour', 'nguon: yfcc', 'nguon: commons', 'k = 1', 'k = 2', 'k >= 3', 'theo vùng']

**Kết quả:**

- `NDCG10_C_day_du`: 0.651 ± 0.003
- `NDCG10_C_Markov`: 0.582
- `vung_LightGBM_hon_Markov`: 26/32

```
--- C / tat ca ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.428 ± 0.003  0.778 ± 0.002  0.894 ± 0.003  0.580 ± 0.003  0.651 ± 0.003    2994
LightGBM khong noi dung          0.409 ± 0.004  0.767 ± 0.005  0.884 ± 0.004  0.567 ± 0.003  0.638 ± 0.004    2994
LightGBM chi hanh vi tap the     0.376 ± 0.011  0.721 ± 0.010  0.847 ± 0.006  0.533 ± 0.007  0.602 ± 0.007    2994
LightGBM khong thich nghi phien  0.382 ± 0.001  0.713 ± 0.001  0.841 ± 0.001  0.534 ± 0.001  0.601 ± 0.001    2994
moc: Markov                              0.376          0.692          0.812          0.519          0.582    2994
moc: cung chuyen                         0.305          0.687          0.827          0.470          0.549    2994
moc: pho bien                            0.202          0.564          0.724          0.368          0.442    2994
moc: noi dung (cosine TF-IDF)            0.204          0.501          0.667          0.343          0.407    2994
moc: gan nhat                            0.118          0.329          0.485          0.238          0.279    2994
moc: khop the                            0.040          0.158          0.292          0.120          0.141    2994

--- C / nguon: tour ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.465 ± 0.003  0.820 ± 0.004  0.924 ± 0.002  0.617 ± 0.003  0.688 ± 0.002    2538
LightGBM khong noi dung          0.443 ± 0.005  0.807 ± 0.004  0.911 ± 0.004  0.603 ± 0.004  0.673 ± 0.004    2538
LightGBM chi hanh vi tap the     0.410 ± 0.008  0.762 ± 0.006  0.877 ± 0.004  0.569 ± 0.004  0.637 ± 0.004    2538
LightGBM khong thich nghi phien  0.411 ± 0.002          0.747  0.866 ± 0.001  0.565 ± 0.002  0.632 ± 0.001    2538
moc: Markov                              0.412          0.740          0.850          0.557          0.622    2538
moc: cung chuyen                         0.333          0.738          0.871          0.505          0.588    2538
moc: pho bien                            0.217          0.604          0.768          0.392          0.472    2538
moc: noi dung (cosine TF-IDF)            0.234          0.557          0.731          0.382          0.453    2538
moc: gan nhat                            0.107          0.302          0.457          0.222          0.260    2538
moc: khop the                            0.044          0.170          0.316          0.128          0.152    2538

--- C / nguon: yfcc ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.230 ± 0.007  0.552 ± 0.019  0.739 ± 0.015  0.379 ± 0.005  0.453 ± 0.008     395
LightGBM khong noi dung          0.224 ± 0.012  0.542 ± 0.007  0.748 ± 0.004  0.373 ± 0.006  0.451 ± 0.005     395
LightGBM khong thich nghi phien  0.218 ± 0.007  0.529 ± 0.008  0.716 ± 0.004  0.365 ± 0.004  0.436 ± 0.004     395
LightGBM chi hanh vi tap the     0.190 ± 0.021  0.500 ± 0.032  0.698 ± 0.020  0.340 ± 0.018  0.413 ± 0.020     395
moc: Markov                              0.180          0.451          0.630          0.320          0.380     395
moc: gan nhat                            0.177          0.471          0.625          0.321          0.379     395
moc: cung chuyen                         0.157          0.423          0.610          0.292          0.352     395
moc: pho bien                            0.124          0.359          0.516          0.247          0.292     395
moc: noi dung (cosine TF-IDF)            0.041          0.208          0.337          0.138          0.167     395
moc: khop the                            0.025          0.099          0.170          0.082          0.085     395

--- C / nguon: commons ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
moc: gan nhat                            0.180          0.541          0.705          0.352          0.426      61
LightGBM khong noi dung          0.180 ± 0.016  0.541 ± 0.028  0.650 ± 0.009  0.343 ± 0.001  0.402 ± 0.002      61
LightGBM day du                  0.169 ± 0.009  0.525 ± 0.016  0.650 ± 0.009  0.331 ± 0.003  0.393 ± 0.004      61
LightGBM khong thich nghi phien  0.219 ± 0.038          0.492          0.574  0.356 ± 0.017  0.392 ± 0.012      61
LightGBM chi hanh vi tap the     0.158 ± 0.050  0.448 ± 0.058  0.579 ± 0.025  0.302 ± 0.042  0.353 ± 0.039      61
moc: Markov                              0.131          0.279          0.426          0.211          0.248      61
moc: cung chuyen                         0.066          0.279          0.393          0.173          0.209      61
moc: pho bien                            0.082          0.230          0.279          0.153          0.166      61
moc: noi dung (cosine TF-IDF)            0.016          0.066          0.131          0.069          0.059      61
moc: khop the                            0.000          0.049          0.066          0.042          0.030      61

--- C / k = 1 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.390 ± 0.003  0.734 ± 0.007  0.882 ± 0.005  0.543 ± 0.004  0.619 ± 0.004    1314
LightGBM khong noi dung          0.374 ± 0.002  0.723 ± 0.008  0.865 ± 0.006  0.531 ± 0.001  0.605 ± 0.001    1314
LightGBM khong thich nghi phien  0.367 ± 0.002  0.669 ± 0.003  0.810 ± 0.003  0.510 ± 0.002  0.574 ± 0.002    1314
LightGBM chi hanh vi tap the     0.353 ± 0.014  0.666 ± 0.006  0.815 ± 0.007  0.503 ± 0.006  0.570 ± 0.006    1314
moc: Markov                              0.358          0.655          0.795          0.496          0.559    1314
moc: cung chuyen                         0.314          0.647          0.798          0.465          0.537    1314
moc: pho bien                            0.200          0.535          0.700          0.360          0.430    1314
moc: noi dung (cosine TF-IDF)            0.169          0.436          0.606          0.302          0.358    1314
moc: gan nhat                            0.104          0.324          0.470          0.228          0.267    1314
moc: khop the                            0.043          0.148          0.279          0.121          0.137    1314

--- C / k = 2 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.410 ± 0.004          0.811          0.897  0.578 ± 0.003  0.651 ± 0.003     746
LightGBM khong noi dung          0.395 ± 0.003  0.797 ± 0.002  0.896 ± 0.001  0.569 ± 0.003  0.645 ± 0.003     746
LightGBM chi hanh vi tap the     0.369 ± 0.015  0.760 ± 0.014  0.866 ± 0.002  0.541 ± 0.009  0.614 ± 0.007     746
LightGBM khong thich nghi phien  0.363 ± 0.002  0.741 ± 0.004  0.861 ± 0.004  0.531 ± 0.000  0.605 ± 0.001     746
moc: Markov                              0.355          0.718          0.836          0.517          0.588     746
moc: cung chuyen                         0.312          0.718          0.850          0.479          0.562     746
moc: pho bien                            0.190          0.556          0.737          0.358          0.437     746
moc: noi dung (cosine TF-IDF)            0.221          0.489          0.682          0.354          0.417     746
moc: gan nhat                            0.098          0.294          0.441          0.208          0.244     746
moc: khop the                            0.042          0.168          0.304          0.124          0.145     746

--- C / k >= 3 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.497 ± 0.003  0.815 ± 0.005  0.909 ± 0.006  0.633 ± 0.002  0.696 ± 0.003     934
LightGBM khong noi dung          0.469 ± 0.014  0.804 ± 0.003  0.903 ± 0.004  0.615 ± 0.009  0.681 ± 0.008     934
LightGBM chi hanh vi tap the     0.413 ± 0.004  0.767 ± 0.015  0.878 ± 0.012  0.569 ± 0.005  0.638 ± 0.007     934
LightGBM khong thich nghi phien  0.418 ± 0.003  0.753 ± 0.003  0.868 ± 0.001  0.572 ± 0.001  0.637 ± 0.001     934
moc: Markov                              0.416          0.723          0.818          0.553          0.610     934
moc: cung chuyen                         0.286          0.719          0.848          0.470          0.555     934
moc: noi dung (cosine TF-IDF)            0.241          0.602          0.740          0.394          0.468     934
moc: pho bien                            0.215          0.612          0.748          0.387          0.463     934
moc: gan nhat                            0.154          0.364          0.540          0.276          0.322     934
moc: khop the                            0.036          0.166          0.299          0.117          0.141     934

--- C / theo vung (seed 0) ---
                  so_mau  NDCG@10 LightGBM  NDCG@10 Markov  Hit@10 LightGBM
vung                                                                       
Hà Nội               607             0.618           0.541            0.858
Hội An               228             0.640           0.574            0.899
Đà Lạt               224             0.549           0.492            0.839
Đà Nẵng              184             0.662           0.618            0.913
Hạ Long              179             0.781           0.669            0.966
TP.HCM               166             0.536           0.397            0.771
Nha Trang            145             0.591           0.567            0.890
Huế                  130             0.686           0.659            0.923
Sa Pa                127             0.650           0.544            0.929
Cần Thơ              118             0.675           0.560            0.907
Quy Nhơn             108             0.654           0.589            0.898
Cao Bằng             104             0.780           0.733            1.000
Phú Quốc              99             0.588           0.445            0.798
Ninh Bình             89             0.741           0.738            0.966
Phú Yên               74             0.705           0.652            0.986
Ninh Thuận            69             0.675           0.631            0.957
Phong Nha             46             0.720           0.660            0.913
Phan Thiết            46             0.714           0.615            0.891
Mỹ Tho - Bến Tre      43             0.741           0.718            0.977
Tây Nguyên            29             0.678           0.583            0.966
Lý Sơn                27             0.686           0.520            1.000
Mai Châu              23             0.873           0.895            1.000
Côn Đảo               21             0.630           0.614            0.857
Châu Đốc              20             0.713           0.606            1.000
Vũng Tàu              20             0.630           0.388            0.850
Tây Ninh              14             0.868           0.868            1.000
Cát Tiên              13             0.845           0.702            1.000
Hà Giang              11             0.786           0.854            1.000
Mộc Châu               8             1.000           1.000            1.000
Hà Tiên                8             0.891           0.898            1.000
Cát Bà                 7             0.564           0.561            1.000
Cà Mau                 7             0.813           0.842            1.000

--- do quan trong dac trung (gain, TB 3 seed) ---
cung_chuyen      0.381
chuyen           0.273
da_ghe_truoc     0.095
pho_bien         0.057
cos_noi_dung     0.037
cos_max          0.036
kc_hang          0.033
chuyen_dem       0.029
kc_km            0.018
mua_khop         0.017
gio_khop         0.005
the_khop         0.004
o_lai            0.003
dv_tham_quan     0.003
dv_an_uong       0.002
loai_ty_le       0.002
nguon_that       0.002
so_xac_nhan      0.002
thoi_gian_uoc    0.001
vi_tri           0.001
co_wiki          0.000
cung_loai        0.000
```

## Bước 7 – Bản cho ứng dụng (train lại trên A + B + C)

_Thời gian: 34.4 s (tổng 283 s)_

**Tham số:**

- `so_cay`: 404 (trung vị số cây dừng sớm của 3 seed)
- `tham_so`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}
- `thong_ke`: out-of-fold 5 phần theo nhóm trên toàn bộ dữ liệu
- `ghi_chu`: KHÔNG đánh giá được vì đã dùng cả C; con số báo cáo là của bước 6

**Kết quả:**

- `so_lan_du_doan_train`: 15033
- `giay_train`: 12.9
- `mo_hinh`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc_app.txt
- `cau_hinh`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc_cau_hinh.json

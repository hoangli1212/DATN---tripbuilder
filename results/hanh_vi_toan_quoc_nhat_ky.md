# Nhật ký train mô hình gợi ý – bộ dữ liệu toàn quốc

Chạy lúc 2026-11-25 15:22:09. Mỗi bước ghi tham số, số liệu và thời gian chạy.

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
- `dac_trung`: ['pho_bien', 'chuyen', 'chuyen_dem', 'cung_chuyen', 'gio_khop', 'o_lai', 'mua_khop', 'kc_km', 'kc_hang', 'loai_ty_le', 'cung_loai', 'da_ghe_truoc', 'cos_noi_dung', 'cos_max', 'the_khop', 'thoi_gian_uoc', 'so_xac_nhan', 'dv_an_uong', 'dv_tham_quan', 'co_wiki', 'nguon_that', 'vi_tri', 'm2_p', 'm2_dem', 'nhom_chuyen', 'nguoc', 'cung_max', 'lift', 'kc_dau', 'kc_tb_da_ghe', 'kc_tuong_doi', 'pb_tour', 'pb_anh']
- `dac_trung_phien`: ['cung_chuyen', 'loai_ty_le', 'da_ghe_truoc', 'cos_noi_dung', 'cos_max', 'the_khop', 'm2_p', 'm2_dem', 'cung_max', 'lift', 'kc_dau', 'kc_tb_da_ghe']
- `dac_trung_noi_dung`: ['cos_noi_dung', 'cos_max', 'the_khop', 'loai_ty_le', 'cung_loai']
- `md5_du_lieu`: {'dia_diem_day_du.csv': 'a026b87f5bda', 'luot_ghe.csv': '00312344a2a3', 'hanh_trinh.csv': 'f5ffe23112bb', 'luot_ghe_gio_tour.csv': '4f603439b06b', 'tai_lieu_dia_diem.jsonl': '04597660516e', 'wikipedia_dia_diem.jsonl': '9c7723577210'}

## Bước 1 – Nạp dữ liệu

_Thời gian: 12.9 s (tổng 13 s)_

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

_Thời gian: 1.8 s (tổng 15 s)_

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

_Thời gian: 60.5 s (tổng 75 s)_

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
m2_p            0.007   0.054  0.000     0.967     44.4
m2_dem          0.019   0.156  0.000     3.434     44.4
nhom_chuyen     0.171   0.081  0.007     0.343      0.0
nguoc           0.003   0.010  0.000     0.299      0.0
cung_max        0.006   0.016  0.000     0.226      0.0
lift            0.339   0.704 -2.320     3.662      0.0
kc_dau         31.571  91.312  0.022  1379.262      0.0
kc_tb_da_ghe   28.816  71.273  0.022  1379.262      0.0
kc_tuong_doi    1.975   3.207  0.002    88.126      0.0
pb_tour         1.126   1.213  0.000     5.142      0.0
pb_anh          0.455   0.835  0.000     4.369      0.0
```

## Bước 4 – Chọn siêu tham số trên B (lưới, seed 0)

_Thời gian: 140.7 s (tổng 216 s)_

**Tham số:**

- `luoi`: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50, 100]}
- `tieu_chi`: NDCG@10 trên B (không chạm C)

**Kết quả:**

- `so_cau_hinh`: 18
- `cau_hinh_chon`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}
- `NDCG10_B_tot_nhat`: 0.6454
- `NDCG10_B_kem_nhat`: 0.6381
- `chenh_lech`: 0.0073

```
    num_leaves  learning_rate  min_child_samples  so_cay_tot_nhat  NDCG10_B  giay
0            7           0.05                100              541    0.6454  15.4
1            7           0.05                 20              489    0.6444  13.9
2           15           0.10                 20               91    0.6442   4.9
3           15           0.10                 50              105    0.6433   4.5
4           15           0.10                100              113    0.6430   5.7
5            7           0.05                 50              349    0.6427  10.8
6            7           0.10                 50              224    0.6427   7.5
7           15           0.05                 20              206    0.6424   8.6
8           15           0.05                 50              235    0.6423   9.5
9           31           0.05                100              179    0.6420   7.9
10          31           0.05                 50              141    0.6419   7.2
11          31           0.10                 50               67    0.6416   4.4
12           7           0.10                 20              190    0.6406   6.0
13          31           0.10                 20               59    0.6404   4.3
14          15           0.05                100              167    0.6400   7.5
15           7           0.10                100              109    0.6392   4.8
16          31           0.05                 20              129    0.6392   6.3
17          31           0.10                100               74    0.6381   4.5
```

## Bước 5 – Train cuối với tham số đã chọn (học trên A, dừng sớm trên B)

_Thời gian: 152.1 s (tổng 368 s)_

**Tham số:**

- `tham_so`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}
- `seeds`: [0, 1, 2]
- `bien_the`: ['LightGBM day du', 'LightGBM khong thich nghi phien', 'LightGBM khong noi dung', 'LightGBM chi hanh vi tap the', 'LightGBM 22 dac trung goc']

**Kết quả:**

- `so_cay_mo_hinh_day_du`: [541, 383, 438]
- `mo_hinh_luu`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc.txt

```
                           bien_the  seed  so_dac_trung  so_cay  giay  NDCG10_B  NDCG10_C
0                   LightGBM day du     0            33     541  14.7    0.6454    0.6578
1                   LightGBM day du     1            33     383  10.8    0.6413    0.6583
2                   LightGBM day du     2            33     438  12.5    0.6454    0.6578
3   LightGBM khong thich nghi phien     0            21     330   8.3    0.6124    0.6068
4   LightGBM khong thich nghi phien     1            21     387   9.7    0.6149    0.6081
5   LightGBM khong thich nghi phien     2            21     418  10.1    0.6146    0.6085
6           LightGBM khong noi dung     0            28     276   8.3    0.6378    0.6508
7           LightGBM khong noi dung     1            28     372   9.9    0.6388    0.6545
8           LightGBM khong noi dung     2            28     433  11.4    0.6420    0.6530
9      LightGBM chi hanh vi tap the     0            22     264   8.2    0.6157    0.6188
10     LightGBM chi hanh vi tap the     1            22     248   7.8    0.6147    0.6164
11     LightGBM chi hanh vi tap the     2            22      47   3.7    0.6051    0.6106
12        LightGBM 22 dac trung goc     0            22     163   5.2    0.6335    0.6456
13        LightGBM 22 dac trung goc     1            22     265   8.0    0.6355    0.6486
14        LightGBM 22 dac trung goc     2            22     251   6.9    0.6365    0.6461
```

## Bước 6 – Đánh giá MỘT LẦN trên C

_Thời gian: 1.3 s (tổng 369 s)_

**Tham số:**

- `chi_so`: ['Hit@1', 'Hit@5', 'Hit@10', 'MRR', 'NDCG@10']
- `nhom`: ['tat ca', 'nguon: tour', 'nguon: yfcc', 'nguon: commons', 'k = 1', 'k = 2', 'k >= 3', 'theo vùng']

**Kết quả:**

- `NDCG10_C_day_du`: 0.658 ± 0.000
- `NDCG10_C_Markov`: 0.582
- `vung_LightGBM_hon_Markov`: 27/32

```
--- C / tat ca ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.442 ± 0.002  0.780 ± 0.002  0.893 ± 0.000  0.590 ± 0.000  0.658 ± 0.000    2994
LightGBM khong noi dung          0.433 ± 0.005  0.772 ± 0.002  0.890 ± 0.001  0.584 ± 0.003  0.653 ± 0.002    2994
LightGBM 22 dac trung goc        0.423 ± 0.001  0.774 ± 0.005  0.892 ± 0.001  0.575 ± 0.002  0.647 ± 0.002    2994
LightGBM chi hanh vi tap the     0.394 ± 0.003  0.735 ± 0.012  0.855 ± 0.004  0.547 ± 0.004  0.615 ± 0.004    2994
LightGBM khong thich nghi phien  0.387 ± 0.003  0.724 ± 0.002  0.844 ± 0.003  0.541 ± 0.001  0.608 ± 0.001    2994
moc: Markov                              0.376          0.692          0.812          0.519          0.582    2994
moc: cung chuyen                         0.305          0.687          0.827          0.470          0.549    2994
moc: pho bien                            0.202          0.564          0.724          0.368          0.442    2994
moc: noi dung (cosine TF-IDF)            0.204          0.501          0.667          0.343          0.407    2994
moc: gan nhat                            0.118          0.329          0.485          0.238          0.279    2994
moc: khop the                            0.040          0.158          0.292          0.120          0.141    2994

--- C / nguon: tour ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.482 ± 0.004  0.822 ± 0.002  0.923 ± 0.001  0.629 ± 0.002  0.697 ± 0.001    2538
LightGBM khong noi dung          0.472 ± 0.006  0.813 ± 0.002  0.918 ± 0.001  0.622 ± 0.003  0.690 ± 0.002    2538
LightGBM 22 dac trung goc        0.458 ± 0.001  0.817 ± 0.003  0.922 ± 0.001  0.611 ± 0.001  0.683 ± 0.001    2538
LightGBM chi hanh vi tap the     0.429 ± 0.004  0.775 ± 0.009  0.883 ± 0.002  0.582 ± 0.002  0.650 ± 0.002    2538
LightGBM khong thich nghi phien  0.415 ± 0.002  0.760 ± 0.002  0.870 ± 0.003  0.571 ± 0.001  0.638 ± 0.001    2538
moc: Markov                              0.412          0.740          0.850          0.557          0.622    2538
moc: cung chuyen                         0.333          0.738          0.871          0.505          0.588    2538
moc: pho bien                            0.217          0.604          0.768          0.392          0.472    2538
moc: noi dung (cosine TF-IDF)            0.234          0.557          0.731          0.382          0.453    2538
moc: gan nhat                            0.107          0.302          0.457          0.222          0.260    2538
moc: khop the                            0.044          0.170          0.316          0.128          0.152    2538

--- C / nguon: yfcc ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM 22 dac trung goc        0.235 ± 0.009  0.541 ± 0.019  0.738 ± 0.001  0.382 ± 0.004  0.454 ± 0.004     395
LightGBM day du                  0.224 ± 0.013  0.555 ± 0.009  0.739 ± 0.009  0.377 ± 0.007  0.452 ± 0.007     395
LightGBM khong noi dung          0.223 ± 0.003  0.548 ± 0.004  0.744 ± 0.005  0.377 ± 0.003  0.452 ± 0.002     395
LightGBM khong thich nghi phien  0.233 ± 0.011  0.535 ± 0.001  0.716 ± 0.004  0.376 ± 0.005  0.445 ± 0.005     395
LightGBM chi hanh vi tap the     0.198 ± 0.016  0.513 ± 0.026  0.715 ± 0.020  0.353 ± 0.017  0.427 ± 0.017     395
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
LightGBM khong thich nghi phien  0.224 ± 0.009  0.492 ± 0.016  0.623 ± 0.028  0.372 ± 0.006  0.418 ± 0.012      61
LightGBM khong noi dung          0.191 ± 0.009  0.536 ± 0.009  0.672 ± 0.028  0.349 ± 0.006  0.412 ± 0.013      61
LightGBM chi hanh vi tap the     0.202 ± 0.062  0.514 ± 0.034  0.617 ± 0.025  0.341 ± 0.047  0.394 ± 0.041      61
LightGBM day du                  0.175 ± 0.019  0.492 ± 0.043  0.645 ± 0.019  0.326 ± 0.003  0.387 ± 0.003      61
LightGBM 22 dac trung goc        0.180 ± 0.016  0.514 ± 0.009  0.623 ± 0.016  0.329 ± 0.015  0.384 ± 0.012      61
moc: Markov                              0.131          0.279          0.426          0.211          0.248      61
moc: cung chuyen                         0.066          0.279          0.393          0.173          0.209      61
moc: pho bien                            0.082          0.230          0.279          0.153          0.166      61
moc: noi dung (cosine TF-IDF)            0.016          0.066          0.131          0.069          0.059      61
moc: khop the                            0.000          0.049          0.066          0.042          0.030      61

--- C / k = 1 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.390 ± 0.002  0.736 ± 0.004  0.875 ± 0.002  0.541 ± 0.002  0.616 ± 0.002    1314
LightGBM 22 dac trung goc        0.384 ± 0.003  0.733 ± 0.005  0.879 ± 0.002  0.537 ± 0.001  0.614 ± 0.001    1314
LightGBM khong noi dung          0.383 ± 0.002  0.721 ± 0.002  0.873 ± 0.002  0.537 ± 0.001  0.612 ± 0.000    1314
LightGBM khong thich nghi phien  0.368 ± 0.002  0.676 ± 0.002  0.812 ± 0.005  0.514 ± 0.000  0.577 ± 0.002    1314
LightGBM chi hanh vi tap the     0.359 ± 0.000  0.677 ± 0.011  0.823 ± 0.005  0.505 ± 0.002  0.574 ± 0.003    1314
moc: Markov                              0.358          0.655          0.795          0.496          0.559    1314
moc: cung chuyen                         0.314          0.647          0.798          0.465          0.537    1314
moc: pho bien                            0.200          0.535          0.700          0.360          0.430    1314
moc: noi dung (cosine TF-IDF)            0.169          0.436          0.606          0.302          0.358    1314
moc: gan nhat                            0.104          0.324          0.470          0.228          0.267    1314
moc: khop the                            0.043          0.148          0.279          0.121          0.137    1314

--- C / k = 2 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.442 ± 0.007  0.820 ± 0.005  0.901 ± 0.001  0.604 ± 0.002  0.672 ± 0.002     746
LightGBM khong noi dung          0.433 ± 0.018  0.811 ± 0.001  0.899 ± 0.004  0.597 ± 0.009  0.666 ± 0.007     746
LightGBM 22 dac trung goc        0.408 ± 0.002  0.805 ± 0.009  0.894 ± 0.001  0.575 ± 0.002  0.648 ± 0.002     746
LightGBM chi hanh vi tap the     0.380 ± 0.025  0.779 ± 0.015  0.869 ± 0.005  0.557 ± 0.016  0.628 ± 0.011     746
LightGBM khong thich nghi phien  0.368 ± 0.003  0.761 ± 0.005  0.862 ± 0.002  0.540 ± 0.001  0.613 ± 0.002     746
moc: Markov                              0.355          0.718          0.836          0.517          0.588     746
moc: cung chuyen                         0.312          0.718          0.850          0.479          0.562     746
moc: pho bien                            0.190          0.556          0.737          0.358          0.437     746
moc: noi dung (cosine TF-IDF)            0.221          0.489          0.682          0.354          0.417     746
moc: gan nhat                            0.098          0.294          0.441          0.208          0.244     746
moc: khop the                            0.042          0.168          0.304          0.124          0.145     746

--- C / k >= 3 ---
                                         Hit@1          Hit@5         Hit@10            MRR        NDCG@10  so_mau
cach                                                                                                              
LightGBM day du                  0.514 ± 0.005  0.810 ± 0.001  0.911 ± 0.002  0.647 ± 0.002  0.706 ± 0.002     934
LightGBM khong noi dung          0.504 ± 0.006  0.812 ± 0.003  0.908 ± 0.004  0.639 ± 0.004  0.700 ± 0.002     934
LightGBM 22 dac trung goc        0.490 ± 0.006  0.807 ± 0.002  0.908 ± 0.004  0.629 ± 0.004  0.692 ± 0.003     934
LightGBM chi hanh vi tap the     0.455 ± 0.012  0.782 ± 0.011  0.889 ± 0.008  0.598 ± 0.003  0.664 ± 0.001     934
LightGBM khong thich nghi phien  0.430 ± 0.006  0.763 ± 0.007  0.875 ± 0.003  0.581 ± 0.003  0.647 ± 0.003     934
moc: Markov                              0.416          0.723          0.818          0.553          0.610     934
moc: cung chuyen                         0.286          0.719          0.848          0.470          0.555     934
moc: noi dung (cosine TF-IDF)            0.241          0.602          0.740          0.394          0.468     934
moc: pho bien                            0.215          0.612          0.748          0.387          0.463     934
moc: gan nhat                            0.154          0.364          0.540          0.276          0.322     934
moc: khop the                            0.036          0.166          0.299          0.117          0.141     934

--- C / theo vung (seed 0) ---
                  so_mau  NDCG@10 LightGBM  NDCG@10 Markov  Hit@10 LightGBM
vung                                                                       
Hà Nội               607             0.628           0.541            0.858
Hội An               228             0.637           0.574            0.873
Đà Lạt               224             0.560           0.492            0.844
Đà Nẵng              184             0.660           0.618            0.918
Hạ Long              179             0.787           0.669            0.966
TP.HCM               166             0.525           0.397            0.771
Nha Trang            145             0.615           0.567            0.869
Huế                  130             0.696           0.659            0.908
Sa Pa                127             0.618           0.544            0.929
Cần Thơ              118             0.673           0.560            0.907
Quy Nhơn             108             0.641           0.589            0.870
Cao Bằng             104             0.781           0.733            1.000
Phú Quốc              99             0.604           0.445            0.798
Ninh Bình             89             0.750           0.738            0.955
Phú Yên               74             0.700           0.652            0.959
Ninh Thuận            69             0.694           0.631            0.942
Phong Nha             46             0.738           0.660            0.913
Phan Thiết            46             0.711           0.615            0.935
Mỹ Tho - Bến Tre      43             0.755           0.718            0.977
Tây Nguyên            29             0.669           0.583            0.897
Lý Sơn                27             0.674           0.520            1.000
Mai Châu              23             0.857           0.895            1.000
Côn Đảo               21             0.625           0.614            0.857
Châu Đốc              20             0.738           0.606            1.000
Vũng Tàu              20             0.676           0.388            0.850
Tây Ninh              14             0.832           0.868            1.000
Cát Tiên              13             0.845           0.702            1.000
Hà Giang              11             0.786           0.854            1.000
Mộc Châu               8             1.000           1.000            1.000
Hà Tiên                8             0.908           0.898            1.000
Cát Bà                 7             0.496           0.561            1.000
Cà Mau                 7             0.876           0.842            1.000

--- do quan trong dac trung (gain, TB 3 seed) ---
cung_chuyen      0.236
chuyen           0.220
cung_max         0.122
da_ghe_truoc     0.090
pho_bien         0.049
m2_p             0.046
cos_noi_dung     0.037
chuyen_dem       0.037
lift             0.030
cos_max          0.027
kc_hang          0.023
kc_tuong_doi     0.022
mua_khop         0.015
pb_tour          0.009
kc_km            0.006
nguoc            0.005
gio_khop         0.004
the_khop         0.003
nhom_chuyen      0.002
dv_an_uong       0.002
dv_tham_quan     0.002
o_lai            0.002
m2_dem           0.002
so_xac_nhan      0.002
kc_tb_da_ghe     0.002
kc_dau           0.001
loai_ty_le       0.001
pb_anh           0.001
nguon_that       0.001
thoi_gian_uoc    0.001
co_wiki          0.000
vi_tri           0.000
cung_loai        0.000
```

## Bước 7 – Bản cho ứng dụng (train lại trên A + B + C)

_Thời gian: 59.3 s (tổng 429 s)_

**Tham số:**

- `so_cay`: 438 (trung vị số cây dừng sớm của 3 seed)
- `tham_so`: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}
- `thong_ke`: out-of-fold 5 phần theo nhóm trên toàn bộ dữ liệu
- `ghi_chu`: KHÔNG đánh giá được vì đã dùng cả C; con số báo cáo là của bước 6

**Kết quả:**

- `so_lan_du_doan_train`: 15033
- `giay_train`: 20.4
- `mo_hinh`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc_app.txt
- `cau_hinh`: D:\DoAnTotNghiep\tripbuilder\models\lgbm_hanh_vi_toan_quoc_cau_hinh.json

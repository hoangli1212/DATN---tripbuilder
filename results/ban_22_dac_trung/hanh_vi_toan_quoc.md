# Gợi ý điểm tiếp theo trên bộ dữ liệu toàn quốc (LightGBM LambdaMART)

- Dữ liệu: 1301 địa điểm, 33 vùng. Số lần dự đoán: A 9112, B 2927, C 2994. Trung bình 69 ứng viên mỗi lần.
- Học trên A (thống kê out-of-fold 5 phần theo nhóm), chọn siêu tham số và dừng sớm trên B, **báo cáo một lần trên C**.
- Lưới chọn trên B: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50, 100]}. **Chọn: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}**, số cây (dừng sớm, 3 seed): [507, 404, 285].
- Cố định: {'objective': 'lambdarank', 'n_estimators': 1500, 'subsample': 0.8, 'subsample_freq': 1, 'colsample_bytree': 0.8, 'reg_lambda': 1.0, 'verbose': -1}, dừng sớm 50 vòng theo NDCG@10 trên B, seed [0, 1, 2].
- Nhật ký từng bước: `results/hanh_vi_toan_quoc_nhat_ky.md`; đường học: `results/hanh_vi_toan_quoc_duong_hoc.csv`.

## C – tat ca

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

## C – nguon: tour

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

## C – nguon: yfcc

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

## C – nguon: commons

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

## C – k = 1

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

## C – k = 2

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

## C – k >= 3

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

## C – theo vùng (LightGBM đầy đủ, seed 0 so với Markov)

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

## Độ quan trọng đặc trưng (gain, trung bình 3 seed)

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

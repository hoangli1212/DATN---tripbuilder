# Gợi ý điểm tiếp theo trên bộ dữ liệu toàn quốc (LightGBM LambdaMART)

- Dữ liệu: 1301 địa điểm, 33 vùng. Số lần dự đoán: A 9112, B 2927, C 2994. Trung bình 69 ứng viên mỗi lần.
- Học trên A (thống kê out-of-fold 5 phần theo nhóm), chọn siêu tham số và dừng sớm trên B, **báo cáo một lần trên C**.
- Lưới chọn trên B: {'num_leaves': [7, 15, 31], 'learning_rate': [0.05, 0.1], 'min_child_samples': [20, 50, 100]}. **Chọn: {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}**, số cây (dừng sớm, 3 seed): [541, 383, 438].
- Cố định: {'objective': 'lambdarank', 'n_estimators': 1500, 'subsample': 0.8, 'subsample_freq': 1, 'colsample_bytree': 0.8, 'reg_lambda': 1.0, 'verbose': -1}, dừng sớm 50 vòng theo NDCG@10 trên B, seed [0, 1, 2].
- Nhật ký từng bước: `results/hanh_vi_toan_quoc_nhat_ky.md`; đường học: `results/hanh_vi_toan_quoc_duong_hoc.csv`.

## C – tat ca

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

## C – nguon: tour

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

## C – nguon: yfcc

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

## C – nguon: commons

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

## C – k = 1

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

## C – k = 2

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

## C – k >= 3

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

## C – theo vùng (LightGBM đầy đủ, seed 0 so với Markov)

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

## Độ quan trọng đặc trưng (gain, trung bình 3 seed)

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

# Gợi ý vùng đến (33 vùng) – LightGBM LambdaMART

Mẫu: train 4601, val 1513, test 1532 lần chọn vùng của người thật. Tham số chọn trên val: {'num_leaves': 7, 'learning_rate': 0.1, 'min_child_samples': 20}.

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
```

Độ quan trọng đặc trưng:
```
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
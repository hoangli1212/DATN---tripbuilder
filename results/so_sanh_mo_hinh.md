# So sánh mô hình gợi ý điểm tiếp theo (bộ toàn quốc)

Cùng 33 đặc trưng, cùng mẫu với `hanh_vi_toan_quoc.md`: A 9112 lần dự đoán (train), B 2927 (chọn tham số, dừng sớm), C 2994 (báo cáo một lần). Mỗi mô hình chọn tham số trên B theo NDCG@10, cấu hình chọn chạy 3 seed. Chênh lệch so với LightGBM LambdaMART: bootstrap ghép cặp 2.000 lần trên điểm trung bình 3 seed; * = khoảng tin cậy 95 % không chứa 0.

## Kết quả trên C

              mo_hinh                                                                    tham_so  NDCG10_B         Hit@1         Hit@5        Hit@10           MRR       NDCG@10      chenh_NDCG10_so_LGB  giay_train_TB
  LightGBM LambdaMART         {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}    0.6440 0.442 ± 0.002 0.780 ± 0.002 0.893 ± 0.000 0.590 ± 0.000 0.658 ± 0.000                        -           12.6
              Ket hop                                LightGBM LambdaMART + XGBoost rank:pairwise    0.6478         0.437         0.782         0.891         0.587         0.656  -0.002 [-0.005; +0.002]            0.0
    CatBoost YetiRank                                        {'depth': 6, 'learning_rate': 0.05}    0.6396 0.436 ± 0.005 0.778 ± 0.004 0.891 ± 0.002 0.587 ± 0.003 0.655 ± 0.003  -0.003 [-0.007; +0.001]           61.5
    XGBoost rank:ndcg            {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}    0.6423 0.435 ± 0.005 0.777 ± 0.003 0.891 ± 0.003 0.586 ± 0.003 0.655 ± 0.003  -0.002 [-0.006; +0.001]           33.1
XGBoost rank:pairwise             {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 1}    0.6438 0.436 ± 0.001 0.772 ± 0.002 0.888 ± 0.001 0.584 ± 0.001 0.652 ± 0.001  -0.002 [-0.007; +0.003]           19.9
    LightGBM nhi phan        {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 100}    0.6397 0.435 ± 0.007 0.768 ± 0.002 0.886 ± 0.003 0.581 ± 0.004 0.649 ± 0.003 -0.006 [-0.011; -0.002]*           13.8
                  MLP {'hidden_layer_sizes': (64,), 'alpha': 0.001, 'learning_rate_init': 0.001}    0.6200 0.425 ± 0.003 0.753 ± 0.015 0.876 ± 0.010 0.572 ± 0.004 0.639 ± 0.006 -0.010 [-0.017; -0.004]*           33.7
     Hoi quy logistic                                                                {'C': 0.01}    0.6127 0.409 ± 0.000 0.747 ± 0.000 0.865 ± 0.000 0.558 ± 0.000 0.626 ± 0.000 -0.032 [-0.038; -0.025]*            3.1

## Lưới trên B

              mo_hinh                                                                         tham_so  so_vong  NDCG10_B  giay
  LightGBM LambdaMART              {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}      541    0.6454  18.9
    LightGBM nhi phan               {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}     1499    0.6384  31.5
    LightGBM nhi phan              {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}     1339    0.6348  29.4
    LightGBM nhi phan              {'num_leaves': 15, 'learning_rate': 0.05, 'min_child_samples': 50}      838    0.6346  24.3
    LightGBM nhi phan             {'num_leaves': 15, 'learning_rate': 0.05, 'min_child_samples': 100}      946    0.6381  23.0
    LightGBM nhi phan              {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 50}      560    0.6387  18.8
    LightGBM nhi phan             {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 100}      429    0.6411  15.9
    XGBoost rank:ndcg                  {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 1}      494    0.6395  45.3
    XGBoost rank:ndcg                 {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 10}      407    0.6407  37.2
    XGBoost rank:ndcg                  {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 1}      300    0.6417  31.0
    XGBoost rank:ndcg                 {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}      458    0.6449  45.4
    XGBoost rank:ndcg                  {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 1}      120    0.6411  19.3
    XGBoost rank:ndcg                 {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 10}      169    0.6433  25.1
XGBoost rank:pairwise                  {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 1}      360    0.6394  31.3
XGBoost rank:pairwise                 {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 10}      360    0.6394  31.5
XGBoost rank:pairwise                  {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 1}      286    0.6436  27.4
XGBoost rank:pairwise                 {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}      387    0.6435  35.8
XGBoost rank:pairwise                  {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 1}      164    0.6448  22.3
XGBoost rank:pairwise                 {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 10}      148    0.6411  20.3
    CatBoost YetiRank                                             {'depth': 4, 'learning_rate': 0.05}      192    0.6367  72.7
    CatBoost YetiRank                                              {'depth': 4, 'learning_rate': 0.1}       75    0.6354  37.1
    CatBoost YetiRank                                             {'depth': 6, 'learning_rate': 0.05}      165    0.6405  64.4
    CatBoost YetiRank                                              {'depth': 6, 'learning_rate': 0.1}       78    0.6394  37.4
     Hoi quy logistic                                                                     {'C': 0.01}        0    0.6127   3.4
     Hoi quy logistic                                                                      {'C': 0.1}        0    0.6116   2.4
     Hoi quy logistic                                                                      {'C': 1.0}        0    0.6116   2.6
                  MLP     {'hidden_layer_sizes': (64,), 'alpha': 0.0001, 'learning_rate_init': 0.001}       12    0.6211  30.6
                  MLP      {'hidden_layer_sizes': (64,), 'alpha': 0.001, 'learning_rate_init': 0.001}       18    0.6266  43.4
                  MLP {'hidden_layer_sizes': (128, 64), 'alpha': 0.0001, 'learning_rate_init': 0.001}       21    0.6127 130.3
                  MLP  {'hidden_layer_sizes': (128, 64), 'alpha': 0.001, 'learning_rate_init': 0.001}       21    0.6089 132.4

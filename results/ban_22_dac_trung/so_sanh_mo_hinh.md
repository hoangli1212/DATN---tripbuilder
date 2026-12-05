# So sánh mô hình gợi ý điểm tiếp theo (bộ toàn quốc)

Cùng 22 đặc trưng, cùng mẫu với `hanh_vi_toan_quoc.md`: A 9112 lần dự đoán (train), B 2927 (chọn tham số, dừng sớm), C 2994 (báo cáo một lần). Mỗi mô hình chọn tham số trên B theo NDCG@10, cấu hình chọn chạy 3 seed. Chênh lệch so với LightGBM LambdaMART: bootstrap ghép cặp 2.000 lần trên điểm trung bình 3 seed; * = khoảng tin cậy 95 % không chứa 0.

## Kết quả trên C

              mo_hinh                                                                    tham_so  NDCG10_B         Hit@1         Hit@5        Hit@10           MRR       NDCG@10      chenh_NDCG10_so_LGB  giay_train_TB
              Ket hop            LightGBM LambdaMART + XGBoost rank:ndcg + XGBoost rank:pairwise    0.6397         0.435         0.781         0.894         0.584         0.654  +0.003 [-0.000; +0.006]            0.0
    XGBoost rank:ndcg            {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}    0.6389 0.433 ± 0.002 0.778 ± 0.002 0.893 ± 0.001 0.583 ± 0.001 0.653 ± 0.001 +0.004 [+0.000; +0.007]*           38.1
  LightGBM LambdaMART          {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}    0.6376 0.428 ± 0.003 0.778 ± 0.002 0.894 ± 0.003 0.580 ± 0.003 0.651 ± 0.003                        -           10.8
    CatBoost YetiRank                                         {'depth': 4, 'learning_rate': 0.1}    0.6323 0.424 ± 0.004 0.772 ± 0.005 0.892 ± 0.001 0.577 ± 0.002 0.648 ± 0.001  -0.001 [-0.005; +0.003]           40.7
XGBoost rank:pairwise            {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 10}    0.6372 0.430 ± 0.008 0.774 ± 0.001 0.888 ± 0.003 0.578 ± 0.004 0.647 ± 0.004  -0.005 [-0.009; +0.000]           14.5
    LightGBM nhi phan        {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 100}    0.6340 0.425 ± 0.005 0.763 ± 0.002 0.882 ± 0.002 0.574 ± 0.003 0.643 ± 0.003  -0.004 [-0.009; +0.001]           13.7
                  MLP {'hidden_layer_sizes': (64,), 'alpha': 0.001, 'learning_rate_init': 0.001}    0.6186 0.401 ± 0.008 0.753 ± 0.001 0.883 ± 0.008 0.558 ± 0.005 0.630 ± 0.003 -0.015 [-0.021; -0.009]*           20.7
     Hoi quy logistic                                                                {'C': 0.01}    0.5976 0.379 ± 0.000 0.738 ± 0.000 0.859 ± 0.000 0.537 ± 0.000 0.608 ± 0.000 -0.043 [-0.050; -0.036]*            1.3

## Lưới trên B

              mo_hinh                                                                         tham_so  so_vong  NDCG10_B  giay
  LightGBM LambdaMART               {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}      507    0.6421  12.0
    LightGBM nhi phan               {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}     1193    0.6286  16.2
    LightGBM nhi phan              {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100}     1233    0.6280  16.8
    LightGBM nhi phan              {'num_leaves': 15, 'learning_rate': 0.05, 'min_child_samples': 50}      822    0.6334  13.2
    LightGBM nhi phan             {'num_leaves': 15, 'learning_rate': 0.05, 'min_child_samples': 100}      844    0.6323  13.7
    LightGBM nhi phan              {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 50}      852    0.6316  16.0
    LightGBM nhi phan             {'num_leaves': 31, 'learning_rate': 0.05, 'min_child_samples': 100}      478    0.6343  10.1
    XGBoost rank:ndcg                  {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 1}       67    0.6192   9.3
    XGBoost rank:ndcg                 {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 10}      337    0.6302  26.4
    XGBoost rank:ndcg                  {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 1}      341    0.6329  28.4
    XGBoost rank:ndcg                 {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}      517    0.6397  40.1
    XGBoost rank:ndcg                  {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 1}      168    0.6350  18.9
    XGBoost rank:ndcg                 {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 10}      228    0.6379  23.4
XGBoost rank:pairwise                  {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 1}      345    0.6353  24.0
XGBoost rank:pairwise                 {'max_depth': 3, 'learning_rate': 0.05, 'min_child_weight': 10}      345    0.6353  25.2
XGBoost rank:pairwise                  {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 1}      250    0.6393  20.9
XGBoost rank:pairwise                 {'max_depth': 4, 'learning_rate': 0.05, 'min_child_weight': 10}      217    0.6375  18.5
XGBoost rank:pairwise                  {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 1}      253    0.6348  23.4
XGBoost rank:pairwise                 {'max_depth': 6, 'learning_rate': 0.05, 'min_child_weight': 10}      109    0.6400  12.8
    CatBoost YetiRank                                             {'depth': 4, 'learning_rate': 0.05}      218    0.6315  73.7
    CatBoost YetiRank                                              {'depth': 4, 'learning_rate': 0.1}       91    0.6346  39.9
    CatBoost YetiRank                                             {'depth': 6, 'learning_rate': 0.05}      127    0.6315  51.3
    CatBoost YetiRank                                              {'depth': 6, 'learning_rate': 0.1}      111    0.6337  47.3
     Hoi quy logistic                                                                     {'C': 0.01}        0    0.5976   1.0
     Hoi quy logistic                                                                      {'C': 0.1}        0    0.5954   1.1
     Hoi quy logistic                                                                      {'C': 1.0}        0    0.5952   1.1
                  MLP     {'hidden_layer_sizes': (64,), 'alpha': 0.0001, 'learning_rate_init': 0.001}        9    0.6196  14.3
                  MLP      {'hidden_layer_sizes': (64,), 'alpha': 0.001, 'learning_rate_init': 0.001}       14    0.6198  23.0
                  MLP {'hidden_layer_sizes': (128, 64), 'alpha': 0.0001, 'learning_rate_init': 0.001}       12    0.6170  60.6
                  MLP  {'hidden_layer_sizes': (128, 64), 'alpha': 0.001, 'learning_rate_init': 0.001}       13    0.6159  65.4

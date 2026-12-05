# Thử các mô hình AI khác cho mô-đun 1

Cùng mẫu, cùng tập ứng viên; học trên A, mọi cấu hình chọn trên B, C báo cáo một lần (3 seed với mô hình ngẫu nhiên). Chênh NDCG@10 so với LightGBM LambdaMART: bootstrap ghép cặp 2.000 lần trên điểm TB z-score các seed; * = khoảng tin cậy 95 % không chứa 0.

| Mô hình | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 C | Chênh so với LightGBM |
|---|---|---|---|---|---|---|---|
| Kết hợp 3 mô hình tốt nhất trên B (LightGBM LambdaMART + XGBoost rank:map + CatBoost PairLogit) | – | 0.445 | 0.78 | 0.892 | 0.592 | 0.659 | +0.002 [-0.001; +0.004] |
| LightGBM LambdaMART (hiện tại) | 0.644 | 0.442 | 0.78 | 0.893 | 0.59 | 0.658 | – |
| LightGBM + Session-kNN + nhúng địa điểm | 0.6402 | 0.436 | 0.778 | 0.89 | 0.587 | 0.655 | -0.004 [-0.007; -0.001]* |
| LightGBM DART (num_leaves = 15) | 0.642 | 0.434 | 0.782 | 0.892 | 0.586 | 0.655 | +0.001 [-0.003; +0.004] |
| CatBoost PairLogit (depth 6, lr 0.05) | 0.643 | 0.433 | 0.775 | 0.888 | 0.585 | 0.653 | -0.001 [-0.006; +0.003] |
| XGBoost rank:map (max_depth 4) | 0.644 | 0.432 | 0.778 | 0.888 | 0.585 | 0.653 | -0.004 [-0.007; -0.000]* |
| CatBoost QuerySoftMax (depth 6, lr 0.05) | 0.6357 | 0.434 | 0.774 | 0.885 | 0.585 | 0.652 | -0.004 [-0.009; +0.000] |
| ExtraTrees (min_samples_leaf 50) | 0.6284 | 0.426 | 0.768 | 0.889 | 0.58 | 0.649 | -0.008 [-0.013; -0.003]* |
| HistGradientBoosting (max_leaf_nodes 31) | 0.6222 | 0.421 | 0.754 | 0.882 | 0.571 | 0.64 | -0.012 [-0.017; -0.007]* |
| Session-kNN (K = 100, trọng số vị trí) | 0.5567 | 0.314 | 0.684 | 0.808 | 0.477 | 0.549 | -0.108 [-0.118; -0.099]* |
| Nhúng địa điểm PMI-SVD (item2vec) | 0.2904 | 0.121 | 0.344 | 0.536 | 0.245 | 0.295 | -0.362 [-0.376; -0.348]* |
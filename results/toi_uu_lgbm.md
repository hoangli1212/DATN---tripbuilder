# Chọn siêu tham số LightGBM của mô hình hành vi (`train/huong1_hanh_vi/toi_uu_lgbm.py`)

Chia train / val / test theo người (như `train_hanh_vi_ba_vung.py`). Lưới num_leaves {7, 15, 31} × learning_rate {0,03; 0,1} × min_child_samples {10, 20, 50}, đo NDCG@10 trên **val** (3 seed, log: `toi_uu_lgbm_luoi_val.log`); sau đó đo **test** một lần (5 seed).

| num_leaves | learning_rate | min_child_samples | val NDCG@10 |
|---|---|---|---|
| 7 | 0.1 | 50 | 0.5722 |
| 31 | 0.1 | 20 | 0.5691 |
| 31 | 0.1 | 10 | 0.5628 |
| 15 | 0.1 | 20 | 0.5625 |
| 15 | 0.1 | 50 | 0.5614 |
| 31 | 0.1 | 50 | 0.5612 |
| 31 | 0.03 | 10 | 0.5603 |
| 31 | 0.03 | 20 | 0.5598 |
| 15 | 0.03 | 10 | 0.5589 |
| 7 | 0.1 | 20 | 0.5584 |
| 15 | 0.1 | 10 | 0.5583 |
| 31 | 0.03 | 50 | 0.5579 |
| 7 | 0.1 | 10 | 0.5558 |
| 15 | 0.03 | 20 | 0.5543 |
| 7 | 0.03 | 50 | 0.5539 |
| 15 | 0.03 | 50 | 0.5436 |
| 7 | 0.03 | 10 | 0.5424 |
| 7 | 0.03 | 20 | 0.5390 |

**Chọn:** `{'num_leaves': 7, 'learning_rate': 0.1, 'min_child_samples': 50}` (cũ: `{'learning_rate': 0.03, 'num_leaves': 15, 'min_child_samples': 20}`)

| Test (5 seed) | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 | số cây |
|---|---|---|---|---|---|---|
| cũ (đặt tay) | 0.331 ± 0.033 | 0.728 ± 0.059 | 0.859 ± 0.033 | 0.510 ± 0.034 | 0.587 ± 0.036 | 124 |
| chọn trên val | 0.337 ± 0.039 | 0.726 ± 0.046 | 0.867 ± 0.019 | 0.514 ± 0.034 | 0.592 ± 0.031 | 71 |

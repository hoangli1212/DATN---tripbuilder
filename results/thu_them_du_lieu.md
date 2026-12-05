# Tác dụng của dữ liệu tour thu thập thêm (mô-đun 1)

Tập A: 4401 → 4729 hành trình (9112 → 9845 tình huống huấn luyện). B và C giữ nguyên. Cấu hình chọn trên B cho từng cách, 3 seed.

| Cách | Cấu hình (chọn trên B) | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 C |
|---|---|---|---|---|---|---|---|
| Học trên A (hiện tại) | {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 100} | 0.6440 | 0.442 | 0.780 | 0.893 | 0.590 | 0.658 |
| Học trên A + tour thu thập thêm | {'num_leaves': 7, 'learning_rate': 0.1, 'min_child_samples': 50} | 0.6430 | 0.439 | 0.781 | 0.894 | 0.590 | 0.658 |

Chênh NDCG@10 trên C: **+0.0004** [KTC 95 % bootstrap ghép cặp: -0.0030; +0.0041]

- Nguồn tour (2538 lần): 0.697 → 0.699
- Nguồn yfcc (395 lần): 0.452 → 0.443
- Nguồn commons (61 lần): 0.387 → 0.366
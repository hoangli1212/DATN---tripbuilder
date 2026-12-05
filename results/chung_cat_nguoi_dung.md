# Kiểm chứng mô hình chưng cất trên câu người dùng thật

121 câu người dùng có nhãn (dev 41 / test 80), 156 địa điểm app ba vùng; xếp hạng trong vùng của câu; không chỉnh tham số trên tập này (tham số chọn trên val câu tour – `chung_cat_tim_kiem.py`). Không xếp hạng lại cho mọi cách. Dùng chính lớp `ung_dung/tim_kiem_cau.py` của app.

## Test (80 câu)

| kieu | cach | n | nDCG5 | P1 | MRR |
|---|---|---|---|---|---|
| có dấu | TF-IDF có dấu (dự phòng cũ) | 80 | 0.623 | 0.487 | 0.633 |
| có dấu | Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới) | 80 | 0.684 | 0.575 | 0.693 |
| có dấu | e5 + TF-IDF (có máy chủ) | 80 | 0.734 | 0.637 | 0.743 |
| có dấu | App tự chọn (sau thay đổi) | 80 | 0.733 | 0.637 | 0.743 |
| không dấu | TF-IDF có dấu (dự phòng cũ) | 80 | 0.251 | 0.188 | 0.299 |
| không dấu | Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới) | 80 | 0.660 | 0.537 | 0.665 |
| không dấu | e5 + TF-IDF (có máy chủ) | 80 | 0.619 | 0.537 | 0.650 |
| không dấu | App tự chọn (sau thay đổi) | 80 | 0.660 | 0.537 | 0.665 |

Chênh nDCG@5 trên test (bootstrap theo câu, KTC 95 %):

- có dấu: chưng cất − TF-IDF có dấu: +0.061 [+0.011; +0.112] *
- có dấu: chưng cất − e5 + TF-IDF: -0.050 [-0.105; +0.006]
- không dấu: chưng cất − TF-IDF có dấu: +0.409 [+0.316; +0.503] *
- không dấu: chưng cất − e5 + TF-IDF: +0.041 [-0.009; +0.090]

## Dev (41 câu, tham khảo)

| kieu | cach | n | nDCG5 | P1 | MRR |
|---|---|---|---|---|---|
| có dấu | TF-IDF có dấu (dự phòng cũ) | 41 | 0.594 | 0.512 | 0.640 |
| có dấu | Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới) | 41 | 0.650 | 0.561 | 0.695 |
| có dấu | e5 + TF-IDF (có máy chủ) | 41 | 0.719 | 0.659 | 0.757 |
| có dấu | App tự chọn (sau thay đổi) | 41 | 0.729 | 0.659 | 0.767 |
| không dấu | TF-IDF có dấu (dự phòng cũ) | 41 | 0.206 | 0.146 | 0.253 |
| không dấu | Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới) | 41 | 0.645 | 0.585 | 0.708 |
| không dấu | e5 + TF-IDF (có máy chủ) | 41 | 0.571 | 0.537 | 0.649 |
| không dấu | App tự chọn (sau thay đổi) | 41 | 0.645 | 0.585 | 0.708 |

Hạn chế: 80 câu, ba vùng; khoảng tin cậy rộng.
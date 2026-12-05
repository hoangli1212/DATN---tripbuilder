# Nội dung PhoBERT và tọa độ lệch vùng trong mô hình gợi ý điểm tiếp theo (toàn quốc)

- Siêu tham số cố định (đã chọn trên B): {'num_leaves': 7, 'learning_rate': 0.05, 'min_child_samples': 50}; 3 seed; dừng sớm trên B. Chọn biến thể theo NDCG@10 trên B; C chỉ báo cáo.
- Vector PhoBERT: cùng tài liệu với TF-IDF (câu tour tập A + Wikipedia), 1301 điểm, trung bình các đoạn 60 từ (`models/vector_noi_dung_toan_quoc.npz`).
- Tọa độ lệch: 20 điểm gần vùng khác hơn ≥ 30 km, tọa độ không có Wikidata/OSM xác nhận: Chùa Gò, Sông Đồng Nai, Tượng Phật Thích Ca Mâu Ni, Tượng Phật Di Lặc, Chùa Bánh Xèo, Suối Thanh Long, Chùa Bái Đính Tràng An, Đền Vua Hùng, Vinh Long Can Thơ, Tượng Phật Quan Thế Âm Bồ Tát, Phố Trà, Thành Nam, Đại Đạo Tam Kỳ Phổ Độ, Bản Lướt, Trung Tâm Hành Hương, Phương Đông, Thủ Dầu Một Bình Dương, Núi Tô, Bãi Tắm Mũi Nai, Hồ Gươm Hồ Hoàn Kiếm.

| Biến thể | NDCG@10 B | NDCG@10 C |
|---|---|---|
| TF-IDF (hiện tại) | 0.6376 ± 0.0032 | 0.6508 ± 0.0026 |
| PhoBERT thay TF-IDF | 0.6377 ± 0.0017 | 0.6466 ± 0.0025 |
| TF-IDF + PhoBERT (thêm 2 cột) | 0.6371 ± 0.0017 | 0.6485 ± 0.0006 |
| TF-IDF, tọa độ lệch → thiếu | 0.6339 ± 0.0002 | 0.6469 ± 0.0010 |
| TF-IDF + PhoBERT, tọa độ lệch → thiếu | 0.6378 ± 0.0008 | 0.6491 ± 0.0017 |

**Chọn trên B: TF-IDF (hiện tại)** (chỉ đổi khi hơn bản hiện tại trên B quá 2 độ lệch chuẩn giữa các seed).

Chênh NDCG@10 trên C so với TF-IDF hiện tại (bootstrap theo nhóm, KTC 95 %):

- PhoBERT thay TF-IDF: -0.0041 [-0.0089; +0.0006]
- TF-IDF + PhoBERT (thêm 2 cột): -0.0023 [-0.0048; +0.0003]
- TF-IDF, tọa độ lệch → thiếu: -0.0039 [-0.0063; -0.0016] *
- TF-IDF + PhoBERT, tọa độ lệch → thiếu: -0.0016 [-0.0037; +0.0003]

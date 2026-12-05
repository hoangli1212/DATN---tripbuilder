# Train mô hình cosine trên Google Colab

## Các file
- `train_cosine_colab.ipynb`: notebook mở trên Colab. Bản `.py` cùng nội dung, chia ô bằng `# %%`.
- `du_lieu_cosine.zip` (~0,7 MB) gồm 3 file:
  - `du_lieu_train_cosine.csv`: 9.992 câu, cột `tap` = train / val / test.
  - `ba_vung-dia-diem.csv`: 156 địa điểm ứng viên.
  - `cau_hoi_nguoi_dung_ba_vung.json`: 121 câu người dùng (dev 41 / test 80).

## Các bước
1. Trên Google Drive, tạo thư mục `MyDrive/DoAn_cosine/` rồi tải `du_lieu_cosine.zip` vào đó.
2. Mở https://colab.research.google.com, chọn File → Upload notebook → `train_cosine_colab.ipynb`.
3. Chọn Runtime → Change runtime type → **T4 GPU**.
4. Chọn Runtime → Run all, rồi cho phép Colab truy cập Drive khi được hỏi.
   - Không dùng Drive: ô 2 sẽ hiện nút tải file lên, chọn `du_lieu_cosine.zip`. Mô hình khi đó lưu trong `/content` và **mất khi tắt phiên**.
5. Thời gian:
   - Trên máy cá nhân RTX 3050 đo được khoảng 20 phút mỗi epoch.
   - Trên T4 ước tính khoảng 7–10 phút mỗi epoch, tối đa 6 epoch (có dừng sớm). Tổng cả đánh giá khoảng 1–1,5 giờ.
   - Không đóng tab Colab trong lúc chạy.

## Kết quả
- Mô hình tốt nhất: `MyDrive/DoAn_cosine/mo_hinh_cosine/`, kèm `thong_tin_train.json` ghi epoch được chọn và val MRR.
- Bảng chỉ số: `MyDrive/DoAn_cosine/ket_qua_cosine.csv`.
- Ô cuối tải `mo_hinh_cosine.zip` về máy.

## Đưa mô hình vào ứng dụng
1. Giải nén vào `tripbuilder/models/nhung_phobert_ba_vung_colab/`.
2. Trong `train/huong2_cosine/tao_vector_ung_dung.py` và `ung_dung/nhung_cau_server.py`, đổi đường dẫn mô hình sang thư mục trên.
3. Chạy lại `tao_vector_ung_dung.py` bằng `venv_sthgcn`.

## Hướng B: thử mô hình nhúng lớn hơn
Trong ô 3 của `train_cosine_colab.ipynb`:
- Đặt `BASE="AITeamVN/Vietnamese_Embedding"`. Notebook tự bỏ bước tách từ pyvi và bật gradient checkpointing.
- Đổi `RA` sang thư mục khác, ví dụ `mo_hinh_cosine_ve`, để không ghi đè mô hình PhoBERT.
- Nếu báo `CUDA out of memory`, giảm `BS` xuống 16.

## Hướng A: tinh chỉnh reranker (`train_reranker_colab.ipynb`)
1. Chạy `train_cosine_colab.ipynb` trước để có `MyDrive/DoAn_cosine/mo_hinh_cosine/`. Reranker dùng mô hình này để lấy top 20.
2. Upload `train_reranker_colab.ipynb`, bật T4, chọn Run all.
3. Ô 7 chấm reranker gốc (chưa train) làm mốc, mất khoảng 10–15 phút. Ô 9 train tối đa 2 epoch, khoảng 30–45 phút mỗi epoch.
4. Kết quả lưu ở `MyDrive/DoAn_cosine/ket_qua_reranker.csv`, mô hình lưu ở `mo_hinh_reranker/`.

Kết quả zero-shot đo trên máy (chưa train): nDCG@5 trên 80 câu người dùng 0,833, so với 0,810 khi không rerank.

## Đổi cấu hình (ô 3)
- `BASE`:
  - Mặc định là `bkai-foundation-models/vietnamese-bi-encoder`, tức cấu hình "B".
  - Muốn tinh chỉnh tiếp từ mô hình v1 (cấu hình "C"), tải `models/nhung_phobert` lên Drive rồi đặt `BASE` là đường dẫn thư mục đó.
- `THEM_KHACH_SAN=False`: chỉ train trên câu địa điểm.
- `SEED`: chạy nhiều seed (0, 1, 2) để báo cáo trung bình và độ lệch.

# Cái giá của xếp tầng khí hậu trong gợi ý vùng theo tháng

Tạo bởi `train/danh_gia_app/xep_tang_khi_hau.py`. Ứng dụng (`web/backend/dich_vu.py: xep_theo_thang`, 11/2026) đẩy vùng đang mưa nhiều trong tháng (`lap_lich_vn.danh_gia_thang`, khí hậu ERA5 2015–2024) xuống sau, giữ thứ tự mô hình trong cùng tầng. Đo trên **cùng mẫu tập C** của mô hình gợi ý vùng (lựa chọn thật của du khách, 1532 lần chọn), trường hợp không nêu sở thích. NDCG đo *giống lựa chọn của du khách*, không đo *chuyến đi có gặp mưa bão hay không* – đây là cái giá phải trả, không phải thước đo lợi ích.

| Cách xếp | NDCG@10 | Hit@5 | MRR | Chênh NDCG@10 so với mô hình [KTC 95 %] | % lựa chọn thật bị đẩy xuống |
|---|---|---|---|---|---|
| Mô hình LightGBM (như `goi_y_vung.md`) | 0,494 | 0,636 | 0,406 | – | 0,0% |
| + xếp tầng theo mùa mưa TƯƠNG ĐỐI (muc_mua ≥ 0,5 – bản đầu, đã bỏ) | 0,407 | 0,515 | 0,351 | −0,087 [−0,101; −0,072] | 26,0% |
| + xếp tầng theo MƯA LỚN ≥ 15 % số ngày (mọi vùng) | 0,444 | 0,560 | 0,374 | −0,050 [−0,063; −0,038] | 16,2% |
| + xếp tầng chỉ MƯA BÃO miền Trung tháng 9–12 (ứng dụng, khi không nêu sở thích) | 0,483 | 0,621 | 0,402 | −0,011 [−0,016; −0,006] | 4,7% |

**Đọc kết quả:** bản đầu dùng mức mưa *tương đối* của từng vùng nên cả mùa mưa rào miền Nam (8–12 % số ngày mưa to) cũng bị đẩy xuống. Ngưỡng *tuyệt đối* ≥ 15 % số ngày mưa to (≈ ≥ 4–5 ngày/tháng; quy ước đặt trước khi đo) vẫn đẩy cả Hà Nội, Sa Pa mùa hè – nơi du khách vẫn đi bình thường. **Ứng dụng chọn theo rủi ro an toàn:** khi người dùng không nêu sở thích chỉ đẩy xuống **mùa mưa bão – lũ miền Trung (tháng 9–12)**; khi người dùng thích biển thì xếp theo điều kiện tắm biển (biển tốt → nước lạnh / mưa rào → vùng không có biển → biển đang mưa lớn). Các vùng bị đẩy xuống vẫn hiện, có nhãn ⚠. Lựa chọn quy tắc dựa trên ý nghĩa (rủi ro), không tối ưu trên tập C.

# Gợi ý theo hành vi trong app – đánh giá bằng người dùng mô phỏng

Script: `train/danh_gia_app/mo_phong_ca_nhan_hoa.py`, bảng: `train/danh_gia_app/bang_mo_phong_ca_nhan_hoa.py`. Tham số γ = 3, δ = 1, trần hệ số = 5 chọn trên 20 người mô phỏng DEV (seed 1–20; lưới γ 1–3 × δ 1–2 × trần 3, 5); bảng dưới là 40 người TEST khác (seed 101–140). Nhúng PhoBERT trừ trung bình THEO VÙNG. Trong ngoặc: chênh lệch ghép cặp so với 'Chỉ tránh điểm bị chê' (* = khoảng tin cậy 95% bootstrap không chứa 0). KẾT QUẢ MÔ PHỎNG, chưa phải người dùng thật.

| Cách gợi ý (40 người mô phỏng, vòng 1–2) | Mức hợp gu TB (phân vị) | Tỷ lệ điểm hợp gu | Tỷ lệ điểm trái gu | Hợp gu – điểm MỚI | Hợp gu – điểm mới (≥ 0,7) | Trái gu – điểm mới (≤ 0,3) |
|---|---|---|---|---|---|---|
| Chỉ tránh điểm bị chê (app cũ) | 0.609 [0.585; 0.635] | 0.393 [0.335; 0.451] | 0.068 [0.046; 0.093] | 0.543 [0.478; 0.613] | 0.361 [0.243; 0.476] | 0.242 [0.162; 0.326] |
| Hồ sơ nhóm | 0.631 [0.605; 0.657] (+0.022*) | 0.428 [0.368; 0.491] (+0.035*) | 0.056 [0.037; 0.078] (-0.012*) | 0.575 [0.512; 0.642] (+0.032) | 0.408 [0.295; 0.523] (+0.047) | 0.208 [0.135; 0.289] (-0.034) |
| Hồ sơ nhúng | 0.645 [0.622; 0.667] (+0.036*) | 0.465 [0.420; 0.510] (+0.072*) | 0.066 [0.044; 0.090] (-0.002) | 0.599 [0.545; 0.654] (+0.057) | 0.429 [0.327; 0.536] (+0.043) | 0.171 [0.103; 0.247] (-0.091) |
| Hồ sơ nhúng + nhóm (chọn) | 0.662 [0.640; 0.686] (+0.053*) | 0.501 [0.448; 0.552] (+0.107*) | 0.049 [0.032; 0.067] (-0.019) | 0.598 [0.542; 0.653] (+0.055) | 0.450 [0.348; 0.555] (+0.076) | 0.161 [0.092; 0.243] (-0.095) |

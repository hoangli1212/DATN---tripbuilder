# Tối ưu di chuyển cho lịch nhiều ngày – so sánh chiến lược

Tạo bởi `train/danh_gia_app/so_sanh_chien_luoc_ngay.py` (quy tắc chọn đặt trước trong docstring). Chỉ số: `km_tong` = km cả ngày (cả chặng khách sạn, quán ăn); `km_giua_diem` = km giữa các điểm tham quan; `zic` = đường đi giữa các điểm / đường ngắn nhất qua cùng các điểm (1 = không zic zắc); `sai_ngay` = tỷ lệ điểm nằm gần tâm của ngày khác hơn ngày của mình; `ap_dung` = tỷ lệ yêu cầu chiến lược được nhận (còn lại giữ cách gốc). Bộ giải tất định (`SO_LOI_GIAI=150`).

## Tập B (chọn)

| cau_hinh | n | ap_dung | giong_tour | phu_phai_di | diem_ngay | km_giua_diem | km_tong | zic | sai_ngay | ngay_it_diem | giay |
|---|---|---|---|---|---|---|---|---|---|---|---|
| goc | 108 | 0.000 | 0.397 | 0.889 | 4.914 | 58.868 | 98.379 | 1.198 | 0.340 | 0.032 | 3.441 |
| cum | 108 | 1.000 | 0.456 | 0.860 | 4.312 | 38.777 | 83.580 | 1.222 | 0.104 | 0.005 | 6.285 |
| chia_lai | 108 | 0.306 | 0.417 | 0.889 | 4.914 | 52.487 | 92.845 | 1.237 | 0.278 | 0.014 | 5.619 |
| wkm0.003 | 108 | 0.000 | 0.403 | 0.885 | 4.906 | 55.068 | 92.039 | 1.206 | 0.315 | 0.028 | 3.431 |
| wkm0.01 | 108 | 0.000 | 0.430 | 0.850 | 4.693 | 35.715 | 66.709 | 1.252 | 0.258 | 0.018 | 2.883 |
| wkm0.03 | 108 | 0.000 | 0.440 | 0.705 | 3.910 | 16.041 | 28.922 | 1.244 | 0.196 | 0.204 | 3.294 |
| chia_lai_wkm0.01 | 108 | 0.306 | 0.440 | 0.850 | 4.693 | 34.105 | 64.071 | 1.267 | 0.209 | 0.009 | 5.527 |
| cum_mem | 108 | 1.000 | 0.418 | 0.878 | 4.640 | 49.270 | 91.239 | 1.203 | 0.216 | 0.009 | 5.279 |

Chọn: **wkm0.003** (km_tong 92.0 so với gốc 98.4) → **ĐỔI**.

## Tập C (120 lịch mỗi cấu hình)

| Cấu hình | vai trò | giong_tour | phu_phai_di | diem_ngay | km_giua_diem | km_tong | zic | sai_ngay | ngay_it_diem | giay |
|---|---|---|---|---|---|---|---|---|---|---|
| goc | gốc | 0.431 | 0.894 | 4.783 | 56.807 | 101.290 | 1.183 | 0.321 | 0.037 | 2.610 |
| cum | THĂM DÒ – không được chọn theo quy tắc | 0.486 | 0.865 | 4.165 | 37.816 | 85.076 | 1.226 | 0.099 | 0.013 | 5.220 |
| chia_lai | THĂM DÒ – không được chọn theo quy tắc | 0.440 | 0.894 | 4.783 | 51.231 | 96.394 | 1.218 | 0.263 | 0.021 | 5.479 |
| wkm0.003 | cấu hình chọn theo quy tắc | 0.433 | 0.885 | 4.779 | 53.242 | 94.442 | 1.196 | 0.312 | 0.033 | 2.638 |

Chênh ghép cặp so với gốc (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):

| Chỉ số | cum (thăm dò) | chia_lai (thăm dò) | wkm0.003 (chọn) |
|---|---|---|---|
| giong_tour | +0.055 [+0.038; +0.072]* | +0.009 [−0.002; +0.021] | +0.002 [−0.004; +0.009] |
| phu_phai_di | −0.029 [−0.044; −0.015]* | +0.000 [+0.000; +0.000] | −0.008 [−0.018; −0.001]* |
| diem_ngay | −0.618 [−0.714; −0.532]* | +0.000 [+0.000; +0.000] | −0.004 [−0.032; +0.024] |
| km_giua_diem | −18.991 [−23.301; −15.093]* | −5.576 [−8.616; −3.128]* | −3.565 [−5.301; −2.058]* |
| km_tong | −16.214 [−20.405; −12.208]* | −4.896 [−7.033; −2.974]* | −6.848 [−9.487; −4.537]* |
| zic | +0.043 [+0.010; +0.078]* | +0.036 [+0.020; +0.054]* | +0.014 [−0.003; +0.030] |
| sai_ngay | −0.222 [−0.251; −0.192]* | −0.059 [−0.083; −0.038]* | −0.009 [−0.024; +0.006] |
| ngay_it_diem | −0.025 [−0.046; −0.008]* | −0.017 [−0.033; −0.004]* | −0.004 [−0.013; +0.000] |

# Vòng 2 – sau khi đổi mặc định W_KM = 0,003

Mốc so sánh `hien_tai` = mặc định mới. `w_cung0` = bỏ phạt "ít đi cùng ngày" (ý tưởng xuất phát từ kết quả tập C ở mục 4.6.3 nên kiểm chứng trên C không hoàn toàn độc lập). `cum` chỉ để mô tả tuỳ chọn "ít di chuyển" cho người dùng, không tham gia chọn. Quy tắc chọn ghi trong docstring trước khi chạy B.

## Tập B

| cau_hinh | n | ap_dung | giong_tour | phu_phai_di | diem_ngay | km_giua_diem | km_tong | zic | sai_ngay | ngay_it_diem | giay |
|---|---|---|---|---|---|---|---|---|---|---|---|
| hien_tai | 108 | 0.000 | 0.403 | 0.885 | 4.906 | 55.068 | 92.039 | 1.206 | 0.315 | 0.028 | 3.424 |
| w_cung0 | 108 | 0.000 | 0.403 | 0.869 | 4.606 | 49.824 | 85.001 | 1.171 | 0.317 | 0.018 | 3.352 |
| chia_lai | 108 | 0.296 | 0.416 | 0.885 | 4.906 | 49.987 | 87.238 | 1.235 | 0.265 | 0.014 | 6.429 |
| chia_lai_w_cung0 | 108 | 0.324 | 0.420 | 0.869 | 4.606 | 44.818 | 80.875 | 1.160 | 0.273 | 0.009 | 5.965 |
| cum | 108 | 1.000 | 0.460 | 0.857 | 4.270 | 35.633 | 79.844 | 1.202 | 0.105 | 0.005 | 7.115 |

Chọn: **chia_lai** → **ĐỔI** (km_tong giam 4.80).

## Tập C (120 lịch mỗi cấu hình)

| Cấu hình | vai trò | giong_tour | phu_phai_di | diem_ngay | km_giua_diem | km_tong | zic | sai_ngay | ngay_it_diem | giay |
|---|---|---|---|---|---|---|---|---|---|---|
| hien_tai | mốc | 0.433 | 0.885 | 4.779 | 53.242 | 94.442 | 1.196 | 0.312 | 0.033 | 2.853 |
| chia_lai | chọn theo quy tắc | 0.443 | 0.885 | 4.779 | 48.723 | 90.354 | 1.221 | 0.262 | 0.021 | 6.124 |
| cum | mô tả tuỳ chọn người dùng | 0.484 | 0.859 | 4.140 | 34.904 | 81.539 | 1.218 | 0.096 | 0.013 | 5.853 |

Chênh ghép cặp so với hien_tai (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):

| Chỉ số | chia_lai (chọn theo quy tắc) | cum (mô tả tuỳ chọn người dùng) |
|---|---|---|
| giong_tour | +0.009 [−0.001; +0.021] | +0.050 [+0.035; +0.066]* |
| phu_phai_di | +0.000 [+0.000; +0.000] | −0.026 [−0.044; −0.010]* |
| diem_ngay | +0.000 [+0.000; +0.000] | −0.639 [−0.724; −0.551]* |
| km_giua_diem | −4.519 [−7.417; −2.195]* | −18.338 [−22.868; −14.284]* |
| km_tong | −4.087 [−5.961; −2.427]* | −12.903 [−17.158; −8.908]* |
| zic | +0.024 [+0.008; +0.043]* | +0.021 [−0.010; +0.053] |
| sai_ngay | −0.051 [−0.071; −0.031]* | −0.216 [−0.247; −0.188]* |
| ngay_it_diem | −0.013 [−0.029; +0.000] | −0.021 [−0.042; −0.004]* |

## Tùy chọn người dùng “Đi thong thả, ít di chuyển” (`YeuCauVN.it_di_chuyen`)

Thử 2 phương án – phạt km W_KM 0,01 (rồi chia lại) và gom cụm (cùng W_KM 0,01) – nhận phương án ít km nhất nếu ít km hơn
lịch thường, không thêm ngày trống, giữ ≥ 75 % số điểm (vùng chia khu chỉ dùng phạt km). Gom cụm đơn thuần từng làm TĂNG km
(Đà Lạt 38 → 61, Sa Pa 78 → 101 km/ngày khi thử tay) nên không dùng trực tiếp. Mô tả trên C, so với mặc định mới (chia_lai,
`danh_gia_toan_quoc_app.py --chien_luoc chia_lai --it_di_chuyen`, bootstrap ghép cặp 2.000 lần):

| Chỉ số | Mặc định | Ít di chuyển | Chênh [KTC 95 %] |
|---|---|---|---|
| km_tong | 90,4 | 66,1 | −24,3 [−28,9; −20,4]* |
| km_giua_diem | 48,7 | 29,1 | −19,6 [−23,2; −16,3]* |
| sai_ngay | 0,262 | 0,139 | −0,123 [−0,156; −0,091]* |
| giong_tour | 0,443 | 0,465 | +0,022 [+0,008; +0,037]* |
| phu_phai_di | 0,885 | 0,845 | −0,040 [−0,060; −0,023]* |
| diem_ngay | 4,78 | 4,37 | −0,41 [−0,48; −0,33]* |
| ngay_it_diem | 0,021 | 0,021 | 0 |
| giây / lịch (tất định, song song) | 6,1 | 12,0 | +5,8* |

Áp dụng ở 108/120 lịch; **0/120 lịch đi xa hơn mặc định**. Đo trước khi đổi mặc định (so với cách gốc + W_KM 0,003): −27,2 km/ngày*,
−0,42 điểm / ngày* (`danh_gia_toan_quoc_app_C_cl2_it_di_chuyen_moc_goc.csv`).


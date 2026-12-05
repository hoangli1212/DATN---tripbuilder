# Độ nhạy các ngưỡng khí hậu tự đặt

Tạo bởi `train/danh_gia_app/do_nhay_khi_hau.py`. Mỗi ngưỡng đổi một mức thấp / cao, giữ các ngưỡng khác ở giá trị ứng dụng. Cái giá NDCG@10: xếp tầng “mưa bão miền Trung” so với mô hình gợi ý vùng, tập C (`xep_tang_khi_hau.md`).

## P_MUA_THAM_CHIEU (mưa lớn / mưa bão: tỷ lệ số ngày mưa to ≥ 20 mm)

| Ngưỡng | (vùng, tháng) mưa lớn | (vùng, tháng) mưa bão miền Trung | Chênh NDCG@10 | Vùng hợp tắm biển T11 |
|---|---|---|---|---|
| 0.10 | 104 | 24 | −0,024 | phu_quoc, vung_tau |
| 0.15 (ứng dụng) | 59 | 16 | −0,011 | phu_quoc, phan_thiet, vung_tau |
| 0.20 | 26 | 9 | −0,005 | phu_quoc, ninh_thuan, phan_thiet, vung_tau |

## TMAX_TAM_BIEN (biển “nước lạnh” nếu trưa TB tháng thấp hơn)

| Ngưỡng | (vùng, tháng) biển tốt | Vùng hợp tắm biển T11 | T12 | T1 | T6 |
|---|---|---|---|---|---|
| 26 °C | 87 | phu_quoc, ha_long, phan_thiet, vung_tau | phu_quoc, con_dao, ninh_thuan, phan_thiet, vung_tau | nha_trang, phu_quoc, ninh_thuan, phan_thiet, vung_tau | da_nang_hoi_an, hue, nha_trang, quy_nhon, phu_yen, con_dao, ninh_thuan, phan_thiet, vung_tau |
| 27 °C (ứng dụng) | 81 | phu_quoc, phan_thiet, vung_tau | phu_quoc, ninh_thuan, phan_thiet, vung_tau | phu_quoc, ninh_thuan, phan_thiet, vung_tau | da_nang_hoi_an, hue, nha_trang, quy_nhon, phu_yen, con_dao, ninh_thuan, phan_thiet, vung_tau |
| 28 °C | 77 | phu_quoc, phan_thiet, vung_tau | phu_quoc, ninh_thuan, phan_thiet, vung_tau | phu_quoc, ninh_thuan, phan_thiet, vung_tau | da_nang_hoi_an, hue, nha_trang, quy_nhon, phu_yen, con_dao, ninh_thuan, phan_thiet, vung_tau |

## TMAX_VUNG_NUI (vùng núi cao: trưa TB năm ≤ ngưỡng, không phải vùng biển)

| Ngưỡng | Vùng núi cao |
|---|---|
| 25.0 °C | cao_bang, da_lat, ha_giang, sa_pa, tay_bac |
| 25.7 °C (ứng dụng) | cao_bang, da_lat, ha_giang, mai_chau, moc_chau, sa_pa, tay_bac |
| 26.5 °C | cao_bang, da_lat, ha_giang, mai_chau, moc_chau, sa_pa, tay_bac |

Nhiệt độ trưa TB năm quanh ngưỡng: moc_chau 25.4, mai_chau 25.7, cat_ba 25.8, ha_long 26.8, ly_son 27.2, con_dao 27.8, ha_noi 27.9, ninh_binh 28.0.

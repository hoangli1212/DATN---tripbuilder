# Rà soát tự động có bằng chứng

Mỗi điểm được tra ở 3 nguồn độc lập: Wikidata, OpenStreetMap (Nominatim), Overture. Một nguồn chỉ được tính là "tìm thấy" khi tên giống ≥ 0,85 (Overture ≥ 0,9) và tọa độ nằm trong vùng.

| Nhóm | Đề xuất | Số điểm |
|---|---|---|
| bi_loai | can_xem_tay | 121 |
| bi_loai | giu_loai | 120 |
| bi_loai | khoi_phuc | 30 |
| moi_3_vung | can_xem_tay | 9 |
| moi_3_vung | chua_xac_nhan | 5 |
| moi_3_vung | xac_nhan | 12 |

Chi tiết từng điểm (nguồn tìm thấy, mã Wikidata / OSM, tọa độ đề xuất): `data_vn/toan_quoc/ra_soat_dia_diem.csv`.
Các điểm `can_xem_tay` và `chua_xac_nhan` cần người kiểm tra.
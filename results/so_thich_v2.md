# Hiểu sở thích v2 – đánh giá trên câu người dùng độc lập

**Bộ câu độc lập:** câu người dùng từ HuggingFace `MartinDang/travel-dataset-chatbot` (viết độc lập với đồ án), lọc câu có từ chỉ sở thích, lấy mẫu ngẫu nhiên; một người gán nhãn **trước khi chạy mô hình** theo quy tắc ghi trong tệp (gồm cả câu không có sở thích – câu hỏi thủ tục / thông tin – để đo việc *bịa* sở thích).

**Quy trình:** đợt 1 (160 câu) dùng phát triển bộ từ khóa và chọn tham số; mã nguồn `so_thich_v2.py` được **đóng băng** (md5) trước khi lấy đợt 2. Lần thử đầu chọn tham số chỉ trên câu chatbot → đợt 2 (TEST2) tốt nhưng câu chuyến đi tụt (91,5 % → 70,2 %), nên chọn lại trên **hai miền** (160 câu chatbot + 71 câu chuyến đi), đóng băng tham số, rồi mới lấy và gán nhãn **TEST3** (120 câu) – phép thử sạch cho cấu hình cuối.

Tham số chọn: `{'w_tk': 1.0, 'w_dd': 0.0, 'w_ml': 0.0, 'chan': 0.5, 'nguong': 0.4, 'K': 10, 'tau_them': 0.75}` (DEV chatbot 0.812 so với cũ 0.431; DEV chuyến đi 0.930 so với cũ 0.915).

Chỉ số: *đúng* = tập sở thích trùng hoàn toàn nhãn; *tỉ lệ bịa* = câu không có sở thích mà đoán ra sở thích; F1 vi mô; chênh = (đúng của cách) − (đúng của bộ cũ), bootstrap ghép cặp theo câu, KTC 95 %.

## TEST3 – 120 câu chatbot, sạch (báo cáo chính) (n = 120)

| cach | dung | dung_cau_co_so_thich | ti_le_bia | F1 | chenh |
|---|---|---|---|---|---|
| Bộ hiểu câu cũ (hieu_cau_ml) | 0.500 | 0.385 | 0.444 | 0.426 | – |
| Hiểu sở thích v2 | 0.667 | 0.949 | 0.469 | 0.632 | +0.167 [+0.067; +0.267]* |
| v2 bỏ đối chiếu địa điểm | 0.667 | 0.949 | 0.469 | 0.632 | +0.167 [+0.067; +0.258]* |
| v2 bỏ từ khóa | 0.533 | 0.077 | 0.247 | 0.104 | +0.033 [-0.058; +0.117] |
| v2 bỏ mô hình cũ | 0.667 | 0.949 | 0.469 | 0.632 | +0.167 [+0.067; +0.267]* |
| v2 bỏ chặn câu hỏi thủ tục | 0.642 | 0.949 | 0.506 | 0.611 | +0.142 [+0.033; +0.250]* |

## TEST2 – 120 câu chatbot (đã nhìn 1 lần ở lần thử đầu) (n = 120)

| cach | dung | dung_cau_co_so_thich | ti_le_bia | F1 | chenh |
|---|---|---|---|---|---|
| Bộ hiểu câu cũ (hieu_cau_ml) | 0.475 | 0.521 | 0.556 | 0.514 | – |
| Hiểu sở thích v2 | 0.683 | 0.896 | 0.458 | 0.671 | +0.208 [+0.108; +0.308]* |

## cau_thu_moi.json – 30 câu chuyến đi (n = 30)

| cach | dung | dung_cau_co_so_thich | ti_le_bia | F1 | chenh |
|---|---|---|---|---|---|
| Bộ hiểu câu cũ (hieu_cau_ml) | 0.633 | 0.633 | nan | 0.826 | – |
| Hiểu sở thích v2 | 0.767 | 0.767 | nan | 0.900 | +0.133 [-0.033; +0.300] |

## Ví dụ giải thích (TEST3)

- “Xin chào, tôi muốn hỏi về thông tin thời gian di chuyển đến Hồ Tà Đùng, Đắk Nông.” → **Thiên nhiên & cảnh quan** (nhãn: Thiên nhiên & cảnh quan); Thiên nhiên & cảnh quan 1.00: từ khóa “hồ”, giống: Đồng Sến Farmstays - Camping - Sinh Thái Hồ Dầu Tiếng, Phan Thiết Beach House, H
- “Tôi muốn biết thêm thông tin về ẩm thực trong tour này” → **Ẩm thực** (nhãn: Ẩm thực); Ẩm thực 1.00: từ khóa “ẩm thực”, mô hình hiểu câu
- “Con tôi năm nay 10 tuổi và bé rất thích các hoạt động ngoài trời và khám phá thiên nhiên.” → **Thiên nhiên & cảnh quan** (nhãn: Thiên nhiên & cảnh quan); Thiên nhiên & cảnh quan 1.00: từ khóa “ngoài trời”, giống: Giay Dan Tuong San Go Minh Bao, Động Thiên Hà, Story Beach Club, Đồng Sến Farmst
- “Tôi muốn biết thời gian tự do tham quan tại Đồi Cát Vàng là bao lâu?” → **Thiên nhiên & cảnh quan** (nhãn: Thiên nhiên & cảnh quan); Thiên nhiên & cảnh quan 1.00: từ khóa “đồi”, giống: Golden Bay Bãi Dài, Thung lũng vàng
- “Tôi muốn biết các hoạt động giải trí và mua sắm gần Prince Smart Inn Ebisu?” → **Mua sắm, Giải trí về đêm** (nhãn: Giải trí về đêm, Mua sắm); Mua sắm 1.00: từ khóa “mua sắm”, giống: Chợ Hội An, Night Market Vung Tau, Chợ Vinhomes Central Park, Chợ Cái Dăm, Chợ X; Giải trí về đêm 1.00: từ khóa “giải trí”
- “Tôi muốn biết thêm thông tin về các hoạt động giải trí dành cho trẻ em trong tour du lịch ” → **Giải trí về đêm** (nhãn: Giải trí về đêm); Giải trí về đêm 1.00: từ khóa “giải trí”, giống: Làng Cù Lần, Làng Chài Hàm Ninh

**Hạn chế:** một người gán nhãn; câu chatbot ngắn, khác câu mô tả cả chuyến đi; nhóm “Giải trí về đêm” dùng cho mọi hoạt động giải trí (đúng cách app ánh xạ nhóm).

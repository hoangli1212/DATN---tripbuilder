# Gán thẻ chi tiết cho địa điểm bằng học máy (bộ toàn quốc)

Nhãn huấn luyện lấy từ loại hình **có cấu trúc** của OSM và Overture, độc lập với văn bản.
Đặc trưng là văn bản: tên, câu mô tả tour (tập train), phần mở đầu Wikipedia; biểu diễn bằng TF-IDF.
Mô hình: Logistic Regression một-chống-phần-còn-lại. Đánh giá: kiểm định chéo 5 phần (phân tầng) trên các điểm có nhãn.
Mốc so sánh: luật ánh xạ từ 8 nhóm thô sang thẻ.

- Số điểm có nhãn cấu trúc: 825
- **Macro-F1: mô hình 0.695 – luật 8 nhóm 0.487**
- Micro-F1: mô hình 0.784 – luật 8 nhóm 0.693

                 the  so_diem_co_nhan  f1_mo_hinh  f1_luat_8_nhom  nguong
           Biển, đảo               84       0.808           0.000    0.65
            Núi, đèo               45       0.644           0.376    0.60
     Thác, hang động               12       0.647           0.000    0.25
            Sông, hồ               38       0.625           0.000    0.50
            Tâm linh              159       0.903           0.903    0.30
    Lịch sử, di tích              270       0.850           0.853    0.85
Bảo tàng, nghệ thuật               86       0.763           0.763    0.80
        Chợ, mua sắm               41       0.860           0.860    0.10
            Vui chơi               37       0.788           0.788    0.65
Công viên, sinh thái               48       0.623           0.557    0.40
           Ngắm cảnh               10       0.000           0.000    0.10
     Cầu, công trình               43       0.835           0.743    0.85

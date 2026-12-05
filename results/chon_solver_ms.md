# Giới hạn thời gian bộ giải / ngày – chọn trên B, kiểm trên C

Tạo bởi `train/danh_gia_app/chon_solver_ms.py` (quy tắc đặt trước trong docstring). Chế độ ứng dụng (giới hạn thời gian, không tất định), chiến lược mặc định chia_lai, chạy tuần tự. `giong_het` = tỷ lệ yêu cầu ra lịch giống hệt mốc 500 ms; `ms500_lan2` = chạy lại 500 ms (nhiễu nền).

## Tập B

| muc | n | thuong | d_thuong | d_lo | d_hi | giong_het | giong_tour | d_giong_tour | phu_phai_di | d_phu_phai_di | diem_ngay | d_diem_ngay | km_tong | d_km_tong | giay |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ms500 | 108 | 11.748 | 0.000 | 0.000 | 0.000 | 1.000 | 0.417 | +0.000 [+0.000; +0.000] | 0.885 | +0.000 [+0.000; +0.000] | 4.898 | +0.000 [+0.000; +0.000] | 87.414 | +0.000 [+0.000; +0.000] | 2.719 |
| ms500_lan2 | 108 | 11.753 | 0.004 | -0.021 | 0.026 | 0.954 | 0.418 | +0.001 [-0.003; +0.005] | 0.885 | +0.000 [+0.000; +0.000] | 4.901 | +0.003 [-0.011; +0.017] | 87.110 | -0.304 [-0.984; +0.063] | 2.665 |
| ms350 | 108 | 11.741 | -0.008 | -0.037 | 0.012 | 0.917 | 0.420 | +0.003 [-0.002; +0.008] | 0.885 | +0.000 [+0.000; +0.000] | 4.886 | -0.012 [-0.034; +0.000] | 86.951 | -0.462 [-1.283; +0.095] | 2.276 |
| ms250 | 108 | 11.732 | -0.016 | -0.063 | 0.028 | 0.833 | 0.418 | +0.001 [-0.005; +0.007] | 0.889 | +0.004 [-0.005; +0.012] | 4.877 | -0.022 [-0.046; -0.003]* | 86.765 | -0.649 [-1.717; +0.298] | 2.010 |
| ms150 | 108 | 11.721 | -0.028 | -0.084 | 0.022 | 0.769 | 0.419 | +0.002 [-0.005; +0.008] | 0.890 | +0.005 [-0.003; +0.013] | 4.864 | -0.034 [-0.065; -0.008]* | 87.410 | -0.003 [-1.271; +1.344] | 1.627 |

Nhiễu nền 500 vs 500: giống hệt 0.954. Hợp lệ: ['ms500']. **Chọn: ms500**.

**Kết luận:** giữ 500 ms (350 ms giảm tổng thưởng 0,0075 > ngưỡng 0,005; 250 / 150 ms giảm số điểm / ngày có ý nghĩa). Không
kiểm trên C vì không đổi cấu hình. Chạy tuần tự, lịch mặc định (chia_lai) trên B mất **2,7 giây / lịch** – các số 5–6 giây
trước đây đo khi 3 tiến trình tranh CPU.

## Tăng tốc không đổi kết quả (đã áp dụng)

- Chỉ lập lại các ngày khi bài toán nhiều xe ước tính giảm ≥ 3 % km và cách chia khác cách hiện tại (`NGUONG_CHIA_LAI`):
  kiểm trên B ở chế độ tất định – **108/108 lịch giống hệt**, mọi chỉ số chênh 0, nhanh hơn 1,2 giây / lịch (6,4 → 5,2).
- Bài toán nhiều xe 1 000 → 300 ms (`CHIA_LAI_MS`); ngày đã giao sẵn tập điểm giải với 250 ms (`SOLVER_MS_GIAO`) – chỉ ảnh
  hưởng chế độ ứng dụng; đo trên 6 vùng × 3 ngày: lịch thường 5,8 → 4,6 giây, bật “ít di chuyển” 13,3 → 9,5 giây (đo khi
  máy đang chạy tác vụ khác).


# Chọn cấu hình bộ giải OR-Tools trên tập B

48 yêu cầu tập B (`danh_gia_thuc_te.py --tap B --ms ... --dat META=...,CHIEN_LUOC_DAU=...`). Tổng thưởng = hàm mục tiêu của bộ lập lịch (cộng các ngày); Δ ghép cặp so với cấu hình cũ 1500 ms + GLS + PATH_CHEAPEST_ARC (* = KTC 95% không chứa 0). Chạy 3 tiến trình song song.

| Cấu hình (ms_meta_lời giải đầu) | Tổng thưởng | Δ thưởng ghép cặp | Giống tour | Phủ phải đi | Km giữa điểm | Giây / yêu cầu |
|---|---|---|---|---|---|---|
| 500_GUIDED_LOCAL_SEARCH_PARALLEL_CHEAPEST_INSERTION | 13.191 | +0.060* [+0.013; +0.119] | 0.546 | 0.829 | 23.7 | 3.8 |
| 1000_GUIDED_LOCAL_SEARCH_PARALLEL_CHEAPEST_INSERTION | 13.179 | +0.049* [+0.002; +0.108] | 0.544 | 0.829 | 23.7 | 6.9 |
| 1500_GUIDED_LOCAL_SEARCH_PARALLEL_CHEAPEST_INSERTION | 13.179 | +0.049* [+0.002; +0.108] | 0.544 | 0.829 | 23.7 | 10.1 |
| 1500_SIMULATED_ANNEALING_PATH_CHEAPEST_ARC | 13.145 | +0.014 [-0.032; +0.062] | 0.522 | 0.829 | 22.5 | 10.2 |
| 3000_SIMULATED_ANNEALING_PATH_CHEAPEST_ARC | 13.145 | +0.014 [-0.032; +0.062] | 0.522 | 0.829 | 22.5 | 19.6 |
| 500_SIMULATED_ANNEALING_PATH_CHEAPEST_ARC | 13.145 | +0.014 [-0.032; +0.062] | 0.522 | 0.829 | 22.5 | 3.8 |
| 1000_SIMULATED_ANNEALING_PATH_CHEAPEST_ARC | 13.145 | +0.014 [-0.032; +0.062] | 0.522 | 0.829 | 22.5 | 7.0 |
| 3000_GUIDED_LOCAL_SEARCH_PATH_CHEAPEST_ARC | 13.132 | +0.001 [+0.000; +0.004] | 0.540 | 0.829 | 23.7 | 19.6 |
| 500_TABU_SEARCH_PATH_CHEAPEST_ARC | 13.131 | +0.001 [-0.040; +0.043] | 0.538 | 0.829 | 22.8 | 3.8 |
| 1500_GUIDED_LOCAL_SEARCH_SAVINGS | 13.130 | +0.000 [+0.000; +0.000] | 0.540 | 0.829 | 23.5 | 10.1 |
| 1000_GUIDED_LOCAL_SEARCH_PATH_CHEAPEST_ARC | 13.130 | +0.000 [+0.000; +0.000] | 0.540 | 0.829 | 23.5 | 7.0 |
| 1500_GUIDED_LOCAL_SEARCH_PATH_CHEAPEST_ARC | 13.130 | +0.000 [+0.000; +0.000] | 0.540 | 0.829 | 23.5 | 10.1 |
| 500_GUIDED_LOCAL_SEARCH_PATH_CHEAPEST_ARC | 13.130 | +0.000 [+0.000; +0.000] | 0.540 | 0.829 | 23.5 | 3.8 |
| 1000_TABU_SEARCH_PATH_CHEAPEST_ARC | 13.108 | -0.022* [-0.053; -0.001] | 0.538 | 0.829 | 22.8 | 7.0 |
| 3000_TABU_SEARCH_PATH_CHEAPEST_ARC | 13.108 | -0.022* [-0.053; -0.001] | 0.538 | 0.829 | 22.8 | 19.6 |
| 1500_TABU_SEARCH_PATH_CHEAPEST_ARC | 13.108 | -0.022* [-0.053; -0.001] | 0.538 | 0.829 | 22.8 | 10.1 |

**Chọn: 500 ms + GUIDED_LOCAL_SEARCH + PARALLEL_CHEAPEST_INSERTION**: thưởng cao nhất (+0,06*), giống tour cao nhất, nhanh hơn 2,7 lần. GLS hội tụ trước 500 ms (500/1000/1500/3000 ms cho cùng lời giải); SIMULATED_ANNEALING làm giống tour giảm (0,522); TABU_SEARCH thưởng thấp hơn.

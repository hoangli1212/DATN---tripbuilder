# Tìm điểm đến theo câu (trang Khám phá) – đánh giá

Tập đánh giá: **câu mô tả thật trong tour** của các công ty (`cau_mo_ta.jsonl`, đã che tên địa điểm; bỏ thêm tên vùng / tỉnh / bí danh để không lộ đáp án; ≥ 5 từ; bỏ trùng; **bỏ câu gần trùng câu train** (cos TF-IDF > 0.8 – đoạn văn mẫu công ty dùng lại giữa các tour, nếu giữ sẽ thiên vị khớp từ). Đáp án = vùng của địa điểm mà câu nói tới. Tài liệu địa điểm của app chỉ chứa câu tập train → val / test không rò rỉ. Ứng viên: 32 vùng app.

- **Chọn và báo cáo trên câu ngắn 5–8 từ** (gần câu người dùng gõ): val 323, test 362 (bootstrap theo 189 nhóm tour). Lý do: chọn trên mọi độ dài cho a = 0.7, K = 1 – thắng trên câu tour dài nhưng xếp **Sa Pa đầu tiên cho “tôi muốn đi biển”** (kiểm tra bằng mắt) vì câu tour dài nhiều tên riêng → ưu tiên khớp từ.
- Ví dụ truy vấn: “chiều trên đường đoàn ghé tham quan” · “chiều đoàn lên đường đi khám phá” · “sau bữa trưa quý khách khám phá” · “kiến trúc khmer đặc trưng tại”

## Lưới trên val (8 tốt nhất theo MRR)

| a | K | LAM | Hit1 | Hit6 | MRR |
|---|---|---|---|---|---|
| 0.700 | 1 | 0.500 | 0.387 | 0.687 | 0.512 |
| 0.700 | 1 | 0.100 | 0.381 | 0.669 | 0.506 |
| 0.700 | 1 | 1.000 | 0.378 | 0.681 | 0.505 |
| 0.500 | 1 | 0.500 | 0.381 | 0.681 | 0.505 |
| 0.700 | 1 | 0.000 | 0.381 | 0.669 | 0.504 |
| 0.700 | 1 | 0.250 | 0.372 | 0.697 | 0.503 |
| 0.500 | 1 | 1.000 | 0.378 | 0.684 | 0.503 |
| 0.500 | 1 | 0.250 | 0.378 | 0.663 | 0.502 |

## Kết quả trên test (báo cáo một lần)

| cach | Hit1 | Hit6 | MRR |
|---|---|---|---|
| **Đã chọn trên val** (a=0.7, K=1, λ=0.5) | 0.298 | 0.652 | 0.443 |
| App trước đây (a=0.7, K=3, λ=0) | 0.301 | 0.669 | 0.452 |
| Chỉ e5 (a=1, K=3, λ=0) | 0.265 | 0.635 | 0.418 |
| Chỉ TF-IDF (a=0, K=3, λ=0) | 0.287 | 0.591 | 0.418 |
| Chỉ phổ biến vùng | 0.052 | 0.409 | 0.214 |
| Ngẫu nhiên | 0.025 | 0.185 | 0.121 |

Chênh MRR của cấu hình đã chọn (KTC 95 %):

- so với App trước đây (a=0.7, K=3, λ=0): -0.009 [-0.027; +0.010]
- so với Chỉ e5 (a=1, K=3, λ=0): +0.025 [-0.006; +0.056]
- so với Chỉ TF-IDF (a=0, K=3, λ=0): +0.025 [+0.002; +0.045] *
- so với Chỉ phổ biến vùng: +0.229 [+0.183; +0.269] *
- so với Ngẫu nhiên: +0.322 [+0.276; +0.369] *

## Tham khảo: test mọi độ dài câu

| cach | MRR_test_moi_do_dai |
|---|---|
| đã chọn trên câu ngắn {'a': 0.7, 'k': 1, 'lam': 0.5} | 0.646 |
| chọn trên mọi độ dài {'a': 0.7, 'k': 1, 'lam': 0.5} | 0.646 |
| app trước đây a=0.7, K=3, λ=0 | 0.638 |

## Quyết định

**Giữ cấu hình app** (a = 0.7, K = 3, λ = 0): cấu hình chọn trên val không hơn có ý nghĩa trên câu ngắn, còn cấu hình thắng trên câu dài làm hỏng câu ý định (“tôi muốn đi biển” → Sa Pa). Cấu hình app hơn rõ chỉ e5, phổ biến và ngẫu nhiên; ngang chỉ TF-IDF trên câu ngắn. Cần **câu người dùng thật có nhãn** để chọn tiếp.

Hạn chế: câu tour là câu **mô tả hoạt động** do công ty viết, không phải câu người dùng gõ (“tôi muốn đi biển”); nhiều câu nói về hậu cần (đón khách, ăn tối) → khó với mọi cách; app tách câu nhiều vế và tìm theo từng vế, ở đây dùng nguyên câu.
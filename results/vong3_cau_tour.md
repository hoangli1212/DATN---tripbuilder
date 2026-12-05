# Câu mô tả tour: 15 mô hình nhúng (CHƯA ĐO SẠCH)

3634 câu tour test, 33 vùng; xếp hạng trong vùng của câu; mọi mô hình + TF-IDF với trọng số a chọn trên val. Δ MRR so với PhoBERT ba vùng (bản cũ), KTC 95 % bootstrap ghép cặp 2.000 lần.

| Mô hình | a | MRR | R@1 | R@5 | R@10 | Δ MRR (KTC 95 %) |
|---|---|---|---|---|---|---|
| multilingual-e5 tinh chỉnh | 1,0 | 0,741 | 0,630 | 0,881 | 0,934 | +0.045 [+0.035; +0.055] * |
| Halong tinh chỉnh | 1,0 | 0,738 | 0,624 | 0,879 | 0,933 | +0.042 [+0.032; +0.052] * |
| PhoBERT 3 vùng + tinh chỉnh toàn quốc | 1,0 | 0,734 | 0,618 | 0,879 | 0,935 | +0.038 [+0.027; +0.048] * |
| PhoBERT bkai tinh chỉnh | 1,0 | 0,734 | 0,620 | 0,878 | 0,934 | +0.038 [+0.028; +0.048] * |
| dangvantuan tinh chỉnh | 1,0 | 0,730 | 0,614 | 0,869 | 0,928 | +0.033 [+0.023; +0.044] * |
| gte-multilingual tinh chỉnh | 1,0 | 0,727 | 0,609 | 0,878 | 0,934 | +0.031 [+0.021; +0.041] * |
| bge-m3 | 1,0 | 0,698 | 0,577 | 0,852 | 0,916 | +0.002 [-0.008; +0.012] |
| PhoBERT tinh chỉnh 3 vùng (mô hình chính) | 0,8 | 0,696 | 0,551 | 0,881 | 0,930 | +0.000 [+0.000; +0.000] |
| PhoBERT gốc bkai | 0,8 | 0,696 | 0,552 | 0,875 | 0,931 | -0.001 [-0.007; +0.006] |
| AITeamVN Embedding v1 | 1,0 | 0,692 | 0,575 | 0,838 | 0,912 | -0.004 [-0.015; +0.006] |
| Halong embedding | 0,8 | 0,690 | 0,547 | 0,863 | 0,919 | -0.006 [-0.014; +0.001] |
| multilingual-e5-base | 0,7 | 0,688 | 0,546 | 0,870 | 0,927 | -0.008 [-0.015; -0.000] * |
| AITeamVN Embedding v2 | 0,8 | 0,688 | 0,548 | 0,863 | 0,921 | -0.008 [-0.016; -0.000] * |
| gte-multilingual-base | 0,8 | 0,684 | 0,542 | 0,860 | 0,919 | -0.012 [-0.019; -0.004] * |
| dangvantuan vietnamese-embedding | 0,7 | 0,681 | 0,536 | 0,869 | 0,929 | -0.015 [-0.023; -0.008] * |
| Chỉ TF-IDF | 0,0 | 0,641 | 0,487 | 0,842 | 0,913 | -0.055 [-0.063; -0.047] * |
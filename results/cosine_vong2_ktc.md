# Hướng 2 – vòng 2: so sánh mô hình nhúng câu, KTC 95 % so với mô hình chính (CHƯA ĐO SẠCH)

Chạy 14/11/2026, **sau** khi tập test đã đóng băng và đã xem kết quả vòng 1 → chưa đo sạch, chỉ dùng mô tả. Trọng số TF-IDF chọn trên dev người dùng / val tour; test: 80 câu người dùng (nDCG@5), 3634 câu tour (MRR). Δ = mô hình − A (cả hai + TF-IDF), bootstrap ghép cặp 2000 lần.
Mốc chỉ TF-IDF: nDCG@5 0.4984, MRR tour 0.6410. C và e5-tq: số vòng 1 (`cosine_so_sanh_mo_hinh.md`), mô hình đã xóa nên không có KTC.

         ma                                   mo_hinh       loai  a_user  a_tour  nDCG5_user  nDCG5_user_tfidf  d_user  d_user_lo  d_user_hi  MRR_tour  MRR_tour_tfidf  d_tour  d_tour_lo  d_tour_hi
          A PhoBERT tinh chỉnh 3 vùng (mô hình chính)      chinh     0.8     0.8      0.5569            0.6076  0.0000     0.0000     0.0000    0.6517          0.6961  0.0000     0.0000     0.0000
  halong-tq                         Halong tinh chỉnh tinh_chinh     0.3     1.0      0.5052            0.5299 -0.0778    -0.1312    -0.0271    0.7295          0.7295  0.0334     0.0239     0.0433
     gte-tq               gte-multilingual tinh chỉnh tinh_chinh     0.8     1.0      0.5322            0.5786 -0.0291    -0.0978     0.0361    0.7213          0.7213  0.0252     0.0155     0.0351
   gte-tq10   gte-multilingual tinh chỉnh (≤10 epoch) tinh_chinh     0.7     1.0      0.5258            0.5835 -0.0241    -0.0861     0.0355    0.7351          0.7351  0.0390     0.0281     0.0496
       bkai                          PhoBERT gốc bkai  zero_shot     0.8     0.8      0.5103            0.5838 -0.0238    -0.0787     0.0298    0.6786          0.6956 -0.0005    -0.0072     0.0062
dvt-phobert          dangvantuan vietnamese-embedding  zero_shot     0.8     0.7      0.5029            0.5814 -0.0262    -0.0867     0.0288    0.6697          0.6808 -0.0154    -0.0225    -0.0076
     halong                          Halong embedding  zero_shot     0.4     0.8      0.4920            0.5523 -0.0553    -0.1189     0.0098    0.6919          0.6898 -0.0063    -0.0140     0.0014
        gte                     gte-multilingual-base  zero_shot     0.8     0.8      0.4693            0.5705 -0.0371    -0.1089     0.0350    0.6830          0.6844 -0.0117    -0.0193    -0.0037
         e5                      multilingual-e5-base  zero_shot     0.7     0.7      0.4693            0.5729 -0.0347    -0.1016     0.0342    0.6824          0.6885 -0.0077    -0.0150    -0.0003
     bge-m3                                    bge-m3  zero_shot     0.7     1.0      0.4644            0.5780 -0.0297    -0.0930     0.0344    0.6981          0.6981  0.0020    -0.0077     0.0124
   AITeamVN                     AITeamVN Embedding v1  zero_shot     0.5     1.0      0.4112            0.5595 -0.0481    -0.1141     0.0130    0.6921          0.6921 -0.0040    -0.0145     0.0060
AITeamVN-v2                     AITeamVN Embedding v2  zero_shot     0.5     0.8      0.4171            0.5585 -0.0491    -0.1146     0.0141    0.6886          0.6881 -0.0080    -0.0157    -0.0004

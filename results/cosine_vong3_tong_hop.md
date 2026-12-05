# Hướng 2 – vòng 3: thêm câu tổng hợp toàn quốc (CHƯA ĐO SẠCH)

Chạy 15/11/2026, sau khi tập test đã đóng băng → chưa đo sạch, chỉ dùng mô tả.
Câu tổng hợp (Claude viết, **không phải người thật**), 30 vùng (bỏ 3 vùng app): train 171 / dev 69 / test 103 câu, chia theo địa điểm đích. Người thật: 80 câu test 3 vùng. Tour: 3634 câu test.
Cột user / tong / tour = nDCG@5 người thật, nDCG@5 tổng hợp, MRR tour (mọi mô hình + TF-IDF, trọng số chọn trên dev); *_goc = không TF-IDF; d_* = chênh so với A, KTC 95 % bootstrap ghép cặp 2000 lần.
Mốc chỉ TF-IDF: user 0.4984, tong 0.6424, tour 0.6410.

         ma                                   mo_hinh       loai  user_a  user_goc   user  d_user  d_user_lo  d_user_hi  tour_a  tour_goc   tour  d_tour  d_tour_lo  d_tour_hi  tong_a  tong_goc   tong  d_tong  d_tong_lo  d_tong_hi
          A PhoBERT tinh chỉnh 3 vùng (mô hình chính)      chinh     0.8    0.5569 0.6076  0.0000     0.0000     0.0000     0.8    0.6517 0.6961  0.0000     0.0000     0.0000     0.9    0.7156 0.7653  0.0000     0.0000     0.0000
       A-tq     PhoBERT 3 vùng + tinh chỉnh toàn quốc tinh_chinh     0.8    0.5443 0.6162  0.0086    -0.0363     0.0521     1.0    0.7340 0.7340  0.0379     0.0275     0.0480     0.9    0.7623 0.7885  0.0232    -0.0064     0.0529
    bkai-tq                   PhoBERT bkai tinh chỉnh tinh_chinh     0.9    0.5390 0.5559 -0.0518    -0.1163     0.0076     1.0    0.7339 0.7339  0.0377     0.0276     0.0475     0.9    0.7669 0.7793  0.0140    -0.0231     0.0512
     dvt-tq                    dangvantuan tinh chỉnh tinh_chinh     0.7    0.4576 0.5909 -0.0168    -0.0718     0.0321     1.0    0.7296 0.7296  0.0335     0.0229     0.0440     0.9    0.7448 0.7623 -0.0030    -0.0412     0.0352
      e5-tq                multilingual-e5 tinh chỉnh tinh_chinh     0.7    0.5947 0.6178  0.0102    -0.0521     0.0723     1.0    0.7414 0.7414  0.0453     0.0349     0.0550     1.0    0.7709 0.7709  0.0056    -0.0467     0.0581
     gte-tq               gte-multilingual tinh chỉnh tinh_chinh     0.7    0.5142 0.5703 -0.0373    -0.1061     0.0284     1.0    0.7275 0.7275  0.0314     0.0210     0.0411     0.9    0.7536 0.7641 -0.0012    -0.0357     0.0365
  halong-tq                         Halong tinh chỉnh tinh_chinh     0.7    0.5632 0.6014 -0.0062    -0.0677     0.0529     1.0    0.7382 0.7382  0.0421     0.0322     0.0519     0.8    0.7550 0.7384 -0.0269    -0.0665     0.0111
       bkai                          PhoBERT gốc bkai  zero_shot     0.8    0.5103 0.5838 -0.0238    -0.0787     0.0298     0.8    0.6786 0.6956 -0.0005    -0.0072     0.0062     0.8    0.7532 0.7559 -0.0094    -0.0461     0.0285
dvt-phobert          dangvantuan vietnamese-embedding  zero_shot     0.8    0.5029 0.5814 -0.0262    -0.0867     0.0288     0.7    0.6699 0.6808 -0.0154    -0.0225    -0.0076     0.9    0.7525 0.7593 -0.0060    -0.0493     0.0371
         e5                      multilingual-e5-base  zero_shot     0.7    0.4693 0.5729 -0.0347    -0.1016     0.0342     0.7    0.6824 0.6885 -0.0077    -0.0150    -0.0003     0.9    0.7119 0.7186 -0.0467    -0.0923    -0.0031
        gte                     gte-multilingual-base  zero_shot     0.8    0.4693 0.5705 -0.0371    -0.1089     0.0350     0.8    0.6830 0.6844 -0.0117    -0.0193    -0.0037     0.8    0.6786 0.7075 -0.0578    -0.1031    -0.0147
     halong                          Halong embedding  zero_shot     0.4    0.4920 0.5523 -0.0553    -0.1189     0.0098     0.8    0.6919 0.6898 -0.0063    -0.0140     0.0014     0.7    0.7073 0.7102 -0.0551    -0.0950    -0.0143
     bge-m3                                    bge-m3  zero_shot     0.7    0.4644 0.5780 -0.0297    -0.0930     0.0344     1.0    0.6981 0.6981  0.0020    -0.0077     0.0124     0.9    0.6914 0.7377 -0.0276    -0.0748     0.0197
   AITeamVN                     AITeamVN Embedding v1  zero_shot     0.5    0.4112 0.5595 -0.0481    -0.1141     0.0130     1.0    0.6921 0.6921 -0.0040    -0.0145     0.0060     0.8    0.6535 0.6970 -0.0683    -0.1143    -0.0213
AITeamVN-v2                     AITeamVN Embedding v2  zero_shot     0.5    0.4171 0.5585 -0.0491    -0.1146     0.0141     0.8    0.6886 0.6881 -0.0080    -0.0157    -0.0004     0.9    0.6868 0.7350 -0.0303    -0.0758     0.0156

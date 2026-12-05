# Lập lịch với điểm gợi ý ĐỘNG (LightGBM chấm lại sau mỗi điểm đã chọn)

Cùng thí nghiệm với `lap_lich_toan_quoc.md`: 820 ngày thật tập C (≥ 3 điểm), biết điểm đầu và số điểm. W chọn trên 400 ngày tập B. Sau khi chọn tập điểm, OR-Tools sắp lại thứ tự để giảm km.

W chọn: {'tham lam dong': 0.1, 'chum dong': 0.1, 'OR-Tools cuon': 0.2}

## Kết quả trên C

                cach  jaccard  do_phu   km      jaccard_so_pho_bien jaccard_so_LightGBM_tinh
    LightGBM tuan tu    0.358   0.451 63.7 +0.102 [+0.080; +0.123]* +0.032 [+0.015; +0.050]*
       tham lam dong    0.351   0.447 51.4 +0.095 [+0.074; +0.116]* +0.026 [+0.009; +0.042]*
           chum dong    0.343   0.435 50.5 +0.087 [+0.066; +0.108]* +0.018 [+0.002; +0.035]*
            LightGBM    0.326   0.437 43.1 +0.069 [+0.050; +0.089]*  +0.000 [+0.000; +0.000]
       OR-Tools cuon    0.293   0.392 45.6 +0.037 [+0.017; +0.056]* -0.033 [-0.046; -0.019]*
              Markov    0.289   0.399 84.8 +0.033 [+0.014; +0.053]* -0.037 [-0.050; -0.023]*
LightGBM + cung ngay    0.288   0.384 85.9 +0.032 [+0.008; +0.052]* -0.038 [-0.054; -0.022]*
            pho bien    0.256   0.344 26.0  +0.000 [+0.000; +0.000] -0.069 [-0.088; -0.050]*
    cung ngay (NPMI)    0.229   0.303 94.2 -0.027 [-0.051; -0.004]* -0.097 [-0.116; -0.078]*

## Chọn W trên B

         cach   W  jaccard_B
tham lam dong 0.0     0.3253
tham lam dong 0.1     0.3301
tham lam dong 0.2     0.3155
tham lam dong 0.5     0.2791
tham lam dong 1.0     0.2633
tham lam dong 2.0     0.2367
    chum dong 0.0     0.3253
    chum dong 0.1     0.3259
    chum dong 0.2     0.3016
    chum dong 0.5     0.2828
    chum dong 1.0     0.2714
    chum dong 2.0     0.2361
OR-Tools cuon 0.0     0.2586
OR-Tools cuon 0.2     0.2665
OR-Tools cuon 1.0     0.2530

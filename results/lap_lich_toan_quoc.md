# Ablation với bộ lập lịch – bộ dữ liệu toàn quốc

Thí nghiệm: với **mỗi ngày đi thật có ≥ 3 điểm**, biết điểm đầu và số điểm n, bộ lập lịch OR-Tools chọn và xếp n−1 điểm còn lại trong vùng (cân bằng điểm thưởng và thời gian đi lại theo đường bộ OSRM). So với ngày thật.
- Trọng số đi lại W chọn trên B (400 ngày, lưới [0.0, 0.002, 0.005, 0.01, 0.02, 0.05]); **báo cáo một lần trên C (820 ngày)**.
- Ứng viên: 60 điểm thưởng cao nhất + mọi điểm trong 1 km quanh điểm đầu; OR-Tools 300 ms / ngày.
- Ma trận cùng ngày toàn quốc: NPMI co rút (K = 2) học từ 4401 ngày tập A; lưu `models/cung_ngay_toan_quoc.npz`.
- Chênh lệch so với 'phổ biến' kèm khoảng tin cậy 95% bootstrap ghép cặp; * = khoảng không chứa 0.

## Kết quả trên C

                cach      W  so_ngay  jaccard            jaccard_chenh  do_phu             do_phu_chenh     km                    km_chenh
            pho bien   0.01      820    0.256  +0.000 [+0.000; +0.000]   0.344  +0.000 [+0.000; +0.000] 25.994     +0.000 [+0.000; +0.000]
              Markov    0.0      820    0.289 +0.033 [+0.013; +0.052]*   0.399 +0.055 [+0.034; +0.077]* 84.787 +58.793 [+50.372; +68.737]*
    cung ngay (NPMI)    0.0      820    0.229 -0.027 [-0.050; -0.003]*   0.303 -0.041 [-0.069; -0.013]* 94.191 +68.197 [+58.378; +78.680]*
            LightGBM  0.002      820    0.326 +0.069 [+0.050; +0.089]*   0.437 +0.092 [+0.072; +0.113]* 43.053 +17.059 [+14.008; +20.251]*
LightGBM + cung ngay    0.0      820    0.288 +0.032 [+0.011; +0.054]*   0.384 +0.040 [+0.016; +0.065]* 85.863 +59.869 [+50.702; +70.178]*
    LightGBM tuan tu      -      820    0.358 +0.102 [+0.080; +0.123]*   0.451 +0.107 [+0.083; +0.130]* 63.695 +37.701 [+29.282; +47.595]*

## Jaccard theo nguồn

nguon                 commons   tour   yfcc
cach                                       
LightGBM                0.169  0.344  0.187
LightGBM + cung ngay    0.158  0.308  0.139
LightGBM tuan tu        0.130  0.382  0.181
Markov                  0.089  0.308  0.158
cung ngay (NPMI)        0.079  0.248  0.085
pho bien                0.116  0.270  0.159

## Chọn W trên B

cach   LightGBM  LightGBM + cung ngay  Markov  cung ngay (NPMI)  pho bien
W                                                                        
0.000    0.2969                0.2621  0.2757            0.2021    0.2668
0.002    0.3015                0.2597  0.2755            0.1977    0.2712
0.005    0.2965                0.2576  0.2734            0.1948    0.2730
0.010    0.2857                0.2425  0.2525            0.1829    0.2825
0.020    0.2534                0.2152  0.2182            0.1658    0.2528
0.050    0.1938                0.1821  0.1662            0.1331    0.1986

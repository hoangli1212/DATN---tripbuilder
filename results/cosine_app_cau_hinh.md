# Chọn cấu hình hướng 2 cho ứng dụng (đo trong bối cảnh app)

156 địa điểm app, câu tách vế như app; trọng số và b chọn trên 41 câu dev, báo cáo 80 câu test.

                             cau_hinh        trong_so  reranker_b  nDCG@5_dev  P@1_dev  MRR_dev  nDCG@5_test  P@1_test  MRR_test
APP HIEN TAI: A 1 vector D3v + TF-IDF (0.7, 0.0, 0.3)         0.8      0.7464   0.6585   0.7712       0.8334    0.7500    0.8460
                        1 vector, D3v (0.4, 0.4, 0.2)         0.0      0.7257   0.6585   0.7351       0.7791    0.6625    0.7854
             1 vector, D3v + reranker (0.4, 0.4, 0.2)         0.4      0.7434   0.6829   0.7557       0.8440    0.7500    0.8563
                    nhieu vector, D3v (0.2, 0.4, 0.4)         0.0      0.7144   0.6341   0.7356       0.7222    0.6000    0.7357
         nhieu vector, D3v + reranker (0.2, 0.4, 0.4)         0.6      0.7359   0.6585   0.7568       0.7883    0.7250    0.8146
                        1 vector, Dtq (0.3, 0.5, 0.2)         0.0      0.6914   0.6341   0.7179       0.7220    0.6625    0.7564
                    nhieu vector, Dtq (0.4, 0.4, 0.2)         0.0      0.6711   0.6585   0.7299       0.7179    0.6125    0.7414
         nhieu vector, Dtq + reranker (0.4, 0.4, 0.2)         0.4      0.6758   0.6829   0.7513       0.7719    0.6750    0.7920
                       1 vector, Dgop (0.3, 0.5, 0.2)         0.0      0.7192   0.6585   0.7255       0.7730    0.6750    0.7853
            1 vector, Dgop + reranker (0.3, 0.5, 0.2)         0.4      0.7325   0.6829   0.7568       0.8486    0.7625    0.8598
                   nhieu vector, Dgop (0.6, 0.3, 0.1)         0.0      0.7038   0.6341   0.7314       0.7390    0.6125    0.7493
        nhieu vector, Dgop + reranker (0.6, 0.3, 0.1)         0.4      0.7669   0.7073   0.7893       0.8194    0.7375    0.8288

**Chọn theo dev:** nhieu vector, Dgop + reranker, w(A, C, TF-IDF) = (np.float64(0.6), np.float64(0.3), np.float64(0.1)), b = 0.4 → test nDCG@5 0.819

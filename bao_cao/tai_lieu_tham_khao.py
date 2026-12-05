# -*- coding: utf-8 -*-
"""
DANH MUC TAI LIEU THAM KHAO DUNG CHUNG CHO CA DO AN (kieu IEEE: danh so theo thu tu XUAT HIEN LAN DAU trong van ban,
trich dan [n]; ten bai bao trong ngoac kep, ten sach / tap chi / hoi nghi in nghieng; tai lieu truc tuyen ghi duong dan
va ngay truy cap). So [1]-[31] trich o Chuong 1, [32]-[40] them o Chuong 2, [41]-[52] them o muc 1.6 (lap lich), [53]-[55] mo hinh e5, [56]-[60] du bao thoi tiet + tro ly AI (Chuong 3, 20/11/2026). Them tai lieu moi: noi vao CUOI danh sach
va trich dung so do (khong danh so lai cac so da dung).
CHAY (tu thu muc tripbuilder):  python bao_cao/tai_lieu_tham_khao.py  -> bao_cao/Tai_lieu_tham_khao.docx
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_bao_cao_word as W  # noqa: E402

RA = os.path.join(W.HERE, "bao_cao", "Tai_lieu_tham_khao.docx")
TRUY_CAP = "truy cập 13/11/2026"

# Moi muc: chuoi, phan nam giua _..._ in nghieng.
TLTK = [
    "S. J. Russell and P. Norvig, _Artificial Intelligence: A Modern Approach_, 4th ed. Hoboken, NJ, USA: Pearson, 2021.",
    "T. M. Mitchell, _Machine Learning_. New York, NY, USA: McGraw-Hill, 1997.",
    "I. Goodfellow, Y. Bengio, and A. Courville, _Deep Learning_. Cambridge, MA, USA: MIT Press, 2016.",
    "A. Vaswani _et al._, “Attention is all you need,” in _Advances in Neural Information Processing Systems 30 (NIPS)_, "
    "2017, pp. 5998–6008.",
    "J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “BERT: Pre-training of deep bidirectional transformers for language "
    "understanding,” in _Proc. NAACL-HLT_, 2019, pp. 4171–4186.",
    "T.-Y. Liu, “Learning to rank for information retrieval,” _Foundations and Trends in Information Retrieval_, vol. 3, "
    "no. 3, pp. 225–331, 2009.",
    "F. Ricci, L. Rokach, and B. Shapira, Eds., _Recommender Systems Handbook_, 3rd ed. New York, NY, USA: Springer, 2022.",
    "G. Linden, B. Smith, and J. York, “Amazon.com recommendations: Item-to-item collaborative filtering,” _IEEE Internet "
    "Computing_, vol. 7, no. 1, pp. 76–80, 2003.",
    "P. Covington, J. Adams, and E. Sargin, “Deep neural networks for YouTube recommendations,” in _Proc. 10th ACM Conf. "
    "Recommender Systems (RecSys)_, 2016, pp. 191–198.",
    "P. Lops, M. de Gemmis, and G. Semeraro, “Content-based recommender systems: State of the art and trends,” in "
    "_Recommender Systems Handbook_, F. Ricci, L. Rokach, B. Shapira, and P. B. Kantor, Eds. Boston, MA, USA: Springer, "
    "2011, pp. 73–105.",
    "B. Sarwar, G. Karypis, J. Konstan, and J. Riedl, “Item-based collaborative filtering recommendation algorithms,” in "
    "_Proc. 10th Int. Conf. World Wide Web (WWW)_, 2001, pp. 285–295.",
    "Y. Koren, R. Bell, and C. Volinsky, “Matrix factorization techniques for recommender systems,” _Computer_, vol. 42, "
    "no. 8, pp. 30–37, 2009.",
    "B. Hidasi, A. Karatzoglou, L. Baltrunas, and D. Tikk, “Session-based recommendations with recurrent neural networks,” "
    "in _Proc. Int. Conf. Learning Representations (ICLR)_, 2016.",
    "A. I. Schein, A. Popescul, L. H. Ungar, and D. M. Pennock, “Methods and metrics for cold-start recommendations,” in "
    "_Proc. 25th Annu. Int. ACM SIGIR Conf. Research and Development in Information Retrieval_, 2002, pp. 253–260.",
    "C. Cheng, H. Yang, M. R. Lyu, and I. King, “Where you like to go next: Successive point-of-interest recommendation,” "
    "in _Proc. 23rd Int. Joint Conf. Artificial Intelligence (IJCAI)_, 2013, pp. 2605–2611.",
    "Q. Liu, S. Wu, L. Wang, and T. Tan, “Predicting the next location: A recurrent model with spatial and temporal "
    "contexts,” in _Proc. 30th AAAI Conf. Artificial Intelligence_, 2016, pp. 194–200.",
    "K. H. Lim, J. Chan, C. Leckie, and S. Karunasekera, “Personalized tour recommendation based on user interests and "
    "points of interest visit durations,” in _Proc. 24th Int. Joint Conf. Artificial Intelligence (IJCAI)_, 2015, "
    "pp. 1778–1784.",
    "C. J. C. Burges, “From RankNet to LambdaRank to LambdaMART: An overview,” Microsoft Research, Redmond, WA, USA, "
    "Tech. Rep. MSR-TR-2010-82, 2010.",
    "J. H. Friedman, “Greedy function approximation: A gradient boosting machine,” _The Annals of Statistics_, vol. 29, "
    "no. 5, pp. 1189–1232, 2001.",
    "T. Chen and C. Guestrin, “XGBoost: A scalable tree boosting system,” in _Proc. 22nd ACM SIGKDD Int. Conf. Knowledge "
    "Discovery and Data Mining_, 2016, pp. 785–794.",
    "G. Ke _et al._, “LightGBM: A highly efficient gradient boosting decision tree,” in _Advances in Neural Information "
    "Processing Systems 30 (NIPS)_, 2017, pp. 3146–3154.",
    "L. Prokhorenkova, G. Gusev, A. Vorobev, A. V. Dorogush, and A. Gulin, “CatBoost: Unbiased boosting with categorical "
    "features,” in _Advances in Neural Information Processing Systems 31 (NeurIPS)_, 2018, pp. 6638–6648.",
    "G. Salton and C. Buckley, “Term-weighting approaches in automatic text retrieval,” _Information Processing & "
    "Management_, vol. 24, no. 5, pp. 513–523, 1988.",
    "Y. Liu _et al._, “RoBERTa: A robustly optimized BERT pretraining approach,” _arXiv preprint_ arXiv:1907.11692, 2019.",
    "D. Q. Nguyen and A. T. Nguyen, “PhoBERT: Pre-trained language models for Vietnamese,” in _Findings of the "
    "Association for Computational Linguistics: EMNLP 2020_, 2020, pp. 1037–1042.",
    "T. Vu, D. Q. Nguyen, D. Q. Nguyen, M. Dras, and M. Johnson, “VnCoreNLP: A Vietnamese natural language processing "
    "toolkit,” in _Proc. NAACL-HLT: Demonstrations_, 2018, pp. 56–60.",
    "N. Reimers and I. Gurevych, “Sentence-BERT: Sentence embeddings using Siamese BERT-networks,” in _Proc. EMNLP-IJCNLP_, "
    "2019, pp. 3982–3992.",
    f"BKAI Foundation Models, “vietnamese-bi-encoder,” Hugging Face. [Trực tuyến]. Địa chỉ: "
    f"https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder ({TRUY_CAP}).",
    "M. Henderson _et al._, “Efficient natural language response suggestion for Smart Reply,” _arXiv preprint_ "
    "arXiv:1705.00652, 2017.",
    "V. Karpukhin _et al._, “Dense passage retrieval for open-domain question answering,” in _Proc. EMNLP_, 2020, "
    "pp. 6769–6781.",
    "K. Järvelin and J. Kekäläinen, “Cumulated gain-based evaluation of IR techniques,” _ACM Trans. Information Systems_, "
    "vol. 20, no. 4, pp. 422–446, 2002.",
    # ---- [32] tro di: trich lan dau o Chuong 2
    "B. Thomee _et al._, “YFCC100M: The new data in multimedia research,” _Communications of the ACM_, vol. 59, no. 2, "
    "pp. 64–73, 2016.",
    "D. Vrandečić and M. Krötzsch, “Wikidata: A free collaborative knowledgebase,” _Communications of the ACM_, vol. 57, "
    "no. 10, pp. 78–85, 2014.",
    "M. Haklay and P. Weber, “OpenStreetMap: User-generated street maps,” _IEEE Pervasive Computing_, vol. 7, no. 4, "
    "pp. 12–18, 2008.",
    f"Overture Maps Foundation, “Overture Maps – Places dataset.” [Trực tuyến]. Địa chỉ: https://overturemaps.org "
    f"({TRUY_CAP}).",
    "D. Luxen and C. Vetter, “Real-time routing with OpenStreetMap data,” in _Proc. 19th ACM SIGSPATIAL Int. Conf. "
    "Advances in Geographic Information Systems_, 2011, pp. 513–516.",
    f"Open-Meteo, “Free open-source weather API.” [Trực tuyến]. Địa chỉ: https://open-meteo.com ({TRUY_CAP}).",
    "S. Kaufman, S. Rosset, C. Perlich, and O. Stitelman, “Leakage in data mining: Formulation, detection, and "
    "avoidance,” _ACM Trans. Knowledge Discovery from Data_, vol. 6, no. 4, Art. 15, 2012.",
    f"pyvi – Python Vietnamese Core NLP Toolkit (mã nguồn mở). [Trực tuyến]. Địa chỉ: https://github.com/trungtv/pyvi "
    f"({TRUY_CAP}).",
    f"BAAI, “bge-reranker-v2-m3,” Hugging Face. [Trực tuyến]. Địa chỉ: https://huggingface.co/BAAI/bge-reranker-v2-m3 "
    f"({TRUY_CAP}).",
    # [41]-[52]: muc 1.6 (bai toan lap lich trinh va toi uu to hop)
    "P. Vansteenwegen, W. Souffriau, and D. Van Oudheusden, “The orienteering problem: A survey,” _European Journal of "
    "Operational Research_, vol. 209, no. 1, pp. 1–10, 2011.",
    "D. Gavalas, C. Konstantopoulos, K. Mastakas, and G. Pantziou, “A survey on algorithmic approaches for solving "
    "tourist trip design problems,” _Journal of Heuristics_, vol. 20, no. 3, pp. 291–328, 2014.",
    "E. Balas, “The prize collecting traveling salesman problem,” _Networks_, vol. 19, no. 6, pp. 621–636, 1989.",
    "P. Toth and D. Vigo, Eds., _Vehicle Routing: Problems, Methods, and Applications_, 2nd ed. Philadelphia, PA, USA: "
    "SIAM, 2014.",
    "M. M. Solomon, “Algorithms for the vehicle routing and scheduling problems with time window constraints,” "
    "_Operations Research_, vol. 35, no. 2, pp. 254–265, 1987.",
    "C. Voudouris and E. Tsang, “Guided local search and its application to the traveling salesman problem,” _European "
    "Journal of Operational Research_, vol. 113, no. 2, pp. 469–499, 1999.",
    "S. Kirkpatrick, C. D. Gelatt, and M. P. Vecchi, “Optimization by simulated annealing,” _Science_, vol. 220, "
    "no. 4598, pp. 671–680, 1983.",
    "F. Glover, “Tabu search – Part I,” _ORSA Journal on Computing_, vol. 1, no. 3, pp. 190–206, 1989.",
    "M. L. Fisher and R. Jaikumar, “A generalized assignment heuristic for vehicle routing,” _Networks_, vol. 11, no. 2, "
    "pp. 109–124, 1981.",
    "S. P. Lloyd, “Least squares quantization in PCM,” _IEEE Trans. Information Theory_, vol. 28, no. 2, pp. 129–137, "
    "1982.",
    "P. S. Bradley, K. P. Bennett, and A. Demiriz, “Constrained k-means clustering,” Microsoft Research, Redmond, WA, "
    "USA, Tech. Rep. MSR-TR-2000-65, 2000.",
    f"L. Perron and V. Furnon, “OR-Tools,” Google, phiên bản 9.15. [Trực tuyến]. Địa chỉ: "
    f"https://developers.google.com/optimization ({TRUY_CAP}).",
    # [53]-[55]: mo hinh nhung cau e5 (app dung tu 17/11/2026) - trich o muc 1.4.3, 2.5
    "L. Wang, N. Yang, X. Huang, L. Yang, R. Majumder, and F. Wei, “Multilingual E5 text embeddings: A technical "
    "report,” _arXiv preprint_ arXiv:2402.05672, 2024.",
    "A. Conneau _et al._, “Unsupervised cross-lingual representation learning at scale,” in _Proc. 58th Annual Meeting "
    "of the Association for Computational Linguistics (ACL)_, 2020, pp. 8440–8451.",
    "L. Gao, Y. Zhang, J. Han, and J. Callan, “Scaling deep contrastive learning batch size under memory limited "
    "setup,” in _Proc. 6th Workshop on Representation Learning for NLP (RepL4NLP)_, 2021, pp. 316–321.",
    # [56]-[60]: du bao thoi tiet WeatherAPI.com (muc 3.3.7) va tro ly AI goi cong cu (muc 3.3.10) - duong dan / tieu de
    # da kiem tra truc tuyen 20/11/2026
    "WeatherAPI.com, “Weather API documentation: Endpoints, parameters & examples.” [Trực tuyến]. Địa chỉ: "
    "https://www.weatherapi.com/docs/ (truy cập 20/11/2026).",
    "S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao, “ReAct: Synergizing reasoning and acting in "
    "language models,” in _Proc. 11th Int. Conf. Learning Representations (ICLR)_, 2023. arXiv:2210.03629.",
    "T. Schick, J. Dwivedi-Yu, R. Dessì, R. Raileanu, M. Lomeli, L. Zettlemoyer, N. Cancedda, and T. Scialom, "
    "“Toolformer: Language models can teach themselves to use tools,” _arXiv preprint_ arXiv:2302.04761, 2023.",
    "OpenAI, “gpt-oss-120b & gpt-oss-20b model card,” _arXiv preprint_ arXiv:2508.10925, 2025.",
    "Groq, “Tool use overview – GroqDocs.” [Trực tuyến]. Địa chỉ: https://console.groq.com/docs/tool-use "
    "(truy cập 20/11/2026).",
    # [61]: tra gia tren web cho tro ly AI (muc 3.3.10) - trang tai lieu API da doc truc tuyen 21/11/2026
    "Tavily, “Tavily Search API reference.” [Trực tuyến]. Địa chỉ: "
    "https://docs.tavily.com/documentation/api-reference/endpoint/search (truy cập 21/11/2026).",
]


def doan_tltk(i, s):
    """Mot muc [i] dang list (chu, dinh dang) cho TaiLieu.doan: phan _..._ in nghieng."""
    ds = [(f"[{i}]\t", {})]
    for k, phan in enumerate(re.split(r"_(.+?)_", s)):
        if phan:
            ds.append((phan, {"nghieng": k % 2 == 1}))
    return ds


def ghi_danh_muc(t, tieu_de="TÀI LIỆU THAM KHẢO"):
    t.than.append(f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>{t._run(tieu_de)}</w:p>')
    for i, s in enumerate(TLTK, 1):
        t.doan(doan_tltk(i, s), kieu="TaiLieu")


if __name__ == "__main__":
    from tao_chuong_1 import Chuong
    t = Chuong(0)
    ghi_danh_muc(t)
    t.luu(RA)
    print("ghi", RA, "-", len(TLTK), "tai lieu")

# -*- coding: utf-8 -*-
"""
KET HOP 2 MO HINH NHUNG CAU: A (nhung_phobert_ba_vung_v2 - hop cach nguoi dung viet) + C (nhung_phobert_toan_quoc_C -
phu toan quoc) + TF-IDF: diem = w_A z(A) + w_C z(C) + w_T z(TF-IDF), nhieu vector (max). Trong so chon tren 41 cau DEV
nguoi dung (luoi buoc 0,1, tong = 1) va tren VAL cau tour; bao cao TEST (80 cau nguoi dung, cau test toan quoc).
Ra: dong them vao results/cosine_toan_quoc.csv (cau_hinh 'A+C')
CHAY:  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\ket_hop_toan_quoc.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import gc
import itertools
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import torch

import train_ba_vung as TB
import train_toan_quoc as TT

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    from sentence_transformers import SentenceTransformer
    dl = TT.DuLieu()
    cau = {"val": dl.tap["val"][0], "test_tour": dl.tap["test_tour"][0],
           "user_dev": [c["cau"] for c in dl.user["dev"]], "user_test": [c["cau"] for c in dl.user["test"]]}
    S = {}
    for ten, duong in (("A", TT.V2), ("C", os.path.join(HERE, "models", "nhung_phobert_toan_quoc_C"))):
        m = SentenceTransformer(duong, device="cuda")
        m.max_seq_length = 256
        S[ten] = {k: TB.z(TB.diem(m, TB.ma_hoa(m, v, True), dl, "max")) for k, v in cau.items()}
        del m
        gc.collect()
        torch.cuda.empty_cache()
    T = {k: TB.z(TB.tfidf(dl, v)) for k, v in cau.items()}
    luoi = [(a, c, round(1 - a - c, 1)) for a, c in itertools.product(np.round(np.arange(0, 1.01, 0.1), 1), repeat=2) if a + c <= 1.0001]
    ket = lambda w, k: w[0] * S["A"][k] + w[1] * S["C"][k] + w[2] * T[k]
    w_u = max(luoi, key=lambda w: TT.dg_user(ket(w, "user_dev"), dl, "dev")["nDCG@5"])
    w_c = max(luoi, key=lambda w: TB.dg_cau(ket(w, "val"), dl, "val")["MRR"])
    TB.ghi("A+C", f"max, w(A,C,TF-IDF)={w_u}", "user_test", TT.dg_user(ket(w_u, "user_test"), dl, "test"))
    TB.ghi("A+C", f"max, w(A,C,TF-IDF)={w_c}", "test_tour", TB.dg_cau(ket(w_c, "test_tour"), dl, "test_tour"))
    TB.ghi("A+C", f"max, w(A,C,TF-IDF)={w_u} (trong so nguoi dung)", "test_tour", TB.dg_cau(ket(w_u, "test_tour"), dl, "test_tour"))


if __name__ == "__main__":
    main()

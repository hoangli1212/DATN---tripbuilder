# -*- coding: utf-8 -*-
"""
HUONG 2 - SO KHOP CAU NGUOI DUNG VOI DIA DIEM BANG DO TUONG DONG COSINE (mo hinh nhung cau, tinh chinh tren tour).
CHAY TRONG massive_steps/external/venv_sthgcn (PyTorch + CUDA, sentence-transformers, pyvi).

Du lieu: tour_tai_lieu.py -> tai_lieu_dia_diem.jsonl (tai lieu tung dia diem, chi tu cau cua tour TRAIN) va
cau_hoi.jsonl (cau mo ta that trong tour, DA CHE TEN dia diem). Bai toan: voi moi cau hoi (tap TEST, bo trung),
xep hang dia diem theo cosine(cau hoi, tai lieu); dung neu dia diem that dung dau. Bao cao Recall@1/5/10, MRR:
   - "toan quoc": ung vien = moi dia diem co tai lieu
   - "cung vung": ung vien = dia diem cung vung (nhu trong ung dung, khi vung da biet)

Phuong phap (so sanh):
   TF-IDF (moc, khong hoc)                                   - cosine tren vector TF-IDF (tu + cap tu)
   multilingual-e5-base   (dung nguyen / TINH CHINH)         - "query: " / "passage: "
   vietnamese-bi-encoder  (dung nguyen / TINH CHINH)         - PhoBERT, cau duoc tach tu bang pyvi
TINH CHINH: cap (cau da che ten [tap TRAIN], tai lieu ngan cua dia diem do gom ten + loai + 2 cau train KHAC) voi
MultipleNegativesRankingLoss (am la cac dia diem khac trong lo), 1 epoch, chon theo val. Seed co dinh.

Ket qua: results/cosine_danh_gia.csv ; mo hinh tinh chinh: models/nhung_<ten>/ (dung cho ung dung)

CHAY (tu thu muc tripbuilder):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe tour_cosine.py
"""

import gc
import json
import os
import random
import sys
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")          # luu mo hinh tai ve tren o D
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
D = os.path.join(HERE, "du_lieu_train", "tour_vn")
MO_HINH = {"e5": "intfloat/multilingual-e5-base", "phobert": "bkai-foundation-models/vietnamese-bi-encoder"}
SEED = 0


def dat_seed(s=SEED):
    random.seed(s)
    np.random.seed(s)
    torch.manual_seed(s)
    torch.cuda.manual_seed_all(s)


def tach_tu(xs):
    from pyvi import ViTokenizer
    return [ViTokenizer.tokenize(x) for x in xs]


def chuan_bi(ten, xs, la_cau_hoi):
    if ten == "e5":
        return [("query: " if la_cau_hoi else "passage: ") + x for x in xs]
    if ten == "phobert":
        return tach_tu(xs)
    return xs


def danh_gia(S, q_clus, ung, ung_vung, q_vung):
    """S: ma tran cosine (cau hoi x dia diem ung vien). Tra ve chi so toan quoc va cung vung."""
    kq = {}
    for kieu in ["toan_quoc", "cung_vung"]:
        rank = []
        for i, c in enumerate(q_clus):
            s = S[i].copy()
            if kieu == "cung_vung":
                s[ung_vung != q_vung[i]] = -np.inf
            j = int(np.where(ung == c)[0][0])
            rank.append(int((s > s[j]).sum()) + 1)
        r = np.array(rank)
        kq[kieu] = {"R@1": float((r <= 1).mean()), "R@5": float((r <= 5).mean()), "R@10": float((r <= 10).mean()),
                    "MRR": float((1 / r).mean()), "n": len(r)}
    return kq


def ma_tran_cosine(model, ten, cau, tai_lieu):
    a = model.encode(chuan_bi(ten, cau, True), batch_size=64, normalize_embeddings=True, convert_to_numpy=True,
                     show_progress_bar=False)
    b = model.encode(chuan_bi(ten, tai_lieu, False), batch_size=32, normalize_embeddings=True, convert_to_numpy=True,
                     show_progress_bar=False)
    return a @ b.T


def main():
    dat_seed()
    tl = pd.read_json(os.path.join(D, "tai_lieu_dia_diem.jsonl"), lines=True)
    tl = tl[tl["so_cau_train"] > 0].reset_index(drop=True)
    q = pd.read_json(os.path.join(D, "cau_hoi.jsonl"), lines=True)
    q = q[q["clus"].isin(set(tl["clus"]))]
    ung = tl["clus"].to_numpy()
    ung_vung = tl["vung"].fillna("").to_numpy()
    vung_cua = dict(zip(tl["clus"], tl["vung"].fillna("")))

    def tap(t):
        x = q[q["tap"] == t].drop_duplicates(["clus", "cau_che"])
        return x["cau_che"].tolist(), x["clus"].to_numpy(), np.array([vung_cua[c] for c in x["clus"]])
    cv, cv_clus, cv_vung = tap("val")
    ct, ct_clus, ct_vung = tap("test")
    print(f"{len(tl)} dia diem co tai lieu | cau hoi val {len(cv)}, test {len(ct)} (bo trung)", flush=True)
    rows = []

    def ghi(ten, kq, them=""):
        for kieu, v in kq.items():
            rows.append(dict(phuong_phap=ten, kieu=kieu, **v))
        print(f"  {ten:<32} toan quoc R@1 {kq['toan_quoc']['R@1']:.3f} R@10 {kq['toan_quoc']['R@10']:.3f} MRR "
              f"{kq['toan_quoc']['MRR']:.3f} | cung vung R@1 {kq['cung_vung']['R@1']:.3f} R@5 {kq['cung_vung']['R@5']:.3f}"
              f" MRR {kq['cung_vung']['MRR']:.3f} {them}", flush=True)
        pd.DataFrame(rows).to_csv(os.path.join(HERE, "results", "cosine_danh_gia.csv"), index=False, encoding="utf-8-sig")

    # ---- TF-IDF (moc)
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1).fit(tl["tai_lieu"].tolist() + q[q.tap == "train"]["cau_che"].tolist())
    B = vec.transform(tl["tai_lieu"])
    ghi("TF-IDF + cosine", danh_gia((vec.transform(ct) @ B.T).toarray(), ct_clus, ung, ung_vung, ct_vung))

    # ---- mo hinh nhung cau: dung nguyen va tinh chinh
    from sentence_transformers import SentenceTransformer, InputExample, losses
    from torch.utils.data import DataLoader
    cau_train = q[q["tap"] == "train"].drop_duplicates(["clus", "cau_che"])
    goc_train = q[q["tap"] == "train"].groupby("clus")["cau_goc"].apply(lambda s: list(dict.fromkeys(s)))
    meta = tl.set_index("clus")
    for ten, ma in MO_HINH.items():
        t0 = time.time()
        dat_seed()
        model = SentenceTransformer(ma, device="cuda")
        model.max_seq_length = 256
        ghi(f"{ten} (dùng nguyên)", danh_gia(ma_tran_cosine(model, ten, ct, tl["tai_lieu"].tolist()), ct_clus, ung,
                                             ung_vung, ct_vung), f"({time.time() - t0:.0f}s)")
        ten_tot = os.path.join(HERE, "models", f"nhung_{ten}")
        if "--dung_lai" in sys.argv and os.path.exists(ten_tot):     # da tinh chinh truoc do -> chi danh gia
            del model
            gc.collect()
            torch.cuda.empty_cache()
            model = SentenceTransformer(ten_tot, device="cuda")
            ghi(f"{ten} (tinh chỉnh trên tour)", danh_gia(ma_tran_cosine(model, ten, ct, tl["tai_lieu"].tolist()),
                                                         ct_clus, ung, ung_vung, ct_vung), "(dùng lại mô hình đã tinh chỉnh)")
            del model
            gc.collect()
            torch.cuda.empty_cache()
            continue
        # cap huan luyen: (cau che ten, tai lieu ngan: ten + loai + 2 cau train KHAC cau dang xet)
        rng = random.Random(SEED)
        vd = []
        for r in cau_train.itertuples():
            khac = [c for c in goc_train.get(r.clus, []) if c[:60] not in r.cau_goc[:60]]
            ngan = f"{meta.at[r.clus, 'ten']}. Loại: {meta.at[r.clus, 'nhom']}. " + " ".join(rng.sample(khac, min(2, len(khac))))
            a, p = chuan_bi(ten, [r.cau_che], True)[0], chuan_bi(ten, [ngan], False)[0]
            vd.append(InputExample(texts=[a, p]))
        rng.shuffle(vd)
        dl = DataLoader(vd, shuffle=True, batch_size=16)
        loss = losses.MultipleNegativesRankingLoss(model)
        tot, ten_tot = -1, None
        for ep in range(2):
            model.fit(train_objectives=[(dl, loss)], epochs=1, warmup_steps=int(0.1 * len(dl)), show_progress_bar=False,
                      use_amp=True)
            kv = danh_gia(ma_tran_cosine(model, ten, cv, tl["tai_lieu"].tolist()), cv_clus, ung, ung_vung, cv_vung)
            print(f"    {ten} epoch {ep + 1}: val cung vung MRR {kv['cung_vung']['MRR']:.3f}", flush=True)
            if kv["cung_vung"]["MRR"] > tot:
                tot = kv["cung_vung"]["MRR"]
                ten_tot = os.path.join(HERE, "models", f"nhung_{ten}")
                model.save(ten_tot)
        del model, loss, dl, vd
        gc.collect()
        torch.cuda.empty_cache()
        model = SentenceTransformer(ten_tot, device="cuda")
        ghi(f"{ten} (tinh chỉnh trên tour)", danh_gia(ma_tran_cosine(model, ten, ct, tl["tai_lieu"].tolist()), ct_clus,
                                                     ung, ung_vung, ct_vung), f"({time.time() - t0:.0f}s)")
        del model
        gc.collect()
        torch.cuda.empty_cache()
    out = pd.DataFrame(rows)
    print("\n" + out.pivot_table(index="phuong_phap", columns="kieu", values=["R@1", "R@10", "MRR"], sort=False).round(3).to_string())


if __name__ == "__main__":
    main()

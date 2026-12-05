# -*- coding: utf-8 -*-
"""
HUONG 2 - THU CAC CACH CHAM DIEM / KET HOP KHAC cho mo hinh cosine 3 vung (khong train lai PhoBERT).

PHA A (venv_sthgcn, GPU) - tinh DAC TRUNG cho moi cap (cau hoi, dia diem CUNG VUNG):
  doc      cosine voi 1 vector tai lieu (noi tieu de + cau, mo hinh chi doc 256 token dau)
  max      cosine lon nhat voi tung cau cua dia diem
  top3     trung binh 3 cau giong nhat
  tam      cosine voi vector TRUNG BINH (centroid) cua moi cau -> dung het 40 cau
  tieu_de  cosine voi "ten. Loai: nhom."
  tfidf    TF-IDF (1-2 gram) nhu hien tai
  bm25     BM25 tren van ban DA TACH TU (pyvi)
  so_cau   log(1 + so cau train cua dia diem)
PHA B (.venv, CPU, LightGBM):
  so sanh tung dac trung, ket hop z-score (trong so chon tren DEV / VAL), RRF, va LambdaMART (LightGBM lambdarank)
  hoc tren cau VAL (+ 41 cau nguoi dung DEV) -> danh gia tren TEST (khong dung test de chon).
Dau ra: results/thu_thuat_toan.csv, results/dac_trung_cosine.npz

CHAY (tu thu muc tripbuilder):
  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\thu_thuat_toan.py --pha A
  ..\\massive_steps\\.venv\\Scripts\\python.exe train\\huong2_cosine\\thu_thuat_toan.py --pha B
"""
import argparse
import json
import os
import random

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
MO_HINH = os.path.join(HERE, "models", "nhung_phobert_ba_vung_v2")  # = colab/mo_hinh_cosine (cung ma bam)
F_DT = os.path.join(HERE, "results", "dac_trung_cosine.npz")
OUT = os.path.join(HERE, "results", "thu_thuat_toan.csv")
DAC_TRUNG = ["doc", "max", "top3", "tam", "tieu_de", "tfidf", "bm25", "so_cau"]


def nap():
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
    dd["ma"] = dd.clus.astype(str)
    du = pd.read_csv(os.path.join(B, "du_lieu_train_cosine.csv"), encoding="utf-8-sig", dtype={"ma": str}).fillna("")
    q = du[(du.loai == "dia_diem") & du.ma.isin(set(dd.ma))]
    tr = q[q.tap == "train"]
    cau_train = tr.groupby("ma", sort=False).cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
    tieu_de = [f"{t}. Loại: {n}." for t, n in zip(dd.ten, dd.nhom)]
    tai_lieu = [[td] + cau_train.get(m, [])[:40] for td, m in zip(tieu_de, dd.ma)]
    vi_tri = {m: i for i, m in enumerate(dd.ma)}
    tap = {}
    for ten_tap, mask in [("val", q.tap == "val"), ("test_tour", (q.tap == "test") & (q.nguon == "tour")),
                          ("test_ngoai", (q.tap == "test") & (q.nguon != "tour"))]:
        x = q[mask].drop_duplicates(["ma", "cau_che"])
        tap[ten_tap] = dict(cau=x.cau_che.tolist(), dung=[[vi_tri[m]] for m in x.ma], vung=x.vung.tolist())
    u = json.load(open(os.path.join(B, "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
    ten_i = {t: i for i, t in enumerate(dd.ten)}
    for k in ("dev", "test"):
        x = [c for c in u if c["tap"] == k]
        tap[f"user_{k}"] = dict(cau=[c["cau"] for c in x], dung=[[ten_i[t] for t in c["phu_hop"] if t in ten_i] for c in x],
                                vung=[c["vung"] for c in x])
    return dd, tai_lieu, tieu_de, tap


# ============================================================================ PHA A
def pha_a():
    import torch
    from pyvi import ViTokenizer
    from sentence_transformers import SentenceTransformer
    from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

    dd, tai_lieu, tieu_de, tap = nap()
    tt = lambda xs: [ViTokenizer.tokenize(str(x)) for x in xs]
    m = SentenceTransformer(MO_HINH, device="cuda")
    m.max_seq_length = 256
    enc = lambda xs, bs=64: m.encode(tt(xs), batch_size=bs, normalize_embeddings=True, convert_to_numpy=True,
                                     show_progress_bar=False)
    E_doc = enc([" ".join(d)[:2000] for d in tai_lieu], 16)
    phang = [c for d in tai_lieu for c in d]
    E_cau = enc(phang, 32)
    bd = np.r_[0, np.cumsum([len(d) for d in tai_lieu])]
    E_tam = np.stack([E_cau[bd[j]:bd[j + 1]].mean(0) for j in range(len(tai_lieu))])
    E_tam /= np.linalg.norm(E_tam, axis=1, keepdims=True)
    E_td = enc(tieu_de)
    docs = [" ".join(d) for d in tai_lieu]
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(docs)
    tf_doc = tf.transform(docs)
    # BM25 tren van ban da tach tu (tu ghep "chùa_cầu" la 1 token)
    docs_tt = tt(docs)
    cv = CountVectorizer(token_pattern=r"[^\s.,;:!?()\"'“”…\-–]+", lowercase=True).fit(docs_tt)
    D = cv.transform(docs_tt).tocsc().astype(float)
    dl = np.asarray(D.sum(1)).ravel()
    idf = np.log(1 + (D.shape[0] - (D > 0).sum(0).A1 + 0.5) / ((D > 0).sum(0).A1 + 0.5))
    k1, b = 1.5, 0.75
    W = D.tocoo()
    w = W.data * (k1 + 1) / (W.data + k1 * (1 - b + b * dl[W.row] / dl.mean())) * idf[W.col]
    import scipy.sparse as sp
    BM = sp.csr_matrix((w, (W.row, W.col)), shape=D.shape)
    so_cau = np.log1p(np.array([len(d) - 1 for d in tai_lieu]))
    vung = dd.vung.to_numpy()
    luu = {}
    for k, t in tap.items():
        Q = enc(t["cau"])
        S_cau = Q @ E_cau.T
        f_max = np.stack([S_cau[:, bd[j]:bd[j + 1]].max(1) for j in range(len(tai_lieu))], 1)
        f_top3 = np.stack([np.sort(S_cau[:, bd[j]:bd[j + 1]], 1)[:, -3:].mean(1) for j in range(len(tai_lieu))], 1)
        qb = (cv.transform(tt(t["cau"])) > 0).astype(float)
        F = np.stack([Q @ E_doc.T, f_max, f_top3, Q @ E_tam.T, Q @ E_td.T,
                      (tf.transform(t["cau"]) @ tf_doc.T).toarray(), (qb @ BM.T).toarray(),
                      np.broadcast_to(so_cau, (len(Q), len(so_cau)))], -1)          # (so cau hoi, so dia diem, so dac trung)
        luu[f"{k}_F"] = F.astype(np.float32)
        luu[f"{k}_vung"] = np.array(t["vung"])
        luu[f"{k}_dung"] = np.array(json.dumps(t["dung"]))
        print(k, F.shape, flush=True)
    luu["vung_dd"] = vung
    luu["ten_dd"] = dd.ten.to_numpy()
    np.savez_compressed(F_DT, **luu)
    print("->", F_DT)
    del m
    torch.cuda.empty_cache()


# ============================================================================ PHA B
def chi_so(S, z, vung_dd, k_user):
    F_vung, dung = z
    kq = []
    for i in range(len(S)):
        idx = np.where(vung_dd == F_vung[i])[0]
        thu_tu = idx[np.argsort(-S[i, idx], kind="stable")]
        d = [t in set(dung[i]) for t in thu_tu]
        rr = next((1 / (n + 1) for n, x in enumerate(d) if x), 0.0)
        dcg = sum(x / np.log2(n + 2) for n, x in enumerate(d[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(dung[i])))) or 1
        kq.append((rr, d[0], dcg / idcg, any(d[:5])))
    a = np.array(kq, float).mean(0)
    return ({"nDCG@5": a[2], "P@1": a[1], "MRR": a[0]} if k_user else {"MRR": a[0], "R@1": a[1], "R@5": a[3]})


def zq(F, vung_q, vung_dd):
    """chuan hoa z-score moi dac trung TRONG cac ung vien cung vung cua tung cau hoi."""
    G = np.zeros_like(F)
    for i in range(len(F)):
        idx = vung_dd == vung_q[i]
        x = F[i, idx]
        G[i, idx] = (x - x.mean(0)) / (x.std(0) + 1e-9)
        G[i, ~idx] = -9
    return G


def pha_b():
    import lightgbm as lgb
    z = np.load(F_DT, allow_pickle=True)
    vung_dd = z["vung_dd"]
    T = {}
    for k in ("val", "test_tour", "test_ngoai", "user_dev", "user_test"):
        F = z[f"{k}_F"].astype(float)
        T[k] = dict(F=F, Z=zq(F, z[f"{k}_vung"], vung_dd), vung=z[f"{k}_vung"], dung=json.loads(str(z[f"{k}_dung"])))
    di = {d: j for j, d in enumerate(DAC_TRUNG)}
    rows = []

    def ghi(cach, S_cua):
        for k in ("test_tour", "test_ngoai", "user_test"):
            r = chi_so(S_cua(k), (T[k]["vung"], T[k]["dung"]), vung_dd, k.startswith("user"))
            rows.append(dict(cach=cach, tap=k, **{a: round(v, 4) for a, v in r.items()}))

    def cm(k, ten_tap):           # chi so chinh de chon tham so: user -> nDCG@5, cau -> MRR
        return "nDCG@5" if ten_tap.startswith("user") else "MRR"

    # 1. tung dac trung rieng le
    for d in DAC_TRUNG[:-1]:
        ghi(f"rieng: {d}", lambda k, d=d: T[k]["Z"][:, :, di[d]])
    # 2. ket hop 1 dac trung PhoBERT + 1 dac trung tu khoa, trong so a chon tren DEV (user) / VAL (cau)
    for sem in ("doc", "max", "top3", "tam"):
        for lex in ("tfidf", "bm25"):
            a_tot = {}
            for nhom, tap_chon in (("user", "user_dev"), ("cau", "val")):
                a_tot[nhom] = max(np.linspace(0, 1, 11), key=lambda a: chi_so(
                    a * T[tap_chon]["Z"][:, :, di[sem]] + (1 - a) * T[tap_chon]["Z"][:, :, di[lex]],
                    (T[tap_chon]["vung"], T[tap_chon]["dung"]), vung_dd, nhom == "user")[cm(0, tap_chon)])
            ghi(f"{sem} + {lex} (a user {a_tot['user']:.1f} / cau {a_tot['cau']:.1f})",
                lambda k, sem=sem, lex=lex, a=a_tot: (a["user"] if k.startswith("user") else a["cau"]) *
                T[k]["Z"][:, :, di[sem]] + (1 - (a["user"] if k.startswith("user") else a["cau"])) * T[k]["Z"][:, :, di[lex]])
    # 3. ket hop 3 dac trung (doc + tam + bm25), luoi trong so chon tren DEV / VAL
    luoi = [(a, b_) for a in np.linspace(0, 1, 11) for b_ in np.linspace(0, 1, 11) if a + b_ <= 1.0001]
    w = {}
    for nhom, tc in (("user", "user_dev"), ("cau", "val")):
        w[nhom] = max(luoi, key=lambda ab: chi_so(ab[0] * T[tc]["Z"][:, :, di["doc"]] + ab[1] * T[tc]["Z"][:, :, di["tam"]] +
                                                 (1 - ab[0] - ab[1]) * T[tc]["Z"][:, :, di["bm25"]],
                                                 (T[tc]["vung"], T[tc]["dung"]), vung_dd, nhom == "user")[cm(0, tc)])
    ghi(f"doc + tam + bm25 (w user {w['user'][0]:.1f}/{w['user'][1]:.1f}, cau {w['cau'][0]:.1f}/{w['cau'][1]:.1f})",
        lambda k: (lambda ab: ab[0] * T[k]["Z"][:, :, di["doc"]] + ab[1] * T[k]["Z"][:, :, di["tam"]] +
                   (1 - ab[0] - ab[1]) * T[k]["Z"][:, :, di["bm25"]])(w["user"] if k.startswith("user") else w["cau"]))
    # 4. RRF (reciprocal rank fusion) doc + tam + max + bm25 + tfidf
    def rrf(k, ds=("doc", "tam", "max", "bm25", "tfidf"), c=60):
        Z = T[k]["Z"]
        S = np.zeros(Z.shape[:2])
        for d in ds:
            hang = (-Z[:, :, di[d]]).argsort(1).argsort(1) + 1
            S += 1 / (c + hang)
        return S
    ghi("RRF (doc, tam, max, bm25, tfidf)", rrf)

    # 5. LambdaMART (LightGBM lambdarank) - hoc tren VAL (+ USER DEV), 5 seed lay trung binh diem
    def du_lieu_xh(k):
        X, y, g = [], [], []
        for i in range(len(T[k]["F"])):
            idx = np.where(vung_dd == T[k]["vung"][i])[0]
            dung = set(T[k]["dung"][i])
            X.append(np.c_[T[k]["F"][i, idx], T[k]["Z"][i, idx]])
            y.append([int(j in dung) for j in idx])
            g.append(len(idx))
        return np.vstack(X), np.concatenate(y), g

    def xh(train_sets, ten):
        X, y, g = zip(*[du_lieu_xh(k) for k in train_sets])
        X, y, g = np.vstack(X), np.concatenate(y), sum(g, [])
        mods = []
        for s in range(5):
            mods.append(lgb.LGBMRanker(objective="lambdarank", n_estimators=300, learning_rate=0.05, num_leaves=15,
                                       min_child_samples=20, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                                       random_state=s, verbose=-1).fit(X, y, group=g))

        def S_cua(k):
            S = np.full(T[k]["F"].shape[:2], -1e9)
            for i in range(len(S)):
                idx = np.where(vung_dd == T[k]["vung"][i])[0]
                Xi = np.c_[T[k]["F"][i, idx], T[k]["Z"][i, idx]]
                S[i, idx] = np.mean([m.predict(Xi) for m in mods], 0)
            return S
        ghi(ten, S_cua)
        return mods
    mods = xh(["val"], "LambdaMART (hoc tren VAL)")
    xh(["val", "user_dev"], "LambdaMART (hoc tren VAL + USER DEV)")
    imp = pd.Series(np.mean([m.feature_importances_ for m in mods], 0),
                    index=[f"{d}" for d in DAC_TRUNG] + [f"z_{d}" for d in DAC_TRUNG]).sort_values(ascending=False)
    print("do quan trong dac trung (LambdaMART VAL):", imp.head(8).round(0).to_dict())

    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    u = df[df.tap == "user_test"].sort_values("nDCG@5", ascending=False)[["cach", "nDCG@5", "P@1", "MRR"]]
    c = df[df.tap != "user_test"].pivot(index="cach", columns="tap", values="MRR")
    print("\n=== 80 cau nguoi dung TEST ===\n" + u.to_string(index=False))
    print("\n=== cau mo ta TEST (MRR) ===\n" + c.sort_values("test_ngoai", ascending=False).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pha", choices=["A", "B"], required=True)
    pha_a() if ap.parse_args().pha == "A" else pha_b()

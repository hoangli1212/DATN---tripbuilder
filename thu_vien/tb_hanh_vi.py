# -*- coding: utf-8 -*-
"""
Mo hinh GOI Y DUA TREN HANH VI KHACH (loc cong tac, kieu "khach ghe X cung ghe Y" cua san thuong mai dien tu)
tren TripBuilder (cach chia v2). Chi hoc tu hanh vi (cac diem duoc ghe cung nhau), KHONG dung toa do / loai.

  itemcf  : Item-CF dong xuat hien - S[i,j] = so chuyen co ca i va j / sqrt(n_i * n_j)   (Sarwar va cs., 2001)
  ease    : EASE - mo hinh tuyen tinh item-item co nghiem dong, B = I - P / diag(P), P = (X'X + lambda I)^-1
            (Steck, WWW 2019)
  item2vec: embedding hanh vi = SVD cua ma tran PPMI dong xuat hien (tuong duong word2vec skip-gram,
            Levy & Goldberg 2014); diem = TB co trong so cosine voi cac diem da di (bo cosine voi chinh no)

Vector "so thich" cua 1 mau = cac diem da di trong chuyen hien tai (trong so giam dan theo do xa: 0.7^tuoi)
+ cac diem trong CAC CHUYEN TRUOC cua cung khach trong train (trong so 0.3) -> ca nhan hoa "danh cho ban".

Che do:
  rieng : danh gia tung mo hinh hanh vi nhu he goi y doc lap (xep hang tren TOAN BO dia danh)
  ghep  : dua diem 3 mo hinh vao LightGBM (v2 + chuoi) lam dac trung + nguon ung vien (out-of-fold)
Xuat them demo/lien_quan_<tp>.json: top-10 "dia diem lien quan" cho moi dia danh (de dua vao trang demo).

CHAY:
    python tb_hanh_vi.py --cities pisa --seeds 0
    python tb_hanh_vi.py                         # 3 thanh pho x seed 0,1,2
"""

import argparse
import json
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_pipeline import Models, split_prefix_target
from ms_train_ranker import build_catalog, make_samples, fit_ranker_model
from tb_chuoi import StatsChuoi, ung_vien, dac_trung
from tb_du_lieu import THANH_PHO, doc_thanh_pho
from tb_train import lam_sach, chi_so, danh_gia_thong_ke, HERE
from tb_v2 import chia_tap_goc

warnings.filterwarnings("ignore")
LAMBDA_EASE = 50.0
DIM_I2V = 32
GIAM = 0.7          # trong so theo do xa trong chuyen hien tai
W_LICH_SU = 0.3     # trong so cac chuyen truoc cua cung khach
HV_FEATURES = ["hv_itemcf", "hv_ease", "hv_item2vec", "hv_ease_hang"]


class HanhVi:
    """3 mo hinh hanh vi hoc tu cac chuyen di (danh sach chuoi chi so POI) + lich su tung khach."""

    def __init__(self, seqs, users, V):
        X = np.zeros((len(seqs), V))
        for r, s in enumerate(seqs):
            X[r, s] = 1.0
        C = X.T @ X                                   # so chuyen co ca i va j
        n = np.diag(C).copy()
        # Item-CF
        self.S = C / np.sqrt(np.outer(n, n) + 1e-9)
        np.fill_diagonal(self.S, 0)
        # EASE
        G = C + LAMBDA_EASE * np.eye(V)
        P = np.linalg.inv(G)
        self.B = -P / np.diag(P)[None, :]
        np.fill_diagonal(self.B, 0)
        # Item2Vec (SVD cua PPMI)
        tong = C.sum() - n.sum()
        Cn = C.copy()
        np.fill_diagonal(Cn, 0)
        pi = Cn.sum(1) + 1e-9
        pmi = np.log((Cn * tong + 1e-9) / np.outer(pi, pi))
        ppmi = np.where(Cn > 0, np.maximum(pmi, 0), 0)
        U, S, _ = np.linalg.svd(ppmi)
        E = U[:, :DIM_I2V] * np.sqrt(S[:DIM_I2V])
        self.E = E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)
        self.Sim = self.E @ self.E.T                  # cosine giua cac dia danh; bo "tu giong chinh no"
        np.fill_diagonal(self.Sim, 0)
        # lich su tung khach (multi-hot cac diem da ghe trong train)
        self.lich_su = {}
        for s, u in zip(seqs, users):
            self.lich_su.setdefault(u, set()).update(s)
        self.V = V

    def vector_so_thich(self, s, bo_qua=None):
        x = np.zeros(self.V)
        p = [v for v in s["prefix"] if v >= 0]
        for tuoi, v in enumerate(reversed(p)):
            x[v] = max(x[v], GIAM ** tuoi)
        for v in self.lich_su.get(s["user"], ()):
            x[v] = max(x[v], W_LICH_SU)
        return x

    def diem(self, s):
        x = self.vector_so_thich(s)
        if not x.any():
            z = np.zeros(self.V)
            return z, z, z
        return x @ self.S, x @ self.B, x @ self.Sim / x.sum()

    def lien_quan(self, i, k=10):
        """Top-k dia diem lien quan voi i (EASE, nhu "khach ghe X cung ghe")."""
        sc = self.B[i].copy()
        sc[i] = -np.inf
        return np.argsort(-sc)[:k]


def chuoi_va_user(df, cat):
    vi = cat["venue_index"]
    seqs, users = [], []
    for _, g in df.sort_values(["trail_id", "timestamp"]).groupby("trail_id", sort=False):
        s = [vi[v] for v in g["venue_id"] if v in vi]
        if s:
            seqs.append(s)
            users.append(g["user_id"].iloc[0])
    return seqs, users


# ----------------------------------------------------------------------------
# Che do "rieng": moi mo hinh hanh vi la 1 he goi y doc lap
# ----------------------------------------------------------------------------
def danh_gia_rieng(hv, samples):
    ranks = {k: [] for k in ("itemcf", "ease", "item2vec")}
    for s in samples:
        if s["target"] < 0:
            continue
        for k, sc in zip(ranks, hv.diem(s)):
            ranks[k].append((sc > sc[s["target"]]).sum() + ((sc == sc[s["target"]]).sum() - 1) / 2 + 1)
    return {k: chi_so(r) for k, r in ranks.items()}


# ----------------------------------------------------------------------------
# Che do "ghep": dac trung hanh vi cho LightGBM
# ----------------------------------------------------------------------------
class StatsHV(StatsChuoi):
    def __init__(self, fit_df, cat, hv=True, **kw):
        super().__init__(fit_df, cat, chuoi=True, **kw)
        self.hv = HanhVi(*chuoi_va_user(fit_df, cat), len(cat["venues"])) if hv else None
        if hv:
            self.features = self.features + HV_FEATURES


def ung_vien_hv(st, cat, s):
    cand = ung_vien(st, cat, s)
    if st.hv is None:
        return cand
    k = min(40, len(cat["venues"]) - 1)
    s["_hv"] = st.hv.diem(s)
    return np.unique(np.concatenate([cand, np.argpartition(-s["_hv"][1], k)[:k]])).astype(int)


def dac_trung_hv(st, cat, s, cand):
    X = dac_trung(st, cat, s, cand)
    if st.hv is None:
        return X
    cf, ease, i2v = s["_hv"]
    hang = np.empty(len(ease))
    hang[np.argsort(-ease)] = np.arange(1, len(ease) + 1)
    return np.column_stack([X, cf[cand], ease[cand], i2v[cand], hang[cand]])


def tao_dong(st, cat, samples):
    X, y, g = [], [], []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = ung_vien_hv(st, cat, s)
        lab = (cand == s["target"]).astype(int)
        if lab.sum() == 0:
            continue
        X.append(dac_trung_hv(st, cat, s, cand)); y.append(lab); g.append(len(cand))
    return np.vstack(X).astype(np.float32), np.concatenate(y), g


def danh_gia_ghep(model, st, cat, samples):
    ranks = []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = ung_vien_hv(st, cat, s)
        pos = np.where(cand == s["target"])[0]
        if not len(pos):
            ranks.append(np.inf)
            continue
        sc = model.predict(dac_trung_hv(st, cat, s, cand))
        ranks.append(int((sc > sc[pos[0]]).sum()) + 1)
    return chi_so(ranks)


def du_lieu_huan_luyen(goc, con, seed, hv, n_folds=5):
    train_goc, train_con = goc["train"], con["train"]
    cat = build_catalog(train_goc)
    rng = np.random.default_rng(seed)
    ids = np.array(train_goc["trail_id"].unique())
    rng.shuffle(ids)
    goc_cua_con = train_con["trail_id"].str.rsplit("_", n=1).str[0].astype(int)
    Xs, ys, gs = [], [], []
    for fold in np.array_split(ids, n_folds):
        st = StatsHV(train_goc[~train_goc["trail_id"].isin(fold)], cat, hv=hv, top_n=80, extra=True)
        X, y, g = tao_dong(st, cat, make_samples(train_con[goc_cua_con.isin(fold).to_numpy()], cat))
        Xs.append(X); ys.append(y); gs += g
    st_full = StatsHV(train_goc, cat, hv=hv, top_n=80, extra=True)
    Xv, yv, gv = tao_dong(st_full, cat, make_samples(con["validation"], cat))
    return dict(X=np.vstack(Xs), y=np.concatenate(ys), g=gs, Xv=Xv, yv=yv, gv=gv, st=st_full, cat=cat)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2])
    ap.add_argument("--out", default=os.path.join(HERE, "results", "hanh_vi.csv"))
    args = ap.parse_args()
    rows = []
    for city in args.cities:
        df_raw, cl = doc_thanh_pho(city)
        df = lam_sach(df_raw)
        for seed in args.seeds:
            t0 = time.time()
            goc, con = chia_tap_goc(df, seed)
            cat = build_catalog(goc["train"])
            ghi = lambda ten, rv, rt: rows.append(dict(
                thanh_pho=city, seed=seed, mo_hinh=ten, **{f"val_{k}": v for k, v in (rv or {}).items()},
                **{f"test_{k}": v for k, v in rt.items()}))
            # doi chung
            models = Models(goc["train"])
            ghi("Popularity", None, danh_gia_thong_ke(models, split_prefix_target(con["test"]), models.score_popularity))
            ghi("Markov", None, danh_gia_thong_ke(models, split_prefix_target(con["test"]), models.score_markov))
            # (1) mo hinh hanh vi doc lap
            hv = HanhVi(*chuoi_va_user(goc["train"], cat), len(cat["venues"]))
            rv_all = danh_gia_rieng(hv, make_samples(con["validation"], cat))
            rt_all = danh_gia_rieng(hv, make_samples(con["test"], cat))
            for k in rt_all:
                ghi(k, rv_all[k], rt_all[k])
            # (2) ghep vao LightGBM
            for ten, co_hv in [("LightGBM (v2+chuoi)", False), ("LightGBM + hanh vi", True)]:
                data = du_lieu_huan_luyen(goc, con, seed, co_hv)
                m = fit_ranker_model(data, seed)
                st = data["st"]
                del data
                ghi(ten, danh_gia_ghep(m, st, cat, make_samples(con["validation"], cat)),
                    danh_gia_ghep(m, st, cat, make_samples(con["test"], cat)))
            pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
            cur = {r["mo_hinh"]: r["test_Hit@10"] for r in rows if r["thanh_pho"] == city and r["seed"] == seed}
            print(f"{city:<9} seed {seed} | Hit@10 test: " + ", ".join(f"{k} {v:.3f}" for k, v in cur.items())
                  + f" ({time.time() - t0:.0f}s)", flush=True)
            # dia diem lien quan (seed 0) cho demo
            if seed == args.seeds[0]:
                ten = dict(zip(cl["clus"], cl["pois"].map(lambda x: str(x).split(";")[0].replace("_", " "))))
                lq = {str(int(cat["venues"][i])): [int(cat["venues"][j]) for j in hv.lien_quan(i)]
                      for i in range(len(cat["venues"]))}
                os.makedirs(os.path.join(HERE, "demo"), exist_ok=True)
                with open(os.path.join(HERE, "demo", f"lien_quan_{city}.json"), "w", encoding="utf-8") as f:
                    json.dump(dict(lien_quan=lq, ten={str(k): v for k, v in ten.items()}), f, ensure_ascii=False)
    out = pd.DataFrame(rows)
    cols = ["val_Hit@10", "test_Hit@1", "test_Hit@5", "test_Hit@10", "test_MRR", "test_NDCG@10"]
    print("\nTrung binh theo thanh pho:")
    print(out.groupby(["thanh_pho", "mo_hinh"], sort=False)[cols].mean().round(3).to_string())
    print("\nTrung binh 3 thanh pho:")
    print(out.groupby("mo_hinh", sort=False)[cols].mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

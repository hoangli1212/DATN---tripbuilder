# -*- coding: utf-8 -*-
"""
Dac trung CHUOI cho hanh trinh dai (TripBuilder: TB 4-5 diem/hanh trinh) - bo sung cho LightGBM Ranker
(ms_train_ranker.py) ma khong sua thu vien:

  markov2_p, markov2_cnt : P(v | 2 diem gan nhat) va log so lan (dem bo ba lien tiep trong train)
  markov_decay           : sum_i 0.5^i * P(v | diem thu i tinh tu cuoi tien to), i = 0..4
  dist_tam_tien_to       : khoang cach (km) tu ung vien den tam cac diem da di trong hanh trinh
Them 2 nguon ung vien: top theo markov2 va theo markov_decay.

So sanh 'goc' vs 'chuoi' tren CUNG cach chia; CHON THEO VALIDATION, test de bao cao.

CHAY:
    python tb_chuoi.py --cities pisa --seeds 0       # chay thu
    python tb_chuoi.py                               # 3 thanh pho x 3 cach chia
"""

import argparse
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_train_ranker import (build_catalog, Stats, make_samples, candidates_for, feature_matrix, fit_ranker_model,
                             haversine_vec)
from tb_du_lieu import THANH_PHO, doc_thanh_pho
from tb_train import lam_sach, chia_tap, chi_so, HERE

warnings.filterwarnings("ignore", message=".*valid feature names.*")
SEQ_FEATURES = ["markov2_p", "markov2_cnt", "markov_decay", "dist_tam_tien_to"]
DECAY, MAX_LUI = 0.5, 5


class StatsChuoi(Stats):
    """Stats + dem bo ba lien tiep (Markov bac 2) va ma tran chuyen tiep bac 1 dang xac suat."""

    def __init__(self, fit_df, cat, chuoi=False, **kw):
        super().__init__(fit_df, cat, **kw)
        self.chuoi = chuoi
        if not chuoi:
            return
        self.features = self.features + SEQ_FEATURES
        vi = cat["venue_index"]
        self.tri = {}
        for _, g in fit_df.sort_values(["trail_id", "timestamp"]).groupby("trail_id", sort=False):
            v = [vi[x] for x in g["venue_id"]]
            for a, b, c in zip(v[:-2], v[1:-1], v[2:]):
                d = self.tri.setdefault((a, b), {})
                d[c] = d.get(c, 0) + 1
        self.tri_tot = {k: sum(d.values()) for k, d in self.tri.items()}

    def diem_chuoi(self, s, V):
        """(markov2 xac suat, markov2 so lan, markov_decay) - 3 vector do dai V."""
        p = s["prefix"]
        m2p, m2c, dec = np.zeros(V), np.zeros(V), np.zeros(V)
        if len(p) >= 2 and (p[-2], p[-1]) in self.tri:
            d, tot = self.tri[(p[-2], p[-1])], self.tri_tot[(p[-2], p[-1])]
            for c, n in d.items():
                m2p[c], m2c[c] = n / tot, np.log1p(n)
        for i, a in enumerate(reversed(p[-MAX_LUI:])):
            d, tot = self.trans.get(a), self.trans_tot.get(a, 0)
            if d and tot:
                w = DECAY ** i
                for b, n in d.items():
                    dec[b] += w * n / tot
        return m2p, m2c, dec


def ung_vien(st, cat, s):
    cand = candidates_for(st, cat, s)
    if not getattr(st, "chuoi", False):
        return cand
    V = len(cat["venues"])
    k = min(st.top_n, V - 1)
    m2p, _, dec = st.diem_chuoi(s, V)
    them = [np.argpartition(-x, k)[:k] for x in (m2p, dec) if x.any()]
    return np.unique(np.concatenate([cand] + them)).astype(int) if them else cand


def dac_trung(st, cat, s, cand):
    X = feature_matrix(st, cat, s, cand)
    if not getattr(st, "chuoi", False):
        return X
    m2p, m2c, dec = st.diem_chuoi(s, len(cat["venues"]))
    pre = [x for x in s["prefix"] if x >= 0 and not np.isnan(cat["lat"][x])]
    if pre:
        dist = haversine_vec(np.mean(cat["lat"][pre]), np.mean(cat["lon"][pre]), cat["lat"][cand], cat["lon"][cand])
    else:
        dist = np.full(len(cand), np.nan)
    return np.column_stack([X, m2p[cand], m2c[cand], dec[cand], dist])


def tao_dong(st, cat, samples):
    X, y, g = [], [], []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = ung_vien(st, cat, s)
        lab = (cand == s["target"]).astype(int)
        if lab.sum() == 0:
            continue
        X.append(dac_trung(st, cat, s, cand)); y.append(lab); g.append(len(cand))
    return np.vstack(X), np.concatenate(y), g


def du_lieu_huan_luyen(train, val, seed, chuoi, n_folds=5):
    """Nhu ms_train_ranker.build_training_data nhung dung ung_vien / dac_trung o tren (out-of-fold)."""
    cat = build_catalog(train)
    rng = np.random.default_rng(seed)
    ids = np.array(train["trail_id"].unique(), dtype=object)
    rng.shuffle(ids)
    Xs, ys, gs = [], [], []
    for fold in np.array_split(ids, n_folds):
        in_fold = train["trail_id"].isin(fold)
        st = StatsChuoi(train[~in_fold], cat, chuoi=chuoi, top_n=80, extra=True)
        X, y, g = tao_dong(st, cat, make_samples(train[in_fold], cat))
        Xs.append(X); ys.append(y); gs += g
    st_full = StatsChuoi(train, cat, chuoi=chuoi, top_n=80, extra=True)
    Xv, yv, gv = tao_dong(st_full, cat, make_samples(val, cat))
    return dict(X=np.vstack(Xs), y=np.concatenate(ys), g=gs, Xv=Xv, yv=yv, gv=gv, st=st_full, cat=cat)


def danh_gia(model, st, cat, samples):
    ranks = []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = ung_vien(st, cat, s)
        pos = np.where(cand == s["target"])[0]
        if not len(pos):
            ranks.append(np.inf)
            continue
        sc = model.predict(dac_trung(st, cat, s, cand))
        ranks.append(int((sc > sc[pos[0]]).sum()) + 1)
    r = chi_so(ranks)
    r["ung_vien_chua_dich"] = float(np.isfinite(np.asarray(ranks, dtype=float)).mean())
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2])
    ap.add_argument("--out", default=os.path.join(HERE, "results", "chuoi_vs_goc.csv"))
    args = ap.parse_args()
    rows = []
    for city in args.cities:
        df = lam_sach(doc_thanh_pho(city)[0])
        for seed in args.seeds:
            d = chia_tap(df, seed)
            for ten, chuoi in [("goc", False), ("chuoi", True)]:
                t0 = time.time()
                data = du_lieu_huan_luyen(d["train"], d["validation"], seed, chuoi)
                m = fit_ranker_model(data, seed)
                st, cat = data["st"], data["cat"]
                del data
                rv = danh_gia(m, st, cat, make_samples(d["validation"], cat))
                rt = danh_gia(m, st, cat, make_samples(d["test"], cat))
                rows.append(dict(thanh_pho=city, seed=seed, bien_the=ten, so_cay=m.best_iteration_ or m.n_estimators,
                                 **{f"val_{k}": v for k, v in rv.items()}, **{f"test_{k}": v for k, v in rt.items()}))
                pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
                print(f"{city:<9} seed {seed} {ten:<6} val Hit@10 {rv['Hit@10']:.3f} | test Hit@10 {rt['Hit@10']:.3f}, "
                      f"Hit@1 {rt['Hit@1']:.3f}, MRR {rt['MRR']:.3f} | phu {rt['ung_vien_chua_dich']:.2f} "
                      f"({time.time() - t0:.0f}s)", flush=True)
    out = pd.DataFrame(rows)
    cols = ["val_Hit@10", "test_Hit@1", "test_Hit@5", "test_Hit@10", "test_MRR", "test_NDCG@10"]
    print("\nTrung binh theo thanh pho:")
    print(out.groupby(["thanh_pho", "bien_the"], sort=False)[cols].mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

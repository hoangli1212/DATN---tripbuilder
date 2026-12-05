# -*- coding: utf-8 -*-
"""
Huan luyen / danh gia mo hinh goi y diem tham quan tiep theo tren TripBuilder (Rome, Florence, Pisa).
Dung lai LightGBM Ranker (ms_train_ranker.py, ban sao tu du an massive_steps) va cac mo hinh doi chung
(ms_pipeline.py).

QUY TRINH (khong ro ri):
  - Bo hanh trinh co anh mang nam bat thuong (ngoai 2004-2014, ~0.02% luot ghe).
  - Moi hanh trinh >= 2 diem -> cac mau "cac diem da di -> diem tiep theo" (k = 2..n).
  - Chia train/val/test 70/10/20 THEO HANH TRINH (seed co dinh): moi mau cua 1 hanh trinh o cung 1 tap.
  - LightGBM: dac trung out-of-fold tren train, early stopping tren val, bao cao tren test.
  - Lap lai voi nhieu cach chia (--seeds) -> bao cao trung binh +- do lech chuan.
  - Doi chung: Ngau nhien (ly thuyet), Popularity, CategoryCosine, Markov, Hybrid.
  - Bo qua mau co diem dich chua xuat hien trong train (ap dung nhu nhau cho moi mo hinh).

CHAY:
    python tb_train.py --cities pisa --seeds 0          # chay thu
    python tb_train.py                                  # 3 thanh pho x 5 cach chia
"""

import argparse
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_pipeline import Models, split_prefix_target
from ms_train_ranker import train_ranker, make_samples, candidates_for, feature_matrix
from tb_du_lieu import THANH_PHO, doc_thanh_pho

warnings.filterwarnings("ignore", message=".*valid feature names.*")
KS = (1, 5, 10)
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder


def lam_sach(df):
    y = df["timestamp"].dt.year
    xau = df.loc[(y < 2004) | (y > 2014), "trail_id"].unique()
    return df[~df["trail_id"].isin(xau)]


def tach_mau(df):
    """Hanh trinh dai n -> n-1 'trail' con: diem 1..k (k=2..n); moi trail con du doan diem cuoi."""
    parts = []
    for tid, g in df.groupby("trail_id", sort=False):
        for k in range(2, len(g) + 1):
            sub = g.iloc[:k].copy()
            sub["trail_id"] = f"{tid}_{k}"
            parts.append(sub)
    return pd.concat(parts, ignore_index=True)


def chia_tap(df, seed):
    L = df.groupby("trail_id").size()
    ids = np.array(L[L >= 2].index)
    rng = np.random.default_rng(seed)
    rng.shuffle(ids)
    n = len(ids)
    cut = {"train": ids[:int(0.7 * n)], "validation": ids[int(0.7 * n):int(0.8 * n)], "test": ids[int(0.8 * n):]}
    return {k: tach_mau(df[df["trail_id"].isin(v)]) for k, v in cut.items()}


def chi_so(ranks):
    r = np.asarray(ranks, dtype=float)
    res = {f"Hit@{k}": float((r <= k).mean()) for k in KS}
    res["MRR"] = float(np.where(np.isfinite(r), 1 / r, 0).mean())
    res["NDCG@10"] = float(np.where(r <= 10, 1 / np.log2(r + 1), 0).mean())
    res["n_eval"] = len(r)
    return res


def danh_gia_thong_ke(models, samples, fn):
    ranks = []
    for user, prefix, target in samples:
        if target not in models.v_index:
            continue
        sc = fn(user, prefix)
        ranks.append(int((sc > sc[models.v_index[target]]).sum()) + 1)
    return chi_so(ranks)


def danh_gia_lgbm(model, st, cat, samples):
    ranks = []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = candidates_for(st, cat, s)
        pos = np.where(cand == s["target"])[0]
        if not len(pos):
            ranks.append(np.inf)
            continue
        sc = model.predict(feature_matrix(st, cat, s, cand))
        ranks.append(int((sc > sc[pos[0]]).sum()) + 1)
    return chi_so(ranks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--out", default=os.path.join(HERE, "results", "ket_qua_tripbuilder.csv"))
    args = ap.parse_args()

    done, rows = set(), []
    if os.path.exists(args.out):
        old = pd.read_csv(args.out, encoding="utf-8-sig")
        rows = old.to_dict("records")
        done = set(zip(old["thanh_pho"], old["seed"]))
    for city in args.cities:
        df = lam_sach(doc_thanh_pho(city)[0])
        for seed in args.seeds:
            if (city, seed) in done:
                continue
            t0 = time.time()
            d = chia_tap(df, seed)
            n_poi = d["train"]["venue_id"].nunique()
            base = dict(thanh_pho=city, seed=seed, so_poi=n_poi)
            moi = [dict(base, mo_hinh="Ngau nhien (ly thuyet)", **{f"Hit@{k}": min(k, n_poi) / n_poi for k in KS})]
            models = Models(d["train"])
            samples = split_prefix_target(d["test"])
            for name, fn in [("Popularity", models.score_popularity), ("CategoryCosine", models.score_category),
                             ("Markov", models.score_markov), ("Hybrid (trong so dat cung)", models.score_hybrid)]:
                moi.append(dict(base, mo_hinh=name, **danh_gia_thong_ke(models, samples, fn)))
            model, st, cat = train_ranker(d["train"], d["validation"], seed=seed, log=lambda *a: None,
                                          top_n=80, extra=True)
            moi.append(dict(base, mo_hinh="LightGBM Ranker",
                            **danh_gia_lgbm(model, st, cat, make_samples(d["test"], cat)),
                            so_cay=model.best_iteration_ or model.n_estimators))
            rows += moi
            os.makedirs(os.path.dirname(args.out), exist_ok=True)
            pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
            g = {r["mo_hinh"]: r for r in moi}
            print(f"{city:<9} seed {seed} | {n_poi} POI, test {g['LightGBM Ranker']['n_eval']} mau | Hit@10: "
                  f"ngau nhien {g['Ngau nhien (ly thuyet)']['Hit@10']:.3f}, Markov {g['Markov']['Hit@10']:.3f}, "
                  f"LightGBM {g['LightGBM Ranker']['Hit@10']:.3f} ({time.time() - t0:.0f}s)", flush=True)

    out = pd.DataFrame(rows)
    cols = [f"Hit@{k}" for k in KS] + ["MRR", "NDCG@10"]
    tb = out.groupby(["thanh_pho", "mo_hinh"], sort=False)[cols].agg(["mean", "std"])
    print("\nTheo thanh pho (TB +- std qua cac cach chia):")
    print(pd.DataFrame({c: tb[c]["mean"].round(3).astype(str) + " +- " + tb[c]["std"].round(3).astype(str)
                        for c in cols}).to_string())
    print("\nTrung binh 3 thanh pho:")
    print(out.groupby(["mo_hinh", "seed"], sort=False)[cols].mean().groupby(level=0, sort=False).mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

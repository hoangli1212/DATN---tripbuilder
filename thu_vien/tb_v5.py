# -*- coding: utf-8 -*-
"""
Hai huong CHUA thu truoc day, so sanh tren CUNG cach chia, CUNG tap ung vien, CUNG dac trung (v2 + chuoi):

  rieng     : mo hinh rieng tung thanh pho (mo hinh hien tai)
  ens5      : trung binh 5 mo hinh LightGBM (5 seed ngau nhien khac nhau) cua tung thanh pho
  chung     : MOT mo hinh huan luyen tren du lieu out-of-fold cua CA 3 thanh pho gop lai (dac trung khong phu thuoc
              thanh pho: khoang cach, xac suat chuyen tiep, pho bien chuan hoa, gio...), early stopping tren validation gop
  chung+tp  : nhu 'chung' + 3 cot one-hot thanh pho (de mo hinh tu dieu chinh theo thanh pho)

Moi bien the danh gia rieng tung thanh pho tren test cua thanh pho do. Chon bien the theo VALIDATION.

CHAY:
    python tb_v5.py --seeds 0 1 2
"""

import argparse
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_train_ranker import make_samples, fit_ranker_model, EnsembleRanker
from tb_chuoi import danh_gia
from tb_du_lieu import THANH_PHO, doc_thanh_pho
from tb_train import lam_sach, HERE
from tb_v2 import chia_tap_goc, du_lieu_huan_luyen

warnings.filterwarnings("ignore")


class TenDacTrung:
    def __init__(self, features):
        self.features = features


class ThemTP:
    """Boc mo hinh 'chung+tp': them cot one-hot thanh pho khi du doan."""

    def __init__(self, model, k, n=3):
        self.model, self.mot = model, np.eye(n, dtype=np.float32)[k]

    def predict(self, X):
        return self.model.predict(np.column_stack([X, np.tile(self.mot, (len(X), 1))]))


def nap_thanh_pho(city, seed):
    df = lam_sach(doc_thanh_pho(city)[0])
    goc, con = chia_tap_goc(df, seed)
    data = du_lieu_huan_luyen(goc, con, seed, chuoi=True)
    cat, st = data["cat"], data["st"]
    d = dict(X=data["X"].astype(np.float32), y=data["y"].astype(np.int8), g=list(data["g"]),
             Xv=data["Xv"].astype(np.float32), yv=data["yv"].astype(np.int8), gv=list(data["gv"]), st=st, cat=cat,
             val=make_samples(con["validation"], cat), test=make_samples(con["test"], cat))
    del data
    return d


def gop(D, thanh_pho, them_tp):
    n = len(thanh_pho)
    one = lambda k, m: np.tile(np.eye(n, dtype=np.float32)[k], (m, 1))
    X = np.vstack([np.column_stack([D[c]["X"], one(k, len(D[c]["X"]))]) if them_tp else D[c]["X"]
                   for k, c in enumerate(thanh_pho)])
    Xv = np.vstack([np.column_stack([D[c]["Xv"], one(k, len(D[c]["Xv"]))]) if them_tp else D[c]["Xv"]
                    for k, c in enumerate(thanh_pho)])
    feats = list(D[thanh_pho[0]]["st"].features) + ([f"tp_{c}" for c in thanh_pho] if them_tp else [])
    return dict(X=X, y=np.concatenate([D[c]["y"] for c in thanh_pho]), g=sum((D[c]["g"] for c in thanh_pho), []),
                Xv=Xv, yv=np.concatenate([D[c]["yv"] for c in thanh_pho]), gv=sum((D[c]["gv"] for c in thanh_pho), []),
                st=TenDacTrung(feats))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2])
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "v5.csv"))
    args = ap.parse_args()
    rows = []
    cs = args.cities
    for seed in args.seeds:
        t0 = time.time()
        D = {c: nap_thanh_pho(c, seed) for c in cs}
        print(f"seed {seed}: da dung dac trung 3 thanh pho ({time.time() - t0:.0f}s, "
              f"{sum(len(D[c]['y']) for c in cs) / 1e6:.1f} trieu dong)", flush=True)

        def ghi(c, ten, model, so_cay):
            rv = danh_gia(model, D[c]["st"], D[c]["cat"], D[c]["val"])
            rt = danh_gia(model, D[c]["st"], D[c]["cat"], D[c]["test"])
            rows.append(dict(thanh_pho=c, seed=seed, bien_the=ten, so_cay=so_cay,
                             **{f"val_{k}": v for k, v in rv.items()}, **{f"test_{k}": v for k, v in rt.items()}))
            pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
            print(f"  {c:<9} {ten:<9} val Hit@10 {rv['Hit@10']:.3f} | test Hit@10 {rt['Hit@10']:.3f}, "
                  f"Hit@1 {rt['Hit@1']:.3f}, MRR {rt['MRR']:.3f}", flush=True)

        # --- rieng + ens5
        for c in cs:
            m0 = fit_ranker_model(D[c], seed)
            ghi(c, "rieng", m0, m0.best_iteration_ or m0.n_estimators)
            ms = [m0] + [fit_ranker_model(D[c], seed + 1000 * k) for k in range(1, 5)]
            ghi(c, "ens5", EnsembleRanker(ms), int(np.mean([m.best_iteration_ or m.n_estimators for m in ms])))
        # --- chung, chung+tp
        for ten, them in (("chung", False), ("chung+tp", True)):
            m = fit_ranker_model(gop(D, cs, them), seed)
            for k, c in enumerate(cs):
                ghi(c, ten, ThemTP(m, k, len(cs)) if them else m, m.best_iteration_ or m.n_estimators)
        del D
        print(f"seed {seed} xong ({time.time() - t0:.0f}s)\n", flush=True)

    out = pd.DataFrame(rows)
    cols = ["val_Hit@10", "test_Hit@1", "test_Hit@5", "test_Hit@10", "test_MRR", "test_NDCG@10"]
    print("Trung binh theo thanh pho:")
    print(out.groupby(["thanh_pho", "bien_the"], sort=False)[cols].mean().round(3).to_string())
    print("\nTrung binh 3 thanh pho:")
    print(out.groupby(["bien_the", "seed"], sort=False)[cols].mean().groupby(level=0, sort=False).mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
Sua quy trinh huan luyen tren TripBuilder (ban v2) - khong sua tb_train.py / tb_chuoi.py.

Loi o ban cu (tb_train.chia_tap -> tach_mau):
  1) Thong ke (Markov, pho bien, lich su user) duoc dem tren cac "hanh trinh con" -> moi buoc chuyen bi dem
     lap (n-i-1) lan, lech ve dau hanh trinh.
  2) Out-of-fold chia theo hanh trinh CON -> hanh trinh con cua CUNG mot hanh trinh roi vao fold khac nhau ->
     dac trung tren train (user_visits, markov) da "thay" diem dich -> mo hinh hoc tin hieu khong co o test.

Ban v2:
  - Thong ke chi dem tren hanh trinh GOC (moi buoc chuyen dem 1 lan).
  - Out-of-fold chia theo hanh trinh GOC; mau = moi vi tri k = 2..n cua hanh trinh trong fold.
  - Doi chung Markov cung dung thong ke tren hanh trinh goc (cong bang).
  - Cung cach chia 70/10/20 theo hanh trinh, cung seed nhu tb_train.py.

CHAY:
    python tb_v2.py --cities pisa --seeds 0
    python tb_v2.py                              # 3 thanh pho x seed 0,1,2, bien the goc/chuoi
"""

import argparse
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_pipeline import Models, split_prefix_target
from ms_train_ranker import build_catalog, make_samples, fit_ranker_model
from tb_chuoi import StatsChuoi, ung_vien, dac_trung, danh_gia
from tb_du_lieu import THANH_PHO, doc_thanh_pho
from tb_train import lam_sach, tach_mau, chi_so, danh_gia_thong_ke, HERE

warnings.filterwarnings("ignore", message=".*valid feature names.*")


def chia_tap_goc(df, seed):
    """Giong tb_train.chia_tap (cung thu tu xao tron) nhung tra ve ca hanh trinh goc lan hanh trinh con."""
    L = df.groupby("trail_id").size()
    ids = np.array(L[L >= 2].index)
    rng = np.random.default_rng(seed)
    rng.shuffle(ids)
    n = len(ids)
    cut = {"train": ids[:int(0.7 * n)], "validation": ids[int(0.7 * n):int(0.8 * n)], "test": ids[int(0.8 * n):]}
    goc = {k: df[df["trail_id"].isin(v)] for k, v in cut.items()}
    con = {k: tach_mau(v) for k, v in goc.items()}
    return goc, con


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


def du_lieu_huan_luyen(goc, con, seed, chuoi, n_folds=5, top_n=80):
    train_goc, train_con = goc["train"], con["train"]
    cat = build_catalog(train_goc)
    rng = np.random.default_rng(seed)
    ids = np.array(train_goc["trail_id"].unique())
    rng.shuffle(ids)
    goc_cua_con = train_con["trail_id"].str.rsplit("_", n=1).str[0].astype(int)
    Xs, ys, gs = [], [], []
    for fold in np.array_split(ids, n_folds):
        st = StatsChuoi(train_goc[~train_goc["trail_id"].isin(fold)], cat, chuoi=chuoi, top_n=top_n, extra=True)
        X, y, g = tao_dong(st, cat, make_samples(train_con[goc_cua_con.isin(fold).to_numpy()], cat))
        Xs.append(X); ys.append(y); gs += g
    st_full = StatsChuoi(train_goc, cat, chuoi=chuoi, top_n=top_n, extra=True)
    Xv, yv, gv = tao_dong(st_full, cat, make_samples(con["validation"], cat))
    return dict(X=np.vstack(Xs), y=np.concatenate(ys), g=gs, Xv=Xv, yv=yv, gv=gv, st=st_full, cat=cat)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2])
    ap.add_argument("--bien_the", nargs="*", default=["goc", "chuoi"])
    ap.add_argument("--top_n", type=int, default=80)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "v2.csv"))
    args = ap.parse_args()
    rows = []
    for city in args.cities:
        df = lam_sach(doc_thanh_pho(city)[0])
        for seed in args.seeds:
            goc, con = chia_tap_goc(df, seed)
            # Doi chung Markov tren hanh trinh goc (khong dem lap)
            models = Models(goc["train"])
            mk = danh_gia_thong_ke(models, split_prefix_target(con["test"]), models.score_markov)
            rows.append(dict(thanh_pho=city, seed=seed, bien_the="Markov (goc)",
                             **{f"test_{k}": v for k, v in mk.items()}))
            for ten in args.bien_the:
                t0 = time.time()
                data = du_lieu_huan_luyen(goc, con, seed, chuoi=(ten == "chuoi"), top_n=args.top_n)
                m = fit_ranker_model(data, seed)
                st, cat = data["st"], data["cat"]
                del data
                rv = danh_gia(m, st, cat, make_samples(con["validation"], cat))
                rt = danh_gia(m, st, cat, make_samples(con["test"], cat))
                rows.append(dict(thanh_pho=city, seed=seed, bien_the=ten, so_cay=m.best_iteration_ or m.n_estimators,
                                 **{f"val_{k}": v for k, v in rv.items()}, **{f"test_{k}": v for k, v in rt.items()}))
                pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
                print(f"{city:<9} seed {seed} {ten:<6} val Hit@10 {rv['Hit@10']:.3f} | test Hit@10 {rt['Hit@10']:.3f}, "
                      f"Hit@1 {rt['Hit@1']:.3f}, MRR {rt['MRR']:.3f} | Markov {mk['Hit@10']:.3f} "
                      f"({time.time() - t0:.0f}s)", flush=True)
    out = pd.DataFrame(rows)
    cols = ["val_Hit@10", "test_Hit@1", "test_Hit@5", "test_Hit@10", "test_MRR", "test_NDCG@10"]
    print("\nTrung binh theo thanh pho:")
    print(out.groupby(["thanh_pho", "bien_the"], sort=False)[cols].mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

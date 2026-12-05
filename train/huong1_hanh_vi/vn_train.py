# -*- coding: utf-8 -*-
"""
Huan luyen / danh gia mo hinh goi y diem tiep theo tren DU LIEU VIET NAM (YFCC100M + dia diem Wikidata va diem
nong; vn_hanh_trinh.py). Dung NGUYEN quy trinh TripBuilder: chia 70/10/20 theo hanh trinh (cach chia v2, thong
ke tren hanh trinh goc, out-of-fold), 5 cach chia (seed 0-4), bao cao tren TEST.
Mo hinh: Ngau nhien, Popularity, Markov, Item-CF, EASE, LightGBM Ranker (v2 + dac trung chuoi).

CHAY (tu thu muc tripbuilder):
    python train/huong1_hanh_vi/vn_train.py ha_noi tp_hcm
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import os
import time
import warnings
import pandas as pd

from ms_pipeline import Models, split_prefix_target
from ms_train_ranker import build_catalog, make_samples, fit_ranker_model
from tb_chuoi import danh_gia
from tb_hanh_vi import HanhVi, chuoi_va_user, danh_gia_rieng
from tb_train import danh_gia_thong_ke, KS, HERE
from tb_v2 import chia_tap_goc, du_lieu_huan_luyen

warnings.filterwarnings("ignore")
COLS = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]


def doc_vn(city):
    d = os.path.join(HERE, "du_lieu_train", "yfcc", city)
    f_mr = os.path.join(d, f"{city}-dia-diem-mo-rong.csv")
    dd = pd.read_csv(f_mr if os.path.exists(f_mr) else os.path.join(d, f"{city}-dia-diem.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(d, f"{city}-luot-ghe.csv"), encoding="utf-8-sig", parse_dates=["t_dau", "t_cuoi"])
    lg = lg.merge(dd[["clus", "nhom", "latitude", "longitude", "time"]], on="clus", how="left")
    df = pd.DataFrame({"trail_id": lg["trail_id"].astype(int), "user_id": lg["user_id"].astype(str),
                       "venue_id": lg["clus"].astype(int), "venue_category": lg["nhom"], "latitude": lg["latitude"],
                       "longitude": lg["longitude"], "timestamp": lg["t_dau"], "t_cuoi": lg["t_cuoi"],
                       "so_anh": lg["so_anh"], "thoi_gian_tham_quan": lg["time"]})
    return df.sort_values(["trail_id", "timestamp"], kind="stable").reset_index(drop=True), dd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cities", nargs="+")
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--out", default=os.path.join(HERE, "results", "vn_ket_qua.csv"))
    args = ap.parse_args()
    rows = []
    for city in args.cities:
        df, dd = doc_vn(city)
        for seed in args.seeds:
            t0 = time.time()
            goc, con = chia_tap_goc(df, seed)
            cat = build_catalog(goc["train"])
            n_poi = len(cat["venues"])
            base = dict(thanh_pho=city, seed=seed, so_dia_diem=n_poi)
            rows.append(dict(base, mo_hinh="Ngau nhien (ly thuyet)", **{f"Hit@{k}": min(k, n_poi) / n_poi for k in KS}))
            models = Models(goc["train"])
            sp = split_prefix_target(con["test"])
            for ten, fn in [("Popularity", models.score_popularity), ("Markov", models.score_markov)]:
                rows.append(dict(base, mo_hinh=ten, **danh_gia_thong_ke(models, sp, fn)))
            hv = HanhVi(*chuoi_va_user(goc["train"], cat), n_poi)
            r = danh_gia_rieng(hv, make_samples(con["test"], cat))
            rows.append(dict(base, mo_hinh="Item-CF", **r["itemcf"]))
            rows.append(dict(base, mo_hinh="EASE", **r["ease"]))
            data = du_lieu_huan_luyen(goc, con, seed, chuoi=True)
            m = fit_ranker_model(data, seed)
            st = data["st"]
            del data
            rt = danh_gia(m, st, cat, make_samples(con["test"], cat))
            rows.append(dict(base, mo_hinh="LightGBM Ranker (de xuat)", so_cay=m.best_iteration_ or m.n_estimators, **rt))
            pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
            g = {x["mo_hinh"]: x for x in rows if x["thanh_pho"] == city and x["seed"] == seed}
            print(f"{city:<7} seed {seed}: {rt['n_eval']} mau test | Hit@10 Pop {g['Popularity']['Hit@10']:.3f}, Markov "
                  f"{g['Markov']['Hit@10']:.3f}, LightGBM {rt['Hit@10']:.3f} | Hit@1 Markov {g['Markov']['Hit@1']:.3f}, "
                  f"LightGBM {rt['Hit@1']:.3f} ({time.time() - t0:.0f}s)", flush=True)
    out = pd.DataFrame(rows)
    tb = out.groupby(["thanh_pho", "mo_hinh"], sort=False)[COLS].agg(["mean", "std"])
    print("\nTheo thanh pho (TB ± do lech chuan qua 5 cach chia):")
    print(pd.DataFrame({c: tb[c]["mean"].map("{:.3f}".format) + " ± " + tb[c]["std"].fillna(0).map("{:.3f}".format)
                        for c in COLS}).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
DANH GIA LICH TRINH (OR-Tools + mo hinh) TREN DU LIEU TOUR VIET NAM - tra loi cau hoi "mo hinh hoc may co giup
de xuat hanh trinh tot hon khong?" (giong tb_lich_trinh.py cho TripBuilder).

BAI TOAN: moi NGAY lich trinh trong tap TEST (chia theo nhom tour, tour_train.chia_theo_nhom): cho diem xuat phat
(diem dau cua ngay), K = so diem con lai, quy thoi gian = thoi gian can de di DUNG lo trinh that theo mo hinh di
chuyen cua ung dung (lap_lich_vn: <= 1 km di bo, xa hon taxi) + thoi gian tham quan -> chon va sap xep K diem.
Ung vien: moi dia diem trong 30 km quanh diem xuat phat (ap dung chung cho MOI phuong phap).

PHUONG PHAP
  TopK-LightGBM   : K diem LightGBM cao nhat, sap theo lang gieng gan nhat (khong rang buoc)
  OR-Pop          : OR-Tools, phan thuong = do pho bien
  OR-Markov       : OR-Tools, phan thuong = P(v | xuat phat) + epsilon * pho bien
  OR-LightGBM-2buoc: OR-Tools, phan thuong = P(ghe buoc 1) + P(ghe buoc 2) uoc luong bang LightGBM
  OR-Hybrid       : alpha * LightGBM-2buoc + (1 - alpha) * pho bien, alpha CHON TREN VALIDATION
DANH GIA: Precision / Recall / F1 tap dia diem (khong tinh diem xuat phat), pairs-F1, ty le kha thi. 5 seed.

CHAY (tu thu muc tripbuilder):
    python train/huong1_hanh_vi/tour_lich_trinh.py
    python train/huong1_hanh_vi/tour_lich_trinh.py --seeds 0 --n_ngay 100
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import os
import time
import warnings

import numpy as np
import pandas as pd

from ms_train_ranker import fit_ranker_model, haversine_vec
from tb_lich_trinh import (giai_or, lang_gieng, mau, thuong_lgbm, thuong_lgbm_nhieu_buoc, thuong_markov, chuan,
                           prf, pairs_f1, thoi_luong)
from tb_train import HERE
from tb_v2 import du_lieu_huan_luyen
from tour_train import chia_theo_nhom
from vn_train import doc_vn

warnings.filterwarnings("ignore")
ALPHAS = (0.0, 0.25, 0.5, 0.75, 1.0)
BAN_KINH_KM = 30.0
GAP = 90.0


def ma_tran_phut(cat):
    """Thoi gian di chuyen (phut) giua moi cap dia diem theo mo hinh cua ung dung (lap_lich_vn)."""
    lat, lon = cat["lat"], cat["lon"]
    km = np.vstack([haversine_vec(lat[i], lon[i], lat, lon) for i in range(len(lat))]) * 1.3
    toc = np.where(km <= 15, 22.0, 35.0)
    return np.where(km <= 1.0, km / 4.5 * 60, 5.0 + km / toc * 60), km


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--n_ngay", type=int, default=300)
    ap.add_argument("--n_val", type=int, default=100)
    ap.add_argument("--du_lieu", default="tour_vn")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "tour_lich_trinh.csv"))
    args = ap.parse_args()
    df, dd = doc_vn(args.du_lieu)
    N = pd.read_csv(os.path.join(HERE, "du_lieu_train", args.du_lieu, f"{args.du_lieu}-ngay.csv"), encoding="utf-8-sig")
    nhom = N.set_index("trail_id")["nhom_tour"]
    tg_tham = dd.set_index("clus")["time"] / 60.0
    rows = []
    for seed in args.seeds:
        t0 = time.time()
        goc, con = chia_theo_nhom(df, nhom, seed)
        data = du_lieu_huan_luyen(goc, con, seed, chuoi=True)
        model = fit_ranker_model(data, seed).booster_
        st, cat = data["st"], data["cat"]
        del data
        V, vi = len(cat["venues"]), cat["venue_index"]
        T, KM = ma_tran_phut(cat)
        dwell = np.array([float(tg_tham.get(v, 30.0)) for v in cat["venues"]])
        pop = st.pop.astype(float)

        def tao_ca(tap, n):
            cases = []
            for tid, g in tap.sort_values(["trail_id", "timestamp"]).groupby("trail_id"):
                seq = list(dict.fromkeys(g["venue_id"]))
                if len(seq) < 3 or any(v not in vi for v in seq):
                    continue
                truth = [vi[v] for v in seq]
                cases.append(dict(user=g["user_id"].iloc[0], truth=truth, budget=thoi_luong(truth, T, dwell) + 1e-6))
            rng = np.random.default_rng(seed)
            if len(cases) > n:
                cases = [cases[i] for i in sorted(rng.choice(len(cases), n, replace=False))]
            return cases

        def gan(start, p):            # chi giu ung vien trong ban kinh (chung cho moi phuong phap)
            return np.where(KM[start] <= BAN_KINH_KM, p, 0.0)

        ca_val, cases = tao_ca(goc["validation"], args.n_val), tao_ca(goc["test"], args.n_ngay)
        f1_a = {}
        for a in ALPHAS:
            f = []
            for c in ca_val:
                s = c["truth"][0]
                p2 = thuong_lgbm_nhieu_buoc(model, st, cat, mau(c["user"], [s], 8, 0, GAP), V)
                rt = giai_or(s, gan(s, a * chuan(p2) + (1 - a) * chuan(pop)), T, dwell, c["budget"], len(c["truth"]) - 1)
                f.append(prf(rt, c["truth"])[2])
            f1_a[a] = float(np.mean(f))
        alpha = max(f1_a, key=f1_a.get)
        kq = {m: [] for m in ["TopK-LightGBM", "OR-Pop", "OR-Markov", "OR-LightGBM-2buoc", "OR-Hybrid"]}
        for c in cases:
            s, truth, K, B = c["truth"][0], c["truth"], len(c["truth"]) - 1, c["budget"]
            s0 = mau(c["user"], [s], 8, 0, GAP)
            p1 = gan(s, thuong_lgbm(model, st, cat, s0, V))
            p2 = thuong_lgbm_nhieu_buoc(model, st, cat, s0, V)
            routes = {"TopK-LightGBM": lang_gieng(s, [v for v in np.argsort(-p1) if v != s and p1[v] > 0][:K], T)}
            for ten, pr in [("OR-Pop", pop), ("OR-Markov", thuong_markov(st, s, V)), ("OR-LightGBM-2buoc", p2),
                            ("OR-Hybrid", alpha * chuan(p2) + (1 - alpha) * chuan(pop))]:
                routes[ten] = giai_or(s, gan(s, pr), T, dwell, B, K)
            for ten, rt in routes.items():
                P, R, F = prf(rt, truth)
                kq[ten].append(dict(P=P, R=R, F1=F, pairsF1=pairs_f1(rt, truth), so_diem=len(rt) - 1,
                                    kha_thi=float(thoi_luong(rt, T, dwell) <= B + 1e-6)))
        for ten, v in kq.items():
            rows.append(dict(seed=seed, phuong_phap=ten, so_ngay=len(v), alpha=alpha, **pd.DataFrame(v).mean().to_dict()))
        pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
        print(f"seed {seed}: {len(cases)} ngay test | alpha {alpha} (F1 val {', '.join(f'{k}:{v:.3f}' for k, v in f1_a.items())})"
              f" | F1 " + ", ".join(f"{k} {np.mean([x['F1'] for x in v]):.3f}" for k, v in kq.items())
              + f" ({time.time() - t0:.0f}s)", flush=True)
    out = pd.DataFrame(rows)
    cols = ["P", "R", "F1", "pairsF1", "so_diem", "kha_thi"]
    tb = out.groupby("phuong_phap", sort=False)[cols].agg(["mean", "std"])
    print(f"\nTrung binh {len(args.seeds)} seed (± do lech chuan):")
    print(pd.DataFrame({c: tb[c]["mean"].map("{:.3f}".format) + " ± " + tb[c]["std"].fillna(0).map("{:.3f}".format)
                        for c in cols}).to_string())
    print(f"alpha chon theo seed: {out.groupby('seed')['alpha'].first().tolist()}")
    print(f"Da luu {args.out}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
Huan luyen / danh gia mo hinh goi y diem tiep theo tren DU LIEU LICH TRINH TOUR VIET NAM (tour_chuoi.py ->
du_lieu_train/tour_vn). Moi "hanh trinh" = 1 ngay cua 1 tour; "nguoi dung" = nhom tour gan trung.

CHIA TAP: 70/10/20 THEO NHOM TOUR GAN TRUNG (cac tour cung tuyen, khac ngay khoi hanh / gia nam cung 1 tap) ->
khong co ban sao cua lich trinh test trong train. De doi chieu, chay them cach chia NGAY THO theo tung ngay
(--cach ngay) de thay muc do ro ri / thoi phong neu khong gom nhom.
Quy trinh con lai giong vn_train.py (tb_v2: thong ke tren hanh trinh goc, out-of-fold, early stopping tren val,
bao cao tren TEST, seed 0-4). Bao cao them theo tung VUNG (tap test loc theo vung cua ngay).

Luu y: gio cua luot ghe la GIA LAP theo thu tu (tour_chuoi.py) -> dac trung gio chi phan anh vi tri trong ngay.

CHAY (tu thu muc tripbuilder):
    python train/huong1_hanh_vi/tour_train.py                 # chia theo nhom (chinh)
    python train/huong1_hanh_vi/tour_train.py --cach ngay     # chia ngay tho (doi chieu)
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

from ms_pipeline import Models, split_prefix_target
from ms_train_ranker import build_catalog, make_samples, fit_ranker_model, haversine_vec
from tb_chuoi import danh_gia
from tb_hanh_vi import HanhVi, chuoi_va_user, danh_gia_rieng
from tb_train import danh_gia_thong_ke, tach_mau, chi_so, KS, HERE
from tb_v2 import chia_tap_goc, du_lieu_huan_luyen
from vn_train import doc_vn

warnings.filterwarnings("ignore")
COLS = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]
VUNG_BAO_CAO = 80          # chi bao cao rieng vung co >= 80 ngay (>= 2 diem)


def chia_theo_nhom(df, nhom, seed):
    """Nhu tb_v2.chia_tap_goc nhung xao tron va cat theo NHOM TOUR (moi nhom nam tron trong 1 tap)."""
    L = df.groupby("trail_id").size()
    ids = L[L >= 2].index
    g = nhom.reindex(ids)
    nh = np.array(sorted(g.unique()))
    rng = np.random.default_rng(seed)
    rng.shuffle(nh)
    # cat theo so NGAY tich luy (nhom co kich thuoc khac nhau) de ty le 70/10/20 tinh tren so hanh trinh
    co = g.value_counts().reindex(nh).cumsum().to_numpy() / len(ids)
    i7, i8 = int(np.searchsorted(co, 0.7, side="right")), int(np.searchsorted(co, 0.8, side="right"))
    i8 = max(i8, i7 + 1)                           # validation luon co >= 1 nhom
    cat_ = {"train": nh[:i7], "validation": nh[i7:i8], "test": nh[i8:]}
    goc = {k: df[df["trail_id"].isin(g.index[g.isin(v)])] for k, v in cat_.items()}
    con = {k: tach_mau(v) for k, v in goc.items()}
    return goc, con


def pho_bien_lan_can(train, cat, samples, ban_kinh_km=15.0):
    """Baseline manh hon Popularity toan quoc: chi xep hang cac diem trong ban_kinh_km quanh diem vua tham
    (theo so lan xuat hien trong train), bo cac diem da di trong ngay. Kiem tra mo hinh co hoc hon 'diem noi tieng
    gan day' khong."""
    dem = train["venue_id"].value_counts()
    pop = dem.reindex(cat["venues"]).fillna(0).to_numpy()
    ranks = []
    for s in samples:
        if s["target"] < 0:
            continue
        last = s["prefix"][-1]
        sc = pop.astype(float).copy()
        if last >= 0 and not np.isnan(cat["lat"][last]):
            kc = haversine_vec(cat["lat"][last], cat["lon"][last], cat["lat"], cat["lon"])
            sc[~(kc <= ban_kinh_km)] = -np.inf
        sc[[p for p in s["prefix"] if p >= 0]] = -np.inf
        t = s["target"]
        ranks.append(np.inf if not np.isfinite(sc[t]) else int((sc > sc[t]).sum()) + 1)
    return chi_so(ranks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--cach", default="nhom", choices=["nhom", "ngay"])
    ap.add_argument("--du_lieu", default="tour_vn", help="tour_vn (do tu dien) hoac tour_vn_ner (NER + gan dung)")
    ap.add_argument("--out")
    args = ap.parse_args()
    out_f = args.out or os.path.join(HERE, "results", f"{args.du_lieu}_{args.cach}.csv")
    df, dd = doc_vn(args.du_lieu)
    N = pd.read_csv(os.path.join(HERE, "du_lieu_train", args.du_lieu, f"{args.du_lieu}-ngay.csv"), encoding="utf-8-sig")
    nhom = N.set_index("trail_id")["nhom_tour"]
    vung = N.set_index("trail_id")["vung"].fillna("")
    L = df.groupby("trail_id").size()
    dem_vung = vung.reindex(L[L >= 2].index).value_counts()
    ds_vung = [v for v, n in dem_vung.items() if v and n >= VUNG_BAO_CAO]
    print(f"{(L >= 2).sum()} ngay (>= 2 diem), {df['venue_id'].nunique()} dia diem, {nhom.nunique()} nhom tour | "
          f"vung bao cao rieng: {ds_vung}", flush=True)
    rows = []
    for seed in args.seeds:
        t0 = time.time()
        goc, con = chia_theo_nhom(df, nhom, seed) if args.cach == "nhom" else chia_tap_goc(df, seed)
        cat = build_catalog(goc["train"])
        n_poi = len(cat["venues"])
        models = Models(goc["train"])
        hv = HanhVi(*chuoi_va_user(goc["train"], cat), n_poi)
        data = du_lieu_huan_luyen(goc, con, seed, chuoi=True)
        m = fit_ranker_model(data, seed)
        st = data["st"]
        del data
        # danh gia: toan bo test + tung vung
        test_goc_id = con["test"]["trail_id"].astype(str).str.split("_").str[0].astype(int)
        for ten_vung in ["Tất cả"] + ds_vung:
            te = con["test"] if ten_vung == "Tất cả" else con["test"][vung.reindex(test_goc_id).to_numpy() == ten_vung]
            if te["trail_id"].nunique() < 5:
                continue
            base = dict(cach_chia=args.cach, vung=ten_vung, seed=seed, so_dia_diem=n_poi)
            rows.append(dict(base, mo_hinh="Ngau nhien (ly thuyet)", **{f"Hit@{k}": min(k, n_poi) / n_poi for k in KS}))
            sp = split_prefix_target(te)
            for ten, fn in [("Popularity", models.score_popularity), ("Markov", models.score_markov)]:
                rows.append(dict(base, mo_hinh=ten, **danh_gia_thong_ke(models, sp, fn)))
            sm = make_samples(te, cat)
            rows.append(dict(base, mo_hinh="Pho bien lan can (15 km)", **pho_bien_lan_can(goc["train"], cat, sm)))
            r = danh_gia_rieng(hv, sm)
            rows.append(dict(base, mo_hinh="Item-CF", **r["itemcf"]))
            rows.append(dict(base, mo_hinh="EASE", **r["ease"]))
            rt = danh_gia(m, st, cat, sm)
            rows.append(dict(base, mo_hinh="LightGBM Ranker (de xuat)", so_cay=m.best_iteration_ or m.n_estimators, **rt))
        pd.DataFrame(rows).to_csv(out_f, index=False, encoding="utf-8-sig")
        g = {x["mo_hinh"]: x for x in rows if x["seed"] == seed and x["vung"] == "Tất cả"}
        print(f"seed {seed} ({args.cach}): {g['LightGBM Ranker (de xuat)']['n_eval']} mau test | Hit@10 Pop "
              f"{g['Popularity']['Hit@10']:.3f}, Markov {g['Markov']['Hit@10']:.3f}, EASE {g['EASE']['Hit@10']:.3f}, "
              f"LightGBM {g['LightGBM Ranker (de xuat)']['Hit@10']:.3f} ({time.time() - t0:.0f}s)", flush=True)
    out = pd.DataFrame(rows)
    tb = out.groupby(["vung", "mo_hinh"], sort=False)[COLS].agg(["mean", "std"])
    print(f"\nCach chia '{args.cach}' (TB ± do lech chuan qua {len(args.seeds)} seed):")
    print(pd.DataFrame({c: tb[c]["mean"].map("{:.3f}".format) + " ± " + tb[c]["std"].fillna(0).map("{:.3f}".format)
                        for c in COLS}).to_string())
    print(f"\nDa luu {out_f}")


if __name__ == "__main__":
    main()

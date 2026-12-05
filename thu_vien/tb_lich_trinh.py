# -*- coding: utf-8 -*-
"""
BUOC 5 - LAP LICH TRINH CA NHAN HOA + TOI UU DA RANG BUOC tren TripBuilder (Rome, Florence, Pisa).

BAI TOAN (Orienteering / Prize-collecting TSP): cho diem xuat phat, gio bat dau va quy thoi gian cua 1 chuyen
di THAT trong tap TEST (cach chia v2, seed 0), chon va sap xep cac dia danh de TOI DA tong "phan thuong" voi:
  - rang buoc thoi gian : sum(thoi gian di bo + thoi gian tham quan) <= quy thoi gian (= thoi luong chuyen that
                          tu anh dau den anh cuoi + thoi gian tham quan diem cuoi)
  - rang buoc so diem    : <= K (= so dia danh cua chuyen that, khong tinh diem xuat phat)
  - di bo                : van toc 4.5 km/h tren duong chim bay x he so duong vong 1.3
  - thoi gian tham quan  : cot "time" cua TripBuilder (uoc luong tu du lieu cua tac gia, 2-60 phut / dia danh)
  (Gio mo cua, gia ve: KHONG co trong du lieu -> ngoai pham vi, ghi trong han che.)

PHUONG PHAP
  TopK-LightGBM   : K diem diem LightGBM cao nhat (tu diem xuat phat), sap theo lang gieng gan nhat, KHONG rang buoc
  Greedy-LightGBM : di tung buoc, moi buoc chon diem LightGBM cao nhat (tien to = cac diem da chon) con kha thi
  OR-Pop          : OR-Tools, phan thuong = do pho bien (khong ca nhan hoa)
  OR-Markov       : OR-Tools, phan thuong = P(v | diem xuat phat) (Markov) + epsilon * pho bien
  OR-LightGBM     : OR-Tools, phan thuong = diem LightGBM (softmax tren tap ung vien) tu diem xuat phat
  OR-LightGBM-2buoc: OR-Tools, phan thuong = P(ghe o buoc 1) + P(ghe o buoc 2) uoc luong bang chinh LightGBM
  OR-Hybrid       : OR-Tools, phan thuong = alpha * LightGBM-2buoc + (1 - alpha) * pho bien (chuan hoa ve [0,1]),
                    alpha CHON TREN CHUYEN VALIDATION

DANH GIA (so voi chuyen THAT): Precision / Recall / F1 tren tap dia danh (khong tinh diem xuat phat),
pairs-F1 (dung thu tu tung cap, Chen va cs. CIKM 2016), ty le kha thi, thoi gian giai.

CHAY:
    python tb_lich_trinh.py --cities pisa --n_trails 50
    python tb_lich_trinh.py                         # 3 thanh pho, toi da 300 chuyen / thanh pho
"""

import argparse
import json
import math
import os
import time
import warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from ms_train_ranker import build_catalog, haversine_vec
from tb_chuoi import StatsChuoi, ung_vien, dac_trung
from tb_du_lieu import THANH_PHO, doc_thanh_pho
from tb_train import lam_sach, HERE
from tb_v2 import chia_tap_goc

warnings.filterwarnings("ignore")
VAN_TOC_KMH, DUONG_VONG = 4.5, 1.3
N_UNG_VIEN = 30
SOLVER_MS = 300
ALPHAS = (0.25, 0.5, 0.75, 1.0)          # trong so LightGBM trong OR-Hybrid, chon tren validation


# ----------------------------------------------------------------------------
# Rang buoc
# ----------------------------------------------------------------------------
def ma_tran_di_bo(cat):
    lat, lon = cat["lat"], cat["lon"]
    D = np.vstack([haversine_vec(lat[i], lon[i], lat, lon) for i in range(len(lat))])
    return D * DUONG_VONG / VAN_TOC_KMH * 60          # phut


def thoi_luong(route, T, dwell):
    """route: [xuat phat, d1, d2, ...]; tong phut = tham quan moi diem + di bo giua cac diem."""
    return sum(dwell[v] for v in route) + sum(T[a, b] for a, b in zip(route[:-1], route[1:]))


# ----------------------------------------------------------------------------
# Diem so (phan thuong)
# ----------------------------------------------------------------------------
def mau(user, prefix, gio, thu, gap):
    return dict(user=user, prefix=list(prefix), target=-1, hour=int(gio) % 24, gap=gap, dow=thu)


def diem_lgbm(model, st, cat, s):
    cand = ung_vien(st, cat, s)
    sc = model.predict(dac_trung(st, cat, s, cand))
    return cand, sc


def thuong_lgbm(model, st, cat, s, V):
    cand, sc = diem_lgbm(model, st, cat, s)
    p = np.zeros(V)
    e = np.exp(sc - sc.max())
    p[cand] = e / e.sum()
    return p


def thuong_lgbm_nhieu_buoc(model, st, cat, s, V, m=8):
    """P(ghe o buoc 1) + P(ghe o buoc 2) ~ p1 + sum_v p1(v) * p2(. | xuat phat, v) (top-m v theo p1)."""
    p1 = thuong_lgbm(model, st, cat, s, V)
    p = p1.copy()
    top = [v for v in np.argsort(-p1) if v not in s["prefix"]][:m]
    w = p1[top] / max(p1[top].sum(), 1e-12)
    for v, wv in zip(top, w):
        s2 = dict(s, prefix=s["prefix"] + [int(v)])
        p += wv * thuong_lgbm(model, st, cat, s2, V)
    return p


def chuan(x):
    return x / max(x.max(), 1e-12)


def thuong_markov(st, start, V):
    p = st.pop / st.pop.sum() * 1e-3
    d, tot = st.trans.get(start), st.trans_tot.get(start, 0)
    if d and tot:
        for b, n in d.items():
            p[b] += n / tot
    return p


# ----------------------------------------------------------------------------
# OR-Tools: Orienteering voi rang buoc thoi gian + so diem
# ----------------------------------------------------------------------------
def giai_or(start, prize, T, dwell, budget, K, solver_ms=SOLVER_MS):
    order = [v for v in np.argsort(-prize) if v != start and prize[v] > 0][:N_UNG_VIEN]
    nodes = [start] + order                     # 0 = xuat phat; cuoi = nut ket thuc ao
    n = len(nodes) + 1
    end = n - 1
    pmax = max(prize[order].max(), 1e-12) if order else 1.0

    def t(i, j):                                # thoi gian (don vi 0.1 phut, LAM TRON LEN -> luon kha thi)
        if i == end:
            return 0
        if j == end:
            return int(math.ceil(10 * dwell[nodes[i]]))
        return int(math.ceil(10 * (dwell[nodes[i]] + T[nodes[i], nodes[j]])))

    mgr = pywrapcp.RoutingIndexManager(n, 1, [0], [end])
    r = pywrapcp.RoutingModel(mgr)
    ti = r.RegisterTransitCallback(lambda a, b: t(mgr.IndexToNode(a), mgr.IndexToNode(b)))
    r.AddDimension(ti, 0, int(math.floor(10 * budget)), True, "tg")       # quy thoi gian lam tron XUONG
    di = r.RegisterTransitCallback(lambda a, b: int(round(T[nodes[mgr.IndexToNode(a)], nodes[mgr.IndexToNode(b)]]))
                                   if mgr.IndexToNode(a) != end and mgr.IndexToNode(b) != end else 0)
    r.SetArcCostEvaluatorOfAllVehicles(di)       # chi phi phu: tong phut di bo (nho so voi phan thuong)
    ci = r.RegisterUnaryTransitCallback(lambda a: 0 if mgr.IndexToNode(a) in (0, end) else 1)
    r.AddDimension(ci, 0, int(K), True, "dem")
    for k in range(1, n - 1):
        r.AddDisjunction([mgr.NodeToIndex(k)], int(round(100000 * prize[nodes[k]] / pmax)) + 1)
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.FromMilliseconds(solver_ms)
    sol = r.SolveWithParameters(p)
    if sol is None:
        return [start]
    route, idx = [], r.Start(0)
    while not r.IsEnd(idx):
        route.append(nodes[mgr.IndexToNode(idx)])
        idx = sol.Value(r.NextVar(idx))
    return route


def lang_gieng(start, chon, T):
    route, con = [start], list(chon)
    while con:
        j = min(con, key=lambda v: T[route[-1], v])
        route.append(j)
        con.remove(j)
    return route


def greedy_lgbm(model, st, cat, user, start, gio0, thu, gap, T, dwell, budget, K):
    route, tg = [start], dwell[start]
    while len(route) - 1 < K:
        cand, sc = diem_lgbm(model, st, cat, mau(user, route, gio0 + tg / 60, thu, gap))
        chon = None
        for i in np.argsort(-sc):
            v = cand[i]
            if v in route:
                continue
            if tg + T[route[-1], v] + dwell[v] <= budget:
                chon = v
                break
        if chon is None:
            break
        tg += T[route[-1], chon] + dwell[chon]
        route.append(chon)
    return route


# ----------------------------------------------------------------------------
# Chi so
# ----------------------------------------------------------------------------
def prf(pred, truth):
    p, t = set(pred[1:]), set(truth[1:])
    if not p or not t:
        return 0.0, 0.0, 0.0
    k = len(p & t)
    P, R = k / len(p), k / len(t)
    return P, R, (2 * P * R / (P + R) if k else 0.0)


def pairs_f1(pred, truth):
    cap = lambda s: {(a, b) for i, a in enumerate(s) for b in s[i + 1:]}
    cp, ct = cap(pred), cap(truth)
    if not cp or not ct:
        return 0.0
    k = len(cp & ct)
    P, R = k / len(cp), k / len(ct)
    return 2 * P * R / (P + R) if k else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cities", nargs="*", default=THANH_PHO)
    ap.add_argument("--n_trails", type=int, default=300)
    ap.add_argument("--n_val", type=int, default=100, help="so chuyen validation de chon alpha")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "lich_trinh.csv"))
    args = ap.parse_args()
    rows, vi_du = [], {}
    for city in args.cities:
        df_raw, cl = doc_thanh_pho(city)
        df = lam_sach(df_raw)
        goc, con = chia_tap_goc(df, args.seed)
        cat = build_catalog(goc["train"])
        st = StatsChuoi(goc["train"], cat, chuoi=True, top_n=80, extra=True)
        model = lgb.Booster(model_file=os.path.join(HERE, "models", f"ranker_{city}.txt"))
        V, vi = len(cat["venues"]), cat["venue_index"]
        T = ma_tran_di_bo(cat)
        tgq = cl.set_index("clus")["time"] / 60
        dwell = np.array([float(tgq.get(v, 5.0)) for v in cat["venues"]])
        tr = goc["train"].sort_values(["trail_id", "timestamp"])
        gap = float((tr.groupby("trail_id")["timestamp"].diff().dt.total_seconds() / 60).median())

        # chuyen: >= 3 dia danh khac nhau, moi dia danh co trong catalog
        def tao_ca(tap, n):
            cases = []
            for tid, g in tap.sort_values(["trail_id", "timestamp"]).groupby("trail_id"):
                seq = list(dict.fromkeys(g["venue_id"]))
                if len(seq) < 3 or any(v not in vi for v in seq):
                    continue
                budget = (g["t_cuoi"].max() - g["timestamp"].min()).total_seconds() / 60 + float(tgq.get(seq[-1], 5.0))
                cases.append(dict(user=g["user_id"].iloc[0], truth=[vi[v] for v in seq], budget=max(budget, 30.0),
                                  gio=g["timestamp"].iloc[0].hour + g["timestamp"].iloc[0].minute / 60,
                                  thu=g["timestamp"].iloc[0].dayofweek))
            rng = np.random.default_rng(args.seed)
            if len(cases) > n:
                cases = [cases[i] for i in sorted(rng.choice(len(cases), n, replace=False))]
            return cases

        cases = tao_ca(goc["test"], args.n_trails)
        # chon alpha cua OR-Hybrid tren chuyen VALIDATION (khong dung test)
        ca_val = tao_ca(goc["validation"], args.n_val)
        f1_alpha = {}
        for a in ALPHAS:
            f = []
            for c in ca_val:
                start = c["truth"][0]
                pm = thuong_lgbm_nhieu_buoc(model, st, cat, mau(c["user"], [start], c["gio"], c["thu"], gap), V)
                rt = giai_or(start, a * chuan(pm) + (1 - a) * chuan(st.pop.astype(float)), T, dwell, c["budget"],
                             len(c["truth"]) - 1)
                f.append(prf(rt, c["truth"])[2])
            f1_alpha[a] = float(np.mean(f))
        alpha = max(f1_alpha, key=f1_alpha.get)
        print(f"  alpha OR-Hybrid chon tren {len(ca_val)} chuyen validation: {alpha} "
              f"(F1 val: {', '.join(f'{k}: {v:.3f}' for k, v in f1_alpha.items())})", flush=True)
        kha_thi_that = np.mean([thoi_luong(c["truth"], T, dwell) <= c["budget"] + 1e-6 for c in cases])
        print(f"\n=== {city.upper()}: {len(cases)} chuyen test | chuyen THAT kha thi theo mo hinh rang buoc: "
              f"{kha_thi_that:.1%}", flush=True)

        kq = {m: [] for m in ["TopK-LightGBM", "Greedy-LightGBM", "OR-Pop", "OR-Markov", "OR-LightGBM",
                              "OR-LightGBM-2buoc", "OR-Hybrid"]}
        for ci, c in enumerate(cases):
            start, truth, K, B = c["truth"][0], c["truth"], len(c["truth"]) - 1, c["budget"]
            s0 = mau(c["user"], [start], c["gio"], c["thu"], gap)
            p_lgbm = thuong_lgbm(model, st, cat, s0, V)
            routes = {}
            t0 = time.time()
            top = [v for v in np.argsort(-p_lgbm) if v != start][:K]
            routes["TopK-LightGBM"] = (lang_gieng(start, top, T), time.time() - t0)
            t0 = time.time()
            routes["Greedy-LightGBM"] = (greedy_lgbm(model, st, cat, c["user"], start, c["gio"], c["thu"], gap,
                                                     T, dwell, B, K), time.time() - t0)
            p_2b = thuong_lgbm_nhieu_buoc(model, st, cat, s0, V)
            for ten, prize in [("OR-Pop", st.pop.astype(float)), ("OR-Markov", thuong_markov(st, start, V)),
                               ("OR-LightGBM", p_lgbm), ("OR-LightGBM-2buoc", p_2b),
                               ("OR-Hybrid", alpha * chuan(p_2b) + (1 - alpha) * chuan(st.pop.astype(float)))]:
                t0 = time.time()
                routes[ten] = (giai_or(start, prize, T, dwell, B, K), time.time() - t0)
            for ten, (rt, dt) in routes.items():
                P, R, F = prf(rt, truth)
                kq[ten].append(dict(P=P, R=R, F1=F, pairsF1=pairs_f1(rt, truth), so_diem=len(rt) - 1,
                                    kha_thi=float(thoi_luong(rt, T, dwell) <= B + 1e-6), ms=dt * 1000))
            if ci < 5:
                vi_du.setdefault(city, []).append(dict(
                    truth=[int(x) for x in truth], budget=round(B, 1), gio=round(c["gio"], 2),
                    routes={k: [int(x) for x in v[0]] for k, v in routes.items()}))
            if (ci + 1) % 50 == 0:
                print(f"  {ci + 1}/{len(cases)} | F1: " + ", ".join(
                    f"{k} {np.mean([x['F1'] for x in v]):.3f}" for k, v in kq.items()), flush=True)
        for ten, v in kq.items():
            d = pd.DataFrame(v).mean()
            rows.append(dict(thanh_pho=city, phuong_phap=ten, so_chuyen=len(v), alpha_hybrid=alpha, **d.round(4).to_dict()))
        pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
    out = pd.DataFrame(rows)
    cols = ["P", "R", "F1", "pairsF1", "so_diem", "kha_thi", "ms"]
    print("\nKet qua theo thanh pho:")
    print(out.set_index(["thanh_pho", "phuong_phap"])[cols].round(3).to_string())
    print("\nTrung binh 3 thanh pho:")
    print(out.groupby("phuong_phap", sort=False)[cols].mean().round(3).to_string())
    with open(os.path.join(HERE, "demo", "lich_trinh_vi_du.json"), "w", encoding="utf-8") as f:
        json.dump(vi_du, f, ensure_ascii=False)
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

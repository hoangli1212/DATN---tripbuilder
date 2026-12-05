# -*- coding: utf-8 -*-
"""
ABLATION VOI BO LAP LICH TREN BO TOAN QUOC: diem so cua mo hinh goi y co lam LICH 1 NGAY sat ngay di that hon khong?

1. MA TRAN CUNG NGAY toan quoc (NPMI co rut, hoc_cung_ngay.ma_tran, K = 2): hoc tu ngay tap A (tour + anh);
   + tran km / ngay = phan vi 80 km duong bo giua cac diem lien tiep trong ngay tap A, theo vung.
   Luu: models/cung_ngay_toan_quoc.npz (s_A tu A; s_AB tu A + B; s tu tat ca -> ung dung).
2. THI NGHIEM LAP LICH 1 NGAY tren MOI NGAY THAT (>= 3 diem) cua tap B (chon trong so) va C (bao cao 1 lan):
   biet DIEM DAU cua ngay va SO DIEM n -> bo lap lich chon + xep n-1 diem con lai trong vung.
   BO LAP LICH: OR-Tools (giong ung dung): xuat phat tu diem dau, ket thuc tu do; moi ung vien co 'phat bo qua' =
   diem thuong; chi phi = phut di chuyen (ma tran OSRM cua vung; thieu -> chim bay x 1,3 / 30 km/h) x W; gioi han
   n-1 diem (chieu 'so diem'); tim kiem PARALLEL_CHEAPEST_INSERTION + GUIDED_LOCAL_SEARCH 300 ms.
   UNG VIEN: 60 diem thuong cao nhat cua cach do (+ moi diem trong ban kinh 1 km cua diem dau).
   DIEM THUONG (chuan hoa [0, 1] trong ung vien) - cac cach so sanh:
     pho bien (A) | Markov P(.|diem dau) | cung ngay NPMI (A) | LightGBM (mo hinh huong 1 hoc tren A, biet diem dau)
     | LightGBM + cung ngay (trung binh)   ;   va 'LightGBM tuan tu' = chon lan luot diem cao nhat (KHONG toi uu)
   W (trong so di chuyen) chon tren B cho TUNG cach, luoi {0, 0.002, 0.005, 0.01, 0.02, 0.05}.
CHI SO (so voi ngay that, khong tinh diem dau): Jaccard, do phu (ty le diem that duoc chon), km duong bo cua lich,
   km ngay that. Khoang tin cay 95% bootstrap ghep cap (2.000 lan) cho chenh lech so voi 'pho bien'.
Ra: results/lap_lich_toan_quoc.md (+ .csv), models/cung_ngay_toan_quoc.npz
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/danh_gia_lap_lich_toan_quoc.py
"""
import glob
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402
from hoc_cung_ngay import ma_tran  # noqa: E402

TQ = T.TQ
OUT = os.path.join(HERE, "results", "lap_lich_toan_quoc")
SO_UNG_VIEN = 60
MS = 300
LUOI_W = [0.0, 0.002, 0.005, 0.01, 0.02, 0.05]
CACH = ["pho bien", "Markov", "cung ngay (NPMI)", "LightGBM", "LightGBM + cung ngay"]


def ma_tran_duong(dd):
    """(km, phut) duong bo giua moi cap dia diem trong cung vung tu osrm/<vung>.npz; thieu -> chim bay x 1,3, 30 km/h."""
    n = len(dd)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    chim = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                         np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    KM, PH = chim * 1.3, chim * 1.3 / 30 * 60
    so = 0
    for f in glob.glob(os.path.join(TQ, "osrm", "*.npz")):
        z = np.load(f)
        m = z["ma_dd"]
        ok = m >= 0
        ix = m[ok]
        k, p = z["km"][np.ix_(ok, ok)], z["phut"][np.ix_(ok, ok)]
        tot = ~np.isnan(k)
        sub_k, sub_p = KM[np.ix_(ix, ix)], PH[np.ix_(ix, ix)]
        sub_k[tot], sub_p[tot] = k[tot], p[tot]
        KM[np.ix_(ix, ix)], PH[np.ix_(ix, ix)] = sub_k, sub_p
        so += len(ix)
    print(f"  ma tran duong bo OSRM: {so}/{n} dia diem", flush=True)
    return KM, PH


def lap(diem_dau, ung, thuong, n_chon, PH, W):
    """OR-Tools: chon <= n_chon diem trong `ung` (+ diem dau), toi da thuong - W x phut di chuyen."""
    from ortools.constraint_solver import pywrapcp, routing_enums_pb2
    nut = [diem_dau] + list(ung) + [-1]                             # nut cuoi = 'ket thuc tu do' (chi phi 0)
    N = len(nut)
    C = np.zeros((N, N), dtype=np.int64)
    for i in range(N - 1):
        for j in range(N - 1):
            C[i, j] = int(round(PH[nut[i], nut[j]] * W * 1000))
    mgr = pywrapcp.RoutingIndexManager(N, 1, [0], [N - 1])
    r = pywrapcp.RoutingModel(mgr)
    cb = r.RegisterTransitMatrix(C.tolist())
    r.SetArcCostEvaluatorOfAllVehicles(cb)
    dem = r.RegisterUnaryTransitVector([0] + [1] * (N - 2) + [0])
    r.AddDimension(dem, 0, int(n_chon), True, "so_diem")
    for i in range(1, N - 1):
        r.AddDisjunction([mgr.NodeToIndex(i)], int(round(thuong[i - 1] * 1000)) + 1)
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.FromMilliseconds(MS)
    sol = r.SolveWithParameters(p)
    if sol is None:
        return []
    out, i = [], r.Start(0)
    while not r.IsEnd(i):
        nd = mgr.IndexToNode(i)
        if 0 < nd < N - 1:
            out.append(nut[nd])
        i = sol.Value(r.NextVar(i))
    return out


def chuan(x):
    x = np.asarray(x, float)
    lo, hi = np.nanmin(x), np.nanmax(x)
    return np.zeros_like(x) if hi - lo < 1e-12 else (x - lo) / (hi - lo)


def main():
    import lightgbm as lgb
    t0 = time.time()
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    # ---------------- 1. ma tran cung ngay toan quoc
    ngay = {k: [set(c["diem"]) for c in ds if c["tap"] in k and len(set(c["diem"])) >= 2] for k in ("A", "AB", "ABC")}
    s_A, prior = ma_tran(ngay["A"], n)
    s_AB, _ = ma_tran(ngay["AB"], n)
    s_all, _ = ma_tran(ngay["ABC"], n)
    KM, PH = ma_tran_duong(dd)
    tran = {}
    for v, g in pd.DataFrame([dict(v=c["vung"], km=sum(KM[a, b] for a, b in zip(c["diem"][:-1], c["diem"][1:])))
                              for c in ds if c["tap"] == "A" and len(c["diem"]) >= 2]).groupby("v"):
        tran[v] = float(np.percentile(g.km, 80))
    os.makedirs(os.path.join(HERE, "models"), exist_ok=True)
    np.savez_compressed(os.path.join(HERE, "models", "cung_ngay_toan_quoc.npz"), s=s_all, s_A=s_A, s_AB=s_AB,
                        ten=dd.ten.to_numpy(), vung_tran=np.array(list(tran)), km_tran=np.array(list(tran.values())))
    print(f"ma tran cung ngay: A {len(ngay['A'])} ngay, prior {prior:.3f}; tran km P80 {len(tran)} vung ({time.time() - t0:.0f}s)", flush=True)
    # ---------------- 2. chuan bi diem LightGBM (mo hinh hoc tren A)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    S = dict(KC=6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                              np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2)),
             NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd), THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(),
             THOI_GIAN=dd.time.to_numpy() / 3600, XN=dd.so_nguon_xac_nhan.to_numpy(float),
             AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()), TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()),
             WIKI=(dd.co_wiki_vi == True).to_numpy(float), THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    tk = T.ThongKe([c for c in ds if c["tap"] == "A"], n)
    bst = lgb.Booster(model_file=T.MODEL)

    def diem_lgb(tien, ung, c):
        F = T.dac_trung(tk, ung, tien, [], c["gio"][len(tien) - 1], c["mua"], int(c["nguon"] != "tour"), S)
        return bst.predict(F)

    def thuong(cach, f, ung, c):
        if cach == "pho bien":
            return tk.pho_bien[ung]
        if cach == "Markov":
            return tk.P[f, ung] + 1e-3 * tk.pho_bien[ung]
        if cach == "cung ngay (NPMI)":
            return s_A[f, ung] + 1e-3 * tk.pho_bien[ung]
        x = diem_lgb([f], ung, c)
        if cach == "LightGBM":
            return x
        return 0.5 * chuan(x) + 0.5 * chuan(s_A[f, ung])

    def mot_ngay(c, cach, W):
        d = list(dict.fromkeys(c["diem"]))
        f, dung = d[0], set(d[1:])
        ung_all = S["THEO_VUNG"][c["vung"]]
        ung_all = ung_all[ung_all != f]
        k = len(d) - 1
        if cach == "LightGBM tuan tu":                       # chon lan luot, khong toi uu duong di
            chon, tien = [], [f]
            con = ung_all.copy()
            for _ in range(k):
                x = diem_lgb(tien, con, c)
                b = con[int(np.argmax(x))]
                chon.append(b)
                tien.append(b)
                con = con[con != b]
            lich = chon
        else:
            th = np.asarray(thuong(cach, f, ung_all, c), float)
            top = np.argsort(-th)[:SO_UNG_VIEN]
            gan = np.where(S["KC"][f, ung_all] <= 1.0)[0]
            idx = np.unique(np.r_[top, gan])
            lich = lap(f, ung_all[idx], chuan(th[idx]), k, PH, W)
        ch = set(lich)
        km = sum(KM[a, b] for a, b in zip([f] + lich[:-1], lich)) if lich else 0.0
        km_that = sum(KM[a, b] for a, b in zip(d[:-1], d[1:]))
        return dict(jaccard=len(ch & dung) / max(1, len(ch | dung)), do_phu=len(ch & dung) / max(1, len(dung)),
                    so_diem=len(lich), km=km, km_that=km_that)

    ngay_B = [c for c in ds if c["tap"] == "B" and len(set(c["diem"])) >= 3]
    ngay_C = [c for c in ds if c["tap"] == "C" and len(set(c["diem"])) >= 3]
    rng = np.random.default_rng(0)
    mau_B = [ngay_B[i] for i in rng.choice(len(ngay_B), min(400, len(ngay_B)), replace=False)]
    print(f"ngay >= 3 diem: B {len(ngay_B)} (chon W tren {len(mau_B)}), C {len(ngay_C)}", flush=True)
    # ---------------- 3. chon W tren B
    W_tot, bang_W = {}, []
    for cach in CACH:
        tot = None
        for W in LUOI_W:
            j = np.mean([mot_ngay(c, cach, W)["jaccard"] for c in mau_B])
            bang_W.append(dict(cach=cach, W=W, jaccard_B=round(j, 4)))
            if tot is None or j > tot[1]:
                tot = (W, j)
        W_tot[cach] = tot[0]
        print(f"  {cach}: W = {tot[0]} (Jaccard B {tot[1]:.4f}) ({time.time() - t0:.0f}s)", flush=True)
    # ---------------- 4. bao cao mot lan tren C
    rows = []
    for cach in CACH + ["LightGBM tuan tu"]:
        for i, c in enumerate(ngay_C):
            rows.append(dict(cach=cach, i=i, nguon=c["nguon"], vung=c["vung"], n=len(set(c["diem"])),
                             **mot_ngay(c, cach, W_tot.get(cach, 0.0))))
        print(f"  C: {cach} xong ({time.time() - t0:.0f}s)", flush=True)
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    # ---------------- 5. thong ke: TB + chenh lech ghep cap so voi 'pho bien' (bootstrap 2.000)
    goc = R[R.cach == "pho bien"].set_index("i")
    tk_rows = []
    for cach, g in R.groupby("cach", sort=False):
        g = g.set_index("i")
        r = dict(cach=cach, W=W_tot.get(cach, "-"), so_ngay=len(g))
        for m in ["jaccard", "do_phu", "km"]:
            r[m] = round(g[m].mean(), 3)
            dlt = (g[m] - goc[m]).to_numpy()
            bs = [rng.choice(dlt, len(dlt)).mean() for _ in range(2000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            r[f"{m}_chenh"] = f"{dlt.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")
        tk_rows.append(r)
    B_ = pd.DataFrame(tk_rows)
    theo_nguon = R.groupby(["nguon", "cach"]).jaccard.mean().unstack(0).round(3)
    md = ["# Ablation với bộ lập lịch – bộ dữ liệu toàn quốc", "",
          "Thí nghiệm: với **mỗi ngày đi thật có ≥ 3 điểm**, biết điểm đầu và số điểm n, bộ lập lịch OR-Tools chọn và xếp n−1 "
          "điểm còn lại trong vùng (cân bằng điểm thưởng và thời gian đi lại theo đường bộ OSRM). So với ngày thật.",
          f"- Trọng số đi lại W chọn trên B ({len(mau_B)} ngày, lưới {LUOI_W}); **báo cáo một lần trên C ({len(ngay_C)} ngày)**.",
          f"- Ứng viên: {SO_UNG_VIEN} điểm thưởng cao nhất + mọi điểm trong 1 km quanh điểm đầu; OR-Tools {MS} ms / ngày.",
          f"- Ma trận cùng ngày toàn quốc: NPMI co rút (K = 2) học từ {len(ngay['A'])} ngày tập A; lưu `models/cung_ngay_toan_quoc.npz`.",
          "- Chênh lệch so với 'phổ biến' kèm khoảng tin cậy 95% bootstrap ghép cặp; * = khoảng không chứa 0.", "",
          "## Kết quả trên C", "", B_.to_string(index=False), "",
          "## Jaccard theo nguồn", "", theo_nguon.to_string(), "",
          "## Chọn W trên B", "", pd.DataFrame(bang_W).pivot(index="W", columns="cach", values="jaccard_B").to_string(), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

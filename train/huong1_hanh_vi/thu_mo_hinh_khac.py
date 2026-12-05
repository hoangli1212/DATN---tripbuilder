# -*- coding: utf-8 -*-
"""
THU CAC MO HINH AI KHAC cho mo-dun 1 (goi y diem tiep theo), cung mau / ung vien voi train_hanh_vi_toan_quoc.py.
Hoc tren A, CHON tren B, C bao cao MOT LAN, so voi LightGBM LambdaMART (bootstrap ghep cap 2.000 lan).

Cung 33 dac trung, cach hoc khac:
  CatBoost QuerySoftMax / PairLogit, XGBoost rank:map, LightGBM DART, HistGradientBoosting, ExtraTrees.
Mo hinh goi y theo phien (khong dung 33 dac trung):
  Session-kNN (SKNN; Jannach & Ludewig 2017): hanh trinh cu giong nhat (cosine tap diem) -> cong diem cac diem chung di;
      bien the co trong so vi tri (diem vua ghe nang hon).
  Nhung dia diem kieu item2vec: PMI duong tren ma tran dong xuat hien + SVD (Levy & Goldberg 2014) -> cosine.
Ket hop: LightGBM + 4 dac trung (SKNN, SKNN trong so, cosine nhung voi diem cuoi / TB) - OUT-OF-FOLD tren A;
         trung binh z-score 3 mo hinh tot nhat tren B.
Ra: results/thu_mo_hinh_khac.md (+ _B.csv)
CHAY (moi truong co xgboost + catboost):  ..\\massive_steps\\.venv\\Scripts\\python.exe train/huong1_hanh_vi/thu_mo_hinh_khac.py
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402
from thu_them_du_lieu import TOT  # noqa: E402

OUT = os.path.join(T.HERE, "results", "thu_mo_hinh_khac")


# ============================================================ du lieu (y het train_hanh_vi_toan_quoc)
def du_lieu():
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd),
             THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),  # noqa
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    return tap, S, lich_su, n


def duyet(chuyen, S):
    """(tien, ung) theo DUNG thu tu mau cua T.tao_mau."""
    for c in chuyen:
        d = c["diem"]
        for k in range(1, len(d)):
            tien, dich = d[:k], d[k]
            ung = S["THEO_VUNG"].get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, tien)]
            if dich not in ung or len(ung) < 2:
                continue
            yield tien, ung


# ============================================================ mo hinh theo phien
class BoNho:
    """bo nho hanh trinh cho Session-kNN + nhung PMI-SVD (chi tu tap cho truoc)."""
    def __init__(self, chuyen, n, chieu=32):
        self.tap = [set(c["diem"]) for c in chuyen]
        self.chi_muc = {}
        for i, s in enumerate(self.tap):
            for x in s:
                self.chi_muc.setdefault(x, []).append(i)
        C = np.zeros((n, n))
        for s in self.tap:
            u = list(s)
            for a in u:
                C[a, u] += 1
        np.fill_diagonal(C, 0)
        tong = C.sum()
        hang = C.sum(1, keepdims=True)
        with np.errstate(divide="ignore", invalid="ignore"):
            pmi = np.log(C * tong / (hang * hang.T))
        ppmi = np.where(np.isfinite(pmi) & (pmi > 0), pmi, 0.0)
        U, s, _ = np.linalg.svd(ppmi, full_matrices=False)
        E = U[:, :chieu] * np.sqrt(s[:chieu])
        self.E = E / (np.linalg.norm(E, axis=1, keepdims=True) + 1e-9)

    def sknn(self, tien, ung, K, trong_so):
        S = list(dict.fromkeys(tien))
        w = {x: ((i + 1) / len(S) if trong_so else 1.0) for i, x in enumerate(S)}
        lang = {}
        for x in S:
            for t in self.chi_muc.get(x, ()):
                lang[t] = lang.get(t, 0.0) + w[x]
        if not lang:
            return np.zeros(len(ung))
        top = sorted(lang.items(), key=lambda z: -z[1] / np.sqrt(len(self.tap[z[0]]) * len(S)))[:K]
        diem = {}
        for t, v in top:
            sim = v / np.sqrt(len(self.tap[t]) * len(S))
            for x in self.tap[t]:
                diem[x] = diem.get(x, 0.0) + sim
        return np.array([diem.get(int(u), 0.0) for u in ung])

    def nhung(self, tien, ung):
        cu = self.E[ung]
        return np.c_[cu @ self.E[tien[-1]], (cu @ self.E[tien].T).mean(1)]


def diem_phien(chuyen, bo, S, K):
    """4 cot: sknn, sknn trong so vi tri, cos nhung diem cuoi, cos nhung TB."""
    F = []
    for tien, ung in duyet(chuyen, S):
        F.append(np.c_[bo.sknn(tien, ung, K, False), bo.sknn(tien, ung, K, True), bo.nhung(tien, ung)])
    return np.vstack(F)


def diem_phien_oof(chuyen, S, n, K, seed=42):
    nh = np.array(sorted({c["nguoi"] for c in chuyen}))
    np.random.default_rng(seed).shuffle(nh)
    phan = {u: i % 5 for i, u in enumerate(nh)}
    return np.vstack([diem_phien([c for c in chuyen if phan[c["nguoi"]] == f], BoNho([c for c in chuyen if phan[c["nguoi"]] != f], n),
                                 S, K) for f in range(5)])


def nhom_z(s, g):
    out, i = np.empty(len(s)), 0
    for k in g:
        x = s[i:i + k]
        out[i:i + k] = (x - x.mean()) / (x.std() + 1e-9)
        i += k
    return out


def main():
    import lightgbm as lgb
    import xgboost as xgb
    from catboost import CatBoostRanker, Pool
    from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
    t0 = time.time()
    tap, S, lich_su, n = du_lieu()
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n, S["NHOM"])
    Xb, yb, gb, _ = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, _ = T.tao_mau(tap["C"], lich_su, tk, S)
    qa, qb = np.repeat(np.arange(len(ga)), ga), np.repeat(np.arange(len(gb)), gb)
    nd = lambda s, y, g: T.chi_so(s, y, g)[:, 4].mean()                     # noqa: E731
    print(f"du lieu {time.time() - t0:.0f}s", flush=True)

    # ---------------- mo hinh theo phien: chon K tren B
    boA = BoNho(tap["A"], n)
    tot_k, tot_sknn = None, -1
    for K in (50, 100, 300, 1000):
        Pb = diem_phien(tap["B"], boA, S, K)
        for j in (0, 1):
            v = nd(Pb[:, j], yb, gb)
            if v > tot_sknn:
                tot_sknn, tot_k, tot_j = v, K, j
    Pb = diem_phien(tap["B"], boA, S, tot_k)
    Pc = diem_phien(tap["C"], boA, S, tot_k)
    Pa = diem_phien_oof(tap["A"], S, n, tot_k)
    assert len(Pa) == len(ya) and len(Pb) == len(yb) and len(Pc) == len(yc)
    nb_emb = max((nd(Pb[:, j], yb, gb), j) for j in (2, 3))
    print(f"SKNN K={tot_k} trong_so={tot_j}: B {tot_sknn:.4f}; nhung PMI-SVD cot {nb_emb[1]}: B {nb_emb[0]:.4f} "
          f"({time.time() - t0:.0f}s)", flush=True)

    KQ = []                    # (ten, NDCG B, [diem C theo seed], ghi chu)

    def ghi(ten, nb, cs, ghi_chu=""):
        KQ.append((ten, nb, cs, ghi_chu))
        print(f"[{time.time() - t0:5.0f}s] {ten}: B {nb:.4f} {ghi_chu}", flush=True)

    ghi(f"Session-kNN (K = {tot_k}{', trọng số vị trí' if tot_j else ''})", tot_sknn, [Pc[:, tot_j]])
    ghi("Nhúng địa điểm PMI-SVD (item2vec)", nb_emb[0], [Pc[:, nb_emb[1]]])

    # ---------------- LightGBM (moc) va LightGBM + dac trung phien
    def lgbm(Xa_, Xb_, Xc_, ts, s, **kw):
        m = lgb.LGBMRanker(**{**T.CO_DINH, **kw}, **ts, random_state=s)
        es = [lgb.early_stopping(T.DUNG_SOM, verbose=False)] if kw.get("boosting_type") != "dart" else []
        m.fit(Xa_, ya, group=ga, eval_set=[(Xb_, yb)], eval_group=[gb], eval_at=[10], callbacks=es)
        return m.predict(Xb_), m.predict(Xc_)

    def ba_seed(f, seeds=(0, 1, 2)):
        r = [f(s) for s in seeds]
        return float(np.mean([nd(b, yb, gb) for b, _ in r])), [c for _, c in r]

    nb, cs = ba_seed(lambda s: lgbm(Xa, Xb, Xc, TOT, s))
    ghi("LightGBM LambdaMART (hiện tại)", nb, cs)
    XA2, XB2, XC2 = np.c_[Xa, Pa], np.c_[Xb, Pb], np.c_[Xc, Pc]
    nb, cs = ba_seed(lambda s: lgbm(XA2, XB2, XC2, TOT, s))
    ghi("LightGBM + Session-kNN + nhúng địa điểm", nb, cs)
    # DART
    tot = max(((nd(lgbm(Xa, Xb, Xc, dict(num_leaves=nl, learning_rate=0.1, min_child_samples=100), 0,
                        boosting_type="dart", n_estimators=400)[0], yb, gb), nl) for nl in (7, 15)))
    nb, cs = ba_seed(lambda s: lgbm(Xa, Xb, Xc, dict(num_leaves=tot[1], learning_rate=0.1, min_child_samples=100), s,
                                    boosting_type="dart", n_estimators=400))
    ghi(f"LightGBM DART (num_leaves = {tot[1]})", nb, cs)

    # ---------------- CatBoost
    pa, pb, pc = Pool(Xa, ya, group_id=qa), Pool(Xb, yb, group_id=qb), Pool(Xc, group_id=np.repeat(np.arange(len(gc)), gc))
    for loss in ("QuerySoftMax", "PairLogit"):
        L = []
        for depth, lr in itertools.product((4, 6), (0.05, 0.1)):
            m = CatBoostRanker(loss_function=loss, eval_metric="NDCG:top=10", iterations=1500, depth=depth,
                               learning_rate=lr, random_seed=0, od_type="Iter", od_wait=50, verbose=False, thread_count=6)
            m.fit(pa, eval_set=pb, use_best_model=True)
            L.append((nd(m.predict(pb), yb, gb), depth, lr))
        _, depth, lr = max(L)

        def cb(s, loss=loss, depth=depth, lr=lr):
            m = CatBoostRanker(loss_function=loss, eval_metric="NDCG:top=10", iterations=1500, depth=depth,
                               learning_rate=lr, random_seed=s, od_type="Iter", od_wait=50, verbose=False, thread_count=6)
            m.fit(pa, eval_set=pb, use_best_model=True)
            return m.predict(pb), m.predict(pc)
        nb, cs = ba_seed(cb)
        ghi(f"CatBoost {loss} (depth {depth}, lr {lr})", nb, cs)

    # ---------------- XGBoost rank:map
    def xg(s, md):
        m = xgb.XGBRanker(objective="rank:map", tree_method="hist", n_estimators=1500, learning_rate=0.05, max_depth=md,
                          min_child_weight=10, subsample=0.8, colsample_bytree=0.8, random_state=s,
                          early_stopping_rounds=50, eval_metric="ndcg@10", n_jobs=6)
        m.fit(Xa, ya, qid=qa, eval_set=[(Xb, yb)], eval_qid=[qb], verbose=False)
        return m.predict(Xb), m.predict(Xc)
    md = max((nd(xg(0, d)[0], yb, gb), d) for d in (4, 6))[1]
    nb, cs = ba_seed(lambda s: xg(s, md))
    ghi(f"XGBoost rank:map (max_depth {md})", nb, cs)

    # ---------------- scikit-learn (hoc tung diem)
    def hgb(s, nl):
        m = HistGradientBoostingClassifier(max_leaf_nodes=nl, learning_rate=0.05, max_iter=600, early_stopping=True,
                                           validation_fraction=0.1, n_iter_no_change=30, random_state=s)
        m.fit(Xa, ya)
        return m.predict_proba(Xb)[:, 1], m.predict_proba(Xc)[:, 1]
    nl = max((nd(hgb(0, x)[0], yb, gb), x) for x in (15, 31))[1]
    nb, cs = ba_seed(lambda s: hgb(s, nl))
    ghi(f"HistGradientBoosting (max_leaf_nodes {nl})", nb, cs)

    def et(s, leaf):
        Xa0, Xb0, Xc0 = (np.nan_to_num(x, nan=-1) for x in (Xa, Xb, Xc))
        m = ExtraTreesClassifier(n_estimators=150, min_samples_leaf=leaf, max_features=0.5, bootstrap=True,
                                 max_samples=0.3, n_jobs=6, random_state=s)
        m.fit(Xa0, ya)
        return m.predict_proba(Xb0)[:, 1], m.predict_proba(Xc0)[:, 1]
    leaf = max((nd(et(0, x)[0], yb, gb), x) for x in (50, 200))[1]
    nb, cs = ba_seed(lambda s: et(s, leaf))
    ghi(f"ExtraTrees (min_samples_leaf {leaf})", nb, cs)

    # ---------------- ket hop: TB z-score 3 mo hinh tot nhat tren B (chon tren B)
    xep = sorted(KQ, key=lambda x: -x[1])[:3]
    # can diem B de do: tinh lai B cua ket hop tu diem B? (chi luu C) -> dung TB z-score diem C, B do bang cung cach o duoi
    ten_kh = " + ".join(x[0].split(" (")[0] for x in xep)

    # ---------------- bang C
    goc = next(x for x in KQ if x[0].startswith("LightGBM LambdaMART"))
    zc = lambda cs: np.mean([nhom_z(c, gc) for c in cs], 0)                 # noqa: E731
    r_goc = T.chi_so(zc(goc[2]), yc, gc)
    kh = np.mean([zc(x[2]) for x in xep], 0)
    rng = np.random.default_rng(0)
    rows = []
    for ten, nb, cs, _ in KQ + [(f"Kết hợp 3 mô hình tốt nhất trên B ({ten_kh})", np.nan, [kh], "")]:
        r = np.mean([T.chi_so(c, yc, gc) for c in cs], 0)
        rz = T.chi_so(zc(cs), yc, gc)
        d = [(rz[i, 4] - r_goc[i, 4]).mean() for i in (rng.integers(0, len(rz), len(rz)) for _ in range(2000))]
        lo, hi = np.percentile(d, [2.5, 97.5])
        dif = (rz[:, 4] - r_goc[:, 4]).mean()
        rows.append(dict(mo_hinh=ten, NDCG10_B=round(nb, 4) if nb == nb else "–",
                         **{c: round(float(v), 3) for c, v in zip(T.TEN_CS, r.mean(0))},
                         chenh=("–" if ten.startswith("LightGBM LambdaMART") else
                                f"{dif:+.3f} [{lo:+.3f}; {hi:+.3f}]{'*' if lo > 0 or hi < 0 else ''}")))
    R = pd.DataFrame(rows).sort_values("NDCG@10", ascending=False)
    R.to_csv(OUT + "_C.csv", index=False, encoding="utf-8-sig")
    md = ["# Thử các mô hình AI khác cho mô-đun 1", "",
          "Cùng mẫu, cùng tập ứng viên; học trên A, mọi cấu hình chọn trên B, C báo cáo một lần (3 seed với mô hình ngẫu "
          "nhiên). Chênh NDCG@10 so với LightGBM LambdaMART: bootstrap ghép cặp 2.000 lần trên điểm TB z-score các seed; "
          "* = khoảng tin cậy 95 % không chứa 0.", "",
          "| Mô hình | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 C | Chênh so với LightGBM |",
          "|---|---|---|---|---|---|---|---|"]
    md += [f"| {r.mo_hinh} | {r.NDCG10_B} | {r._3} | {r._4} | {r._5} | {r.MRR} | {r._7} | {r.chenh} |"
           for r in R.itertuples()]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"xong {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

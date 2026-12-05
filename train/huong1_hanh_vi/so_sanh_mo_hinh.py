# -*- coding: utf-8 -*-
"""
HUONG 1 (TOAN QUOC) - SO SANH CAC MO HINH KHAC voi LightGBM LambdaMART tren CUNG bai toan, CUNG 33 dac trung, CUNG mau
(train_hanh_vi_toan_quoc.py: A train voi thong ke out-of-fold, B chon sieu tham so + dung som, C bao cao MOT LAN).

MO HINH (moi mo hinh co luoi rieng chon tren B theo NDCG@10; cau hinh tot nhat chay 3 seed tren C):
  LightGBM LambdaMART   (mo hinh hien tai, lambdarank)            - tham so lay tu luoi cu cua train_hanh_vi_toan_quoc
  LightGBM nhi phan     (pointwise, binary logloss)
  XGBoost rank:ndcg     (LambdaMART cua XGBoost)
  XGBoost rank:pairwise (RankNet / cap)
  CatBoost YetiRank
  Hoi quy logistic      (dien NaN = trung vi A + cot co/khong thieu, chuan hoa)
  MLP                   (sklearn MLPClassifier, cung tien xu ly, dung som noi bo)
  Ket hop               (TB z-score trong moi lan du doan cua cac mo hinh, chon tap con tren B)
SO SANH: chenh lech NDCG@10 tren C so voi LightGBM LambdaMART, khoang tin cay 95 % bootstrap ghep cap theo lan du doan.
Ra: results/so_sanh_mo_hinh.md (+ .csv, _luoi.csv)
CHAY (tu thu muc tripbuilder):  ..\\massive_steps\\.venv\\Scripts\\python.exe train/huong1_hanh_vi/so_sanh_mo_hinh.py
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402

OUT = os.path.join(HERE, "results", "so_sanh_mo_hinh")
SEEDS = [0, 1, 2]
DUNG_SOM = 50
TOT_LGB = {k: (float(v) if k == "learning_rate" else int(v)) for k, v in pd.read_csv(
    os.path.join(HERE, "results", "hanh_vi_toan_quoc_luoi.csv")).iloc[0][["num_leaves", "learning_rate", "min_child_samples"]].items()}   # cau hinh da chon tren B


def chuan_bi(Xa):
    """tien xu ly cho mo hinh tuyen tinh / MLP: dien trung vi A + cot thieu, chuan hoa theo A."""
    med = np.nanmedian(Xa, 0)
    thieu = np.isnan(Xa).any(0)

    def f(X):
        M = np.isnan(X)
        Z = np.where(M, med, X)
        return np.c_[Z, M[:, thieu].astype(float)]
    Za = f(Xa)
    mu, sd = Za.mean(0), Za.std(0) + 1e-9
    return lambda X: (f(X) - mu) / sd


def z_nhom(s, g):
    out, i = np.empty_like(s, dtype=float), 0
    for n in g:
        x = s[i:i + n]
        out[i:i + n] = (x - x.mean()) / (x.std() + 1e-9)
        i += n
    return out


def main():
    import lightgbm as lgb
    import xgboost as xgb
    from catboost import CatBoostRanker, Pool
    from sklearn.linear_model import LogisticRegression
    from sklearn.neural_network import MLPClassifier
    t0 = time.time()
    # ---------------- du lieu: y het train_hanh_vi_toan_quoc (buoc 1-3)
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
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n)
    Xb, yb, gb, mb = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
    qa, qb = np.repeat(np.arange(len(ga)), ga), np.repeat(np.arange(len(gb)), gb)
    print(f"mau: A {len(ga)} lan / {len(ya)} dong | B {len(gb)} | C {len(gc)} ({time.time() - t0:.0f}s)", flush=True)
    pp = chuan_bi(Xa)
    Za, Zb, Zc = pp(Xa), pp(Xb), pp(Xc)
    ndcg = lambda s, y, g: T.chi_so(s, y, g)[:, 4].mean()

    # ---------------- dinh nghia mo hinh: (ten, luoi, ham train(tham so, seed) -> (ham du doan, so vong))
    def f_lgb(obj):
        def train(ts, seed):
            M = lgb.LGBMRanker if obj == "lambdarank" else lgb.LGBMClassifier
            m = M(**{**T.CO_DINH, "objective": obj}, **ts, random_state=seed)
            kw = dict(group=ga, eval_group=[gb], eval_at=[10]) if obj == "lambdarank" else {}
            m.fit(Xa, ya, eval_set=[(Xb, yb)], callbacks=[lgb.early_stopping(DUNG_SOM, verbose=False)], **kw)
            du = (lambda X: m.predict(X)) if obj == "lambdarank" else (lambda X: m.predict_proba(X)[:, 1])
            return du, m.best_iteration_
        return train

    def f_xgb(obj):
        def train(ts, seed):
            m = xgb.XGBRanker(objective=obj, n_estimators=1500, subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                              tree_method="hist", eval_metric="ndcg@10", early_stopping_rounds=DUNG_SOM,
                              lambdarank_pair_method="topk" if obj == "rank:ndcg" else "mean",
                              random_state=seed, **ts)
            m.fit(Xa, ya, qid=qa, eval_set=[(Xb, yb)], eval_qid=[qb], verbose=False)
            return (lambda X: m.predict(X, iteration_range=(0, m.best_iteration + 1))), m.best_iteration + 1
        return train

    def f_cat(ts, seed):
        m = CatBoostRanker(loss_function="YetiRank", iterations=1500, eval_metric="NDCG:top=10", random_seed=seed,
                           od_type="Iter", od_wait=DUNG_SOM, use_best_model=True, verbose=False, thread_count=-1, **ts)
        m.fit(Pool(Xa, ya, group_id=qa), eval_set=Pool(Xb, yb, group_id=qb))
        return (lambda X: m.predict(X)), m.get_best_iteration() + 1

    def f_lr(ts, seed):
        m = LogisticRegression(max_iter=2000, random_state=seed, **ts).fit(Za, ya)
        return (lambda X: m.decision_function(pp(X))), 0

    def f_mlp(ts, seed):
        m = MLPClassifier(early_stopping=True, validation_fraction=0.1, n_iter_no_change=5, max_iter=60,
                          batch_size=1024, random_state=seed, **ts).fit(Za, ya)
        return (lambda X: m.predict_proba(pp(X))[:, 1]), m.n_iter_

    MH = [
        ("LightGBM LambdaMART", {k: [v] for k, v in TOT_LGB.items()}, f_lgb("lambdarank")),
        ("LightGBM nhi phan", dict(num_leaves=[7, 15, 31], learning_rate=[0.05], min_child_samples=[50, 100]), f_lgb("binary")),
        ("XGBoost rank:ndcg", dict(max_depth=[3, 4, 6], learning_rate=[0.05], min_child_weight=[1, 10]), f_xgb("rank:ndcg")),
        ("XGBoost rank:pairwise", dict(max_depth=[3, 4, 6], learning_rate=[0.05], min_child_weight=[1, 10]), f_xgb("rank:pairwise")),
        ("CatBoost YetiRank", dict(depth=[4, 6], learning_rate=[0.05, 0.1]), f_cat),
        ("Hoi quy logistic", dict(C=[0.01, 0.1, 1.0]), f_lr),
        ("MLP", dict(hidden_layer_sizes=[(64,), (128, 64)], alpha=[1e-4, 1e-3], learning_rate_init=[1e-3]), f_mlp),
    ]
    # ---------------- luoi tren B
    luoi_rows, tot = [], {}
    for ten, luoi, train in MH:
        best = None
        for vals in itertools.product(*luoi.values()):
            ts = dict(zip(luoi, vals))
            t = time.time()
            du, vong = train(ts, 0)
            nb = ndcg(du(Xb), yb, gb)
            luoi_rows.append(dict(mo_hinh=ten, tham_so=str(ts), so_vong=vong, NDCG10_B=round(nb, 4), giay=round(time.time() - t, 1)))
            print(f"  {ten} {ts}: B {nb:.4f} ({time.time() - t:.0f}s)", flush=True)
            if best is None or nb > best[1]:
                best = (ts, nb)
        tot[ten] = best[0]
    pd.DataFrame(luoi_rows).to_csv(OUT + "_luoi.csv", index=False, encoding="utf-8-sig")
    # ---------------- cau hinh tot nhat x 3 seed -> diem B, C
    rows, diem_B, diem_C = [], {}, {}
    for ten, _, train in MH:
        sb, sc = [], []
        for s in SEEDS:
            t = time.time()
            du, vong = train(tot[ten], s)
            b_, c_ = du(Xb), du(Xc)
            sb.append(z_nhom(b_, gb))
            sc.append(z_nhom(c_, gc))
            rows.append(dict(mo_hinh=ten, seed=s, tham_so=str(tot[ten]), so_vong=vong, NDCG10_B=ndcg(b_, yb, gb),
                             **dict(zip(T.TEN_CS, T.chi_so(c_, yc, gc).mean(0))), giay=round(time.time() - t, 1)))
        diem_B[ten], diem_C[ten] = np.mean(sb, 0), np.mean(sc, 0)
        print(f"  C: {ten} xong ({time.time() - t0:.0f}s)", flush=True)
    # ---------------- ket hop: tap con (>= 2 mo hinh) tot nhat tren B, TB z-score (trung binh 3 seed)
    ten_mh = [m[0] for m in MH]
    to_hop = [c for r in range(2, len(ten_mh) + 1) for c in itertools.combinations(ten_mh, r)]
    best = max(to_hop, key=lambda c: ndcg(np.mean([diem_B[x] for x in c], 0), yb, gb))
    kb = np.mean([diem_B[x] for x in best], 0)
    kc = np.mean([diem_C[x] for x in best], 0)
    rows.append(dict(mo_hinh="Ket hop", seed=-1, tham_so=" + ".join(best), so_vong=0, NDCG10_B=ndcg(kb, yb, gb),
                     **dict(zip(T.TEN_CS, T.chi_so(kc, yc, gc).mean(0))), giay=0))
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    # ---------------- bang tong + bootstrap so voi LightGBM LambdaMART (diem TB 3 seed, ghep cap theo lan du doan)
    rng = np.random.default_rng(0)
    goc = T.chi_so(diem_C["LightGBM LambdaMART"], yc, gc)[:, 4]
    diem_C["Ket hop"] = kc
    tong = []
    for ten, g_ in R.groupby("mo_hinh", sort=False):
        r = dict(mo_hinh=ten, tham_so=g_.tham_so.iat[0], NDCG10_B=round(g_.NDCG10_B.mean(), 4))
        for cs in T.TEN_CS:
            r[cs] = f"{g_[cs].mean():.3f}" + (f" ± {g_[cs].std():.3f}" if len(g_) > 1 else "")
        d = T.chi_so(diem_C[ten], yc, gc)[:, 4] - goc
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        lo, hi = np.percentile(bs, [2.5, 97.5])
        r["chenh_NDCG10_so_LGB"] = "-" if ten == "LightGBM LambdaMART" else \
            f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")
        r["giay_train_TB"] = round(g_.giay.mean(), 1)
        tong.append(r)
    B_ = pd.DataFrame(tong)
    B_ = B_.iloc[np.argsort([-float(x.split(" ")[0]) for x in B_["NDCG@10"]])]
    md = ["# So sánh mô hình gợi ý điểm tiếp theo (bộ toàn quốc)", "",
          f"Cùng 33 đặc trưng, cùng mẫu với `hanh_vi_toan_quoc.md`: A {len(ga)} lần dự đoán (train), B {len(gb)} (chọn tham số, dừng sớm), "
          f"C {len(gc)} (báo cáo một lần). Mỗi mô hình chọn tham số trên B theo NDCG@10, cấu hình chọn chạy {len(SEEDS)} seed. "
          "Chênh lệch so với LightGBM LambdaMART: bootstrap ghép cặp 2.000 lần trên điểm trung bình 3 seed; * = khoảng tin cậy 95 % không chứa 0.", "",
          "## Kết quả trên C", "", B_.to_string(index=False), "",
          "## Lưới trên B", "", pd.DataFrame(luoi_rows).to_string(index=False), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

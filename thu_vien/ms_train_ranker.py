# -*- coding: utf-8 -*-
"""
PHAN TRAIN MO HINH HOC MAY: xep hang lai (learning-to-rank) bang LightGBM cho bai toan next-POI.

Y TUONG
  Cac mo hinh thong ke (Popularity, CategoryCosine, Markov) chi DEM tren tap train.
  O day ta de may HOC cach ket hop nhieu tin hieu thanh 1 diem xep hang:
      - do pho bien cua POI, so thich theo nhom cua nguoi dung, xac suat chuyen tiep tu POI truoc,
      - so lan nguoi dung da tung ghe POI, POI da nam trong trail hay chua,
      - khoang cach tu POI truoc, cung nhom voi POI truoc, do hop gio-nhom (lift),
      - boi canh: gio can du doan, khoang cach thoi gian tu check-in truoc, do dai lich su.
  (Gio can du doan duoc dung lam boi canh vi benchmark Massive-STEPS dat cau hoi dang
   "At {timestamp}, which POI will user visit?" - tuc thoi diem da biet.)

TRANH ROI DU LIEU (leakage)
  Cac dac trung dua tren so dem. Neu tinh so dem tren CHINH trail dung de huan luyen thi dac trung se
  "biet truoc dap an". Nen dung out-of-fold: chia trail train thanh K phan; voi moi phan, so dem
  duoc tinh tu K-1 phan con lai. Khi danh gia, so dem tinh tu TOAN BO train.
      Train: tao dac trung + huan luyen LightGBM (out-of-fold)
      Validation: dung de dung som (early stopping)
      Test: danh gia cuoi cung, so voi 4 mo hinh thong ke cung bo mau

CHAY:
    pip install lightgbm pandas numpy
    python ms_train_ranker.py --dir data\\bandung --prefix bandung_checkins --tourism
"""

import argparse
import time
import warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy import sparse

from ms_pipeline import load_split, filter_tourism, Models, split_prefix_target, evaluate

warnings.filterwarnings("ignore", message=".*valid feature names.*")
warnings.filterwarnings("ignore", message=".*eval_set.*deprecated.*")

TOP_N = 30
FEATURES = [
    "pop", "cat_pref", "markov_p", "markov_cnt", "user_visits", "in_prefix",
    "dist_km", "same_cat_as_last", "hour_lift",
    "ctx_hour", "ctx_gap_min", "ctx_prefix_len", "ctx_user_n",
]
# Dac trung bo sung (chi dung khi extra=True): chuyen tiep nhom->nhom, pho bien POI theo khung 4 gio,
# pho bien cua nhom. Khi extra=True con them 1 nguon ung vien: POI pho bien thuoc nhom hay di sau nhom truoc.
EXTRA_FEATURES = ["cat_trans_p", "venue_slot_pop", "cat_pop"]
# Tin hieu cong tac (chi dung khi cf=True): "nguoi dung giong ban da ghe dau" va "POI hay duoc cung
# nguoi dung ghe voi POI truoc". Khi cf=True con them 1 nguon ung vien lay theo user_cf.
CF_FEATURES = ["user_cf", "item_cf_last"]
CF_NEIGHBORS = 50
# Dac trung hanh vi (chi dung khi beh=True): ty le kham pha cua user, ty le quay lai cua POI,
# toc do di chuyen can thiet (km/h), khoang cach so voi ban kinh di chuyen quen thuoc cua user, thu trong tuan
BEH_FEATURES = ["user_explore_rate", "venue_repeat_rate", "speed_kmh", "dist_vs_user_radius", "ctx_dow"]

# Sieu tham so mac dinh cua LightGBM (giu nguyen nhu ban dau)
DEFAULT_PARAMS = dict(objective="lambdarank", n_estimators=500, learning_rate=0.05, num_leaves=15,
                      min_child_samples=30, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                      reg_lambda=1.0, verbose=-1)


# ----------------------------------------------------------------------------
# Danh muc toan cuc (POI, nhom, toa do) - lay tu tap train day du
# ----------------------------------------------------------------------------
def build_catalog(train):
    venues = np.sort(train["venue_id"].unique())
    venue_index = {v: i for i, v in enumerate(venues)}
    cats = sorted(train["venue_category"].dropna().unique())
    cat_index = {c: i for i, c in enumerate(cats)}
    grp = train.groupby("venue_id")
    vcat_name = grp["venue_category"].first().reindex(venues)
    xy = grp[["latitude", "longitude"]].first().reindex(venues)          # first() bo qua NaN
    return dict(
        venues=venues, venue_index=venue_index, cat_index=cat_index,
        vcat=vcat_name.map(cat_index).fillna(-1).astype(int).to_numpy(),
        lat=xy["latitude"].to_numpy(dtype=float), lon=xy["longitude"].to_numpy(dtype=float),
    )


def haversine_vec(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


# ----------------------------------------------------------------------------
# Thong ke dem tu 1 tap trail
# ----------------------------------------------------------------------------
class Stats:
    def __init__(self, fit_df, cat, top_n=TOP_N, extra=False, cf=False, beh=False):
        self.top_n, self.extra, self.cf, self.beh = top_n, extra, cf, beh
        self.features = (FEATURES + (EXTRA_FEATURES if extra else []) + (CF_FEATURES if cf else [])
                         + (BEH_FEATURES if beh else []))
        V, C = len(cat["venues"]), len(cat["cat_index"])
        df = fit_df.sort_values(["trail_id", "timestamp"]).reset_index(drop=True)
        v = df["venue_id"].map(cat["venue_index"]).to_numpy()
        c = df["venue_category"].map(cat["cat_index"]).fillna(-1).astype(int).to_numpy()
        h = df["timestamp"].dt.hour.to_numpy()

        self.pop = np.bincount(v, minlength=V).astype(float)
        self.pop_norm = self.pop / max(self.pop.max(), 1.0)

        self.user_prof, self.user_venue, self.user_n = {}, {}, {}
        for uid, idx in df.groupby("user_id").indices.items():
            cc = c[idx]
            cc = cc[cc >= 0]
            vec = np.bincount(cc, minlength=C).astype(float)
            nrm = np.linalg.norm(vec)
            self.user_prof[uid] = vec / nrm if nrm > 0 else vec
            vv, cnt = np.unique(v[idx], return_counts=True)
            self.user_venue[uid] = dict(zip(vv.tolist(), cnt.tolist()))
            self.user_n[uid] = len(idx)

        self.trans = {}
        t = df["trail_id"].to_numpy()
        same = t[1:] == t[:-1]
        for a, b in zip(v[:-1][same].tolist(), v[1:][same].tolist()):
            d = self.trans.setdefault(a, {})
            d[b] = d.get(b, 0) + 1
        self.trans_tot = {a: sum(d.values()) for a, d in self.trans.items()}

        ch = np.zeros((C, 24))
        m = c >= 0
        np.add.at(ch, (c[m], h[m]), 1)
        p_hour = (ch.sum(0) + 1) / (ch.sum() + 24)
        p_hour_cat = (ch + 1) / (ch.sum(1)[:, None] + 24)
        self.log_lift = np.log(p_hour_cat / p_hour[None, :])
        self.top_pop = np.argsort(-self.pop)[:top_n]

        if extra:
            ct = np.zeros((C, C))
            ca, cb = c[:-1][same], c[1:][same]
            ok = (ca >= 0) & (cb >= 0)
            np.add.at(ct, (ca[ok], cb[ok]), 1)
            self.cat_trans = (ct + 0.1) / (ct.sum(1, keepdims=True) + 0.1 * C)   # lam tron Laplace
            vs = np.zeros((V, 6))
            np.add.at(vs, (v, h // 4), 1)
            self.venue_slot = np.log1p(vs)
            cp = np.bincount(c[c >= 0], minlength=C).astype(float)
            self.cat_pop = cp / max(cp.max(), 1.0)

        if beh:
            # ty le kham pha cua user = so POI khac nhau / so check-in (1 = luon di cho moi)
            self.user_explore = {u: len(self.user_venue[u]) / self.user_n[u] for u in self.user_n}
            self.explore_mean = float(np.mean(list(self.user_explore.values()))) if self.user_explore else 0.5
            # ban kinh di chuyen quen thuoc = trung vi khoang cach giua 2 check-in lien tiep cua user
            hop = haversine_vec(cat["lat"][v[:-1]], cat["lon"][v[:-1]], cat["lat"][v[1:]], cat["lon"][v[1:]])
            hp = pd.DataFrame({"u": df["user_id"].to_numpy()[:-1], "d": np.where(same, hop, np.nan)}).dropna()
            self.user_radius = hp.groupby("u")["d"].median().to_dict()
            self.radius_mean = float(hp["d"].median()) if len(hp) else 1.0
            # ty le quay lai cua POI = phan check-in den tu nhung user ghe POI do >= 2 lan
            uvc = pd.DataFrame({"u": df["user_id"].to_numpy(), "v": v}).value_counts()
            rep = uvc[uvc >= 2].groupby(level="v").sum()
            self.venue_repeat = np.zeros(V)
            self.venue_repeat[rep.index.to_numpy()] = rep.to_numpy()
            self.venue_repeat /= np.maximum(self.pop, 1.0)

        if cf:
            # ma tran nguoi dung x POI (log so lan ghe), chuan hoa theo hang (user) va theo cot (POI)
            uu, ui = np.unique(df["user_id"].to_numpy(), return_inverse=True)
            B = sparse.csr_matrix((np.ones(len(v)), (ui, v)), shape=(len(uu), V))
            B.data = np.log1p(B.data)
            rn = np.sqrt(np.asarray(B.multiply(B).sum(1)).ravel())
            cn = np.sqrt(np.asarray(B.multiply(B).sum(0)).ravel())
            self.cf_B = B
            self.cf_R = sparse.diags(1 / np.maximum(rn, 1e-9)) @ B           # user da chuan hoa (U x V)
            self.cf_C = (B @ sparse.diags(1 / np.maximum(cn, 1e-9))).tocsc()  # POI da chuan hoa (U x V)
            self.cf_CT = self.cf_C.T.tocsr()                                 # (V x U)
            self.cf_uidx = {u: i for i, u in enumerate(uu)}
            self._cf_cache = (None, None)

    def cf_scores(self, s):
        """(user_cf, item_cf_last): 2 vector do dai V cho mau s (co cache vi goi 2 lan/mau)."""
        if self._cf_cache[0] is s:
            return self._cf_cache[1]
        V = self.cf_B.shape[1]
        i = self.cf_uidx.get(s["user"])
        pre = [x for x in s["prefix"] if x >= 0]
        prof = sparse.csr_matrix((np.ones(len(pre)), (np.zeros(len(pre), int), pre)), shape=(1, V))
        if i is not None:
            prof = prof + self.cf_R[i]
        sims = np.asarray((self.cf_R @ prof.T).todense()).ravel()
        if i is not None:
            sims[i] = 0.0                                    # bo chinh minh: chi lay tin hieu tu nguoi khac
        k = min(CF_NEIGHBORS, len(sims) - 1)
        nb = np.argpartition(-sims, k)[:k] if k > 0 else np.arange(len(sims))
        ucf = np.asarray(sparse.csr_matrix(sims[nb]) @ self.cf_B[nb].todense()).ravel()
        ucf = ucf / max(ucf.max(), 1e-9)
        last = s["prefix"][-1]
        icf = (np.asarray((self.cf_CT[last] @ self.cf_C).todense()).ravel() if last >= 0 else np.zeros(V))
        if last >= 0:
            icf[last] = 0.0
        self._cf_cache = (s, (ucf, icf))
        return ucf, icf


# ----------------------------------------------------------------------------
# Mau, ung vien, dac trung
# ----------------------------------------------------------------------------
def make_samples(df, cat):
    out = []
    vi = cat["venue_index"]
    for _, g in df.groupby("trail_id", sort=False):
        g = g.sort_values("timestamp")
        if len(g) < 2:
            continue
        vs, ts = g["venue_id"].tolist(), g["timestamp"].tolist()
        out.append(dict(
            user=g["user_id"].iloc[0], prefix=[vi.get(x, -1) for x in vs[:-1]], target=vi.get(vs[-1], -1),
            hour=ts[-1].hour, gap=(ts[-1] - ts[-2]).total_seconds() / 60.0, dow=ts[-1].dayofweek))
    return out


def candidates_for(st, cat, s):
    V = len(cat["venues"])
    k = min(st.top_n, V - 1)
    u, last = s["user"], s["prefix"][-1]
    sets = [st.top_pop]
    d = st.trans.get(last)
    if d:
        sets.append(np.array(sorted(d, key=lambda x: -d[x])[:st.top_n]))
    uv = st.user_venue.get(u)
    if uv:
        sets.append(np.array(sorted(uv, key=lambda x: -uv[x])[:st.top_n]))
    prof = st.user_prof.get(u)
    if prof is not None:
        vc = cat["vcat"]
        sc = 0.7 * np.where(vc >= 0, prof[np.maximum(vc, 0)], 0.0) + 0.3 * st.pop_norm
        sets.append(np.argpartition(-sc, k)[:k])
    if last >= 0 and not np.isnan(cat["lat"][last]):
        dist = haversine_vec(cat["lat"][last], cat["lon"][last], cat["lat"], cat["lon"])
        dist = np.where(np.isnan(dist), np.inf, dist)
        sets.append(np.argpartition(dist, k)[:k])
    if st.extra and last >= 0 and cat["vcat"][last] >= 0:
        vc = cat["vcat"]
        p_next = st.cat_trans[cat["vcat"][last]]
        sc = np.where(vc >= 0, p_next[np.maximum(vc, 0)], 0.0) * (st.pop_norm + 1e-3)
        sets.append(np.argpartition(-sc, k)[:k])
    if st.cf:
        ucf, _ = st.cf_scores(s)
        sets.append(np.argpartition(-ucf, k)[:k])
    return np.unique(np.concatenate(sets)).astype(int)


def feature_matrix(st, cat, s, cand):
    u, last, n = s["user"], s["prefix"][-1], len(cand)
    vc = cat["vcat"][cand]
    prof = st.user_prof.get(u)
    f_cat = np.where(vc >= 0, prof[np.maximum(vc, 0)], 0.0) if prof is not None else np.zeros(n)
    d, tot = st.trans.get(last, {}), st.trans_tot.get(last, 0)
    cnt = np.array([d.get(int(x), 0) for x in cand], dtype=float)
    uv = st.user_venue.get(u, {})
    f_uv = np.log1p(np.array([uv.get(int(x), 0) for x in cand], dtype=float))
    pset = {x for x in s["prefix"] if x >= 0}
    f_in = np.array([1.0 if int(x) in pset else 0.0 for x in cand])
    if last >= 0:
        f_dist = haversine_vec(cat["lat"][last], cat["lon"][last], cat["lat"][cand], cat["lon"][cand])
        f_same = (vc == cat["vcat"][last]).astype(float)
    else:
        f_dist, f_same = np.full(n, np.nan), np.zeros(n)
    f_lift = np.where(vc >= 0, st.log_lift[np.maximum(vc, 0), s["hour"]], 0.0)
    ctx = [s["hour"], s["gap"], len(s["prefix"]), np.log1p(st.user_n.get(u, 0))]
    cols = [st.pop_norm[cand], f_cat, cnt / tot if tot else np.zeros(n), np.log1p(cnt), f_uv, f_in,
            f_dist, f_same, f_lift] + [np.full(n, x, dtype=float) for x in ctx]
    if st.extra:
        lc = cat["vcat"][last] if last >= 0 else -1
        ok = (vc >= 0) & (lc >= 0)
        cols += [np.where(ok, st.cat_trans[max(lc, 0), np.maximum(vc, 0)], 0.0),
                 st.venue_slot[cand, s["hour"] // 4],
                 np.where(vc >= 0, st.cat_pop[np.maximum(vc, 0)], 0.0)]
    if st.cf:
        ucf, icf = st.cf_scores(s)
        cols += [ucf[cand], icf[cand]]
    if st.beh:
        rad = max(st.user_radius.get(u, st.radius_mean), 0.05)
        cols += [np.full(n, st.user_explore.get(u, st.explore_mean)), st.venue_repeat[cand],
                 f_dist / max(s["gap"] / 60.0, 0.05), f_dist / rad, np.full(n, float(s.get("dow", -1)))]
    return np.column_stack(cols)


def build_rows(st, cat, samples, need_positive=True):
    X, y, g = [], [], []
    for s in samples:
        if s["target"] < 0:
            continue
        cand = candidates_for(st, cat, s)
        lab = (cand == s["target"]).astype(int)
        if need_positive and lab.sum() == 0:
            continue
        X.append(feature_matrix(st, cat, s, cand)); y.append(lab); g.append(len(cand))
    if not X:
        return np.empty((0, len(st.features))), np.empty(0), []
    return np.vstack(X), np.concatenate(y), g


def metrics_from_ranks(ranks):
    r = np.asarray(ranks, dtype=float)
    res = {f"Hit@{k}": float((r <= k).mean()) for k in (1, 5, 10)}
    res["MRR"] = float(np.where(np.isfinite(r), 1.0 / r, 0.0).mean())
    res["NDCG@10"] = float(np.where(r <= 10, 1.0 / np.log2(r + 1), 0.0).mean())
    res["n_eval"] = len(r)
    return res


def eval_ranker(model, st, cat, samples):
    ranks = []
    for s in samples:
        if s["target"] < 0:
            continue                                   # POI moi: bo qua nhu cac mo hinh khac
        cand = candidates_for(st, cat, s)
        pos = np.where(cand == s["target"])[0]
        if len(pos) == 0:
            ranks.append(np.inf)                       # dich khong nam trong tap ung vien -> tinh la truot
            continue
        sc = model.predict(feature_matrix(st, cat, s, cand))
        ranks.append(int((sc > sc[pos[0]]).sum()) + 1)
    res = metrics_from_ranks(ranks)
    res["ung_vien_chua_dich"] = float(np.isfinite(np.asarray(ranks)).mean())
    return res


def eval_chi_tiet(model, st, cat, samples):
    """Nhu eval_ranker + tach rieng: dich la POI user da tung ghe (ghe_lai) hay chua (kham_pha),
    va do chinh xac cap nhom POI (nhom cua POI dich nam trong top-k nhom duoc xep cao nhat)."""
    ranks, lai, crank = [], [], []
    vcat = cat["vcat"]
    for s in samples:
        if s["target"] < 0:
            continue
        cand = candidates_for(st, cat, s)
        lai.append(s["target"] in st.user_venue.get(s["user"], {}))
        sc = model.predict(feature_matrix(st, cat, s, cand))
        order = cand[np.argsort(-sc, kind="stable")]
        pos = np.where(cand == s["target"])[0]
        ranks.append(int((sc > sc[pos[0]]).sum()) + 1 if len(pos) else np.inf)
        cats = list(dict.fromkeys(vcat[order].tolist()))
        tc = int(vcat[s["target"]])
        crank.append(cats.index(tc) + 1 if tc in cats else np.inf)
    r, lai, crank = np.asarray(ranks, dtype=float), np.asarray(lai), np.asarray(crank, dtype=float)
    res = metrics_from_ranks(r)
    res["ung_vien_chua_dich"] = float(np.isfinite(r).mean())
    res["ty_le_kham_pha"] = float((~lai).mean())
    res["Hit@10_ghe_lai"] = float((r[lai] <= 10).mean()) if lai.any() else np.nan
    res["Hit@10_kham_pha"] = float((r[~lai] <= 10).mean()) if (~lai).any() else np.nan
    res["phu_ung_vien_kham_pha"] = float(np.isfinite(r[~lai]).mean()) if (~lai).any() else np.nan
    for k in (1, 3, 5):
        res[f"nhom_Hit@{k}"] = float((crank <= k).mean())
    return res


def build_training_data(train, val, n_folds=5, seed=0, log=print, **stats_kw):
    """Tao du lieu huan luyen out-of-fold tren train (+ du lieu validation neu co).
    stats_kw: top_n, extra, cf, beh (truyen cho Stats)."""
    cat = build_catalog(train)
    t0 = time.time()

    # --- 1) Tao du lieu huan luyen out-of-fold ---
    rng = np.random.default_rng(seed)
    trail_ids = np.array(train["trail_id"].unique(), dtype=object)   # ndarray: shuffle on dinh (cung thu tu cu)
    rng.shuffle(trail_ids)
    folds = np.array_split(trail_ids, n_folds)
    Xs, ys, gs = [], [], []
    for k, ids in enumerate(folds, 1):
        hold = train[train["trail_id"].isin(ids)]
        fit = train[~train["trail_id"].isin(ids)]
        st = Stats(fit, cat, **stats_kw)
        X, y, g = build_rows(st, cat, make_samples(hold, cat))
        Xs.append(X); ys.append(y); gs += g
        log(f"  fold {k}/{n_folds}: {len(g)} mau huan luyen ({time.time() - t0:.0f}s)")
    X_tr, y_tr = np.vstack(Xs), np.concatenate(ys)
    log(f"Tong: {len(gs)} mau, {len(y_tr)} dong dac trung\n")

    # --- 2) Thong ke day du de tao dac trung cho validation / test ---
    st_full = Stats(train, cat, **stats_kw)
    if val is not None:
        X_va, y_va, g_va = build_rows(st_full, cat, make_samples(val, cat))
    else:
        X_va, y_va, g_va = np.empty((0, len(st_full.features))), np.empty(0), []
    return dict(X=X_tr, y=y_tr, g=gs, Xv=X_va, yv=y_va, gv=g_va, st=st_full, cat=cat)


def fit_ranker_model(data, seed=0, params=None):
    """Huan luyen LightGBM lambdarank tren du lieu tu build_training_data (early stopping neu co val)."""
    model = lgb.LGBMRanker(**dict(DEFAULT_PARAMS, random_state=seed, **(params or {})))
    fit_kwargs = dict(group=data["g"])
    if len(data["gv"]) >= 50:
        fit_kwargs.update(eval_set=[(data["Xv"], data["yv"])], eval_group=[data["gv"]], eval_at=[10],
                          callbacks=[lgb.early_stopping(30, verbose=False)])
    model.fit(data["X"], data["y"], feature_name=data["st"].features, **fit_kwargs)
    return model


class EnsembleRanker:
    """Trung binh diem cua nhieu mo hinh (cung tap dac trung, khac seed)."""
    def __init__(self, models):
        self.models = models
        self.best_iteration_ = int(np.mean([m.best_iteration_ or m.n_estimators for m in models]))

    def predict(self, X):
        return np.mean([m.predict(X) for m in self.models], axis=0)


def train_ranker(train, val, n_folds=5, seed=0, log=print, top_n=TOP_N, extra=False, cf=False, beh=False,
                 params=None):
    """Huan luyen LightGBM ranker: dac trung out-of-fold tren train, early stopping tren val.
    Tra ve (model, st_full, cat) - st_full la thong ke tren toan bo train, dung de tao dac trung cho test."""
    t0 = time.time()
    data = build_training_data(train, val, n_folds, seed, log, top_n=top_n, extra=extra, cf=cf, beh=beh)
    model = fit_ranker_model(data, seed, params)
    log(f"Huan luyen xong ({time.time() - t0:.0f}s), so cay: {model.best_iteration_ or model.n_estimators}\n")
    return model, data["st"], data["cat"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--prefix", required=True)
    ap.add_argument("--tourism", action="store_true")
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--top_n", type=int, default=TOP_N, help="so ung vien lay tu moi nguon")
    ap.add_argument("--extra", action="store_true", help="them nguon ung vien + dac trung chuyen tiep nhom")
    ap.add_argument("--cf", action="store_true", help="them tin hieu cong tac (nguoi dung tuong tu)")
    ap.add_argument("--beh", action="store_true", help="them dac trung hanh vi nguoi dung / POI")
    args = ap.parse_args()

    train = load_split(args.dir, args.prefix, "train")
    val = load_split(args.dir, args.prefix, "validation")
    test = load_split(args.dir, args.prefix, "test")
    if args.tourism:
        train, val, test = filter_tourism(train), filter_tourism(val), filter_tourism(test)
    print(f"Train {len(train)} | Val {len(val)} | Test {len(test)} check-in")

    model, st_full, cat = train_ranker(train, val, args.folds, args.seed, top_n=args.top_n, extra=args.extra,
                                       cf=args.cf, beh=args.beh)

    # --- 4) Danh gia tren test: 4 mo hinh thong ke + mo hinh hoc may ---
    models = Models(train)
    samples_b = split_prefix_target(test)
    table = {}
    for name, fn in [("Popularity", models.score_popularity), ("CategoryCosine", models.score_category),
                     ("Markov", models.score_markov), ("Hybrid (trong so dat cung)", models.score_hybrid)]:
        r = evaluate(models, samples_b, fn)
        r.pop("bo_qua_POI_moi", None)
        table[name] = r
    table["LightGBM Ranker (hoc may)"] = eval_ranker(model, st_full, cat, make_samples(test, cat))
    print(pd.DataFrame(table).T.to_string(float_format=lambda x: f"{x:.4f}"))

    imp = model.booster_.feature_importance(importance_type="gain")
    imp = 100 * imp / max(imp.sum(), 1e-9)
    print("\nDo quan trong cua dac trung (% gain):")
    for f, v in sorted(zip(st_full.features, imp), key=lambda x: -x[1]):
        print(f"  {f:<18} {v:5.1f}%")

    model.booster_.save_model("ranker_lgbm.txt")
    pd.DataFrame(table).T.to_csv("ketqua_ranker.csv", encoding="utf-8-sig")
    print("\nDa luu: ranker_lgbm.txt (mo hinh), ketqua_ranker.csv (bang ket qua)")


if __name__ == "__main__":
    main()
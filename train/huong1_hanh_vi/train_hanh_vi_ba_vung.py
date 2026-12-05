# -*- coding: utf-8 -*-
"""
HUONG 1 - GOI Y DIEM TIEP THEO DUA TREN HANH VI (Da Nang - Hoi An - Hue, 156 dia diem) bang LightGBM LambdaMART.

Du lieu (du_lieu_train/ba_vung/): ba_vung-luot-ghe.csv + ba_vung-hanh-trinh.csv
  - YFCC: chuoi anh co toa do + thoi gian cua 193 nguoi that (2004-2014) -> HANH VI THAT
  - tour: lich trinh 11 cong ty (96 nhom tour) -> "kinh nghiem chuyen gia", gio la gia lap theo thu tu
Bai toan: biet cac diem DA GHE trong chuyen (+ cac chuyen TRUOC cua cung nguoi) -> xep hang cac diem CUNG VUNG
chua ghe, diem dung = diem ghe tiep theo. Moi hanh trinh n diem -> n-1 mau.

Dac trung moi cap (mau, diem ung vien):
  pho_bien      log(1 + so nguoi khac nhau da ghe)                     | thong ke chi tren TRAIN
  chuyen        P(ung vien | diem vua ghe) (lam tron Laplace)           | (mau train: out-of-fold
  chuyen_dem    log(1 + so lan chuyen diem vua ghe -> ung vien)          |  5 phan theo nguoi)
  cung_chuyen   trung binh P(ung vien | diem da ghe) theo cung chuyen    |
  gio_khop      ty le luot ghe ung vien roi vao khung gio ke tiep        |
  o_lai         thoi gian o lai trung binh (phut, YFCC)                  |
  kc_km         khoang cach tu diem vua ghe (km); kc_hang = hang khoang cach trong cac ung vien
  loai_ty_le    ty le loai cua ung vien trong lich su nguoi do (chuyen nay + chuyen truoc)
  cung_loai     ung vien cung loai voi diem vua ghe
  da_ghe_truoc  nguoi do da ghe ung vien o chuyen TRUOC
  cos_noi_dung  cosine PhoBERT (huong 2) giua ung vien va trung binh cac diem da ghe; cos_max
  nguon_yfcc    mau tu YFCC (1) / tour (0); vi_tri = so diem da ghe
  mua_khop      ty le luot ghe ung vien roi vao MUA cua chuyen (quy 3 thang; tu YFCC + ngay o THAT TripAdvisor;
                tour: khong co - ngay tour la gia lap)
  ta_pho_bien   log(1 + so nguoi TripAdvisor nhac toi ung vien trong review)   | du lieu NGOAI (xu_ly/
  ta_cung_nhac  trung binh P(ung vien | diem da ghe) cung duoc nhac trong 1 review |  tao_hanh_vi_tripadvisor.py)
  thoi_gian_uoc thoi gian tham quan uoc luong cua dia diem (gio) - co cho moi diem (bu cho tour khong co gio o lai)
DU LIEU APP (neu co, train/huong1_hanh_vi/tao_du_lieu_tu_app.py): lich trinh nguoi dung DA CHOT trong ung dung = hanh trinh
  nguon "app" (chia theo nguoi nhu YFCC) + 2 dac trung phan hoi tu NGUOI DUNG TAP TRAIN:
  app_thich     log(1 + so lan duoc Thich / nam trong lich trinh da chot)
  app_bo        ty le bi Doi / Khong thich = am / (duong + am + 1)
Chia 70/10/20 THEO NGUOI (nguoi YFCC / nhom tour) -> khong ai nam o 2 tap; seed 0-4; dung som theo NDCG@10 val.
So voi moc: pho bien, gan nhat, Markov (chuyen tiep), cung chuyen, cosine noi dung.
Dau ra: results/hanh_vi_ba_vung.csv (+ _tom_tat.csv), models/lgbm_hanh_vi_ba_vung.txt (seed 0), do quan trong.

CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/train_hanh_vi_ba_vung.py
"""
import argparse
import os
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
OUT = os.path.join(HERE, "results", "hanh_vi_ba_vung.csv")
MODEL = os.path.join(HERE, "models", "lgbm_hanh_vi_ba_vung.txt")
DT = ["pho_bien", "chuyen", "chuyen_dem", "cung_chuyen", "gio_khop", "o_lai", "kc_km", "kc_hang", "loai_ty_le",
      "cung_loai", "da_ghe_truoc", "cos_noi_dung", "cos_max", "nguon_yfcc", "vi_tri", "mua_khop",
      "ta_pho_bien", "ta_cung_nhac", "thoi_gian_uoc"]
TA = ["ta_pho_bien", "ta_cung_nhac"]                       # dac trung tu TripAdvisor (de do rieng dong gop)
KHONG_COS = [d for d in DT if not d.startswith("cos")]


# ============================================================================ du lieu
def nap(thu_muc_app=B):
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(B, "ba_vung-luot-ghe.csv"), encoding="utf-8-sig", parse_dates=["t_dau", "t_cuoi"])
    ht = pd.read_csv(os.path.join(B, "ba_vung-hanh-trinh.csv"), encoding="utf-8-sig")
    f_lg, f_ht = (os.path.join(thu_muc_app, f"ba_vung-{x}-app.csv") for x in ("luot-ghe", "hanh-trinh"))
    if os.path.exists(f_lg) and os.path.getsize(f_lg) > 100:                 # lich trinh da chot trong ung dung
        lg = pd.concat([lg, pd.read_csv(f_lg, encoding="utf-8-sig", parse_dates=["t_dau", "t_cuoi"])], ignore_index=True)
        ht = pd.concat([ht, pd.read_csv(f_ht, encoding="utf-8-sig")], ignore_index=True)
    f_ph = os.path.join(thu_muc_app, "ba_vung-phan-hoi-app.csv")
    if os.path.exists(f_ph):
        x = pd.read_csv(f_ph, encoding="utf-8-sig")
        x = x[x.nhan != 0]                                                   # 'goi y khong chon' = am qua yeu -> bo
        if len(x):
            PHAN_HOI.append(x.assign(nguoi="app:" + x.ma_phien.astype(str)))
    lg = lg.merge(ht[["trail_id", "nguon", "vung"]], on="trail_id").sort_values(["trail_id", "t_dau"])
    lg = lg[lg.clus.isin(dd.clus)]
    z = np.load(os.path.join(HERE, "ung_dung", "vector_dia_diem.npz"), allow_pickle=True)
    assert (z["ten"] == dd.ten.to_numpy()).all()
    V = z["vec"] / np.linalg.norm(z["vec"], axis=1, keepdims=True)
    ta = pd.read_csv(os.path.join(B, "ba_vung-tripadvisor-nhac.csv"), encoding="utf-8-sig")
    return dd, lg, V @ V.T, ta


def thong_ke_ngoai(ta, n):
    """thong ke TripAdvisor (khong phu thuoc cach chia - nguoi TripAdvisor khong nam trong tap test)."""
    pb = np.zeros(n)
    for c, u in ta.groupby("clus").user_id.nunique().items():
        pb[c] = np.log1p(u)
    C = np.zeros((n, n))
    for _, g in ta.groupby("review_id"):
        u = g.clus.unique()
        for a in u:
            for b in u:
                if a != b:
                    C[a, b] += 1
    mua = np.zeros((n, 4))
    for r in ta[ta.mua >= 0].itertuples():
        mua[r.clus, r.mua] += 1
    return dict(pb=pb, Pc=(C + 0.1) / (C.sum(1, keepdims=True) + 0.1 * n), mua=mua)


def hanh_trinh(lg):
    """danh sach chuyen: dict(id, nguoi, nguon, vung, t0, diem=[clus...], gio=[gio ket thuc...], o_lai=[phut...])."""
    ds = []
    for tid, g in lg.groupby("trail_id", sort=False):
        ds.append(dict(id=tid, nguoi=g.user_id.iat[0], nguon=g.nguon.iat[0], vung=g.vung.iat[0], t0=g.t_dau.iat[0],
                       mua=(g.t_dau.dt.month.iat[0] - 1) // 3, diem=g.clus.tolist(), gio=(g.t_cuoi.dt.hour + g.t_cuoi.dt.minute / 60).tolist(),
                       o_lai=((g.t_cuoi - g.t_dau).dt.total_seconds() / 60).tolist()))
    return ds


# ============================================================================ thong ke (chi tu tap cho truoc)
NGOAI = {}                                                 # thong ke TripAdvisor (gan trong main)
PHAN_HOI = []                                              # phan hoi trong app (neu co) - 1 DataFrame


class ThongKe:
    def __init__(self, chuyen, n):
        self.n = n
        nguoi = [set() for _ in range(n)]
        self.T = np.zeros((n, n))            # chuyen tiep a -> b
        self.C = np.zeros((n, n))            # cung chuyen
        self.gio = np.zeros((n, 8))          # khung 3 gio
        self.mua = np.zeros((n, 4))          # quy (chi YFCC)
        o, so = np.zeros(n), np.zeros(n)
        for c in chuyen:
            d = c["diem"]
            for i, x in enumerate(d):
                nguoi[x].add(c["nguoi"])
                self.gio[x, int(c["gio"][i] // 3) % 8] += 1
                if c["nguon"] == "yfcc":
                    self.mua[x, c["mua"]] += 1
                if c["nguon"] == "yfcc" and c["o_lai"][i] > 0:
                    o[x] += c["o_lai"][i]
                    so[x] += 1
            for a, b in zip(d[:-1], d[1:]):
                self.T[a, b] += 1
            u = list(dict.fromkeys(d))
            for a in u:
                for b in u:
                    if a != b:
                        self.C[a, b] += 1
        self.pho_bien = np.log1p(np.array([len(s) for s in nguoi]))
        self.P = (self.T + 0.1) / (self.T.sum(1, keepdims=True) + 0.1 * n)
        self.Pc = (self.C + 0.1) / (self.C.sum(1, keepdims=True) + 0.1 * n)
        self.gio_p = (self.gio + 0.5) / (self.gio.sum(1, keepdims=True) + 4)
        mua = self.mua + NGOAI.get("mua", 0)                 # mua: YFCC (train) + TripAdvisor (ngay o that)
        self.mua_p = (mua + 0.5) / (mua.sum(1, keepdims=True) + 2)
        self.o_lai = np.where(so > 0, o / np.maximum(so, 1), np.nan)
        if PHAN_HOI:                                       # phan hoi app CHI cua nguoi trong tap thong ke (train)
            nguoi_tap = {c["nguoi"] for c in chuyen}
            x = PHAN_HOI[0][PHAN_HOI[0].nguoi.isin(nguoi_tap)]
            duong = np.bincount(x[x.nhan > 0].clus, minlength=n)
            am = np.bincount(x[x.nhan < 0].clus, minlength=n)
            self.app_thich, self.app_bo = np.log1p(duong), am / (duong + am + 1)


# ============================================================================ mau
def dac_trung(tk, ung, tien, truoc, gio_cuoi, mua, la_nguoi_that, THOI_GIAN, COS, KC, NHOM, ngoai, co_app):
    """DAC TRUNG cho cac ung vien `ung` khi da ghe `tien` (theo thu tu) trong chuyen nay va `truoc` o cac chuyen truoc;
    gio_cuoi = gio roi diem vua ghe; mua = quy (0-3) hoac None; la_nguoi_that = du lieu nguoi that (YFCC / app).
    Dung CHUNG cho train (tao_mau) va ung dung (mo_hinh_hanh_vi.py) -> thu tu cot = DT."""
    cuoi = tien[-1]
    loai = pd.Series(NHOM[list(truoc) + list(tien)]).value_counts(normalize=True)
    kc = KC[cuoi, ung]
    khung = int((gio_cuoi + 1) // 3) % 8
    F = np.c_[tk.pho_bien[ung], tk.P[cuoi, ung], np.log1p(tk.T[cuoi, ung]),
              tk.Pc[np.ix_(tien, ung)].mean(0), tk.gio_p[ung, khung], np.nan_to_num(tk.o_lai[ung], nan=-1),
              kc, kc.argsort().argsort(), loai.reindex(NHOM[ung]).fillna(0).to_numpy(),
              NHOM[ung] == NHOM[cuoi], np.isin(ung, list(truoc)),
              COS[np.ix_(tien, ung)].mean(0), COS[np.ix_(tien, ung)].max(0),
              np.full(len(ung), la_nguoi_that), np.full(len(ung), len(tien)),
              tk.mua_p[ung, mua] if mua is not None else np.full(len(ung), np.nan),
              ngoai["pb"][ung], ngoai["Pc"][np.ix_(tien, ung)].mean(0), THOI_GIAN[ung]]
    if co_app:
        F = np.c_[F, tk.app_thich[ung], tk.app_bo[ung]]
    return F.astype(float)


def tao_mau(chuyen_tap, lich_su, tk, dd, COS, KC, NHOM, VUNG):
    """moi chuyen n diem -> n-1 mau; ung vien = moi diem CUNG VUNG chua ghe trong chuyen."""
    X, y, g, meta = [], [], [], []
    THOI_GIAN = dd.time.to_numpy() / 3600
    for c in chuyen_tap:
        d = c["diem"]
        truoc = lich_su.get((c["nguoi"], c["id"]), [])                       # diem cua cac chuyen TRUOC
        for k in range(1, len(d)):
            tien, dich = d[:k], d[k]
            ung = np.where((VUNG == c["vung"]))[0]
            ung = ung[~np.isin(ung, tien)]
            if dich not in ung:
                continue
            # mua chi co o YFCC (ngay tour la gia lap); "nguon_yfcc" = 1 cho nguoi that (YFCC)
            F = dac_trung(tk, ung, tien, truoc, c["gio"][k - 1], c["mua"] if c["nguon"] == "yfcc" else None,
                          c["nguon"] == "yfcc", THOI_GIAN, COS, KC, NHOM, NGOAI, bool(PHAN_HOI))
            X.append(F)
            y.append((ung == dich).astype(int))
            g.append(len(ung))
            meta.append(dict(nguon=c["nguon"], vung=c["vung"]))
    return np.vstack(X), np.concatenate(y), g, pd.DataFrame(meta)


def chi_so(diem, y, g):
    out, s = [], 0
    for n in g:
        sc, lb = diem[s:s + n], y[s:s + n]
        t = sc[lb.argmax()]                                                  # bang diem -> hang KY VONG (giua nhom hoa)
        hang = (sc > t).sum() + ((sc == t).sum() - 1) / 2 + 1
        out.append((hang == 1, hang <= 5, hang <= 10, 1 / hang, (1 / np.log2(hang + 1)) if hang <= 10 else 0))
        s += n
    return np.array(out, float)                                              # moi mau 1 dong


TEN_CS = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]
# SIEU THAM SO LightGBM (train/huong1_hanh_vi/toi_uu_lgbm.py chon tren tap VAL theo nguoi); DO_TREN = "val" khi chon tham so;
# CHI_DAY_DU = True: chi train mo hinh day du (bo cac bien the ablation) khi do luoi
LGB = dict(learning_rate=0.1, num_leaves=7, min_child_samples=50)   # chon tren VAL (results/toi_uu_lgbm.md); truoc 0,03 / 15 / 20
DO_TREN, CHI_DAY_DU = "test", False


# ============================================================================ 1 seed
def chay(seed, dd, ds, COS, KC, NHOM, VUNG, luu=False):
    import lightgbm as lgb
    rng = np.random.default_rng(seed)
    nguoi = np.array(sorted({c["nguoi"] for c in ds if len(c["diem"]) >= 2}))
    rng.shuffle(nguoi)
    # chia theo SO CHUYEN tich luy (nguoi co nhieu chuyen khac nhau)
    so = pd.Series([c["nguoi"] for c in ds if len(c["diem"]) >= 2]).value_counts().reindex(nguoi).cumsum() / \
        sum(len(c["diem"]) >= 2 for c in ds)
    i7, i8 = np.searchsorted(so.to_numpy(), 0.7), np.searchsorted(so.to_numpy(), 0.8)
    tap_nguoi = {"train": set(nguoi[:i7]), "val": set(nguoi[i7:i8]), "test": set(nguoi[i8:])}
    tap = {k: [c for c in ds if c["nguoi"] in v] for k, v in tap_nguoi.items()}
    # lich su: diem cua cac chuyen TRUOC (theo thoi gian) cua cung nguoi
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: c["t0"]):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    n = len(dd)
    # TRAIN: out-of-fold 5 phan theo nguoi (thong ke khong chua chinh mau do)
    nt = np.array(sorted(tap_nguoi["train"]))
    rng.shuffle(nt)
    phan = {u: i % 5 for i, u in enumerate(nt)}
    Xs, ys, gs = [], [], []
    for f in range(5):
        trong = [c for c in tap["train"] if phan[c["nguoi"]] == f]
        ngoai = [c for c in tap["train"] if phan[c["nguoi"]] != f]
        X, y, g, _ = tao_mau(trong, lich_su, ThongKe(ngoai, n), dd, COS, KC, NHOM, VUNG)
        Xs.append(X); ys.append(y); gs += g
    Xtr, ytr, gtr = np.vstack(Xs), np.concatenate(ys), gs
    tk = ThongKe(tap["train"], n)
    Xv, yv, gv, _ = tao_mau(tap["val"], lich_su, tk, dd, COS, KC, NHOM, VUNG)
    Xt, yt, gt, mt = tao_mau(tap["test"], lich_su, tk, dd, COS, KC, NHOM, VUNG)
    if DO_TREN == "val":                                   # CHON SIEU THAM SO: do tren val, khong cham test
        Xt, yt, gt, mt = Xv, yv, gv, tao_mau(tap["val"], lich_su, tk, dd, COS, KC, NHOM, VUNG)[3]
    di = {d: j for j, d in enumerate(DT)}
    rows = []

    def ghi(cach, diem):
        r = chi_so(diem, yt, gt)
        for nhom, m in (("tat ca", np.ones(len(gt), bool)), ("YFCC (hanh vi that)", (mt.nguon == "yfcc").to_numpy()),
                        ("tour", (mt.nguon == "tour").to_numpy()), ("app", (mt.nguon == "app").to_numpy())):
            if m.any():
                rows.append(dict(seed=seed, cach=cach, nhom=nhom, so_mau=int(m.sum()),
                                 **dict(zip(TEN_CS, r[m].mean(0)))))

    # --- moc
    ghi("moc: pho bien", Xt[:, di["pho_bien"]])
    ghi("moc: gan nhat", -Xt[:, di["kc_km"]])
    ghi("moc: Markov (chuyen tiep)", Xt[:, di["chuyen"]] + 1e-3 * Xt[:, di["pho_bien"]])
    ghi("moc: cung chuyen", Xt[:, di["cung_chuyen"]])
    ghi("moc: cosine noi dung (huong 2)", Xt[:, di["cos_noi_dung"]])
    # --- LightGBM (co / khong co dac trung cosine huong 2)
    imp = None
    khong_ls = [d for d in DT if d not in ("da_ghe_truoc", "loai_ty_le")]   # chi dung chuyen hien tai
    khong_ta = [d for d in DT if d not in TA]
    bien_the = (("LightGBM (hanh vi, khong cosine)", [d for d in DT if not d.startswith("cos")]),
                ("LightGBM (khong dung lich su chuyen truoc)", khong_ls),
                ("LightGBM (khong TripAdvisor)", khong_ta),
                ("LightGBM (day du: hanh vi + TripAdvisor + cosine)", DT))
    for ten, cot in (bien_the[-1:] if CHI_DAY_DU else bien_the):
        j = [di[c] for c in cot]
        m = lgb.LGBMRanker(objective="lambdarank", n_estimators=600, **LGB, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                           reg_lambda=1.0, random_state=seed, verbose=-1)
        m.fit(Xtr[:, j], ytr, group=gtr, eval_set=[(Xv[:, j], yv)], eval_group=[gv], eval_at=[10],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        ghi(ten, m.predict(Xt[:, j]))
        if cot is DT:
            so_cay = m.best_iteration_ or m.n_estimators
            imp = pd.Series(m.booster_.feature_importance("gain"), index=cot)
            if luu:
                os.makedirs(os.path.dirname(MODEL), exist_ok=True)
                m.booster_.save_model(MODEL)
    co = dict(seed=seed, train=len(gtr), val=len(gv), test=len(gt), so_cay=so_cay,
              nguoi=" / ".join(f"{k} {len(v)}" for k, v in tap_nguoi.items()))
    return rows, imp, co


# ============================================================================ ban cho UNG DUNG
MODEL_APP = os.path.join(HERE, "models", "lgbm_hanh_vi_app.txt")
THONG_KE_APP = os.path.join(HERE, "models", "hanh_vi_app_thong_ke.npz")


def luu_cho_app(dd, ds, COS, KC, NHOM, VUNG, so_cay):
    """Train lai tren TOAN BO du lieu (moi nguoi) voi so cay = trung vi so cay tot nhat (dung som tren val) qua cac seed;
    dac trung train out-of-fold 5 phan theo nguoi nhu khi danh gia. Luu mo hinh + MOI bang thong ke (tinh tren toan bo)
    de ung dung (train/huong1_hanh_vi/mo_hinh_hanh_vi.py) tinh dac trung GIONG HET luc train."""
    import lightgbm as lgb
    n = len(dd)
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: c["t0"]):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    nguoi = np.array(sorted({c["nguoi"] for c in ds}))
    np.random.default_rng(0).shuffle(nguoi)
    phan = {u: i % 5 for i, u in enumerate(nguoi)}
    Xs, ys, gs = [], [], []
    for f in range(5):
        X, y, g, _ = tao_mau([c for c in ds if phan[c["nguoi"]] == f], lich_su,
                             ThongKe([c for c in ds if phan[c["nguoi"]] != f], n), dd, COS, KC, NHOM, VUNG)
        Xs.append(X); ys.append(y); gs += g
    m = lgb.LGBMRanker(objective="lambdarank", n_estimators=int(so_cay), **LGB, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=1.0,
                       random_state=0, verbose=-1)
    m.fit(np.vstack(Xs), np.concatenate(ys), group=gs)
    m.booster_.save_model(MODEL_APP)
    tk = ThongKe(ds, n)
    luu = dict(DT=np.array(DT), pho_bien=tk.pho_bien, P=tk.P, T=tk.T, Pc=tk.Pc, gio_p=tk.gio_p, mua_p=tk.mua_p,
               o_lai=tk.o_lai, ngoai_pb=NGOAI["pb"], ngoai_Pc=NGOAI["Pc"], COS=COS, KC=KC, NHOM=NHOM, VUNG=VUNG,
               THOI_GIAN=dd.time.to_numpy() / 3600, ten=dd.ten.to_numpy(), so_cay=int(so_cay),
               so_nguoi=np.array([len({c["nguoi"] for c in ds if x in c["diem"]}) for x in range(n)]))
    if PHAN_HOI:
        luu.update(app_thich=tk.app_thich, app_bo=tk.app_bo)
    np.savez_compressed(THONG_KE_APP, **luu)
    print(f"ban ung dung: {len(gs)} mau, {int(so_cay)} cay -> {MODEL_APP}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--thu_muc_app", default=B, help="thu muc chua ba_vung-*-app.csv (tao_du_lieu_tu_app.py)")
    a = ap.parse_args()
    t0 = time.time()
    dd, lg, COS, ta = nap(a.thu_muc_app)
    if PHAN_HOI:
        DT.extend(["app_thich", "app_bo"])
    so_app = int((lg.nguon == "app").sum()) if "nguon" in lg else 0
    print(f"du lieu app: {so_app} luot ghe trong lich trinh da chot, "
          f"{len(PHAN_HOI[0]) if PHAN_HOI else 0} phan hoi Thich / Doi / Khong thich", flush=True)
    NGOAI.update(thong_ke_ngoai(ta, len(dd)))
    ds = hanh_trinh(lg)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    NHOM, VUNG = dd.nhom.to_numpy(), dd.vung.to_numpy()
    assert (dd.clus.to_numpy() == np.arange(len(dd))).all()
    print(f"{len(ds)} chuyen ({sum(len(c['diem']) >= 2 for c in ds)} chuyen >= 2 diem), "
          f"{len({c['nguoi'] for c in ds})} nguoi / nhom tour, {len(dd)} dia diem | TripAdvisor: "
          f"{ta.review_id.nunique()} review / {ta.user_id.nunique()} nguoi nhac {ta.clus.nunique()} diem", flush=True)
    rows, imps, so_cay = [], [], []
    for s in range(a.seeds):
        r, imp, co = chay(s, dd, ds, COS, KC, NHOM, VUNG, luu=(s == 0))
        rows += r
        imps.append(imp)
        so_cay.append(co["so_cay"])
        print(f"seed {s}: mau train {co['train']} / val {co['val']} / test {co['test']} | nguoi {co['nguoi']}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    tt = df.groupby(["nhom", "cach"])[TEN_CS + ["so_mau"]].agg(["mean", "std"])
    bang = pd.DataFrame({c: [f"{m:.3f} ± {s:.3f}" for m, s in zip(tt[(c, 'mean')], tt[(c, 'std')])] for c in TEN_CS},
                        index=tt.index)
    bang["so_mau_test"] = tt[("so_mau", "mean")].round(0).astype(int).to_numpy()
    bang.to_csv(OUT.replace(".csv", "_tom_tat.csv"), encoding="utf-8-sig")
    pd.set_option("display.width", 250)
    for nh in [x for x in ("tat ca", "YFCC (hanh vi that)", "tour", "app") if x in bang.index.get_level_values(0)]:
        x = bang.loc[nh].copy()
        x["_k"] = [float(v.split(" ")[0]) for v in x["NDCG@10"]]
        print(f"\n=== {nh} (trung binh ± do lech, {a.seeds} seed) ===\n" +
              x.sort_values("_k", ascending=False).drop(columns="_k").to_string())
    imp = pd.concat(imps, axis=1).mean(1)
    print("\ndo quan trong (gain, trung binh):", (imp / imp.sum()).sort_values(ascending=False).round(3).to_dict())
    luu_cho_app(dd, ds, COS, KC, NHOM, VUNG, np.median(so_cay))
    print(f"so cay tot nhat theo seed: {so_cay}")
    print(f"({time.time() - t0:.0f}s) -> {OUT}")


if __name__ == "__main__":
    main()

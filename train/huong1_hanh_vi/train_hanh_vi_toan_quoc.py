# -*- coding: utf-8 -*-
"""
HUONG 1 (TOAN QUOC) - GOI Y DIEM TIEP THEO CHO DU KHACH MOI, hoc tu hanh vi tap the + thich nghi trong phien.
Du lieu: data_vn/toan_quoc/ (33 vung, 1.301 dia diem, 13.122 hanh trinh: tour / YFCC / Commons).

BAI TOAN: biet k diem DA GHE trong hanh trinh (phien hien tai) -> xep hang moi diem CUNG VUNG chua ghe; dap an = diem
ghe tiep theo. Moi hanh trinh n diem -> n-1 mau (k = 1 .. n-1) = "biet k diem dau, doan phan con lai" tung buoc.

CHIA TAP (cot `tap` cua bo du lieu, theo NHOM: nhom tour gan trung / nguoi chup anh -> khong ro ri):
  A (60%) = train  : moi thong ke hanh vi + mo hinh; mau train dung thong ke OUT-OF-FOLD 5 phan theo nhom
  B (20%) = val    : CHON SIEU THAM SO (luoi) + dung som
  C (20%) = test   : BAO CAO MOT LAN (thong ke tinh tren toan A)

DAC TRUNG moi cap (mau, ung vien):
  hanh vi tap the (chi tu A): pho_bien, chuyen (Markov P(b|a)), chuyen_dem, cung_chuyen (TB P cung chuyen voi MOI diem
      da ghe trong phien), gio_khop (gio that: anh / gio lich trinh tour ghi ro; khong co -> NaN), o_lai, mua_khop
  khong gian: kc_km, kc_hang (tu diem vua ghe)
  noi dung / so thich trong phien: loai_ty_le, cung_loai, da_ghe_truoc, cos_noi_dung + cos_max (TF-IDF mo ta: ten, nhom,
      the, tai lieu tour tap train, Wikipedia), the_khop (cosine vector xac suat 12 the voi TB cac diem da ghe)
  thuoc tinh diem: thoi_gian_uoc, so_xac_nhan, dv_an_uong, dv_tham_quan (Overture), co_wiki
  ngu canh: nguon_that (anh = 1, tour = 0), vi_tri (= k)
MOC SO SANH: pho bien, gan nhat, Markov, cung chuyen, noi dung (cosine), khop the.
BIEN THE (ablation): khong thich nghi phien (bo dac trung tinh tu TOAN BO diem da ghe), khong noi dung, chi hanh vi.
Ra: results/hanh_vi_toan_quoc.md (+ .csv), results/hanh_vi_toan_quoc_luoi.csv, models/lgbm_hanh_vi_toan_quoc.txt
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/train_hanh_vi_toan_quoc.py [--nhanh]
"""
import argparse
import itertools
import json
import os
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
OUT = os.path.join(HERE, "results", "hanh_vi_toan_quoc")
MODEL = os.path.join(HERE, "models", "lgbm_hanh_vi_toan_quoc.txt")
THE = ["bien_dao", "nui_deo", "thac_hang", "song_ho", "tam_linh", "lich_su", "bao_tang", "cho", "vui_choi", "cong_vien",
       "ngam_canh", "cong_trinh"]
DT_GOC = ["pho_bien", "chuyen", "chuyen_dem", "cung_chuyen", "gio_khop", "o_lai", "mua_khop", "kc_km", "kc_hang",
          "loai_ty_le", "cung_loai", "da_ghe_truoc", "cos_noi_dung", "cos_max", "the_khop", "thoi_gian_uoc", "so_xac_nhan",
          "dv_an_uong", "dv_tham_quan", "co_wiki", "nguon_that", "vi_tri"]
# 11 dac trung bo sung 25/11/2026 (thu nghiem train/huong1_hanh_vi/thu_cai_tien.py: chon tren B, C +0,0097 NDCG@10):
# Markov bac 2 (lui ve bac 1), chuyen tiep theo nhom loai, chuyen nguoc, cung chuyen lon nhat + lift dong xuat hien,
# khoang cach toi diem dau / TB toi cac diem da ghe / tuong doi so voi trung vi ung vien, pho bien tach theo nguon.
DT_MOI = ["m2_p", "m2_dem", "nhom_chuyen", "nguoc", "cung_max", "lift", "kc_dau", "kc_tb_da_ghe", "kc_tuong_doi",
          "pb_tour", "pb_anh"]
DT = DT_GOC + DT_MOI
PHIEN = ["cung_chuyen", "loai_ty_le", "da_ghe_truoc", "cos_noi_dung", "cos_max", "the_khop",   # dung MOI diem da ghe
         "m2_p", "m2_dem", "cung_max", "lift", "kc_dau", "kc_tb_da_ghe"]
NOI_DUNG = ["cos_noi_dung", "cos_max", "the_khop", "loai_ty_le", "cung_loai"]
CHI_HANH_VI = ["pho_bien", "chuyen", "chuyen_dem", "cung_chuyen", "gio_khop", "o_lai", "mua_khop", "kc_km", "kc_hang",
               "nguon_that", "vi_tri"] + DT_MOI
# LUOI SIEU THAM SO (chon tren B theo NDCG@10)
LUOI = dict(num_leaves=[7, 15, 31], learning_rate=[0.05, 0.1], min_child_samples=[20, 50, 100])
CO_DINH = dict(objective="lambdarank", n_estimators=1500, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
               reg_lambda=1.0, verbose=-1)
DUNG_SOM = 50
SEEDS = [0, 1, 2]
TEN_CS = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]


# ============================================================================ du lieu
def nap(app=False, f_gio=None, them=False):
    """app=True: ghep them lich da chot trong app (du_lieu_train/toan_quoc/app/, train/huong1_hanh_vi/tao_du_lieu_tu_app.py).
    f_gio: tep gio lich trinh tour khac (thi nghiem train/huong1_hanh_vi/thu_gio_tour.py).
    them=True: ghep hanh trinh tu tour thu thap them (du_lieu_train/toan_quoc/them/, xu_ly/them_tour_moi.py) - CHI vao A."""
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig").sort_values("ma_dd").reset_index(drop=True)
    assert (dd.ma_dd.to_numpy() == np.arange(len(dd))).all()
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig")
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    if app:
        lg = pd.concat([lg, pd.read_csv(os.path.join(TQ_TRAIN, "app", "luot_ghe_app.csv"), encoding="utf-8-sig")], ignore_index=True)
        ht = pd.concat([ht, pd.read_csv(os.path.join(TQ_TRAIN, "app", "hanh_trinh_app.csv"), encoding="utf-8-sig")], ignore_index=True)
    # them: True = them/ (tour thu them); chuoi / danh sach = ten thu muc them (vd "them_commons" - anh Commons 2004-2014,
    # xu_ly/them_commons_truoc_2015.py). Moi thu muc co hanh_trinh_them.csv + luot_ghe_them.csv, CHI tap A.
    for tm in (["them"] if them is True else [them] if isinstance(them, str) else list(them or [])):
        lg = pd.concat([lg, pd.read_csv(os.path.join(TQ_TRAIN, tm, "luot_ghe_them.csv"), encoding="utf-8-sig")], ignore_index=True)
        ht = pd.concat([ht, pd.read_csv(os.path.join(TQ_TRAIN, tm, "hanh_trinh_them.csv"), encoding="utf-8-sig")], ignore_index=True)
        assert (ht.drop_duplicates("trail_id").shape[0] == len(ht)), "trung trail_id"
    gt = pd.read_csv(f_gio or os.path.join(TQ_TRAIN, "luot_ghe_gio_tour.csv"), encoding="utf-8-sig")
    lg = lg.merge(ht[["trail_id", "nguon", "nguoi_dung", "vung", "tap"]], on="trail_id")
    lg = lg.merge(gt, on=["trail_id", "ma_dd"], how="left").sort_values(["trail_id", "thu_tu"])
    lg["t_dau"], lg["t_cuoi"] = pd.to_datetime(lg.t_dau, errors="coerce"), pd.to_datetime(lg.t_cuoi, errors="coerce")
    return dd, lg


def hanh_trinh(lg):
    ds = []
    for tid, g in lg.groupby("trail_id", sort=False):
        anh = g.nguon.iat[0] != "tour"
        if anh:
            gio = (g.t_cuoi.dt.hour + g.t_cuoi.dt.minute / 60).tolist()
            o_lai = ((g.t_cuoi - g.t_dau).dt.total_seconds() / 60).tolist()
            mua = (g.t_dau.dt.month.iat[0] - 1) // 3
        else:                                              # tour: gio THAT chi khi lich trinh ghi ro, con lai NaN
            gio, o_lai, mua = g.gio_lich_trinh.tolist(), [np.nan] * len(g), None
        ds.append(dict(id=tid, nguoi=g.nguoi_dung.iat[0], nguon=g.nguon.iat[0], vung=g.vung.iat[0], tap=g.tap.iat[0],
                       t0=g.t_dau.iat[0], diem=g.ma_dd.tolist(), gio=gio, o_lai=o_lai, mua=mua))
    return ds


def noi_dung(dd):
    """TF-IDF mo ta dia diem -> ma tran cosine. Tai lieu tour chi gom cau tap TRAIN (A) -> khong ro ri."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    import sys
    sys.path.insert(0, os.path.join(HERE, "xu_ly"))
    from tao_du_lieu_toan_quoc import bo_dau
    tl = pd.read_json(os.path.join(TQ_TRAIN, "tai_lieu_dia_diem.jsonl"), lines=True).set_index("ma_dd").tai_lieu
    w = pd.read_json(os.path.join(TQ, "wikipedia_dia_diem.jsonl"), lines=True)
    w = w[w.ma_dd >= 0].groupby("ma_dd").noi_dung.apply(lambda s: " ".join(x[:800] for x in s))
    txt = [bo_dau(" ".join(str(x) for x in (r.ten, r.nhom, r.the, tl.get(r.ma_dd, ""), w.get(r.ma_dd, ""))))
           for r in dd.itertuples()]
    X = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_df=0.5, sublinear_tf=True).fit_transform(txt)
    return (X @ X.T).toarray()


# ============================================================================ thong ke (chi tu tap cho truoc)
_NHOM = None


def _nhom_dia_diem():
    global _NHOM
    if _NHOM is None:
        dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig", usecols=["ma_dd", "nhom"])
        _NHOM = dd.sort_values("ma_dd").nhom.to_numpy().astype(str)
    return _NHOM


class ThongKe:
    def __init__(self, chuyen, n, nhom=None):
        """nhom: nhom loai cua tung dia diem (S["NHOM"]) - can cho dac trung chuyen tiep theo nhom."""
        nguoi = [set() for _ in range(n)]
        self.T, self.C = np.zeros((n, n)), np.zeros((n, n))
        self.gio, self.mua = np.zeros((n, 8)), np.zeros((n, 4))
        o, so = np.zeros(n), np.zeros(n)
        for c in chuyen:
            d = c["diem"]
            for i, x in enumerate(d):
                nguoi[x].add(c["nguoi"])
                if c["gio"][i] == c["gio"][i]:                         # khong NaN
                    self.gio[x, int(c["gio"][i] // 3) % 8] += 1
                if c["mua"] is not None:
                    self.mua[x, c["mua"]] += 1
                if c["o_lai"][i] == c["o_lai"][i] and 0 < c["o_lai"][i] <= 300:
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
        self.mua_p = (self.mua + 0.5) / (self.mua.sum(1, keepdims=True) + 2)
        self.o_lai = np.where(so > 0, o / np.maximum(so, 1), np.nan)
        # ---- thong ke cho 11 dac trung bo sung
        self.T2 = {}                                          # (a, b) -> {c: so lan} (Markov bac 2)
        if nhom is None:                                      # goi tu script khac: doc nhom tu danh muc dia diem
            nhom = _nhom_dia_diem()
        nhom = np.asarray(nhom).astype(str)
        assert len(nhom) == n, "so dia diem khac danh muc"
        ma_nhom = {g: i for i, g in enumerate(sorted(set(nhom)))}
        self.nh = np.array([ma_nhom[g] for g in nhom])
        NT = np.zeros((len(ma_nhom), len(ma_nhom)))
        dem, pb_t, pb_a = np.zeros(n), np.zeros(n), np.zeros(n)
        for c in chuyen:
            d = c["diem"]
            for a, b, x in zip(d[:-2], d[1:-1], d[2:]):
                m = self.T2.setdefault((a, b), {})
                m[x] = m.get(x, 0) + 1
            for a, b in zip(d[:-1], d[1:]):
                NT[self.nh[a], self.nh[b]] += 1
            for x in set(d):
                dem[x] += 1
                if c["nguon"] == "tour":
                    pb_t[x] += 1
                else:
                    pb_a[x] += 1
        self.NTp = (NT + 1) / (NT.sum(1, keepdims=True) + len(ma_nhom))
        self.dem, self.so_chuyen = dem, max(len(chuyen), 1)
        self.pb_tour, self.pb_anh = np.log1p(pb_t), np.log1p(pb_a)


def dac_trung_moi(tk, ung, tien, S):
    """11 dac trung bo sung (DT_MOI)."""
    cuoi = tien[-1]
    if len(tien) >= 2:
        dm = tk.T2.get((tien[-2], cuoi), {})
        tong = sum(dm.values())
        dem2 = np.array([dm.get(int(u), 0) for u in ung], float)
        m2 = (dem2 + tk.P[cuoi, ung]) / (tong + 1.0)                 # lui ve Markov bac 1 (trong so 1)
    else:
        dem2, m2 = np.full(len(ung), np.nan), np.full(len(ung), np.nan)
    ky_vong = np.outer(tk.dem[tien], tk.dem[ung]) / tk.so_chuyen + 1e-9
    lift = np.log((tk.C[np.ix_(tien, ung)] + 0.5) / (ky_vong + 0.5)).mean(0)
    kc_ung = S["KC"][cuoi, ung]
    return np.c_[m2, np.log1p(dem2), tk.NTp[tk.nh[cuoi], tk.nh[ung]], tk.P[ung, cuoi], tk.Pc[np.ix_(tien, ung)].max(0),
                 lift, S["KC"][tien[0], ung], S["KC"][np.ix_(tien, ung)].mean(0), kc_ung / (np.median(kc_ung) + 1e-6),
                 tk.pb_tour[ung], tk.pb_anh[ung]]


def dac_trung(tk, ung, tien, truoc, gio_cuoi, mua, nguon_that, S):
    cuoi = tien[-1]
    lich = list(truoc) + list(tien)
    loai = pd.Series(S["NHOM"][lich]).value_counts(normalize=True)
    kc = S["KC"][cuoi, ung]
    gk = tk.gio_p[ung, int((gio_cuoi + 1) // 3) % 8] if gio_cuoi == gio_cuoi else np.full(len(ung), np.nan)
    the_ls = S["THE"][tien].mean(0)
    the_khop = (S["THE"][ung] @ the_ls) / (np.linalg.norm(S["THE"][ung], axis=1) * np.linalg.norm(the_ls) + 1e-9)
    F = np.c_[tk.pho_bien[ung], tk.P[cuoi, ung], np.log1p(tk.T[cuoi, ung]), tk.Pc[np.ix_(tien, ung)].mean(0), gk,
              np.nan_to_num(tk.o_lai[ung], nan=-1), tk.mua_p[ung, mua] if mua is not None else np.full(len(ung), np.nan),
              kc, kc.argsort().argsort(), loai.reindex(S["NHOM"][ung]).fillna(0).to_numpy(),
              S["NHOM"][ung] == S["NHOM"][cuoi], np.isin(ung, list(truoc)),
              S["COS"][np.ix_(tien, ung)].mean(0), S["COS"][np.ix_(tien, ung)].max(0), the_khop,
              S["THOI_GIAN"][ung], S["XN"][ung], S["AN"][ung], S["TQ"][ung], S["WIKI"][ung],
              np.full(len(ung), nguon_that), np.full(len(ung), len(tien))]
    return np.c_[F, dac_trung_moi(tk, ung, tien, S)].astype(float)


def tao_mau(chuyen, lich_su, tk, S):
    X, y, g, meta = [], [], [], []
    for c in chuyen:
        d = c["diem"]
        truoc = lich_su.get((c["nguoi"], c["id"]), [])
        for k in range(1, len(d)):
            tien, dich = d[:k], d[k]
            ung = S["THEO_VUNG"].get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, tien)]
            if dich not in ung or len(ung) < 2:
                continue
            X.append(dac_trung(tk, ung, tien, truoc, c["gio"][k - 1], c["mua"], int(c["nguon"] != "tour"), S))
            y.append((ung == dich).astype(int))
            g.append(len(ung))
            meta.append(dict(nguon=c["nguon"], vung=c["vung"], k=k))
    return np.vstack(X), np.concatenate(y), g, pd.DataFrame(meta)


def chi_so(diem, y, g):
    out, s = [], 0
    for n in g:
        sc, lb = diem[s:s + n], y[s:s + n]
        t = sc[lb.argmax()]
        hang = (sc > t).sum() + ((sc == t).sum() - 1) / 2 + 1          # hang ky vong khi bang diem
        out.append((hang == 1, hang <= 5, hang <= 10, 1 / hang, (1 / np.log2(hang + 1)) if hang <= 10 else 0))
        s += n
    return np.array(out, float)


# ============================================================================ nhat ky tung buoc
class NhatKy:
    """ghi THAM SO + KET QUA + THOI GIAN tung buoc -> results/hanh_vi_toan_quoc_nhat_ky.md (doc) va .json (dung lai)."""
    def __init__(self):
        self.t0 = self._t = time.time()
        self.buoc = []
        self.md = ["# Nhật ký train mô hình gợi ý – bộ dữ liệu toàn quốc", "",
                   f"Chạy lúc {time.strftime('%Y-%m-%d %H:%M:%S')}. Mỗi bước ghi tham số, số liệu và thời gian chạy.", ""]

    def ghi(self, ten, tham_so=None, ket_qua=None, bang=None):
        giay = round(time.time() - self._t, 1)
        self._t = time.time()
        self.buoc.append(dict(buoc=ten, giay=giay, tham_so=tham_so or {}, ket_qua=ket_qua or {}))
        self.md += [f"## {ten}", "", f"_Thời gian: {giay} s (tổng {time.time() - self.t0:.0f} s)_", ""]
        for nhan, d in (("Tham số", tham_so), ("Kết quả", ket_qua)):
            if d:
                self.md += [f"**{nhan}:**", ""] + [f"- `{k}`: {v}" for k, v in d.items()] + [""]
        if bang is not None:
            self.md += ["```", bang if isinstance(bang, str) else bang.to_string(), "```", ""]
        print(f"[{time.time() - self.t0:6.0f}s] {ten}", flush=True)

    def luu(self):
        open(OUT + "_nhat_ky.md", "w", encoding="utf-8").write("\n".join(self.md))
        json.dump(self.buoc, open(OUT + "_nhat_ky.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)


def md5(f):
    import hashlib
    return hashlib.md5(open(f, "rb").read()).hexdigest()[:12]


def tao_mau_oof(chuyen, lich_su, n, S, seed=42):
    """mau co thong ke OUT-OF-FOLD 5 phan theo nhom (thong ke khong chua chinh nhom cua mau)."""
    nh = np.array(sorted({c["nguoi"] for c in chuyen}))
    np.random.default_rng(seed).shuffle(nh)
    phan = {u: i % 5 for i, u in enumerate(nh)}
    Xs, ys, gs, so = [], [], [], {}
    for f in range(5):
        X, y, g, _ = tao_mau([c for c in chuyen if phan[c["nguoi"]] == f], lich_su,
                             ThongKe([c for c in chuyen if phan[c["nguoi"]] != f], n, S["NHOM"]), S)
        Xs.append(X); ys.append(y); gs += g
        so[f"phan_{f}"] = len(g)
    return np.vstack(Xs), np.concatenate(ys), gs, so


# ============================================================================ main
def main():
    import platform
    import lightgbm as lgb
    import sklearn
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhanh", action="store_true", help="luoi nho (thu nhanh)")
    ap.add_argument("--app", action="store_true", help="ghep lich da chot trong app; ket qua ghi *_co_app (giu ban da bao cao)")
    a = ap.parse_args()
    global OUT, MODEL
    if a.app:
        OUT, MODEL = OUT + "_co_app", MODEL.replace(".txt", "_co_app.txt")
    t0 = time.time()
    nk = NhatKy()
    luoi = dict(num_leaves=[15], learning_rate=[0.1], min_child_samples=[50]) if a.nhanh else LUOI
    TEP = ["dia_diem_day_du.csv", "luot_ghe.csv", "hanh_trinh.csv", "luot_ghe_gio_tour.csv", "tai_lieu_dia_diem.jsonl",
           "wikipedia_dia_diem.jsonl"]
    nk.ghi("Bước 0 – Cấu hình", dict(
        python=platform.python_version(), lightgbm=lgb.__version__, scikit_learn=sklearn.__version__,
        mo_hinh="LightGBM LGBMRanker (LambdaMART, objective = lambdarank)", luoi_sieu_tham_so=luoi,
        tham_so_co_dinh=CO_DINH, dung_som=f"{DUNG_SOM} vòng không tăng NDCG@10 trên B", seeds=SEEDS,
        chia_tap="A = train, B = chọn tham số + dừng sớm, C = báo cáo một lần (cột tap của bộ dữ liệu, chia theo nhóm)",
        dac_trung=DT, dac_trung_phien=PHIEN, dac_trung_noi_dung=NOI_DUNG,
        md5_du_lieu={f: md5(os.path.join(TQ_TRAIN if os.path.exists(os.path.join(TQ_TRAIN, f)) else TQ, f)) for f in TEP}))
    # ---------------- 1. nap du lieu
    dd, lg = nap(a.app)
    ds = hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    nk.ghi("Bước 1 – Nạp dữ liệu", dict(thu_muc=TQ), dict(
        so_dia_diem=n, so_vung=int(dd.vung.nunique()), so_luot_ghe=len(lg), so_hanh_trinh=len(ds),
        hanh_trinh_theo_nguon=pd.Series([c["nguon"] for c in ds]).value_counts().to_dict(),
        hanh_trinh_ge2_diem_theo_tap={k: len(v) for k, v in tap.items()},
        so_nhom_theo_tap={k: len({c["nguoi"] for c in v}) for k, v in tap.items()},
        luot_tour_co_gio_that=int(lg.gio_lich_trinh.notna().sum())))
    # ---------------- 2. noi dung + khoang cach
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    COS = noi_dung(dd)
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=COS,
             THE=dd[[f"the_p_{t}" for t in THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    od = COS[~np.eye(n, dtype=bool)]
    nk.ghi("Bước 2 – Ma trận nội dung và khoảng cách", dict(
        noi_dung="TF-IDF (ngram 1-2, min_df 2, max_df 0,5, sublinear_tf) trên tên + nhóm + thẻ + tài liệu tour (câu tập A) + Wikipedia (800 ký tự / bài)",
        khoang_cach="haversine (km)", the="12 xác suất thẻ (xu_ly/lam_giau_dia_diem.py)"), dict(
        cosine_tb_ngoai_duong_cheo=round(float(od.mean()), 4), cosine_p95=round(float(np.percentile(od, 95)), 4),
        so_vung=len(S["THEO_VUNG"]), ung_vien_lon_nhat_mot_vung=int(max(len(v) for v in S["THEO_VUNG"].values()))))
    # ---------------- 3. tao mau
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    Xa, ya, ga, theo_phan = tao_mau_oof(tap["A"], lich_su, n, S)
    tk = ThongKe(tap["A"], n, S["NHOM"])
    Xb, yb, gb, mb = tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = tao_mau(tap["C"], lich_su, tk, S)
    tkdt = pd.DataFrame(Xa, columns=DT).describe().T[["mean", "std", "min", "max"]].round(3)
    tkdt["thieu_%"] = (pd.DataFrame(Xa, columns=DT).isna().mean() * 100).round(1)
    nk.ghi("Bước 3 – Tạo mẫu", dict(
        moi_mau="1 lần dự đoán = biết k điểm đã ghé, xếp hạng mọi điểm cùng vùng chưa ghé; nhãn 1 = điểm ghé tiếp theo",
        thong_ke_mau_A="out-of-fold 5 phần theo nhóm trong A (seed 42)", thong_ke_mau_B_C="tính trên toàn bộ A"), dict(
        so_lan_du_doan=dict(A=len(ga), B=len(gb), C=len(gc)), so_dong=dict(A=len(ya), B=len(yb), C=len(yc)),
        A_theo_phan_out_of_fold=theo_phan,
        ung_vien_moi_lan=dict(trung_binh=round(float(np.mean(ga)), 1), nho_nhat=int(np.min(ga)), lon_nhat=int(np.max(ga))),
        C_theo_nguon=mc.nguon.value_counts().to_dict()), bang=tkdt)
    di = {d: j for j, d in enumerate(DT)}
    duong_hoc = []

    def huan_luyen(cot, ts, seed, nhan=""):
        j = [di[c] for c in cot]
        ls = {}
        t = time.time()
        m = lgb.LGBMRanker(**CO_DINH, **ts, random_state=seed)
        m.fit(Xa[:, j], ya, group=ga, eval_set=[(Xb[:, j], yb)], eval_group=[gb], eval_at=[10],
              callbacks=[lgb.early_stopping(DUNG_SOM, verbose=False), lgb.record_evaluation(ls)])
        cv = ls.get("valid_0", {}).get("ndcg@10", [])
        duong_hoc.extend(dict(cau_hinh=nhan, seed=seed, vong=v + 1, ndcg10_B=round(x, 5)) for v, x in enumerate(cv))
        return m, j, round(time.time() - t, 1)

    # ---------------- 4. luoi sieu tham so tren B
    kq = []
    for vals in itertools.product(*luoi.values()):
        ts = dict(zip(luoi, vals))
        nhan = "luoi | " + ", ".join(f"{k}={v}" for k, v in ts.items())
        m, j, giay = huan_luyen(DT, ts, 0, nhan)
        nd = chi_so(m.predict(Xb[:, j]), yb, gb)[:, 4].mean()
        kq.append(dict(**ts, so_cay_tot_nhat=m.best_iteration_, NDCG10_B=round(nd, 4), giay=giay))
    L = pd.DataFrame(kq).sort_values("NDCG10_B", ascending=False).reset_index(drop=True)
    L.to_csv(OUT + "_luoi.csv", index=False, encoding="utf-8-sig")
    tot = {k: (int(L.iloc[0][k]) if k != "learning_rate" else float(L.iloc[0][k])) for k in luoi}
    nk.ghi("Bước 4 – Chọn siêu tham số trên B (lưới, seed 0)", dict(luoi=luoi, tieu_chi="NDCG@10 trên B (không chạm C)"),
           dict(so_cau_hinh=len(L), cau_hinh_chon=tot, NDCG10_B_tot_nhat=float(L.NDCG10_B.max()),
                NDCG10_B_kem_nhat=float(L.NDCG10_B.min()), chenh_lech=round(float(L.NDCG10_B.max() - L.NDCG10_B.min()), 4)),
           bang=L)
    # ---------------- 5. train cuoi + 6. danh gia C
    rows, imp, so_cay, chi_tiet = [], [], [], []

    def ghi_kq(cach, diem, seed=0):
        r = chi_so(diem, yc, gc)
        nhom = [("tat ca", np.ones(len(gc), bool))] + \
               [(f"nguon: {x}", (mc.nguon == x).to_numpy()) for x in ("tour", "yfcc", "commons")] + \
               [(f"k = {x}", (mc.k == x).to_numpy()) for x in (1, 2)] + [("k >= 3", (mc.k >= 3).to_numpy())]
        for ten, msk in nhom:
            if msk.any():
                rows.append(dict(seed=seed, cach=cach, nhom=ten, so_mau=int(msk.sum()), **dict(zip(TEN_CS, r[msk].mean(0)))))
        return r[:, 4].mean()

    for ten, diem in (("moc: pho bien", Xc[:, di["pho_bien"]]), ("moc: gan nhat", -Xc[:, di["kc_km"]]),
                      ("moc: Markov", Xc[:, di["chuyen"]] + 1e-3 * Xc[:, di["pho_bien"]]),
                      ("moc: cung chuyen", Xc[:, di["cung_chuyen"]] + 1e-3 * Xc[:, di["pho_bien"]]),
                      ("moc: noi dung (cosine TF-IDF)", Xc[:, di["cos_noi_dung"]]),
                      ("moc: khop the", Xc[:, di["the_khop"]] + 1e-3 * Xc[:, di["pho_bien"]])):
        ghi_kq(ten, diem)
    bien_the = [("LightGBM day du", DT),
                ("LightGBM khong thich nghi phien", [d for d in DT if d not in PHIEN]),
                ("LightGBM khong noi dung", [d for d in DT if d not in NOI_DUNG]),
                ("LightGBM chi hanh vi tap the", CHI_HANH_VI),
                ("LightGBM 22 dac trung goc", DT_GOC)]
    for ten, cot in bien_the:
        for s in SEEDS:
            m, j, giay = huan_luyen(cot, tot, s, f"{ten} | seed {s}")
            ndb = chi_so(m.predict(Xb[:, j]), yb, gb)[:, 4].mean()
            ndc = ghi_kq(ten, m.predict(Xc[:, j]), s)
            chi_tiet.append(dict(bien_the=ten, seed=s, so_dac_trung=len(cot), so_cay=m.best_iteration_, giay=giay,
                                 NDCG10_B=round(ndb, 4), NDCG10_C=round(ndc, 4)))
            if cot is DT:
                so_cay.append(m.best_iteration_)
                imp.append(pd.Series(m.booster_.feature_importance("gain"), index=cot))
                if s == 0:
                    m0, j0 = m, j
                    os.makedirs(os.path.dirname(MODEL), exist_ok=True)
                    m.booster_.save_model(MODEL)
    nk.ghi("Bước 5 – Train cuối với tham số đã chọn (học trên A, dừng sớm trên B)",
           dict(tham_so=tot, seeds=SEEDS, bien_the=[t for t, _ in bien_the]),
           dict(so_cay_mo_hinh_day_du=so_cay, mo_hinh_luu=MODEL), bang=pd.DataFrame(chi_tiet))
    pd.DataFrame(duong_hoc).to_csv(OUT + "_duong_hoc.csv", index=False, encoding="utf-8-sig")
    df = pd.DataFrame(rows)
    df.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    tt = df.groupby(["nhom", "cach"])[TEN_CS + ["so_mau"]].agg(["mean", "std"])

    def bang(nhom):
        x = tt.loc[nhom]
        b = pd.DataFrame({c: [f"{mu:.3f}" + (f" ± {sd:.3f}" if sd == sd and sd > 0 else "")
                              for mu, sd in zip(x[(c, 'mean')], x[(c, 'std')])] for c in TEN_CS}, index=x.index)
        b["so_mau"] = x[("so_mau", "mean")].astype(int).to_numpy()
        return b.iloc[np.argsort([-float(v.split(" ")[0]) for v in b["NDCG@10"]])]

    r_m = chi_so(m0.predict(Xc[:, j0]), yc, gc)
    r_k = chi_so(Xc[:, di["chuyen"]] + 1e-3 * Xc[:, di["pho_bien"]], yc, gc)
    vg = pd.DataFrame({"vung": mc.vung, "NDCG@10 LightGBM": r_m[:, 4], "NDCG@10 Markov": r_k[:, 4], "Hit@10 LightGBM": r_m[:, 2]})
    theo_vung = vg.groupby("vung").agg(so_mau=("vung", "size"), **{c: (c, "mean") for c in vg.columns[1:]}).round(3)
    theo_vung = theo_vung.sort_values("so_mau", ascending=False)
    impm = pd.concat(imp, axis=1).mean(1)
    impm = (impm / impm.sum()).sort_values(ascending=False).round(3)
    nhom_bc = [x for x in ["tat ca", "nguon: tour", "nguon: yfcc", "nguon: commons", "k = 1", "k = 2", "k >= 3"]
               if x in tt.index.get_level_values(0)]
    nk.ghi("Bước 6 – Đánh giá MỘT LẦN trên C", dict(chi_so=TEN_CS, nhom=nhom_bc + ["theo vùng"]), dict(
        NDCG10_C_day_du=bang("tat ca").loc["LightGBM day du", "NDCG@10"],
        NDCG10_C_Markov=bang("tat ca").loc["moc: Markov", "NDCG@10"],
        vung_LightGBM_hon_Markov=f"{int((theo_vung['NDCG@10 LightGBM'] > theo_vung['NDCG@10 Markov']).sum())}/{len(theo_vung)}"),
        bang="\n\n".join(f"--- C / {x} ---\n" + bang(x).to_string() for x in nhom_bc)
        + "\n\n--- C / theo vung (seed 0) ---\n" + theo_vung.to_string()
        + "\n\n--- do quan trong dac trung (gain, TB 3 seed) ---\n" + impm.to_string())
    # ---------------- 7. ban cho ung dung: train lai tren A + B + C, so cay = trung vi
    # LUU Y (01/12/2026): ban app DANG DUNG do train/huong1_hanh_vi/ban_app_tu_tuc.py tao (them Commons 2004-2014 +
    # trong so du khach tu tuc 3). Chay lai file nay se ghi de bang ban cu -> chay lai ban_app_tu_tuc.py sau do.
    ds_all = [c for c in ds if len(c["diem"]) >= 2]
    X7, y7, g7, _ = tao_mau_oof(ds_all, lich_su, n, S)
    n_cay = int(np.median(so_cay))
    t = time.time()
    mapp = lgb.LGBMRanker(**{**CO_DINH, "n_estimators": n_cay}, **tot, random_state=0)
    mapp.fit(X7, y7, group=g7)
    f_app = MODEL.replace(".txt", "_app.txt")
    mapp.booster_.save_model(f_app)
    f_ch = MODEL.replace(".txt", "_cau_hinh.json")
    json.dump(dict(tham_so={**CO_DINH, **tot, "n_estimators": n_cay}, dac_trung=DT, the=THE, ngay=time.strftime("%Y-%m-%d"),
                   du_lieu_md5={f: md5(os.path.join(TQ_TRAIN if os.path.exists(os.path.join(TQ_TRAIN, f)) else TQ, f)) for f in TEP}, so_lan_du_doan_train=len(g7),
                   danh_gia_C=dict(NDCG10=float(df[(df.cach == "LightGBM day du") & (df.nhom == "tat ca")]["NDCG@10"].mean()),
                                   ghi_chu="do tren C voi mo hinh hoc tren A (buoc 6)")),
              open(f_ch, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    nk.ghi("Bước 7 – Bản cho ứng dụng (train lại trên A + B + C)", dict(
        so_cay=f"{n_cay} (trung vị số cây dừng sớm của {len(SEEDS)} seed)", tham_so=tot,
        thong_ke="out-of-fold 5 phần theo nhóm trên toàn bộ dữ liệu",
        ghi_chu="KHÔNG đánh giá được vì đã dùng cả C; con số báo cáo là của bước 6"), dict(
        so_lan_du_doan_train=len(g7), giay_train=round(time.time() - t, 1), mo_hinh=f_app, cau_hinh=f_ch))
    # ---------------- bao cao ngan
    md = ["# Gợi ý điểm tiếp theo trên bộ dữ liệu toàn quốc (LightGBM LambdaMART)", "",
          f"- Dữ liệu: {n} địa điểm, 33 vùng. Số lần dự đoán: A {len(ga)}, B {len(gb)}, C {len(gc)}. "
          f"Trung bình {np.mean(gc):.0f} ứng viên mỗi lần.",
          "- Học trên A (thống kê out-of-fold 5 phần theo nhóm), chọn siêu tham số và dừng sớm trên B, **báo cáo một lần trên C**.",
          f"- Lưới chọn trên B: {luoi}. **Chọn: {tot}**, số cây (dừng sớm, {len(SEEDS)} seed): {so_cay}.",
          f"- Cố định: {CO_DINH}, dừng sớm {DUNG_SOM} vòng theo NDCG@10 trên B, seed {SEEDS}.",
          "- Nhật ký từng bước: `results/hanh_vi_toan_quoc_nhat_ky.md`; đường học: `results/hanh_vi_toan_quoc_duong_hoc.csv`.", ""]
    for x in nhom_bc:
        md += [f"## C – {x}", "", bang(x).to_string(), ""]
    md += ["## C – theo vùng (LightGBM đầy đủ, seed 0 so với Markov)", "", theo_vung.to_string(), "",
           "## Độ quan trọng đặc trưng (gain, trung bình 3 seed)", "", impm.to_string(), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    nk.luu()
    print(f"XONG ({time.time() - t0:.0f}s) -> {OUT}_nhat_ky.md")


def _co_tabulate():
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    main()

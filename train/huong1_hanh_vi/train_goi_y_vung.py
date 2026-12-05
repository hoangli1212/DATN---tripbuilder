# -*- coding: utf-8 -*-
"""
GOI Y VUNG DEN (33 vung du lich) cho du khach - hoc tu lua chon vung THAT cua nguoi that:
  - TripAdvisor (Zenodo 7967494): 7.256 lan o khach san cua 3.230 nguoi, co NGAY va KIEU CHUYEN DI;
  - anh YFCC + Commons: cap (nguoi, vung, ngay chup dau tien).
BAI TOAN: moi lan chon vung = 1 mau; biet THANG di, KIEU chuyen di (neu co), cac VUNG DA DEN truoc do (theo thoi gian)
-> xep hang 33 vung; dap an = vung that. Ung vien: moi vung (ke ca da den - du khach co the quay lai).
DAC TRUNG (thong ke chi tu tap train): pho_bien, pho_bien_thang, pho_bien_kieu, chuyen_vung P(v | vung truoc),
  cung_nguoi TB P(v cung nguoi voi cac vung truoc), kc_vung_truoc (km), da_den, khi hau THANG do (mua_tb_mm,
  ngay_mua_lon, tmax_tb, ngay_nang_nong, ngay_ret, ngay_gio_manh, mua_lech = mua thang / TB nam), thanh phan the cua
  vung (ty le 12 the), log so dia diem, log so ngay tour (nguon doc lap: cong ty tour), co_kieu, nguon_anh, thang.
CHIA THEO NGUOI 60 / 20 / 20 (seed 42) -> train / val (chon tham so) / test (bao cao mot lan).
MOC: pho bien, pho bien theo thang, pho bien theo kieu chuyen di, Markov vung truoc (khi co), it mua nhat.
Ra: results/goi_y_vung.md (+ _nhat_ky.md / .json), models/lgbm_goi_y_vung.txt
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/train_goi_y_vung.py
"""
import itertools
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
from train_hanh_vi_toan_quoc import NhatKy, THE, chi_so, md5  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
OUT = os.path.join(HERE, "results", "goi_y_vung")
MODEL = os.path.join(HERE, "models", "lgbm_goi_y_vung.txt")
KIEU = ["COUPLES", "FAMILY", "FRIENDS", "SOLO", "BUSINESS"]
KH = ["mua_tb_mm", "ngay_mua_lon", "tmax_tb", "ngay_nang_nong", "ngay_ret", "ngay_gio_manh"]
LUOI = dict(num_leaves=[7, 15, 31], learning_rate=[0.05, 0.1], min_child_samples=[20, 50])
CO_DINH = dict(objective="lambdarank", n_estimators=1500, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
               reg_lambda=1.0, verbose=-1)
SEEDS = [0, 1, 2]


def nap():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    vg = vg[vg.ten_vung != "Khác"].reset_index(drop=True)
    kh = pd.read_csv(os.path.join(TQ, "khi_hau_vung_thang.csv"), encoding="utf-8-sig")
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig")
    # su kien chon vung
    ta = pd.read_csv(os.path.join(TQ_TRAIN, "chuoi_vung_tripadvisor.csv"), encoding="utf-8-sig")
    ta = ta.assign(ngay=pd.to_datetime(ta.ngay, errors="coerce"), nguoi="ta:" + ta.user_id.astype(str),
                   kieu=ta.kieu_chuyen_di.where(ta.kieu_chuyen_di.isin(KIEU), ""), nguon="tripadvisor",
                   vung=ta.vung_du_lich)
    ta = ta.dropna(subset=["ngay"]).sort_values(["nguoi", "ngay"])
    ta = ta[ta.vung.ne(ta.groupby("nguoi").vung.shift())]           # o lien tiep cung vung = 1 lan chon
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    an = ht[ht.nguon.isin(["yfcc", "commons"])].assign(ngay=lambda x: pd.to_datetime(x.ngay_that, errors="coerce"))
    an = an.dropna(subset=["ngay"]).sort_values("ngay").drop_duplicates(["nguoi_dung", "vung"])
    an = an.assign(nguoi=an.nguoi_dung, kieu="", nguon="anh")
    ev = pd.concat([ta[["nguoi", "ngay", "vung", "kieu", "nguon"]], an[["nguoi", "ngay", "vung", "kieu", "nguon"]]])
    ev = ev[ev.vung.isin(vg.ten_vung)].sort_values(["nguoi", "ngay"]).reset_index(drop=True)
    return vg, kh, dd, ev


class ThongKe:
    def __init__(self, ev, V):
        n = len(V)
        ix = {v: i for i, v in enumerate(V)}
        self.pb = np.zeros(n)
        self.thang = np.zeros((12, n))
        self.kieu = np.zeros((len(KIEU), n))
        self.T = np.zeros((n, n))
        self.C = np.zeros((n, n))
        for u, g in ev.groupby("nguoi"):
            vs = [ix[v] for v in g.vung]
            for v in set(vs):
                self.pb[v] += 1
            for r in g.itertuples():
                self.thang[r.ngay.month - 1, ix[r.vung]] += 1
                if r.kieu in KIEU:
                    self.kieu[KIEU.index(r.kieu), ix[r.vung]] += 1
            for a, b in zip(vs[:-1], vs[1:]):
                self.T[a, b] += 1
            s = list(set(vs))
            for a in s:
                for b in s:
                    if a != b:
                        self.C[a, b] += 1
        sm = lambda M: (M + 0.5) / (M.sum(-1, keepdims=True) + 0.5 * n)
        self.pb_l, self.thang_p, self.kieu_p = np.log1p(self.pb), sm(self.thang), sm(self.kieu)
        self.P, self.Pc = sm(self.T), sm(self.C)


def dac_trung_mot(tk, S, n, t, k, truoc, nguon_anh):
    """dac trung 33 vung cho 1 lan chon: thang t (0-11), kieu k (chi so KIEU, -1 = khong biet), truoc = chi so vung da
    den (theo thoi gian), nguon_anh. Dung chung cho train va app (ung_dung/kham_pha.py)."""
    cuoi = truoc[-1] if truoc else None
    F = np.c_[tk.pb_l, tk.thang_p[t], tk.kieu_p[k] if k >= 0 else np.full(n, np.nan),
              tk.P[cuoi] if cuoi is not None else np.full(n, np.nan),
              tk.Pc[truoc].mean(0) if truoc else np.full(n, np.nan),
              S["KC"][cuoi] if cuoi is not None else np.full(n, np.nan), np.isin(np.arange(n), truoc),
              S["KH"][t], S["MUA_LECH"][t], S["THE"], S["SO_DD"], S["SO_TOUR"],
              np.full(n, k >= 0), np.full(n, nguon_anh), np.full(n, t + 1), np.full(n, len(truoc))]
    return F.astype(float)


def dac_trung_tinh(vg, kh, dd):
    """dac trung tinh cua 33 vung: khoang cach, khi hau theo thang, ty le the dia diem, so dia diem, so ngay tour."""
    V = vg.ten_vung.tolist()
    lat, lon = np.radians(vg.lat.to_numpy()), np.radians(vg.lon.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    khv = kh.set_index(["ten_vung", "thang"])
    KHm = np.array([[[khv.loc[(v, t + 1), c] if (v, t + 1) in khv.index else np.nan for c in KH] for v in V] for t in range(12)])
    tb_nam = np.nanmean(KHm[:, :, 0], axis=0)
    MUA_LECH = KHm[:, :, 0] / np.maximum(tb_nam, 1)
    the = dd.assign(**{f"the_{t}": dd.the.fillna("").str.contains(ten) for t, ten in zip(THE, [
        "Biển", "Núi", "Thác", "Sông", "Tâm linh", "Lịch sử", "Bảo tàng", "Chợ", "Vui chơi", "Công viên", "Ngắm cảnh", "Cầu"])})
    THEm = the.groupby("vung")[[f"the_{t}" for t in THE]].mean().reindex(V).fillna(0).to_numpy()
    return dict(KC=KC, KH=KHm, MUA_LECH=MUA_LECH, THE=THEm, SO_DD=np.log1p(vg.so_dia_diem.to_numpy()),
                SO_TOUR=np.log1p(vg.so_ngay_tour.to_numpy()))


def tap_cua_nguoi(ev):
    """chia theo nguoi 60/20/20 (seed 42) -> {nguoi: A/B/C}."""
    ng = np.array(sorted(ev.nguoi.unique()))
    np.random.default_rng(42).shuffle(ng)
    return {u: ("A" if i < 0.6 * len(ng) else "B" if i < 0.8 * len(ng) else "C") for i, u in enumerate(ng)}


def mau(ev, tk, S, V):
    ix = {v: i for i, v in enumerate(V)}
    n = len(V)
    X, y, g, meta = [], [], [], []
    for u, gr in ev.groupby("nguoi"):
        truoc = []
        for r in gr.itertuples():
            t = r.ngay.month - 1
            k = KIEU.index(r.kieu) if r.kieu in KIEU else -1
            X.append(dac_trung_mot(tk, S, n, t, k, truoc, r.nguon == "anh"))
            y.append((np.arange(n) == ix[r.vung]).astype(int))
            g.append(n)
            meta.append(dict(nguon=r.nguon, co_truoc=bool(truoc), kieu=r.kieu or "-", thang=t + 1))
            truoc.append(ix[r.vung])
    return np.vstack(X), np.concatenate(y), g, pd.DataFrame(meta)


def main():
    import platform
    import lightgbm as lgb
    nk = NhatKy()
    nk.md[0] = "# Nhật ký train mô hình gợi ý vùng đến"
    vg, kh, dd, ev = nap()
    V = vg.ten_vung.tolist()
    n = len(V)
    DT = (["pho_bien", "pho_bien_thang", "pho_bien_kieu", "chuyen_vung", "cung_nguoi", "kc_vung_truoc", "da_den"] + KH +
          ["mua_lech"] + [f"the_{t}" for t in THE] + ["log_so_dia_diem", "log_so_ngay_tour", "co_kieu", "nguon_anh",
                                                      "thang", "so_vung_truoc"])
    nk.ghi("Bước 0 – Cấu hình", dict(python=platform.python_version(), lightgbm=lgb.__version__, mo_hinh="LGBMRanker (lambdarank)",
                                     luoi=LUOI, co_dinh=CO_DINH, seeds=SEEDS, dac_trung=DT,
                                     chia="theo người 60/20/20 (seed 42): train / val (chọn tham số) / test (báo cáo một lần)",
                                     md5={f: md5(os.path.join(TQ_TRAIN if os.path.exists(os.path.join(TQ_TRAIN, f)) else TQ, f)) for f in ["chuoi_vung_tripadvisor.csv", "hanh_trinh.csv",
                                                                                 "khi_hau_vung_thang.csv", "vung.csv"]}))
    # ---- dac trung tinh cua vung
    S = dac_trung_tinh(vg, kh, dd)
    # ---- chia theo nguoi
    tap = tap_cua_nguoi(ev)
    ev["tap"] = ev.nguoi.map(tap)
    nk.ghi("Bước 1 – Nạp dữ liệu và chia tập", dict(nguon="TripAdvisor (Zenodo 7967494) + ảnh YFCC / Commons",
                                                   ung_vien=f"{n} vùng"), dict(
        so_lan_chon_vung=len(ev), so_nguoi=int(ev.nguoi.nunique()), theo_nguon=ev.nguon.value_counts().to_dict(),
        theo_tap=ev.tap.value_counts().to_dict(), co_kieu_chuyen_di=int((ev.kieu != "").sum()),
        lan_chon_co_vung_truoc=int(ev.groupby("nguoi").cumcount().gt(0).sum())))
    tk = ThongKe(ev[ev.tap == "A"], V)
    # train: thong ke out-of-fold 5 phan theo nguoi trong A
    nA = np.array(sorted(ev[ev.tap == "A"].nguoi.unique()))
    np.random.default_rng(0).shuffle(nA)
    ph = {u: i % 5 for i, u in enumerate(nA)}
    eA = ev[ev.tap == "A"].assign(ph=lambda x: x.nguoi.map(ph))
    Xs, ys, gs = [], [], []
    for f in range(5):
        X, y, g, _ = mau(eA[eA.ph == f], ThongKe(eA[eA.ph != f], V), S, V)
        Xs.append(X); ys.append(y); gs += g
    Xa, ya, ga = np.vstack(Xs), np.concatenate(ys), gs
    Xb, yb, gb, mb = mau(ev[ev.tap == "B"], tk, S, V)
    Xc, yc, gc, mc = mau(ev[ev.tap == "C"], tk, S, V)
    nk.ghi("Bước 2 – Tạo mẫu", dict(moi_mau="1 lần chọn vùng, xếp hạng 33 vùng", thong_ke_train="out-of-fold 5 phần theo người"),
           dict(so_mau=dict(A=len(ga), B=len(gb), C=len(gc)), so_dac_trung=len(DT)))
    di = {d: j for j, d in enumerate(DT)}
    # ---- luoi tren B
    kq = []
    for vals in itertools.product(*LUOI.values()):
        ts = dict(zip(LUOI, vals))
        m = lgb.LGBMRanker(**CO_DINH, **ts, random_state=0)
        m.fit(Xa, ya, group=ga, eval_set=[(Xb, yb)], eval_group=[gb], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        kq.append(dict(**ts, so_cay=m.best_iteration_, NDCG5_B=round(chi_so(m.predict(Xb), yb, gb)[:, 4].mean(), 4)))
    L = pd.DataFrame(kq).sort_values("NDCG5_B", ascending=False).reset_index(drop=True)
    tot = {k: (int(L.iloc[0][k]) if k != "learning_rate" else float(L.iloc[0][k])) for k in LUOI}
    nk.ghi("Bước 3 – Chọn siêu tham số trên B", dict(luoi=LUOI, tieu_chi="NDCG@10 (≈ NDCG@5 vì 33 ứng viên) trên B"),
           dict(chon=tot, chenh_lech=round(float(L.NDCG5_B.max() - L.NDCG5_B.min()), 4)), bang=L)
    # ---- danh gia C
    rows = []

    def ghi(cach, diem, seed=0):
        r = chi_so(diem, yc, gc)
        for ten, msk in [("tat ca", np.ones(len(gc), bool)), ("TripAdvisor", (mc.nguon == "tripadvisor").to_numpy()),
                         ("anh", (mc.nguon == "anh").to_numpy()), ("lan dau (khong vung truoc)", ~mc.co_truoc.to_numpy()),
                         ("co vung truoc", mc.co_truoc.to_numpy())]:
            if msk.any():
                rows.append(dict(seed=seed, cach=cach, nhom=ten, so_mau=int(msk.sum()),
                                 **dict(zip(["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"], r[msk].mean(0)))))

    ghi("moc: pho bien", Xc[:, di["pho_bien"]])
    ghi("moc: pho bien theo thang", Xc[:, di["pho_bien_thang"]])
    ghi("moc: pho bien theo kieu chuyen di", np.nan_to_num(Xc[:, di["pho_bien_kieu"]], nan=0) + 1e-3 * Xc[:, di["pho_bien"]])
    ghi("moc: Markov vung truoc", np.nan_to_num(Xc[:, di["chuyen_vung"]], nan=0) + 1e-3 * Xc[:, di["pho_bien"]])
    ghi("moc: it mua nhat thang do", -Xc[:, di["mua_tb_mm"]])
    so_cay, imp = [], []
    for s in SEEDS:
        m = lgb.LGBMRanker(**CO_DINH, **tot, random_state=s)
        m.fit(Xa, ya, group=ga, eval_set=[(Xb, yb)], eval_group=[gb], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        ghi("LightGBM day du", m.predict(Xc), s)
        so_cay.append(m.best_iteration_)
        imp.append(pd.Series(m.booster_.feature_importance("gain"), index=DT))
        if s == 0:
            m.booster_.save_model(MODEL)
    khong_kh = [j for d, j in di.items() if d not in KH + ["mua_lech", "thang"]]
    for s in SEEDS:
        m = lgb.LGBMRanker(**CO_DINH, **tot, random_state=s)
        m.fit(Xa[:, khong_kh], ya, group=ga, eval_set=[(Xb[:, khong_kh], yb)], eval_group=[gb], eval_at=[5],
              callbacks=[lgb.early_stopping(50, verbose=False)])
        ghi("LightGBM khong khi hau", m.predict(Xc[:, khong_kh]), s)
    df = pd.DataFrame(rows)
    df.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    tt = df.groupby(["nhom", "cach"])[["Hit@1", "Hit@5", "MRR", "NDCG@10", "so_mau"]].mean().round(3)
    impm = pd.concat(imp, axis=1).mean(1)
    impm = (impm / impm.sum()).sort_values(ascending=False).round(3)
    bang = "\n\n".join(f"--- C / {nh_} ---\n" + tt.loc[nh_].sort_values("NDCG@10", ascending=False).to_string()
                       for nh_ in ["tat ca", "TripAdvisor", "anh", "lan dau (khong vung truoc)", "co vung truoc"]
                       if nh_ in tt.index.get_level_values(0))
    nk.ghi("Bước 4 – Train cuối (3 seed) và đánh giá MỘT LẦN trên C", dict(tham_so=tot, seeds=SEEDS),
           dict(so_cay=so_cay, mo_hinh=MODEL), bang=bang + "\n\n--- do quan trong (gain) ---\n" + impm.head(15).to_string())
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(
        ["# Gợi ý vùng đến (33 vùng) – LightGBM LambdaMART", "",
         f"Mẫu: train {len(ga)}, val {len(gb)}, test {len(gc)} lần chọn vùng của người thật. Tham số chọn trên val: {tot}.", "",
         "```", bang, "```", "", "Độ quan trọng đặc trưng:", "```", impm.head(15).to_string(), "```"]))
    nk.md_path = OUT
    open(OUT + "_nhat_ky.md", "w", encoding="utf-8").write("\n".join(nk.md))
    json.dump(nk.buoc, open(OUT + "_nhat_ky.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    print(bang)
    print(impm.head(12).to_string())


if __name__ == "__main__":
    main()

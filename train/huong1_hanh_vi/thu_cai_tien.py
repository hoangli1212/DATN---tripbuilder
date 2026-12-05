# -*- coding: utf-8 -*-
"""
THU CAI TIEN MO-DUN 1 (goi y diem tiep theo, toan quoc) - giu dung quy trinh cua train_hanh_vi_toan_quoc.py:
hoc tren A (thong ke out-of-fold), CHON tren B, bao cao C MOT LAN cho cau hinh da chon (kem cau hinh goc de so sanh).

Thu: (1) dac trung moi - Markov bac 2 (lui ve bac 1), chuyen tiep theo nhom loai, chuyen nguoc, lift dong xuat hien,
     khoang cach toi diem dau / tam cac diem da ghe, kc tuong doi, pho bien tach theo nguon;
     (2) mo hinh - luoi rong hon, objective rank_xendcg, trung binh nhieu seed;
     (3) "tran" tham khao - Markov dem tren chinh tap C (ro ri co chu dich, chi de biet du lieu cho phep toi dau).
Ra: results/thu_cai_tien_huong1.md (+ .csv)
CHAY (tu thu muc tripbuilder): python train/huong1_hanh_vi/thu_cai_tien.py
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as H  # noqa: E402

OUT = os.path.join(H.HERE, "results", "thu_cai_tien_huong1")
DT2 = ["m2_p", "m2_dem", "nhom_chuyen", "nguoc", "cung_max", "lift", "kc_dau", "kc_tb_da_ghe", "kc_tuong_doi",
       "pb_tour", "pb_anh"]


class ThongKe2(H.ThongKe):
    def __init__(self, chuyen, n, nhom):
        super().__init__(chuyen, n)
        self.T2 = {}                                          # (a, b) -> {c: so lan}
        ma_nhom = {g: i for i, g in enumerate(sorted(set(nhom)))}
        self.nh = np.array([ma_nhom[g] for g in nhom])
        G = len(ma_nhom)
        NT = np.zeros((G, G))
        dem = np.zeros(n)
        pb = {"tour": np.zeros(n), "anh": np.zeros(n)}
        for c in chuyen:
            d = c["diem"]
            for a, b, x in zip(d[:-2], d[1:-1], d[2:]):
                self.T2.setdefault((a, b), {}).setdefault(x, 0)
                self.T2[(a, b)][x] += 1
            for a, b in zip(d[:-1], d[1:]):
                NT[self.nh[a], self.nh[b]] += 1
            for x in set(d):
                dem[x] += 1
                pb["tour" if c["nguon"] == "tour" else "anh"][x] += 1
        self.NTp = (NT + 1) / (NT.sum(1, keepdims=True) + G)
        self.dem, self.so_chuyen = dem, max(len(chuyen), 1)
        self.pb_tour, self.pb_anh = np.log1p(pb["tour"]), np.log1p(pb["anh"])


def dac_trung2(tk, ung, tien, truoc, gio_cuoi, mua, nguon_that, S):
    F = H.dac_trung(tk, ung, tien, truoc, gio_cuoi, mua, nguon_that, S)
    cuoi = tien[-1]
    if len(tien) >= 2:
        dm = tk.T2.get((tien[-2], cuoi), {})
        tong = sum(dm.values())
        dem2 = np.array([dm.get(int(u), 0) for u in ung], float)
        m2 = (dem2 + 1.0 * tk.P[cuoi, ung]) / (tong + 1.0)          # lui ve Markov bac 1
    else:
        dem2, m2 = np.full(len(ung), np.nan), np.full(len(ung), np.nan)
    Cv = tk.C[np.ix_(tien, ung)]
    ky_vong = np.outer(tk.dem[tien], tk.dem[ung]) / tk.so_chuyen + 1e-9
    lift = np.log((Cv + 0.5) / (ky_vong + 0.5)).mean(0)
    kc_ung = S["KC"][cuoi, ung]
    F2 = np.c_[m2, np.log1p(dem2), tk.NTp[tk.nh[cuoi], tk.nh[ung]], tk.P[ung, cuoi],
               tk.Pc[np.ix_(tien, ung)].max(0), lift, S["KC"][tien[0], ung], S["KC"][np.ix_(tien, ung)].mean(0),
               kc_ung / (np.median(kc_ung) + 1e-6), tk.pb_tour[ung], tk.pb_anh[ung]]
    return np.c_[F, F2].astype(float)


def tao_mau2(chuyen, lich_su, tk, S):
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
            X.append(dac_trung2(tk, ung, tien, truoc, c["gio"][k - 1], c["mua"], int(c["nguon"] != "tour"), S))
            y.append((ung == dich).astype(int))
            g.append(len(ung))
            meta.append(dict(nguon=c["nguon"], vung=c["vung"], k=k))
    return np.vstack(X).astype(np.float32), np.concatenate(y), g, pd.DataFrame(meta)


def tao_mau_oof2(chuyen, lich_su, n, S, nhom, seed=42):
    nh = np.array(sorted({c["nguoi"] for c in chuyen}))
    np.random.default_rng(seed).shuffle(nh)
    phan = {u: i % 5 for i, u in enumerate(nh)}
    Xs, ys, gs = [], [], []
    for f in range(5):
        X, y, g, _ = tao_mau2([c for c in chuyen if phan[c["nguoi"]] == f], lich_su,
                              ThongKe2([c for c in chuyen if phan[c["nguoi"]] != f], n, nhom), S)
        Xs.append(X)
        ys.append(y)
        gs += g
    return np.vstack(Xs).astype(np.float32), np.concatenate(ys), gs


def bang_md(df):
    cot = list(df.columns)
    return "\n".join(["| " + " | ".join(map(str, cot)) + " |", "|" + "---|" * len(cot)] +
                     ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)])


def chuan_bi():
    dd, lg = H.nap()
    ds = H.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=H.noi_dung(dd),
             THE=dd[[f"the_p_{t}" for t in H.THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),  # noqa
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    nhom = dd.nhom.to_numpy()
    Xa, ya, ga = tao_mau_oof2(tap["A"], lich_su, n, S, nhom)
    tk = ThongKe2(tap["A"], n, nhom)
    Xb, yb, gb, mb = tao_mau2(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = tao_mau2(tap["C"], lich_su, tk, S)
    # tran tham khao: Markov dem tren CHINH C (ro ri co chu dich)
    tkC = H.ThongKe(tap["C"], n)
    tran = []
    for c in tap["C"]:
        d = c["diem"]
        for k in range(1, len(d)):
            ung = S["THEO_VUNG"].get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, d[:k])]
            if d[k] not in ung or len(ung) < 2:
                continue
            sc = tkC.T[d[k - 1], ung] + 1e-3 * tk.pho_bien[ung]
            tran.append((sc, (ung == d[k]).astype(int)))
    return dict(Xa=Xa, ya=ya, ga=ga, Xb=Xb, yb=yb, gb=gb, Xc=Xc, yc=yc, gc=gc, mc=mc, tran=tran)


def main():
    import lightgbm as lgb
    t0 = time.time()
    D = chuan_bi()
    print(f"chuan bi xong {time.time() - t0:.0f}s: A {len(D['ga'])}, B {len(D['gb'])}, C {len(D['gc'])} lan du doan", flush=True)
    COT_GOC = list(range(len(H.DT)))
    COT_MOI = list(range(len(H.DT) + len(DT2)))

    def train(cot, ts, seed, obj="lambdarank"):
        m = lgb.LGBMRanker(**{**H.CO_DINH, "objective": obj}, **ts, random_state=seed)
        m.fit(D["Xa"][:, cot], D["ya"], group=D["ga"], eval_set=[(D["Xb"][:, cot], D["yb"])], eval_group=[D["gb"]],
              eval_at=[10], callbacks=[lgb.early_stopping(H.DUNG_SOM, verbose=False)])
        return m

    def danh_gia(cot, ts, obj="lambdarank", tap="b", seeds=(0, 1, 2), tb_seed=False):
        X, y, g = D["X" + tap], D["y" + tap], D["g" + tap]
        ds = [train(cot, ts, s, obj).predict(X[:, cot]) for s in seeds]
        if tb_seed:
            return H.chi_so(np.mean([(d - d.mean()) / (d.std() + 1e-9) for d in ds], 0), y, g)
        return np.mean([H.chi_so(d, y, g) for d in ds], 0)

    GOC = dict(num_leaves=7, learning_rate=0.05, min_child_samples=50)
    kq = []

    def ghi(ten, cot, ts, obj="lambdarank", tb_seed=False):
        r = danh_gia(cot, ts, obj, "b", tb_seed=tb_seed)
        kq.append(dict(cau_hinh=ten, NDCG10_B=round(float(r[:, 4].mean()), 4), MRR_B=round(float(r[:, 3].mean()), 4),
                       Hit1_B=round(float(r[:, 0].mean()), 4), Hit10_B=round(float(r[:, 2].mean()), 4)))
        print(f"[{time.time() - t0:5.0f}s] {kq[-1]}", flush=True)
        return kq[-1]["NDCG10_B"]

    ghi("goc (22 dac trung)", COT_GOC, GOC)
    ghi("+ 11 dac trung moi", COT_MOI, GOC)
    # ablation tung nhom dac trung moi (tren B)
    nhom_moi = {"Markov bac 2": [0, 1], "chuyen tiep theo nhom": [2], "chuyen nguoc": [3], "cung_max + lift": [4, 5],
                "khoang cach mo rong": [6, 7, 8], "pho bien theo nguon": [9, 10]}
    for ten, idx in nhom_moi.items():
        ghi(f"+ 11 moi, bo [{ten}]", [c for c in COT_MOI if c - len(H.DT) not in idx or c < len(H.DT)], GOC)
    # luoi rong hon tren B (seed 0) voi dac trung moi
    luoi = dict(num_leaves=[7, 15, 31, 63], learning_rate=[0.03, 0.05, 0.1], min_child_samples=[20, 50, 100, 200])
    L = []
    for vals in itertools.product(*luoi.values()):
        ts = dict(zip(luoi, vals))
        r = danh_gia(COT_MOI, ts, seeds=(0,))
        L.append(dict(**ts, NDCG10_B=round(float(r[:, 4].mean()), 4)))
    L = pd.DataFrame(L).sort_values("NDCG10_B", ascending=False)
    L.to_csv(OUT + "_luoi.csv", index=False, encoding="utf-8-sig")
    TOT = {k: (int(L.iloc[0][k]) if k != "learning_rate" else float(L.iloc[0][k])) for k in luoi}
    print("luoi tot nhat:", TOT, flush=True)
    ghi(f"+ 11 moi, luoi rong {TOT}", COT_MOI, TOT)
    ghi("+ 11 moi, luoi rong, rank_xendcg", COT_MOI, TOT, "rank_xendcg")
    ghi("+ 11 moi, luoi rong, TB 3 seed", COT_MOI, TOT, tb_seed=True)
    B = pd.DataFrame(kq)
    chon = B.iloc[1:].sort_values("NDCG10_B", ascending=False).iloc[0]
    print("CHON tren B:", chon.cau_hinh, flush=True)

    # ---------------- bao cao C mot lan: goc va cau hinh chon
    def cau_hinh(ten):
        if ten.startswith("goc"):
            return COT_GOC, GOC, "lambdarank", False
        if "bo [" in ten:
            bo = ten.split("bo [")[1].rstrip("]")
            idx = nhom_moi[bo]
            return [c for c in COT_MOI if c < len(H.DT) or c - len(H.DT) not in idx], GOC, "lambdarank", False
        ts = TOT if "luoi rong" in ten else GOC
        return COT_MOI, ts, ("rank_xendcg" if "xendcg" in ten else "lambdarank"), ("TB 3 seed" in ten)

    rows = {}
    for ten in ("goc (22 dac trung)", chon.cau_hinh):
        cot, ts, obj, tb = cau_hinh(ten)
        X, y, g = D["Xc"], D["yc"], D["gc"]
        ds = [train(cot, ts, s, obj).predict(X[:, cot]) for s in (0, 1, 2)]
        if tb:
            rows[ten] = H.chi_so(np.mean([(d - d.mean()) / (d.std() + 1e-9) for d in ds], 0), y, g)
        else:
            rows[ten] = np.mean([H.chi_so(d, y, g) for d in ds], 0)
    a, b = rows["goc (22 dac trung)"], rows[chon.cau_hinh]
    rng = np.random.default_rng(0)
    bs = [(b[i, 4] - a[i, 4]).mean() for i in (rng.integers(0, len(a), len(a)) for _ in range(2000))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    tran = np.array([H.chi_so(sc, lb, [len(sc)])[0] for sc, lb in D["tran"]])
    md = ["# Thử cải tiến mô-đun 1 (gợi ý điểm tiếp theo)", "",
          "Quy trình: học trên A, **chọn trên B**, báo cáo **C một lần** cho cấu hình gốc và cấu hình được chọn (3 seed).", "",
          "## Trên tập B (dùng để chọn)", "", bang_md(B), "",
          f"Lưới rộng (seed 0, đặc trưng mới) – 5 cấu hình tốt nhất:", "", bang_md(L.head(5)), "",
          "## Trên tập C (báo cáo một lần)", "",
          "| Cấu hình | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 |", "|---|---|---|---|---|---|"]
    for ten, r in rows.items():
        md.append(f"| {ten} | " + " | ".join(f"{v:.3f}" for v in r.mean(0)) + " |")
    md += ["", f"Chênh NDCG@10 (chọn − gốc) trên C: **{(b[:, 4] - a[:, 4]).mean():+.4f}** "
               f"[KTC 95 % bootstrap ghép cặp: {lo:+.4f}; {hi:+.4f}]", "",
           "## Trần tham khảo", "",
           f"Markov đếm trên **chính tập C** (rò rỉ có chủ đích, không phải mô hình hợp lệ): NDCG@10 = "
           f"{tran[:, 4].mean():.3f}, Hit@1 = {tran[:, 0].mean():.3f}, Hit@10 = {tran[:, 2].mean():.3f}. "
           "Đây là mức mà ngay cả việc nhớ hết chuyển tiếp của tập kiểm tra cũng chỉ đạt được – phản ánh độ ngẫu nhiên "
           "vốn có của dữ liệu (cùng một điểm, các tour đi tiếp những nơi khác nhau)."]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    B.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    print("\n".join(md[-12:]))
    print(f"xong {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()

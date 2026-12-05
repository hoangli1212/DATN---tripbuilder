# -*- coding: utf-8 -*-
"""
DO TAC DUNG CUA DU LIEU TOUR THU THAP THEM (xu_ly/them_tour_moi.py) cho mo-dun 1, GIU NGUYEN tap B va C.
  - Goc: hoc tren A (nhu train_hanh_vi_toan_quoc.py, 33 dac trung).
  - Them: hoc tren A + hanh trinh moi (tap A) - thong ke hanh vi + mau out-of-fold tren A mo rong; B, C dung thong ke A mo rong.
  Ca hai: cau hinh da chon (hanh_vi_toan_quoc_luoi.csv) + luoi nho chon tren B; 3 seed; C bao cao mot lan + bootstrap.
Ra: results/thu_them_du_lieu.md
CHAY (tu thu muc tripbuilder): python train/huong1_hanh_vi/thu_them_du_lieu.py
"""
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402

OUT = os.path.join(T.HERE, "results", "thu_them_du_lieu")
TOT = {k: (float(v) if k == "learning_rate" else int(v)) for k, v in pd.read_csv(
    os.path.join(T.HERE, "results", "hanh_vi_toan_quoc_luoi.csv")).iloc[0][["num_leaves", "learning_rate",
                                                                            "min_child_samples"]].items()}


def chuan_bi(them):
    dd, lg = T.nap(them=them)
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
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n, S["NHOM"])
    Xb, yb, gb, _ = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
    return dict(Xa=Xa, ya=ya, ga=ga, Xb=Xb, yb=yb, gb=gb, Xc=Xc, yc=yc, gc=gc, mc=mc, so_A=len(tap["A"]))


def main():
    import lightgbm as lgb
    t0 = time.time()
    D = {"goc": chuan_bi(False), "them": chuan_bi(True)}
    for k in ("yb", "gb", "yc", "gc"):
        assert np.array_equal(np.asarray(D["goc"][k]), np.asarray(D["them"][k])), f"{k} khac -> B / C bi doi"
    print({k: (v["so_A"], len(v["ga"])) for k, v in D.items()}, f"{time.time() - t0:.0f}s", flush=True)

    def chay(d, ts, s):
        m = lgb.LGBMRanker(**T.CO_DINH, **ts, random_state=s)
        m.fit(d["Xa"], d["ya"], group=d["ga"], eval_set=[(d["Xb"], d["yb"])], eval_group=[d["gb"]], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        return m.predict(d["Xb"]), m.predict(d["Xc"])

    luoi = dict(num_leaves=[7, 15, 31], learning_rate=[0.05, 0.1], min_child_samples=[50, 100, 200])
    ket, chon = {}, {}
    for ten, d in D.items():
        L = []
        for vals in itertools.product(*luoi.values()):
            ts = dict(zip(luoi, vals))
            b, _ = chay(d, ts, 0)
            L.append((T.chi_so(b, d["yb"], d["gb"])[:, 4].mean(), ts))
        nb, ts = max(L, key=lambda x: x[0])
        chon[ten] = (ts, round(nb, 4))
        rs = [chay(d, ts, s) for s in (0, 1, 2)]
        ket[ten] = (np.mean([T.chi_so(b, d["yb"], d["gb"])[:, 4].mean() for b, _ in rs]),
                    np.mean([T.chi_so(c, d["yc"], d["gc"]) for _, c in rs], 0))
        print(f"[{time.time() - t0:5.0f}s] {ten}: chon {ts}, B {ket[ten][0]:.4f}, C {ket[ten][1][:, 4].mean():.4f}", flush=True)
    a, b = ket["goc"][1], ket["them"][1]
    rng = np.random.default_rng(0)
    bs = [(b[i, 4] - a[i, 4]).mean() for i in (rng.integers(0, len(a), len(a)) for _ in range(2000))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    mc = D["goc"]["mc"]
    md = ["# Tác dụng của dữ liệu tour thu thập thêm (mô-đun 1)", "",
          f"Tập A: {D['goc']['so_A']} → {D['them']['so_A']} hành trình ({len(D['goc']['ga'])} → {len(D['them']['ga'])} "
          "tình huống huấn luyện). B và C giữ nguyên. Cấu hình chọn trên B cho từng cách, 3 seed.", "",
          "| Cách | Cấu hình (chọn trên B) | NDCG@10 B | Hit@1 | Hit@5 | Hit@10 | MRR | NDCG@10 C |", "|---|---|---|---|---|---|---|---|"]
    for ten, nhan in (("goc", "Học trên A (hiện tại)"), ("them", "Học trên A + tour thu thập thêm")):
        md.append(f"| {nhan} | {chon[ten][0]} | {ket[ten][0]:.4f} | " + " | ".join(f"{v:.3f}" for v in ket[ten][1].mean(0)) + " |")
    md += ["", f"Chênh NDCG@10 trên C: **{(b[:, 4] - a[:, 4]).mean():+.4f}** [KTC 95 % bootstrap ghép cặp: {lo:+.4f}; {hi:+.4f}]", ""]
    for x in ("tour", "yfcc", "commons"):
        msk = (mc.nguon == x).to_numpy()
        md.append(f"- Nguồn {x} ({msk.sum()} lần): {a[msk, 4].mean():.3f} → {b[msk, 4].mean():.3f}")
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()

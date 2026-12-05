# -*- coding: utf-8 -*-
"""
CAI THIEN MO-DUN 1 CHO DU KHACH TU TUC (01/12/2026) - nhom ung dung thuc su phuc vu: app goi mo hinh voi nguon_that = 1
(du khach tu di), nhung 72 % hanh trinh la tour nen mo hinh yeu nhat dung o nhom nay (NDCG@10 C: tour 0,70, YFCC 0,45).
Khong co nguon du lieu moi lon (Flickr API chi cho tai khoan Pro; Semantic Trails 2018 khong co toa do) -> thu:
  - TRONG SO: tinh huong tu tuc (nguon_that = 1) trong A nhan trong so w (w = 1 la goc);
  - THEM DU LIEU: 90 hanh trinh anh Wikimedia Commons chup 2004-2014 (xu_ly/them_commons_truoc_2015.py) vao A;
  - ket hop.
Cau hinh LightGBM giu nhu mo hinh hien tai (hanh_vi_toan_quoc_luoi.csv). QUY TAC CHON DAT TRUOC (truoc khi xem C): tren B,
chon phuong an co NDCG@10 nhom tu tuc (YFCC + Commons) cao nhat, voi dieu kien NDCG@10 chung tren B khong giam qua 0,002
so voi goc. C bao cao MOT lan cho phuong an da chon (+ moi phuong an de tham khao), 3 seed, bootstrap ghep cap 2.000 lan.
Ra: results/thu_tu_tuc.md
CHAY (tu thu muc tripbuilder): .venv\\Scripts\\python.exe train\\huong1_hanh_vi\\thu_tu_tuc.py
"""
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402

OUT = os.path.join(T.HERE, "results", "thu_tu_tuc")
TOT = {k: (float(v) if k == "learning_rate" else int(v)) for k, v in pd.read_csv(
    os.path.join(T.HERE, "results", "hanh_vi_toan_quoc_luoi.csv")).iloc[0][["num_leaves", "learning_rate",
                                                                            "min_child_samples"]].items()}
I_NGUON = T.DT.index("nguon_that")
CAC_W = (1, 2, 3, 5)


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
    Xb, yb, gb, mb = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
    tu_tuc_a = np.repeat(Xa[np.cumsum([0] + list(ga[:-1])), I_NGUON] == 1, ga)      # dong thuoc tinh huong tu tuc
    return dict(Xa=Xa, ya=ya, ga=ga, tu_tuc_a=tu_tuc_a, Xb=Xb, yb=yb, gb=gb, mb=mb, Xc=Xc, yc=yc, gc=gc, mc=mc,
                so_A=len(tap["A"]), so_tu_tuc_A=sum(c["nguon"] != "tour" for c in tap["A"]))


def bootstrap(a, b, rng, n=2000):
    d = b - a
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return d.mean(), *np.percentile(bs, [2.5, 97.5])


def main():
    import lightgbm as lgb
    t0 = time.time()
    D = {"goc": chuan_bi(False), "commons": chuan_bi("them_commons")}
    for k in ("yb", "gb", "yc", "gc"):
        assert np.array_equal(np.asarray(D["goc"][k]), np.asarray(D["commons"][k])), f"{k} khac -> B / C bi doi"
    print({k: (v["so_A"], v["so_tu_tuc_A"], len(v["ga"])) for k, v in D.items()}, f"{time.time() - t0:.0f}s", flush=True)
    mb, mc = D["goc"]["mb"], D["goc"]["mc"]
    tt_b = mb.nguon.isin(["yfcc", "commons"]).to_numpy()
    tt_c = mc.nguon.isin(["yfcc", "commons"]).to_numpy()

    def chay(d, w, s):
        trong_so = np.where(d["tu_tuc_a"], float(w), 1.0)
        m = lgb.LGBMRanker(**T.CO_DINH, **TOT, random_state=s)
        m.fit(d["Xa"], d["ya"], group=d["ga"], sample_weight=trong_so, eval_set=[(d["Xb"], d["yb"])],
              eval_group=[d["gb"]], eval_at=[10], callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        return T.chi_so(m.predict(d["Xb"]), d["yb"], d["gb"]), T.chi_so(m.predict(d["Xc"]), d["yc"], d["gc"])

    ket = {}
    for du_lieu in ("goc", "commons"):
        for w in CAC_W:
            rs = [chay(D[du_lieu], w, s) for s in (0, 1, 2)]
            B = np.mean([b for b, _ in rs], 0)
            C = np.mean([c for _, c in rs], 0)
            ket[(du_lieu, w)] = (B, C)
            print(f"[{time.time() - t0:5.0f}s] {du_lieu} w={w}: B chung {B[:, 4].mean():.4f} tu tuc {B[tt_b, 4].mean():.4f}"
                  f" | C chung {C[:, 4].mean():.4f} tu tuc {C[tt_c, 4].mean():.4f}", flush=True)
    goc_B = ket[("goc", 1)][0][:, 4].mean()
    hop = {k: v for k, v in ket.items() if v[0][:, 4].mean() >= goc_B - 0.002}
    chon = max(hop, key=lambda k: hop[k][0][tt_b, 4].mean())
    rng = np.random.default_rng(0)
    A0 = ket[("goc", 1)][1]
    ten = lambda k: f"{'A + Commons 2004–2014' if k[0] == 'commons' else 'A'}, trọng số tự túc w = {k[1]}"  # noqa: E731
    md = ["# Cải thiện mô-đun 1 cho du khách tự túc", "",
          f"Tập A: {D['goc']['so_A']} hành trình ({D['goc']['so_tu_tuc_A']} tự túc); thêm Commons 2004–2014: "
          f"{D['commons']['so_A']} ({D['commons']['so_tu_tuc_A']} tự túc). B, C giữ nguyên. Cấu hình LightGBM {TOT}, 3 seed.",
          "", "Quy tắc chọn đặt trước: trên B, NDCG@10 nhóm tự túc cao nhất với điều kiện NDCG@10 chung trên B không giảm "
          "quá 0,002 so với gốc.", "",
          "| Phương án | B chung | B tự túc | C chung | C tour | C YFCC | C Commons | C tự túc |",
          "|---|---|---|---|---|---|---|---|"]
    for k, (B, C) in ket.items():
        dong = [B[:, 4].mean(), B[tt_b, 4].mean(), C[:, 4].mean()] + \
               [C[(mc.nguon == x).to_numpy(), 4].mean() for x in ("tour", "yfcc", "commons")] + [C[tt_c, 4].mean()]
        md.append(f"| {ten(k)}{' **(chọn)**' if k == chon else ''} | " + " | ".join(f"{v:.4f}" for v in dong) + " |")
    md += ["", f"Phương án chọn trên B: **{ten(chon)}**. So với gốc trên C (khoảng tin cậy 95 % bootstrap ghép cặp):", ""]
    for nhan, msk in (("chung", np.ones(len(mc), bool)), ("tự túc (YFCC + Commons)", tt_c),
                      ("tour", (mc.nguon == "tour").to_numpy())):
        for k in sorted({chon} | {("goc", w) for w in CAC_W[1:]} | {("commons", 1)}):
            m_, lo, hi = bootstrap(A0[msk, 4], ket[k][1][msk, 4], rng)
            md.append(f"- {nhan} – {ten(k)}: {m_:+.4f} [{lo:+.4f}; {hi:+.4f}]{' *' if lo > 0 or hi < 0 else ''}")
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()

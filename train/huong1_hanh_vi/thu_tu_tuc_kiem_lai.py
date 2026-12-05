# -*- coding: utf-8 -*-
"""
KIEM LAI phuong an da chon o thu_tu_tuc.py (A + Commons 2004-2014, trong so tu tuc w = 3) - 01/12/2026:
  - 5 seed thay vi 3 (seed 0..4), ca goc va phuong an chon;
  - bootstrap ghep cap tren CA B lan C, cho nhom tu tuc va chung (B dung de chon nen chi la tham khao: neu B khong
    tang ma C tang, muc tang tren C can doc than trong).
Ra: results/thu_tu_tuc_kiem_lai.md
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402
from thu_tu_tuc import TOT, bootstrap, chuan_bi  # noqa: E402

OUT = os.path.join(T.HERE, "results", "thu_tu_tuc_kiem_lai")


def main():
    import lightgbm as lgb
    D = {"goc": chuan_bi(False), "commons": chuan_bi("them_commons")}
    mb, mc = D["goc"]["mb"], D["goc"]["mc"]
    tt = {"B": mb.nguon.isin(["yfcc", "commons"]).to_numpy(), "C": mc.nguon.isin(["yfcc", "commons"]).to_numpy()}

    def chay(d, w, s):
        m = lgb.LGBMRanker(**T.CO_DINH, **TOT, random_state=s)
        m.fit(d["Xa"], d["ya"], group=d["ga"], sample_weight=np.where(d["tu_tuc_a"], float(w), 1.0),
              eval_set=[(d["Xb"], d["yb"])], eval_group=[d["gb"]], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        return T.chi_so(m.predict(d["Xb"]), d["yb"], d["gb"]), T.chi_so(m.predict(d["Xc"]), d["yc"], d["gc"])

    ket = {}
    for k, (du, w) in {"goc": ("goc", 1), "chon": ("commons", 3)}.items():
        rs = [chay(D[du], w, s) for s in range(5)]
        ket[k] = dict(B=np.mean([b for b, _ in rs], 0), C=np.mean([c for _, c in rs], 0),
                      seed_tt_C=[c[tt["C"], 4].mean() for _, c in rs], seed_tt_B=[b[tt["B"], 4].mean() for b, _ in rs])
    rng = np.random.default_rng(1)
    md = ["# Kiểm lại phương án cho du khách tự túc (5 seed)", "",
          "Phương án: A + Commons 2004–2014, trọng số tình huống tự túc w = 3 (chọn trên B ở `thu_tu_tuc.md`).", "",
          "| Tập | Nhóm | Gốc | Phương án | Chênh [KTC 95 % bootstrap] |", "|---|---|---|---|---|"]
    for tap in ("B", "C"):
        for nhan, msk in (("tự túc", tt[tap]), ("chung", np.ones(len(tt[tap]), bool)), ("tour", ~tt[tap])):
            a, b = ket["goc"][tap][msk, 4], ket["chon"][tap][msk, 4]
            m_, lo, hi = bootstrap(a, b, rng)
            md.append(f"| {tap} | {nhan} ({msk.sum()} lần) | {a.mean():.4f} | {b.mean():.4f} | {m_:+.4f} [{lo:+.4f}; {hi:+.4f}]"
                      f"{' *' if lo > 0 or hi < 0 else ''} |")
    md += ["", "NDCG@10 nhóm tự túc theo từng seed:",
           f"- C gốc: {', '.join(f'{x:.3f}' for x in ket['goc']['seed_tt_C'])}",
           f"- C phương án: {', '.join(f'{x:.3f}' for x in ket['chon']['seed_tt_C'])}",
           f"- B gốc: {', '.join(f'{x:.3f}' for x in ket['goc']['seed_tt_B'])}",
           f"- B phương án: {', '.join(f'{x:.3f}' for x in ket['chon']['seed_tt_B'])}"]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()

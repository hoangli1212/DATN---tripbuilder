# -*- coding: utf-8 -*-
"""
CHON SIEU THAM SO LightGBM LambdaMART cua mo hinh hanh vi (truoc dat tay: num_leaves 15, learning_rate 0,03,
min_child_samples 20). Chia train / val / test THEO NGUOI nhu train_hanh_vi_ba_vung.chay; luoi chi do tren VAL
(3 seed), chon theo NDCG@10 trung binh; sau do do TEST mot lan cho cau hinh cu va cau hinh chon (5 seed).
CHAY (tu thu muc tripbuilder):  ..\\massive_steps\\.venv\\Scripts\\python.exe train\\huong1_hanh_vi\\toi_uu_lgbm.py
"""
import itertools
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_ba_vung as T                                       # noqa: E402

LUOI = dict(num_leaves=[7, 15, 31], learning_rate=[0.03, 0.1], min_child_samples=[10, 20, 50])
CU = dict(learning_rate=0.03, num_leaves=15, min_child_samples=20)
R = os.path.join(T.HERE, "results")


def chuan_bi():
    dd, lg, COS, ta = T.nap(T.B)
    T.NGOAI.update(T.thong_ke_ngoai(ta, len(dd)))
    ds = T.hanh_trinh(lg)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    return dd, ds, COS, KC, dd.nhom.to_numpy(), dd.vung.to_numpy()


def do(tham, seeds, tren, du_lieu):
    T.LGB.clear()
    T.LGB.update(tham)
    T.DO_TREN, T.CHI_DAY_DU = tren, True
    rows = []
    for s in seeds:
        r, _, co = T.chay(s, *du_lieu, luu=False)
        rows += [dict(x, so_cay=co["so_cay"]) for x in r if x["nhom"] == "tat ca" and x["cach"].startswith("LightGBM")]
    d = pd.DataFrame(rows)
    return d[T.TEN_CS].mean(), d[T.TEN_CS].std(), d.so_cay.median()


def main():
    du_lieu = chuan_bi()
    kq = []
    for nl, lr, mc in itertools.product(*LUOI.values()):
        tham = dict(num_leaves=nl, learning_rate=lr, min_child_samples=mc)
        m, sd, sc = do(tham, range(3), "val", du_lieu)
        kq.append(dict(**tham, **{f"val_{k}": v for k, v in m.items()}, so_cay=sc))
        print(tham, round(m["NDCG@10"], 4), flush=True)
    kq = pd.DataFrame(kq).sort_values("val_NDCG@10", ascending=False)
    tot = kq.iloc[0][list(LUOI)].to_dict()
    tot = dict(num_leaves=int(tot["num_leaves"]), learning_rate=float(tot["learning_rate"]),
               min_child_samples=int(tot["min_child_samples"]))
    test = {}
    for ten, th in (("cũ (đặt tay)", CU), ("chọn trên val", tot)):
        m, sd, _ = do(th, range(5), "test", du_lieu)
        test[ten] = (m, sd)
    md = ["# Chọn siêu tham số LightGBM của mô hình hành vi (`train/huong1_hanh_vi/toi_uu_lgbm.py`)", "",
          "Chia train / val / test theo người (như `train_hanh_vi_ba_vung.py`). Lưới 3 × 2 × 3 đo trên **val** (3 seed), "
          "chọn theo NDCG@10; sau đó đo **test** một lần (5 seed).", "",
          "| num_leaves | learning_rate | min_child_samples | val Hit@10 | val MRR | val NDCG@10 | số cây (trung vị) |",
          "|---|---|---|---|---|---|---|"]
    for r in kq.itertuples(index=False):
        md.append(f"| {r.num_leaves} | {r.learning_rate} | {r.min_child_samples} | {getattr(r, '_4'):.4f} | "
                  f"{getattr(r, '_6'):.4f} | {getattr(r, '_7'):.4f} | {r.so_cay:.0f} |")
    md += ["", f"**Chọn:** `{tot}` (cũ: `{CU}`)", "", "| Test (5 seed) | " + " | ".join(T.TEN_CS) + " |",
           "|---|" + "---|" * len(T.TEN_CS)]
    for ten, (m, sd) in test.items():
        md.append(f"| {ten} | " + " | ".join(f"{m[k]:.3f} ± {sd[k]:.3f}" for k in T.TEN_CS) + " |")
    open(os.path.join(R, "toi_uu_lgbm.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

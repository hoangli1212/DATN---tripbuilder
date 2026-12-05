# -*- coding: utf-8 -*-
"""
HUAN LUYEN CHUNG cho Viet Nam (moi thanh pho VN it du lieu: 65-475 hanh trinh):

  rieng     : mo hinh rieng tung thanh pho (nhu vn_train.py)
  chung_vn  : 1 mo hinh hoc tu du lieu out-of-fold cua TAT CA thanh pho VN gop lai
              (dac trung khong phu thuoc thanh pho: khoang cach, xac suat chuyen tiep, pho bien chuan hoa, gio...)

Early stopping CHI tren validation cua Viet Nam. Danh gia tren test cua tung thanh pho VN (cung cach chia v2,
seed 0-4). Chon bien the theo validation.

CHAY (tu thu muc tripbuilder):
    python train/huong1_hanh_vi/vn_chung.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import os
import time
import warnings
import numpy as np
import pandas as pd

from ms_train_ranker import make_samples, fit_ranker_model
from tb_chuoi import danh_gia
from tb_du_lieu import doc_thanh_pho
from tb_train import lam_sach, HERE
from tb_v2 import chia_tap_goc, du_lieu_huan_luyen
from tb_v5 import TenDacTrung
from vn_train import doc_vn

warnings.filterwarnings("ignore")
VN = ["ha_noi", "tp_hcm", "hoi_an", "hue"]
Y = []                       # (da bo du lieu Y - du an chi tap trung Viet Nam)
COLS = ["Hit@1", "Hit@5", "Hit@10", "MRR", "NDCG@10"]


def nap(df, seed):
    goc, con = chia_tap_goc(df, seed)
    d = du_lieu_huan_luyen(goc, con, seed, chuoi=True)
    out = dict(X=d["X"].astype(np.float32), y=d["y"].astype(np.int8), g=list(d["g"]), Xv=d["Xv"].astype(np.float32),
               yv=d["yv"].astype(np.int8), gv=list(d["gv"]), st=d["st"], cat=d["cat"],
               val=make_samples(con["validation"], d["cat"]), test=make_samples(con["test"], d["cat"]))
    del d
    return out


def gop(D, train_tp, val_tp):
    return dict(X=np.vstack([D[c]["X"] for c in train_tp]), y=np.concatenate([D[c]["y"] for c in train_tp]),
                g=sum((D[c]["g"] for c in train_tp), []), Xv=np.vstack([D[c]["Xv"] for c in val_tp]),
                yv=np.concatenate([D[c]["yv"] for c in val_tp]), gv=sum((D[c]["gv"] for c in val_tp), []),
                st=TenDacTrung(list(D[val_tp[0]]["st"].features)))


def main():
    global VN
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="*", type=int, default=[0, 1, 2, 3, 4])
    ap.add_argument("--vn", nargs="*", default=VN, help="cac thanh pho Viet Nam (thu muc trong data_vn)")
    ap.add_argument("--khong_y", action="store_true", help="bo bien the chung_vn+y (tiet kiem thoi gian)")
    ap.add_argument("--out", default=os.path.join(HERE, "results", "vn_chung.csv"))
    args = ap.parse_args()
    VN = args.vn
    df_vn = {c: doc_vn(c)[0] for c in VN}
    df_y = {} if args.khong_y else {c: lam_sach(doc_thanh_pho(c)[0]) for c in Y}
    rows = []
    for seed in args.seeds:
        t0 = time.time()
        D = {c: nap(df_vn[c], seed) for c in VN}
        D.update({c: nap(df_y[c], seed) for c in df_y})
        print(f"seed {seed}: dac trung xong ({time.time() - t0:.0f}s)", flush=True)
        mo_hinh = {"chung_vn": fit_ranker_model(gop(D, VN, VN), seed)}
        if df_y:
            mo_hinh["chung_vn+y"] = fit_ranker_model(gop(D, VN + list(df_y), VN), seed)
        for c in VN:
            ms = {"rieng": fit_ranker_model(D[c], seed) if len(D[c]["gv"]) >= 1 else None, **mo_hinh}
            for ten, m in ms.items():
                if m is None:
                    continue
                rv = danh_gia(m, D[c]["st"], D[c]["cat"], D[c]["val"])
                rt = danh_gia(m, D[c]["st"], D[c]["cat"], D[c]["test"])
                rows.append(dict(thanh_pho=c, seed=seed, bien_the=ten, so_cay=m.best_iteration_ or m.n_estimators,
                                 **{f"val_{k}": rv[k] for k in COLS}, **{f"test_{k}": rt[k] for k in COLS},
                                 n_test=rt["n_eval"]))
                print(f"  {c:<7} {ten:<10} val Hit@10 {rv['Hit@10']:.3f} | test Hit@10 {rt['Hit@10']:.3f}, Hit@1 "
                      f"{rt['Hit@1']:.3f}, MRR {rt['MRR']:.3f} (n {rt['n_eval']})", flush=True)
        pd.DataFrame(rows).to_csv(args.out, index=False, encoding="utf-8-sig")
        del D
    out = pd.DataFrame(rows)
    cols = ["val_Hit@10", "test_Hit@1", "test_Hit@5", "test_Hit@10", "test_MRR"]
    print("\nTrung binh 5 cach chia:")
    print(out.groupby(["thanh_pho", "bien_the"], sort=False)[cols].mean().round(3).to_string())
    print(f"\nDa luu {args.out}")


if __name__ == "__main__":
    main()

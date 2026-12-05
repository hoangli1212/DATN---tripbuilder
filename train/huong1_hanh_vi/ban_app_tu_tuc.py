# -*- coding: utf-8 -*-
"""
BAN CHO UNG DUNG THEO PHUONG AN TU TUC (01/12/2026) - thay buoc 7 cua train_hanh_vi_toan_quoc.py cho mo hinh app
(models/lgbm_hanh_vi_toan_quoc_app.txt, bo lap lich dung). Phuong an chon tren B o thu_tu_tuc.py, kiem lai 5 seed o
thu_tu_tuc_kiem_lai.py (C tu tuc +0,0155 [+0,0043; +0,0266]*, C chung -0,0034*, C tour -0,0068*):
  - du lieu: them 90 hanh trinh anh Wikimedia Commons chup 2004-2014 (du_lieu_train/toan_quoc/them_commons/);
  - tinh huong du khach tu tuc (nguon_that = 1) nhan trong so 3 khi hoc (app goi mo hinh voi nguon_that = 1).
Lam nhu buoc 7: so cay = trung vi so cay dung som (hoc tren A + Commons, dung som tren B, 5 seed), roi train lai tren
TOAN BO hanh trinh >= 2 diem (A + B + C + Commons), thong ke out-of-fold 5 phan theo nhom.
KHONG doi: mo hinh bao cao (models/lgbm_hanh_vi_toan_quoc.txt), mo hinh lai cho nut "Doi" (lai_app + sasrec_app).
Ban cu sao luu o models/ban_truoc_tu_tuc/.
Sau khi chay: python train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py  (tao lai bang thong ke app, doc du_lieu_them)
CHAY (tu thu muc tripbuilder): .venv\\Scripts\\python.exe train\\huong1_hanh_vi\\ban_app_tu_tuc.py
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402
from thu_tu_tuc import I_NGUON, TOT, chuan_bi  # noqa: E402

THEM = "them_commons"
W = 3.0
SEEDS = (0, 1, 2, 3, 4)


def main():
    import lightgbm as lgb
    t0 = time.time()
    # ---- 1. so cay: hoc tren A + Commons (trong so w), dung som tren B
    d = chuan_bi(THEM)
    so_cay = []
    for s in SEEDS:
        m = lgb.LGBMRanker(**T.CO_DINH, **TOT, random_state=s)
        m.fit(d["Xa"], d["ya"], group=d["ga"], sample_weight=np.where(d["tu_tuc_a"], W, 1.0),
              eval_set=[(d["Xb"], d["yb"])], eval_group=[d["gb"]], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        so_cay.append(int(m.best_iteration_))
        print(f"seed {s}: dung som {so_cay[-1]} cay ({time.time() - t0:.0f}s)", flush=True)
    n_cay = int(np.median(so_cay))
    # ---- 2. train lai tren toan bo (nhu buoc 7)
    dd, lg = T.nap(them=THEM)
    ds = T.hanh_trinh(lg)
    n = len(dd)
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
    ds_all = [c for c in ds if len(c["diem"]) >= 2]
    X7, y7, g7, _ = T.tao_mau_oof(ds_all, lich_su, n, S)
    tu_tuc = np.repeat(X7[np.cumsum([0] + list(g7[:-1])), I_NGUON] == 1, g7)
    t = time.time()
    mapp = lgb.LGBMRanker(**{**T.CO_DINH, "n_estimators": n_cay}, **TOT, random_state=0)
    mapp.fit(X7, y7, group=g7, sample_weight=np.where(tu_tuc, W, 1.0))
    f_app = T.MODEL.replace(".txt", "_app.txt")
    mapp.booster_.save_model(f_app)
    # ---- 3. cau hinh (giu cac khoa cu, them khoa moi)
    f_ch = T.MODEL.replace(".txt", "_cau_hinh.json")
    cu = json.load(open(f_ch, encoding="utf-8"))
    TEP = ["dia_diem_day_du.csv", "luot_ghe.csv", "hanh_trinh.csv", "luot_ghe_gio_tour.csv", "tai_lieu_dia_diem.jsonl",
           "wikipedia_dia_diem.jsonl"]
    md5 = {f: T.md5(os.path.join(T.TQ_TRAIN if os.path.exists(os.path.join(T.TQ_TRAIN, f)) else T.TQ, f)) for f in TEP}
    md5.update({f"{THEM}/{f}": T.md5(os.path.join(T.TQ_TRAIN, THEM, f)) for f in ("hanh_trinh_them.csv", "luot_ghe_them.csv")})
    so_tt = int(sum(c["nguon"] != "tour" for c in ds_all))
    json.dump(dict(tham_so={**T.CO_DINH, **TOT, "n_estimators": n_cay}, dac_trung=T.DT, the=T.THE,
                   ngay=time.strftime("%Y-%m-%d"), du_lieu_md5=md5, so_lan_du_doan_train=len(g7),
                   du_lieu_them=THEM, trong_so_tu_tuc=W, so_cay_dung_som=so_cay,
                   so_hanh_trinh_train=len(ds_all), so_hanh_trinh_tu_tuc=so_tt,
                   so_lan_du_doan_tu_tuc=int(sum(X7[np.cumsum([0] + list(g7[:-1])), I_NGUON] == 1)),
                   danh_gia_C=dict(NDCG10_tu_tuc=0.4577, NDCG10_tu_tuc_goc=0.4422,
                                   ghi_chu="mo hinh hoc tren A + Commons, w = 3, TB 5 seed (results/thu_tu_tuc_kiem_lai.md); "
                                           "chung -0,0034*, tour -0,0068* so voi goc"),
                   truoc_do=dict(n_estimators=cu["tham_so"].get("n_estimators"), ngay=cu.get("ngay"),
                                 so_lan_du_doan_train=cu.get("so_lan_du_doan_train"), sao_luu="models/ban_truoc_tu_tuc/")),
              open(f_ch, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"ban app: {n_cay} cay (dung som {so_cay}), {len(ds_all)} hanh trinh ({so_tt} tu tuc), {len(g7)} lan du doan, "
          f"{time.time() - t:.0f}s train -> {f_app}")
    print(f"XONG ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

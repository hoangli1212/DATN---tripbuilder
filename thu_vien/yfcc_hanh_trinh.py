# -*- coding: utf-8 -*-
"""
Dung HANH TRINH tu anh YFCC100M (ket qua yfcc_quet.py) theo cung dinh dang TripBuilder, roi LOAI TRUNG voi
TripBuilder (hai nguon deu lay tu Flickr -> cung 1 chuyen di co the xuat hien o ca hai -> ro ri tap test).

Cac buoc (moi thanh pho):
  1. Anh hop le: nam 2004-2014 (giong tb_train.lam_sach), do chinh xac vi tri accuracy >= 13 (cap thanh pho
     tro len theo thang Flickr 1-16).
  2. Gan anh vao DIA DANH TripBuilder gan nhat trong ban kinh 100 m (anh xa hon -> bo qua).
  3. Theo tung nguoi: sap theo gio chup, tach chuyen khi 2 anh lien tiep cach nhau > 8 gio; anh lien tiep o
     cung dia danh gop thanh 1 luot ghe (so anh, gio anh dau, gio anh cuoi). Giu chuyen >= 2 luot ghe.
  4. Quy uoc gio: TripBuilder luu unix = gio chup (datetaken, khong mui gio) + 3 gio (kiem tra khop truc tiep
     voi anh trung) -> dung dung quy uoc nay de 2 nguon dong nhat.
  5. LOAI TRUNG: bo moi chuyen YFCC co 1 anh roi vao [gio dau - 60s, gio cuoi + 60s] cua 1 luot ghe
     TripBuilder tai cung dia danh hoac dia danh cach <= 200 m (bat ke TripBuilder train/val/test).

Ket qua: data_yfcc/<tp>/<tp>-trajectories.txt (cung dinh dang TripBuilder, user = "y<so>").

CHAY:
    python yfcc_hanh_trinh.py
"""

import glob
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
ANH = os.path.join(HERE, "..", "yfcc")
RA = os.path.join(HERE, "data_yfcc")
BAN_KINH_M, TACH_GIO, LECH_GIO, LAN_CAN_M = 100, 8, 3, 200


def km_ma_tran(la1, lo1, la2, lo2):
    a, b, c, d = map(np.radians, (la1, lo1, la2, lo2))
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((c[None] - a[:, None]) / 2) ** 2
                                        + np.cos(a[:, None]) * np.cos(c[None]) * np.sin((d[None] - b[:, None]) / 2) ** 2))


def doc_tripbuilder(city):
    """Cac luot ghe goc cua TripBuilder: (clus, t_dau, t_cuoi) - dung de loai trung."""
    rows = []
    with open(os.path.join(HERE, "data", city, f"{city}-trajectories.txt"), encoding="utf-8", errors="ignore") as f:
        for line in f:
            for pt in line.rstrip("\n").split("\t")[1:]:
                v = pt.strip().split(";")
                if len(v) == 4:
                    rows.append((int(v[0]), int(v[2]), int(v[3])))
    return pd.DataFrame(rows, columns=["clus", "t_dau", "t_cuoi"])


def main():
    os.makedirs(RA, exist_ok=True)
    anh = pd.concat([pd.read_csv(f, dtype={"uid": str}) for f in sorted(glob.glob(os.path.join(ANH, "anh_[0-9]*.csv")))],
                    ignore_index=True).drop_duplicates("photoid")
    anh["t"] = pd.to_datetime(anh["datetaken"].str[:19], errors="coerce")
    print(f"Tong anh trong 3 khung: {len(anh)}")
    for city in ["rome", "florence", "pisa"]:
        a = anh[(anh["thanh_pho"] == city) & anh["t"].notna()].copy()
        n0 = len(a)
        a = a[(a["t"].dt.year >= 2004) & (a["t"].dt.year <= 2014) & (a["accuracy"].fillna(0) >= 13)]
        cl = pd.read_csv(os.path.join(HERE, "data", city, f"{city}-pois-clusters.txt"))
        D = km_ma_tran(a["lat"].to_numpy(), a["lon"].to_numpy(), cl["latitude"].to_numpy(), cl["longitude"].to_numpy())
        j = D.argmin(1)
        a["clus"] = cl["clus"].to_numpy()[j]
        a = a[D[np.arange(len(a)), j] * 1000 <= BAN_KINH_M].copy()
        a["unix"] = (a["t"] - pd.Timestamp("1970-01-01")) // pd.Timedelta("1s") + LECH_GIO * 3600
        a = a.sort_values(["uid", "unix", "photoid"])
        # tach chuyen + gop luot ghe
        moi_chuyen = (a["uid"] != a["uid"].shift()) | (a["unix"] - a["unix"].shift() > TACH_GIO * 3600)
        a["chuyen"] = moi_chuyen.cumsum()
        moi_luot = moi_chuyen | (a["clus"] != a["clus"].shift())
        a["luot"] = moi_luot.cumsum()
        luot = a.groupby("luot").agg(chuyen=("chuyen", "first"), uid=("uid", "first"), clus=("clus", "first"),
                                     so_anh=("photoid", "size"), t_dau=("unix", "min"), t_cuoi=("unix", "max"))
        dai = luot.groupby("chuyen").size()
        luot = luot[luot["chuyen"].isin(dai[dai >= 2].index)]
        # loai trung voi TripBuilder
        tb = doc_tripbuilder(city)
        Dc = km_ma_tran(cl["latitude"].to_numpy(), cl["longitude"].to_numpy(), cl["latitude"].to_numpy(),
                        cl["longitude"].to_numpy()) * 1000 <= LAN_CAN_M
        lan_can = {c: set(cl["clus"].to_numpy()[Dc[i]]) for i, c in enumerate(cl["clus"].to_numpy())}
        khoang = {c: (g["t_dau"].to_numpy() - 60, g["t_cuoi"].to_numpy() + 60)
                  for c, g in tb.sort_values("t_dau").groupby("clus")}
        anh_trong = a[a["chuyen"].isin(luot["chuyen"].unique())]
        trung = set()
        for c, g in anh_trong.groupby("clus"):
            t = g["unix"].to_numpy()
            hit = np.zeros(len(t), bool)
            for c2 in lan_can.get(c, {c}):
                if c2 not in khoang:
                    continue
                lo, hi = khoang[c2]
                k = np.searchsorted(lo, t, side="right") - 1          # khoang co dau <= t gan nhat
                ok = k >= 0
                hit[ok] |= t[ok] <= np.maximum.accumulate(hi)[k[ok]]
            trung.update(g["chuyen"].to_numpy()[hit])
        sach = luot[~luot["chuyen"].isin(trung)]
        users = {u: f"y{i}" for i, u in enumerate(sorted(sach["uid"].unique()))}
        os.makedirs(os.path.join(RA, city), exist_ok=True)
        with open(os.path.join(RA, city, f"{city}-trajectories.txt"), "w", encoding="utf-8") as f:
            for ch, g in sach.groupby("chuyen", sort=False):
                f.write(users[g["uid"].iloc[0]] + "\t" + "\t".join(
                    f"{r.clus};{r.so_anh};{r.t_dau};{r.t_cuoi}" for r in g.itertuples()) + "\n")
        n_tb = sum(1 for _ in open(os.path.join(HERE, "data", city, f"{city}-trajectories.txt"), encoding="utf-8",
                                   errors="ignore"))
        print(f"{city:<9} anh {n0} -> hop le & gan dia danh {len(a)} | chuyen >=2 luot: {luot['chuyen'].nunique()} | "
              f"trung TripBuilder: {len(trung)} | GIU: {sach['chuyen'].nunique()} chuyen, {len(sach)} luot ghe, "
              f"{len(users)} nguoi (TripBuilder: {n_tb} chuyen)", flush=True)


if __name__ == "__main__":
    main()

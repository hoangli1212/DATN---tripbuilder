# -*- coding: utf-8 -*-
"""
Doc bo du lieu TripBuilder (Brilhante va cs., ACM CIKM 2013; github.com/igobrilhante/TripBuilder, giay phep
kieu MIT) - hanh trinh THAT cua khach du lich suy ra tu anh Flickr gan voi diem tham quan (Wikipedia),
3 thanh pho Y: Rome, Florence, Pisa.

Moi thanh pho (data/<tp>/):
  <tp>-pois-clusters.txt : cum diem tham quan (clus, ten, toa do, thoi gian tham quan uoc luong (giay), tag)
  <tp>-trajectories.txt  : moi dong = user \\t (clus;so_anh;t_anh_dau;t_anh_cuoi) \\t ...

Doi sang dang bang giong Massive-STEPS de dung lai ms_train_ranker.py:
  trail_id, user_id, venue_id (= ma cum), venue_category (loai chung), latitude, longitude, timestamp (gio Y),
  thoi_gian_tham_quan (giay, cua cum), so_anh, t_cuoi (gio anh cuoi tai diem)

Loai chung: gom tag Wikipedia tieng Y (vd "chiesediroma", "museidifirenze") theo tu khoa, uu tien theo thu tu
trong LOAI (tag quan/khu "romar.*", "romaq.*" bo qua).

CHAY (in thong ke):
    python tb_du_lieu.py
"""

import os
import pandas as pd

THANH_PHO = ["rome", "florence", "pisa"]
TZ = "Europe/Rome"
# (loai chung, tu khoa trong tag) - xet theo thu tu, tag dau tien khop quyet dinh loai
LOAI = [
    ("Museum", ["musei", "pinacotec", "galleri"]),
    ("Religious", ["chiese", "basilic", "cappell", "edificidiculto", "battister", "campanil", "tabernacol",
                   "cattedral", "conventi", "monaster", "sinagog", "cimiter"]),
    ("Ancient", ["templiantichi", "fori", "archi", "circhi", "antich", "scomparse", "terme", "mausole", "obelisch",
                 "acquedott", "mura"]),
    ("Park", ["giardin", "orti", "parch", "ville", "isole"]),
    ("Square", ["piazze", "strade", "ponti", "fontane", "porte", "logge"]),
    ("Palace", ["palazz", "residenz", "torri", "fortezz", "castell", "architettur"]),
    ("Monument & Art", ["monument", "scultur", "dipint", "affresc", "statu"]),
    ("Theatre", ["teatr", "cinema", "auditor", "stadi"]),
    ("Education", ["bibliotec", "universit", "accademi", "scuol"]),
    ("Transport", ["stazion", "metropolitan", "aeroport"]),
]


def loai_chung(tags):
    tags = [t for t in str(tags).split(";") if t and not t.startswith(("romar.", "romaq.", "romaz."))]
    for ten, kws in LOAI:
        if any(k in t for t in tags for k in kws):
            return ten
    return "Other"


def doc_thanh_pho(city, root=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")):
    cl = pd.read_csv(os.path.join(root, city, f"{city}-pois-clusters.txt"))
    cl["loai"] = cl["categories"].map(loai_chung)
    rows = []
    with open(os.path.join(root, city, f"{city}-trajectories.txt"), encoding="utf-8", errors="ignore") as f:
        for tid, line in enumerate(f):
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2:
                continue
            for pt in parts[1:]:
                v = pt.strip().split(";")
                if len(v) == 4:
                    rows.append((tid, parts[0], int(v[0]), int(v[1]), int(v[2]), int(v[3])))
    tr = pd.DataFrame(rows, columns=["trail_id", "user_id", "clus", "so_anh", "t_dau", "t_cuoi"])
    tr = tr.merge(cl[["clus", "loai", "latitude", "longitude", "time"]], on="clus", how="left")
    ts = pd.to_datetime(tr["t_dau"], unit="s", utc=True).dt.tz_convert(TZ).dt.tz_localize(None)
    df = pd.DataFrame({
        "trail_id": tr["trail_id"], "user_id": tr["user_id"], "venue_id": tr["clus"],
        "venue_category": tr["loai"], "latitude": tr["latitude"], "longitude": tr["longitude"], "timestamp": ts,
        "thoi_gian_tham_quan": tr["time"],
        # them cho tb_v3 (code cu khong dung): so anh tai diem, gio anh cuoi tai diem (gio Y)
        "so_anh": tr["so_anh"],
        "t_cuoi": pd.to_datetime(tr["t_cuoi"], unit="s", utc=True).dt.tz_convert(TZ).dt.tz_localize(None),
    })
    return df.sort_values(["trail_id", "timestamp"], kind="stable").reset_index(drop=True), cl


def main():
    for c in THANH_PHO:
        df, cl = doc_thanh_pho(c)
        L = df.groupby("trail_id").size()
        print(f"{c:<9} {len(cl)} diem tham quan, {df['trail_id'].nunique()} hanh trinh, {df['user_id'].nunique()} user, "
              f"{len(df)} luot ghe | >=2 diem: {(L >= 2).sum()} | thoi gian {df['timestamp'].min():%Y}-{df['timestamp'].max():%Y}")
        print("    loai:", cl["loai"].value_counts().to_dict())


if __name__ == "__main__":
    main()

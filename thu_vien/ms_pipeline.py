# -*- coding: utf-8 -*-
"""
Pipeline thuc nghiem tren Massive-STEPS (bai toan next-POI) - ban khoi dau cho do an.

DU LIEU DAU VAO (tai tu Hugging Face, vi du dataset CRUISEResearchGroup/Massive-STEPS-Bandung,
cac file nam o muc "Files and versions"):
    bandung_checkins_train.csv
    bandung_checkins_validation.csv
    bandung_checkins_test.csv
Moi file co cac cot (theo src/preprocess_std.py cua repo goc):
    trail_id, user_id, venue_id, latitude, longitude, name, address,
    venue_category, venue_category_id, venue_category_id_code,
    venue_city, venue_city_latitude, venue_city_longitude, venue_country, timestamp

BAI TOAN: moi trail la 1 chuoi ghe tham theo thoi gian. Lay tat ca check-in tru cai cuoi lam
"lich su" (prefix), du doan POI cuoi cung (target).

CHAY:
    pip install pandas numpy
    python ms_pipeline.py --dir ./bandung --prefix bandung_checkins [--tourism]

CAC MO HINH:
    1) Popularity       : xep hang theo so luot ghe trong tap train
    2) CategoryCosine   : so thich theo nhom dia diem cua tung nguoi (cosine) + popularity
                          (chinh la thiet ke content-based o Chuong 1, nhung vector so thich
                           duoc HOC TU LICH SU thay vi nhap tu form)
    3) Markov           : xac suat chuyen tiep POI -> POI tu cac trail train
    4) Hybrid           : to hop co trong so cua 3 mo hinh tren
"""

import argparse
import os
import re
import numpy as np
import pandas as pd

# Tu khoa loc nhom dia diem lien quan du lich (heuristic, nen tinh chinh lai theo
# danh sach nhom o semantic-trails/categories.csv)
TOURISM_KEYWORDS = [
    "temple", "museum", "beach", "park", "garden", "historic", "monument", "landmark",
    "scenic", "lookout", "zoo", "aquarium", "theme park", "waterfall", "lake", "mountain",
    "plaza", "market", "mall", "restaurant", "cafe", "café", "coffee", "gallery", "church",
    "mosque", "shrine", "pagoda", "bridge", "pier", "hot spring", "resort", "hotel",
]
# Khop theo TU NGUYEN VEN (cho phep so nhieu): "park" khop "Park(s)" nhung KHONG khop "Parking",
# "market" khop "Flea Market" nhung KHONG khop "Supermarket".
TOURISM_REGEX = r"\b(?:" + "|".join(re.escape(k) for k in TOURISM_KEYWORDS) + r")s?\b"


def load_split(directory, prefix, split, tz_offset=0.0):
    """tz_offset: so gio cong them vao timestamp (vd 7 neu timestamp la UTC va thanh pho o UTC+7)."""
    path = os.path.join(directory, f"{prefix}_{split}.csv")
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"]) + pd.Timedelta(hours=tz_offset)
    return df.sort_values(["trail_id", "timestamp"]).reset_index(drop=True)


def filter_tourism(df):
    cat = df["venue_category"].fillna("")
    mask = cat.str.contains(TOURISM_REGEX, regex=True, case=False).to_numpy()
    out = df[mask]
    # sau khi loc, bo cac trail con < 2 check-in
    sizes = out.groupby("trail_id")["venue_id"].transform("size")
    return out[sizes >= 2]


def split_prefix_target(df):
    """Tra ve list (user_id, [venue prefix], target_venue) cho moi trail."""
    samples = []
    for trail_id, g in df.groupby("trail_id", sort=False):
        venues = g["venue_id"].tolist()
        samples.append((g["user_id"].iloc[0], venues[:-1], venues[-1]))
    return samples


class Models:
    def __init__(self, train_df):
        self.venues = np.sort(train_df["venue_id"].unique())
        self.v_index = {v: i for i, v in enumerate(self.venues)}
        n = len(self.venues)

        # --- Popularity ---
        counts = train_df["venue_id"].value_counts()
        self.pop = np.zeros(n)
        for v, c in counts.items():
            self.pop[self.v_index[v]] = c
        self.pop_norm = self.pop / max(self.pop.max(), 1)

        # --- Nhom dia diem ---
        v_cat = train_df.drop_duplicates("venue_id").set_index("venue_id")["venue_category"]
        self.categories = sorted(train_df["venue_category"].dropna().unique())
        self.c_index = {c: i for i, c in enumerate(self.categories)}
        self.venue_cat_idx = np.array(
            [self.c_index.get(v_cat.get(v), -1) for v in self.venues]
        )
        # ho so so thich theo nhom cua tung user (hoc tu lich su train)
        self.user_profile = {}
        for u, g in train_df.groupby("user_id"):
            vec = np.zeros(len(self.categories))
            for c in g["venue_category"].dropna():
                vec[self.c_index[c]] += 1
            norm = np.linalg.norm(vec)
            self.user_profile[u] = vec / norm if norm > 0 else vec

        # --- Markov bac 1 ---
        self.trans = {}
        for _, g in train_df.groupby("trail_id", sort=False):
            vs = g["venue_id"].tolist()
            for a, b in zip(vs[:-1], vs[1:]):
                self.trans.setdefault(a, {})
                self.trans[a][b] = self.trans[a].get(b, 0) + 1

    # moi ham tra ve vector diem tren toan bo self.venues
    def score_popularity(self, user, prefix):
        return self.pop_norm.copy()

    def score_category(self, user, prefix, alpha=0.7):
        prof = self.user_profile.get(user)
        if prof is None:
            return self.pop_norm.copy()
        cat_score = np.where(self.venue_cat_idx >= 0, prof[np.maximum(self.venue_cat_idx, 0)], 0.0)
        return alpha * cat_score + (1 - alpha) * self.pop_norm

    def score_markov(self, user, prefix):
        scores = np.zeros(len(self.venues))
        row = self.trans.get(prefix[-1]) if prefix else None
        if row:
            total = sum(row.values())
            for v, c in row.items():
                if v in self.v_index:
                    scores[self.v_index[v]] = c / total
        # phan con lai: dung popularity de phan hoi khi khong co thong tin chuyen tiep
        return scores + 1e-6 * self.pop_norm

    def score_hybrid(self, user, prefix, w=(0.2, 0.4, 0.4)):
        return (w[0] * self.score_popularity(user, prefix)
                + w[1] * self.score_category(user, prefix)
                + w[2] * self.score_markov(user, prefix))


def evaluate(models, samples, score_fn, ks=(1, 5, 10)):
    ranks, cold = [], 0
    for user, prefix, target in samples:
        if target not in models.v_index:
            cold += 1
            continue  # POI chua tung xuat hien trong train -> khong the du doan (cold item)
        scores = score_fn(user, prefix)
        t = scores[models.v_index[target]]
        ranks.append(int((scores > t).sum()) + 1)
    ranks = np.array(ranks)
    res = {f"Hit@{k}": float((ranks <= k).mean()) for k in ks}
    res["MRR"] = float((1.0 / ranks).mean())
    res["NDCG@10"] = float(np.where(ranks <= 10, 1.0 / np.log2(ranks + 1), 0.0).mean())
    res["n_eval"] = len(ranks)
    res["bo_qua_POI_moi"] = cold
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--prefix", required=True, help="vd: bandung_checkins")
    ap.add_argument("--tourism", action="store_true", help="chi giu nhom dia diem lien quan du lich")
    args = ap.parse_args()

    train = load_split(args.dir, args.prefix, "train")
    test = load_split(args.dir, args.prefix, "test")
    if args.tourism:
        train, test = filter_tourism(train), filter_tourism(test)

    print(f"Train: {len(train)} check-in, {train['user_id'].nunique()} user, "
          f"{train['venue_id'].nunique()} POI, {train['venue_category'].nunique()} nhom")
    print(f"Test : {len(test)} check-in, {test['trail_id'].nunique()} trail\n")

    models = Models(train)
    samples = split_prefix_target(test)

    table = {}
    for name, fn in [
        ("Popularity", models.score_popularity),
        ("CategoryCosine", models.score_category),
        ("Markov", models.score_markov),
        ("Hybrid", models.score_hybrid),
    ]:
        table[name] = evaluate(models, samples, fn)

    print(pd.DataFrame(table).T.to_string(float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
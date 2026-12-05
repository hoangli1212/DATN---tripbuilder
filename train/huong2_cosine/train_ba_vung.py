# -*- coding: utf-8 -*-
"""
HUONG 2 - TRAIN LAI + DANH GIA mo hinh nhung cau cho 3 VUNG Da Nang - Hoi An - Hue (venv_sthgcn, GPU).

Du lieu (du_lieu_train/ba_vung/):
  ba_vung-dia-diem.csv          158 dia diem (ung vien)
  ba_vung-cau-hoi-tat-ca.jsonl  cau mo ta da che ten (tour + Wikipedia + iVIVU + bao + review), tap train/val/test
  ba_vung-khach-san-cau.jsonl   cau review khach san (chi dung them khi train, cau hinh "+KS")
  cau_hoi_nguoi_dung_ba_vung.json  121 cau kieu nguoi dung (dev 41 / test 80)
Tai lieu moi dia diem = "ten. Loai: nhom." + toi da 40 cau TRAIN (cau goc) -> khong ro ri tu tap test.

Cau hinh so sanh:
  A    PhoBERT v1 (models/nhung_phobert, tinh chinh toan quoc) - mo hinh ung dung dang dung
  B    tinh chinh PhoBERT goc (bkai vietnamese-bi-encoder) tren cau TRAIN 3 vung
  C    tinh chinh TIEP tu v1 tren cau TRAIN 3 vung
  C+KS nhu C, them cau review khach san (cung kieu cau nguoi dung)
Moi cau hinh: 1 vector / dia diem, nhieu vector (max cosine theo cau), + TF-IDF (a chon tren DEV / VAL).
Danh gia (xep hang trong CUNG VUNG): cau test nguon tour (MRR), cau test nguon ngoai (MRR), 80 cau nguoi dung TEST
(nDCG@5, P@1, MRR). Ket qua: results/cosine_ba_vung.csv; mo hinh tot nhat: models/nhung_phobert_ba_vung_<cau hinh>.

CHAY (tu thu muc tripbuilder):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\train_ba_vung.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import gc
import json
import os
import random
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

from tour_cosine import chuan_bi, dat_seed

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
OUT = os.path.join(HERE, "results", "cosine_ba_vung.csv")
GOC = "bkai-foundation-models/vietnamese-bi-encoder"
V1 = os.path.join(HERE, "models", "nhung_phobert")


# ============================================================================ du lieu
class DuLieu:
    def __init__(self):
        self.dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
        q = pd.read_json(os.path.join(B, "ba_vung-cau-hoi-tat-ca.jsonl"), lines=True)
        q = q[q.clus.isin(set(self.dd.clus))]
        self.q = q
        self.ten = self.dd.clus.to_numpy()
        self.vung = self.dd.vung.to_numpy()
        vi_tri = {c: i for i, c in enumerate(self.ten)}
        tr = q[q.tap == "train"]
        self.cau_train = tr.groupby("clus").cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
        self.tai_lieu = [[f"{r.ten}. Loại: {r.nhom}."] + self.cau_train.get(r.clus, [])[:40] for r in self.dd.itertuples()]
        vung_cua = dict(zip(self.dd.clus, self.dd.vung))
        self.tap = {}
        for ten_tap, m in [("val", q.tap == "val"), ("test_tour", (q.tap == "test") & (q.nguon == "tour")),
                           ("test_ngoai", (q.tap == "test") & (q.nguon != "tour"))]:
            x = q[m].drop_duplicates(["clus", "cau_che"])
            self.tap[ten_tap] = (x.cau_che.tolist(), np.array([vi_tri[c] for c in x.clus]),
                                 np.array([vung_cua[c] for c in x.clus]))
        u = json.load(open(os.path.join(B, "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
        self.user = {k: [c for c in u if c["tap"] == k] for k in ("dev", "test")}
        ks = os.path.join(B, "ba_vung-khach-san-cau.jsonl")
        self.ks = pd.read_json(ks, lines=True) if os.path.exists(ks) else pd.DataFrame()


# ============================================================================ diem
def ma_hoa(m, xs, la_cau_hoi, bs=64):
    return m.encode(chuan_bi("phobert", xs, la_cau_hoi), batch_size=bs, normalize_embeddings=True,
                    convert_to_numpy=True, show_progress_bar=False)


def diem(m, Q, dl, cach):
    if cach == "doc":
        E = ma_hoa(m, [" ".join(d)[:2000] for d in dl.tai_lieu], False, bs=16)
        return Q @ E.T
    phang = [c for d in dl.tai_lieu for c in d]
    E = ma_hoa(m, phang, False, bs=32)
    S = Q @ E.T
    bd = np.r_[0, np.cumsum([len(d) for d in dl.tai_lieu])]
    return np.stack([S[:, bd[j]:bd[j + 1]].max(1) for j in range(len(dl.tai_lieu))], 1)


def tfidf(dl, cau):
    docs = [" ".join(d) for d in dl.tai_lieu]
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(docs)
    return (tf.transform(cau) @ tf.transform(docs).T).toarray()


def z(S):
    return (S - S.mean(1, keepdims=True)) / (S.std(1, keepdims=True) + 1e-9)


# ============================================================================ danh gia
def dg_cau(S, dl, ten_tap):
    _, dung, vung = dl.tap[ten_tap]
    r = []
    for i in range(len(dung)):
        s = np.where(dl.vung == vung[i], S[i], -np.inf)
        r.append(int((s > s[dung[i]]).sum()) + 1)
    r = np.array(r)
    return {"MRR": float((1 / r).mean()), "R@1": float((r == 1).mean()), "R@5": float((r <= 5).mean())}


def dg_user(S, dl, k):
    ten = dl.dd.ten.to_numpy()
    kq = []
    for i, c in enumerate(dl.user[k]):
        idx = np.where(dl.vung == c["vung"])[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        kq.append((dung[0], dcg / idcg, next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
    a = np.array(kq, float).mean(0)
    return {"nDCG@5": float(a[1]), "P@1": float(a[0]), "MRR": float(a[2])}


def ghi(cau_hinh, cach, nhiem_vu, kq):
    row = dict(cau_hinh=cau_hinh, cach=cach, nhiem_vu=nhiem_vu, **{k: round(v, 4) for k, v in kq.items()})
    df = pd.read_csv(OUT, encoding="utf-8-sig") if os.path.exists(OUT) else pd.DataFrame()
    pd.concat([df, pd.DataFrame([row])], ignore_index=True).to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"  {cau_hinh:<6} {cach:<26} {nhiem_vu:<11} " + " ".join(f"{k} {v:.3f}" for k, v in kq.items()), flush=True)


def danh_gia(cau_hinh, m, dl):
    cau = {k: dl.tap[k][0] for k in dl.tap}
    cau.update({f"user_{k}": [c["cau"] for c in dl.user[k]] for k in dl.user})
    Q = {k: ma_hoa(m, v, True) for k, v in cau.items()}
    T = {k: tfidf(dl, v) for k, v in cau.items()}
    for cach in ("doc", "max"):
        S = {k: diem(m, Q[k], dl, cach) for k in Q}
        ten_cach = "1 vector" if cach == "doc" else "nhieu vector (max)"
        a_c = max(np.linspace(0, 1, 11), key=lambda a: dg_cau(a * z(S["val"]) + (1 - a) * z(T["val"]), dl, "val")["MRR"])
        a_u = max(np.linspace(0, 1, 11), key=lambda a: dg_user(a * z(S["user_dev"]) + (1 - a) * z(T["user_dev"]),
                                                               dl, "dev")["nDCG@5"])
        for k in ("test_tour", "test_ngoai"):
            ghi(cau_hinh, ten_cach, k, dg_cau(S[k], dl, k))
            ghi(cau_hinh, f"{ten_cach} + TF-IDF a={a_c:.1f}", k, dg_cau(a_c * z(S[k]) + (1 - a_c) * z(T[k]), dl, k))
        ghi(cau_hinh, ten_cach, "user_test", dg_user(S["user_test"], dl, "test"))
        ghi(cau_hinh, f"{ten_cach} + TF-IDF a={a_u:.1f}", "user_test",
            dg_user(a_u * z(S["user_test"]) + (1 - a_u) * z(T["user_test"]), dl, "test"))
    return dg_cau(diem(m, Q["val"], dl, "max"), dl, "val")["MRR"]


# ============================================================================ train
def cap_train(dl, them_ks, seed=0):
    """(id nhom, cau hoi = cau DA CHE TEN, cau duong = cau khac / tieu de cung dia diem, am kho = cau dia diem khac
    CUNG VUNG, uu tien cung nhom). Khach san (tuy chon): cau review da che <-> cau review khac cung khach san."""
    rng = random.Random(seed)
    meta = dl.dd.set_index("clus")
    tr = dl.q[dl.q.tap == "train"].drop_duplicates(["clus", "cau_che"])
    theo_vung = {}
    for c in dl.ten:
        theo_vung.setdefault(meta.at[c, "vung"], []).append(c)
    vd = []
    for r in tr.itertuples():
        c = r.clus
        khac = [s for s in dl.cau_train.get(c, []) if s != r.cau_goc]
        duong = rng.choice(khac + [f"{meta.at[c, 'ten']}. Loại: {meta.at[c, 'nhom']}."])
        cv = [x for x in theo_vung[meta.at[c, "vung"]] if x != c]
        cl = [x for x in cv if meta.at[x, "nhom"] == meta.at[c, "nhom"]] or cv
        n = rng.choice(cl)
        am = rng.choice(dl.cau_train.get(n, []) + [f"{meta.at[n, 'ten']}. Loại: {meta.at[n, 'nhom']}."])
        vd.append([f"dd:{c}", r.cau_che, duong, am])
    if them_ks and len(dl.ks):
        ks = dl.ks[dl.ks.tap == "train"]
        theo_ks = ks.groupby("ks_id").cau_goc.apply(list).to_dict()
        ids = list(theo_ks)
        for r in ks.itertuples():
            khac = [s for s in theo_ks[r.ks_id] if s != r.cau_goc] or theo_ks[r.ks_id]
            n = rng.choice([x for x in ids if x != r.ks_id])
            vd.append([f"ks:{r.ks_id}", r.cau_che, rng.choice(khac), rng.choice(theo_ks[n])])
    rng.shuffle(vd)
    return vd


def lo_khac_nhom(ids, bs, seed):
    rng = random.Random(seed)
    con = {}
    for i, c in enumerate(ids):
        con.setdefault(c, []).append(i)
    for v in con.values():
        rng.shuffle(v)
    lo = []
    while len(con) >= bs:
        ks = sorted(con, key=lambda k: (-len(con[k]), rng.random()))[:bs]
        lo.append([con[k].pop() for k in ks])
        con = {k: v for k, v in con.items() if v}
    rng.shuffle(lo)
    return [i for b in lo for i in b]


def huan_luyen(dl, vd, base, ra, epochs, lr=2e-5, bs=32, mini=16):
    from sentence_transformers import SentenceTransformer, InputExample, losses
    import sentence_transformers.trainer as stt
    from torch.utils.data import DataLoader

    class LoTuanTu(torch.utils.data.BatchSampler):
        def __init__(self, n, batch_size):
            super().__init__(range(n), batch_size, False)

        def __iter__(self):
            n = len(self.sampler)
            return iter([list(range(i, min(i + self.batch_size, n))) for i in range(0, n, self.batch_size)])
    stt.SentenceTransformerTrainer.get_batch_sampler = lambda self, dataset, batch_size, drop_last, **kw: \
        LoTuanTu(len(dataset), batch_size)
    dat_seed()
    m = SentenceTransformer(base, device="cuda")
    m.max_seq_length = 128
    ex = [InputExample(texts=chuan_bi("phobert", [t[1]], True) + chuan_bi("phobert", t[2:], False)) for t in vd]
    loss = losses.CachedMultipleNegativesRankingLoss(m, mini_batch_size=mini)
    tot, ep_tot = -1, 0
    for ep in range(epochs):
        thu_tu = lo_khac_nhom([t[0] for t in vd], bs, ep)
        loader = DataLoader([ex[i] for i in thu_tu], shuffle=False, batch_size=bs)
        m.fit(train_objectives=[(loader, loss)], epochs=1, warmup_steps=int(0.1 * len(loader)) if ep == 0 else 0,
              optimizer_params={"lr": lr}, show_progress_bar=False, use_amp=True)
        Q = ma_hoa(m, dl.tap["val"][0], True)
        mv = dg_cau(diem(m, Q, dl, "max"), dl, "val")["MRR"]
        print(f"    epoch {ep + 1}: val MRR {mv:.3f}", flush=True)
        if mv > tot:
            tot, ep_tot = mv, ep + 1
            m.save(ra)
        elif ep + 1 - ep_tot >= 2:
            break
    del m, loss
    gc.collect()
    torch.cuda.empty_cache()
    return tot, ep_tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=6)
    ap.add_argument("--chi", nargs="*", default=["A", "B", "C", "C+KS"])
    args = ap.parse_args()
    from sentence_transformers import SentenceTransformer
    t0 = time.time()
    dl = DuLieu()
    print(f"dia diem {len(dl.dd)} | cau train {int((dl.q.tap == 'train').sum())} | val {len(dl.tap['val'][0])} | "
          f"test tour {len(dl.tap['test_tour'][0])} | test ngoai {len(dl.tap['test_ngoai'][0])} | "
          f"user dev/test {len(dl.user['dev'])}/{len(dl.user['test'])} | cau khach san {len(dl.ks)}", flush=True)
    for ch in args.chi:
        if ch == "A":
            duong = V1
        else:
            vd = cap_train(dl, them_ks=(ch == "C+KS"))
            base = GOC if ch == "B" else V1
            duong = os.path.join(HERE, "models", f"nhung_phobert_ba_vung_{ch.replace('+', '_')}")
            print(f"== {ch}: {len(vd)} bo ba, tu {'PhoBERT goc' if ch == 'B' else 'v1'}", flush=True)
            mv, ep = huan_luyen(dl, vd, base, duong, args.epochs)
            print(f"   chon epoch {ep} (val MRR {mv:.3f})", flush=True)
        m = SentenceTransformer(duong, device="cuda")
        m.max_seq_length = 256
        danh_gia(ch, m, dl)
        del m
        gc.collect()
        torch.cuda.empty_cache()
    T = {k: tfidf(dl, dl.tap[k][0]) for k in ("test_tour", "test_ngoai")}
    for k in T:
        ghi("TF-IDF", "moc", k, dg_cau(T[k], dl, k))
    ghi("TF-IDF", "moc", "user_test", dg_user(tfidf(dl, [c["cau"] for c in dl.user["test"]]), dl, "test"))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

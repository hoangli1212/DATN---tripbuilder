# -*- coding: utf-8 -*-
"""
HUONG 2 (TOAN QUOC) - TRAIN LAI + DANH GIA mo hinh nhung cau (khop cau nguoi dung voi dia diem) tren bo toan quoc
(venv_sthgcn, GPU). Cung phuong phap voi train_ba_vung.py.

Du lieu (data_vn/toan_quoc/): dia_diem.csv (1.301 diem), cau_mo_ta.jsonl (cau mo ta tour da che ten; tap train/val/test
= A/B/C theo nhom tour -> khong ro ri), wikipedia_dia_diem.jsonl (cau Wikipedia: CHI them vao tai lieu / cau duong khi train).
Tai lieu moi dia diem = "ten. Loai: nhom." + toi da 40 cau TRAIN.
CAU HINH:
  A  models/nhung_phobert_ba_vung_v2 (mo hinh app hien tai, train tren 3 vung) - dung nguyen
  B  tinh chinh PhoBERT goc (bkai vietnamese-bi-encoder) tren cau TRAIN toan quoc
  C  tinh chinh TIEP tu v1 (models/nhung_phobert) tren cau TRAIN toan quoc
Train: CachedMultipleNegativesRankingLoss, bo ba (cau da che, cau khac cung diem, cau cua diem khac CUNG VUNG uu tien cung
nhom), lo 32, lr 2e-5, toi da --epochs, dung som theo MRR val (2 epoch khong tang).
DANH GIA (xep hang trong CUNG VUNG): cau test toan quoc (MRR, R@1, R@5) + 80 cau NGUOI DUNG test cua 3 vung
(cau_hoi_nguoi_dung_ba_vung.json; nDCG@5, P@1, MRR) -> so duoc voi ket qua cu. Moi cau hinh: 1 vector / nhieu vector
(max), +/- TF-IDF (trong so a chon tren val / 41 cau dev).
Ra: results/cosine_toan_quoc.csv, models/nhung_phobert_toan_quoc_<B|C>
CHAY:  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\train_toan_quoc.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import gc
import json
import os
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch

import train_ba_vung as TB

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
TB.OUT = os.path.join(HERE, "results", "cosine_toan_quoc.csv")
V2 = os.path.join(HERE, "models", "nhung_phobert_ba_vung_v2")
VUNG_APP = {"da_nang_hoi_an": {"Đà Nẵng", "Hội An"}, "hue": {"Huế"}}


class DuLieu:
    def __init__(self):
        self.dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
        self.dd["clus"] = self.dd.ma_dd
        q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True).rename(columns={"ma_dd": "clus"})
        q = q[q.clus.isin(set(self.dd.clus))].assign(nguon="tour")
        self.q = q
        self.ten = self.dd.clus.to_numpy()
        self.vung = self.dd.vung.to_numpy()
        vi_tri = {c: i for i, c in enumerate(self.ten)}
        tr = q[q.tap == "train"]
        self.cau_train = tr.groupby("clus").cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
        w = pd.read_json(os.path.join(TQ, "wikipedia_dia_diem.jsonl"), lines=True)
        w = w[(w.ma_dd >= 0) & (w.trang == "vi")]
        for m_, nd in zip(w.ma_dd, w.noi_dung):                  # cau Wikipedia: tai lieu + cau duong (khong vao test)
            cs = [c.strip() for c in str(nd).replace("\n", " ").split(". ") if 40 <= len(c.strip()) <= 300][:8]
            self.cau_train.setdefault(int(m_), []).extend(cs)
        self.tai_lieu = [[f"{r.ten}. Loại: {r.nhom}."] + self.cau_train.get(r.clus, [])[:40] for r in self.dd.itertuples()]
        vung_cua = dict(zip(self.dd.clus, self.dd.vung))
        self.tap = {}
        for ten_tap, m in [("val", q.tap == "val"), ("test_tour", q.tap == "test")]:
            x = q[m].drop_duplicates(["clus", "cau_che"])
            if ten_tap == "val" and len(x) > 3000:
                x = x.sample(3000, random_state=0)                # val du lon, rut gon cho nhanh
            self.tap[ten_tap] = (x.cau_che.tolist(), np.array([vi_tri[c] for c in x.clus]),
                                 np.array([vung_cua[c] for c in x.clus]))
        self.tap["test_ngoai"] = self.tap["test_tour"]           # giu giao dien cua train_ba_vung (khong co nguon ngoai)
        u = json.load(open(os.path.join(HERE, "du_lieu_train", "ba_vung", "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
        self.user = {k: [c for c in u if c["tap"] == k] for k in ("dev", "test")}
        self.ks = pd.DataFrame()


def dg_user(S, dl, k):
    """nhu train_ba_vung.dg_user nhung ung vien = dia diem toan quoc thuoc vung app (Da Nang + Hoi An / Hue)."""
    ten = dl.dd.ten.to_numpy()
    kq = []
    for i, c in enumerate(dl.user[k]):
        idx = np.where(np.isin(dl.vung, list(VUNG_APP.get(c["vung"], {c["vung"]}))))[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        kq.append((dung[0], dcg / idcg, next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
    a = np.array(kq, float).mean(0)
    return {"nDCG@5": float(a[1]), "P@1": float(a[0]), "MRR": float(a[2])}


TB.dg_user = dg_user


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--chi", nargs="*", default=["A", "B", "C"])
    args = ap.parse_args()
    from sentence_transformers import SentenceTransformer
    t0 = time.time()
    dl = DuLieu()
    phu = sum(any(p in set(dl.dd.ten) for p in c["phu_hop"]) for c in dl.user["test"])
    print(f"dia diem {len(dl.dd)} | cau train {int((dl.q.tap == 'train').sum())} | val {len(dl.tap['val'][0])} | "
          f"test {len(dl.tap['test_tour'][0])} | user dev/test {len(dl.user['dev'])}/{len(dl.user['test'])} "
          f"(test co dap an trong bo toan quoc: {phu})", flush=True)
    for ch in args.chi:
        if ch == "A":
            duong = V2
        else:
            vd = TB.cap_train(dl, them_ks=False)
            base = TB.GOC if ch == "B" else TB.V1
            duong = os.path.join(HERE, "models", f"nhung_phobert_toan_quoc_{ch}")
            print(f"== {ch}: {len(vd)} bo ba, tu {'PhoBERT goc' if ch == 'B' else 'v1'}", flush=True)
            mv, ep = TB.huan_luyen(dl, vd, base, duong, args.epochs)
            print(f"   chon epoch {ep} (val MRR {mv:.3f}) ({time.time() - t0:.0f}s)", flush=True)
        m = SentenceTransformer(duong, device="cuda")
        m.max_seq_length = 256
        TB.danh_gia(ch, m, dl)
        del m
        gc.collect()
        torch.cuda.empty_cache()
    T = TB.tfidf(dl, dl.tap["test_tour"][0])
    TB.ghi("TF-IDF", "moc", "test_tour", TB.dg_cau(T, dl, "test_tour"))
    TB.ghi("TF-IDF", "moc", "user_test", dg_user(TB.tfidf(dl, [c["cau"] for c in dl.user["test"]]), dl, "test"))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

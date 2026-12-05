# -*- coding: utf-8 -*-
"""
HUONG 2 - THU MO HINH LON (ZERO-SHOT, chua tinh chinh) - venv_sthgcn, GPU (fp16).

  B. Mo hinh nhung AITeamVN/Vietnamese_Embedding (goc bge-m3, 568 trieu tham so, vector 1024, doc 8192 token)
     -> dung van ban GOC (khong tach tu pyvi), tai lieu dai khong bi cat o 256 token.
  A. Xep hang lai bang cross-encoder BAAI/bge-reranker-v2-m3: lay TOP K dia diem tu cach hien tai
     (PhoBERT da train + TF-IDF), cham lai tung cap (cau hoi, tai lieu) va (cau hoi, tung cau) -> tron voi diem cu.
Moi trong so tron chon tren USER DEV (cau nguoi dung) / VAL (cau mo ta); TEST chi de bao cao.
Can: results/dac_trung_cosine.npz (thu_thuat_toan.py --pha A). Dau ra: results/thu_mo_hinh_lon.csv

CHAY (tu thu muc tripbuilder):  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\thu_mo_hinh_lon.py
"""
import argparse
import gc
import json
import os
import sys
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
import torch

from thu_thuat_toan import F_DT, DAC_TRUNG, chi_so, nap, zq

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(HERE, "results", "thu_mo_hinh_lon.csv")
F_VE = os.path.join(HERE, "results", "dac_trung_vietnamese_embedding.npz")
F_RR = os.path.join(HERE, "results", "dac_trung_reranker.npz")
VE = "AITeamVN/Vietnamese_Embedding"
RR = "BAAI/bge-reranker-v2-m3"
TAPS = ("val", "test_tour", "test_ngoai", "user_dev", "user_test")
K = 20


def z_rows(S, vung_q, vung_dd):
    return zq(S[:, :, None], vung_q, vung_dd)[:, :, 0]


# ============================================================================ B. Vietnamese_Embedding
def dac_trung_ve(dd, tai_lieu, tap):
    if os.path.exists(F_VE):
        return dict(np.load(F_VE))
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer(VE, device="cuda", model_kwargs={"torch_dtype": torch.float16})
    enc = lambda xs, bs: m.encode(xs, batch_size=bs, normalize_embeddings=True, convert_to_numpy=True,
                                  show_progress_bar=False)
    m.max_seq_length = 2048
    E_doc = np.vstack([enc([" ".join(d)], 1) for d in tai_lieu])          # tai lieu DAI (tieu de + 40 cau)
    m.max_seq_length = 256
    phang = [c for d in tai_lieu for c in d]
    E_cau = enc(phang, 32)
    bd = np.r_[0, np.cumsum([len(d) for d in tai_lieu])]
    luu = {}
    for k in TAPS:
        Q = enc(tap[k]["cau"], 64)
        S = Q @ E_cau.T
        luu[f"{k}_doc"] = (Q @ E_doc.T).astype(np.float32)
        luu[f"{k}_max"] = np.stack([S[:, bd[j]:bd[j + 1]].max(1) for j in range(len(tai_lieu))], 1).astype(np.float32)
        print(" VE", k, flush=True)
    np.savez_compressed(F_VE, **luu)
    del m
    gc.collect()
    torch.cuda.empty_cache()
    return luu


# ============================================================================ A. reranker
def dac_trung_rr(dd, tai_lieu, tap, T, vung_dd):
    if os.path.exists(F_RR):
        return dict(np.load(F_RR))
    from sentence_transformers import CrossEncoder
    ce = CrossEncoder(RR, max_length=512, device="cuda", automodel_args={"torch_dtype": torch.float16})
    van_ban = [" ".join(d) for d in tai_lieu]
    luu = {}
    for k in TAPS:
        top = np.argsort(-T[k]["ret"], 1)[:, :K]                       # top K cung vung (ngoai vung = -9)
        cap = [(q, van_ban[j]) for q, row in zip(tap[k]["cau"], top) for j in row]
        t0 = time.time()
        s = ce.predict(cap, batch_size=16, show_progress_bar=False, convert_to_numpy=True)
        luu[f"{k}_top"] = top
        luu[f"{k}_doc"] = s.reshape(top.shape).astype(np.float32)
        if k.startswith("user"):                                       # muc CAU: max diem tren tung cau cua dia diem
            cap2, vt = [], []
            for i, (q, row) in enumerate(zip(tap[k]["cau"], top)):
                for a, j in enumerate(row):
                    for c in tai_lieu[j]:
                        cap2.append((q, c))
                        vt.append((i, a))
            s2 = ce.predict(cap2, batch_size=64, show_progress_bar=False, convert_to_numpy=True)
            M = np.full(top.shape, -1e9, np.float32)
            for (i, a), v in zip(vt, s2):
                M[i, a] = max(M[i, a], v)
            luu[f"{k}_cau"] = M
        print(f" RR {k}: {len(cap)} cap ({time.time() - t0:.0f}s)", flush=True)
    np.savez_compressed(F_RR, **luu)
    del ce
    gc.collect()
    torch.cuda.empty_cache()
    return luu


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chi", nargs="*", default=["B", "A"])
    args = ap.parse_args()
    dd, tai_lieu, _, tap = nap()
    z = np.load(F_DT, allow_pickle=True)
    vung_dd = z["vung_dd"]
    di = {d: j for j, d in enumerate(DAC_TRUNG)}
    T = {}
    for k in TAPS:
        F = z[f"{k}_F"].astype(float)
        Z = zq(F, z[f"{k}_vung"], vung_dd)
        a = 0.7                                                        # trong so dang dung (chon tren dev / val)
        T[k] = dict(Z=Z, vung=z[f"{k}_vung"], dung=json.loads(str(z[f"{k}_dung"])),
                    ret=a * Z[:, :, di["doc"]] + (1 - a) * Z[:, :, di["tfidf"]])
    rows = []

    def do(S, k):
        return chi_so(S, (T[k]["vung"], T[k]["dung"]), vung_dd, k.startswith("user"))

    def ghi(cach, S_cua):
        for k in ("test_tour", "test_ngoai", "user_test"):
            rows.append(dict(cach=cach, tap=k, **{a: round(v, 4) for a, v in do(S_cua(k), k).items()}))

    def chon(S_cua_a, luoi):
        """trong so tot nhat: user -> tren user_dev (nDCG@5), cau -> tren val (MRR)."""
        return {"user": max(luoi, key=lambda a: do(S_cua_a("user_dev", a), "user_dev")["nDCG@5"]),
                "cau": max(luoi, key=lambda a: do(S_cua_a("val", a), "val")["MRR"])}

    luoi = np.linspace(0, 1, 11)
    ghi("HIEN TAI: PhoBERT da train (1 vector) + TF-IDF a=0.7", lambda k: T[k]["ret"])
    if "B" in args.chi:
        V = dac_trung_ve(dd, tai_lieu, tap)
        for k in TAPS:
            for c in ("doc", "max"):
                T[k][f"ve_{c}"] = z_rows(V[f"{k}_{c}"].astype(float), T[k]["vung"], vung_dd)
        for c in ("doc", "max"):
            ghi(f"B: Vietnamese_Embedding {c}", lambda k, c=c: T[k][f"ve_{c}"])
            f = lambda k, a, c=c: a * T[k][f"ve_{c}"] + (1 - a) * T[k]["Z"][:, :, di["tfidf"]]
            w = chon(f, luoi)
            ghi(f"B: Vietnamese_Embedding {c} + TF-IDF (a user {w['user']:.1f} / cau {w['cau']:.1f})",
                lambda k, f=f, w=w: f(k, w["user" if k.startswith("user") else "cau"]))
        # 3 thanh phan: VE doc + PhoBERT doc + TF-IDF
        luoi2 = [(a, b) for a in luoi for b in luoi if a + b <= 1.0001]
        f3 = lambda k, ab: ab[0] * T[k]["ve_doc"] + ab[1] * T[k]["Z"][:, :, di["doc"]] + \
            (1 - ab[0] - ab[1]) * T[k]["Z"][:, :, di["tfidf"]]
        w3 = chon(f3, luoi2)
        ghi(f"B: VE doc + PhoBERT doc + TF-IDF (w user {w3['user'][0]:.1f}/{w3['user'][1]:.1f}, "
            f"cau {w3['cau'][0]:.1f}/{w3['cau'][1]:.1f})", lambda k: f3(k, w3["user" if k.startswith("user") else "cau"]))
    if "A" in args.chi:
        R = dac_trung_rr(dd, tai_lieu, tap, T, vung_dd)
        for muc in ("doc", "cau"):
            if f"user_dev_{muc}" not in R:
                continue

            def S_rr(k, b, muc=muc):
                top = R[f"{k}_top"]
                if f"{k}_{muc}" not in R:                              # muc cau chi co cho user -> cau mo ta dung muc doc
                    return None
                r = R[f"{k}_{muc}"].astype(float)
                rz = (r - r.mean(1, keepdims=True)) / (r.std(1, keepdims=True) + 1e-9)
                base = np.take_along_axis(T[k]["ret"], top, 1)
                bz = (base - base.mean(1, keepdims=True)) / (base.std(1, keepdims=True) + 1e-9)
                S = T[k]["ret"] - 1e3                                  # ngoai top K: giu thu tu cu, xep sau top K
                np.put_along_axis(S, top, b * rz + (1 - b) * bz + 1e3, 1)
                return S
            if muc == "doc":
                w = chon(S_rr, luoi)
                ghi(f"A: rerank top{K} muc tai lieu (b user {w['user']:.1f} / cau {w['cau']:.1f})",
                    lambda k: S_rr(k, w["user" if k.startswith("user") else "cau"]))
                ghi(f"A: rerank top{K} muc tai lieu, CHI reranker (b=1)", lambda k: S_rr(k, 1.0))
            else:
                b_u = max(luoi, key=lambda b: do(S_rr("user_dev", b), "user_dev")["nDCG@5"])
                for k in ("user_test",):
                    rows.append(dict(cach=f"A: rerank top{K} muc CAU (b user {b_u:.1f})", tap=k,
                                     **{a: round(v, 4) for a, v in do(S_rr(k, b_u), k).items()}))
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    pd.set_option("display.width", 220)
    print("\n=== 80 cau nguoi dung TEST ===")
    print(df[df.tap == "user_test"].sort_values("nDCG@5", ascending=False)[["cach", "nDCG@5", "P@1", "MRR"]]
          .to_string(index=False))
    print("\n=== cau mo ta TEST (MRR) ===")
    print(df[df.tap != "user_test"].pivot(index="cach", columns="tap", values="MRR").to_string())


if __name__ == "__main__":
    main()

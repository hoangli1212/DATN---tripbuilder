# -*- coding: utf-8 -*-
"""
CHON CAU HINH HUONG 2 CHO UNG DUNG, do TRONG DUNG BOI CANH APP: 156 dia diem ung_dung/dia_diem_ba_vung.csv, 121 cau
nguoi dung that (cau_hoi_nguoi_dung_ba_vung.json: chon tren 41 cau DEV, bao cao 80 cau TEST), cau duoc tach VE va lay max
nhu app_vn.diem_cosine, z-score trong cac dia diem cung vung.

Tai lieu dia diem (chi cau tap TRAIN -> khong ro ri):
  D3v  ban app hien tai: "ten. Loai: nhom." + <= 40 cau TRAIN bo 3 vung (tour + Wikipedia + iVIVU + bao + review)
  Dtq  cau TRAIN bo toan quoc + Wikipedia (qua ung_dung/anh_xa_toan_quoc.csv; diem khong noi duoc dung D3v)
  Dgop gop ca hai (bo trung, <= 60 cau)
Mo hinh: A = models/nhung_phobert_ba_vung_v2 (app hien tai), C = models/nhung_phobert_toan_quoc_C.
Cach: 1 vector / dia diem (tai lieu noi lai, <= 2000 ky tu) hoac nhieu vector (max theo cau).
Diem = wA z(A) + wC z(C) + wT z(TF-IDF), luoi buoc 0,1 (tong 1) chon tren DEV; + tuy chon xep hang lai top 15 bang
bge-reranker-v2-m3 (b chon tren DEV). Cau hinh app hien tai (A, D3v, 1 vector, a = 0,7, reranker b = 0,8) chay lai lam moc.
Ra: results/cosine_app_cau_hinh.csv + .md
CHAY:  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\chon_cau_hinh_app.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import gc
import itertools
import json
import os
import re
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

from tour_cosine import chuan_bi
import train_toan_quoc as TT

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(HERE, "results", "cosine_app_cau_hinh")
MH = {"A": TT.V2, "C": os.path.join(HERE, "models", "nhung_phobert_toan_quoc_C")}
RERANKER, RR_K = "BAAI/bge-reranker-v2-m3", 15


def tach_ve(cau):
    """giong app_vn.diem_cosine: ca cau + cac ve >= 3 tu."""
    return [cau] + [x.strip() for x in re.split(r"[,;.]| và | với | rồi | cùng | va | voi | roi | cung ", cau)
                    if len(x.split()) >= 3]


def tai_lieu_cac_ban(app):
    q = pd.read_json(os.path.join(HERE, "du_lieu_train", "ba_vung", "ba_vung-cau-hoi-tat-ca.jsonl"), lines=True)
    dd = pd.read_csv(os.path.join(HERE, "du_lieu_train", "ba_vung", "ba_vung-dia-diem.csv"), encoding="utf-8-sig")
    clus_cua = dict(zip(zip(dd.ten, dd.vung), dd.clus))
    cau3 = q[q.tap == "train"].groupby("clus").cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
    tq = TT.DuLieu()
    ax = pd.read_csv(os.path.join(HERE, "ung_dung", "anh_xa_toan_quoc.csv"), encoding="utf-8-sig").sort_values("chi_so_app")
    assert ax.ten.tolist() == app.ten.tolist()
    vt = {c: i for i, c in enumerate(tq.ten)}
    D = {"D3v": [], "Dtq": [], "Dgop": []}
    for r, ma in zip(app.itertuples(), ax.ma_dd):
        dau = f"{r.ten}. Loại: {r.nhom}."
        c3 = cau3.get(clus_cua[(r.ten, r.vung)], [])[:40]
        ctq = tq.tai_lieu[vt[ma]][1:41] if ma >= 0 else c3
        D["D3v"].append([dau] + c3)
        D["Dtq"].append([dau] + list(ctq))
        D["Dgop"].append([dau] + list(dict.fromkeys(list(c3) + list(ctq)))[:60])
    return D


def main():
    from sentence_transformers import SentenceTransformer, CrossEncoder
    t0 = time.time()
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_ba_vung.csv"), encoding="utf-8").fillna("")
    vung, ten = app.vung.to_numpy(), app.ten.to_numpy()
    u = json.load(open(os.path.join(HERE, "du_lieu_train", "ba_vung", "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
    U = {k: [c for c in u if c["tap"] == k] for k in ("dev", "test")}
    D = tai_lieu_cac_ban(app)
    print(f"{len(app)} dia diem | cau dev {len(U['dev'])} / test {len(U['test'])} | so cau TB moi dia diem: "
          + ", ".join(f"{k} {np.mean([len(d) - 1 for d in v]):.1f}" for k, v in D.items()), flush=True)

    def gop_ve(fn):
        """diem tho (cau x dia diem) = max theo ve cua cau."""
        return {k: np.stack([fn(tach_ve(c["cau"])).max(0) for c in U[k]]) for k in U}

    # ---------------- diem tho: mo hinh x tai lieu x cach; TF-IDF x tai lieu
    S = {}
    for m_ten, duong in MH.items():
        m = SentenceTransformer(duong, device="cuda")
        m.max_seq_length = 256
        enc = lambda xs, q: m.encode(chuan_bi("phobert", xs, q), batch_size=32, normalize_embeddings=True,
                                     convert_to_numpy=True, show_progress_bar=False)
        for d_ten, docs in D.items():
            E1 = enc([" ".join(d)[:2000] for d in docs], False)
            phang = [c for d in docs for c in d]
            E = enc(phang, False)
            bd = np.r_[0, np.cumsum([len(d) for d in docs])]
            S[(m_ten, d_ten, "1 vector")] = gop_ve(lambda ve: enc(ve, True) @ E1.T)

            def nhieu(ve, E=E, bd=bd, n=len(docs)):
                M = enc(ve, True) @ E.T
                return np.stack([M[:, bd[j]:bd[j + 1]].max(1) for j in range(n)], 1)
            S[(m_ten, d_ten, "nhieu vector")] = gop_ve(nhieu)
        del m
        gc.collect()
        torch.cuda.empty_cache()
        print(f"  ma hoa {m_ten} xong ({time.time() - t0:.0f}s)", flush=True)
    for d_ten, docs in D.items():
        txt = [" ".join(d)[:2000] for d in docs]
        tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(txt)
        X = tf.transform(txt)
        S[("TF-IDF", d_ten, "")] = gop_ve(lambda ve: (tf.transform(ve) @ X.T).toarray())

    # ---------------- danh gia: z trong vung, nDCG@5 / P@1 / MRR
    mask = {k: [vung == c["vung"] for c in U[k]] for k in U}

    def z(M, k):
        out = np.full_like(M, -np.inf, dtype=float)
        for i, m_ in enumerate(mask[k]):
            x = M[i, m_]
            out[i, m_] = (x - x.mean()) / (x.std() + 1e-9)
        return out

    Z = {key: {k: z(v[k], k) for k in U} for key, v in S.items()}

    def dg(Sc, k):
        kq = []
        for i, c in enumerate(U[k]):
            tt = np.where(mask[k][i])[0]
            tt = tt[np.argsort(-Sc[i, tt])]
            dung = [ten[t] in c["phu_hop"] for t in tt]
            dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
            idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
            kq.append((dung[0], dcg / idcg, next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
        a = np.array(kq, float).mean(0)
        return {"nDCG@5": a[1], "P@1": a[0], "MRR": a[2]}

    ce = CrossEncoder(RERANKER, max_length=512, device="cuda", automodel_args={"torch_dtype": torch.float16})
    cache_ce = {}

    def xep_lai(Sc, k, docs_ten, b):
        if b == 0:
            return Sc
        out = Sc.copy()
        for i, c in enumerate(U[k]):
            tt = np.where(mask[k][i])[0]
            top = tt[np.argsort(-Sc[i, tt])][:RR_K]
            moi = [j for j in top if (k, i, docs_ten, j) not in cache_ce]
            if moi:
                d = ce.predict([(c["cau"], " ".join(D[docs_ten][j])[:2000]) for j in moi], batch_size=8, show_progress_bar=False)
                cache_ce.update({(k, i, docs_ten, j): float(x) for j, x in zip(moi, d)})
            rr = np.array([cache_ce[(k, i, docs_ten, j)] for j in top])
            zt = lambda x: (x - x.mean()) / (x.std() + 1e-9)
            kh = b * zt(rr) + (1 - b) * zt(Sc[i, top])
            out[i, top[np.argsort(-kh)]] = np.sort(Sc[i, top])[::-1]
        return out

    rows = []

    def ghi(ten_ch, w, b, ham):
        r = dict(cau_hinh=ten_ch, trong_so=w, reranker_b=b)
        for k in U:
            for cs, v in dg(ham(k), k).items():
                r[f"{cs}_{k}"] = round(float(v), 4)
        rows.append(r)
        print(f"  {ten_ch:<40} w={w} b={b}: dev {r['nDCG@5_dev']:.3f} | test {r['nDCG@5_test']:.3f}", flush=True)
        return r

    # moc: cau hinh app hien tai (co dinh, khong chon lai)
    ghi("APP HIEN TAI: A 1 vector D3v + TF-IDF", (0.7, 0.0, 0.3), 0.8,
        lambda k: xep_lai(0.7 * Z[("A", "D3v", "1 vector")][k] + 0.3 * Z[("TF-IDF", "D3v", "")][k], k, "D3v", 0.8))
    luoi = [(a, c, round(1 - a - c, 1)) for a, c in itertools.product(np.round(np.arange(0, 1.01, 0.1), 1), repeat=2)
            if a + c <= 1.0001]
    tot = []
    for d_ten in D:
        for cach in ("1 vector", "nhieu vector"):
            ket = lambda w, k: w[0] * Z[("A", d_ten, cach)][k] + w[1] * Z[("C", d_ten, cach)][k] + w[2] * Z[("TF-IDF", d_ten, "")][k]
            w = max(luoi, key=lambda w: dg(ket(w, "dev"), "dev")["nDCG@5"])
            r0 = ghi(f"{cach}, {d_ten}", w, 0.0, lambda k: ket(w, k))
            b = max(np.round(np.arange(0, 1.01, 0.2), 1), key=lambda b: dg(xep_lai(ket(w, "dev"), "dev", d_ten, b), "dev")["nDCG@5"])
            r1 = ghi(f"{cach}, {d_ten} + reranker", w, float(b), lambda k: xep_lai(ket(w, k), k, d_ten, b)) if b > 0 else r0
            tot += [r0, r1]
    R = pd.DataFrame(rows).drop_duplicates(["cau_hinh", "trong_so", "reranker_b"])
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    chon = max(tot, key=lambda r: (r["nDCG@5_dev"], -r["reranker_b"]))
    md = ["# Chọn cấu hình hướng 2 cho ứng dụng (đo trong bối cảnh app)", "",
          f"{len(app)} địa điểm app, câu tách vế như app; trọng số và b chọn trên {len(U['dev'])} câu dev, báo cáo {len(U['test'])} câu test.", "",
          R.to_string(index=False), "", f"**Chọn theo dev:** {chon['cau_hinh']}, w(A, C, TF-IDF) = {chon['trong_so']}, "
          f"b = {chon['reranker_b']} → test nDCG@5 {chon['nDCG@5_test']:.3f}", ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

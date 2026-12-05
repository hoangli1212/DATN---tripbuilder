# -*- coding: utf-8 -*-
"""
CHUYEN APP SANG e5 TINH CHINH (models/nhung_v3_e5_toan_quoc) - DO TRONG DUNG BOI CANH APP truoc khi doi (17/11/2026).
Cau hinh app: 156 dia diem ung_dung/dia_diem_ba_vung.csv, tai lieu D3v ("ten. Loai: nhom." + <= 40 cau TRAIN 3 vung),
1 VECTOR / dia diem, cau tach ve nhu app (max theo ve), diem = a z(cos) + (1 - a) z(TF-IDF), roi xep hang lai top 15
bang bge-reranker-v2-m3 voi trong so b.
QUY TAC: a (buoc 0,1) va b (0 / 0,2 / ... / 1) chon tren 41 cau DEV nguoi that, cho TUNG mo hinh (A va e5-tq) cung luoi.
Bao cao test 80 cau (CHUA DO SACH - tap test da dung o cac vong truoc). App hien tai (A, a = 0,7, b = 0,8) chay lai lam moc.
Ra: results/cosine_app_e5.md + models/cau_hinh_app_e5.json (a, b chon cho e5 -> tao_vector_ung_dung.py dung).
CHAY (venv_sthgcn):  python train/huong2_cosine/chon_cau_hinh_e5_app.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import gc
import json
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

from tour_cosine import chuan_bi
import chon_cau_hinh_app as CA

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MH = {"A": (os.path.join(HERE, "models", "nhung_phobert_ba_vung_v2"), "phobert"),
      "e5-tq": (os.path.join(HERE, "models", "nhung_v3_e5_toan_quoc"), "e5")}
SO_LAN, SEED = 2000, 0


def main():
    from sentence_transformers import SentenceTransformer, CrossEncoder
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_ba_vung.csv"), encoding="utf-8").fillna("")
    vung, ten = app.vung.to_numpy(), app.ten.to_numpy()
    u = json.load(open(os.path.join(HERE, "du_lieu_train", "ba_vung", "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
    U = {k: [c for c in u if c["tap"] == k] for k in ("dev", "test")}
    docs = CA.tai_lieu_cac_ban(app)["D3v"]
    txt = [" ".join(d)[:2000] for d in docs]
    gop = lambda fn: {k: np.stack([fn(CA.tach_ve(c["cau"])).max(0) for c in U[k]]) for k in U}
    S = {}
    for t, (duong, kieu) in MH.items():
        m = SentenceTransformer(duong, device="cuda")
        m.max_seq_length = 256
        enc = lambda xs, q: m.encode(chuan_bi(kieu, xs, q), batch_size=32, normalize_embeddings=True,
                                     convert_to_numpy=True, show_progress_bar=False)
        E1 = enc(txt, False)
        S[t] = gop(lambda ve: enc(ve, True) @ E1.T)
        del m
        gc.collect()
        torch.cuda.empty_cache()
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(txt)
    X = tf.transform(txt)
    S["TF-IDF"] = gop(lambda ve: (tf.transform(ve) @ X.T).toarray())
    mask = {k: [vung == c["vung"] for c in U[k]] for k in U}

    def z(M, k):
        out = np.full_like(M, -np.inf, dtype=float)
        for i, m_ in enumerate(mask[k]):
            x = M[i, m_]
            out[i, m_] = (x - x.mean()) / (x.std() + 1e-9)
        return out

    Z = {t: {k: z(v[k], k) for k in U} for t, v in S.items()}

    def tung_cau(Sc, k):
        out = []
        for i, c in enumerate(U[k]):
            tt = np.where(mask[k][i])[0]
            tt = tt[np.argsort(-Sc[i, tt])]
            dung = [ten[x] in c["phu_hop"] for x in tt]
            dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
            idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
            out.append((dcg / idcg, float(dung[0]), next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
        return np.array(out)

    ce = CrossEncoder(CA.RERANKER, max_length=512, device="cuda", automodel_args={"torch_dtype": torch.float16})
    cache = {}

    def xep_lai(Sc, k, b):
        if b == 0:
            return Sc
        out = Sc.copy()
        for i, c in enumerate(U[k]):
            tt = np.where(mask[k][i])[0]
            top = tt[np.argsort(-Sc[i, tt])][:CA.RR_K]
            moi = [j for j in top if (k, i, j) not in cache]
            if moi:
                d = ce.predict([(c["cau"], txt[j]) for j in moi], batch_size=8, show_progress_bar=False)
                cache.update({(k, i, j): float(x) for j, x in zip(moi, d)})
            rr = np.array([cache[(k, i, j)] for j in top])
            zt = lambda x: (x - x.mean()) / (x.std() + 1e-9)
            kh = b * zt(rr) + (1 - b) * zt(Sc[i, top])
            out[i, top[np.argsort(-kh)]] = np.sort(Sc[i, top])[::-1]
        return out

    diem = lambda t, a, b, k: xep_lai(a * Z[t][k] + (1 - a) * Z["TF-IDF"][k], k, b)
    luoi_a, luoi_b = np.round(np.arange(0, 1.01, 0.1), 1), np.round(np.arange(0, 1.01, 0.2), 1)
    kq, chon = {}, {}
    for t in MH:
        a = max(luoi_a, key=lambda a: tung_cau(diem(t, a, 0.0, "dev"), "dev")[:, 0].mean())
        b = max(luoi_b, key=lambda b: (tung_cau(diem(t, a, b, "dev"), "dev")[:, 0].mean(), -b))
        chon[t] = (float(a), float(b))
        for nhan, (aa, bb) in {f"{t} (a={a}, b={b}, chọn trên dev)": (a, b), f"{t} không reranker (a={a})": (a, 0.0)}.items():
            kq[nhan] = {k: tung_cau(diem(t, aa, bb, k), k) for k in U}
    kq["A – cấu hình app hiện tại (a=0,7, b=0,8)"] = {k: tung_cau(diem("A", 0.7, 0.8, k), k) for k in U}
    kq["Chỉ TF-IDF"] = {k: tung_cau(Z["TF-IDF"][k], k) for k in U}
    goc = kq["A – cấu hình app hiện tại (a=0,7, b=0,8)"]["test"][:, 0]
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(goc), (SO_LAN, len(goc)))
    rows = []
    for nhan, v in kq.items():
        d = v["test"][:, 0] - goc
        bs = d[idx].mean(1)
        rows.append({"cấu hình": nhan, "nDCG@5 dev": round(v["dev"][:, 0].mean(), 4), "nDCG@5 test": round(v["test"][:, 0].mean(), 4),
                     "P@1 test": round(v["test"][:, 1].mean(), 4), "MRR test": round(v["test"][:, 2].mean(), 4),
                     "Δ test so với app": f"{d.mean():+.4f} [{np.percentile(bs, 2.5):+.4f}; {np.percentile(bs, 97.5):+.4f}]"})
    R = pd.DataFrame(rows)
    print(R.to_string(index=False))
    a5, b5 = chon["e5-tq"]
    json.dump({"mo_hinh": MH["e5-tq"][0], "kieu": "e5", "a_lai": a5, "rr_b": b5, "rr_k": CA.RR_K, "reranker": CA.RERANKER},
              open(os.path.join(HERE, "models", "cau_hinh_app_e5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = ["# Chuyển app sang e5 tinh chỉnh: đo trong đúng cấu hình app (CHƯA ĐO SẠCH)", "",
          f"156 địa điểm 3 vùng, 1 vector / địa điểm (tài liệu D3v), câu tách vế như app, + TF-IDF, + bge-reranker top {CA.RR_K}. "
          f"a, b chọn trên {len(U['dev'])} câu dev cho từng mô hình; test {len(U['test'])} câu người thật (đã dùng ở các vòng trước "
          "→ chưa đo sạch). Δ: bootstrap ghép cặp 2.000 lần so với cấu hình app hiện tại.", "",
          R.to_markdown(index=False), "", f"Cấu hình e5 ghi vào `models/cau_hinh_app_e5.json`: a = {a5}, b = {b5}.", ""]
    open(os.path.join(HERE, "results", "cosine_app_e5.md"), "w", encoding="utf-8").write("\n".join(md))
    print("ghi results/cosine_app_e5.md")


if __name__ == "__main__":
    main()

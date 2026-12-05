# -*- coding: utf-8 -*-
"""
HUONG 2 - DANH GIA TREN CAU KIEU NGUOI DUNG + TAO VECTOR CHO UNG DUNG (chay trong venv_sthgcn).

1. Tai lieu cho moi DIA DIEM CUA UNG DUNG (dia_diem_vn.csv + dia_diem_vn_tu_dong.csv): ten + loai + ghi chu + cac cau mo
   ta trong tour (tai_lieu_dia_diem.jsonl, chi tu tour TRAIN) cua cac ma dia diem (clus) tuong ung.
2. 40 cau kieu nguoi dung (du_lieu_train/tour_vn/cau_hoi_nguoi_dung.json, 10 vung, nhan dia diem phu hop do tac gia gan):
   xep hang dia diem CUNG VUNG theo cosine -> P@1, P@3, Recall@5, nDCG@5, MRR; so TF-IDF / e5 / PhoBERT (dung nguyen
   va tinh chinh).
3. Luu vector tai lieu cua mo hinh tot nhat (theo nDCG@5) -> ung_dung/vector_dia_diem.npz (de ung dung tinh cosine voi
   cau nguoi dung nhap qua may chu nhung_cau_server.py).

CHAY (tu thu muc tripbuilder):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe tour_cosine_cau.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

from tour_cosine import MO_HINH, chuan_bi

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
UD = os.path.join(HERE, "ung_dung")


def tai_lieu_ung_dung():
    tl = pd.read_json(os.path.join(HERE, "du_lieu_train", "tour_vn", "tai_lieu_dia_diem.jsonl"), lines=True).set_index("clus")
    dd = pd.concat([pd.read_csv(os.path.join(UD, f), dtype=str).fillna("") for f in
                    ["dia_diem_vn.csv", "dia_diem_vn_tu_dong.csv"]], ignore_index=True)
    docs = []
    for r in dd.itertuples():
        cau = []
        for c in [int(x) for x in r.clus.split(";") if x.strip()]:
            if c in tl.index:
                t = tl.at[c, "tai_lieu"]
                cau.append(t.split(". ", 3)[-1] if t.count(". ") >= 3 else "")
        ghi = r.ghi_chu if "ước lượng" not in r.ghi_chu and "kiểm tra" not in r.ghi_chu else ""
        docs.append(f"{r.ten}. Loại: {r.nhom}. {ghi} " + " ".join(cau)[:1800])
    dd["tai_lieu"] = docs
    return dd


def chi_so(S, dd, ds_cau):
    kq = []
    for i, c in enumerate(ds_cau):
        idx = np.where(dd["vung"].to_numpy() == c["vung"])[0]
        thu_tu = idx[np.argsort(-S[i, idx])]
        ten = dd["ten"].to_numpy()[thu_tu].tolist()
        dung = [t in c["phu_hop"] for t in ten]
        rr = next((1 / (k + 1) for k, d in enumerate(dung) if d), 0.0)
        dcg = sum(d / np.log2(k + 2) for k, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(k + 2) for k in range(min(5, len(c["phu_hop"]))))
        kq.append(dict(P1=dung[0], P3=np.mean(dung[:3]), R5=sum(dung[:5]) / len(c["phu_hop"]), nDCG5=dcg / idcg, MRR=rr,
                       top3=" | ".join(ten[:3])))
    return pd.DataFrame(kq)


def main():
    dd = tai_lieu_ung_dung()
    ds = json.load(open(os.path.join(HERE, "du_lieu_train", "tour_vn", "cau_hoi_nguoi_dung.json"), encoding="utf-8"))
    thieu = [p for c in ds for p in c["phu_hop"] if p not in set(dd["ten"])]
    assert not thieu, f"ten khong co trong ung dung: {thieu}"
    cau = [c["cau"] for c in ds]
    rows, vector = [], {}
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(dd["tai_lieu"])
    S = (vec.transform(cau) @ vec.transform(dd["tai_lieu"]).T).toarray()
    rows.append(("TF-IDF + cosine", chi_so(S, dd, ds)))
    from sentence_transformers import SentenceTransformer
    for ten, ma in MO_HINH.items():
        for nhan, duong in [("dùng nguyên", ma), ("tinh chỉnh trên tour", os.path.join(HERE, "models", f"nhung_{ten}"))]:
            if not os.path.exists(duong) and nhan != "dùng nguyên":
                continue
            m = SentenceTransformer(duong, device="cuda" if torch.cuda.is_available() else "cpu")
            m.max_seq_length = 256
            a = m.encode(chuan_bi(ten, cau, True), normalize_embeddings=True)
            b = m.encode(chuan_bi(ten, dd["tai_lieu"].tolist(), False), normalize_embeddings=True, batch_size=32)
            rows.append((f"{ten} ({nhan})", chi_so(a @ b.T, dd, ds)))
            vector[f"{ten} ({nhan})"] = (b, duong, ten)
            del m
            torch.cuda.empty_cache()
    bang = pd.DataFrame([dict(phuong_phap=n, **k[["P1", "P3", "R5", "nDCG5", "MRR"]].mean().round(3).to_dict())
                         for n, k in rows])
    print(bang.to_string(index=False))
    bang.to_csv(os.path.join(HERE, "results", "cosine_cau_nguoi_dung.csv"), index=False, encoding="utf-8-sig")
    tot = bang.iloc[bang["nDCG5"].iloc[1:].idxmax()]["phuong_phap"] if len(bang) > 1 else None
    if tot:
        b, duong, ten = vector[tot]
        np.savez(os.path.join(UD, "vector_dia_diem.npz"), vec=b.astype(np.float32), ten=dd["ten"].to_numpy(), tai_lieu=dd["tai_lieu"].to_numpy(),
                 vung=dd["vung"].to_numpy(), mo_hinh=duong, kieu=ten)
        print(f"\nMo hinh tot nhat (nDCG@5): {tot} -> luu ung_dung/vector_dia_diem.npz")
        k = dict(rows)[tot]
        for c, t in zip(ds[:12], k["top3"][:12]):
            print(f"  [{c['vung']}] {c['cau'][:60]} -> {t}")


if __name__ == "__main__":
    main()

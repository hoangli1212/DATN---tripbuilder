# -*- coding: utf-8 -*-
"""
VECTOR DIA DIEM CHO UNG DUNG (3 vung) bang mo hinh TOT NHAT cho cau nguoi dung (colab/train_cosine_colab.ipynb,
PhoBERT bkai tinh chinh 6 epoch tren du_lieu_train_cosine.csv: nDCG@5 0,804; 1 vector / dia diem + TF-IDF a = 0,7
chon tren 41 cau DEV) + XEP HANG LAI top K = 15 bang reranker BAAI/bge-reranker-v2-m3 (ban goc, b = 0,8 chon tren DEV;
nDCG@5 test 0,839 - train/huong2_cosine/thu_mo_hinh_lon.py). Mo hinh cu (C+KS) da luu trong _thung_rac.
Tai lieu dia diem = "ten. Loai: nhom." + toi da 40 cau mo ta TRAIN (giong luc danh gia).
-> ung_dung/vector_dia_diem.npz (vec, ten, vung, tai_lieu, mo_hinh, kieu, a_lai) – may chu nhung_cau_server.py doc
   duong dan mo hinh tu day; app_vn.py doc a_lai.

CHAY (tu thu muc tripbuilder, venv_sthgcn):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\tao_vector_ung_dung.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd

from tour_cosine import chuan_bi

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
# 17/11/2026: CHUYEN SANG e5 TINH CHINH TOAN QUOC + CAU TONG HOP (vong 3, train/huong2_cosine/vong3_tong_hop.py;
# MRR cau tour 33 vung 0,741 so voi 0,696 cua PhoBERT cu). a = 0,7, b = 0,8 chon tren 41 cau dev trong cau hinh app
# (train/huong2_cosine/chon_cau_hinh_e5_app.py -> models/cau_hinh_app_e5.json). Ban PhoBERT cu (nhung_phobert_ba_vung_v2,
# kieu "phobert") sao luu vector tai ung_dung/_sao_luu_phobert_20261117/.
MO_HINH = os.path.join(HERE, "models", "nhung_v3_e5_toan_quoc")
KIEU = "e5"                       # tour_cosine.chuan_bi: tien to "query: " / "passage: "
A_LAI = 0.7
RERANKER, RR_K, RR_B = "BAAI/bge-reranker-v2-m3", 15, 0.8


def main():
    from sentence_transformers import SentenceTransformer
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_ba_vung.csv"), encoding="utf-8").fillna("")
    q = pd.read_json(os.path.join(HERE, "du_lieu_train", "ba_vung", "ba_vung-cau-hoi-tat-ca.jsonl"), lines=True)
    dd = pd.read_csv(os.path.join(HERE, "du_lieu_train", "ba_vung", "ba_vung-dia-diem.csv"), encoding="utf-8-sig")
    clus_cua = dict(zip(zip(dd.ten, dd.vung), dd.clus))
    cau = q[q.tap == "train"].groupby("clus").cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
    tai_lieu = []
    for r in app.itertuples():
        c = clus_cua[(r.ten, r.vung)]
        tai_lieu.append(" ".join([f"{r.ten}. Loại: {r.nhom}."] + cau.get(c, [])[:40])[:2000])
    m = SentenceTransformer(MO_HINH, device="cuda")
    m.max_seq_length = 256
    vec = m.encode(chuan_bi(KIEU, tai_lieu, False), batch_size=16, normalize_embeddings=True,
                   convert_to_numpy=True, show_progress_bar=False)
    np.savez(os.path.join(HERE, "ung_dung", "vector_dia_diem.npz"), vec=vec.astype(np.float32),
             ten=np.array(app.ten), vung=np.array(app.vung), tai_lieu=np.array(tai_lieu, dtype=object),
             mo_hinh=MO_HINH, kieu=KIEU, a_lai=A_LAI, reranker=RERANKER, rr_k=RR_K, rr_b=RR_B)
    print(f"vector_dia_diem.npz: {vec.shape} | mo hinh {os.path.basename(MO_HINH)} | a = {A_LAI} | "
          f"reranker {RERANKER} top {RR_K}, b = {RR_B} | "
          f"dia diem co cau mo ta: {sum(clus_cua[(t, v)] in cau for t, v in zip(app.ten, app.vung))}/{len(app)}")


def toan_quoc():
    """APP TOAN QUOC -> ung_dung/vector_dia_diem_toan_quoc.npz (theo thu tu ung_dung/dia_diem_app_toan_quoc.csv).
    156 diem 3 vung: GIU NGUYEN vector + tai lieu cua vector_dia_diem.npz (cung mo hinh) -> huong 2 o 3 vung khong doi.
    Diem moi: "ten. Loai: nhom." + toi da 40 cau mo ta tap TRAIN (A) cua du_lieu_train/toan_quoc/cau_mo_ta.jsonl (cung cach
    dung tai lieu nhu 3 vung; KHONG dung cau val / test)."""
    from sentence_transformers import SentenceTransformer
    cu = dict(np.load(os.path.join(HERE, "ung_dung", "vector_dia_diem.npz"), allow_pickle=True))
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8").fillna("")
    nb = len(cu["vec"])
    assert app.ten[:nb].tolist() == list(cu["ten"]), "156 diem dau phai trung vector_dia_diem.npz"
    q = pd.read_json(os.path.join(HERE, "du_lieu_train", "toan_quoc", "cau_mo_ta.jsonl"), lines=True)
    cau = q[q.tap == "train"].groupby("ma_dd").cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
    moi = app.iloc[nb:]
    tl_moi = [" ".join([f"{r.ten}. Loại: {r.nhom}."] + cau.get(int(r.ma_dd), [])[:40])[:2000] for r in moi.itertuples()]
    m = SentenceTransformer(str(cu["mo_hinh"]), device="cuda")
    m.max_seq_length = 256
    vec = m.encode(chuan_bi(str(cu["kieu"]), tl_moi, False), batch_size=16, normalize_embeddings=True,
                   convert_to_numpy=True, show_progress_bar=False)
    out = dict(cu, vec=np.vstack([cu["vec"], vec.astype(np.float32)]), ten=np.array(app.ten), vung=np.array(app.vung),
               tai_lieu=np.array(list(cu["tai_lieu"]) + tl_moi, dtype=object))
    np.savez(os.path.join(HERE, "ung_dung", "vector_dia_diem_toan_quoc.npz"), **out)
    co = sum(int(r.ma_dd) in cau for r in moi.itertuples())
    print(f"vector_dia_diem_toan_quoc.npz: {out['vec'].shape} | {nb} diem giu nguyen + {len(moi)} diem moi "
          f"({co} co cau mo ta train, {len(moi) - co} chi co ten + loai)")


def mo_rong():
    """DANH MUC MO RONG (xu_ly/them_dia_diem_mo_rong.py) -> ung_dung/vector_dia_diem_mo_rong.npz: 818 diem cu GIU NGUYEN
    vector + tai lieu cua vector_dia_diem_toan_quoc.npz; diem moi tu nguon mo: "ten. Loai: nhom." (chua co cau mo ta tour)
    ma hoa bang cung mo hinh -> ca nhan hoa / tim theo cau dung duoc cho diem moi."""
    from sentence_transformers import SentenceTransformer
    cu = dict(np.load(os.path.join(HERE, "ung_dung", "vector_dia_diem_toan_quoc.npz"), allow_pickle=True))
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_mo_rong.csv"), encoding="utf-8", dtype=str).fillna("")
    nb = len(cu["vec"])
    assert app.ten[:nb].tolist() == list(cu["ten"]), "818 diem dau phai trung vector_dia_diem_toan_quoc.npz"
    moi = app.iloc[nb:]
    tl_moi = [f"{r.ten}. Loại: {r.nhom}." for r in moi.itertuples()]
    m = SentenceTransformer(str(cu["mo_hinh"]), device="cuda")
    m.max_seq_length = 256
    vec = m.encode(chuan_bi(str(cu["kieu"]), tl_moi, False), batch_size=32, normalize_embeddings=True,
                   convert_to_numpy=True, show_progress_bar=False)
    out = dict(cu, vec=np.vstack([cu["vec"], vec.astype(np.float32)]), ten=np.array(app.ten), vung=np.array(app.vung),
               tai_lieu=np.array(list(cu["tai_lieu"]) + tl_moi, dtype=object))
    np.savez(os.path.join(HERE, "ung_dung", "vector_dia_diem_mo_rong.npz"), **out)
    print(f"vector_dia_diem_mo_rong.npz: {out['vec'].shape} | {nb} diem giu nguyen + {len(moi)} diem tu nguon mo")


if __name__ == "__main__":
    mo_rong() if "--mo-rong" in _sys.argv else toan_quoc() if "--toan-quoc" in _sys.argv else main()

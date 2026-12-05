# -*- coding: utf-8 -*-
"""
HUONG 2 - NANG CAP DO CHINH XAC SO KHOP CAU <-> DIA DIEM (PhoBERT bi-encoder), chay trong venv_sthgcn (GPU).

Cac buoc (chay rieng tung buoc, ket qua ghi them vao results/cosine_v2.csv):
  --buoc 1  NHIEU VECTOR / DIA DIEM: ma hoa TUNG CAU mo ta (va dong tieu de "ten. Loai") thay vi 1 tai lieu dai bi cat o
            256 token; diem dia diem = max (hoac TB top-3) cosine voi cac cau cua no.          [khong huan luyen]
  --buoc 2  TIM KIEM LAI: a * z(cosine PhoBERT) + (1 - a) * z(cosine TF-IDF), a chon tren tap DEV.   [khong huan luyen]
  --buoc 3  HUAN LUYEN LAI voi: du lieu SACH (bo cau diem hen / gio / gia / nghi dem..., bo cau trung),
  --buoc 4  + MAU AM KHO (dia diem CUNG VUNG, CUNG LOAI) va lo hieu dung lon (CachedMultipleNegativesRankingLoss),
  --buoc 5  + nhieu epoch / 2 muc learning rate, DUNG SOM theo MRR tap val (cau tour val).
  --buoc 6  + CAU HOI GIA LAP KIEU NGUOI DUNG sinh tu cau mo ta ("muon xem ...", ban khong dau).
  --buoc 7  XEP HANG LAI bang CROSS-ENCODER PhoBERT (top-10 cua bi-encoder tot nhat).

Danh gia (cung vung, nhu trong ung dung):
  tour_test : 1.143 cau mo ta that trong tour TEST, da che ten (MRR, R@1)
  user_dev  : 40 cau kieu nguoi dung (cau_hoi_nguoi_dung.json)       -> CHON tham so (a, bien the)
  user_test : 80 cau kieu nguoi dung MOI (cau_hoi_nguoi_dung_test.json) -> BAO CAO

CHAY (tu thu muc tripbuilder):
    ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe tour_cosine_v2.py --buoc 1
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import argparse
import gc
import json
import os
import random
import re
import time
import unicodedata

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

from tour_cosine import chuan_bi, dat_seed
from tour_cosine_cau import tai_lieu_ung_dung

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
D = os.path.join(HERE, "du_lieu_train", "tour_vn")
OUT = os.path.join(HERE, "results", "cosine_v2.csv")
PHOBERT_GOC = "bkai-foundation-models/vietnamese-bi-encoder"
PHOBERT_V1 = os.path.join(HERE, "models", "nhung_phobert")          # ban tinh chinh lan dau
BGE = "BAAI/bge-m3"                                                   # buoc 8: mo hinh nen lon hon (XLM-R large, 568M)
KIEU = "phobert"                                                      # cach chuan bi van ban: phobert (tach tu pyvi) / bge (giu nguyen)
NHIEU = re.compile(r"đón quý khách|đón khách|tập trung|sân bay|chuyến bay|làm thủ tục|nhận phòng|trả phòng|nghỉ đêm|"
                   r"khách sạn|ăn sáng|ăn trưa|ăn tối|bữa sáng|bữa trưa|bữa tối|dùng bữa|giá vé|chi phí|tự túc|"
                   r"\d{1,2}[:h]\d{2}|\d{1,2}h\b|vnđ|đồng/|hướng dẫn viên|hdv|xe đưa|xe đón|điểm hẹn|kết thúc", re.I)


# ======================================================================= du lieu
def bo_dau(s):
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def lam_sach(cau_goc):
    """Bo cau nhieu (diem hen, gio, an uong, khach san...) + bo cau trung (chuan hoa 80 ky tu dau)."""
    out, da = [], set()
    for c in cau_goc:
        k = re.sub(r"\W+", "", c.lower())[:80]
        if NHIEU.search(c) or k in da or len(c) < 25:
            continue
        da.add(k)
        out.append(c)
    return out


class DuLieu:
    def __init__(self, sach=False):
        tl = pd.read_json(os.path.join(D, "tai_lieu_dia_diem.jsonl"), lines=True)
        q = pd.read_json(os.path.join(D, "cau_hoi.jsonl"), lines=True)
        cau_train = q[q.tap == "train"].groupby("clus")["cau_goc"].apply(list)
        self.cau = {}                                              # clus -> cac cau mo ta (tour TRAIN)
        for c, ds in cau_train.items():
            ds = list(dict.fromkeys(ds))
            self.cau[int(c)] = lam_sach(ds) if sach else ds
        tl = tl[tl["clus"].isin([c for c, v in self.cau.items() if v])].reset_index(drop=True)
        self.tl = tl
        self.q = q
        meta = tl.set_index("clus")
        # ---- ung vien tour (663 dia diem): tieu de + cac cau
        self.tour_ten = tl["clus"].tolist()
        self.tour_vung = tl["vung"].fillna("").to_numpy()
        self.tour_cau = [[f"{meta.at[c, 'ten']}. Loại: {meta.at[c, 'nhom']}."] + self.cau[c][:40] for c in self.tour_ten]
        vung_cua = dict(zip(tl["clus"], tl["vung"].fillna("")))
        x = q[(q.tap == "test") & q["clus"].isin(set(self.tour_ten))].drop_duplicates(["clus", "cau_che"])
        self.tt_q, self.tt_clus = x["cau_che"].tolist(), x["clus"].to_numpy()
        self.tt_vung = np.array([vung_cua[c] for c in self.tt_clus])
        x = q[(q.tap == "val") & q["clus"].isin(set(self.tour_ten))].drop_duplicates(["clus", "cau_che"])
        self.tv_q, self.tv_clus = x["cau_che"].tolist(), x["clus"].to_numpy()
        self.tv_vung = np.array([vung_cua[c] for c in self.tv_clus])
        # ---- ung vien ung dung (dia diem cua app): tieu de (ten, loai, ghi chu) + cau tour cua cac clus
        dd = tai_lieu_ung_dung()
        self.dd = dd
        self.app_cau = []
        for r in dd.itertuples():
            ghi = r.ghi_chu if "ước lượng" not in r.ghi_chu and "kiểm tra" not in r.ghi_chu else ""
            ds = [f"{r.ten}. Loại: {r.nhom}. {ghi}".strip()]
            for c in [int(v) for v in r.clus.split(";") if v.strip()]:
                ds += self.cau.get(c, [])[:20]
            self.app_cau.append(ds[:40])
        self.user = {k: json.load(open(os.path.join(D, f), encoding="utf-8")) for k, f in
                     [("user_dev", "cau_hoi_nguoi_dung.json"), ("user_test", "cau_hoi_nguoi_dung_test.json")]}


# ======================================================================= ma hoa + diem
def ma_hoa(model, xs, la_cau_hoi, ten=None, bs=64):
    return model.encode(chuan_bi(ten or KIEU, xs, la_cau_hoi), batch_size=bs, normalize_embeddings=True,
                        convert_to_numpy=True, show_progress_bar=False)


def diem_nhieu_vector(Q, ds_cau, model, gom="max"):
    """Q: vector cau hoi; ds_cau: list (moi ung vien 1 list cau). Tra ma tran (cau hoi x ung vien)."""
    phang = [c for ds in ds_cau for c in ds]
    chu = np.repeat(np.arange(len(ds_cau)), [len(ds) for ds in ds_cau])
    E = ma_hoa(model, phang, False, bs=32)
    S = Q @ E.T
    out = np.full((len(Q), len(ds_cau)), -1.0, dtype=np.float32)
    bd = np.r_[0, np.cumsum([len(ds) for ds in ds_cau])]
    for j in range(len(ds_cau)):
        s = S[:, bd[j]:bd[j + 1]]
        out[:, j] = s.max(1) if gom == "max" else np.sort(s, 1)[:, -3:].mean(1)
    return out


def diem_tfidf(cau_hoi, ds_cau, tf=None):
    docs = [" ".join(ds) for ds in ds_cau]
    tf = tf or TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(docs)
    return (tf.transform(cau_hoi) @ tf.transform(docs).T).toarray()


def z(S):
    return (S - S.mean(1, keepdims=True)) / (S.std(1, keepdims=True) + 1e-9)


# ======================================================================= danh gia
def dg_tour(S, dl, kieu="test"):
    qc, qv = (dl.tt_clus, dl.tt_vung) if kieu == "test" else (dl.tv_clus, dl.tv_vung)
    ung = np.array(dl.tour_ten)
    r = []
    for i, c in enumerate(qc):
        s = np.where(dl.tour_vung == qv[i], S[i], -np.inf)
        j = int(np.where(ung == c)[0][0])
        r.append(int((s > s[j]).sum()) + 1)
    r = np.array(r)
    return {"MRR": float((1 / r).mean()), "R@1": float((r == 1).mean()), "R@5": float((r <= 5).mean())}


def dg_user(S, dl, k):
    ds, ten, vung = dl.user[k], dl.dd["ten"].to_numpy(), dl.dd["vung"].to_numpy()
    kq = []
    for i, c in enumerate(ds):
        idx = np.where(vung == c["vung"])[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        kq.append((dung[0], dcg / idcg, next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
    a = np.array(kq, dtype=float).mean(0)
    return {"P@1": float(a[0]), "nDCG@5": float(a[1]), "MRR": float(a[2])}


def ghi(buoc, ten, nhiem_vu, kq):
    row = dict(buoc=buoc, phuong_phap=ten, nhiem_vu=nhiem_vu, **{k: round(v, 4) for k, v in kq.items()})
    df = pd.read_csv(OUT, encoding="utf-8-sig") if os.path.exists(OUT) else pd.DataFrame()
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"  [{buoc}] {ten:<46} {nhiem_vu:<9} " + " ".join(f"{k} {v:.3f}" for k, v in kq.items()), flush=True)


def danh_gia_mo_hinh(buoc, ten, model, dl, gom_ds=("doc", "max", "top3"), lai=True):
    """Danh gia 1 bi-encoder voi cac cach gom diem + tim kiem lai (a chon tren DEV), tren 3 nhiem vu."""
    tf_tour = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join(d) for d in dl.tour_cau])
    tf_app = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join(d) for d in dl.app_cau])
    Qt, Qv = ma_hoa(model, dl.tt_q, True), ma_hoa(model, dl.tv_q, True)
    Qu = {k: ma_hoa(model, [c["cau"] for c in dl.user[k]], True) for k in dl.user}
    Tt, Tv = diem_tfidf(dl.tt_q, dl.tour_cau, tf_tour), diem_tfidf(dl.tv_q, dl.tour_cau, tf_tour)
    Tu = {k: diem_tfidf([c["cau"] for c in dl.user[k]], dl.app_cau, tf_app) for k in dl.user}
    tot = {}
    for gom in gom_ds:
        if gom == "doc":
            dt = [" ".join(d)[:2000] for d in dl.tour_cau]
            da = [" ".join(d)[:2000] for d in dl.app_cau]
            Et, Ea = ma_hoa(model, dt, False, bs=16), ma_hoa(model, da, False, bs=16)
            St, Sv = Qt @ Et.T, Qv @ Et.T
            Su = {k: Qu[k] @ Ea.T for k in Qu}
        else:
            Sall = diem_nhieu_vector(np.vstack([Qt, Qv]), dl.tour_cau, model, gom)
            St, Sv = Sall[:len(Qt)], Sall[len(Qt):]
            Su_all = diem_nhieu_vector(np.vstack(list(Qu.values())), dl.app_cau, model, gom)
            Su = {"user_dev": Su_all[:len(Qu["user_dev"])], "user_test": Su_all[len(Qu["user_dev"]):]}
        nhan = {"doc": "1 vector / địa điểm", "max": "nhiều vector (max)", "top3": "nhiều vector (TB top-3)"}[gom]
        ghi(buoc, f"{ten} – {nhan}", "tour_test", dg_tour(St, dl))
        for k in Su:
            ghi(buoc, f"{ten} – {nhan}", k, dg_user(Su[k], dl, k))
        tot[gom] = (St, Sv, Su)
        if lai:
            # a chon RIENG cho nhiem vu tour (theo tour val) va nguoi dung (theo user_dev)
            a_t = max(np.linspace(0, 1, 11), key=lambda a: dg_tour(a * z(Sv) + (1 - a) * z(Tv), dl, "val")["MRR"])
            a_u = max(np.linspace(0, 1, 11), key=lambda a: dg_user(a * z(Su["user_dev"]) + (1 - a) * z(Tu["user_dev"]),
                                                                   dl, "user_dev")["nDCG@5"])
            ghi(buoc, f"{ten} – {nhan} + TF-IDF (lai, a={a_t:.1f})", "tour_test", dg_tour(a_t * z(St) + (1 - a_t) * z(Tt), dl))
            for k in Su:
                ghi(buoc, f"{ten} – {nhan} + TF-IDF (lai, a={a_u:.1f})", k,
                    dg_user(a_u * z(Su[k]) + (1 - a_u) * z(Tu[k]), dl, k))
    return tot, (Tt, Tv, Tu)


# ======================================================================= huan luyen (buoc 3-6)
def cap_huan_luyen(dl, am_kho=True, gia_lap=False, seed=0):
    """(cau hoi, cau duong) [+ cau am kho cung vung cung loai]. Cau hoi = cau DA CHE TEN (tap TRAIN);
    cau duong = tieu de / 1 cau KHAC cua cung dia diem; am kho = 1 cau cua dia diem khac cung vung, uu tien cung loai."""
    rng = random.Random(seed)
    meta = dl.tl.set_index("clus")
    q = dl.q[(dl.q.tap == "train") & dl.q["clus"].isin(set(dl.tour_ten))].drop_duplicates(["clus", "cau_che"])
    if dl.cau is not None:
        q = q[q["cau_goc"].isin({c for v in dl.cau.values() for c in v}) | (len(dl.cau) == 0)]
    theo_vung = {}
    for c in dl.tour_ten:
        theo_vung.setdefault(meta.at[c, "vung"], []).append(c)
    anchors = [(r.cau_che, r.clus, r.cau_goc) for r in q.itertuples()]
    if gia_lap:                                                    # cau hoi gia lap kieu nguoi dung
        for c in dl.tour_ten:
            for s in dl.cau[c][:15]:
                anchors.append((cau_gia_lap(s, meta.at[c, "ten"], rng), c, s))
    vd = []
    for a, c, goc in anchors:
        khac = [s for s in dl.cau[c] if s != goc]
        duong = rng.choice(khac + [f"{meta.at[c, 'ten']}. Loại: {meta.at[c, 'nhom']}."])
        if not am_kho:
            vd.append([c, a, duong])
            continue
        cv = [x for x in theo_vung.get(meta.at[c, "vung"], []) if x != c]
        cl = [x for x in cv if meta.at[x, "nhom"] == meta.at[c, "nhom"]] or cv
        if not cl:
            vd.append([c, a, duong, rng.choice(dl.cau[rng.choice(dl.tour_ten)])])
            continue
        n = rng.choice(cl)
        vd.append([c, a, duong, rng.choice(dl.cau[n] + [f"{meta.at[n, 'ten']}. Loại: {meta.at[n, 'nhom']}."])])
    rng.shuffle(vd)
    return vd


MO_DAU = ["muốn", "thích", "muốn đi", "muốn xem", "tìm nơi", "đi", "muốn tham quan", "ghé", "cho mình đi", "muốn trải nghiệm"]
DUNG = set("quý khách đoàn tham quan khởi hành tiếp tục sau đó xe đưa đến tại của là và với các những được này nơi đây "
           "một có cho khi từ theo để".split())


def cau_gia_lap(s, ten, rng):
    """Cau mo ta tour -> cau ngan kieu nguoi dung: bo ten dia diem, bo tu chuc nang, giu 4-10 tu noi dung, them mo dau;
    20% bo dau."""
    x = s.lower().replace(ten, " ")
    tu = [w for w in re.findall(r"[^\W\d_]+", x) if w not in DUNG]
    if len(tu) > 10:
        b = rng.randint(0, len(tu) - 8)
        tu = tu[b:b + rng.randint(5, 9)]
    cau = f"{rng.choice(MO_DAU)} {' '.join(tu)}".strip()
    return bo_dau(cau) if rng.random() < 0.2 else cau


def lo_khac_dia_diem(clus, bs, seed=0):
    """Chia lo sao cho MOI LO KHONG CO 2 VI DU CUNG DIA DIEM (tranh 'am gia' trong MNRL): moi lan lay bs dia diem
    con nhieu vi du nhat (pha hoa ngau nhien), moi dia diem 1 vi du."""
    rng = random.Random(seed)
    con = {}
    for i, c in enumerate(clus):
        con.setdefault(c, []).append(i)
    for v in con.values():
        rng.shuffle(v)
    lo = []
    while len(con) >= bs:                                          # chi lap lo DU bs dia diem khac nhau
        ks = sorted(con, key=lambda k: (-len(con[k]), rng.random()))[:bs]
        lo.append([con[k].pop() for k in ks])
        con = {k: v for k, v in con.items() if v}
    rng.shuffle(lo)
    return [i for b in lo for i in b]                             # thu tu phang; DataLoader(shuffle=False, bs) cat lai dung lo


def huan_luyen(dl, vd, ten_ra, lr, epochs, base, bs=64, mini=16, so_lop_mo=0):
    from sentence_transformers import SentenceTransformer, InputExample, losses
    from torch.utils.data import DataLoader
    import sentence_transformers.trainer as stt
    # trainer mac dinh tron ngau nhien (SubsetRandomSampler) -> thay bang lo tuan tu de giu cach chia lo khac dia diem
    class LoTuanTu(torch.utils.data.BatchSampler):
        def __init__(self, n, batch_size):
            super().__init__(range(n), batch_size, False)

        def __iter__(self):
            n = len(self.sampler)
            return iter([list(range(i, min(i + self.batch_size, n))) for i in range(0, n, self.batch_size)])

    stt.SentenceTransformerTrainer.get_batch_sampler = lambda self, dataset, batch_size, drop_last, **kw:         LoTuanTu(len(dataset), batch_size)
    dat_seed()
    model = SentenceTransformer(base, device="cuda")
    model.max_seq_length = 128
    if so_lop_mo:                                                  # chi huan luyen so_lop_mo lop tren cung (GPU 4 GB)
        tf_ = model[0].auto_model
        for prm in tf_.parameters():
            prm.requires_grad = False
        for lop in tf_.encoder.layer[-so_lop_mo:]:
            for prm in lop.parameters():
                prm.requires_grad = True
        n = sum(prm.numel() for prm in tf_.parameters() if prm.requires_grad)
        print(f"    mo {so_lop_mo} lop tren cung: {n / 1e6:.0f}M / {sum(prm.numel() for prm in tf_.parameters()) / 1e6:.0f}M "
              f"tham so duoc huan luyen", flush=True)
    ex = [InputExample(texts=chuan_bi(KIEU, [t[1]], True) + chuan_bi(KIEU, t[2:], False)) for t in vd]
    loss = losses.CachedMultipleNegativesRankingLoss(model, mini_batch_size=mini)
    tot, ep_tot = -1.0, 0
    for ep in range(epochs):
        thu_tu = lo_khac_dia_diem([t[0] for t in vd], bs, seed=ep)
        dl_ = DataLoader([ex[i] for i in thu_tu], shuffle=False, batch_size=bs)
        if ep == 0:
            print(f"    lo khac dia diem: dung {len(thu_tu)}/{len(ex)} vi du", flush=True)
        model.fit(train_objectives=[(dl_, loss)], epochs=1, warmup_steps=int(0.1 * len(dl_)) if ep == 0 else 0,
                  optimizer_params={"lr": lr}, show_progress_bar=False, use_amp=True)
        Sv = diem_nhieu_vector(ma_hoa(model, dl.tv_q, True), dl.tour_cau, model, "max")
        m = dg_tour(Sv, dl, "val")["MRR"]
        print(f"    lr {lr} epoch {ep + 1}: val MRR (nhieu vector) {m:.3f}", flush=True)
        if m > tot:
            tot, ep_tot = m, ep + 1
            model.save(ten_ra)
        elif ep + 1 - ep_tot >= 2:                                 # dung som: 2 epoch khong tang
            break
    del model, loss, dl_
    gc.collect()
    torch.cuda.empty_cache()
    return tot, ep_tot


# ======================================================================= buoc 7: cross-encoder
def ce_diem(ce, cau_hoi, S1, ds_cau, vung_q, vung_ung, k=10, n_cau=10):
    """Xep hang lai top-k (cung vung) cua diem tang 1 S1 bang cross-encoder; diem ung vien = max diem cap
    (cau hoi, cau mo ta). Tra ve ma tran diem CE (ngoai top-k = -inf) va chi so top-k."""
    cap, chi = [], []
    top = []
    for i in range(len(cau_hoi)):
        s = np.where(vung_ung == vung_q[i], S1[i], -np.inf)
        tk = np.argsort(-s)[:k]
        tk = tk[np.isfinite(s[tk])]
        top.append(tk)
        for j in tk:
            for c in ds_cau[j][:n_cau]:
                cap.append([cau_hoi[i], c])
                chi.append((i, j))
    qs = chuan_bi("phobert", [a for a, _ in cap], True)
    ps = chuan_bi("phobert", [b for _, b in cap], False)
    sc = ce.predict(list(zip(qs, ps)), batch_size=64, show_progress_bar=False, convert_to_numpy=True)
    C = np.full(S1.shape, -np.inf, dtype=np.float32)
    for (i, j), v in zip(chi, sc):
        C[i, j] = max(C[i, j], v)
    return C, top


def ket_hop_top(C, S1, top, b):
    """b * z(CE) + (1 - b) * z(S1), chi tren top-k; ngoai top-k giu thu tu cu nhung xep sau."""
    out = S1 - 1e3
    for i, tk in enumerate(top):
        if len(tk) == 0:
            continue
        c, s = C[i, tk], S1[i, tk]
        zc = (c - c.mean()) / (c.std() + 1e-9)
        zs = (s - s.mean()) / (s.std() + 1e-9)
        out[i, tk] = b * zc + (1 - b) * zs
    return out


def buoc7(args):
    from sentence_transformers import SentenceTransformer, InputExample
    from sentence_transformers.cross_encoder import CrossEncoder
    from torch.utils.data import DataLoader
    dl = DuLieu(sach=False)                                        # ung vien danh gia giong buoc 1-2 (moc v1)
    # ---- tang 1: bi-encoder v1 (tour: nhieu vector max; nguoi dung: 1 vector + TF-IDF, a chon tren dev)
    m = SentenceTransformer(PHOBERT_V1, device="cuda")
    m.max_seq_length = 256
    Qt, Qv = ma_hoa(m, dl.tt_q, True), ma_hoa(m, dl.tv_q, True)
    S = diem_nhieu_vector(np.vstack([Qt, Qv]), dl.tour_cau, m, "max")
    St, Sv = S[:len(Qt)], S[len(Qt):]
    Ea = ma_hoa(m, [" ".join(d)[:2000] for d in dl.app_cau], False, bs=16)
    tf_app = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join(d) for d in dl.app_cau])
    Su0 = {k: ma_hoa(m, [c["cau"] for c in dl.user[k]], True) @ Ea.T for k in dl.user}
    Tu = {k: diem_tfidf([c["cau"] for c in dl.user[k]], dl.app_cau, tf_app) for k in dl.user}
    a_u = max(np.linspace(0, 1, 11), key=lambda a: dg_user(a * z(Su0["user_dev"]) + (1 - a) * z(Tu["user_dev"]),
                                                           dl, "user_dev")["nDCG@5"])
    Su = {k: a_u * z(Su0[k]) + (1 - a_u) * z(Tu[k]) for k in dl.user}
    del m
    gc.collect()
    torch.cuda.empty_cache()
    ghi("7", "Tầng 1: v1 nhiều vector (max)", "tour_test", dg_tour(St, dl))
    for k in Su:
        ghi("7", f"Tầng 1: v1 1 vector + TF-IDF (a={a_u:.1f})", k, dg_user(Su[k], dl, k))
    # ---- du lieu huan luyen CE: tu bo ba buoc 6 (du lieu sach + am kho + cau gia lap); them 1 am ngau nhien
    dls = DuLieu(sach=True)
    vd = cap_huan_luyen(dls, am_kho=True, gia_lap=True)
    rng = random.Random(1)
    ex = []
    for t in vd:
        ex.append(InputExample(texts=[t[1], t[2]], label=1.0))
        ex.append(InputExample(texts=[t[1], t[3]], label=0.0))
        ex.append(InputExample(texts=[t[1], rng.choice(dls.cau[rng.choice(dls.tour_ten)])], label=0.0))
    for e in ex:
        e.texts = chuan_bi("phobert", [e.texts[0]], True) + chuan_bi("phobert", [e.texts[1]], False)
    print(f"cap huan luyen cross-encoder: {len(ex)}", flush=True)
    dat_seed()
    ce = CrossEncoder(PHOBERT_GOC, num_labels=1, max_length=160, device="cuda")
    loader = DataLoader(ex, shuffle=True, batch_size=16)
    ra = os.path.join(HERE, "models", "xep_lai_phobert")
    tot, ep_tot = -1, 0
    for ep in range(args.epochs_ce):
        ce.fit(train_dataloader=loader, epochs=1, warmup_steps=int(0.1 * len(loader)) if ep == 0 else 0,
               optimizer_params={"lr": 2e-5}, use_amp=True, show_progress_bar=False)
        Cv, topv = ce_diem(ce, dl.tv_q, Sv, dl.tour_cau, dl.tv_vung, dl.tour_vung)
        mv = dg_tour(ket_hop_top(Cv, Sv, topv, 1.0), dl, "val")["MRR"]
        print(f"    CE epoch {ep + 1}: val MRR (chi CE tren top-10) {mv:.3f}", flush=True)
        if mv > tot:
            tot, ep_tot = mv, ep + 1
            ce.save(ra)
    ce = CrossEncoder(ra, num_labels=1, max_length=160, device="cuda")
    # ---- trong so b chon tren VAL (tour) / DEV (nguoi dung)
    Cv, topv = ce_diem(ce, dl.tv_q, Sv, dl.tour_cau, dl.tv_vung, dl.tour_vung)
    Ct, topt = ce_diem(ce, dl.tt_q, St, dl.tour_cau, dl.tt_vung, dl.tour_vung)
    b_t = max(np.linspace(0, 1, 11), key=lambda b: dg_tour(ket_hop_top(Cv, Sv, topv, b), dl, "val")["MRR"])
    ghi("7", f"+ xếp lại cross-encoder (chỉ CE, {ep_tot} epoch)", "tour_test", dg_tour(ket_hop_top(Ct, St, topt, 1.0), dl))
    ghi("7", f"+ xếp lại cross-encoder (b={b_t:.1f})", "tour_test", dg_tour(ket_hop_top(Ct, St, topt, b_t), dl))
    ten_app, vung_app = dl.dd["ten"].to_numpy(), dl.dd["vung"].to_numpy()
    Cu = {}
    for k in dl.user:
        qs = [c["cau"] for c in dl.user[k]]
        Cu[k] = ce_diem(ce, qs, Su[k], dl.app_cau, np.array([c["vung"] for c in dl.user[k]]), vung_app)
    b_u = max(np.linspace(0, 1, 11), key=lambda b: dg_user(ket_hop_top(*Cu["user_dev"][:1], Su["user_dev"],
                                                                       Cu["user_dev"][1], b), dl, "user_dev")["nDCG@5"])
    for k in dl.user:
        C, top = Cu[k]
        ghi("7", f"+ xếp lại cross-encoder (chỉ CE, {ep_tot} epoch)", k, dg_user(ket_hop_top(C, Su[k], top, 1.0), dl, k))
        ghi("7", f"+ xếp lại cross-encoder (b={b_u:.1f})", k, dg_user(ket_hop_top(C, Su[k], top, b_u), dl, k))


# ======================================================================= main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--buoc", type=int, required=True)
    ap.add_argument("--epochs", type=int, default=6)
    ap.add_argument("--epochs_ce", type=int, default=2)
    ap.add_argument("--so_lop_mo", type=int, default=4)
    ap.add_argument("--chi_tinh_chinh", action="store_true")
    args = ap.parse_args()
    from sentence_transformers import SentenceTransformer
    t0 = time.time()
    if args.buoc == 7:
        buoc7(args)
    elif args.buoc == 8:
        global KIEU
        KIEU = "bge"
        dl = DuLieu(sach=False)                                    # ung vien danh gia giong buoc 1-2
        if not args.chi_tinh_chinh:
            m = SentenceTransformer(BGE, device="cuda")
            m.half()
            m.max_seq_length = 256
            danh_gia_mo_hinh("8", "bge-m3 dùng nguyên", m, dl)
            del m
            gc.collect()
            torch.cuda.empty_cache()
        # tinh chinh: cau hinh buoc 6 (du lieu sach + am kho + cau gia lap, lo khac dia diem), mo vai lop tren cung
        dls = DuLieu(sach=True)
        vd = cap_huan_luyen(dls, am_kho=True, gia_lap=True)
        ra = os.path.join(HERE, "models", f"nhung_bge_m3_mo{args.so_lop_mo}")
        mv, ep = huan_luyen(dls, vd, ra, 2e-5, args.epochs, BGE, bs=64, mini=8, so_lop_mo=args.so_lop_mo)
        print(f"  chon: {ep} epoch (val MRR {mv:.3f})", flush=True)
        m = SentenceTransformer(ra, device="cuda")
        m.half()
        m.max_seq_length = 256
        danh_gia_mo_hinh("8", f"bge-m3 tinh chỉnh {args.so_lop_mo} lớp trên ({ep} epoch)", m, dl)
    elif args.buoc in (1, 2):
        dl = DuLieu(sach=False)
        print(f"ung vien tour {len(dl.tour_ten)} | app {len(dl.dd)} | tour test {len(dl.tt_q)} | user dev/test "
              f"{len(dl.user['user_dev'])}/{len(dl.user['user_test'])}", flush=True)
        for ten, duong in [("PhoBERT gốc", PHOBERT_GOC), ("PhoBERT tinh chỉnh v1", PHOBERT_V1)]:
            m = SentenceTransformer(duong, device="cuda")
            m.max_seq_length = 256
            danh_gia_mo_hinh(f"1-2", ten, m, dl)
            del m
            gc.collect()
            torch.cuda.empty_cache()
        Tt = diem_tfidf(dl.tt_q, dl.tour_cau)
        ghi("1-2", "TF-IDF (mốc)", "tour_test", dg_tour(Tt, dl))
        for k in dl.user:
            ghi("1-2", "TF-IDF (mốc)", k, dg_user(diem_tfidf([c["cau"] for c in dl.user[k]], dl.app_cau), dl, k))
    elif args.buoc in (3, 4, 5, 6):
        dl = DuLieu(sach=True)
        so_cau = sum(len(v) for v in dl.cau.values())
        print(f"du lieu SACH: {so_cau} cau mo ta train (truoc khi loc {dl.q[dl.q.tap == 'train'].cau_goc.nunique()})",
              flush=True)
        cau_hinh = {3: dict(am_kho=False, gia_lap=False, lrs=[2e-5], ep=2),
                    4: dict(am_kho=True, gia_lap=False, lrs=[2e-5], ep=2),
                    5: dict(am_kho=True, gia_lap=False, lrs=[2e-5, 3e-5], ep=args.epochs),
                    6: dict(am_kho=True, gia_lap=True, lrs=[2e-5], ep=args.epochs)}[args.buoc]
        vd = cap_huan_luyen(dl, am_kho=cau_hinh["am_kho"], gia_lap=cau_hinh["gia_lap"])
        print(f"cap / bo ba huan luyen: {len(vd)} (vd: {vd[0]})", flush=True)
        tot = (-1, None, None)
        for lr in cau_hinh["lrs"]:
            ra = os.path.join(HERE, "models", f"nhung_phobert_b{args.buoc}_lr{lr:g}")
            m, ep = huan_luyen(dl, vd, ra, lr, cau_hinh["ep"], PHOBERT_GOC)
            if m > tot[0]:
                tot = (m, ra, f"lr {lr:g}, {ep} epoch")
        print(f"  chon: {tot[2]} (val MRR {tot[0]:.3f})", flush=True)
        ten = {3: "PhoBERT – dữ liệu sạch", 4: "PhoBERT – sạch + âm khó",
               5: "PhoBERT – sạch + âm khó + nhiều epoch", 6: "PhoBERT – + câu giả lập người dùng"}[args.buoc]
        m = SentenceTransformer(tot[1], device="cuda")
        m.max_seq_length = 256
        danh_gia_mo_hinh(str(args.buoc), f"{ten} ({tot[2]})", m, dl, gom_ds=("max",))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

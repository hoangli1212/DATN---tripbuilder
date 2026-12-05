# -*- coding: utf-8 -*-
"""
HUONG 2 - VONG 3 (15/11/2026, CHUA DO SACH): them CAU TONG HOP toan quoc (KHONG phai nguoi that) de train va danh gia.

DU LIEU MOI: du_lieu_train/toan_quoc/cau_tong_hop_*.txt - Claude (claude-opus-5-5) viet theo van phong nguoi dung, chi dua
  tren ten / loai / vung cong khai trong data_vn/toan_quoc/dia_diem.csv; 30 vung, BO 3 vung app (Da Nang, Hoi An, Hue) de
  khong lan voi 121 cau nguoi that. Nhan = ten dia diem phu hop (co the nhieu).
QUY TAC (chot TRUOC khi chay):
  - Chia theo dia diem dau tien cua cau, trong tung vung (seed 0): 50 % train / 20 % dev / 30 % test -> cau test khong
    trung dia diem dich voi cau train.
  - Tinh chinh 6 mo hinh co base tren cau tour TRAIN toan quoc + cau tong hop TRAIN (lap 4 lan), cung cong thuc vong 2
    (CachedMNRL, lo 32, lr 2e-5, dong bang embedding tu vung), toi da 10 epoch, dung som 2 epoch.
    Chon epoch theo TRUNG BINH (val MRR cau tour, nDCG@5 dev tong hop).
  - TF-IDF: trong so chon tren dev tuong ung (dev nguoi that / val tour / dev tong hop). Test bao cao 1 lan.
  - So sanh voi A (mo hinh app) bang bootstrap ghep cap 2000 lan.
CHAY (venv_sthgcn):  python train/huong2_cosine/vong3_tong_hop.py diem <ten>      (lan luot)
                     python train/huong2_cosine/vong3_tong_hop.py bang            (bang + KTC)
       (.venv)       python train/huong2_cosine/vong3_tong_hop.py ve              (bieu do)
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import glob
import json
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")   # dat TRUOC moi import huggingface (tranh doc cache o C:)
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import random
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIEM = os.path.join(HERE, "results", "_diem_vong3")
NHAT_KY = os.path.join(HERE, "results", "vong3_nhat_ky_train")      # 1 file json / mo hinh tinh chinh (diem tung epoch)
OUT = os.path.join(HERE, "results", "cosine_vong3_tong_hop")
HINH = os.path.join(HERE, "bao_cao", "hinh_so_sanh")
M = os.path.join(HERE, "models")
SO_LAN, SEED, LAP_TONG = 2000, 0, 4

# ten: (duong dan / ten HF, kieu tien xu ly, fp16, ten hien thi, loai, mo hinh goc neu tinh chinh)
MO_HINH = {
    "A": (os.path.join(M, "nhung_phobert_ba_vung_v2"), "phobert", False, "PhoBERT tinh chỉnh 3 vùng (mô hình chính)", "chinh", None),
    "A-tq": (os.path.join(M, "nhung_v3_phobert_A_toan_quoc"), "phobert", False, "PhoBERT 3 vùng + tinh chỉnh toàn quốc", "tinh_chinh", "A"),
    "bkai-tq": (os.path.join(M, "nhung_v3_bkai_toan_quoc"), "phobert", False, "PhoBERT bkai tinh chỉnh", "tinh_chinh", "bkai"),
    "dvt-tq": (os.path.join(M, "nhung_v3_dvt_toan_quoc"), "phobert", False, "dangvantuan tinh chỉnh", "tinh_chinh", "dvt-phobert"),
    "e5-tq": (os.path.join(M, "nhung_v3_e5_toan_quoc"), "e5", False, "multilingual-e5 tinh chỉnh", "tinh_chinh", "e5"),
    "gte-tq": (os.path.join(M, "nhung_v3_gte_toan_quoc"), "", False, "gte-multilingual tinh chỉnh", "tinh_chinh", "gte"),
    "halong-tq": (os.path.join(M, "nhung_v3_halong_toan_quoc"), "", False, "Halong tinh chỉnh", "tinh_chinh", "halong"),
    "bkai": ("bkai-foundation-models/vietnamese-bi-encoder", "phobert", False, "PhoBERT gốc bkai", "zero_shot", None),
    "dvt-phobert": ("dangvantuan/vietnamese-embedding", "phobert", False, "dangvantuan vietnamese-embedding", "zero_shot", None),
    "e5": ("intfloat/multilingual-e5-base", "e5", False, "multilingual-e5-base", "zero_shot", None),
    "gte": ("Alibaba-NLP/gte-multilingual-base", "", False, "gte-multilingual-base", "zero_shot", None),
    "halong": ("hiieu/halong_embedding", "", False, "Halong embedding", "zero_shot", None),
    "bge-m3": ("BAAI/bge-m3", "", True, "bge-m3", "zero_shot", None),
    "AITeamVN": ("AITeamVN/Vietnamese_Embedding", "", True, "AITeamVN Embedding v1", "zero_shot", None),
    "AITeamVN-v2": ("AITeamVN/Vietnamese_Embedding_v2", "", True, "AITeamVN Embedding v2", "zero_shot", None),
}
TIN_MA = {"Alibaba-NLP/gte-multilingual-base", MO_HINH["gte-tq"][0]}


def doc_tong_hop(dd):
    """cau tong hop -> {train, dev, test}: moi cau {vung, cau, phu_hop}. Chia theo dia diem dau tien, trong tung vung."""
    ca = []
    for f in sorted(glob.glob(os.path.join(HERE, "du_lieu_train", "toan_quoc", "cau_tong_hop_*.txt"))):
        for l in open(f, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                v, t, c = l.rstrip("\n").split("|")
                ca.append({"vung": v, "cau": c.strip(), "phu_hop": t.split(";")})
    co = set(zip(dd.vung, dd.ten))
    assert all((c["vung"], t) in co for c in ca for t in c["phu_hop"]), "ten khong co trong dia_diem.csv"
    tap = {}
    rng = random.Random(SEED)
    for v in sorted({c["vung"] for c in ca}):
        dich = sorted({c["phu_hop"][0] for c in ca if c["vung"] == v})
        rng.shuffle(dich)
        n = len(dich)
        a, b = round(n * 0.5), round(n * 0.7)
        for i, t in enumerate(dich):
            tap[(v, t)] = "train" if i < a else ("dev" if i < b else "test")
    out = {k: [] for k in ("train", "dev", "test")}
    for c in ca:
        out[tap[(c["vung"], c["phu_hop"][0])]].append(c)
    return out


def nap():
    global TB, TT, SS
    import train_ba_vung as TB
    import train_toan_quoc as TT
    import so_sanh_mo_hinh_toan_quoc as SS        # gan TB.chuan_bi theo SS.KIEU["k"]
    dl = TT.DuLieu()
    dl.tong = doc_tong_hop(dl.dd)
    return dl


def cau_hoi(dl):
    q = SS.cau_hoi(dl)
    q.update({f"tong_{k}": [c["cau"] for c in dl.tong[k]] for k in ("dev", "test")})
    return q


# ---------------- danh gia tung cau ----------------
def tung_cau_tong(S, dl, k):
    ten = dl.dd.ten.to_numpy()
    out = []
    for i, c in enumerate(dl.tong[k]):
        idx = np.where(dl.vung == c["vung"])[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        out.append(dcg / idcg)
    return np.array(out)


def tung_cau_user(S, dl, k):
    ten = dl.dd.ten.to_numpy()
    out = []
    for i, c in enumerate(dl.user[k]):
        idx = np.where(np.isin(dl.vung, list(TT.VUNG_APP.get(c["vung"], {c["vung"]}))))[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        out.append(dcg / idcg)
    return np.array(out)


def tung_cau_tour(S, dl, k):
    _, dung, vung = dl.tap[k]
    r = [int((np.where(dl.vung == vung[i], S[i], -np.inf) > S[i, dung[i]]).sum()) + 1 for i in range(len(dung))]
    return 1.0 / np.array(r)


DG = {"user": tung_cau_user, "tour": tung_cau_tour, "tong": tung_cau_tong}
KHOA = {"user": ("user_dev", "dev", "user_test", "test"), "tour": ("val", "val", "test_tour", "test_tour"),
        "tong": ("tong_dev", "dev", "tong_test", "test")}


# ---------------- ma hoa + cham diem ----------------
def cham(m, dl, Q):
    """ma hoa tai lieu 1 lan, roi diem 'nhieu vector (max)' cho moi tap cau hoi."""
    phang = [c for d in dl.tai_lieu for c in d]
    E = TB.ma_hoa(m, phang, False, bs=32)
    bd = np.r_[0, np.cumsum([len(d) for d in dl.tai_lieu])]
    out = {}
    for k, v in Q.items():
        S = TB.ma_hoa(m, v, True, bs=32) @ E.T
        out[k] = np.stack([S[:, bd[j]:bd[j + 1]].max(1) for j in range(len(dl.tai_lieu))], 1)
    return out


def bo_ba_tong(dl, seed=0):
    """cau tong hop TRAIN -> bo ba (nhom, cau, cau duong cua dia diem dich, cau am cung vung uu tien cung loai)."""
    rng = random.Random(seed)
    vi = {(v, t): i for i, (v, t) in enumerate(zip(dl.dd.vung, dl.dd.ten))}
    meta = dl.dd
    vd = []
    for c in dl.tong["train"]:
        dich = [vi[(c["vung"], t)] for t in c["phu_hop"]]
        j = dich[0]
        cl = meta.clus.iat[j]
        duong = rng.choice(dl.cau_train.get(cl, []) + [f"{meta.ten.iat[j]}. Loại: {meta.nhom.iat[j]}."])
        cv = [i for i in np.where(dl.vung == c["vung"])[0] if i not in dich]
        cn = [i for i in cv if meta.nhom.iat[i] == meta.nhom.iat[j]] or cv
        n = rng.choice(cn)
        am = rng.choice(dl.cau_train.get(meta.clus.iat[n], []) + [f"{meta.ten.iat[n]}. Loại: {meta.nhom.iat[n]}."])
        vd.append([f"dd:{cl}", c["cau"], duong, am])
    return vd


def tinh_chinh(dl, ten, epochs=10, lr=2e-5, bs=32, mini=8):
    import gc
    import torch
    import tour_cosine
    from sentence_transformers import SentenceTransformer, InputExample, losses
    from torch.utils.data import DataLoader
    ra, kieu, goc = MO_HINH[ten][0], MO_HINH[ten][1], MO_HINH[ten][5]
    duong = MO_HINH[goc][0]
    SS.KIEU["k"] = kieu
    tour_cosine.dat_seed()
    vd = TB.cap_train(dl, them_ks=False) + bo_ba_tong(dl) * LAP_TONG
    m = SentenceTransformer(duong, device="cuda", trust_remote_code=duong == "Alibaba-NLP/gte-multilingual-base")
    m.max_seq_length = 128
    m[0].auto_model.embeddings.word_embeddings.weight.requires_grad_(False)
    so = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print(f"== {ten} (goc {goc}): {len(vd)} bo ba ({len(dl.tong['train'])} cau tong hop x {LAP_TONG}), "
          f"tham so train {so / 1e6:.0f}M", flush=True)
    ex = [InputExample(texts=SS._goc(kieu, [t[1]], True) + SS._goc(kieu, t[2:], False)) for t in vd]
    loss = losses.CachedMultipleNegativesRankingLoss(m, mini_batch_size=mini)
    Qd = {"val": dl.tap["val"][0], "tong_dev": [c["cau"] for c in dl.tong["dev"]],
          "user_dev": [c["cau"] for c in dl.user["dev"]]}
    tot, ep_tot, t0 = -1, 0, time.time()
    nk = {"ten": ten, "goc": goc, "so_bo_ba": len(vd), "so_cau_tong_hop_train": len(dl.tong["train"]),
          "tham_so_train_trieu": round(so / 1e6, 1), "epochs": []}
    for ep in range(epochs):
        thu_tu = TB.lo_khac_nhom([t[0] for t in vd], bs, ep)
        loader = DataLoader([ex[i] for i in thu_tu], shuffle=False, batch_size=bs)
        m.fit(train_objectives=[(loader, loss)], epochs=1, warmup_steps=int(0.1 * len(loader)) if ep == 0 else 0,
              optimizer_params={"lr": lr}, show_progress_bar=False, use_amp=True)
        S = cham(m, dl, Qd)
        mv, md, mu = DG["tour"](S["val"], dl, "val").mean(), DG["tong"](S["tong_dev"], dl, "dev").mean(), \
            DG["user"](S["user_dev"], dl, "dev").mean()
        tieu_chi = (mv + md) / 2
        print(f"    epoch {ep + 1}: val MRR {mv:.3f} | dev tong hop nDCG@5 {md:.3f} | tieu chi {tieu_chi:.3f} | "
              f"(dev nguoi that {mu:.3f}, chi theo doi) ({time.time() - t0:.0f}s)", flush=True)
        nk["epochs"].append({"epoch": ep + 1, "val_mrr_tour": round(float(mv), 4), "dev_tong_hop_ndcg5": round(float(md), 4),
                             "tieu_chi": round(float(tieu_chi), 4), "dev_nguoi_that_ndcg5": round(float(mu), 4),
                             "giay": round(time.time() - t0)})
        if tieu_chi > tot:
            tot, ep_tot = tieu_chi, ep + 1
            m.save(ra)
        elif ep + 1 - ep_tot >= 2:
            break
    print(f"   chon epoch {ep_tot} (tieu chi {tot:.3f})", flush=True)
    nk.update(epoch_chon=ep_tot, tieu_chi_chon=round(float(tot), 4), tong_giay=round(time.time() - t0))
    os.makedirs(NHAT_KY, exist_ok=True)
    json.dump(nk, open(os.path.join(NHAT_KY, f"{ten}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    del m, loss
    gc.collect()
    torch.cuda.empty_cache()


def diem(ten):
    from sentence_transformers import SentenceTransformer
    t0 = time.time()
    dl = nap()
    duong, kieu, fp16 = MO_HINH[ten][:3]
    if MO_HINH[ten][5] and not os.path.exists(duong):
        tinh_chinh(dl, ten)
    SS.KIEU["k"] = kieu
    m = SentenceTransformer(duong, device="cuda", trust_remote_code=duong in TIN_MA)
    if fp16:
        m.half()
    m.max_seq_length = 256
    S = cham(m, dl, cau_hoi(dl))
    os.makedirs(DIEM, exist_ok=True)
    np.savez_compressed(os.path.join(DIEM, f"{ten}.npz"), **S)
    print(f"{ten}: user test {DG['user'](S['user_test'], dl, 'test').mean():.3f} | tong hop test "
          f"{DG['tong'](S['tong_test'], dl, 'test').mean():.3f} | tour test {DG['tour'](S['test_tour'], dl, 'test_tour').mean():.3f}"
          f" ({time.time() - t0:.0f}s)", flush=True)


def ktc(a, b):
    rng = np.random.default_rng(SEED)
    d = a - b
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(SO_LAN)])
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def bang():
    dl = nap()
    Q = cau_hoi(dl)
    ztf = {k: TB.z(TB.tfidf(dl, v)) for k, v in Q.items()}
    luoi = np.round(np.arange(0, 1.01, 0.1), 1)
    kq = {}
    for t in MO_HINH:
        f = os.path.join(DIEM, f"{t}.npz")
        if not os.path.exists(f):
            print("thieu", t)
            continue
        Z = {k: TB.z(v) for k, v in np.load(f).items()}
        kq[t] = {}
        for loai, (kd, td, kt, tt) in KHOA.items():
            a = max(luoi, key=lambda a: DG[loai](a * Z[kd] + (1 - a) * ztf[kd], dl, td).mean())
            kq[t][loai] = (a, DG[loai](Z[kt], dl, tt), DG[loai](a * Z[kt] + (1 - a) * ztf[kt], dl, tt))
        print(t, " | ".join(f"{l} {v[1].mean():.3f}->{v[2].mean():.3f} (a {v[0]})" for l, v in kq[t].items()), flush=True)
    rows = []
    for t, v in kq.items():
        r = dict(ma=t, mo_hinh=MO_HINH[t][3], loai=MO_HINH[t][4])
        for loai in KHOA:
            d, lo, hi = ktc(v[loai][2], kq["A"][loai][2])
            r.update({f"{loai}_a": v[loai][0], f"{loai}_goc": round(v[loai][1].mean(), 4), f"{loai}": round(v[loai][2].mean(), 4),
                      f"d_{loai}": round(d, 4), f"d_{loai}_lo": round(lo, 4), f"d_{loai}_hi": round(hi, 4)})
        rows.append(r)
    moc = {l: float(DG[l](ztf[KHOA[l][2]], dl, KHOA[l][3]).mean()) for l in KHOA}
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    json.dump(moc, open(OUT + "_moc.json", "w"))
    n = {k: len(v) for k, v in dl.tong.items()}
    md = ["# Hướng 2 – vòng 3: thêm câu tổng hợp toàn quốc (CHƯA ĐO SẠCH)", "",
          f"Chạy 15/11/2026, sau khi tập test đã đóng băng → chưa đo sạch, chỉ dùng mô tả.",
          f"Câu tổng hợp (Claude viết, **không phải người thật**), 30 vùng (bỏ 3 vùng app): train {n['train']} / dev {n['dev']} / "
          f"test {n['test']} câu, chia theo địa điểm đích. Người thật: 80 câu test 3 vùng. Tour: {len(Q['test_tour'])} câu test.",
          "Cột user / tong / tour = nDCG@5 người thật, nDCG@5 tổng hợp, MRR tour (mọi mô hình + TF-IDF, trọng số chọn trên dev); "
          "*_goc = không TF-IDF; d_* = chênh so với A, KTC 95 % bootstrap ghép cặp 2000 lần.",
          f"Mốc chỉ TF-IDF: user {moc['user']:.4f}, tong {moc['tong']:.4f}, tour {moc['tour']:.4f}.", "",
          R.to_string(index=False), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("ghi", OUT + ".md")


def ve():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.transforms import blended_transform_factory
    R = pd.read_csv(OUT + ".csv", encoding="utf-8-sig")
    moc = json.load(open(OUT + "_moc.json"))
    # 17/11/2026: app dung e5-tq; A (PhoBERT 3 vung) thanh ban cu = moc so sanh (cac KTC van tinh so voi A)
    DANG_DUNG = "e5-tq"
    R["loai"] = np.where(R.ma == DANG_DUNG, "dang_dung", R.loai)
    R["mo_hinh"] = np.where(R.ma == DANG_DUNG, R.mo_hinh + " (đang dùng)",
                            R.mo_hinh.str.replace("(mô hình chính)", "(bản cũ, mốc)", regex=False))
    MAU = {"chinh": "#4b5563", "dang_dung": "#eb6834", "tinh_chinh": "#2a78d6", "zero_shot": "#9aa5b8",
           "co_so": "#d4d7dd"}
    CHU, XAM = "#1f2937", "#6b7280"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#9ca3af",
                         "axes.spines.top": False, "axes.spines.right": False})
    so = lambda x: f"{x:.3f}".replace(".", ",")
    TIEU = {"user": "nDCG@5 – 80 câu người thật, 3 vùng", "tong": "nDCG@5 – câu tổng hợp, 30 vùng",
            "tour": "MRR – câu mô tả tour, 33 vùng"}
    # 1) cot
    R1 = R.sort_values("tong", ascending=True)
    fig, axs = plt.subplots(1, 3, figsize=(15, 0.42 * len(R1) + 2.2), sharey=True)
    for ax, l in zip(axs, TIEU):
        y = list(range(len(R1) + 1))
        x = [moc[l]] + R1[l].tolist()
        mau = [MAU["co_so"]] + [MAU[t] for t in R1.loai]
        ax.barh(y, x, color=mau, height=0.64)
        for yi, xi, lo in zip(y, x, ["co_so"] + R1.loai.tolist()):
            ax.text(xi + 0.008, yi, so(xi), va="center", fontsize=8.5, color=CHU,
                    fontweight="bold" if lo == "dang_dung" else "normal")
        ax.set_xlim(0, max(x) * 1.15)
        ax.set_title(TIEU[l], loc="left", fontsize=10.5, fontweight="bold", color=CHU)
        ax.set_yticks(y, ["Chỉ TF-IDF"] + R1.mo_hinh.tolist())
        ax.xaxis.set_major_formatter(lambda v, p: f"{v:g}".replace(".", ","))
    fig.suptitle("Hướng 2 – vòng 3: so sánh mô hình nhúng câu (mọi mô hình + TF-IDF; xếp theo câu tổng hợp; chưa đo sạch)",
                 x=0.01, ha="left", fontsize=12, fontweight="bold", color=CHU)
    fig.legend(handles=[Patch(color=MAU[k], label=v) for k, v in {"dang_dung": "e5 tinh chỉnh (đang dùng)",
               "chinh": "PhoBERT 3 vùng (bản cũ, mốc)", "tinh_chinh": "Tinh chỉnh toàn quốc + câu tổng hợp",
               "zero_shot": "Không tinh chỉnh", "co_so": "Cơ sở"}.items()],
               loc="lower center", ncol=5, frameon=False, fontsize=9.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(os.path.join(HINH, "h2_vong3_cac_mo_hinh.png"), dpi=200)
    plt.close(fig)
    # 2) KTC
    R2 = R[R.ma != "A"].sort_values("d_tong", ascending=True)
    fig, axs = plt.subplots(1, 3, figsize=(16, 0.5 * len(R2) + 1.8), sharey=True)
    for ax, l in zip(axs, TIEU):
        for i, r in enumerate(R2.itertuples()):
            v, lo, hi = getattr(r, f"d_{l}"), getattr(r, f"d_{l}_lo"), getattr(r, f"d_{l}_hi")
            co = lo > 0 or hi < 0
            mau = MAU[r.loai] if r.loai != "zero_shot" else "#6b7a90"
            ax.plot([lo, hi], [i, i], color=mau, lw=2.4, solid_capstyle="round")
            ax.plot(v, i, "o", ms=7, mfc=mau if co else "white", mec=mau, mew=1.6)
            tr = blended_transform_factory(ax.transAxes, ax.transData)
            ax.text(1.0, i, f"{so(v)} [{so(lo)}; {so(hi)}]" + (" *" if co else ""), transform=tr, ha="right",
                    va="center", fontsize=7.8, color=CHU)
        ax.axvline(0, color=MAU["chinh"], lw=1.3)
        lo_, hi_ = R2[f"d_{l}_lo"].min(), R2[f"d_{l}_hi"].max()
        ax.set_xlim(lo_ - 0.01, hi_ + (hi_ - lo_) * 0.9)
        ax.set_title("Δ " + TIEU[l], loc="left", fontsize=10, fontweight="bold", color=CHU)
        ax.set_yticks(range(len(R2)), R2.mo_hinh.tolist())
        ax.xaxis.set_major_formatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "−"))
    fig.text(0.01, 0.01, "Vạch: KTC 95 % bootstrap ghép cặp 2.000 lần so với PhoBERT 3 vùng (bản cũ); chấm đặc và * = khác có ý nghĩa. "
             "Câu tổng hợp do Claude viết (không phải người thật). Vòng 3 – chưa đo sạch.", fontsize=8.5, color=XAM)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(HINH, "h2_vong3_chenh_ktc.png"), dpi=200)
    plt.close(fig)
    print("ghi h2_vong3_cac_mo_hinh.png, h2_vong3_chenh_ktc.png")


if __name__ == "__main__":
    {"diem": lambda: diem(sys.argv[2]), "bang": bang, "ve": ve}[sys.argv[1]]()

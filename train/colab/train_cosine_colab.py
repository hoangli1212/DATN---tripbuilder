# -*- coding: utf-8 -*-
# %% [markdown]
# # Train mô hình cosine (hướng 2) – Đà Nẵng · Hội An · Huế
#
# **Mô hình:** bi-encoder PhoBERT `bkai-foundation-models/vietnamese-bi-encoder` (PhoBERT-base-v2 đã tinh chỉnh cho truy
# hồi tiếng Việt, ~135 triệu tham số, vector 768 chiều), tách từ bằng **pyvi**.
# Tinh chỉnh bằng **Multiple Negatives Ranking Loss** với bộ ba (câu đã che tên, câu khác cùng địa điểm, câu của địa điểm
# khác CÙNG VÙNG – ưu tiên cùng loại = "âm khó"). Mỗi lô chỉ chứa các địa điểm khác nhau, dừng sớm theo MRR trên tập val.
#
# **Dữ liệu** (thư mục `du_lieu/`): `du_lieu_train_cosine.csv`, `ba_vung-dia-diem.csv`, `cau_hoi_nguoi_dung_ba_vung.json`.
#
# **Đánh giá** (xếp hạng trong cùng vùng): MRR / R@1 / R@5 trên câu test (tour, nguồn ngoài) và nDCG@5 / P@1 / MRR trên
# 80 câu người dùng test; so với mô hình gốc chưa tinh chỉnh và TF-IDF; kết hợp PhoBERT + TF-IDF với trọng số chọn trên dev.

# %% 1. Kiểm tra GPU + cài thư viện (Runtime > Change runtime type > T4 GPU)
import importlib.util, subprocess, sys
if importlib.util.find_spec("google.colab"):          # chi cai tren Colab
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers", "pyvi"], check=True)
import torch
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "KHONG CO GPU - hay bat GPU")

# %% 2. Lấy dữ liệu: Google Drive (ưu tiên) hoặc tải file zip lên
import os, zipfile
THU_MUC = "/content/drive/MyDrive/DoAn_cosine"      # dat du_lieu_cosine.zip (hoac thu muc du_lieu/) vao day tren Drive
try:
    from google.colab import drive, files
    drive.mount("/content/drive")
    TREN_COLAB = True
except ImportError:                                  # chay thu tren may ca nhan
    TREN_COLAB = False
    THU_MUC = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
DL = os.path.join(THU_MUC, "du_lieu")
if not os.path.isdir(DL):
    z = os.path.join(THU_MUC, "du_lieu_cosine.zip")
    if not os.path.exists(z) and TREN_COLAB:
        os.makedirs(THU_MUC, exist_ok=True)
        up = files.upload()                          # chon du_lieu_cosine.zip
        z = os.path.join(THU_MUC, "du_lieu_cosine.zip")
        open(z, "wb").write(up[next(iter(up))])
    zipfile.ZipFile(z).extractall(THU_MUC)
print(sorted(os.listdir(DL)))

# %% 3. Cấu hình
CFG = dict(
    BASE="bkai-foundation-models/vietnamese-bi-encoder",   # hoac duong dan mo hinh v1 (giai nen nhung_phobert.zip)
    EPOCHS=6,            # toi da; dung som neu val MRR khong tang 2 epoch lien tiep
    LR=2e-5,
    BS=32,               # moi lo 32 bo ba cua 32 dia diem / khach san KHAC NHAU
    MAX_LEN=128,
    THEM_KHACH_SAN=True,  # them cau review khach san (cau hinh "C+KS")
    CAU_MOI_TAI_LIEU=40,  # tai lieu moi dia diem = "ten. Loai: nhom." + toi da 40 cau TRAIN
    SEED=0,
    KIEN_NHAN=2,          # dung som: so epoch lien tiep khong tang val MRR
    TEN_RA="mo_hinh_cosine",
    DONG_BANG_EMB=False,  # True = dong bang bang tu vung (vd e5-base: 192/278 trieu tham so) -> vua GPU nho
    SO_LOP_TRAIN=None,    # vd 6 = chi train 6 lop tren cung, nap fp16 (mo hinh lon 568 trieu tham so tren GPU 4 GB)
)
import json
CFG.update(json.loads(os.environ.get("CFG_THEM", "{}")))   # doi cau hinh khong can sua file (chay tren may)
# mo hinh khac PhoBERT (vd "AITeamVN/Vietnamese_Embedding", goc bge-m3): KHONG tach tu pyvi, bat gradient checkpointing
CFG["TACH_TU"] = any(t in CFG["BASE"].lower() for t in ("phobert", "bkai", "nhung_phobert"))
CFG["TIEN_TO"] = any(t in CFG["BASE"].lower() for t in ("e5", "halong"))   # e5 can "query: " / "passage: "
CFG["GRAD_CKPT"] = not CFG["TACH_TU"] and not CFG["SO_LOP_TRAIN"]
KW = {"model_kwargs": {"torch_dtype": torch.float16}} if CFG["SO_LOP_TRAIN"] else {}   # nap fp16 khi chi train vai lop
RA = os.path.join(THU_MUC, CFG["TEN_RA"])              # mo hinh tot nhat luu tai day (tren Drive -> khong mat khi tat)
print(CFG)

# %% 4. Nạp dữ liệu
import json, random
import numpy as np
import pandas as pd
from pyvi import ViTokenizer


def dat_seed(s=CFG["SEED"]):
    random.seed(s); np.random.seed(s); torch.manual_seed(s); torch.cuda.manual_seed_all(s)


def tach_tu(xs, hoi=True):
    """PhoBERT can cau da tach tu (pyvi); mo hinh khac dung van ban goc; e5 them tien to query: / passage:."""
    xs = [ViTokenizer.tokenize(str(x)) for x in xs] if CFG["TACH_TU"] else [str(x) for x in xs]
    return [("query: " if hoi else "passage: ") + x for x in xs] if CFG["TIEN_TO"] else xs


dd = pd.read_csv(os.path.join(DL, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
dd["ma"] = dd.clus.astype(str)
du = pd.read_csv(os.path.join(DL, "du_lieu_train_cosine.csv"), encoding="utf-8-sig", dtype={"ma": str}).fillna("")
q = du[(du.loai == "dia_diem") & du.ma.isin(set(dd.ma))]
ks = du[du.loai == "khach_san"]
user = json.load(open(os.path.join(DL, "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
user = {k: [c for c in user if c["tap"] == k] for k in ("dev", "test")}

MA, TEN, VUNG, NHOM = dd.ma.to_numpy(), dd.ten.to_numpy(), dd.vung.to_numpy(), dd.nhom.to_numpy()
VI_TRI = {m: i for i, m in enumerate(MA)}
tr = q[q.tap == "train"]
CAU_TRAIN = tr.groupby("ma", sort=False).cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
TIEU_DE = {m: f"{t}. Loại: {n}." for m, t, n in zip(MA, TEN, NHOM)}
TAI_LIEU = [[TIEU_DE[m]] + CAU_TRAIN.get(m, [])[:CFG["CAU_MOI_TAI_LIEU"]] for m in MA]
TAP = {}
for ten_tap, mask in [("val", q.tap == "val"), ("test_tour", (q.tap == "test") & (q.nguon == "tour")),
                      ("test_ngoai", (q.tap == "test") & (q.nguon != "tour"))]:
    x = q[mask].drop_duplicates(["ma", "cau_che"])
    TAP[ten_tap] = (x.cau_che.tolist(), np.array([VI_TRI[m] for m in x.ma]), x.vung.to_numpy())
print(f"dia diem {len(dd)} ({dict(dd.vung.value_counts())}) | cau train {len(tr)} | val {len(TAP['val'][0])} | "
      f"test tour {len(TAP['test_tour'][0])} | test ngoai {len(TAP['test_ngoai'][0])} | "
      f"user dev/test {len(user['dev'])}/{len(user['test'])} | cau khach san {len(ks)}")

# %% 5. Hàm điểm + đánh giá (xếp hạng trong CÙNG VÙNG)
from sklearn.feature_extraction.text import TfidfVectorizer


def ma_hoa(m, xs, bs=64, hoi=True):
    # khi chi train vai lop: lop duoi fp16, lop tren fp32 -> can autocast de 2 kieu so khop nhau
    with torch.autocast("cuda", dtype=torch.float16, enabled=bool(CFG["SO_LOP_TRAIN"])):
        return m.encode(tach_tu(xs, hoi), batch_size=bs, normalize_embeddings=True, convert_to_numpy=True,
                        show_progress_bar=False)


def diem(m, Q, cach="max"):
    """cach='doc': 1 vector / dia diem (noi tai lieu); 'max': cosine lon nhat giua cau hoi va tung cau cua dia diem."""
    if cach == "doc":
        return Q @ ma_hoa(m, [" ".join(d)[:2000] for d in TAI_LIEU], bs=16, hoi=False).T
    phang = [c for d in TAI_LIEU for c in d]
    S = Q @ ma_hoa(m, phang, bs=32, hoi=False).T
    bd = np.r_[0, np.cumsum([len(d) for d in TAI_LIEU])]
    return np.stack([S[:, bd[j]:bd[j + 1]].max(1) for j in range(len(TAI_LIEU))], 1)


_TF = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join(d) for d in TAI_LIEU])
_TF_DOC = _TF.transform([" ".join(d) for d in TAI_LIEU])


def tfidf(cau):
    return (_TF.transform(cau) @ _TF_DOC.T).toarray()


def z(S):
    return (S - S.mean(1, keepdims=True)) / (S.std(1, keepdims=True) + 1e-9)


def dg_cau(S, ten_tap):
    _, dung, vung = TAP[ten_tap]
    r = np.array([int((np.where(VUNG == vung[i], S[i], -np.inf) > S[i, dung[i]]).sum()) + 1 for i in range(len(dung))])
    return {"MRR": (1 / r).mean(), "R@1": (r == 1).mean(), "R@5": (r <= 5).mean()}


def dg_user(S, k):
    kq = []
    for i, c in enumerate(user[k]):
        idx = np.where(VUNG == c["vung"])[0]
        dung = [TEN[t] in c["phu_hop"] for t in idx[np.argsort(-S[i, idx])]]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        kq.append((dung[0], dcg / idcg, next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
    a = np.array(kq, float).mean(0)
    return {"nDCG@5": a[1], "P@1": a[0], "MRR": a[2]}


KET_QUA = []


def danh_gia(ten_mo_hinh, m):
    cau = {k: TAP[k][0] for k in TAP} | {f"user_{k}": [c["cau"] for c in user[k]] for k in user}
    Q = {k: ma_hoa(m, v) for k, v in cau.items()}
    T = {k: tfidf(v) for k, v in cau.items()}
    for cach, ten_cach in (("doc", "1 vector"), ("max", "nhiều vector (max)")):
        S = {k: diem(m, Q[k], cach) for k in Q}
        a_c = max(np.linspace(0, 1, 11), key=lambda a: dg_cau(a * z(S["val"]) + (1 - a) * z(T["val"]), "val")["MRR"])
        a_u = max(np.linspace(0, 1, 11),
                  key=lambda a: dg_user(a * z(S["user_dev"]) + (1 - a) * z(T["user_dev"]), "dev")["nDCG@5"])
        for k in ("test_tour", "test_ngoai"):
            KET_QUA.append(dict(mo_hinh=ten_mo_hinh, cach=ten_cach, tap=k, **dg_cau(S[k], k)))
            KET_QUA.append(dict(mo_hinh=ten_mo_hinh, cach=f"{ten_cach} + TF-IDF (a={a_c:.1f})", tap=k,
                                **dg_cau(a_c * z(S[k]) + (1 - a_c) * z(T[k]), k)))
        KET_QUA.append(dict(mo_hinh=ten_mo_hinh, cach=ten_cach, tap="user_test", **dg_user(S["user_test"], "test")))
        KET_QUA.append(dict(mo_hinh=ten_mo_hinh, cach=f"{ten_cach} + TF-IDF (a={a_u:.1f})", tap="user_test",
                            **dg_user(a_u * z(S["user_test"]) + (1 - a_u) * z(T["user_test"]), "test")))
    return pd.DataFrame([r for r in KET_QUA if r["mo_hinh"] == ten_mo_hinh])


for k in ("test_tour", "test_ngoai"):
    KET_QUA.append(dict(mo_hinh="TF-IDF", cach="mốc", tap=k, **dg_cau(tfidf(TAP[k][0]), k)))
KET_QUA.append(dict(mo_hinh="TF-IDF", cach="mốc", tap="user_test",
                    **dg_user(tfidf([c["cau"] for c in user["test"]]), "test")))

# %% 6. Tạo bộ ba train (câu đã che tên, câu dương, âm khó cùng vùng)
def cap_train(seed=CFG["SEED"]):
    rng = random.Random(seed)
    meta = dd.set_index("ma")
    theo_vung = {}
    for m in MA:
        theo_vung.setdefault(meta.at[m, "vung"], []).append(m)
    vd = []
    for r in tr.drop_duplicates(["ma", "cau_che"]).itertuples():
        c = r.ma
        khac = [s for s in CAU_TRAIN.get(c, []) if s != r.cau_goc]
        duong = rng.choice(khac + [TIEU_DE[c]])
        cv = [x for x in theo_vung[meta.at[c, "vung"]] if x != c]
        n = rng.choice([x for x in cv if meta.at[x, "nhom"] == meta.at[c, "nhom"]] or cv)
        vd.append((f"dd:{c}", r.cau_che, duong, rng.choice(CAU_TRAIN.get(n, []) + [TIEU_DE[n]])))
    if CFG["THEM_KHACH_SAN"] and len(ks):
        k_tr = ks[ks.tap == "train"]
        theo_ks = k_tr.groupby("ma").cau_goc.apply(list).to_dict()
        ids = list(theo_ks)
        for r in k_tr.itertuples():
            khac = [s for s in theo_ks[r.ma] if s != r.cau_goc] or theo_ks[r.ma]
            n = rng.choice([x for x in ids if x != r.ma])
            vd.append((f"ks:{r.ma}", r.cau_che, rng.choice(khac), rng.choice(theo_ks[n])))
    rng.shuffle(vd)
    return vd


def lo_khac_nhom(ids, bs, seed):
    """Xep thu tu sao cho moi lo bs phan tu thuoc bs dia diem KHAC NHAU (tranh 'am gia' trong lo)."""
    rng = random.Random(seed)
    con = {}
    for i, c in enumerate(ids):
        con.setdefault(c, []).append(i)
    for v in con.values():
        rng.shuffle(v)
    lo = []
    while len(con) >= bs:
        chon = sorted(con, key=lambda k: (-len(con[k]), rng.random()))[:bs]
        lo.append([con[k].pop() for k in chon])
        con = {k: v for k, v in con.items() if v}
    rng.shuffle(lo)
    return lo


VD = cap_train()
print(f"{len(VD)} bo ba train (dia diem {sum(v[0].startswith('dd') for v in VD)}, "
      f"khach san {sum(v[0].startswith('ks') for v in VD)})")
for v in VD[:3]:
    print("  hoi :", v[1][:90], "\n  duong:", v[2][:90], "\n  am  :", v[3][:90])

# %% 7. Đánh giá mô hình GỐC (chưa tinh chỉnh) để làm mốc
import gc
from sentence_transformers import SentenceTransformer, losses

dat_seed()
goc = SentenceTransformer(CFG["BASE"], device="cuda", **KW)
goc.max_seq_length = 256
print(danh_gia("gốc (chưa train)", goc)[["cach", "tap", "MRR", "nDCG@5"]].to_string())
del goc; gc.collect(); torch.cuda.empty_cache()

# %% 8. Train (vòng lặp PyTorch tự viết: không phụ thuộc phiên bản trainer của sentence-transformers)
from transformers import get_linear_schedule_with_warmup

dat_seed()
m = SentenceTransformer(CFG["BASE"], device="cuda", **KW)
m.max_seq_length = CFG["MAX_LEN"]
mo_hinh_goc = m[0].auto_model
if CFG["SO_LOP_TRAIN"]:                                # chi train N lop tren cung (fp32), phan con lai dong bang (fp16)
    for p in mo_hinh_goc.parameters():
        p.requires_grad = False
    for p in mo_hinh_goc.encoder.layer[-CFG["SO_LOP_TRAIN"]:].parameters():
        p.data = p.data.float()
        p.requires_grad = True
elif CFG["DONG_BANG_EMB"]:                             # dong bang bang tu vung (embedding), train cac lop transformer
    for p in mo_hinh_goc.embeddings.parameters():
        p.requires_grad = False
if CFG["GRAD_CKPT"]:                                   # mo hinh lon: tiet kiem bo nho GPU; use_reentrant=False de
    m[0].auto_model.gradient_checkpointing_enable(       # gradient van chay qua khi embedding bi dong bang
        gradient_checkpointing_kwargs={"use_reentrant": False})
loss_fn = losses.MultipleNegativesRankingLoss(m)       # cross-entropy tren cosine*20: duong vs (am kho + cau khac lo)
HOI = tach_tu([v[1] for v in VD], hoi=True)
DUONG = tach_tu([v[2] for v in VD], hoi=False)
AM = tach_tu([v[3] for v in VD], hoi=False)
THAM_SO = [p for p in m.parameters() if p.requires_grad]
print(f"tham so duoc train: {sum(p.numel() for p in THAM_SO) / 1e6:.1f} / {sum(p.numel() for p in m.parameters()) / 1e6:.1f} trieu")
so_lo = len(lo_khac_nhom([v[0] for v in VD], CFG["BS"], 0))
opt = torch.optim.AdamW(THAM_SO, lr=CFG["LR"], weight_decay=0.01)
sch = get_linear_schedule_with_warmup(opt, int(0.1 * so_lo), so_lo * CFG["EPOCHS"])
scaler = torch.amp.GradScaler("cuda")                  # fp16 tu dong (AMP) -> nhanh, it bo nho tren T4


def lo_dac_trung(xs):
    # sentence-transformers moi: preprocess() thay tokenize() va tra them truong khong phai tensor -> chi chuyen tensor
    f = m.preprocess(xs) if hasattr(m, "preprocess") else m.tokenize(xs)
    return {k: (v.to("cuda") if torch.is_tensor(v) else v) for k, v in f.items()}


tot, ep_tot, lich_su = -1.0, 0, []
for ep in range(CFG["EPOCHS"]):
    m.train()
    tong = 0.0
    for b in lo_khac_nhom([v[0] for v in VD], CFG["BS"], ep):
        with torch.autocast("cuda", dtype=torch.float16):
            l = loss_fn([lo_dac_trung([HOI[i] for i in b]), lo_dac_trung([DUONG[i] for i in b]),
                         lo_dac_trung([AM[i] for i in b])], None)
        opt.zero_grad()
        scaler.scale(l).backward()
        scaler.unscale_(opt)
        torch.nn.utils.clip_grad_norm_(THAM_SO, 1.0)
        scaler.step(opt)
        scaler.update()
        sch.step()
        tong += l.item()
    m.eval()
    mv = dg_cau(diem(m, ma_hoa(m, TAP["val"][0]), "max"), "val")["MRR"]
    lich_su.append(dict(epoch=ep + 1, loss=tong / so_lo, val_MRR=mv))
    print(f"epoch {ep + 1}: loss {tong / so_lo:.4f} | val MRR {mv:.4f}", flush=True)
    if mv > tot:
        tot, ep_tot = mv, ep + 1
        m.save(RA)
    elif ep + 1 - ep_tot >= CFG["KIEN_NHAN"]:
        print("dung som")
        break
print(f"chon epoch {ep_tot} (val MRR {tot:.4f}) -> {RA}")
del m, opt; gc.collect(); torch.cuda.empty_cache()

# %% 9. Đánh giá mô hình đã train + bảng so sánh
tot_m = SentenceTransformer(RA, device="cuda", **KW)
tot_m.max_seq_length = 256
danh_gia("đã train", tot_m)
bang = pd.DataFrame(KET_QUA)
bang.to_csv(os.path.join(THU_MUC, f"ket_qua_{CFG['TEN_RA']}.csv"), index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print(bang[bang.tap == "user_test"][["mo_hinh", "cach", "nDCG@5", "P@1", "MRR"]].round(3).to_string(index=False))
print(bang[bang.tap != "user_test"][["mo_hinh", "cach", "tap", "MRR", "R@1", "R@5"]].round(3).to_string(index=False))
json.dump(dict(cfg=CFG, epoch_chon=ep_tot, val_MRR=tot, lich_su=lich_su),
          open(os.path.join(RA, "thong_tin_train.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# %% 10. Thử một câu
def goi_y(cau, vung="da_nang_hoi_an", n=5, a=0.7):
    Q = ma_hoa(tot_m, [cau])
    S = a * z(diem(tot_m, Q, "doc")) + (1 - a) * z(tfidf([cau]))
    idx = np.where(VUNG == vung)[0]
    return [(TEN[i], round(float(S[0, i]), 2)) for i in idx[np.argsort(-S[0, idx])][:n]]


print(goi_y("muốn ngắm hoàng hôn trên sông và đi chùa cổ", "hue"))
print(goi_y("tối đi dạo phố cổ thả đèn hoa đăng trên sông"))

# %% 11. Tải mô hình về máy (đặt vào tripbuilder/models/ rồi trỏ tao_vector_ung_dung.py tới thư mục đó)
import shutil
if TREN_COLAB:
    shutil.make_archive(RA, "zip", RA)
    files.download(RA + ".zip")
else:
    print("chay tren may ca nhan: mo hinh da o", RA)

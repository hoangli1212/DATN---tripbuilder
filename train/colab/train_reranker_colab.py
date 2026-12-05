# -*- coding: utf-8 -*-
# %% [markdown]
# # Hướng A – Tinh chỉnh reranker (cross-encoder) cho Đà Nẵng · Hội An · Huế
#
# **Mô hình:** `BAAI/bge-reranker-v2-m3` (XLM-RoBERTa large, ~568 triệu tham số, đa ngôn ngữ có tiếng Việt). Mô hình đọc
# CẢ CẶP (câu hỏi, tài liệu địa điểm) cùng lúc rồi cho 1 điểm – chính xác hơn so khớp 2 vector nhưng chậm, nên chỉ dùng để
# **xếp hạng lại top 20** của bước tìm nhanh (PhoBERT đã train + TF-IDF).
#
# **Train (listwise):** mỗi câu train đã che tên → 1 tài liệu ĐÚNG (tiêu đề + các câu KHÁC của địa điểm, BỎ chính câu đó)
# + 7 tài liệu SAI cùng vùng (TF-IDF xếp cao / cùng loại = âm khó); cross-entropy để tài liệu đúng có điểm cao nhất.
#
# **Cần trên Drive** (`MyDrive/DoAn_cosine/`): `du_lieu_cosine.zip` (hoặc thư mục `du_lieu/`) và `mo_hinh_cosine/`
# (mô hình PhoBERT đã train bằng `train_cosine_colab.ipynb`). GPU: **T4** (Runtime > Change runtime type).

# %% 1. Cài thư viện + kiểm tra GPU
import importlib.util, subprocess, sys
if importlib.util.find_spec("google.colab"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "sentence-transformers", "pyvi"], check=True)
import torch
print("GPU:", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "KHONG CO GPU - hay bat GPU")

# %% 2. Drive + dữ liệu
import os, zipfile
THU_MUC = "/content/drive/MyDrive/DoAn_cosine"
try:
    from google.colab import drive, files
    drive.mount("/content/drive")
    TREN_COLAB = True
except ImportError:
    TREN_COLAB = False
    THU_MUC = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
DL = os.path.join(THU_MUC, "du_lieu")
if not os.path.isdir(DL):
    zipfile.ZipFile(os.path.join(THU_MUC, "du_lieu_cosine.zip")).extractall(THU_MUC)
BI_ENCODER = os.path.join(THU_MUC, "mo_hinh_cosine")
assert os.path.isdir(BI_ENCODER), "thieu mo_hinh_cosine/ - chay train_cosine_colab.ipynb truoc"
print(sorted(os.listdir(DL)))

# %% 3. Cấu hình
CFG = dict(
    RERANKER="BAAI/bge-reranker-v2-m3",
    EPOCHS=2,             # chon epoch tot nhat theo VAL
    LR=1e-5,
    SO_AM=7,              # so tai lieu SAI moi cau hoi
    Q_MOI_LO=2,           # so cau hoi moi buoc (x 8 tai lieu = 16 cap)
    TICH_LUY=4,           # cong don gradient 4 buoc -> lo hieu dung 8 cau hoi
    MAX_LEN=384,
    CAU_MOI_TAI_LIEU=20,
    TOP_K=20,             # so dia diem dua vao xep hang lai
    A_TIM=0.7,            # trong so PhoBERT trong buoc tim nhanh (PhoBERT + TF-IDF)
    SEED=0,
    KIEN_NHAN=2,          # dung som: so epoch lien tiep khong tang val MRR
    SO_LOP_TRAIN=None,    # None = train ca mo hinh (Colab T4); vd 6 = chi train 6 lop tren cung (GPU 4 GB, nap fp16)
    DANH_GIA_GOC=True,    # True = cham reranker goc tren moi tap; "user" = chi cau nguoi dung (nhanh); False = bo qua
    TEN_RA="mo_hinh_reranker",
)
import json
CFG.update(json.loads(os.environ.get("CFG_THEM", "{}")))   # doi cau hinh khong can sua file (chay tren may)
RA = os.path.join(THU_MUC, CFG["TEN_RA"])
print(CFG)

# %% 4. Nạp dữ liệu, tài liệu, tập đánh giá
import json, random
import numpy as np
import pandas as pd
from pyvi import ViTokenizer
from sklearn.feature_extraction.text import TfidfVectorizer

random.seed(CFG["SEED"]); np.random.seed(CFG["SEED"]); torch.manual_seed(CFG["SEED"])
dd = pd.read_csv(os.path.join(DL, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
dd["ma"] = dd.clus.astype(str)
du = pd.read_csv(os.path.join(DL, "du_lieu_train_cosine.csv"), encoding="utf-8-sig", dtype={"ma": str}).fillna("")
q = du[(du.loai == "dia_diem") & du.ma.isin(set(dd.ma))]
MA, TEN, VUNG, NHOM = dd.ma.to_numpy(), dd.ten.to_numpy(), dd.vung.to_numpy(), dd.nhom.to_numpy()
VI_TRI = {m: i for i, m in enumerate(MA)}
tr = q[q.tap == "train"]
CAU = tr.groupby("ma", sort=False).cau_goc.apply(lambda s: list(dict.fromkeys(s))).to_dict()
TIEU_DE = [f"{t}. Loại: {n}." for t, n in zip(TEN, NHOM)]


def tai_lieu(j, bo=None):
    """tieu de + toi da N cau train cua dia diem j (bo cau 'bo' neu co)."""
    cs = [c for c in CAU.get(MA[j], []) if c != bo][:CFG["CAU_MOI_TAI_LIEU"]]
    return " ".join([TIEU_DE[j]] + cs)


TL = [tai_lieu(j) for j in range(len(MA))]
TAP = {}
for ten_tap, mask in [("val", q.tap == "val"), ("test_tour", (q.tap == "test") & (q.nguon == "tour")),
                      ("test_ngoai", (q.tap == "test") & (q.nguon != "tour"))]:
    x = q[mask].drop_duplicates(["ma", "cau_che"])
    TAP[ten_tap] = dict(cau=x.cau_che.tolist(), dung=[[VI_TRI[m]] for m in x.ma], vung=x.vung.tolist())
u = json.load(open(os.path.join(DL, "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
ten_i = {t: i for i, t in enumerate(TEN)}
for k in ("dev", "test"):
    x = [c for c in u if c["tap"] == k]
    TAP[f"user_{k}"] = dict(cau=[c["cau"] for c in x], dung=[[ten_i[t] for t in c["phu_hop"] if t in ten_i] for c in x],
                            vung=[c["vung"] for c in x])
# TF-IDF (dung cho am kho khi train va cho buoc tim nhanh)
_TF = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([" ".join([TIEU_DE[j]] + CAU.get(MA[j], [])[:40])
                                                                  for j in range(len(MA))])
_TF_DOC = _TF.transform([" ".join([TIEU_DE[j]] + CAU.get(MA[j], [])[:40]) for j in range(len(MA))])
tfidf = lambda xs: (_TF.transform(xs) @ _TF_DOC.T).toarray()
print({k: len(v["cau"]) for k, v in TAP.items()}, "| cau train", len(tr))

# %% 5. Bước tìm nhanh: PhoBERT đã train + TF-IDF -> top K ứng viên cùng vùng
from sentence_transformers import SentenceTransformer


def z(S, vung_q):
    S = S.copy()
    for i, v in enumerate(vung_q):
        m = VUNG == v
        S[i, m] = (S[i, m] - S[i, m].mean()) / (S[i, m].std() + 1e-9)
        S[i, ~m] = -9
    return S


bi = SentenceTransformer(BI_ENCODER, device="cuda")
bi.max_seq_length = 256
tt = lambda xs: [ViTokenizer.tokenize(str(x)) for x in xs]
E_doc = bi.encode(tt([" ".join([TIEU_DE[j]] + CAU.get(MA[j], [])[:40])[:2000] for j in range(len(MA))]), batch_size=16,
                  normalize_embeddings=True)
for k, t in TAP.items():
    Q = bi.encode(tt(t["cau"]), batch_size=64, normalize_embeddings=True)
    t["tim"] = CFG["A_TIM"] * z(Q @ E_doc.T, t["vung"]) + (1 - CFG["A_TIM"]) * z(tfidf(t["cau"]), t["vung"])
    t["top"] = np.argsort(-t["tim"], 1)[:, :CFG["TOP_K"]]
    phu = np.mean([len(set(d) & set(r)) > 0 for d, r in zip(t["dung"], t["top"])])
    print(f"{k}: {len(t['cau'])} cau | dia diem dung nam trong top {CFG['TOP_K']}: {phu:.1%}")
del bi; torch.cuda.empty_cache()

# %% 6. Hàm đánh giá
def chi_so(S, t, user):
    kq = []
    for i in range(len(S)):
        idx = np.where(VUNG == t["vung"][i])[0]
        d = [j in set(t["dung"][i]) for j in idx[np.argsort(-S[i, idx], kind="stable")]]
        rr = next((1 / (n + 1) for n, x in enumerate(d) if x), 0.0)
        dcg = sum(x / np.log2(n + 2) for n, x in enumerate(d[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(t["dung"][i])))) or 1
        kq.append((rr, d[0], dcg / idcg, any(d[:5])))
    a = np.array(kq, float).mean(0)
    return {"nDCG@5": a[2], "P@1": a[1], "MRR": a[0]} if user else {"MRR": a[0], "R@1": a[1], "R@5": a[3]}


def tron(t, diem_rr, b):
    """diem cuoi = b * z(reranker) + (1-b) * z(tim nhanh) trong top K; ngoai top K xep sau, giu thu tu cu."""
    base = np.take_along_axis(t["tim"], t["top"], 1)
    zz = lambda x: (x - x.mean(1, keepdims=True)) / (x.std(1, keepdims=True) + 1e-9)
    S = t["tim"] - 1e3
    np.put_along_axis(S, t["top"], b * zz(diem_rr) + (1 - b) * zz(base) + 1e3, 1)
    return S


# %% 7. Nạp reranker + hàm chấm điểm
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

tok = AutoTokenizer.from_pretrained(CFG["RERANKER"])


def cham(model, cap, bs=32):
    model.eval()
    out = []
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.float16):
        for i in range(0, len(cap), bs):
            a, b = zip(*cap[i:i + bs])
            f = tok(list(a), list(b), truncation="longest_first", max_length=CFG["MAX_LEN"], padding=True,
                    return_tensors="pt").to("cuda")
            out.append(model(**f).logits.float().view(-1).cpu().numpy())
    return np.concatenate(out)


def diem_rr(model, k, gioi_han=None):
    t = TAP[k]
    n = len(t["cau"]) if gioi_han is None else min(gioi_han, len(t["cau"]))
    cap = [(t["cau"][i], TL[j]) for i in range(n) for j in t["top"][i]]
    return cham(model, cap).reshape(n, -1)


def danh_gia(model, ten, ket_qua, gioi_han_val=None, chi_chon=False, chi_user=False):
    """chi_chon=True: chi cham VAL + USER DEV (giua cac epoch), tra ve val MRR; khong dung tap test.
    chi_user=True: chi cham cau nguoi dung (dev chon trong so, test bao cao)."""
    if chi_user:
        R = {k: diem_rr(model, k) for k in ("user_dev", "user_test")}
        b_u = max(np.linspace(0, 1, 11),
                  key=lambda b: chi_so(tron(TAP["user_dev"], R["user_dev"], b), TAP["user_dev"], True)["nDCG@5"])
        for b, c in ((b_u, f"rerank top{CFG['TOP_K']} (b={b_u:.1f})"), (1.0, "chi reranker (b=1)")):
            ket_qua.append(dict(mo_hinh=ten, cach=c, tap="user_test",
                                **chi_so(tron(TAP["user_test"], R["user_test"], b), TAP["user_test"], True)))
        return None
    R = {k: diem_rr(model, k, gioi_han_val if k == "val" else None) for k in TAP
         if not chi_chon or k in ("val", "user_dev")}
    sub = lambda t, n: {**t, "tim": t["tim"][:n], "top": t["top"][:n], "dung": t["dung"][:n], "vung": t["vung"][:n]}
    luoi = np.linspace(0, 1, 11)
    nv = len(R["val"])
    b_u = max(luoi, key=lambda b: chi_so(tron(TAP["user_dev"], R["user_dev"], b), TAP["user_dev"], True)["nDCG@5"])
    b_c = max(luoi, key=lambda b: chi_so(tron(sub(TAP["val"], nv), R["val"], b), sub(TAP["val"], nv), False)["MRR"])
    if chi_chon:
        return chi_so(tron(sub(TAP["val"], nv), R["val"], b_c), sub(TAP["val"], nv), False)["MRR"]
    for k in ("test_tour", "test_ngoai", "user_test"):
        u_ = k.startswith("user")
        b = b_u if u_ else b_c
        ket_qua.append(dict(mo_hinh=ten, cach=f"rerank top{CFG['TOP_K']} (b={b:.1f})", tap=k,
                            **chi_so(tron(TAP[k], R[k], b), TAP[k], u_)))
        ket_qua.append(dict(mo_hinh=ten, cach="chi reranker (b=1)", tap=k, **chi_so(tron(TAP[k], R[k], 1.0), TAP[k], u_)))
    return chi_so(tron(sub(TAP["val"], nv), R["val"], b_c), sub(TAP["val"], nv), False)["MRR"]


KQ = []
for k in ("test_tour", "test_ngoai", "user_test"):
    KQ.append(dict(mo_hinh="tim nhanh (PhoBERT + TF-IDF)", cach="khong rerank", tap=k,
                   **chi_so(TAP[k]["tim"], TAP[k], k.startswith("user"))))
KIEU = torch.float16 if CFG["SO_LOP_TRAIN"] else torch.float32      # GPU nho: nap fp16, lop duoc train doi ve fp32 o o 9
model = AutoModelForSequenceClassification.from_pretrained(CFG["RERANKER"], torch_dtype=KIEU).to("cuda")
if CFG["DANH_GIA_GOC"]:
    danh_gia(model, "reranker goc (chua train)", KQ, chi_user=CFG["DANH_GIA_GOC"] == "user")
print(pd.DataFrame(KQ).round(3).to_string(index=False))

# %% 8. Tạo nhóm train: (câu hỏi, 1 tài liệu đúng + 7 tài liệu sai cùng vùng)
def tao_nhom(seed):
    rng = random.Random(seed)
    x = tr.drop_duplicates(["ma", "cau_che"])
    T_tf = tfidf(x.cau_che.tolist())                                                     # cung thu tu voi vong lap
    nhom = []
    for i, r in enumerate(x.itertuples()):
        p = VI_TRI[r.ma]
        cv = [j for j in np.where(VUNG == VUNG[p])[0] if j != p]
        kho = [j for j in sorted(cv, key=lambda j: -T_tf[i, j])[:10]]                  # TF-IDF xep cao nhung SAI
        cung_loai = [j for j in cv if NHOM[j] == NHOM[p]]
        am = list(dict.fromkeys(rng.sample(kho, min(4, len(kho))) + rng.sample(cung_loai, min(2, len(cung_loai)))))
        am += rng.sample([j for j in cv if j not in am], CFG["SO_AM"] - len(am))
        nhom.append((r.cau_che, [tai_lieu(p, bo=r.cau_goc)] + [TL[j] for j in am[:CFG["SO_AM"]]]))
    rng.shuffle(nhom)
    return nhom


# %% 9. Train (listwise cross-entropy, fp16, gradient checkpointing)
if CFG["SO_LOP_TRAIN"]:
    # dong bang embedding + cac lop duoi, chi train N lop tren cung + dau cham diem (fp32); lop duoi chay fp16, khong
    # luu kich hoat de lan nguoc -> vua GPU 4 GB
    for p in model.parameters():
        p.requires_grad = False
    lop = model.roberta.encoder.layer[-CFG["SO_LOP_TRAIN"]:]
    for mod in list(lop) + [model.classifier]:
        for p in mod.parameters():
            p.data = p.data.float()
            p.requires_grad = True
else:
    model.gradient_checkpointing_enable()
tham_so = [p for p in model.parameters() if p.requires_grad]
print(f"tham so duoc train: {sum(p.numel() for p in tham_so) / 1e6:.1f} trieu / "
      f"{sum(p.numel() for p in model.parameters()) / 1e6:.1f} trieu")
opt = torch.optim.AdamW(tham_so, lr=CFG["LR"], weight_decay=0.01)
so_buoc = (len(tr.drop_duplicates(["ma", "cau_che"])) // CFG["Q_MOI_LO"]) // CFG["TICH_LUY"] * CFG["EPOCHS"]
sch = get_linear_schedule_with_warmup(opt, int(0.1 * so_buoc), so_buoc)
scaler = torch.amp.GradScaler("cuda")
tot, ep_tot, lich_su = -1.0, 0, []
for ep in range(CFG["EPOCHS"]):
    model.train()
    nhom = tao_nhom(CFG["SEED"] + ep)
    tong = 0.0
    for s in range(0, len(nhom) - CFG["Q_MOI_LO"] + 1, CFG["Q_MOI_LO"]):
        lo = nhom[s:s + CFG["Q_MOI_LO"]]
        a = [qq for qq, ds in lo for _ in ds]
        b = [d for _, ds in lo for d in ds]
        f = tok(a, b, truncation="longest_first", max_length=CFG["MAX_LEN"], padding=True, return_tensors="pt").to("cuda")
        with torch.autocast("cuda", dtype=torch.float16):
            logit = model(**f).logits.view(len(lo), -1).float()
            l = torch.nn.functional.cross_entropy(logit, torch.zeros(len(lo), dtype=torch.long, device="cuda"))
        scaler.scale(l / CFG["TICH_LUY"]).backward()
        tong += l.item()
        if (s // CFG["Q_MOI_LO"] + 1) % CFG["TICH_LUY"] == 0:
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(tham_so, 1.0)
            scaler.step(opt); scaler.update(); opt.zero_grad(); sch.step()
        if (s // CFG["Q_MOI_LO"]) % 500 == 0:
            print(f"  epoch {ep + 1} buoc {s // CFG['Q_MOI_LO']}/{len(nhom) // CFG['Q_MOI_LO']} loss {l.item():.3f}",
                  flush=True)
    kq_tam = []
    mv = danh_gia(model, f"epoch {ep + 1}", kq_tam, gioi_han_val=400, chi_chon=True)   # 400 cau val cho nhanh
    lich_su.append(dict(epoch=ep + 1, loss=tong / (len(nhom) // CFG["Q_MOI_LO"]), val_MRR=mv))
    print(f"epoch {ep + 1}: loss {lich_su[-1]['loss']:.4f} | val MRR (rerank) {mv:.4f}", flush=True)
    if mv > tot:
        tot, ep_tot = mv, ep + 1
        model.save_pretrained(RA); tok.save_pretrained(RA)
    elif ep + 1 - ep_tot >= CFG["KIEN_NHAN"]:
        print("dung som")
        break
print(f"chon epoch {ep_tot} (val MRR {tot:.4f}) -> {RA}")
del model, opt; torch.cuda.empty_cache()

# %% 10. Đánh giá reranker đã train + bảng so sánh
model = AutoModelForSequenceClassification.from_pretrained(RA, torch_dtype=KIEU).to("cuda")
danh_gia(model, "reranker da train", KQ)
bang = pd.DataFrame(KQ)
bang.to_csv(os.path.join(THU_MUC, "ket_qua_reranker.csv"), index=False, encoding="utf-8-sig")
pd.set_option("display.width", 200)
print(bang[bang.tap == "user_test"][["mo_hinh", "cach", "nDCG@5", "P@1", "MRR"]].round(3).to_string(index=False))
print(bang[bang.tap != "user_test"][["mo_hinh", "cach", "tap", "MRR", "R@1", "R@5"]].round(3).to_string(index=False))
json.dump(dict(cfg=CFG, epoch_chon=ep_tot, val_MRR=tot, lich_su=lich_su),
          open(os.path.join(RA, "thong_tin_train.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# %% 11. Tải mô hình về máy
import shutil
if TREN_COLAB:
    shutil.make_archive(os.path.join(THU_MUC, "mo_hinh_reranker"), "zip", RA)
    files.download(os.path.join(THU_MUC, "mo_hinh_reranker.zip"))
else:
    print("mo hinh da o", RA)

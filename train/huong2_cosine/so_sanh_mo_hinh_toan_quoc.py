# -*- coding: utf-8 -*-
"""
HUONG 2 (TOAN QUOC) - THU CAC MO HINH NHUNG CAU KHAC + XEP HANG LAI, cung du lieu / cung danh gia voi train_toan_quoc.py.

MO HINH (cach "nhieu vector (max)", xep hang trong cung vung):
  A          models/nhung_phobert_ba_vung_v2 (app hien tai)             | C   models/nhung_phobert_toan_quoc_C
  bkai       PhoBERT goc bkai vietnamese-bi-encoder (khong tinh chinh)
  e5         intfloat/multilingual-e5-base (khong tinh chinh, tien to "query: " / "passage: ")
  bge-m3     BAAI/bge-m3 (khong tinh chinh, 568M tham so)
  AITeamVN   AITeamVN/Vietnamese_Embedding (bge-m3 tinh chinh tieng Viet, khong tinh chinh them)
  e5-tq      tinh chinh e5 tren cau TRAIN toan quoc (cung cong thuc voi B/C; DONG BANG embedding tu vung vi GPU 4 GB)
  (bge-m3 / AITeamVN KHONG tinh chinh duoc tren GPU 4 GB - can ~9 GB cho trong so + Adam)
XEP HANG LAI: BAAI/bge-reranker-v2-m3 (cross-encoder) cham top-10 cua to hop A + C + TF-IDF;
  diem cuoi trong top-10 = w z(reranker) + (1-w) z(to hop), w chon tren DEV nguoi dung / 800 cau VAL.
KET HOP: A + C + TF-IDF (+ 1 mo hinh moi), trong so luoi buoc 0,1 chon tren DEV nguoi dung / VAL; bao cao TEST.
Diem moi mo hinh luu results/_diem_cosine/<ten>.npz (moi mo hinh chay 1 tien trinh rieng -> tranh treo GPU).
Ra: results/cosine_so_sanh_mo_hinh.csv + .md
CHAY:  python train/huong2_cosine/so_sanh_mo_hinh_toan_quoc.py diem <ten>     (lan luot tung mo hinh)
       python train/huong2_cosine/so_sanh_mo_hinh_toan_quoc.py tong           (reranker + ket hop + bao cao)
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import gc
import itertools
import os
import sys
import time

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import pandas as pd
import torch

import train_ba_vung as TB
import train_toan_quoc as TT
import tour_cosine

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIEM = os.path.join(HERE, "results", "_diem_cosine")
OUT = os.path.join(HERE, "results", "cosine_so_sanh_mo_hinh")
E5_TQ = os.path.join(HERE, "models", "nhung_e5_toan_quoc")
MH = {  # ten: (duong dan, kieu tien xu ly, fp16 khi ma hoa)
    "A": (TT.V2, "phobert", False),
    "C": (os.path.join(HERE, "models", "nhung_phobert_toan_quoc_C"), "phobert", False),
    "bkai": (TB.GOC, "phobert", False),
    "e5": ("intfloat/multilingual-e5-base", "e5", False),
    "bge-m3": ("BAAI/bge-m3", "", True),
    "AITeamVN": ("AITeamVN/Vietnamese_Embedding", "", True),
    "e5-tq": (E5_TQ, "e5", False),
}
# VONG 2 (14/11/2026, SAU KHI TAP TEST DA DONG BANG -> "chua do sach"): them 4 mo hinh tieng Viet / da ngu vua GPU 4 GB;
# 2 mo hinh nho (gte, halong) tinh chinh them bang cung cong thuc e5-tq. Ket qua ghi FILE RIENG (khong de file vong 1).
#   (Qwen3-Embedding / EmbeddingGemma can transformers >= 4.51 - venv dang 4.46, khong nang cap de giu pipeline cu.)
GTE_TQ = os.path.join(HERE, "models", "nhung_gte_toan_quoc")
HALONG_TQ = os.path.join(HERE, "models", "nhung_halong_toan_quoc")
MH2 = {
    "AITeamVN-v2": ("AITeamVN/Vietnamese_Embedding_v2", "", True),
    "gte": ("Alibaba-NLP/gte-multilingual-base", "", False),
    "halong": ("hiieu/halong_embedding", "", False),
    "dvt-phobert": ("dangvantuan/vietnamese-embedding", "phobert", False),
    "gte-tq": (GTE_TQ, "", False),
    "halong-tq": (HALONG_TQ, "", False),
}
# Vong 2b (15/11/2026): train dai hon - tran 10 epoch, dung som khi val MRR khong tang 2 epoch lien tiep, chon epoch
# theo val MRR (quy tac cu, chot truoc khi chay); ghi them nDCG@5 dev nguoi dung moi epoch chi de theo doi.
GTE_TQ10 = os.path.join(HERE, "models", "nhung_gte_toan_quoc_10ep")
HALONG_TQ10 = os.path.join(HERE, "models", "nhung_halong_toan_quoc_10ep")
MH2.update({"gte-tq10": (GTE_TQ10, "", False), "halong-tq10": (HALONG_TQ10, "", False)})
TINH_CHINH = {"gte-tq": ("gte", GTE_TQ, 4), "halong-tq": ("halong", HALONG_TQ, 4),
              "gte-tq10": ("gte", GTE_TQ10, 10), "halong-tq10": ("halong", HALONG_TQ10, 10)}
TIN_MA = {"Alibaba-NLP/gte-multilingual-base", GTE_TQ, GTE_TQ10}  # can trust_remote_code (ma mo hinh tu kho HF)
VONG2 = os.environ.get("VONG2") == "1"
if VONG2:
    MH = {**MH, **MH2}
    OUT = os.path.join(HERE, "results", "cosine_so_sanh_mo_hinh_v2")
KIEU = {"k": "phobert"}
_goc = tour_cosine.chuan_bi
TB.chuan_bi = lambda ten, xs, la_cau_hoi: _goc(KIEU["k"], xs, la_cau_hoi)    # ma_hoa / huan_luyen dung kieu hien tai


def cau_hoi(dl):
    return {"val": dl.tap["val"][0], "test_tour": dl.tap["test_tour"][0],
            "user_dev": [c["cau"] for c in dl.user["dev"]], "user_test": [c["cau"] for c in dl.user["test"]]}


def tinh_chinh_e5(dl, epochs=4, lr=2e-5, bs=32, mini=8, goc="e5", ra=E5_TQ):
    """nhu TB.huan_luyen nhung dong bang embedding tu vung (XLM-R: 192M / 278M tham so nam o day) cho vua GPU 4 GB.
    goc / ra: mo hinh goc (khoa trong MH) va thu muc luu - vong 2 dung lai cho gte va halong (cung cong thuc)."""
    from sentence_transformers import SentenceTransformer, InputExample, losses
    from torch.utils.data import DataLoader
    tour_cosine.dat_seed()
    vd = TB.cap_train(dl, them_ks=False)
    duong, kieu, _ = MH[goc]
    m = SentenceTransformer(duong, device="cuda", trust_remote_code=duong in TIN_MA)
    m.max_seq_length = 128
    m[0].auto_model.embeddings.word_embeddings.weight.requires_grad_(False)
    so = sum(p.numel() for p in m.parameters() if p.requires_grad)
    print(f"== {goc} -> {os.path.basename(ra)}: {len(vd)} bo ba, tham so train {so / 1e6:.0f}M", flush=True)
    ex = [InputExample(texts=_goc(kieu, [t[1]], True) + _goc(kieu, t[2:], False)) for t in vd]
    E5_TQ_ = ra
    loss = losses.CachedMultipleNegativesRankingLoss(m, mini_batch_size=mini)
    tot, ep_tot, t0 = -1, 0, time.time()
    for ep in range(epochs):
        thu_tu = TB.lo_khac_nhom([t[0] for t in vd], bs, ep)
        loader = DataLoader([ex[i] for i in thu_tu], shuffle=False, batch_size=bs)
        m.fit(train_objectives=[(loader, loss)], epochs=1, warmup_steps=int(0.1 * len(loader)) if ep == 0 else 0,
              optimizer_params={"lr": lr}, show_progress_bar=False, use_amp=True)
        mv = TB.dg_cau(TB.diem(m, TB.ma_hoa(m, dl.tap["val"][0], True), dl, "max"), dl, "val")["MRR"]
        ud = TT.dg_user(TB.diem(m, TB.ma_hoa(m, [c["cau"] for c in dl.user["dev"]], True), dl, "max"), dl, "dev")["nDCG@5"]
        print(f"    epoch {ep + 1}: val MRR {mv:.3f} | dev nguoi dung nDCG@5 {ud:.3f} (chi theo doi) "
              f"({time.time() - t0:.0f}s)", flush=True)
        if mv > tot:
            tot, ep_tot = mv, ep + 1
            m.save(E5_TQ_)
        elif ep + 1 - ep_tot >= 2:
            break
    print(f"   chon epoch {ep_tot} (val MRR {tot:.3f})", flush=True)
    del m, loss
    gc.collect()
    torch.cuda.empty_cache()


def diem_mo_hinh(ten):
    from sentence_transformers import SentenceTransformer
    t0 = time.time()
    dl = TT.DuLieu()
    if ten == "e5-tq" and not os.path.exists(E5_TQ):
        KIEU["k"] = "e5"
        tinh_chinh_e5(dl)
    if ten in TINH_CHINH and not os.path.exists(TINH_CHINH[ten][1]):
        goc, ra, n_ep = TINH_CHINH[ten]
        KIEU["k"] = MH[goc][1]
        tinh_chinh_e5(dl, epochs=n_ep, goc=goc, ra=ra)
    duong, KIEU["k"], fp16 = MH[ten]
    m = SentenceTransformer(duong, device="cuda", trust_remote_code=duong in TIN_MA)
    if fp16:
        m.half()
    m.max_seq_length = 256
    S = {k: TB.diem(m, TB.ma_hoa(m, v, True, bs=32), dl, "max") for k, v in cau_hoi(dl).items()}
    os.makedirs(DIEM, exist_ok=True)
    np.savez_compressed(os.path.join(DIEM, f"{ten}.npz"), **S)
    print(f"{ten}: val MRR {TB.dg_cau(S['val'], dl, 'val')['MRR']:.3f} | test MRR "
          f"{TB.dg_cau(S['test_tour'], dl, 'test_tour')['MRR']:.3f} | user test nDCG@5 "
          f"{TT.dg_user(S['user_test'], dl, 'test')['nDCG@5']:.3f} ({time.time() - t0:.0f}s)", flush=True)


def vung_cau(dl, k):
    """tap chi so ung vien (cung vung) cho tung cau cua tap k."""
    if k.startswith("user"):
        return [np.where(np.isin(dl.vung, list(TT.VUNG_APP.get(c["vung"], {c["vung"]}))))[0] for c in dl.user[k[5:]]]
    return [np.where(dl.vung == v)[0] for v in dl.tap[k][2]]


def tong():
    from sentence_transformers import CrossEncoder
    t0 = time.time()
    dl = TT.DuLieu()
    Q = cau_hoi(dl)
    S = {t: dict(np.load(os.path.join(DIEM, f"{t}.npz"))) for t in MH if os.path.exists(os.path.join(DIEM, f"{t}.npz"))}
    Z = {t: {k: TB.z(v) for k, v in s.items()} for t, s in S.items()}
    Z["TF-IDF"] = {k: TB.z(TB.tfidf(dl, v)) for k, v in Q.items()}
    dg = {"user_dev": lambda s: TT.dg_user(s, dl, "dev")["nDCG@5"], "val": lambda s: TB.dg_cau(s, dl, "val")["MRR"]}
    rows = []

    def ghi(ten, cach, s_user, s_tour):
        u, c = TT.dg_user(s_user, dl, "test"), TB.dg_cau(s_tour, dl, "test_tour")
        rows.append(dict(mo_hinh=ten, cach=cach, MRR_test_tour=round(c["MRR"], 4), R1_test_tour=round(c["R@1"], 4),
                         R5_test_tour=round(c["R@5"], 4), nDCG5_user=round(u["nDCG@5"], 4), P1_user=round(u["P@1"], 4),
                         MRR_user=round(u["MRR"], 4)))
        print(f"  {ten:<28} {cach:<44} tour MRR {c['MRR']:.3f} | user nDCG@5 {u['nDCG@5']:.3f}", flush=True)

    def chon(ten_ds, k):
        """trong so (buoc 0,1, tong 1) tot nhat tren tap chon k cho to hop cac mo hinh ten_ds."""
        luoi = [w for w in itertools.product(np.round(np.arange(0, 1.01, 0.1), 1), repeat=len(ten_ds) - 1) if sum(w) <= 1.0001]
        luoi = [tuple(w) + (round(1 - sum(w), 1),) for w in luoi]
        return max(luoi, key=lambda w: dg[k](sum(x * Z[t][k] for x, t in zip(w, ten_ds))))

    def to_hop(ten_ds, w, k):
        return sum(x * Z[t][k] for x, t in zip(w, ten_ds))

    # ---------------- tung mo hinh: rieng le, + TF-IDF
    for t in [x for x in MH if x in Z]:
        ghi(t, "nhieu vector (max)", S[t]["user_test"], S[t]["test_tour"])
        wu, wc = chon([t, "TF-IDF"], "user_dev"), chon([t, "TF-IDF"], "val")
        ghi(t, f"+ TF-IDF (a user {wu[0]}, a tour {wc[0]})", to_hop([t, "TF-IDF"], wu, "user_test"),
            to_hop([t, "TF-IDF"], wc, "test_tour"))
    ghi("TF-IDF", "moc", Z["TF-IDF"]["user_test"], Z["TF-IDF"]["test_tour"])
    # ---------------- ket hop: A + C + TF-IDF (+ mo hinh moi)
    goc = ["A", "C", "TF-IDF"]
    if VONG2 and "C" not in Z:                  # vong 2: mo hinh C da xoa (don o D) -> bo cac to hop can C
        goc = None
    if goc is None:
        R = pd.DataFrame(rows)
        R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
        md = ["# Hướng 2 – vòng 2: thêm 4 mô hình nhúng (CHƯA ĐO SẠCH)", "",
              "**Chưa đo sạch:** chạy 14/11/2026, SAU khi tập test đã đóng băng và đã xem kết quả vòng 1; trọng số + "
              "TF-IDF vẫn chọn trên dev người dùng / val tour, test chỉ để báo cáo. Mô hình mới: AITeamVN-v2, gte "
              "(Alibaba gte-multilingual-base), halong (hiieu/halong_embedding), dvt-phobert "
              "(dangvantuan/vietnamese-embedding) – không tinh chỉnh; gte-tq, halong-tq – tinh chỉnh trên câu TRAIN toàn "
              "quốc, cùng công thức e5-tq (đóng băng embedding từ vựng, GPU 4 GB). A, bkai, e5, bge-m3, AITeamVN chấm "
              "lại cùng lần chạy; C và e5-tq (đã xóa) xem `cosine_so_sanh_mo_hinh.md`.", "",
              f"{len(Q['test_tour'])} câu tour test (MRR, xếp hạng trong cùng vùng); {len(Q['user_test'])} câu người "
              f"dùng test (nDCG@5); {len(Q['user_dev'])} câu dev người dùng để chọn trọng số.", "",
              R.to_string(index=False), ""]
        open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
        print(f"({time.time() - t0:.0f}s)")
        return
    wu0, wc0 = chon(goc, "user_dev"), chon(goc, "val")
    ghi("A + C + TF-IDF", f"w user {wu0} / tour {wc0}", to_hop(goc, wu0, "user_test"), to_hop(goc, wc0, "test_tour"))
    for t in [x for x in MH if x in Z and x not in ("A", "C")]:
        ds = goc + [t]
        wu, wc = chon(ds, "user_dev"), chon(ds, "val")
        ghi(f"A + C + TF-IDF + {t}", f"w user {wu} / tour {wc}", to_hop(ds, wu, "user_test"), to_hop(ds, wc, "test_tour"))
    if VONG2:                                   # vong 2: reranker da do o vong 1 (khong doi) -> bo qua
        R = pd.DataFrame(rows)
        R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
        md = ["# Hướng 2 – vòng 2: thêm 4 mô hình nhúng (CHƯA ĐO SẠCH)", "",
              "**Chưa đo sạch:** chạy 14/11/2026, SAU khi tập test đã đóng băng và đã xem kết quả vòng 1; trọng số vẫn "
              "chọn trên dev người dùng / val tour, test chỉ để báo cáo. Mô hình mới: AITeamVN-v2, gte (Alibaba "
              "gte-multilingual-base), halong (hiieu/halong_embedding), dvt-phobert (dangvantuan/vietnamese-embedding) "
              "– không tinh chỉnh; gte-tq, halong-tq – tinh chỉnh trên câu TRAIN toàn quốc, cùng công thức e5-tq "
              "(đóng băng embedding từ vựng, GPU 4 GB).", "",
              f"{len(Q['test_tour'])} câu tour test (MRR, xếp hạng trong cùng vùng); {len(Q['user_test'])} câu người "
              f"dùng test (nDCG@5); {len(Q['user_dev'])} câu dev người dùng để chọn trọng số.", "",
              R.to_string(index=False), ""]
        open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
        print(f"({time.time() - t0:.0f}s)")
        return
    # ---------------- xep hang lai top-10 cua A + C + TF-IDF bang bge-reranker-v2-m3
    ce = CrossEncoder("BAAI/bge-reranker-v2-m3", device="cuda", max_length=384)
    ce.model.half()
    tai_lieu = [" ".join(d)[:1200] for d in dl.tai_lieu]
    rng = np.random.default_rng(0)
    cs_val = np.sort(rng.choice(len(Q["val"]), 800, replace=False))
    ket = {"user_dev": to_hop(goc, wu0, "user_dev"), "user_test": to_hop(goc, wu0, "user_test"),
           "val": to_hop(goc, wc0, "val"), "test_tour": to_hop(goc, wc0, "test_tour")}
    top, diem_ce = {}, {}
    for k in ket:
        vc = vung_cau(dl, k)
        idx = cs_val if k == "val" else np.arange(len(Q[k]))
        top[k] = {i: vc[i][np.argsort(-ket[k][i, vc[i]])[:10]] for i in idx}
        cap = [(Q[k][i], tai_lieu[j]) for i in idx for j in top[k][i]]
        d = ce.predict(cap, batch_size=32, show_progress_bar=False)
        diem_ce[k], p = {}, 0
        for i in idx:
            diem_ce[k][i] = d[p:p + len(top[k][i])]
            p += len(top[k][i])
        print(f"  reranker {k}: {len(cap)} cap ({time.time() - t0:.0f}s)", flush=True)

    def xep_lai(k, w):
        s = ket[k].copy()
        for i, tt in top[k].items():
            zc = (diem_ce[k][i] - diem_ce[k][i].mean()) / (diem_ce[k][i].std() + 1e-9)
            ze = (s[i, tt] - s[i, tt].mean()) / (s[i, tt].std() + 1e-9)
            s[i, tt] = 100 + w * zc + (1 - w) * ze
        return s
    W = np.round(np.arange(0, 1.01, 0.1), 1)
    wu = max(W, key=lambda w: TT.dg_user(xep_lai("user_dev", w), dl, "dev")["nDCG@5"])
    val_sub = lambda s: TB.dg_cau(s, dl, "val")["MRR"]       # chi cau trong cs_val duoc xep lai; cac cau khac khong doi
    wc = max(W, key=lambda w: val_sub(xep_lai("val", w)))
    ghi("A + C + TF-IDF -> reranker", f"w user {wu} / tour {wc}", xep_lai("user_test", wu), xep_lai("test_tour", wc))
    ghi("A + C + TF-IDF -> reranker", "chi reranker (w = 1)", xep_lai("user_test", 1.0), xep_lai("test_tour", 1.0))
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    md = ["# Hướng 2 – thử các mô hình nhúng câu khác + xếp hạng lại (bộ toàn quốc)", "",
          f"Đánh giá như `train_toan_quoc.py`: {len(Q['test_tour'])} câu tour test (MRR, xếp hạng trong cùng vùng) và "
          f"{len(Q['user_test'])} câu người dùng thật test (nDCG@5). Trọng số chọn trên {len(Q['user_dev'])} câu dev người dùng / tập val tour.", "",
          R.to_string(index=False), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    if sys.argv[1] == "diem":
        diem_mo_hinh(sys.argv[2])
    else:
        tong()

# -*- coding: utf-8 -*-
"""
CHON TRONG SO TRON DO PHO BIEN cho muc "Danh cho ban" (ung_dung/kham_pha.py: diem = log he_so ho so + LAMBDA * z(log pho bien)).

Du lieu: nhat ky BAN THUC (mo_phong_ban_thuc.py, du_lieu_train/toan_quoc/ban_thuc/*.db) - KHONG phai nguoi dung that. Moi phien:
phat lai TOAN BO phan hoi (Thich / Them / Khong thich / Doi / Chot) vao ho so HoSo, roi xep cac diem CHUA phan hoi trong
vung; dap an = diem NGUOI THAT do da ghe (file *_so_thich.json) ma chua co trong phan hoi. Chi so NDCG@8 (8 the tren trang).
Chia theo phien (tap_cua: md5 60/20/20): chon LAMBDA tren B cua cau hinh chinh (pbm), bao cao MOT LAN tren C; kiem tra do
ben tren C cua 9 cau hinh con lai. Moc: chi he so ho so (LAMBDA = 0), chi pho bien.
Ra: results/tron_pho_bien.md, models/tron_pho_bien.json (app doc LAMBDA).
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/chon_tron_pho_bien.py
"""
import copy
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
from tao_du_lieu_tu_app import tap_cua  # noqa: E402

D = os.path.join(HERE, "du_lieu_train", "toan_quoc", "ban_thuc")
CAU_HINH = ["pbm", "nav", "info", "perfect", "eta05", "eta2", "che0", "che05", "seed1", "seed2"]
LUOI = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 64.0]
HO_SO = {"giu": "giu", "them": "giu", "luu": "giu", "bo": "bo", "doi": "doi", "chot": "chot", "bo_luu": "bo"}


def nguon_phien(bo, ten_db):
    """ma phien -> nguon nguoi that (tour / yfcc / commons): tai tao thu tu tron cua mo_phong_ban_thuc.py (cung seed),
    kiem tra khop tung tap diem voi *_so_thich.json."""
    from mo_phong_ban_thuc import ho_so_that
    ch = json.load(open(os.path.join(D, f"{ten_db}_cau_hinh.json"), encoding="utf-8"))
    hs = ho_so_that(bo)
    np.random.default_rng(ch["seed"]).shuffle(hs)
    st_ = json.load(open(os.path.join(D, f"{ten_db}_so_thich.json"), encoding="utf-8"))
    ra = {f"bt{p:05d}": x[3] for p, x in enumerate(hs)}
    assert all(sorted(int(k) for k in hs[p][4]) == st_[f"bt{p:05d}"] for p in range(len(hs))), "khong khop thu tu"
    return ra


CF = {}


def cf_A(bo):
    if not CF:
        from kham_pha import dong_xuat_hien
        CF["C"], CF["n"] = dong_xuat_hien(bo, ("A",))
    return CF["C"], CF["n"]


def phien(bo, goc, kp, ten_db):
    """-> list dict(ma_phien, tap, ung (np), he (np log he so), z (np z pho bien), dap (bool np))."""
    vt = {(d["ten"], d["vung"]): k for k, d in enumerate(bo.dd)}
    ng = nguon_phien(bo, ten_db)
    rel = {k: set(v) for k, v in json.load(open(os.path.join(D, f"{ten_db}_so_thich.json"), encoding="utf-8")).items()}
    sk = pd.read_sql("SELECT ma_phien, loai, ten, vung FROM su_kien ORDER BY id",
                     sqlite3.connect(os.path.join(D, f"{ten_db}.db")))
    ra = []
    for mp, g in sk.groupby("ma_phien", sort=False):
        hs = copy.copy(goc)
        hs.w = {}
        vung = None
        for r in g.itertuples():
            k = vt.get((r.ten, r.vung))
            if k is None:
                continue
            vung = vung or r.vung
            if r.loai in HO_SO:
                hs.cap_nhat(HO_SO[r.loai], k)
        he = hs.he_so()
        if not he or vung is None:
            continue
        ung = np.array([k for k in kp.ung_vien(vung) if hs.w.get(k, 0) == 0])
        dap = np.array([k in rel.get(mp, set()) for k in ung])
        if len(ung) < 2 or not dap.any():
            continue
        p = kp.pop[ung]
        Ca, na = cf_A(bo)
        thich = [k for k, w in hs.w.items() if w > 0]
        cf = sum(Ca[i, ung] / max(na[i], 1) for i in thich) if thich else np.zeros(len(ung))
        ra.append(dict(cf=np.asarray(cf, float),ma_phien=mp, tap=tap_cua(mp), nguon=ng.get(mp), he=np.log([he.get(k, 1.0) for k in ung]),
                       z=(p - p.mean()) / (p.std() + 1e-9), dap=dap))
    return ra


def ndcg8(s, dap):
    top = np.argsort(-s, kind="stable")[:8]
    dcg = (dap[top] / np.log2(np.arange(2, len(top) + 2))).sum()
    idcg = (1 / np.log2(np.arange(2, min(dap.sum(), 8) + 2))).sum()
    return dcg / idcg


def cham(ds, lam):
    if isinstance(lam, tuple):                                    # ("cf", mu): tong P(j|i) + mu * z(pho bien)
        return np.array([ndcg8(x["cf"] + lam[1] * x["z"] + 1e-6 * x["z"], x["dap"]) for x in ds])
    if lam == "pho_bien":
        return np.array([ndcg8(x["z"], x["dap"]) for x in ds])
    return np.array([ndcg8(x["he"] + lam * x["z"] + 1e-6 * x["z"], x["dap"]) for x in ds])


def bootstrap(a, b, n=2000, seed=0):
    r = np.random.default_rng(seed)
    d = a - b
    bs = [d[r.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    from ca_nhan_hoa import HoSo
    from kham_pha import KhamPha
    from lap_lich_vn import BoLapLichVN
    bo = BoLapLichVN()
    goc, kp = HoSo(bo), KhamPha(bo)
    P = phien(bo, goc, kp, "pbm")
    B, C = [x for x in P if x["tap"] == "B"], [x for x in P if x["tap"] == "C"]
    luoi = pd.DataFrame([dict(LAMBDA=l, NDCG8_B=cham(B, l).mean()) for l in LUOI])
    tot = float(luoi.sort_values("NDCG8_B", ascending=False).iloc[0].LAMBDA)
    print(luoi.to_string(index=False), "\nchon", tot)
    kq, ss = [], []
    chinh = cham(C, tot)
    mu = max([0.0, 0.03, 0.1, 0.3, 1.0, 3.0], key=lambda m: cham(B, ("cf", m)).mean())   # phuong an thu: CF tu diem da thich
    for ten, l in [(f"**Trộn, λ = {tot}**", tot), ("Chỉ hồ sơ (λ = 0)", 0.0), ("λ = 0,5 (đặt tay trước đây)", 0.5),
                   ("Chỉ phổ biến", "pho_bien"), (f"Lọc cộng tác Σ P(j|i) qua điểm đã thích + {mu}·z(phổ biến)", ("cf", mu))]:
        r = cham(C, l)
        kq.append(dict(cach=ten, NDCG8_C=r.mean()))
        if l != tot:
            ss.append((ten, bootstrap(chinh, r)))
    ben = []
    for ch in CAU_HINH[1:]:
        Cx = [x for x in phien(bo, goc, kp, ch) if x["tap"] == "C"]
        a_, h_, p_ = cham(Cx, tot), cham(Cx, 0.0), cham(Cx, "pho_bien")
        ben.append(dict(cau_hinh=ch, so_phien=len(Cx), tron=a_.mean(), chi_ho_so=h_.mean(), chi_pho_bien=p_.mean(),
                        tron_hon_ho_so=bootstrap(a_, h_)[1] > 0, tron_hon_pho_bien=bootstrap(a_, p_)[1] > 0))
    # theo nguon nguoi that tren C (gop C cua 10 cau hinh de du so phien ca nhan)
    theo = []
    tat_ca = C + [x for ch in CAU_HINH[1:] for x in phien(bo, goc, kp, ch) if x["tap"] == "C"]
    for ten_n, nh in [("hành trình tour", {"tour"}), ("người chụp ảnh (cá nhân)", {"yfcc", "commons"})]:
        X = [x for x in tat_ca if x["nguon"] in nh]
        a_, h_, p_ = cham(X, tot), cham(X, 0.0), cham(X, "pho_bien")
        d_ = bootstrap(a_, p_)
        theo.append(dict(nguon=ten_n, so_phien=len(X), tron=a_.mean(), chi_ho_so=h_.mean(), chi_pho_bien=p_.mean(),
                         tron_tru_pho_bien=f"{d_[0]:+.3f} [{d_[1]:+.3f}; {d_[2]:+.3f}]"))
    Tn = pd.DataFrame(theo)
    print(Tn.to_string(index=False))
    K, Bn = pd.DataFrame(kq), pd.DataFrame(ben)
    print(K.to_string(index=False)); print(Bn.to_string(index=False))
    for t, v in ss:
        print(" ", t, [round(x, 4) for x in v])
    json.dump(dict(LAMBDA=tot, chon_tren="B ban thuc (pbm)", NDCG8_C=round(float(chinh.mean()), 4)),
              open(os.path.join(HERE, "models", "tron_pho_bien.json"), "w", encoding="utf-8"), indent=1)

    def md(df):
        hang = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            hang.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(hang)
    dong = ["# Trọng số trộn độ phổ biến cho “Dành cho bạn”", "",
            "> Dữ liệu **bán thực** (`mo_phong_ban_thuc.py`) – không phải người dùng thật. Sở thích = điểm người thật đã "
            "ghé; phản hồi theo mô hình click đã công bố (xem `phan_hoi_ban_thuc.md`).", "",
            "Mỗi phiên: phát lại toàn bộ phản hồi vào hồ sơ, xếp các điểm chưa phản hồi trong vùng bằng "
            "`log hệ số hồ sơ + λ · z(log phổ biến)`; đáp án = điểm người thật đã ghé. NDCG@8. Chia theo phiên: "
            f"B {len(B)}, C {len(C)} phiên (cấu hình chính pbm).", "",
            "## Lưới trên B", "", md(luoi), "", f"Chọn **λ = {tot}** (gần như xếp theo phổ biến, hồ sơ chỉ phân định khi "
            "ngang nhau). Phương án thử thêm: lọc cộng tác Σ P(j|i) từ đồng xuất hiện tập A qua các điểm đã thích "
            f"(trọng số phổ biến μ chọn trên B = {mu}).", "", "## Kết quả trên C (báo cáo một lần)", "",
            md(K), "", "Chênh NDCG@8 của cách trộn đã chọn (bootstrap 2.000 lần, KTC 95 %):", ""]
    dong += [f"- so với {t}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''}" for t, (d, lo, hi) in ss]
    dong += ["", "## Độ bền trên C của 9 cấu hình hành vi khác (cùng λ)", "", md(Bn), "",
             "## Theo nguồn người thật (C của cả 10 cấu hình, phiên lặp lại cùng người ở các cấu hình)", "", md(Tn), "",
             "**Kết luận:** trên dữ liệu này, hồ sơ cá nhân (Rocchio trên vector mô tả) và lọc cộng tác từ điểm đã thích "
             "**không hơn** xếp theo phổ biến – kể cả nhóm người chụp ảnh cá nhân. λ = 0,5 đặt tay trước đây kém rõ. App "
             "dùng λ chọn trên B; cá nhân hóa chỉ đáng tin hơn khi có dữ liệu người dùng thật.", "",
             "Hạn chế: chọn trên dữ liệu bán thực – cần kiểm lại khi có người dùng thật; 77 % “người” là hành trình tour "
             "nên sở thích thiên về điểm nổi tiếng (có lợi cho phổ biến)."]
    open(os.path.join(HERE, "results", "tron_pho_bien.md"), "w", encoding="utf-8").write("\n".join(dong))


if __name__ == "__main__":
    main()

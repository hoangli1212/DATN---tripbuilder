import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
CHON HE SO DIEU CHUAN C cho 7 bo phan loai cua hieu_cau_ml.py (truoc: dat tay 2 / 4 / 10).

- Bo gan nhan chuoi (B/I/O), moi nguoi / tong (ca cau va cua so tien), theo ngay, nhip: hoc tren 10.000 cau sinh (seed 0),
  danh gia tren 3.000 cau sinh DOC LAP (seed 1) - F1 macro (gan nhan: F1 tren cac nhan khac 'O').
- Phan nhom so thich, the bien / nui: KIEM DINH CHEO 5 phan THEO CUM GOC (moi cum tu dien va cac bien the cua no
  nam cung 1 phan) -> do kha nang hieu cum CHUA GAP, khong phai nho bien the.
- Luoi C = {0,25; 0,5; 1; 2; 4; 8; 16; 32}; hoa (chenh < 0,002) -> chon C NHO NHAT (dieu chuan manh nhat).
Bo cau thu nguoi viet (cau_thu*.json) KHONG dung o day - chi do 1 lan sau khi chon.
CHAY: python toi_uu_hieu_cau.py   -> results/toi_uu_hieu_cau.md
"""
import os
import random

import numpy as np
from sklearn.feature_extraction import FeatureHasher
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold

import hieu_cau_ml as H

LUOI = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results")


def chon(diem):
    best = max(diem.values())
    return min(c for c, v in diem.items() if v >= best - 0.002)


def cum_nhom(tu_dien, bien_the):
    cum, nhan, goc = [], [], []
    for g, ds in tu_dien:
        for i, c in enumerate(ds):
            for v in bien_the(c):
                cum.append(v)
                nhan.append(g)
                goc.append(f"{g}|{i}")
    return cum, np.array(nhan), np.array(goc)


def cv_nhom(cum, nhan, goc):
    out = {}
    for C in LUOI:
        f = []
        for tr, te in GroupKFold(5).split(cum, nhan, goc):
            vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)).fit([cum[i] for i in tr])
            m = LogisticRegression(C=C, max_iter=2000).fit(vec.transform([cum[i] for i in tr]), nhan[tr])
            f.append(f1_score(nhan[te], m.predict(vec.transform([cum[i] for i in te])), average="macro"))
        out[C] = float(np.mean(f))
    return out


def main():
    ket = {}
    # ---- phan nhom so thich + the thien nhien (CV theo cum goc)
    cum, nhan, goc = cum_nhom(list(H.NHOM_THICH.items()) + [("Khác", H.KHAC)],
                              lambda c: [c, f"di {c}", f"cac {c}", f"nhung {c}", f"kham pha {c}", f"{c} dia phuong",
                                         f"tim {c}"])
    ket["nhom"] = cv_nhom(cum, nhan, goc)
    cum, nhan, goc = cum_nhom(list(H.THE_THIEN_NHIEN.items()), lambda c: [c, f"di {c}", f"cac {c}", f"kham pha {c}"])
    ket["the"] = cv_nhom(cum, nhan, goc)
    print("nhom / the xong", flush=True)
    # ---- du lieu sinh: hoc seed 0, danh gia seed 1
    r0, r1 = random.Random(0), random.Random(1)
    du_tr = [H.sinh_cau(r0) for _ in range(10000)]
    du_te = [H.sinh_cau(r1) for _ in range(3000)]
    hs = FeatureHasher(n_features=2 ** 19, input_type="string", alternate_sign=False)
    Xtr = hs.transform([f for toks, _, _ in du_tr for f in H.dac_trung_tu(toks)])
    ytr = np.array([l for _, lab, _ in du_tr for l in lab])
    Xte = hs.transform([f for toks, _, _ in du_te for f in H.dac_trung_tu(toks)])
    yte = np.array([l for _, lab, _ in du_te for l in lab])
    nh = sorted(set(ytr) - {"O"})
    ket["gan_nhan"] = {}
    for C in LUOI:
        m = LogisticRegression(C=C, max_iter=400, solver="saga").fit(Xtr, ytr)
        ket["gan_nhan"][C] = float(f1_score(yte, m.predict(Xte), labels=nh, average="macro"))
        print("gan_nhan", C, round(ket["gan_nhan"][C], 4), flush=True)
    vc = TfidfVectorizer(analyzer="word", ngram_range=(1, 3), min_df=2).fit([" ".join(t) for t, _, _ in du_tr])
    Ctr = vc.transform([" ".join(t) for t, _, _ in du_tr])
    Cte = vc.transform([" ".join(t) for t, _, _ in du_te])
    for ten in ("moi_nguoi", "theo_ngay", "nhip"):
        ytr_ = [m[ten] for _, _, m in du_tr]
        yte_ = [m[ten] for _, _, m in du_te]
        ket[ten] = {C: float(f1_score(yte_, LogisticRegression(C=C, max_iter=2000).fit(Ctr, ytr_).predict(Cte),
                                      average="macro")) for C in LUOI}
    ht = FeatureHasher(n_features=2 ** 16, input_type="string", alternate_sign=False)

    def mau(du):
        return [(H.dac_trung_tien(t, *H.cum_tien(l), m["so_nguoi"]), m["moi_nguoi"]) for t, l, m in du if H.cum_tien(l)]
    mtr, mte = mau(du_tr), mau(du_te)
    Ttr, Tte = ht.transform([f for f, _ in mtr]), ht.transform([f for f, _ in mte])
    ket["tien"] = {C: float(f1_score([y for _, y in mte], LogisticRegression(C=C, max_iter=2000).fit(
        Ttr, [y for _, y in mtr]).predict(Tte), average="macro")) for C in LUOI}
    # ---- bang
    md = ["# Chọn hệ số điều chuẩn C cho bộ hiểu câu (`toi_uu_hieu_cau.py`)", "",
          "F1 macro. Gán nhãn và các bộ phân loại câu: học trên 10.000 câu sinh (seed 0), đo trên 3.000 câu sinh độc "
          "lập (seed 1). Nhóm sở thích và thẻ biển / núi: kiểm định chéo 5 phần theo cụm gốc (đo trên cụm chưa gặp). "
          "Hòa (chênh < 0,002) thì chọn C nhỏ nhất.", "",
          "| Bộ phân loại | C cũ (đặt tay) | " + " | ".join(f"C={c:g}" for c in LUOI) + " | **C chọn** |",
          "|---|---|" + "---|" * len(LUOI) + "---|"]
    chon_ = {}
    for ten, d in ket.items():
        chon_[ten] = chon(d)
        md.append(f"| {ten} | {H.C_MO_HINH[ten]:g} | " + " | ".join(f"{d[c]:.4f}" for c in LUOI) +
                  f" | **{chon_[ten]:g}** |")
    md += ["", "C chọn: `" + repr(chon_) + "`"]
    open(os.path.join(R, "toi_uu_hieu_cau.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

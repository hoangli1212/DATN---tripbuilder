# -*- coding: utf-8 -*-
"""
NHAN DIEN TEN DIA DIEM (NER) trong van ban lich trinh tour bang HOC MAY, huan luyen tu NHAN YEU (weak labels):
cac cum IN DAM ma cong ty du lich danh dau trong mo ta (tour_web.py luu o truong "in_dam").

1. NHAN YEU: cum in dam -> bo cum co chu so / dau ":" / VIET HOA TOAN BO / tu chung (Sáng, Trưa, BỮA ĂN, Lưu ý...),
   khach san / hang bay; cat ve phan ten rieng (tu am tiet viet hoa dau tien - hoac tu loai dia diem dung ngay truoc
   - den am tiet viet hoa cuoi). Chi dung ngay co >= 2 cum hop le (cong ty co thoi quen in dam ten dia diem).
   Dung ca tour nuoc ngoai de hoc (cach viet tieng Viet giong nhau); danh gia CHI tren tour trong nuoc.
2. MO HINH: gan nhan tung am tiet B / I / O bang Logistic Regression (scikit-learn) tren dac trung thua:
   am tiet (chu thuong) va lan can +-2, hinh dang (Hoa / HOA / thuong / so / dau), cap am tiet, tu loai dia diem,
   dong tu dan ("tham quan", "viếng", "khám phá"...), dau dong / sau dau cau, va KET QUA KHOP TU DIEN (tour_chuoi)
   lam dac trung. Giai ma: B mo cum, I noi tiep; I dung sau O -> mo cum moi.
3. DANH GIA: chia 80/20 THEO TOUR (seed 0), so khop cum chinh xac voi nhan yeu: precision / recall / F1;
   so voi cach DO TU DIEN hien co (tour_chuoi.tim_ten).
4. AP DUNG cho moi ngay cua tour trong nuoc (ca nguon khong co in dam, vd Vietravel) -> data_tour/ner_cum.jsonl

Han che: nhan yeu khong day du (cong ty khong in dam moi dia diem) -> "O" co the la ten that bi bo sot; precision
do duoc la can duoi.

CHAY (tu thu muc tripbuilder):
    python xu_ly/tour_ner.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import glob
import json
import os
import random
import re
import time
import unicodedata

import numpy as np
from sklearn.feature_extraction import FeatureHasher
from sklearn.linear_model import LogisticRegression

import tour_chuoi as tc

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
TOK = re.compile(r"\w+|[^\w\s]", re.UNICODE)
DONG_TU = {"tham", "quan", "viếng", "khám", "phá", "ghé", "thăm", "chiêm", "ngưỡng", "check", "in", "dạo", "đến", "tới",
           "qua", "đi", "lên", "xuống", "chinh", "phục", "ngắm", "trải", "nghiệm", "visit", "explore", "to", "at"}
DAU_1 = {d.split()[0] for d in tc.DAU}
BO_IN_DAM = re.compile(r"\d|:|>>>|khách sạn|hotel|resort|airlines|airline|airways|vietjet|bamboo|hãng|"
                       r"^(sáng|trưa|chiều|tối|buổi|bữa|lưu ý|ghi chú|khi |giá|quý khách|hướng dẫn)", re.I)


def chuan_tok(s):
    return TOK.findall(unicodedata.normalize("NFC", s))


def hoa(t):
    return t[:1].isupper()


def cat_ten(cum):
    """Cum in dam -> danh sach am tiet cua phan ten rieng (hoac None)."""
    if BO_IN_DAM.search(cum):
        return None
    w = [t for t in chuan_tok(cum) if re.match(r"\w", t)]
    if not w or len(w) > 10:
        return None
    if all(t.isupper() for t in w if len(t) > 1):
        return None
    idx = [i for i, t in enumerate(w) if hoa(t)]
    if not idx:
        return None
    a, b = idx[0], idx[-1]
    if a > 0 and w[a - 1].lower() in DAU_1:          # "chùa Linh Ứng" -> giu ca "chùa"
        a -= 1
    if a == 0 and b == 0 and len(w) > 1:              # chi chu dau cau viet hoa ("Trải nghiệm hái...") -> bo
        return None
    ten = w[a:b + 1]
    if len(ten) == 1 and ten[0].lower() in tc.TU_CHUNG | {"sáng", "trưa", "chiều", "tối"}:
        return None
    return ten


def gan_nhan(tok, cac_ten):
    """Gan B/I/O cho day am tiet theo cac ten (tim lan xuat hien dau tien chua bi gan)."""
    y = ["O"] * len(tok)
    low = [t.lower() for t in tok]
    for ten in cac_ten:
        tl = [t.lower() for t in ten]
        n = len(tl)
        for i in range(len(tok) - n + 1):
            if low[i:i + n] == tl and all(v == "O" for v in y[i:i + n]):
                y[i] = "B"
                for j in range(i + 1, i + n):
                    y[j] = "I"
                break
    return y


def khop_tu_dien(tok, d, d_kd, anh):
    """Nhu tour_chuoi.tim_ten nhung tra ve VI TRI (i, n) cua cac cum khop (tren day am tiet co ca dau cau)."""
    w_idx = [i for i, t in enumerate(tok) if re.match(r"\w", t)]
    goc = [tok[i] for i in w_idx]
    low = [t.lower() for t in goc]
    if anh:
        low = [tc.bo_dau(t) for t in low]
    out, i = [], 0
    while i < len(goc):
        ok = False
        for n in range(min(8, len(goc) - i), 1, -1):
            k = " ".join(low[i:i + n])
            ks = d_kd.get(k, []) if anh else ([k] if k in d else [])
            if not ks:
                continue
            h = tc.so_am_dau(ks[0])
            hz = [hoa(t) for t in goc[i + max(h, 1):i + n]]
            if h == 0:
                hz = [hoa(goc[i])] + hz
            if not any(hz) or (h == 0 and not hoa(goc[i])):
                continue
            if h == 0 and all(t.isupper() for t in goc[i:i + n] if len(t) > 1):
                continue
            out.append((w_idx[i], w_idx[i + n - 1] + 1))
            i += n
            ok = True
            break
        if not ok:
            i += 1
    return out


def hinh(t):
    if re.match(r"\d", t):
        return "so"
    if not re.match(r"\w", t):
        return "dau"
    if t.isupper() and len(t) > 1:
        return "HOA"
    return "Hoa" if hoa(t) else "thuong"


def dac_trung(tok, gaz):
    """Dac trung cho tung am tiet (danh sach chuoi 'ten=gia_tri')."""
    g = ["O"] * len(tok)
    for a, b in gaz:
        g[a] = "B"
        for j in range(a + 1, b):
            g[j] = "I"
    low = [t.lower() for t in tok]
    sh = [hinh(t) for t in tok]
    X = []
    for i in range(len(tok)):
        def w(k):
            j = i + k
            return low[j] if 0 <= j < len(tok) else ("<S>" if j < 0 else "</S>")

        def s(k):
            j = i + k
            return sh[j] if 0 <= j < len(tok) else "bien"
        f = [f"w={w(0)}", f"w-1={w(-1)}", f"w+1={w(1)}", f"w-2={w(-2)}", f"w+2={w(2)}",
             f"s={s(0)}", f"s-1={s(-1)}", f"s+1={s(1)}", f"s-1s={s(-1)}|{s(0)}", f"ss+1={s(0)}|{s(1)}",
             f"w-1w={w(-1)}|{w(0)}", f"ww+1={w(0)}|{w(1)}", f"gaz={g[i]}", f"gaz-1={g[i - 1] if i else 'O'}",
             f"gaz+1={g[i + 1] if i + 1 < len(tok) else 'O'}",
             f"dau={w(0) in DAU_1}", f"dau-1={w(-1) in DAU_1}", f"dt-1={w(-1) in DONG_TU}", f"dt-2={w(-2) in DONG_TU}",
             f"s|gaz={s(0)}|{g[i]}", f"s-1|w={s(-1)}|{s(0)}|{w(-1) in DAU_1}", "bias"]
        X.append(f)
    return X


def giai_ma(y):
    """B/I/O -> danh sach (a, b)."""
    out, a = [], None
    for i, l in enumerate(list(y) + ["O"]):
        if l == "B" or (l == "I" and a is None):
            if a is not None:
                out.append((a, i))
            a = i
        elif l == "O" and a is not None:
            out.append((a, i))
            a = None
    return out


def viterbi(logp, logT, lab):
    """Giai ma chuoi nhan tot nhat: logp (n x 3) = log P(nhan | am tiet), logT (3 x 3) = log P(nhan sau | nhan truoc)."""
    n = len(logp)
    dp = logp[0] + np.where(np.array(lab) == "I", -1e9, 0.0)
    bt = np.zeros((n, 3), int)
    for i in range(1, n):
        s = dp[:, None] + logT
        bt[i] = s.argmax(0)
        dp = s.max(0) + logp[i]
    y = [int(dp.argmax())]
    for i in range(n - 1, 0, -1):
        y.append(bt[i][y[-1]])
    return [lab[j] for j in y[::-1]]


def prf_chong(du, that):
    """Khop MOT PHAN: cum du doan dung neu chong lap >= 1 am tiet voi 1 nhan (moi nhan dung toi da 1 lan)."""
    tp_p = sum(any(a < d and c < b for c, d in t) for p, t in zip(du, that) for a, b in p)
    tp_r = sum(any(a < d and c < b for a, b in p) for p, t in zip(du, that) for c, d in t)
    np_, nt = sum(len(p) for p in du), sum(len(t) for t in that)
    p, r = tp_p / max(np_, 1), tp_r / max(nt, 1)
    return dict(precision=round(p, 3), recall=round(r, 3), f1=round(2 * p * r / max(p + r, 1e-9), 3))


def prf(du, that):
    tp = sum(len(set(p) & set(t)) for p, t in zip(du, that))
    np_, nt = sum(len(p) for p in du), sum(len(t) for t in that)
    p, r = tp / max(np_, 1), tp / max(nt, 1)
    return dict(precision=round(p, 3), recall=round(r, 3), f1=round(2 * p * r / max(p + r, 1e-9), 3), so_du_doan=np_,
                so_nhan=nt)


def main():
    t0 = time.time()
    d, d_kd = tc.tu_dien()
    print(f"tu dien {len(d)} ten ({time.time() - t0:.0f}s)", flush=True)
    docs = []          # (url, ngay, trong_nuoc, tokens, nhan|None, gaz)
    for f in sorted(glob.glob(os.path.join(HERE, "data_tour", "*", "*.json"))):
        t = json.load(open(f, encoding="utf-8"))
        t.setdefault("nguon", "vietravel")
        tn = tc.trong_nuoc(t)
        anh = t["nguon"] in tc.NGUON_ANH
        for nd in t["ngay"]:
            mo_ta = re.split(r"\n(Giá tour|Giá từ|Bao gồm|Không bao gồm|Điều kiện|Lưu ý|Ghi chú|Inclusions|Price)\b",
                             nd["mo_ta"])[0]
            mo_ta = tc.DIEM_HEN.sub(" ", mo_ta)[:4000]
            tok = chuan_tok(nd["tieu_de"] + " . " + mo_ta)
            if len(tok) < 5:
                continue
            ten = [x for x in (cat_ten(c) for c in nd.get("in_dam", [])) if x]
            nhan = gan_nhan(tok, ten) if len(ten) >= 2 else None
            docs.append(dict(url=t["url"], ngay=nd["ngay"], tn=tn, anh=anh, tok=tok, y=nhan,
                             gaz=khop_tu_dien(tok, d, d_kd, anh)))
    co_nhan = [x for x in docs if x["y"] is not None]
    print(f"{len(docs)} ngay | co nhan yeu: {len(co_nhan)} ({sum(x['tn'] for x in co_nhan)} trong nuoc) | "
          f"{sum(len(x['tok']) for x in co_nhan)} am tiet ({time.time() - t0:.0f}s)", flush=True)
    # chia theo TOUR (url)
    urls = sorted({x["url"] for x in co_nhan})
    random.Random(0).shuffle(urls)
    test_u = set(urls[:len(urls) // 5])
    tr = [x for x in co_nhan if x["url"] not in test_u]
    te = [x for x in co_nhan if x["url"] in test_u and x["tn"]]
    hasher = FeatureHasher(n_features=2 ** 20, input_type="string", alternate_sign=False)

    def ma_tran(ds):
        return hasher.transform([f for x in ds for f in dac_trung(x["tok"], x["gaz"])])
    Xtr = ma_tran(tr)
    ytr = np.array([l for x in tr for l in x["y"]])
    print(f"train {len(tr)} ngay, {Xtr.shape[0]} am tiet (B {np.mean(ytr == 'B'):.3f}, I {np.mean(ytr == 'I'):.3f}) "
          f"| test {len(te)} ngay trong nuoc ({time.time() - t0:.0f}s)", flush=True)
    clf = LogisticRegression(C=0.5, max_iter=300, solver="saga", class_weight={"O": 1.0, "B": 2.0, "I": 2.0})
    clf.fit(Xtr, ytr)
    print(f"da huan luyen ({time.time() - t0:.0f}s)", flush=True)
    lab = list(clf.classes_)
    # ma tran chuyen nhan hoc tu train (lam tron Laplace); cam O -> I
    T = np.ones((3, 3))
    for x in tr:
        for a, b in zip(x["y"][:-1], x["y"][1:]):
            T[lab.index(a), lab.index(b)] += 1
    T[lab.index("O"), lab.index("I")] = 1e-9
    logT = np.log(T / T.sum(1, keepdims=True))

    def du_doan(ds, vit=True):
        out = []
        for x in ds:
            X = hasher.transform(dac_trung(x["tok"], x["gaz"]))
            if vit:
                y = viterbi(np.log(clf.predict_proba(X) + 1e-12), logT, lab)
            else:
                y = clf.predict(X)
            # bo cum 1 am tiet (phan lon la manh vo / ten thanh pho)
            out.append([(a, b) for a, b in giai_ma(y)
                        if sum(1 for t in x["tok"][a:b] if re.match(r"\w", t)) >= 2])
        return out
    that = [giai_ma(x["y"]) for x in te]
    gaz_te = [x["gaz"] for x in te]
    du_lr, du_vit = du_doan(te, vit=False), du_doan(te)
    kq = {"Do tu dien (tour_chuoi)": (prf(gaz_te, that), prf_chong(gaz_te, that)),
          "NER LogReg (tung am tiet)": (prf(du_lr, that), prf_chong(du_lr, that)),
          "NER LogReg + Viterbi": (prf(du_vit, that), prf_chong(du_vit, that))}
    print("\nDANH GIA tren tour trong nuoc giu lai (so voi nhan in dam) - [khop nguyen cum] | [khop mot phan]:")
    for k, (a, b) in kq.items():
        print(f"  {k:<27}: P {a['precision']:.3f} R {a['recall']:.3f} F1 {a['f1']:.3f} | "
              f"P {b['precision']:.3f} R {b['recall']:.3f} F1 {b['f1']:.3f}  ({a['so_du_doan']} cum)")
    # ap dung bien the co F1 (khop nguyen cum) cao nhat tren tap giu lai
    dung_vit = kq["NER LogReg + Viterbi"][0]["f1"] > kq["NER LogReg (tung am tiet)"][0]["f1"]
    print(f"Ap dung: {'LogReg + Viterbi' if dung_vit else 'LogReg (tung am tiet)'}")
    import joblib
    joblib.dump(dict(clf=clf, logT=logT, lab=lab, dung_vit=dung_vit), os.path.join(HERE, "results", "tour_ner_mo_hinh.joblib"))
    json.dump(dict(**{k: dict(nguyen_cum=a, mot_phan=b) for k, (a, b) in kq.items()}, so_ngay_train=len(tr),
                   so_ngay_test=len(te)),
              open(os.path.join(HERE, "results", "tour_ner_danh_gia.json"), "w", encoding="utf-8"), ensure_ascii=False,
              indent=1)
    # ap dung cho moi ngay trong nuoc
    tn_docs = [x for x in docs if x["tn"]]
    pred = du_doan(tn_docs, vit=dung_vit)
    with open(os.path.join(HERE, "data_tour", "ner_cum.jsonl"), "w", encoding="utf-8") as fo:
        for x, sp in zip(tn_docs, pred):
            fo.write(json.dumps(dict(url=x["url"], ngay=x["ngay"],
                                     cum=[" ".join(t for t in x["tok"][a:b] if re.match(r"\w", t)) for a, b in sp]),
                                ensure_ascii=False) + "\n")
    moi = [" ".join(x["tok"][a:b]) for x, sp in zip(tn_docs[:400], pred[:400]) for a, b in sp
           if (a, b) not in set(x["gaz"])]
    print(f"\nda ghi data_tour/ner_cum.jsonl ({len(tn_docs)} ngay) | vi du ten MOI (khong co trong tu dien):")
    print(random.Random(1).sample(moi, min(40, len(moi))))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

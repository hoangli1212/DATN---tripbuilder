# -*- coding: utf-8 -*-
"""
CHUNG CAT (distillation) BO MA HOA CAU (mo hinh nhung cua app, tu 17/11/2026 la e5) -> MO HINH TUYEN TINH CHAY TREN CPU (khong can PyTorch / GPU).

Van de: khi may chu nhung cau (e5, ung_dung/nhung_cau_server.py) khong chay, app chi so khop TF-IDF: "toi muon di
bien" -> Sa Pa (khop chu "bien" trong "bien may"). Muc tieu: mo hinh du phong HIEU NGHIA ma chi can scikit-learn.

Mo hinh: dac trung TF-IDF tu (1-2 gram, co dau) + TF-IDF n-gram ky tu (2-4, BO DAU -> chiu duoc cau go khong dau)
  -> TruncatedSVD k chieu -> hoi quy Ridge (nghiem dong) sang vector 768 chieu cua mo hinh nhung app (giao vien) -> chuan hoa.
Du lieu hoc (CHI tap train, khong ro ri voi val / test cua danh_gia_tim_vung.py):
  cau mo ta tour tap train (cau_mo_ta.jsonl, da che ten) + cac VE cau (tach nhu app) + cau cua tai lieu dia diem app
  (tai lieu chi ghep tu cau train) + cau train cua du_lieu_train_cosine.jsonl (3 vung).
Danh gia: cung giao thuc danh_gia_tim_vung.py (cau tour NGAN 5-8 tu, bo ten vung, bo cau gan trung train; dap an = vung;
  diem vung nhu app: TB 3 dia diem khop nhat). Chon (k, alpha, trong so tron TF-IDF) theo MRR tren VAL; bao cao MOT LAN
  tren TEST, them ban go KHONG DAU. Bootstrap theo nhom tour.
Can may chu nhung cau dang chay (de lay vector giao vien).
Ra: models/tim_kiem_chung_cat.joblib, results/tim_kiem_chung_cat.md
CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/chung_cat_tim_kiem.py
"""
import itertools
import os
import re
import sys
import time
import unicodedata

import joblib
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from danh_gia_tim_vung import TU_TOI_DA, nhung, truy_van  # noqa: E402
from kham_pha import TQ_TRAIN  # noqa: E402

CACHE = os.path.join(HERE, "results", "_chung_cat_giao_vien.npz")
RA_MO_HINH = os.path.join(HERE, "models", "tim_kiem_chung_cat.joblib")
LUOI = dict(k=[256, 512, 768], alpha=[0.3, 1.0, 3.0])
LUOI_A = [0.0, 0.3, 0.5, 0.7, 0.9, 1.0]          # trong so phan "nghia" khi tron voi TF-IDF (nhu app)
TACH = r"[,;.]| và | với | rồi | cùng | va | voi | roi | cung "


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def sach(c):
    return re.sub(r"\s+", " ", str(c).replace("[địa điểm]", " ")).strip()


class MaHoaChungCat:
    """vector cau ~ mo hinh nhung (giao vien) tu TF-IDF (dung trong app khi may chu nhung cau khong chay)."""

    def __init__(self, v_tu, v_kt, svd, W):
        self.v_tu, self.v_kt, self.svd, self.W = v_tu, v_kt, svd, W

    def dac_trung(self, cau):
        cau = [str(c).lower() for c in cau]
        return sp.hstack([self.v_tu.transform(cau), self.v_kt.transform([bo_dau(c) for c in cau])]).tocsr()

    def ma_hoa(self, cau):
        Y = self.svd.transform(self.dac_trung(cau)) @ self.W
        return (Y / (np.linalg.norm(Y, axis=1, keepdims=True) + 1e-9)).astype(np.float32)


def cau_hoc(z):
    """cau tap TRAIN (+ ve cau) va cau cua tai lieu dia diem app."""
    q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    ds = [sach(c) for c in q[q.tap == "train"].cau_che]
    f3 = os.path.join(os.path.dirname(TQ_TRAIN), "ba_vung", "du_lieu_train_cosine.jsonl")
    if os.path.exists(f3):
        b = pd.read_json(f3, lines=True)
        ds += [sach(c) for c in b[b.tap == "train"].cau_che]
    ve = [x.strip() for c in ds for x in re.split(TACH, c) if len(x.split()) >= 3]
    tl = [x.strip() for t in z["tai_lieu"] for x in re.split(r"[.;\n]", str(t)) if len(x.split()) >= 3]
    tat_ca = list(dict.fromkeys([c for c in ds + ve + tl if 3 <= len(c.split()) <= 60]))
    return tat_ca


def ridge(X, Y, alpha):
    """nghiem dong W = (X^T X + alpha I)^-1 X^T Y (X da chuan hoa theo cot)."""
    A = X.T @ X + alpha * np.eye(X.shape[1], dtype=np.float64)
    return np.linalg.solve(A, X.T @ Y).astype(np.float32)


def main():
    from lap_lich_vn import F_VECTOR
    t0 = time.time()
    z = np.load(F_VECTOR, allow_pickle=True)
    GV = {"e5": "e5", "phobert": "PhoBERT"}.get(str(z["kieu"]), str(z["kieu"]))   # ten mo hinh giao vien
    ds = cau_hoc(z)
    if os.path.exists(CACHE) and int(np.load(CACHE)["n"]) == len(ds):
        Y = np.load(CACHE)["Y"]
    else:
        print(f"lay vector giao vien {GV} cho {len(ds)} cau ...", flush=True)
        Y = nhung(ds)
        np.savez_compressed(CACHE, Y=Y, n=len(ds))
    print(f"cau hoc: {len(ds)} ({time.time() - t0:.0f} s)", flush=True)

    # ---------------- tap danh gia: dung nguyen giao thuc danh_gia_tim_vung.py
    vung = z["vung"]
    app_dd = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8-sig")
    qua = set(app_dd[app_dd.chi_di_qua.astype(str).isin(["1", "1.0", "True"])].ten) if "chi_di_qua" in app_dd else set()
    giu = np.where([t not in qua for t in z["ten"]])[0]
    q = truy_van(set(vung))
    ngan = (q.cau.str.split().str.len() <= TU_TOI_DA).to_numpy()
    mv, mt = (q.tap == "val").to_numpy() & ngan, (q.tap == "test").to_numpy() & ngan
    q_kd = [bo_dau(c) for c in q.cau]                                    # ban go KHONG DAU
    Q_pho = nhung(q.cau.tolist())
    Q_pho_kd = nhung(q_kd)
    vs = sorted(set(vung[giu]))
    I = {v: giu[vung[giu] == v] for v in vs}
    d = np.array([vs.index(x) for x in q.dap])
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(z["tai_lieu"])        # TF-IDF cua app
    T = tf.transform(z["tai_lieu"])
    ZT = (tf.transform(q.cau) @ T.T).toarray()
    ZT_kd = (tf.transform(q_kd) @ T.T).toarray()
    zz = lambda M: (M - M.mean(1, keepdims=True)) / (M.std(1, keepdims=True) + 1e-9)  # noqa: E731
    ZT, ZT_kd = zz(ZT), zz(ZT_kd)
    # TF-IDF BO DAU ca hai phia (cau va tai lieu): cau go khong dau van khop tu
    tfb = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([bo_dau(t) for t in z["tai_lieu"]])
    Tb = tfb.transform([bo_dau(t) for t in z["tai_lieu"]])
    ZTb = zz((tfb.transform([bo_dau(c) for c in q.cau]) @ Tb.T).toarray())
    ZTb_kd = ZTb                                                          # bo dau roi thi hai ban nhu nhau
    TFV = {"có dấu": (ZT, ZT_kd), "bỏ dấu": (ZTb, ZTb_kd)}

    def mrr(S, m, k=3):
        """diem vung = TB k dia diem khop nhat (nhu app) -> MRR, Hit@1, Hit@6 cho cac cau m."""
        R = np.column_stack([-np.sort(-S[m][:, I[v]], axis=1)[:, :k].mean(1) for v in vs])
        dd_ = d[m]
        hang = (R > R[np.arange(len(dd_)), dd_][:, None]).sum(1) + 1
        return np.column_stack([hang == 1, hang <= 6, 1.0 / hang]).astype(float)

    # ---------------- hoc: dac trung + SVD (fit tren cau hoc) roi Ridge
    v_tu = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2).fit([c.lower() for c in ds])
    v_kt = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True, min_df=3,
                           max_features=200_000).fit([bo_dau(c) for c in ds])
    mh0 = MaHoaChungCat(v_tu, v_kt, None, None)
    X = mh0.dac_trung(ds)
    print("dac trung:", X.shape, flush=True)
    svd = TruncatedSVD(n_components=max(LUOI["k"]), random_state=0, algorithm="randomized", n_iter=4).fit(X)
    Xs_all = svd.transform(X)
    luoi = []
    for k, alpha in itertools.product(*LUOI.values()):
        W = ridge(Xs_all[:, :k].astype(np.float64), Y.astype(np.float64), alpha)
        mh = MaHoaChungCat(v_tu, v_kt, _SvdCat(svd, k), W)
        Qd, Qd_kd = mh.ma_hoa(q.cau), mh.ma_hoa(q_kd)
        ZC, ZC_kd = zz(Qd @ z["vec"].T), zz(Qd_kd @ z["vec"].T)
        for a, (ten_tf, (A_, A_kd)) in itertools.product(LUOI_A, TFV.items()):
            r = mrr(a * ZC + (1 - a) * A_, mv).mean(0)
            r_kd = mrr(a * ZC_kd + (1 - a) * A_kd, mv).mean(0)
            luoi.append(dict(k=k, alpha=alpha, a=a, tf_idf=ten_tf, MRR=r[2], MRR_khong_dau=r_kd[2],
                             MRR_tb=(r[2] + r_kd[2]) / 2, cos_giao_vien=float((Qd[mv] * Q_pho[mv]).sum(1).mean())))
        print(f"  k={k} alpha={alpha}: MRR_tb val tot nhat {max(x['MRR_tb'] for x in luoi[-2 * len(LUOI_A):]):.4f}",
              flush=True)
    # TIEU CHI CHON (dat truoc): MRR trung binh ban co dau + khong dau tren val - nguoi dung go ca hai kieu
    L = pd.DataFrame(luoi).sort_values("MRR_tb", ascending=False).reset_index(drop=True)
    tot = L.iloc[0]
    k, alpha, a, tf_chon = int(tot.k), float(tot.alpha), float(tot.a), tot.tf_idf
    W = ridge(Xs_all[:, :k].astype(np.float64), Y.astype(np.float64), alpha)
    mh = MaHoaChungCat(v_tu, v_kt, _SvdCat(svd, k), W)
    a_pho = float(z["a_lai"])
    # trong so tron cho ban mo hinh nhung that cung chon tren val theo cung tieu chi (cong bang voi ban chung cat)
    ZP, ZP_kd = zz(Q_pho @ z["vec"].T), zz(Q_pho_kd @ z["vec"].T)
    a_pho_val, tf_pho = max(itertools.product(LUOI_A, TFV), key=lambda x: (
        mrr(x[0] * ZP + (1 - x[0]) * TFV[x[1]][0], mv)[:, 2].mean()
        + mrr(x[0] * ZP_kd + (1 - x[0]) * TFV[x[1]][1], mv)[:, 2].mean()))
    TC, TC_kd = TFV[tf_chon]
    TP, TP_kd = TFV[tf_pho]
    # CAU KHONG DAU khi CO may chu: mo hinh nhung (hoc tren chu co dau) hay mo hinh chung cat? -> chon tren VAL
    Qv_kd = mh.ma_hoa(q_kd)
    mrr_kd_cc = mrr(a * zz(Qv_kd @ z["vec"].T) + (1 - a) * TC_kd, mv)[:, 2].mean()
    mrr_kd_pb = mrr(a_pho_val * ZP_kd + (1 - a_pho_val) * TP_kd, mv)[:, 2].mean()
    khong_dau_dung = "chung_cat" if mrr_kd_cc > mrr_kd_pb else "nhung"
    print(f"val khong dau: chung cat {mrr_kd_cc:.4f} | {GV} {mrr_kd_pb:.4f} -> dung {khong_dau_dung}", flush=True)

    # ---------------- TEST (mot lan)
    Qd, Qd_kd = mh.ma_hoa(q.cau), mh.ma_hoa(q_kd)
    ZD, ZD_kd = zz(Qd @ z["vec"].T), zz(Qd_kd @ z["vec"].T)
    cac = {
        "TF-IDF có dấu (dự phòng hiện tại của app)": (ZT, ZT_kd),
        "TF-IDF bỏ dấu": (ZTb, ZTb_kd),
        f"**Chưng cất + TF-IDF {tf_chon}** (a={a}, chọn trên val)": (a * ZD + (1 - a) * TC, a * ZD_kd + (1 - a) * TC_kd),
        "Chưng cất một mình": (ZD, ZD_kd),
        f"{GV} thật + TF-IDF có dấu (a={a_pho}, như app khi có máy chủ)": (a_pho * ZP + (1 - a_pho) * ZT,
                                                                             a_pho * ZP_kd + (1 - a_pho) * ZT_kd),
        f"{GV} thật + TF-IDF {tf_pho} (a={a_pho_val}, chọn trên val)": (a_pho_val * ZP + (1 - a_pho_val) * TP,
                                                                          a_pho_val * ZP_kd + (1 - a_pho_val) * TP_kd),
    }
    nhom = q.nhom_tour[mt].to_numpy()
    kq, chi_tiet = [], {}
    for ten, (S, S_kd) in cac.items():
        r, r_kd = mrr(S, mt), mrr(S_kd, mt)
        chi_tiet[ten] = (r[:, 2], r_kd[:, 2])
        kq.append(dict(cach=ten, Hit1=r[:, 0].mean(), Hit6=r[:, 1].mean(), MRR=r[:, 2].mean(),
                       MRR_khong_dau=r_kd[:, 2].mean()))
    K = pd.DataFrame(kq)

    def bs(x, y, n=2000):
        g = pd.Series(x - y).groupby(nhom).agg(["sum", "count"])
        s_, c_ = g["sum"].to_numpy(), g["count"].to_numpy()
        rng = np.random.default_rng(0)
        v = [s_[i].sum() / c_[i].sum() for i in (rng.integers(0, len(g), len(g)) for _ in range(n))]
        return float((x - y).mean()), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
    ten_cc = [t for t in cac if t.startswith("**")][0]
    so = [(t, bs(chi_tiet[ten_cc][0], chi_tiet[t][0]), bs(chi_tiet[ten_cc][1], chi_tiet[t][1]))
          for t in cac if t != ten_cc]

    # ---------------- cau kieu nguoi dung (khong co nhan - kiem tra bang mat, KHONG dung de chon)
    MAU = ["tôi muốn đi biển", "toi muon di bien", "leo núi săn mây", "khám phá hang động", "đi chợ nổi miệt vườn",
           "thành phố sương mù đồi thông", "tham quan di tích lịch sử chùa cổ", "nghỉ dưỡng yên tĩnh trên đảo"]
    Sm_tf = zz((tf.transform(MAU) @ T.T).toarray())
    Sm_tfb = zz((tfb.transform([bo_dau(c) for c in MAU]) @ Tb.T).toarray())
    Sm_c = Sm_tfb if tf_chon == "bỏ dấu" else Sm_tf
    Sm_p = Sm_tfb if tf_pho == "bỏ dấu" else Sm_tf
    Sm_cc = a * zz(mh.ma_hoa(MAU) @ z["vec"].T) + (1 - a) * Sm_c
    Sm_ph = a_pho_val * zz(nhung(MAU) @ z["vec"].T) + (1 - a_pho_val) * Sm_p

    def top(S, i):
        R = np.array([-np.sort(-S[i, I[v]])[:3].mean() for v in vs])
        return ", ".join(np.array(vs)[np.argsort(-R)[:3]])
    vi_du = pd.DataFrame([dict(cau=c, tf_idf=top(Sm_tf, i), chung_cat=top(Sm_cc, i), **{GV: top(Sm_ph, i)})
                          for i, c in enumerate(MAU)])

    # luu thanh phan thuan (vectorizer sklearn + ma tran) -> app nap khong can import lop cua tep nay
    joblib.dump(dict(v_tu=v_tu, v_kt=v_kt, C=mh.svd.C, W=W, a=a, k=k, alpha=alpha, tf_idf=tf_chon,
                     a_nhung=a_pho_val, tf_idf_nhung=tf_pho, giao_vien=str(z["mo_hinh"]), khong_dau_dung=khong_dau_dung, MRR_test=round(float(K.loc[K.cach == ten_cc, "MRR"].iloc[0]), 4)),
                RA_MO_HINH, compress=3)

    def md(df):
        h = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            h.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(h)
    dong = [f"# Chưng cất {GV} thành bộ mã hóa câu chạy trên CPU (dự phòng cho tìm kiếm theo câu)", "",
            f"- Học: {len(ds)} câu **tập train** (câu tour, vế câu, câu tài liệu địa điểm) → vector {GV} (giáo viên, `{os.path.basename(str(z['mo_hinh']))}`). "
            f"Đặc trưng TF-IDF từ (có dấu) + n-gram ký tự (bỏ dấu) {X.shape[1]} chiều → SVD → Ridge.",
            f"- Đánh giá: giao thức `danh_gia_tim_vung.py` (câu tour ngắn 5–{TU_TOI_DA} từ, bỏ tên vùng, bỏ câu gần trùng "
            f"train; đáp án = vùng; điểm vùng = TB 3 địa điểm khớp nhất như app). Val {int(mv.sum())}, test "
            f"{int(mt.sum())} câu, {len(vs)} vùng; bootstrap theo {len(set(nhom))} nhóm tour.",
            "- Tiêu chí chọn (đặt trước): MRR trung bình của câu val có dấu và cùng câu bỏ dấu (người dùng gõ cả hai).",
            f"- Chọn trên val: k = {k}, alpha = {alpha}, a = {a}, TF-IDF {tf_chon} (cosine trung bình với vector giáo "
            f"viên trên val: {tot.cos_giao_vien:.3f}). Bản {GV} thật chọn cùng tiêu chí: a = {a_pho_val}, TF-IDF {tf_pho}.",
            f"- Câu **không dấu** khi có máy chủ {GV}: MRR val chưng cất {mrr_kd_cc:.3f}, {GV} {mrr_kd_pb:.3f} → app "
            f"dùng **{'mô hình chưng cất' if khong_dau_dung == 'chung_cat' else GV}** cho câu không dấu.",
            "",
            "## Lưới trên val (8 tốt nhất)", "", md(L.head(8)), "",
            "## Kết quả trên test (báo cáo một lần)", "",
            "`MRR_khong_dau`: cùng câu test nhưng bỏ hết dấu (người dùng gõ không dấu).", "", md(K), "",
            f"Chênh MRR của chưng cất + TF-IDF (KTC 95 %, bootstrap theo nhóm tour):", ""]
    dong += [f"- so với {t}: có dấu {x[0]:+.3f} [{x[1]:+.3f}; {x[2]:+.3f}]{' *' if x[1] > 0 or x[2] < 0 else ''} · "
             f"không dấu {y[0]:+.3f} [{y[1]:+.3f}; {y[2]:+.3f}]{' *' if y[1] > 0 or y[2] < 0 else ''}" for t, x, y in so]
    dong += ["", "## Câu kiểu người dùng (không có nhãn – chỉ xem bằng mắt, không dùng để chọn)", "", md(vi_du), "",
             "Hạn chế: câu tour không phải câu người dùng gõ; chưa có tập câu người dùng toàn quốc có nhãn vùng."]
    open(os.path.join(HERE, "results", "tim_kiem_chung_cat.md"), "w", encoding="utf-8").write("\n".join(dong))
    print(L.head(5).to_string(index=False))
    print(K.to_string(index=False))
    print(vi_du.to_string(index=False))
    print(f"ghi {RA_MO_HINH}, results/tim_kiem_chung_cat.md ({time.time() - t0:.0f} s)")


class _SvdCat:
    """lay k thanh phan dau cua mot TruncatedSVD da fit (khong phai fit lai cho tung k)."""

    def __init__(self, svd, k):
        self.C = svd.components_[:k].astype(np.float32)

    def transform(self, X):
        return np.asarray(X @ self.C.T)


if __name__ == "__main__":
    main()

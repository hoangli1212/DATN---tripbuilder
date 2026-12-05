# -*- coding: utf-8 -*-
"""
MO HINH "DO DANG DI" KHI CHUA CO TOUR (A2, cold-start): uoc luong muc noi tieng (y_chuan = log1p(so ngay tour) / log1p(max
cua vung) - dung dai luong bo lap lich dung) CHI tu dac trung NGUON MO cua vu tru ung vien (xu_ly/mo_rong_danh_muc.py):
Wikidata (lien ket, wiki vi / en, anh, di san), Overture (so ban ghi trung, do tin cay, so nguon, website), Wikivoyage,
mat do quan an / cho o / dich vu du lich / diem tham quan xung quanh, khoang cach toi tam vung, nhom loai.

DANH GIA KHONG RO RI THEO VUNG (cau hoi: app co dung duoc o vung CHUA co tour khong?):
  - 32 vung chia ngau nhien (seed 42) thanh DEV (16) va TEST (16);
  - CHON loai mo hinh + nguong dua vao app CHI bang kiem dinh cheo bo-mot-vung TRONG DEV;
  - BAO CAO MOT LAN tren TEST: moi vung TEST bi che, hoc tren 31 vung con lai;
  - chi so moi vung bi che: NDCG@10 (do loi = y_chuan), AUC (co tour / khong), R-precision (K = so diem co tour);
    trung binh theo vung, KTC 95 % bootstrap theo vung, chenh ghep cap so voi moc.
  - Do PHU: ti le diem co tour (theo so ngay tour) CO MAT trong nguon mo - gioi han tren cua moi cach dung du lieu mo.
Huan luyen chi tren nut CO dac trung mo (nut chi tu du lieu tour la gioi han do phu, bao cao rieng).
Ra: results/cold_start.md, models/lgbm_cold_start.txt (+ _cau_hinh.json), data_vn/toan_quoc/ung_vien_mo_du_doan.csv
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/mo_hinh_cold_start.py
"""
import json
import os
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
OUT = os.path.join(HERE, "results", "cold_start")
MODEL = os.path.join(HERE, "models", "lgbm_cold_start.txt")
SO = ["co_wd", "lien_ket", "viwiki", "enwiki", "wd_wikivoyage", "wd_anh", "di_san", "wd_commons", "so_ban_ghi_ov",
      "ov_tin_cay", "ov_so_nguon", "ov_web", "wikivoyage", "mat_do_1km", "an_500", "an_2000", "o_500", "o_2000",
      "du_lich_500", "du_lich_2000", "kc_tam"]
LOAI = ["nhom", "nhom_ten"]
SEEDS = [0, 1, 2]


def ndcg10(diem, y):
    o = np.argsort(-diem)[:10]
    g = (2 ** y[o] - 1) / np.log2(np.arange(2, len(o) + 2))
    lt = np.sort(y)[::-1][:10]
    ig = ((2 ** lt - 1) / np.log2(np.arange(2, len(lt) + 2))).sum()
    return g.sum() / ig if ig > 0 else np.nan


def auc(diem, nhan):
    from sklearn.metrics import roc_auc_score
    return roc_auc_score(nhan, diem) if 0 < nhan.sum() < len(nhan) else np.nan


def r_prec(diem, nhan):
    k = int(nhan.sum())
    return nhan[np.argsort(-diem)[:k]].mean() if k else np.nan


def chi_so(diem, U):
    y, nhan = U.y_chuan.to_numpy(), (U.y_tour > 0).to_numpy().astype(int)
    return dict(NDCG10=ndcg10(diem, y), AUC=auc(diem, nhan), R_prec=r_prec(diem, nhan))


def ma_tran(U, loai_cat):
    X = U[SO].astype(float).copy()
    for c in LOAI:
        X[c] = pd.Categorical(U[c], categories=loai_cat[c])
    return X


def mo_hinh(kieu, ts=None):
    import lightgbm as lgb
    ts = ts or {}
    co = {**dict(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=30, subsample=0.8,
                 subsample_freq=1, colsample_bytree=0.8, verbose=-1), **ts}
    if kieu == "hoi_quy":
        return lambda s: lgb.LGBMRegressor(**co, random_state=s)
    if kieu == "nhi_phan":
        return lambda s: lgb.LGBMClassifier(**co, random_state=s)
    raise ValueError(kieu)


def du_doan(kieu, ts, Ua, Ut, loai_cat, seeds=SEEDS):
    Xa, Xt = ma_tran(Ua, loai_cat), ma_tran(Ut, loai_cat)
    ya = Ua.y_chuan.to_numpy() if kieu == "hoi_quy" else (Ua.y_tour > 0).astype(int).to_numpy()
    out = []
    for s in seeds:
        m = mo_hinh(kieu, ts)(s).fit(Xa, ya)
        out.append(m.predict(Xt) if kieu == "hoi_quy" else m.predict_proba(Xt)[:, 1])
    return np.mean(out, 0)


def moc(Ua, Ut):
    """cac cach don gian (khong hoc hoac hoc rat it) de so sanh."""
    z = lambda c: (Ut[c] - Ua[c].mean()) / (Ua[c].std() + 1e-9)  # noqa: E731
    tb_nhom = Ua.groupby("nhom").y_chuan.mean()
    return {"ngẫu nhiên": np.random.default_rng(0).random(len(Ut)),
            "số liên kết Wikidata": Ut.lien_ket.to_numpy() + 1e-3 * Ut.so_ban_ghi_ov.to_numpy(),
            "số bản ghi + số nguồn Overture": Ut.so_ban_ghi_ov.to_numpy() + 0.1 * Ut.ov_so_nguon.to_numpy(),
            "trung bình theo nhóm loại": Ut.nhom.map(tb_nhom).fillna(Ua.y_chuan.mean()).to_numpy(),
            "tổng tín hiệu (z)": (z("lien_ket") + z("so_ban_ghi_ov") + z("an_2000") + z("wikivoyage")).to_numpy()}


def loro(U, vung_dg, vung_hoc_them, cach, loai_cat):
    """bo-mot-vung: moi vung trong vung_dg bi che, hoc tren (vung_dg + vung_hoc_them) tru vung do."""
    rows, du = [], {}
    for v in vung_dg:
        Ua = U[U.vung.isin(set(vung_dg) | set(vung_hoc_them)) & (U.vung != v)]
        Ut = U[U.vung == v]
        if (Ut.y_tour > 0).sum() == 0:
            continue
        diem = {ten: f(Ua, Ut) for ten, f in cach.items()}
        diem.update(moc(Ua, Ut))
        for ten, d in diem.items():
            rows.append(dict(vung=v, cach=ten, n=len(Ut), so_co_tour=int((Ut.y_tour > 0).sum()), **chi_so(d, Ut)))
        du[v] = diem
    return pd.DataFrame(rows), du


def tom_tat(R, goc):
    rng = np.random.default_rng(0)
    out = []
    for ten, g in R.groupby("cach", sort=False):
        r = dict(cach=ten)
        for cs in ("NDCG10", "AUC", "R_prec"):
            r[cs] = g[cs].mean()
        x = g.set_index("vung").NDCG10 - R[R.cach == goc].set_index("vung").NDCG10
        x = x.dropna().to_numpy()
        if ten != goc and len(x):
            bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            r["chenh_NDCG10"] = f"{x.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")
        else:
            r["chenh_NDCG10"] = "–"
        out.append(r)
    return pd.DataFrame(out).sort_values("NDCG10", ascending=False)


def md_bang(df):
    f = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    return "\n".join(["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)] +
                     ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def main():
    import lightgbm as lgb
    t0 = time.time()
    U0 = pd.read_csv(os.path.join(TQ, "ung_vien_mo.csv"), encoding="utf-8-sig")
    # ---------------- do phu cua nguon mo
    co_t = U0[U0.y_tour > 0]
    phu = dict(so_diem=len(co_t), so_diem_co_nguon_mo=int((co_t.chi_tu_du_lieu == 0).sum()),
               ti_le_diem=float((co_t.chi_tu_du_lieu == 0).mean()),
               ti_le_theo_ngay_tour=float(co_t[co_t.chi_tu_du_lieu == 0].y_tour.sum() / co_t.y_tour.sum()))
    U = U0[U0.chi_tu_du_lieu == 0].reset_index(drop=True)
    loai_cat = {c: sorted(U[c].astype(str).unique()) for c in LOAI}
    vung = sorted(U.vung.unique())
    rng = np.random.default_rng(42)
    tron = list(rng.permutation(vung))
    DEV, TEST = sorted(tron[:len(vung) // 2]), sorted(tron[len(vung) // 2:])
    print(f"{len(U)} nut co dac trung mo; do phu {phu}; DEV {len(DEV)} vung, TEST {len(TEST)} vung", flush=True)
    # ---------------- 1. CHON tren DEV (bo-mot-vung trong DEV, chi hoc tren DEV)
    LUOI = {"hoi_quy": [dict(num_leaves=7), dict(num_leaves=15), dict(num_leaves=31, min_child_samples=50)],
            "nhi_phan": [dict(num_leaves=7), dict(num_leaves=15), dict(num_leaves=31, min_child_samples=50)]}
    chon_rows = []
    for kieu, ds in LUOI.items():
        for ts in ds:
            ten = f"{kieu} {ts}"
            R, _ = loro(U, DEV, [], {ten: lambda Ua, Ut, k=kieu, t=ts: du_doan(k, t, Ua, Ut, loai_cat, [0])}, loai_cat)
            g = R[R.cach == ten]
            chon_rows.append(dict(kieu=kieu, tham_so=str(ts), NDCG10_DEV=g.NDCG10.mean(), AUC_DEV=g.AUC.mean(),
                                  R_prec_DEV=g.R_prec.mean()))
            print(f"  DEV {ten}: NDCG10 {g.NDCG10.mean():.3f} AUC {g.AUC.mean():.3f}", flush=True)
    C = pd.DataFrame(chon_rows).sort_values("NDCG10_DEV", ascending=False)
    tot = C.iloc[0]
    kieu, ts = tot.kieu, eval(tot.tham_so)                              # noqa: S307 - chuoi do chinh script tao
    # moc tren DEV (de so sanh khi chon)
    R_dev, du_dev = loro(U, DEV, [], {"Mô hình (chọn trên DEV)": lambda Ua, Ut: du_doan(kieu, ts, Ua, Ut, loai_cat)},
                         loai_cat)
    # ---------------- 2. NGUONG dua vao app: chon tren du doan bo-mot-vung cua DEV
    # muc tieu: trong cac nut CHUA co trong app duoc them vao, ti le "dang di" (co tour) >= 50 % -> nguong nho nhat dat
    dd = pd.concat([U[U.vung == v].assign(d=du_dev[v]["Mô hình (chọn trên DEV)"]) for v in du_dev])
    nguong_ds = np.quantile(dd.d, np.linspace(0.5, 0.99, 50))
    chon_ng = None
    for q in nguong_ds:
        x = dd[dd.d >= q]
        if len(x) >= 20 and (x.y_tour > 0).mean() >= 0.5:
            chon_ng = float(q)
            break
    chon_ng = chon_ng if chon_ng is not None else float(nguong_ds[-1])
    x = dd[dd.d >= chon_ng]
    print(f"nguong (DEV): {chon_ng:.4f} -> {len(x)} nut DEV, ti le co tour {(x.y_tour > 0).mean():.2f}", flush=True)
    # ---------------- 3. BAO CAO MOT LAN tren TEST (hoc tren 31 vung con lai)
    R_test, du_test = loro(U, TEST, DEV, {"Mô hình (chọn trên DEV)": lambda Ua, Ut: du_doan(kieu, ts, Ua, Ut, loai_cat)},
                           loai_cat)
    T = tom_tat(R_test, "trung bình theo nhóm loại")
    dt = pd.concat([U[U.vung == v].assign(d=du_test[v]["Mô hình (chọn trên DEV)"]) for v in du_test])
    xt = dt[dt.d >= chon_ng]
    ng_test = dict(so_nut=len(xt), ti_le_co_tour=float((xt.y_tour > 0).mean()) if len(xt) else np.nan,
                   ti_le_diem_tour_vuot_nguong=float((dt[dt.y_tour > 0].d >= chon_ng).mean()))
    print(T.to_string(index=False), flush=True)
    # ---------------- 4. mo hinh cuoi (toan bo 32 vung) + du doan cho moi nut
    Xall = ma_tran(U, loai_cat)
    yall = U.y_chuan.to_numpy() if kieu == "hoi_quy" else (U.y_tour > 0).astype(int).to_numpy()
    ms = [mo_hinh(kieu, ts)(s).fit(Xall, yall) for s in SEEDS]
    ms[0].booster_.save_model(MODEL)
    imp = pd.Series(np.mean([m.booster_.feature_importance("gain") for m in ms], 0), index=Xall.columns)
    imp = (imp / imp.sum()).sort_values(ascending=False).round(3)
    # du doan ngoai mau cho moi nut (bo-mot-vung tren toan bo) -> dung cho app (khong dung du doan trong mau)
    du_ngoai = []
    for v in vung:
        Ua, Ut = U[U.vung != v], U[U.vung == v]
        du_ngoai.append(Ut.assign(diem_mo=du_doan(kieu, ts, Ua, Ut, loai_cat)))
    D = pd.concat(du_ngoai)
    D.to_csv(os.path.join(TQ, "ung_vien_mo_du_doan.csv"), index=False, encoding="utf-8-sig")
    # HIEU CHINH cho app: mo hinh nhi phan cho XAC SUAT duoc tour ghe, khong phai muc noi tieng -> muc noi tieng KY VONG
    # = P x (y_chuan trung binh cua nut co tour); mo hinh hoi quy cho thang y_chuan san (he so = 1)
    he_so = float(U[U.y_tour > 0].y_chuan.mean()) if kieu == "nhi_phan" else 1.0
    json.dump(dict(kieu=kieu, tham_so=ts, dac_trung=SO + LOAI, loai_cat=loai_cat, nguong=chon_ng, DEV=DEV, TEST=TEST,
                   he_so_muc_noi_tieng=he_so,
                   do_phu=phu, ngay=time.strftime("%Y-%m-%d")),
              open(MODEL.replace(".txt", "_cau_hinh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # ---------------- bao cao
    theo_vung = R_test[R_test.cach.isin(["Mô hình (chọn trên DEV)", "trung bình theo nhóm loại", "số liên kết Wikidata"])] \
        .pivot_table(index=["vung", "n", "so_co_tour"], columns="cach", values="NDCG10").reset_index()
    md = ["# Mô hình “độ đáng đi” cho điểm chưa có tour (cold-start, nguồn mở)", "",
          f"Vũ trụ ứng viên: `data_vn/toan_quoc/ung_vien_mo.csv` (`xu_ly/mo_rong_danh_muc.py`) – {len(U0)} nút ở 32 vùng "
          f"(Overture + Wikidata, gộp trùng), {int((U0.y_tour > 0).sum())} nút có tour. Nhãn: y_chuan = log1p(số ngày tour) / "
          "log1p(max của vùng) – đúng đại lượng “mức nổi tiếng” bộ lập lịch dùng. Đặc trưng chỉ từ nguồn mở.", "",
          "## Độ phủ của nguồn mở (giới hạn trên của mọi cách dùng dữ liệu mở)", "",
          f"- {phu['so_diem_co_nguon_mo']}/{phu['so_diem']} điểm có tour (**{phu['ti_le_diem']:.0%}**) có mặt trong "
          f"Overture hoặc Wikidata; tính theo số ngày tour: **{phu['ti_le_theo_ngay_tour']:.0%}**.", "",
          "## Cách đánh giá", "",
          f"- 32 vùng chia ngẫu nhiên (seed 42): DEV {len(DEV)} vùng, TEST {len(TEST)} vùng.",
          "- Chọn loại mô hình và ngưỡng **chỉ bằng bỏ-một-vùng trong DEV**; báo cáo **một lần** trên TEST (mỗi vùng TEST bị "
          "che, học trên 31 vùng còn lại), 3 seed.",
          "- Chỉ số mỗi vùng bị che: NDCG@10 (độ lợi y_chuan), AUC (có tour / không), R-precision (K = số điểm có tour); "
          "trung bình theo vùng; chênh lệch ghép cặp theo vùng, bootstrap 2.000 lần.", "",
          "## Chọn trên DEV", "", md_bang(C), "",
          f"Chọn: **{kieu} {ts}**.", "",
          "## Kết quả trên TEST (báo cáo một lần)", "", md_bang(T.rename(columns={"chenh_NDCG10": "Chênh NDCG@10 so với "
                                                                                 "trung bình theo nhóm (KTC 95%)"})), "",
          "### Theo vùng (NDCG@10)", "", md_bang(theo_vung), "",
          "## Ngưỡng đưa điểm mới vào ứng dụng", "",
          f"- Chọn trên DEV: ngưỡng nhỏ nhất mà ≥ 50 % nút vượt ngưỡng là điểm có tour → **{chon_ng:.4f}** "
          f"({len(x)} nút DEV, {(x.y_tour > 0).mean():.0%} có tour).",
          f"- Kiểm tra trên TEST: {ng_test['so_nut']} nút vượt ngưỡng, **{ng_test['ti_le_co_tour']:.0%} có tour**; "
          f"{ng_test['ti_le_diem_tour_vuot_nguong']:.0%} điểm có tour của TEST vượt ngưỡng.", "",
          "## Độ quan trọng đặc trưng (gain, mô hình cuối, TB 3 seed)", "", md_bang(imp.rename("gain").reset_index()), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    R_test.to_csv(OUT + "_test.csv", index=False, encoding="utf-8-sig")
    print(f"XONG ({time.time() - t0:.0f}s) -> {OUT}.md")


if __name__ == "__main__":
    main()

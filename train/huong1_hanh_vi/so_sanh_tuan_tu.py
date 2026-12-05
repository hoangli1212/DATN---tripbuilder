# -*- coding: utf-8 -*-
"""
HUONG 1 (TOAN QUOC) - SO SANH MO HINH TUAN TU (SASRec / GRU4Rec, sasrec_diem_tiep.py) voi LightGBM LambdaMART, va thu
MO HINH LAI: LightGBM 33 dac trung + diem cua mo hinh tuan tu lam dac trung moi.

CUNG mau / CUNG ung vien (assert khop y, g voi T.tao_mau). Khong chon gi tren C:
  - cau hinh mo hinh tuan tu chon tren B (sasrec_diem_tiep.py);
  - mo hinh lai: dac trung tuan tu tren A la diem OUT-OF-FOLD (5 phan theo nhom, cung cach chia voi thong ke LightGBM),
    tren B / C la diem cua mo hinh hoc tren toan A; LightGBM tham so da chon (hanh_vi_toan_quoc), dung som tren B;
  - QUY TAC CHON (dat truoc): app chi nen dung mo hinh lai neu NDCG@10 tren B (TB 3 seed) hon LightGBM goc.
So sanh: chenh NDCG@10 tren C so voi LightGBM, bootstrap ghep cap theo lan du doan (2.000 lan) tren diem TB 3 seed.
Ra: results/so_sanh_tuan_tu.md (+ .csv)
CHAY (tu thu muc tripbuilder, moi truong co LightGBM; chay sasrec_diem_tiep.py truoc):
    ..\\massive_steps\\.venv\\Scripts\\python.exe train/huong1_hanh_vi/so_sanh_tuan_tu.py
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402

THU_MUC = os.path.join(HERE, "results", "tuan_tu")
OUT = os.path.join(HERE, "results", "so_sanh_tuan_tu")
TOT_LGB = {k: (float(v) if k == "learning_rate" else int(v)) for k, v in pd.read_csv(
    os.path.join(HERE, "results", "hanh_vi_toan_quoc_luoi.csv")).iloc[0][["num_leaves", "learning_rate", "min_child_samples"]].items()}   # cau hinh da chon tren B
TEN_DE = {"sasrec_id": "SASRec (chỉ mã điểm)", "gru_id": "GRU4Rec (chỉ mã điểm)",
          "sasrec_day_du": "SASRec + nội dung + khoảng cách", "gru_day_du": "GRU4Rec + nội dung + khoảng cách"}
DT_TT = ["tt_diem", "tt_xac_suat", "tt_hang"]


def theo_lan(x, g):
    return np.split(x, np.cumsum(g)[:-1])


def dac_trung_tt(diem, g):
    """diem tho -> [diem, xac suat softmax trong lan du doan, hang trong lan du doan]."""
    xs, hg = [], []
    for s in theo_lan(diem, g):
        e = np.exp(s - s.max())
        xs.append(e / e.sum())
        hg.append((-s).argsort().argsort() + 1)
    return np.c_[diem, np.concatenate(xs), np.log(np.concatenate(hg))]


def bang_md(df, chi_so=False):
    """bang markdown (khong can goi tabulate)."""
    if chi_so:
        df = df.reset_index()
    f = lambda v: f"{v:.4g}" if isinstance(v, float) else str(v)
    dong = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    return "\n".join(dong + ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def z_nhom(s, g):
    return np.concatenate([(x - x.mean()) / (x.std() + 1e-9) for x in theo_lan(s, g)])


def main():
    import lightgbm as lgb
    t0 = time.time()
    z = np.load(os.path.join(THU_MUC, "diem_tuan_tu.npz"))
    ch = json.load(open(os.path.join(THU_MUC, "cau_hinh.json"), encoding="utf-8"))
    seeds = ch["seeds"]
    # ---------------- du lieu LightGBM: y het so_sanh_mo_hinh.py
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd),
             THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float),
             THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n)
    Xb, yb, gb, mb = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
    for k, (y, g) in dict(A=(ya, ga), B=(yb, gb), C=(yc, gc)).items():
        assert np.array_equal(z[f"y_{k}"], y) and np.array_equal(z[f"g_{k}"], g), f"mau {k} khong khop sasrec_diem_tiep"
    print(f"mau khop: A {len(ga)} | B {len(gb)} | C {len(gc)} ({time.time() - t0:.0f}s)", flush=True)
    di = {d: j for j, d in enumerate(T.DT)}
    nd = lambda s, y, g: T.chi_so(s, y, g)[:, 4].mean()
    if "--app" in sys.argv:
        # ---------------- BAN CHO UNG DUNG (nhu buoc 7 cua train_hanh_vi_toan_quoc): so cay = trung vi so cay dung som
        # cua mo hinh lai (hoc tren A, dung som tren B, 3 seed); train lai tren TOAN BO voi dac trung SASRec out-of-fold
        # (sasrec_diem_tiep.py --app). Nut "Doi" cua app dung mo hinh nay (lap_lich_vn.goi_y_thay_the).
        lai = ch["kieu_lam_dac_trung"]
        so_cay = []
        for s in seeds:
            m = lgb.LGBMRanker(**T.CO_DINH, **TOT_LGB, random_state=s)
            m.fit(np.c_[Xa, dac_trung_tt(z[f"{lai}_Aoof_s{s}"], ga)], ya, group=ga,
                  eval_set=[(np.c_[Xb, dac_trung_tt(z[f"{lai}_B_s{s}"], gb)], yb)], eval_group=[gb], eval_at=[10],
                  callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
            so_cay.append(m.best_iteration_)
        n_cay = int(np.median(so_cay))
        ds_all = [c for c in ds if len(c["diem"]) >= 2]
        X7, y7, g7, _ = T.tao_mau_oof(ds_all, lich_su, n, S)
        za = np.load(os.path.join(THU_MUC, "diem_app_oof.npz"))
        assert np.array_equal(za["y"], y7) and np.array_equal(za["g"], g7), "mau toan bo khong khop sasrec_diem_tiep --app"
        mapp = lgb.LGBMRanker(**{**T.CO_DINH, "n_estimators": n_cay}, **TOT_LGB, random_state=0)
        mapp.fit(np.c_[X7, dac_trung_tt(za["oof"], g7)], y7, group=g7)
        f_mh = os.path.join(HERE, "models", "lgbm_hanh_vi_toan_quoc_lai_app.txt")
        mapp.booster_.save_model(f_mh)
        R0 = pd.read_csv(OUT + ".csv", encoding="utf-8-sig") if os.path.exists(OUT + ".csv") else None
        dg = (float(R0[(R0.nhom == "tất cả") & R0.cach.str.endswith("(lai)")]["NDCG@10"].iat[0]) if R0 is not None else None)
        json.dump(dict(tham_so={**T.CO_DINH, **TOT_LGB, "n_estimators": n_cay}, so_cay_dung_som=so_cay,
                       dac_trung=T.DT + DT_TT, sasrec="models/sasrec_app.npz", so_lan_du_doan_train=len(g7),
                       danh_gia_C=dict(NDCG10=dg, ghi_chu="do tren C voi mo hinh hoc tren A (results/so_sanh_tuan_tu.md)"),
                       ngay=time.strftime("%Y-%m-%d")),
                  open(f_mh.replace(".txt", "_cau_hinh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"ban app: {n_cay} cay (dung som {so_cay}), {len(g7)} lan du doan -> {f_mh}")
        return

    # ---------------- diem tren C cua moi cach: {ten: [diem seed ...]}, NDCG B: {ten: [..]}
    C_, B_ = {}, {}
    C_["Markov"] = [Xc[:, di["chuyen"]] + 1e-3 * Xc[:, di["pho_bien"]]]
    C_["Phổ biến"] = [Xc[:, di["pho_bien"]]]
    ten_tt = sorted({k.rsplit("_C_s", 1)[0] for k in z.files if "_C_s" in k})
    for t in ten_tt:
        C_[TEN_DE.get(t, t)] = [z[f"{t}_C_s{s}"] for s in seeds]
        B_[TEN_DE.get(t, t)] = [nd(z[f"{t}_B_s{s}"], yb, gb) for s in seeds]
    lai = ch["kieu_lam_dac_trung"]
    imp = []
    for ten, them in (("LightGBM (33 đặc trưng)", None), (f"LightGBM + {TEN_DE.get(lai, lai)} (lai)", lai)):
        C_[ten], B_[ten] = [], []
        for s in seeds:
            if them:
                A2 = np.c_[Xa, dac_trung_tt(z[f"{them}_Aoof_s{s}"], ga)]
                B2 = np.c_[Xb, dac_trung_tt(z[f"{them}_B_s{s}"], gb)]
                C2 = np.c_[Xc, dac_trung_tt(z[f"{them}_C_s{s}"], gc)]
            else:
                A2, B2, C2 = Xa, Xb, Xc
            m = lgb.LGBMRanker(**T.CO_DINH, **TOT_LGB, random_state=s)
            m.fit(A2, ya, group=ga, eval_set=[(B2, yb)], eval_group=[gb], eval_at=[10],
                  callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
            B_[ten].append(nd(m.predict(B2), yb, gb))
            C_[ten].append(m.predict(C2))
            if them:
                imp.append(pd.Series(m.booster_.feature_importance("gain"), index=T.DT + DT_TT))
        print(f"  {ten}: B {np.mean(B_[ten]):.4f} ({time.time() - t0:.0f}s)", flush=True)

    # ---------------- bang C: tong + theo nguon + theo k
    nhom = [("tất cả", np.ones(len(gc), bool))] + \
           [(f"nguồn: {x}", (mc.nguon == x).to_numpy()) for x in ("tour", "yfcc", "commons")] + \
           [("k = 1", (mc.k == 1).to_numpy()), ("k = 2", (mc.k == 2).to_numpy()), ("k ≥ 3", (mc.k >= 3).to_numpy())]
    rows = []
    for ten, ds_ in C_.items():
        r = np.array([T.chi_so(d, yc, gc) for d in ds_])          # (seed, lan, chi so)
        for tn, msk in nhom:
            v = r[:, msk].mean(1)                                   # (seed, chi so)
            rows.append(dict(cach=ten, nhom=tn, so_mau=int(msk.sum()),
                             NDCG10_B=round(float(np.mean(B_[ten])), 4) if ten in B_ else np.nan,
                             **{c: v[:, j].mean() for j, c in enumerate(T.TEN_CS)},
                             NDCG10_sd=v[:, 4].std() if len(ds_) > 1 else 0.0))
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    # ---------------- bootstrap ghep cap so voi LightGBM (diem TB z-score cac seed)
    rng = np.random.default_rng(0)
    tb = {t: np.mean([z_nhom(d, gc) for d in ds_], 0) for t, ds_ in C_.items()}
    goc = T.chi_so(tb["LightGBM (33 đặc trưng)"], yc, gc)[:, 4]
    chenh = {}
    for t in C_:
        if t == "LightGBM (33 đặc trưng)":
            continue
        d = T.chi_so(tb[t], yc, gc)[:, 4] - goc
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
        lo, hi = np.percentile(bs, [2.5, 97.5])
        chenh[t] = f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")

    def bang(tn):
        x = R[R.nhom == tn].sort_values("NDCG@10", ascending=False)
        b = pd.DataFrame({"Cách": x.cach, "NDCG@10 B": x.NDCG10_B.map(lambda v: "–" if v != v else f"{v:.3f}"),
                          **{c: x[c].map(lambda v: f"{v:.3f}") for c in T.TEN_CS[:4]},
                          "NDCG@10": [f"{a:.3f}" + (f" ± {s:.3f}" if s > 0 else "") for a, s in zip(x["NDCG@10"], x.NDCG10_sd)]})
        if tn == "tất cả":
            b["Chênh NDCG@10 so với LightGBM (KTC 95%)"] = [chenh.get(t, "–") for t in x.cach]
        return f"n = {int(x.so_mau.iat[0])} lần dự đoán\n\n" + bang_md(b)

    lgb_B = np.mean(B_["LightGBM (33 đặc trưng)"])
    ten_lai = [t for t in C_ if t.endswith("(lai)")][0]
    dung_lai = np.mean(B_[ten_lai]) > lgb_B
    L = pd.read_csv(os.path.join(THU_MUC, "luoi_B.csv"))
    impm = pd.concat(imp, axis=1).mean(1)
    impm = (impm / impm.sum()).sort_values(ascending=False).round(3)
    md = ["# Mô hình tuần tự (SASRec, GRU4Rec) so với LightGBM – gợi ý điểm tiếp theo (toàn quốc)", "",
          f"Cùng bài toán, cùng mẫu, cùng tập ứng viên với `hanh_vi_toan_quoc.md` (A {len(ga)}, B {len(gb)}, C {len(gc)} lần "
          f"dự đoán; trung bình {np.mean(gc):.0f} ứng viên). Mô hình tuần tự: `train/huong1_hanh_vi/sasrec_diem_tiep.py` "
          f"(PyTorch, {ch.get('thiet_bi')}); so sánh: `train/huong1_hanh_vi/so_sanh_tuan_tu.py`. Mọi cấu hình chọn trên B, "
          f"{len(seeds)} seed, **C chỉ báo cáo một lần**.", "",
          "- **SASRec** (Kang & McAuley, 2018): Transformer trên chuỗi điểm đã ghé (lịch sử các ngày trước + hành trình "
          "hiện tại, tối đa 30 điểm). **GRU4Rec** (Hidasi et al., 2016): GRU trên cùng chuỗi.",
          "- *Chỉ mã điểm*: bản gốc. *+ nội dung + khoảng cách*: nhúng điểm cộng phép chiếu của vector PhoBERT (câu tour tập A "
          "+ Wikipedia), 12 thẻ, nhóm; cộng độ lệch học được theo 16 nấc log(km) từ điểm vừa ghé (ý tưởng GeoSAN / STAN).",
          "- Hàm mất mát: cross-entropy trên đúng tập ứng viên lúc đánh giá (điểm cùng vùng chưa ghé).",
          f"- **Mô hình lai**: LightGBM 33 đặc trưng + 3 đặc trưng từ {TEN_DE.get(lai, lai)} (điểm, xác suất softmax, log hạng "
          "trong lần dự đoán). Trên A dùng điểm out-of-fold 5 phần theo nhóm (cùng cách chia với thống kê của LightGBM).",
          "", "## Kết quả trên C", "", bang("tất cả"), "",
          "Dấu * = khoảng tin cậy 95 % (bootstrap ghép cặp theo lần dự đoán, 2.000 lần, điểm trung bình z-score các seed) "
          "không chứa 0.", ""]
    for tn, _ in nhom[1:]:
        md += [f"### C – {tn}", "", bang(tn), ""]
    md += ["## Quyết định (quy tắc đặt trước: chỉ dùng mô hình lai nếu hơn LightGBM trên B)", "",
           f"- NDCG@10 trên B: LightGBM {lgb_B:.4f}, mô hình lai {np.mean(B_[ten_lai]):.4f} → "
           + ("**dùng mô hình lai**." if dung_lai else "**giữ LightGBM**."), "",
           "## Độ quan trọng đặc trưng của mô hình lai (gain, TB các seed)", "", bang_md(impm.head(12).rename("gain").to_frame(), True), "",
           "## Lưới mô hình tuần tự trên B (seed 0, 10 tốt nhất)", "", bang_md(L.head(10)), "",
           f"Cấu hình chọn: `{ch['cau_hinh_tot']}`; số epoch dừng sớm: `{ch['epoch']}`.", ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"XONG ({time.time() - t0:.0f}s) -> {OUT}.md")


if __name__ == "__main__":
    main()

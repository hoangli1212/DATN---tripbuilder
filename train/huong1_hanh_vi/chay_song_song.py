# -*- coding: utf-8 -*-
"""
CHAY SONG SONG NHIEU THI NGHIEM HUONG 1 (goi y diem tiep theo) bang joblib - khong can cai them thu vien.

Du lieu tao MOT LAN bang dung cac ham cua train_hanh_vi_toan_quoc.py (cung chia A/B/C, thong ke A out-of-fold, 22 dac
trung), roi chia viec cho nhieu tien trinh (moi tien trinh it luong de khong tranh CPU):
  Giai doan 1 (song song) - CHON SIEU THAM SO TREN B cho cac ho mo hinh xep hang khac:
      XGBoost XGBRanker (rank:ndcg), CatBoost CatBoostRanker (YetiRank). LightGBM dung cau hinh da chon trong
      results/hanh_vi_toan_quoc_luoi.csv (khong chon lai).
  Giai doan 2 (song song) - TRAIN CUOI tren A, dung som tren B, cham MOT LAN tren C:
      moi ho mo hinh x nhieu seed + 3 bien the bo dac trung cua LightGBM.
Ra: results/so_sanh_song_song.md (+ .csv), ghi ca tong thoi gian thuc so voi tong thoi gian neu chay tuan tu.
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/chay_song_song.py [--tien-trinh 4] [--luong 3] [--seed 5]
"""
import argparse
import itertools
import os
import sys
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import train_hanh_vi_toan_quoc as T  # noqa: E402

RA = os.path.join(T.HERE, "results", "so_sanh_song_song")
LUOI_XGB = dict(max_depth=[4, 6, 8], learning_rate=[0.05, 0.1])
LUOI_CAT = dict(depth=[6, 8], learning_rate=[0.05, 0.1])
BIEN_THE = {"day du": T.DT,
            "khong thich nghi phien": [d for d in T.DT if d not in T.PHIEN],
            "khong noi dung": [d for d in T.DT if d not in T.NOI_DUNG],
            "chi hanh vi tap the": ["pho_bien", "chuyen", "chuyen_dem", "cung_chuyen", "gio_khop", "o_lai", "mua_khop",
                                    "kc_km", "kc_hang", "nguon_that", "vi_tri"]}


def chuan_bi():
    """buoc 1-3 cua train_hanh_vi_toan_quoc.main(): nap du lieu, ma tran noi dung / khoang cach, tao mau A (out-of-fold),
    B, C. Tra ve (Xa, ya, ga, Xb, yb, gb, Xc, yc, gc)."""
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
    Xb, yb, gb, _ = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, _ = T.tao_mau(tap["C"], lich_su, tk, S)
    f32 = lambda X: np.ascontiguousarray(X, dtype=np.float32)    # nua bo nho; ca 3 thu vien deu tinh float32 ben trong
    return f32(Xa), ya, np.asarray(ga), f32(Xb), yb, np.asarray(gb), f32(Xc), yc, np.asarray(gc)


def ma_nhom(g):
    """kich thuoc nhom -> ma nhom cho tung dong (XGBoost qid / CatBoost group_id, lien tiep, tang dan)."""
    return np.repeat(np.arange(len(g)), g)


def chay(viec, D, luong):
    """1 lan train (chay trong tien trinh con). viec = dict(ho, bien_the, tham_so, seed, cham_C)."""
    Xa, ya, ga, Xb, yb, gb, Xc, yc, gc = D
    j = [T.DT.index(c) for c in BIEN_THE[viec["bien_the"]]]
    t = time.time()
    if viec["ho"] == "LightGBM":
        import lightgbm as lgb
        m = lgb.LGBMRanker(**T.CO_DINH, **viec["tham_so"], random_state=viec["seed"], n_jobs=luong)
        m.fit(Xa[:, j], ya, group=ga, eval_set=[(Xb[:, j], yb)], eval_group=[gb], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        so_cay, du = m.best_iteration_, m.predict
    elif viec["ho"] == "XGBoost":
        import xgboost as xgb
        m = xgb.XGBRanker(objective="rank:ndcg", n_estimators=1500, subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                          tree_method="hist", max_bin=128, eval_metric="ndcg@10", early_stopping_rounds=T.DUNG_SOM, n_jobs=luong,
                          random_state=viec["seed"], **viec["tham_so"])
        m.fit(Xa[:, j], ya, qid=ma_nhom(ga), eval_set=[(Xb[:, j], yb)], eval_qid=[ma_nhom(gb)], verbose=False)
        so_cay, du = m.best_iteration + 1, m.predict
    else:
        from catboost import CatBoostRanker, Pool
        m = CatBoostRanker(loss_function="YetiRank", iterations=1500, eval_metric="NDCG:top=10", od_type="Iter",
                           od_wait=T.DUNG_SOM, random_seed=viec["seed"], thread_count=luong, verbose=False,
                           allow_writing_files=False, **viec["tham_so"])
        m.fit(Pool(Xa[:, j], ya, group_id=ma_nhom(ga)), eval_set=Pool(Xb[:, j], yb, group_id=ma_nhom(gb)),
              use_best_model=True)
        so_cay, du = m.get_best_iteration() + 1, m.predict
    giay = time.time() - t
    kq = dict(**{k: v for k, v in viec.items() if k != "cham_C"}, so_cay=int(so_cay), giay=round(giay, 1),
              NDCG10_B=round(float(T.chi_so(du(Xb[:, j]), yb, gb)[:, 4].mean()), 4))
    if viec["cham_C"]:                                         # chi giai doan 2 moi cham C
        r = T.chi_so(du(Xc[:, j]), yc, gc).mean(0)
        kq.update({c: round(float(v), 4) for c, v in zip(T.TEN_CS, r)})
    return kq


def song_song(ds_viec, D, tien_trinh, luong, nhan, tien_trinh_nang=2):
    """LightGBM (nhe) chay tien_trinh tien trinh cung luc; XGBoost / CatBoost (ton RAM) chi tien_trinh_nang."""
    t = time.time()
    nhe = [v for v in ds_viec if v["ho"] == "LightGBM"]
    nang = [v for v in ds_viec if v["ho"] != "LightGBM"]
    kq = []
    for ds_, n_ in ((nhe, tien_trinh), (nang, tien_trinh_nang)):
        if ds_:
            kq += Parallel(n_jobs=n_, backend="loky", verbose=0)(delayed(chay)(v, D, luong) for v in ds_)
    thuc = time.time() - t
    tuan_tu = sum(x["giay"] for x in kq)
    print(f"{nhan}: {len(kq)} lan train | thoi gian thuc {thuc:.0f} s | cong don {tuan_tu:.0f} s | nhanh x{tuan_tu / thuc:.1f}",
          flush=True)
    return pd.DataFrame(kq), thuc, tuan_tu


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tien-trinh", type=int, default=4, help="so tien trinh chay cung luc")
    ap.add_argument("--luong", type=int, default=3, help="so luong CPU moi tien trinh")
    ap.add_argument("--tien-trinh-nang", type=int, default=2, help="so tien trinh XGBoost / CatBoost cung luc (ton RAM)")
    ap.add_argument("--seed", type=int, default=5, help="so seed moi ho mo hinh o giai doan 2")
    a = ap.parse_args()
    t0 = time.time()
    print("tao du lieu (1 lan)...", flush=True)
    D = chuan_bi()
    print(f"  A {len(D[2])} | B {len(D[5])} | C {len(D[8])} lan du doan ({time.time() - t0:.0f} s)", flush=True)

    # ---- giai doan 1: chon sieu tham so tren B (seed 0)
    L = pd.read_csv(T.OUT + "_luoi.csv", encoding="utf-8-sig").sort_values("NDCG10_B", ascending=False).iloc[0]
    tot = {"LightGBM": dict(num_leaves=int(L.num_leaves), learning_rate=float(L.learning_rate),
                            min_child_samples=int(L.min_child_samples))}
    viec1 = [dict(ho=h, bien_the="day du", tham_so=dict(zip(luoi, v)), seed=0, cham_C=False)
             for h, luoi in (("XGBoost", LUOI_XGB), ("CatBoost", LUOI_CAT)) for v in itertools.product(*luoi.values())]
    K1, thuc1, tt1 = song_song(viec1, D, a.tien_trinh, a.luong, "giai doan 1 (chon tham so tren B)", a.tien_trinh_nang)
    for h in ("XGBoost", "CatBoost"):
        x = K1[K1.ho == h].sort_values("NDCG10_B", ascending=False).iloc[0]
        tot[h] = x.tham_so

    # ---- giai doan 2: train cuoi nhieu seed + bien the LightGBM, cham C
    seeds = list(range(a.seed))
    viec2 = [dict(ho=h, bien_the="day du", tham_so=tot[h], seed=s, cham_C=True) for h in tot for s in seeds]
    viec2 += [dict(ho="LightGBM", bien_the=b, tham_so=tot["LightGBM"], seed=s, cham_C=True)
              for b in BIEN_THE if b != "day du" for s in seeds[:3]]
    K2, thuc2, tt2 = song_song(viec2, D, a.tien_trinh, a.luong, "giai doan 2 (train cuoi, cham C)", a.tien_trinh_nang)

    # ---- bao cao
    K1.assign(tham_so=K1.tham_so.astype(str)).to_csv(RA + "_giai_doan_1.csv", index=False, encoding="utf-8-sig")
    K2.assign(tham_so=K2.tham_so.astype(str)).to_csv(RA + ".csv", index=False, encoding="utf-8-sig")
    tom = K2.groupby(["ho", "bien_the"]).agg(so_seed=("seed", "count"), NDCG10_C=("NDCG@10", "mean"),
                                             NDCG10_C_lech=("NDCG@10", "std"), Hit1_C=("Hit@1", "mean"),
                                             Hit10_C=("Hit@10", "mean"), MRR_C=("MRR", "mean"),
                                             so_cay=("so_cay", "mean"), giay_moi_lan=("giay", "mean")).round(4)
    tom = tom.sort_values("NDCG10_C", ascending=False)

    def md(df):
        df = df.reset_index()
        hang = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            hang.append("| " + " | ".join(f"{v:.4f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(hang)
    dong = ["# Hướng 1 – So sánh nhiều mô hình xếp hạng, chạy song song (joblib)", "",
            f"Dữ liệu tạo một lần bằng các hàm của `train_hanh_vi_toan_quoc.py` (cùng chia A / B / C, thống kê A "
            f"out-of-fold): A {len(D[2])}, B {len(D[5])}, C {len(D[8])} lần dự đoán. {a.tien_trinh} tiến trình × "
            f"{a.luong} luồng CPU (XGBoost / CatBoost: {a.tien_trinh_nang} tiến trình vì tốn RAM; máy 7,8 GB).", "",
            "## Thời gian", "",
            "| Giai đoạn | Số lần train | Thời gian thực (s) | Cộng dồn nếu chạy tuần tự (s) | Nhanh hơn |", "|---|---|---|---|---|",
            f"| 1 – chọn tham số trên B | {len(K1)} | {thuc1:.0f} | {tt1:.0f} | ×{tt1 / thuc1:.1f} |",
            f"| 2 – train cuối, chấm C | {len(K2)} | {thuc2:.0f} | {tt2:.0f} | ×{tt2 / thuc2:.1f} |",
            f"| Tổng (kể cả tạo dữ liệu) | {len(K1) + len(K2)} | {time.time() - t0:.0f} | | |", "",
            "## Giai đoạn 1 – chọn siêu tham số trên B (seed 0)", "",
            md(K1.assign(tham_so=K1.tham_so.astype(str))[["ho", "tham_so", "NDCG10_B", "so_cay", "giay"]]
               .sort_values(["ho", "NDCG10_B"], ascending=[True, False]).set_index("ho")), "",
            "Cấu hình chọn: " + "; ".join(f"{h} {tot[h]}" for h in tot) + " (LightGBM: lấy từ `hanh_vi_toan_quoc_luoi.csv`).", "",
            "## Giai đoạn 2 – kết quả trên C (trung bình các seed)", "", md(tom), "",
            "Ghi chú: LightGBM ở đây chạy với số luồng giới hạn nên có thể lệch rất nhỏ so với `hanh_vi_toan_quoc.md` "
            "(thứ tự cộng số thực khác khi đổi số luồng)."]
    open(RA + ".md", "w", encoding="utf-8").write("\n".join(dong))
    print(tom.to_string())
    print("ghi", RA + ".md")


if __name__ == "__main__":
    main()

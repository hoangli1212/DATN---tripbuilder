# -*- coding: utf-8 -*-
"""
SUA HAN CHE MUC 42.3 (ghi_chu_han_che.md): moc gio dung truoc ten diem trong lich trinh tour co the la gio cua HOAT DONG
TRUOC (vd "11h15 an trua ... Cho noi Cai Rang"). Ban sua (xu_ly/lam_giau_dia_diem.py, buoi_tour): bo moc gio khi giua moc
gio va ten diem co ten mot diem khac cua cung ngay tour.

So sanh 2 tep gio tren mo hinh goi y diem tiep theo (dac trung gio_khop): sieu tham so co dinh (da chon tren B), 3 seed,
CHON theo NDCG@10 tren B (chi doi khi hon qua 2 do lech chuan giua seed), C chi bao cao. Ra: results/gio_tour_sua.md
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/thu_gio_tour.py results/_luot_ghe_gio_tour_sua.csv
  (tep tao bang xu_ly/lam_giau_dia_diem.buoi_tour voi BO_MOC_DIEM_KHAC = True)
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train", "huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402


def chay(f_gio, ts):
    import lightgbm as lgb
    dd, lg = T.nap(f_gio=f_gio)
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC, NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd), THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(),
             THOI_GIAN=dd.time.to_numpy() / 3600, XN=dd.so_nguon_xac_nhan.to_numpy(float),
             AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()), TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()),
             WIKI=(dd.co_wiki_vi == True).to_numpy(float), THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
    tk = T.ThongKe(tap["A"], n)
    Xb, yb, gb, _ = T.tao_mau(tap["B"], lich_su, tk, S)
    Xc, yc, gc, _ = T.tao_mau(tap["C"], lich_su, tk, S)
    b_, c_ = [], []
    for s in T.SEEDS:
        m = lgb.LGBMRanker(**T.CO_DINH, **ts, random_state=s)
        m.fit(Xa, ya, group=ga, eval_set=[(Xb, yb)], eval_group=[gb], eval_at=[10],
              callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
        b_.append(T.chi_so(m.predict(Xb), yb, gb)[:, 4].mean())
        c_.append(T.chi_so(m.predict(Xc), yc, gc)[:, 4].mean())
    return dict(so_luot_co_gio=int(lg.gio_lich_trinh.notna().sum()), B=np.mean(b_), B_sd=np.std(b_), C=np.mean(c_),
                C_sd=np.std(c_))


def main():
    ch = json.load(open(T.MODEL.replace(".txt", "_cau_hinh.json"), encoding="utf-8"))
    ts = {k: ch["tham_so"][k] for k in ("num_leaves", "learning_rate", "min_child_samples")}
    R = {"Giờ cũ": chay(None, ts), "Giờ đã sửa": chay(sys.argv[1], ts)}
    for k, v in R.items():
        print(k, v, flush=True)
    cu, moi = R["Giờ cũ"], R["Giờ đã sửa"]
    chon = "Giờ đã sửa" if moi["B"] - cu["B"] > 2 * max(cu["B_sd"], moi["B_sd"]) else (
        "Giờ cũ" if cu["B"] - moi["B"] > 2 * max(cu["B_sd"], moi["B_sd"]) else "ngang nhau trên B")
    md = ["# Sửa trích giờ lịch trình tour (mốc giờ của hoạt động trước)", "",
          f"Siêu tham số cố định (đã chọn trên B): {ts}; 3 seed. Chọn trên B; C chỉ báo cáo.", "",
          "| Tệp giờ | Lượt tour có giờ | NDCG@10 B | NDCG@10 C |", "|---|---|---|---|"]
    md += [f"| {k} | {v['so_luot_co_gio']} | {v['B']:.4f} ± {v['B_sd']:.4f} | {v['C']:.4f} ± {v['C_sd']:.4f} |"
           for k, v in R.items()]
    md += ["", f"**Trên B: {chon}.**"]
    open(os.path.join(HERE, "results", "gio_tour_sua.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

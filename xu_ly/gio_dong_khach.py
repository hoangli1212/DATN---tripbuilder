# -*- coding: utf-8 -*-
"""
GIO DOAN TOUR DEN / GIO VANG HON THEO TUNG DIEM (04/12/2026).

Hai nguon DO DUOC duoc DANH GIA truoc khi dung (khong bia):
  - tour: GIO DOAN TOUR DEN theo lich trinh tour (du_lieu_train/toan_quoc/luot_ghe_gio_tour.csv).
  - anh:  LUOT GHE tu hanh trinh anh ca nhan (YFCC 2004-2014 + Commons; 1 nguoi / ngay / diem = 1 luot, bo gio 0-5,
          22-24 va moc chi co ngay).
Moi nguon -> ty le 8 khung 2 gio (6-8 ... 20-22). DANH GIA CHEO (cho m luot that cua 1 diem, du doan phan bo phan con
lai, L1): voi nguon ANH, du lieu rieng cua diem KHONG tot hon phan bo chung ca nuoc ngay ca khi co 20 luot (gio chup
anh chi phan anh nhip chung trong ngay) -> KHONG dung anh cho tung diem. Voi nguon TOUR, 5 luot rieng da tot hon han
loai diem / phan bo chung -> app chi dung GIO DOAN TOUR, co rut nhe ve phan bo chung (K chon theo danh gia cheo).
muc: "rieng" (>= 10 luot tour), "it" (5-9), "khong" (< 5: app khong hien goi y).
Ket qua + bang danh gia: results/gio_dong_khach.md. Doc lai = chay lai script (khong ngau nhien: seed co dinh).

CHAY: .venv\\Scripts\\python.exe xu_ly\\gio_dong_khach.py
"""
import os

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAIN = os.path.join(GOC, "du_lieu_train", "toan_quoc")
UD = os.path.join(GOC, "ung_dung")
KHUNG = list(range(6, 22, 2))                       # bat dau cac khung 2 gio
K_THU = (0, 2, 5, 10, 30, 100)
NGUONG_RIENG, NGUONG_IT = 10, 5
SO_LUOT_THU = (5, 10, 20)


def khung_cua(gio):
    g = np.floor(np.asarray(gio, float))
    i = ((g - 6) // 2).astype(int)
    return np.where((g >= 6) & (g < 22), i, -1)


def dem(i):
    return np.bincount(np.asarray(i)[np.asarray(i) >= 0], minlength=len(KHUNG)).astype(float)


def nap():
    lg = pd.read_csv(os.path.join(TRAIN, "luot_ghe.csv"), encoding="utf-8-sig")
    ht = pd.read_csv(os.path.join(TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    x = lg.merge(ht[["trail_id", "nguon", "nguoi_dung"]], on="trail_id")
    x = x[x.nguon.isin(["yfcc", "commons"])].copy()
    t = pd.to_datetime(x.t_dau, errors="coerce")
    x = x[t.notna() & (t.dt.strftime("%H:%M:%S") != "00:00:00")].copy()
    t = pd.to_datetime(x.t_dau)
    x["k"] = khung_cua(t.dt.hour + t.dt.minute / 60)
    anh = x[x.k >= 0][["ma_dd", "k"]]
    g = pd.read_csv(os.path.join(TRAIN, "luot_ghe_gio_tour.csv"), encoding="utf-8-sig")
    g["k"] = khung_cua(g.gio_lich_trinh)
    tour = g[g.k >= 0][["ma_dd", "k"]]
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")
    return anh, tour, app


def danh_gia_cheo(bang, app, seed=42):
    """m luot that -> du doan phan bo phan con lai (L1). Prior loai diem / chung tinh LOAI TRU diem dang thu (khong ro ri).
    -> {m: (so diem, {cach: L1 trung binh})}"""
    rng = np.random.default_rng(seed)
    nh = app.drop_duplicates("ma_dd").set_index("ma_dd").nhom
    bn = bang.merge(app[["ma_dd", "nhom"]].drop_duplicates("ma_dd"), on="ma_dd", how="left")
    ra = {}
    for m in SO_LUOT_THU:
        kq, so = {}, 0
        for ma, g in bang.groupby("ma_dd"):
            if len(g) < m + 15:
                continue
            so += 1
            khac = bn[bn.ma_dd != ma]
            chung = dem(khac.k.to_numpy())
            chung /= chung.sum()
            c_l = dem(khac[khac.nhom == nh.get(ma)].k.to_numpy())
            loai = (c_l + 10 * chung) / (c_l.sum() + 10)
            ks = g.k.to_numpy()
            for _ in range(30):
                idx = rng.permutation(len(g))
                ct, cc = dem(ks[idx[:m]]), dem(ks[idx[m:]])
                that = cc / cc.sum()
                kq.setdefault("chung", []).append(np.abs(chung - that).sum())
                kq.setdefault("loai", []).append(np.abs(loai - that).sum())
                for K in K_THU:
                    kq.setdefault(K, []).append(np.abs((ct + K * chung) / (m + K) - that).sum())
        ra[m] = (so, {k: float(np.mean(v)) for k, v in kq.items()})
    return ra


def chon_k(dg):
    """K co L1 trung binh (qua cac m) thap nhat."""
    return min(K_THU, key=lambda K: np.mean([v[1][K] for v in dg.values() if v[0]]))


def bang_md(ten, dg):
    dong = [f"**{ten}** – L1 trung bình (thấp hơn là tốt):", "",
            "| Lượt thật dùng | Số điểm | Phân bố chung | Theo loại điểm | Dùng thẳng | "
            + " | ".join(f"Co rút K={K}" for K in K_THU if K) + " |",
            "|---" * (5 + len([K for K in K_THU if K])) + "|"]
    for m, (so, v) in dg.items():
        dong.append(f"| {m} | {so} | {v['chung']:.3f} | {v['loai']:.3f} | {v[0]:.3f} | "
                    + " | ".join(f"{v[K]:.3f}" for K in K_THU if K) + " |")
    return dong + [""]


def nhan_khung(ds):
    return ", ".join(f"{KHUNG[i]}–{KHUNG[i] + 2}h" for i in sorted(ds))


def main():
    anh, tour, app = nap()
    dg_anh, dg_tour = danh_gia_cheo(anh, app), danh_gia_cheo(tour, app)
    K = chon_k(dg_tour)
    chung = dem(tour.k.to_numpy())
    chung /= chung.sum()
    hang = []
    for _, r in app.drop_duplicates("ma_dd").iterrows():
        ct = dem(tour[tour.ma_dd == r.ma_dd].k.to_numpy())
        n = int(ct.sum())
        p = (ct + K * chung) / (n + K)
        muc = "rieng" if n >= NGUONG_RIENG else "it" if n >= NGUONG_IT else "khong"
        tt = np.argsort(p)
        hang.append(dict(ma_dd=int(r.ma_dd), ten=r.ten, vung=r.vung, nhom=r.nhom, n_tour=n, muc=muc,
                         **{f"t{i}": round(float(v), 3) for i, v in enumerate(p)},
                         dong_nhat=nhan_khung(tt[-2:])))
    out = pd.DataFrame(hang)
    out.to_csv(os.path.join(UD, "gio_dong_khach.csv"), index=False, encoding="utf-8")
    dm = out.muc.value_counts().to_dict()
    md = ["# Giờ đoàn tour đến / giờ vắng hơn theo từng điểm (04/12/2026)", "",
          "Script: `xu_ly/gio_dong_khach.py` → `ung_dung/gio_dong_khach.csv` (app: thẻ điểm trong lịch, trang chi tiết).", "",
          "## Dữ liệu",
          f"- Giờ đoàn tour đến theo lịch trình tour: **{len(tour):,}** lượt, {tour.ma_dd.nunique()} điểm.",
          f"- Lượt ghé từ ảnh cá nhân (YFCC 2004–2014 + Commons), giờ 6–22: **{len(anh):,}** lượt, {anh.ma_dd.nunique()} điểm "
          "(1 người / ngày / điểm = 1 lượt; bỏ giờ 0–5, 22–24 vì máy ảnh sai múi giờ, bỏ mốc chỉ có ngày).", "",
          "## Đánh giá chéo",
          "Với mỗi điểm đủ dữ liệu: lấy ngẫu nhiên m lượt thật, dự đoán phân bố 8 khung giờ (6–22h) của **phần còn lại**; "
          "30 lần / điểm. Phân bố chung và theo loại điểm tính **không gồm** điểm đang thử.", ""]
    md += bang_md("Nguồn giờ đoàn tour", dg_tour) + bang_md("Nguồn giờ chụp ảnh", dg_anh)
    md += ["## Kết luận",
           "- **Giờ chụp ảnh**: dữ liệu riêng của điểm không tốt hơn phân bố chung cả nước kể cả với 20 lượt → chỉ phản ánh "
           "nhịp chung trong ngày; **không dùng** cho từng điểm.",
           f"- **Giờ đoàn tour**: dữ liệu riêng tốt hơn hẳn loại điểm / phân bố chung ngay từ 5 lượt → app dùng nguồn này, "
           f"co rút về phân bố chung với **K = {K}** (chọn theo bảng trên).",
           f"- Mức hiển thị trên {len(out)} điểm app: đủ dữ liệu (≥ {NGUONG_RIENG} lượt tour) **{dm.get('rieng', 0)}**, "
           f"ít dữ liệu (5–9) **{dm.get('it', 0)}**, không hiện **{dm.get('khong', 0)}**.", "",
           "## Hạn chế",
           "- Giờ tour là lịch trình công bố (gồm cả giờ ước của bước chuẩn hóa), không phải giờ đến thật; khách tự túc, "
           "khách địa phương và ngày lễ không có trong số liệu.",
           "- Chỉ số để **gợi ý né giờ đoàn tour**, không phải đếm người."]
    os.makedirs(os.path.join(GOC, "results"), exist_ok=True)
    with open(os.path.join(GOC, "results", "gio_dong_khach.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

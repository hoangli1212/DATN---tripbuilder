# -*- coding: utf-8 -*-
"""
THUOC DO DOC LAP VOI TOUR CHO LICH NHIEU NGAY (13/11/2026) - giam de doa "giong tour cong ty khong phai tot cho nguoi dung"
va "77 % du lieu la tour" (Chuong 4 muc 4.9.2).

Dung LAI cac lich da lap (cot chu_ky trong results/danh_gia_toan_quoc_app_<tap>_bg_<cau_hinh>.csv - KHONG lap lai lich), so
voi NGAY DI THAT CUA DU KHACH TU TUC (nguon yfcc + commons, cung tap danh gia, cung vung, >= 2 diem cua app):
  giong_tu_tuc  TB moi ngay lich: Jaccard lon nhat voi 1 ngay tu tuc cung vung (giong dinh nghia giong_tour)
  phu_tu_tuc    % trong min(8, 2 x so ngay) diem co NHIEU NGUOI TU TUC ghe nhat (TAP HOC: A khi danh gia B, A+B khi C)
                co trong lich

QUY TAC DAT TRUOC (viet TRUOC khi chay, 13/11/2026):
 - Chi cac vung co >= 5 ngay tu tuc trong tap danh gia (it hon -> Jaccard lon nhat qua nhieu nhieu); bao cao so vung, so lich.
 - Thuoc do PHU, KHONG dung de chon cau hinh (cau hinh ung dung da chon tren B theo giong_tour, muc 89). Bao cao ca B va C,
   bootstrap ghep cap 2.000 lan (seed 0), so sanh bao_gom_10 voi day_du va chi_pho_bien.
 - Ket qua nao cung ghi lai (ke ca khi bao_gom_10 kem hon).
Ra: results/giong_tu_tuc.md
CHAY (tu tripbuilder):  .venv\\Scripts\\python.exe train/danh_gia_app/giong_tu_tuc.py
"""
import os
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.environ["MO_RONG"] = "0"
os.chdir(os.path.join(GOC, "ung_dung"))
import lap_lich_vn as L  # noqa: E402

TQ_TRAIN = os.path.join(GOC, "du_lieu_train", "toan_quoc")
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
RES = os.path.join(GOC, "results")
CH = ["day_du", "chi_pho_bien", "bao_gom_05", "bao_gom_10"]
TOI_THIEU = 5


def du_lieu(b):
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig").merge(ht, on="trail_id")
    lg = lg[lg.nguon != "tour"]
    ma_vung = dict(zip(*pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")[["ten_vung", "ma_vung"]].T.values))
    chi_so = {}
    for k in range(b.n_ra_soat, len(b.dd)):
        chi_so.setdefault(int(b.dd[k]["ma_dd"]), k)
    lg = lg.assign(k=lg.ma_dd.map(chi_so), v=lg.vung.map(ma_vung)).dropna(subset=["k", "v"])
    lg["k"] = lg.k.astype(int)
    lg = lg[[b.dd[k]["vung"] == v for k, v in zip(lg.k, lg.v)]]
    return lg


def chi_so(df, ngay, hay_di):
    gt, pt, giu = [], [], []
    for _, r in df.iterrows():
        nd = ngay.get(r.vung, [])
        if len(nd) < TOI_THIEU:
            giu.append(False)
            gt.append(np.nan), pt.append(np.nan)
            continue
        cac = [set(int(x) for x in s.split(",") if x != "") for s in str(r.chu_ky).split("|")]
        jac = [max(len(c & t) / len(c | t) for t in nd) for c in cac if c]
        can = hay_di[r.vung][:min(8, 2 * int(r.so_ngay))]
        ma = set().union(*cac)
        giu.append(True)
        gt.append(float(np.mean(jac)) if jac else 0.0)
        pt.append(float(np.mean([k in ma for k in can])) if can else np.nan)
    return np.array(gt), np.array(pt), np.array(giu)


def bs(d, rng):
    d = d[np.isfinite(d)]
    m = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
    lo, hi = np.percentile(m, [2.5, 97.5])
    s = "*" if lo > 0 or hi < 0 else ""
    return f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]{s}".replace(".", ",")


def main():
    b = L.BoLapLichVN()
    lg = du_lieu(b)
    L_ = ["# Thước đo độc lập với tour: giống ngày đi của du khách tự túc", "",
          "Tạo bởi `train/danh_gia_app/giong_tu_tuc.py` (quy tắc đặt trước trong docstring). Dùng lại các lịch đã lập ở "
          "`bao_gom.md` (cột `chu_ky`), so với ngày đi thật của du khách tự túc (YFCC + Commons) cùng vùng, cùng tập đánh "
          "giá. Thước đo phụ – không dùng để chọn cấu hình.", ""]
    rng = np.random.default_rng(0)
    for tap, hoc in (("B", "A"), ("C", "AB")):
        g = lg[lg.tap == tap]
        ngay = {v: [s for s in (set(x.k) for _, x in gg.groupby("trail_id")) if len(s) >= 2] for v, gg in g.groupby("v")}
        h = lg[lg.tap.isin(list(hoc))]
        hay_di = {v: [int(k) for k in gg.groupby("k").nguoi_dung.nunique().sort_values(ascending=False, kind="stable")
                      .index[:8]] for v, gg in h.groupby("v")}
        kq = {}
        for ch in CH:
            f = os.path.join(RES, f"danh_gia_toan_quoc_app_{tap}_bg_{ch}.csv")
            df = pd.read_csv(f, encoding="utf-8-sig")
            df["vung"] = df.vung.astype(str)
            for v in df.vung.unique():
                hay_di.setdefault(v, [])
            kq[ch] = (df,) + chi_so(df, ngay, hay_di)
        giu = kq[CH[0]][3]
        vung_dung = sorted(set(kq[CH[0]][0].vung[giu]))
        so_ngay_tt = sum(len(ngay.get(v, [])) for v in vung_dung)
        L_ += [f"## Tập {tap} ({int(giu.sum())} lịch, {len(vung_dung)} vùng có ≥ {TOI_THIEU} ngày tự túc; "
               f"{so_ngay_tt} ngày tự túc)", "",
               "| Cấu hình | Giống tự túc | Phủ điểm tự túc hay đến | Giống tour (tham chiếu) |", "|---|---|---|---|"]
        for ch in CH:
            df, gt, pt, _ = kq[ch]
            L_.append(f"| {ch} | {np.nanmean(gt[giu]):.3f} | {np.nanmean(pt[giu]):.3f} | "
                      f"{df.giong_tour[giu].mean():.3f} |".replace(".", ","))
        L_ += ["", "| So sánh (ghép cặp, KTC 95 %) | Giống tự túc | Phủ điểm tự túc hay đến |", "|---|---|---|"]
        for a, c in (("bao_gom_10", "day_du"), ("bao_gom_10", "chi_pho_bien"), ("chi_pho_bien", "day_du")):
            assert (kq[a][0][["vung", "so_ngay", "so_thich"]].values == kq[c][0][["vung", "so_ngay", "so_thich"]].values).all()
            L_.append(f"| {a} − {c} | {bs((kq[a][1] - kq[c][1])[giu], rng)} | {bs((kq[a][2] - kq[c][2])[giu], rng)} |")
        L_.append("")
    L_ += ["**Lưu ý.** Ngày tự túc ít (YFCC 2004–2014, Commons) và thường chỉ 2–3 điểm của app, nên Jaccard thấp và nhiễu "
           "hơn “giống tour”; thước đo này bổ sung, không thay thế thử nghiệm với người dùng thật.", ""]
    open(os.path.join(RES, "giong_tu_tuc.md"), "w", encoding="utf-8").write("\n".join(L_))
    print("\n".join(L_))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
LAP LICH VOI DIEM GOI Y DONG: diem LightGBM duoc TINH LAI sau moi diem da chon (ngu canh phien thay doi), thay cho
diem thuong tinh mot lan tu diem dau (danh_gia_lap_lich_toan_quoc.py: LightGBM tinh 0,326 / chon lan luot 0,358).

Cung thi nghiem: moi ngay that >= 3 diem (B: 400 ngay chon tham so, C: 820 ngay bao cao 1 lan), biet diem dau + so diem n.
CACH:
  tham lam dong   : moi buoc chon b = argmax( chuan(diem LightGBM | cac diem da chon) - W x phut(diem cuoi -> b) / 60 )
  chum dong (3)   : tim kiem chum do rong 3 voi cung ham diem cong don
  OR-Tools cuon   : moi buoc giai OR-Tools (diem thuong = LightGBM | da chon, chi phi W x phut), CHOT diem dau tien
                    cua loi giai, lap lai (150 ms / lan giai)
  -> sau khi chon xong tap diem: SAP LAI THU TU bang OR-Tools (duong di ngan nhat tu diem dau, ket thuc tu do) de giam km
     (tap diem va Jaccard khong doi).
W chon tren B: luoi {0, 0.1, 0.2, 0.5, 1, 2} (diem chuan hoa [0, 1] tru W x gio di chuyen).
Ra: results/lap_lich_dong.md (+ .csv)
CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/lap_lich_dong.py
"""
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402
import danh_gia_lap_lich_toan_quoc as D  # noqa: E402

OUT = os.path.join(HERE, "results", "lap_lich_dong")
LUOI_W = [0.0, 0.1, 0.2, 0.5, 1.0, 2.0]
CHUM = 3
D.MS = 150


def sap_lai(f, chon, PH):
    """thu tu di ngan nhat (phut) qua tap `chon`, xuat phat f, ket thuc tu do (OR-Tools, khong bo diem nao)."""
    if len(chon) <= 1:
        return list(chon)
    from ortools.constraint_solver import pywrapcp, routing_enums_pb2
    nut = [f] + list(chon) + [-1]
    N = len(nut)
    C = [[0 if (j == N - 1 or i == N - 1) else int(round(PH[nut[i], nut[j]] * 10)) for j in range(N)] for i in range(N)]
    mgr = pywrapcp.RoutingIndexManager(N, 1, [0], [N - 1])
    r = pywrapcp.RoutingModel(mgr)
    r.SetArcCostEvaluatorOfAllVehicles(r.RegisterTransitMatrix(C))
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.FromMilliseconds(100)
    sol = r.SolveWithParameters(p)
    if sol is None:
        return list(chon)
    out, i = [], r.Start(0)
    while not r.IsEnd(i):
        nd = mgr.IndexToNode(i)
        if 0 < nd < N - 1:
            out.append(nut[nd])
        i = sol.Value(r.NextVar(i))
    return out


def main():
    import lightgbm as lgb
    t0 = time.time()
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    KM, PH = D.ma_tran_duong(dd)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    S = dict(KC=6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                              np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2)),
             NHOM=dd.nhom.to_numpy(), COS=T.noi_dung(dd), THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(),
             THOI_GIAN=dd.time.to_numpy() / 3600, XN=dd.so_nguon_xac_nhan.to_numpy(float),
             AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()), TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()),
             WIKI=(dd.co_wiki_vi == True).to_numpy(float), THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})
    tk = T.ThongKe([c for c in ds if c["tap"] == "A"], n)
    bst = lgb.Booster(model_file=T.MODEL)

    def diem(tien, ung, c):
        gio = c["gio"][min(len(tien), len(c["gio"])) - 1]
        return D.chuan(bst.predict(T.dac_trung(tk, ung, tien, [], gio, c["mua"], int(c["nguon"] != "tour"), S)))

    def mot_ngay(c, cach, W):
        d = list(dict.fromkeys(c["diem"]))
        f, dung, k = d[0], set(d[1:]), len(d) - 1
        tat_ca = S["THEO_VUNG"][c["vung"]]
        tat_ca = tat_ca[tat_ca != f]
        if cach == "tham lam dong":
            tien = [f]
            for _ in range(k):
                con = tat_ca[~np.isin(tat_ca, tien)]
                gt = diem(tien, con, c) - W * PH[tien[-1], con] / 60
                tien.append(con[int(np.argmax(gt))])
            chon = tien[1:]
        elif cach == "chum dong":
            chum = [(0.0, [f])]
            for _ in range(k):
                moi = []
                for tong, tien in chum:
                    con = tat_ca[~np.isin(tat_ca, tien)]
                    gt = diem(tien, con, c) - W * PH[tien[-1], con] / 60
                    for j in np.argsort(-gt)[:CHUM]:
                        moi.append((tong + gt[j], tien + [con[j]]))
                chum = sorted(moi, key=lambda x: -x[0])[:CHUM]
            chon = chum[0][1][1:]
        else:                                                  # OR-Tools cuon
            tien = [f]
            while len(tien) - 1 < k:
                con = tat_ca[~np.isin(tat_ca, tien)]
                th = diem(tien, con, c)
                top = np.argsort(-th)[:D.SO_UNG_VIEN]
                lich = D.lap(tien[-1], con[top], th[top], k - (len(tien) - 1), PH, W / 60 if W else 0.0)
                tien.append(lich[0] if lich else con[top[0]])
            chon = tien[1:]
        lich = sap_lai(f, chon, PH)
        km = sum(KM[a, b] for a, b in zip([f] + lich[:-1], lich))
        ch = set(lich)
        return dict(jaccard=len(ch & dung) / max(1, len(ch | dung)), do_phu=len(ch & dung) / max(1, len(dung)), km=km)

    ngay_B = [c for c in ds if c["tap"] == "B" and len(set(c["diem"])) >= 3]
    ngay_C = [c for c in ds if c["tap"] == "C" and len(set(c["diem"])) >= 3]
    rng = np.random.default_rng(0)
    mau_B = [ngay_B[i] for i in rng.choice(len(ngay_B), min(400, len(ngay_B)), replace=False)]   # = mau B cua thi nghiem truoc
    CACH = ["tham lam dong", "chum dong", "OR-Tools cuon"]
    W_tot, bang_W = {}, []
    for cach in CACH:
        luoi = LUOI_W if cach != "OR-Tools cuon" else [0.0, 0.2, 1.0]
        tot = None
        for W in luoi:
            j = float(np.mean([mot_ngay(c, cach, W)["jaccard"] for c in mau_B]))
            bang_W.append(dict(cach=cach, W=W, jaccard_B=round(j, 4)))
            if tot is None or j > tot[1]:
                tot = (W, j)
        W_tot[cach] = tot[0]
        print(f"  {cach}: W = {tot[0]} (Jaccard B {tot[1]:.4f}) ({time.time() - t0:.0f}s)", flush=True)
    rows = []
    for cach in CACH:
        for i, c in enumerate(ngay_C):
            rows.append(dict(cach=cach, i=i, nguon=c["nguon"], **mot_ngay(c, cach, W_tot[cach])))
        print(f"  C: {cach} xong ({time.time() - t0:.0f}s)", flush=True)
    R = pd.concat([pd.DataFrame(rows), pd.read_csv(D.OUT + ".csv", encoding="utf-8-sig")[["cach", "i", "nguon", "jaccard", "do_phu", "km"]]])
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    goc = R[R.cach == "pho bien"].set_index("i")
    tinh = R[R.cach == "LightGBM"].set_index("i")
    tk_rows = []
    for cach, g in R.groupby("cach", sort=False):
        g = g.set_index("i")
        r = dict(cach=cach, jaccard=round(g.jaccard.mean(), 3), do_phu=round(g.do_phu.mean(), 3), km=round(g.km.mean(), 1))
        for ten, ref in (("so_pho_bien", goc), ("so_LightGBM_tinh", tinh)):
            dl = (g.jaccard - ref.jaccard).to_numpy()
            bs = [rng.choice(dl, len(dl)).mean() for _ in range(2000)]
            lo, hi = np.percentile(bs, [2.5, 97.5])
            r[f"jaccard_{ten}"] = f"{dl.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")
        tk_rows.append(r)
    B_ = pd.DataFrame(tk_rows).sort_values("jaccard", ascending=False)
    md = ["# Lập lịch với điểm gợi ý ĐỘNG (LightGBM chấm lại sau mỗi điểm đã chọn)", "",
          f"Cùng thí nghiệm với `lap_lich_toan_quoc.md`: {len(ngay_C)} ngày thật tập C (≥ 3 điểm), biết điểm đầu và số điểm. "
          f"W chọn trên {len(mau_B)} ngày tập B. Sau khi chọn tập điểm, OR-Tools sắp lại thứ tự để giảm km.", "",
          f"W chọn: {W_tot}", "", "## Kết quả trên C", "", B_.to_string(index=False), "",
          "## Chọn W trên B", "", pd.DataFrame(bang_W).to_string(index=False), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()

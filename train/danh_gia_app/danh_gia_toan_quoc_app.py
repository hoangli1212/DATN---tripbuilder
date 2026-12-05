import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
DANH GIA CA UNG DUNG TREN 30 VUNG MOI (lich nhieu ngay do lap_lich_vn.lap_tuyen lap) so voi NGAY TOUR THAT - KHONG RO RI.

Giong danh_gia_thuc_te.py (3 vung) nhung tren bo toan quoc (data_vn/toan_quoc, chia nhom A / B / C san co):
  --tap B : moi thu hoc tu A (BoLapLichVN.dat_tap_toan_quoc("A")), so voi ngay tour B, "phai di" tu A -> CHON THAM SO
  --tap C : hoc tu A+B (mo hinh hanh vi van hoc tren A, dung som theo B), so voi ngay tour C -> BAO CAO MOT LAN
Yeu cau: moi vung co >= SO_NGAY_TOI_THIEU ngay tour danh gia (>= 2 diem cua app), 2 va 3 ngay, cac kieu so thich, thang 6.
CHI SO (moi yeu cau):
  giong_tour   TB moi ngay lich: Jaccard lon nhat voi 1 ngay tour that cung vung (tap danh gia)
  phu_phai_di  % trong min(8, 2 x so ngay) diem nhieu ngay tour nhat (tap hoc) co trong lich
  diem_ngay, km_giua_diem (km duong bo giua cac diem lien tiep trong ngay), ngay_it_diem (% ngay <= 1 diem, tru ngay 1)
CAU HINH (ablation): day_du | bo_hanh_vi (w_hv = 0: chi muc noi tieng) | bo_cung_ngay (w_cung = 0) | chi_pho_bien (ca 2)
Ra: results/danh_gia_toan_quoc_app_<tap>[_nhan].csv ; thong_ke_danh_gia.py / bootstrap ghep cap o cuoi file nay.
CHAY (tu thu muc tripbuilder\\ung_dung):  python danh_gia_toan_quoc_app.py --tap B --w 0.3 --w_hv 0.5 --nhan luoi
"""
import argparse
import os
import time

import numpy as np
import pandas as pd

import lap_lich_vn as L

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
GOC = os.path.dirname(HERE)
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
SO_NGAY_TOI_THIEU = 8
SO_THICH = {"trung_tinh": {}, "van_hoa": {"Di tích lịch sử": 2, "Bảo tàng & nghệ thuật": 2, "Đền, chùa & nhà thờ": 2},
            "thien_nhien": {"Thiên nhiên": 2, "Công viên, hồ & cảnh quan": 2}}
CAU_HINH = {"day_du": {}, "bo_hanh_vi": {"w_hv": 0.0}, "bo_cung_ngay": {"w_cung": 0.0},
            "chi_pho_bien": {"w_hv": 0.0, "w_cung": 0.0},
            # MO HINH BAO GOM (huong a, train/huong1_hanh_vi/mo_hinh_bao_gom.py): thay diem mo hinh hanh vi
            "bao_gom_05": {"w_hv": 0.5, "w_cung": 0.3, "bao_gom": True},
            "bao_gom_10": {"w_hv": 1.0, "w_cung": 0.0, "bao_gom": True},
            # CHAM DIEM DONG (lap lich tuan tu): vong / lam lay tu --vong --lam (luoi chon tren B)
            "dong": {"vong": None, "lam": None}}


def du_lieu_tour(b, tap_dg):
    """ngay tour (tap danh gia) theo chi so app, va 'phai di' tu tap hoc. Chi 30 vung moi."""
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig").merge(ht, on="trail_id")
    lg = lg[lg.nguon == "tour"]
    ma_vung = dict(zip(*pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")[["ten_vung", "ma_vung"]].T.values))
    chi_so = {}
    for k in range(b.n_ra_soat, len(b.dd)):
        chi_so.setdefault(int(b.dd[k]["ma_dd"]), k)
    lg = lg.assign(k=lg.ma_dd.map(chi_so), v=lg.vung.map(ma_vung)).dropna(subset=["k", "v"])
    lg = lg[lg.apply(lambda r: b.dd[int(r.k)]["vung"] == r.v, axis=1)]
    hoc = "A" if tap_dg == "B" else "AB"
    ngay, phai_di = {}, {}
    for v, g in lg[lg.tap == tap_dg].groupby("v"):
        ds = [set(x.k.astype(int)) for _, x in g.groupby("trail_id")]
        ngay[v] = [s for s in ds if len(s) >= 2]
    for v, g in lg[lg.tap.isin(list(hoc))].groupby("v"):
        phai_di[v] = [int(k) for k in g.groupby("k").trail_id.nunique().sort_values(ascending=False).index[:8]]
    vung = sorted(v for v, d in ngay.items() if len(d) >= SO_NGAY_TOI_THIEU and v in phai_di)
    return ngay, phai_di, vung


def toi_uu_duong(km):
    """km duong ngan nhat di qua MOI diem (diem dau / cuoi tu do) - vet can khi <= 8 diem."""
    import itertools
    n = len(km)
    if n > 8:
        return None
    return min(sum(km[a][b] for a, b in zip(p, p[1:])) for p in itertools.permutations(range(n)))


def main(tap="B", w=None, w_hv=None, nhan="", cau_hinh=("day_du",), so_thich=tuple(SO_THICH), ngays=(2, 3),
         vong=1, lam=0.5, chien_luoc="goc", w_km=None, it_di_chuyen=False, solver_ms=None):
    b = L.BoLapLichVN()
    b.chien_luoc_ngay = chien_luoc                     # toi uu di chuyen nhieu ngay (lap_lich_vn.lap)
    if w_km is not None:
        b.w_km = w_km
    b.dat_tap_toan_quoc("A" if tap == "B" else "AB")
    ngay, phai_di, vung = du_lieu_tour(b, tap)
    print(f"tap {tap}: {len(vung)} vung du ngay tour ({SO_NGAY_TOI_THIEU}+):",
          {v: len(ngay[v]) for v in vung}, flush=True)
    goc_w, goc_hv = (w if w is not None else b.w_cung), (w_hv if w_hv is not None else b.w_hv)
    rows = []
    for ch in cau_hinh:
        b.w_cung, b.w_hv = CAU_HINH[ch].get("w_cung", goc_w), CAU_HINH[ch].get("w_hv", goc_hv)
        b.so_vong_dong, b.lam_dong = (vong, lam) if "vong" in CAU_HINH[ch] else (0, L.LAM_DONG)
        b.dat_bao_gom(os.path.join(GOC, "models", f"bao_gom_{'A' if tap == 'B' else 'AB'}.json")
                      if CAU_HINH[ch].get("bao_gom") else None)
        for v in vung:
            for so_ngay in ngays:
                for ten_st in so_thich:
                    yc = L.YeuCauVN(vung=v, so_ngay=so_ngay, so_dem=so_ngay - 1, so_nguoi=2, ngan_sach=5e6 * so_ngay,
                                    thang=6, so_thich={n: SO_THICH[ten_st].get(n, 1) for n in L.NHOM}, toi_da_diem=4,
                                    it_di_chuyen=it_di_chuyen, solver_ms=solver_ms or L.SOLVER_MS)
                    t0 = time.time()
                    kq = L.lap_tuyen(b, yc, [v])
                    if kq.get("loi"):
                        continue
                    cac = [[x for x in n["lich"] if x.get("loai_nut") == "dia_danh"] for n in kq["ngay"]]
                    ma = {x["ma"] for ng in cac for x in ng}
                    jac = [max(len({x["ma"] for x in ng} & r) / len({x["ma"] for x in ng} | r) for r in ngay[v])
                           for ng in cac if ng]
                    can = phai_di[v][:min(8, 2 * so_ngay)]
                    km_gd = []
                    for ng in cac:
                        if len(ng) >= 2:
                            km_gd.append(sum(float(np.ravel(L.km_duong(a["lat"], a["lon"], np.array([c["lat"]]),
                                                                       np.array([c["lon"]])))[0]) for a, c in zip(ng, ng[1:])))
                    so_d = [len(ng) for ng in cac]
                    # NGUOC DUONG (them 11/2026): tong km ca ngay (ca chang tu / ve khach san, quan an); ty le duong di giua
                    # cac diem / duong ngan nhat qua cung cac diem (>= 1; 1 = khong zic zac); ty le diem gan TAM cua ngay
                    # khac hon tam ngay cua minh (diem le cum)
                    km_tong = [sum(float(x.get("km") or 0) for x in n["lich"]) for n in kq["ngay"]]
                    zic = []
                    for ng in cac:
                        if len(ng) >= 3:
                            M = [[float(np.ravel(L.km_duong(a["lat"], a["lon"], np.array([c["lat"]]),
                                                            np.array([c["lon"]])))[0]) for c in ng] for a in ng]
                            tot = toi_uu_duong(M)
                            that = sum(M[i][i + 1] for i in range(len(ng) - 1))
                            if tot:
                                zic.append(that / tot)
                    tam = [np.mean([[x["lat"], x["lon"]] for x in ng], 0) for ng in cac if ng]
                    sai = [int(np.argmin([np.hypot(x["lat"] - t[0], (x["lon"] - t[1]) * 0.96) for t in tam]) != i)
                           for i, ng in enumerate([g for g in cac if g]) for x in ng] if len(tam) > 1 else []
                    rows.append(dict(cau_hinh=ch, tap=tap, w_cung=b.w_cung, w_hv=b.w_hv, vong=b.so_vong_dong,
                                     lam=b.lam_dong, vung=v, so_ngay=so_ngay,
                                     so_thich=ten_st, giong_tour=float(np.mean(jac)) if jac else 0.0,
                                     phu_phai_di=float(np.mean([k in ma for k in can])),
                                     diem_ngay=sum(so_d) / so_ngay, km_giua_diem=float(np.mean(km_gd)) if km_gd else 0.0,
                                     ngay_it_diem=float(np.mean([x <= 1 for x in so_d[1:]])) if len(so_d) > 1 else 0.0,
                                     ty_le_chi=kq["tong"] / yc.ngan_sach, giay=time.time() - t0,
                                     km_tong=float(np.mean(km_tong)) if km_tong else 0.0,
                                     zic=float(np.mean(zic)) if zic else 1.0,
                                     sai_ngay=float(np.mean(sai)) if sai else 0.0,
                                     chien_luoc=kq.get("chien_luoc_ngay") or "goc",
                                     thuong_tong=float(sum(n.get("thuong", 0.0) for n in kq["ngay"])),
                                     chu_ky="|".join(",".join(str(x["ma"]) for x in ng) for ng in cac)))
        print(ch, "xong", flush=True)
    df = pd.DataFrame(rows)
    f = os.path.join(GOC, "results", f"danh_gia_toan_quoc_app_{tap}{'_' + nhan if nhan else ''}.csv")
    df.to_csv(f, index=False, encoding="utf-8-sig")
    cs = ["giong_tour", "phu_phai_di", "diem_ngay", "km_giua_diem", "km_tong", "zic", "sai_ngay", "ngay_it_diem", "ty_le_chi"]
    print(df.groupby("cau_hinh")[cs].mean().round(4).to_string())
    if len(cau_hinh) > 1 and "day_du" in cau_hinh:          # bootstrap ghep cap so voi day_du
        khoa = ["vung", "so_ngay", "so_thich"]
        goc = df[df.cau_hinh == "day_du"].set_index(khoa)
        rng = np.random.default_rng(0)
        for ch in cau_hinh:
            if ch == "day_du":
                continue
            x = df[df.cau_hinh == ch].set_index(khoa).join(goc, rsuffix="_goc", how="inner")
            for c in ("giong_tour", "phu_phai_di"):
                d = (x[c] - x[c + "_goc"]).to_numpy()
                bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
                lo, hi = np.percentile(bs, [2.5, 97.5])
                print(f"  {ch} - day_du | {c}: {d.mean():+.4f} [{lo:+.4f}; {hi:+.4f}]{' *' if lo > 0 or hi < 0 else ''}"
                      f" (n = {len(d)})")
    print("ghi", f)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", default="B", choices=["B", "C"])
    ap.add_argument("--w", type=float, default=None)
    ap.add_argument("--w_hv", type=float, default=None)
    ap.add_argument("--nhan", default="")
    ap.add_argument("--cau_hinh", nargs="+", default=["day_du"])
    ap.add_argument("--so_thich", nargs="+", default=list(SO_THICH))
    ap.add_argument("--vong", type=int, default=1, help="so vong cham diem dong (cau hinh 'dong')")
    ap.add_argument("--lam", type=float, default=0.5, help="trong so diem dong khi tron voi diem tinh (cau hinh 'dong')")
    ap.add_argument("--chien_luoc", default="goc", choices=["goc", "cum", "cum_mem", "chia_lai"], help="toi uu di chuyen nhieu ngay")
    ap.add_argument("--w_km", type=float, default=None, help="phat km moi chang (mac dinh W_KM)")
    ap.add_argument("--solver_ms", type=int, default=None, help="gioi han thoi gian bo giai / ngay (mac dinh SOLVER_MS)")
    ap.add_argument("--it_di_chuyen", action="store_true", help="tuy chon nguoi dung 'di thong tha, it di chuyen'")
    a = ap.parse_args()
    main(a.tap, a.w, a.w_hv, a.nhan, tuple(a.cau_hinh), tuple(a.so_thich), vong=a.vong, lam=a.lam,
         chien_luoc=a.chien_luoc, w_km=a.w_km, it_di_chuyen=a.it_di_chuyen,
         solver_ms=a.solver_ms)

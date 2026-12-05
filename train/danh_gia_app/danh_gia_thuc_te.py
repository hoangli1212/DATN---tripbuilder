import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
DANH GIA DO "SAT THUC TE" CUA LICH TRINH UNG DUNG - so voi 614 ngay LICH TRINH TOUR THAT (11 cong ty) cung vung.

Chay bo lap lich voi nhieu yeu cau dien hinh (Da Nang - Hoi An 2/3/4 ngay, Hue 1/2/3 ngay, tuyen 2 vung 4/5 ngay;
3 kieu so thich) va do:
  diem_ngay      so diem tham quan / ngay                         (tour that: 3,36)
  phu_phai_di    % diem "phai di" (top 8 diem cha theo % ngay tour cua vung) co trong lich, tren so co the xep
                 (min(8, 2 x so ngay o vung))
  ty_le_phu      % diem chua tung co nguoi / doan nao ghe (YFCC + tour) - diem "lap cho"
  trung_cha_con  so cap (diem cha, diem con nam trong no) cung xuat hien
  dung_buoi_toi  % diem buoi toi (>= 60% cau tour nhac la buoi toi) duoc xep bat dau tu 17:00
  giong_tour     trung binh moi ngay: Jaccard lon nhat voi 1 ngay tour that cung vung (diem con gop vao diem cha)
  km_giua_diem   km / ngay giua cac diem tham quan lien tiep (duong chim bay x 1,3) - so duoc voi tour that
  km_ngay        km / ngay ca chang tu / ve khach san (chi lich app)
  nang_trua      % luot tham quan diem ngoai troi lon (My Son, cac lang Hue) cham khung 11:00-14:00 (thang 6)
So sanh: che do CU (truoc 22/10/2026) va che do THUC TE (dieu_chinh_dia_diem.csv + thuong theo muc noi tieng va
thoi luong, gop diem con). Ket qua: results/danh_gia_thuc_te.csv
QUY TRINH KHONG RO RI (chia tour A / B / C trong models/cung_ngay.npz, train/huong1_hanh_vi/hoc_cung_ngay.py):
  --tap B : moi thu hoc tu A (+YFCC), so voi ngay tour B, "phai di" tinh tu A    -> CHON THAM SO
  --tap C : moi thu hoc tu A+B (+YFCC), so voi ngay tour C, "phai di" tu A+B     -> BAO CAO 1 LAN (sau khi chot tham so)
  --nhan  : ten cau hinh (ablation), luu vao cot 'cau_hinh'; --thang 6,10: cac thang thu (48 yeu cau).

CHAY (tu thu muc tripbuilder\\ung_dung):  ..\\..\\massive_steps\\.venv\\Scripts\\python.exe danh_gia_thuc_te.py
"""
import argparse
import os
import time
import re

import numpy as np
import pandas as pd

from lap_lich_vn import BoLapLichVN, YeuCauVN, lap_tuyen, NHOM, TRANH_NANG_TRUA, DUONG_VONG, _phut
from thu_vien_km import km_chuoi

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")   # du lieu app (file nay da chuyen khoi ung_dung)
MS = 0
GOC = os.path.dirname(HERE)
B = os.path.join(GOC, "du_lieu_train", "ba_vung")
YEU_CAU = [(["da_nang_hoi_an"], 2), (["da_nang_hoi_an"], 3), (["da_nang_hoi_an"], 4), (["hue"], 1), (["hue"], 2),
           (["hue"], 3), (["da_nang_hoi_an", "hue"], 4), (["da_nang_hoi_an", "hue"], 5)]
SO_THICH = {"trung tinh": {}, "van hoa": {"Di tích lịch sử": 2, "Bảo tàng & nghệ thuật": 2, "Đền, chùa & nhà thờ": 2},
            "bien - thien nhien": {"Thiên nhiên": 2, "Công viên, hồ & cảnh quan": 2}}


def buoi_toi():
    """diem ma >= 60% cau tour nhac toi la buoi toi (>= 4 cau) - hoc tu cau lich trinh tour."""
    q = pd.read_json(os.path.join(B, "ba_vung-cau-hoi.jsonl"), lines=True)
    x = q.cau_goc.str.lower()
    toi = x.str.contains(r"\btối\b|buổi tối|về đêm|lung linh|phun lửa|thả đèn|đèn lồng|hoa đăng")
    co_buoi = toi | x.str.contains(r"\bsáng\b|\bchiều\b|buổi sáng|buổi chiều|bình minh|hoàng hôn")
    # ty le buoi toi TRONG CAC CAU CO GHI BUOI (sang / chieu / toi), >= 4 cau
    c = pd.DataFrame(dict(clus=q.clus, toi=toi))[co_buoi].groupby("clus").toi.agg(["mean", "size"])
    return set(c[(c["size"] >= 4) & (c["mean"] >= 0.6)].index)


def main(tap="all", w=None, che_dos=("cu", "thuc_te"), ra=None, w_hv=None, w_km=None, he_kt=None, w_vuot=None,
         nguong=None, nhan="", thangs=(6,)):
    b = BoLapLichVN()
    if nguong is not None:
        b.nguong_gia_tri = nguong
    if w_vuot is not None:
        b.w_vuot_km = w_vuot
    if w_km is not None:
        b.w_km = w_km
    if he_kt is not None:
        b.he_khong_tour = he_kt
    if w_hv is not None:
        b.w_hv = w_hv
    if w is not None:
        b.w_cung = w
    b.dat_cung_ngay({"B": "A", "C": "AB"}.get(tap, "all"))
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(B, "ba_vung-luot-ghe.csv"), encoding="utf-8-sig")
    ht = pd.read_csv(os.path.join(B, "ba_vung-hanh-trinh.csv"), encoding="utf-8-sig")
    t = lg.merge(ht, on="trail_id")
    t = t[t.nguon == "tour"]
    if tap in ("B", "C"):                           # danh gia tren tour B (hoac C), "phai di" tu phan dung de hoc
        z = np.load(os.environ.get("CUNG_NGAY_NPZ", os.path.join(GOC, "models", "cung_ngay.npz")))
        tb, tc = set(z["tour_B"].tolist()), set(z["tour_C"].tolist())
        danh_gia_tren, bo_hoc = (tb, tb | tc) if tap == "B" else (tc, tc)
        t_A, t = t[~t.trail_id.isin(bo_hoc)], t[t.trail_id.isin(danh_gia_tren)]
    else:
        t_A = t
    cha = b.cha                                                         # k -> chi so diem cha (dieu_chinh_dia_diem.csv)
    gop = lambda k: cha.get(k, k)
    t = t.assign(goc=t.clus.map(gop))
    ngay_tour = {v: [set(g.goc) for _, g in t[t.vung == v].groupby("trail_id")] for v in ("da_nang_hoi_an", "hue")}
    toa = dict(zip(dd.clus, zip(dd.latitude, dd.longitude)))
    km_tour = {v: float(np.mean([km_chuoi([toa[c] for c in g.sort_values("t_dau").clus], DUONG_VONG)
                                 for _, g in t[t.vung == v].groupby("trail_id")])) for v in ("da_nang_hoi_an", "hue")}
    print("km giua diem / ngay tour that:", {v: round(x, 1) for v, x in km_tour.items()})
    phai_di = {}
    t_A = t_A.assign(goc=t_A.clus.map(gop))
    for v in ngay_tour:
        f = t_A[t_A.vung == v].groupby("goc").trail_id.nunique().sort_values(ascending=False)
        phai_di[v] = list(f.index[:8])
        print(f"phai di {v}: " + ", ".join(dd.ten[k] for k in phai_di[v]))
    TOI = buoi_toi()
    print("diem buoi toi (hoc tu tour):", ", ".join(dd.ten[k] for k in sorted(TOI)))
    so_nguoi = b.hv.so_nguoi
    rows = []
    for che_do in che_dos:
        b.dat_che_do(che_do == "thuc_te")
        for (tuyen, so_ngay), (ten_st, st), thang in [(y, s_, t_) for y in YEU_CAU for s_ in SO_THICH.items()
                                                       for t_ in thangs]:
                so_thich = {n: st.get(n, 1) for n in NHOM}
                yc = YeuCauVN(vung=tuyen[0], so_ngay=so_ngay, so_dem=so_ngay - 1, so_nguoi=2,
                              ngan_sach=4e6 * so_ngay, thang=thang, so_thich=so_thich,
                              toi_da_diem=6 if che_do == "cu" else 4, **({"solver_ms": MS} if MS else {}))
                t0_ = time.time()
                kq = lap_tuyen(b, yc, tuyen)
                giay_ = time.time() - t0_
                if kq.get("loi"):
                    continue
                cac_ngay = [[x for x in n["lich"] if x.get("loai_nut") == "dia_danh"] for n in kq["ngay"]]
                tat = [x for ng in cac_ngay for x in ng]
                ma = {x["ma"] for x in tat}
                vung_ngay = [n.get("vung", tuyen[0]) for n in kq["ngay"]]
                pd_ = []
                for v in set(vung_ngay):
                    can = phai_di[v][:min(8, 2 * vung_ngay.count(v))]
                    pd_.append(np.mean([k in ma or any(cha.get(m) == k for m in ma) for k in can]))
                toi = [x for x in tat if x["ma"] in TOI]
                nang = [x for x in tat if x["ten"] in TRANH_NANG_TRUA]
                km_gd = [km_chuoi([(x["lat"], x["lon"]) for x in ng], DUONG_VONG) for ng in cac_ngay if ng]
                km_ng = [sum(x.get("km", 0.0) or 0.0 for x in n["lich"]) for n in kq["ngay"]]
                jac = []
                for ng, v in zip(cac_ngay, vung_ngay):
                    s = {gop(x["ma"]) for x in ng}
                    if s:
                        jac.append(max(len(s & r) / len(s | r) for r in ngay_tour[v]))
                so_d = [len(ng) for ng in cac_ngay]
                rows.append(dict(cau_hinh=nhan or che_do, tap=tap, thang=thang, giay=giay_,
                                 tong_thuong=sum(n.get("thuong", 0.0) for n in kq["ngay"]),
                                 ngay_it_diem=np.mean([x <= 1 for x in so_d[1:]]) if len(so_d) > 1 else 0.0,
                                 ty_le_chi=kq["tong"] / yc.ngan_sach,
                                 che_do=che_do, tuyen="+".join(tuyen), so_ngay=so_ngay, so_thich=ten_st,
                                 diem_ngay=len(tat) / so_ngay, phu_phai_di=float(np.mean(pd_)),
                                 ty_le_phu=np.mean([so_nguoi[x["ma"]] == 0 for x in tat]) if tat else 0,
                                 trung_cha_con=sum(1 for x in tat if cha.get(x["ma"]) in ma),
                                 dung_buoi_toi=np.mean([int(x["gio"][:2]) >= 17 for x in toi]) if toi else np.nan,
                                 giong_tour=float(np.mean(jac)) if jac else 0.0,
                                 km_giua_diem=float(np.mean(km_gd)) if km_gd else 0.0, km_ngay=float(np.mean(km_ng)),
                                 nang_trua=np.mean([_phut(x["gio"]) < 14 * 60 and _phut(x["roi"]) > 11 * 60
                                                    for x in nang]) if nang else np.nan))
    df = pd.DataFrame(rows)
    df.to_csv(ra or os.path.join(GOC, "results", "danh_gia_thuc_te.csv"), index=False, encoding="utf-8-sig")
    cs = ["diem_ngay", "phu_phai_di", "ty_le_phu", "trung_cha_con", "dung_buoi_toi", "giong_tour", "km_giua_diem",
          "km_ngay", "nang_trua"]
    print(f"\n{len(df) // 2} yeu cau x 2 che do | tour that: 3,36 diem / ngay")
    print(df.groupby("che_do")[cs].mean().round(3).T.to_string())
    print("\ntheo tuyen (giong_tour / phu_phai_di):")
    print(df.pivot_table(index="tuyen", columns="che_do", values=["giong_tour", "phu_phai_di", "km_ngay"]).round(3).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", default="all", choices=["all", "B", "C"])
    ap.add_argument("--nhan", default="")
    ap.add_argument("--thang", default="6")
    ap.add_argument("--dat", default="", help="doi hang so cua lap_lich_vn, vd 'MU_THOI_LUONG=0.25,HE_SO_KHAC_KHU=0.4'")
    ap.add_argument("--w", type=float, default=None)
    ap.add_argument("--che_do", nargs="+", default=["cu", "thuc_te"])
    ap.add_argument("--ra", default=None)
    ap.add_argument("--ms", type=int, default=0, help="thoi gian bo giai moi lan (ms); 0 = mac dinh")
    ap.add_argument("--w_hv", type=float, default=None)
    ap.add_argument("--w_km", type=float, default=None)
    ap.add_argument("--he_kt", type=float, default=None)
    ap.add_argument("--w_vuot", type=float, default=None)
    ap.add_argument("--nguong", type=float, default=None)
    a = ap.parse_args()
    import lap_lich_vn as _L
    MS = a.ms
    for cap in [x for x in a.dat.split(",") if x]:          # PHAN TICH DO NHAY: doi hang so luc chay
        k_, v_ = cap.split("=")
        assert hasattr(_L, k_), k_
        g_ = getattr(_L, k_)
        setattr(_L, k_, v_ if isinstance(g_, str) else eval(v_) if isinstance(g_, (tuple, dict)) else type(g_)(float(v_)))
    main(a.tap, a.w, tuple(a.che_do), a.ra, a.w_hv, a.w_km, a.he_kt, a.w_vuot, a.nguong, a.nhan,
         tuple(int(x) for x in a.thang.split(",")))

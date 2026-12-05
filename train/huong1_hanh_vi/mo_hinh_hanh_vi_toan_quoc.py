# -*- coding: utf-8 -*-
"""
HUONG 1 TRONG UNG DUNG - BAN TOAN QUOC: cham diem dia diem ung vien bang mo hinh goi y toan quoc
(models/lgbm_hanh_vi_toan_quoc_app.txt, LightGBM LambdaMART 22 dac trung, train_hanh_vi_toan_quoc.py buoc 7) voi CUNG
giao dien MoHinhHanhVi (mo_hinh_hanh_vi.py) -> bo lap lich ung_dung/lap_lich_vn.py dung thay the khong doi gi khac.

Chi so dia diem cua app (dong cua ung_dung/dia_diem_ba_vung.csv) -> ma_dd toan quoc qua ung_dung/anh_xa_toan_quoc.csv
(xu_ly/noi_toan_quoc.py). Bang thong ke hanh vi + ma tran dac trung tinh MOT LAN tren TOAN BO hanh trinh (giong
luc train ban app, buoc 7) va luu models/hanh_vi_toan_quoc_app_thong_ke.npz; dac trung tinh bang CHINH
train_hanh_vi_toan_quoc.dac_trung() -> giong het luc train / danh gia.

Diem app KHONG noi duoc (6 / 156: bao tang trong pho co Hoi An da gop vao pho co trong bo toan quoc, ...) -> khong co
diem mo hinh (bo lap lich dien trung vi, nhu truoc); so nguoi ghe lay tu ban 3 vung.
Ung vien co cung ma voi mot diem DA GHE (diem con cua diem da ghe) -> diem thap nhat (mo hinh khong xep diem da ghe).

TAO BANG THONG KE (tu thu muc tripbuilder):  python train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py
"""
import json
import os
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402

MODEL_APP = T.MODEL.replace(".txt", "_app.txt")
# MO HINH LAI (LightGBM 22 dac trung + 3 dac trung SASRec; results/so_sanh_tuan_tu.md: NDCG@10 C 0,657 so voi 0,651*):
# CHI dung cho goi y DIEM KE TIEP / nut "Doi" (lap_lich_vn.goi_y_thay_the) - bo lap lich van dung MODEL_APP vi chua danh
# gia mo hinh lai o muc ca lich. Tao bang: sasrec_diem_tiep.py --app roi so_sanh_tuan_tu.py --app.
MODEL_LAI = os.path.join(HERE, "models", "lgbm_hanh_vi_toan_quoc_lai_app.txt")
SASREC_APP = os.path.join(HERE, "models", "sasrec_app.npz")
THONG_KE_APP = os.path.join(HERE, "models", "hanh_vi_toan_quoc_app_thong_ke.npz")
ANH_XA = os.path.join(HERE, "ung_dung", "anh_xa_toan_quoc.csv")
TK = ("pho_bien", "P", "T", "Pc", "gio_p", "mua_p", "o_lai",
      "C", "NTp", "nh", "dem", "pb_tour", "pb_anh")        # dong 2: thong ke cho 11 dac trung bo sung (25/11/2026)
MA_TRAN = ("KC", "NHOM", "COS", "THE", "THOI_GIAN", "XN", "AN", "TQ", "WIKI")


def thong_tin_ban_app():
    """thong tin mo hinh app dang dung (cho trang quan tri): phien ban, du lieu, so cay, danh gia ngoai tuyen, ban truoc;
    + mo hinh lai cua nut "Doi". Thieu tep -> {}."""
    try:
        cfg = json.load(open(MODEL_APP.replace("_app.txt", "_cau_hinh.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    ts = cfg.get("tham_so") or {}
    out = dict(phien_ban=str(cfg.get("ngay") or ""), so_cay=ts.get("n_estimators"), so_dac_trung=len(cfg.get("dac_trung") or []),
               so_lan_du_doan_train=cfg.get("so_lan_du_doan_train"), so_hanh_trinh_train=cfg.get("so_hanh_trinh_train"),
               so_hanh_trinh_tu_tuc=cfg.get("so_hanh_trinh_tu_tuc"), du_lieu_them=cfg.get("du_lieu_them") or "",
               trong_so_tu_tuc=cfg.get("trong_so_tu_tuc"), danh_gia_C=cfg.get("danh_gia_C") or {},
               truoc_do=cfg.get("truoc_do") or {})
    try:
        cl = json.load(open(MODEL_LAI.replace(".txt", "_cau_hinh.json"), encoding="utf-8"))
        out["lai"] = dict(phien_ban=str(cl.get("ngay") or ""), so_cay=(cl.get("tham_so") or {}).get("n_estimators"),
                          danh_gia_C=cl.get("danh_gia_C") or {})
    except (OSError, ValueError):
        pass
    return out


def file_thong_ke(tap=None):
    return THONG_KE_APP if not tap else THONG_KE_APP.replace("_app_thong_ke", f"_tap_{tap}_thong_ke")


def tao_thong_ke(tap=None):
    """thong ke tren TOAN BO hanh trinh >= 2 diem (nhu buoc 7 cua train_hanh_vi_toan_quoc) + ma tran dac trung.
    tap='A': CHI hanh trinh tap A -> dung voi mo hinh hoc tren A (models/lgbm_hanh_vi_toan_quoc.txt, buoc 5) de danh
    gia ca ung dung tren tour B / C KHONG RO RI (train/danh_gia_app/danh_gia_toan_quoc_app.py).
    Ban app dung CUNG du lieu voi mo hinh app: cau hinh ghi "du_lieu_them" (tu 01/12/2026: "them_commons" - anh Commons
    2004-2014, train/huong1_hanh_vi/ban_app_tu_tuc.py) -> thong ke tinh ca cac hanh trinh do."""
    them = False
    if not tap:
        cfg = json.load(open(MODEL_APP.replace("_app.txt", "_cau_hinh.json"), encoding="utf-8"))
        them = cfg.get("du_lieu_them") or False
    dd, lg = T.nap(them=them)
    ds = [c for c in T.hanh_trinh(lg) if len(c["diem"]) >= 2 and (not tap or c["tap"] in tap)]
    n = len(dd)
    tk = T.ThongKe(ds, n)
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    S = dict(KC=KC.astype(np.float32), NHOM=dd.nhom.to_numpy().astype(str), COS=T.noi_dung(dd).astype(np.float32),
             THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(), THOI_GIAN=dd.time.to_numpy() / 3600,
             XN=dd.so_nguon_xac_nhan.to_numpy(float), AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()),
             TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()), WIKI=(dd.co_wiki_vi == True).to_numpy(float))
    nguoi = [set() for _ in range(n)]
    for c in ds:
        for x in c["diem"]:
            nguoi[x].add(c["nguoi"])
    t2 = np.array([(a, b, c, k) for (a, b), m in tk.T2.items() for c, k in m.items()], dtype=np.int32).reshape(-1, 4)
    np.savez_compressed(file_thong_ke(tap), **{k: getattr(tk, k) for k in TK}, **S,
                        so_nguoi=np.array([len(s) for s in nguoi], float), ten=dd.ten.to_numpy().astype(str),
                        so_hanh_trinh=len(ds), so_chuyen=tk.so_chuyen, t2=t2)
    print(f"luu {file_thong_ke(tap)}: {n} dia diem, {len(ds)} hanh trinh")


class MoHinhHanhViToanQuoc:
    toan_quoc = True

    @staticmethod
    def co_san():
        return all(os.path.exists(f) for f in (MODEL_APP, THONG_KE_APP, ANH_XA))

    def __init__(self, ten_app, so_nguoi_du_phong=None, ma=None, tap=None):
        """ten_app: ten dia diem theo thu tu chi so app (kiem tra anh xa dung file); so_nguoi_du_phong: so nguoi ghe
        cua ban 3 vung cho diem khong noi duoc; ma: ma_dd theo chi so app (app toan quoc,
        ung_dung/dia_diem_app_toan_quoc.csv) - None -> doc anh_xa_toan_quoc.csv (ban 3 vung)."""
        import lightgbm as lgb
        z = np.load(file_thong_ke(tap))                    # tap='A': thong ke + mo hinh chi hoc tren A (danh gia)
        assert all(k in z.files for k in TK + ("t2", "so_chuyen")), \
            "bang thong ke cu - chay lai train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py"
        T2 = {}
        for a, b, c, k in z["t2"]:
            T2.setdefault((int(a), int(b)), {})[int(c)] = int(k)
        self.tk = SimpleNamespace(**{k: z[k] for k in TK}, T2=T2, so_chuyen=int(z["so_chuyen"]))
        self.S = {k: z[k] for k in MA_TRAN}
        if ma is None:
            ax = pd.read_csv(ANH_XA, encoding="utf-8-sig").sort_values("chi_so_app")
            assert ax.ten.tolist() == list(ten_app), "anh_xa_toan_quoc.csv cu - chay lai xu_ly/noi_toan_quoc.py"
            ma = ax.ma_dd.to_numpy(int)
        self.ma = np.asarray(ma, int)                       # chi so app -> ma_dd (-1 = khong noi duoc)
        assert len(self.ma) == len(ten_app)
        self.n = len(self.ma)
        self.z = {"ten": np.array(ten_app, dtype=object)}
        sn = z["so_nguoi"]
        du = np.zeros(self.n) if so_nguoi_du_phong is None else np.asarray(so_nguoi_du_phong, float)
        self.so_nguoi = np.where(self.ma >= 0, sn[np.maximum(self.ma, 0)], du)
        self.pho_bien = self.so_nguoi
        self.model = lgb.Booster(model_file=T.MODEL if tap else MODEL_APP)
        cfg = json.load(open(MODEL_APP.replace("_app.txt", "_cau_hinh.json"), encoding="utf-8"))
        assert cfg["dac_trung"] == T.DT, "mo hinh va ham dac trung khac phien ban"
        # PHIEN BAN mo hinh app (ngay train, vd "2026-12-01") - ghi kem nhat ky hanh vi de quan tri so sanh phan ung cua
        # nguoi dung that giua cac phien ban (phan_tich_hanh_vi.theo_mo_hinh)
        self.phien_ban = ("tap_" + "".join(tap)) if tap else str(cfg.get("ngay") or "")
        self.lai = None                                     # mo hinh lai: chi ban app (tap=None), khi co du 2 tep
        if not tap and os.path.exists(MODEL_LAI) and os.path.exists(SASREC_APP):
            sys.path.insert(0, os.path.join(HERE, "ung_dung"))
            from sasrec_numpy import SASRecNumpy
            cfg_l = json.load(open(MODEL_LAI.replace(".txt", "_cau_hinh.json"), encoding="utf-8"))
            ten_lai = [d for d in cfg_l["dac_trung"] if not d.startswith("tt_")]   # cot LightGBM cua mo hinh lai
            assert all(d in T.DT for d in ten_lai), "mo hinh lai va ham dac trung khac phien ban"
            self.cot_lai = [T.DT.index(d) for d in ten_lai]
            self.lai = (lgb.Booster(model_file=MODEL_LAI), SASRecNumpy(SASREC_APP))

    def diem_lai(self, ung, da_ghe, gio, mua=None, truoc=()):
        """nhu diem() nhung bang MO HINH LAI (them 3 dac trung SASRec theo chuoi lich su + hanh trinh) - dung cho nut
        "Doi"; khong co mo hinh lai -> diem()."""
        if self.lai is None:
            return self.diem(ung, da_ghe, gio, mua, truoc)
        return self.diem(ung, da_ghe, gio, mua, truoc, _lai=True)

    def diem(self, ung, da_ghe, gio, mua=None, truoc=(), _lai=False):
        """nhu MoHinhHanhVi.diem: {chi so app: diem} cho ung vien chua ghe co ma toan quoc."""
        da = set(da_ghe)
        tien = list(dict.fromkeys(int(self.ma[k]) for k in da_ghe if self.ma[k] >= 0))
        ung = [k for k in ung if k not in da and self.ma[k] >= 0]
        if not tien or not ung:
            return {}
        tr = [int(self.ma[k]) for k in truoc if self.ma[k] >= 0]
        ma_u = self.ma[ung]
        moi = ~np.isin(ma_u, tien)                            # ung vien cung ma voi diem da ghe -> diem thap nhat
        out = {}
        if moi.any():
            F = T.dac_trung(self.tk, ma_u[moi], tien, tr, gio if gio is not None else np.nan, mua, 1, self.S)
            mh = self.model
            if _lai:                                   # nguon = 1 (du khach tu di) khop nguon_that = 1 o dac trung tren
                mh, sr = self.lai
                F = np.c_[F[:, self.cot_lai], sr.dac_trung(ma_u[moi], tien, tr, nguon=1)]
            out = dict(zip(np.asarray(ung)[moi].tolist(), mh.predict(F).tolist()))
        thap = min(out.values()) if out else 0.0
        out.update({k: thap for k, m in zip(ung, moi) if not m})
        return out


if __name__ == "__main__":
    tao_thong_ke(sys.argv[1] if len(sys.argv) > 1 else None)

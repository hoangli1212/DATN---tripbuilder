# -*- coding: utf-8 -*-
"""
HUONG 1 TRONG UNG DUNG: cham diem cac dia diem ung vien theo HANH VI (LightGBM LambdaMART, 156 dia diem 3 vung) khi biet
cac diem DA GHE (theo thu tu), gio va mua. Mo hinh + bang thong ke do train/huong1_hanh_vi/train_hanh_vi_ba_vung.py luu
(train tren TOAN BO du lieu: YFCC + tour + TripAdvisor (+ app neu co)); dac trung tinh bang CHINH ham dac_trung() cua
script train -> giong het luc train / danh gia.
Chi so dia diem = clus cua du_lieu_train/ba_vung/ba_vung-dia-diem.csv = thu tu dong cua ung_dung/dia_diem_ba_vung.csv.
"""
import os
from types import SimpleNamespace

import numpy as np

from train_hanh_vi_ba_vung import MODEL_APP, THONG_KE_APP, dac_trung


class MoHinhHanhVi:
    @staticmethod
    def co_san():
        return os.path.exists(MODEL_APP) and os.path.exists(THONG_KE_APP)

    def __init__(self, tap="all"):
        """tap='A': ban chi hoc tren tap A (train_hanh_vi_tap_A.py) - chi dung de danh gia tren tap B."""
        import lightgbm as lgb
        f_tk, f_md = THONG_KE_APP, MODEL_APP
        if tap != "all":                                   # ban chi hoc tren phan A hoac A+B (danh gia khong ro ri)
            f_md = os.path.join(os.path.dirname(MODEL_APP), f"lgbm_hanh_vi_tap_{tap}.txt")
            f_tk = os.path.join(os.path.dirname(MODEL_APP), f"hanh_vi_tap_{tap}_thong_ke.npz")
        z = np.load(f_tk, allow_pickle=True)
        self.z = {k: z[k] for k in z.files}
        self.co_app = "app_thich" in self.z
        self.tk = SimpleNamespace(**{k: self.z[k] for k in ("pho_bien", "P", "T", "Pc", "gio_p", "mua_p", "o_lai",
                                                            *(("app_thich", "app_bo") if self.co_app else ()))})
        self.ngoai = dict(pb=self.z["ngoai_pb"], Pc=self.z["ngoai_Pc"])
        self.model = lgb.Booster(model_file=f_md)
        self.pho_bien = self.z["pho_bien"]
        self.so_nguoi = self.z["so_nguoi"]                     # so nguoi / doan khac nhau da ghe (YFCC + tour + app)
        self.n = len(self.pho_bien)

    def diem(self, ung, da_ghe, gio, mua=None, truoc=()):
        """diem hanh vi cho cac ung vien `ung` (chi so dia diem); da_ghe = cac diem da ghe theo thu tu (it nhat 1);
        gio = gio hien tai (gio, so thuc); mua = quy 0-3 cua chuyen di (None neu khong biet)."""
        ung = np.asarray([k for k in ung if k not in set(da_ghe)], int)
        if not len(ung) or not len(da_ghe):
            return {}
        F = dac_trung(self.tk, ung, list(da_ghe), list(truoc), gio, mua, True, self.z["THOI_GIAN"], self.z["COS"],
                      self.z["KC"], self.z["NHOM"], self.ngoai, self.co_app)
        return dict(zip(ung.tolist(), self.model.predict(F).tolist()))

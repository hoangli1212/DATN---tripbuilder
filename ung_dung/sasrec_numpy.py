# -*- coding: utf-8 -*-
"""
SUY LUAN SASRec BANG NUMPY (khong can PyTorch) cho ung dung: dac trung tuan tu cua MO HINH LAI (LightGBM 22 dac trung +
3 dac trung SASRec, train/huong1_hanh_vi/so_sanh_tuan_tu.py: NDCG@10 tren C 0,657 so voi 0,651, +0,010 [+0,005; +0,015]).

Trong so xuat tu train/huong1_hanh_vi/sasrec_diem_tiep.py --app -> models/sasrec_app.npz (ban "+ noi dung + khoang
cach": bang nhung diem DA GOP thong tin phu W = E + chieu(PHU), 1 lop Transformer pre-LN, 2 dau chu y, do lech khoang
cach 16 nac log(km) tu diem vua ghe). sasrec_diem_tiep.py kiem tra ham nay khop PyTorch (sai so ~1e-5).

Dac trung cho moi ung vien (giong dac_trung_tt cua so_sanh_tuan_tu.py): [diem tho, xac suat softmax, log hang] - softmax /
hang tinh tren TOAN BO diem cung vung chua ghe trong hanh trinh (nhu luc train), roi moi lay gia tri cua ung vien.
"""
import numpy as np

DO_DAI = 30
NGUON = {"tour": 0, "yfcc": 1, "commons": 2}


def _ln(x, g, b, eps=1e-5):
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / np.sqrt(v + eps) * g + b


class SASRecNumpy:
    def __init__(self, f):
        z = np.load(f)
        self.p = {k: z[k].astype(np.float64) for k in z.files if k not in ("vung_id", "lat", "lon", "moc_nac")}
        self.vung_id = z["vung_id"]
        self.lat, self.lon = np.radians(z["lat"]), np.radians(z["lon"])
        self.moc_nac = z["moc_nac"]
        self.n = len(self.vung_id)
        self.dau = int(z["dau"]) if "dau" in z.files else 2

    def _nac(self, a, ds):
        """nac log(km) tu diem a toi cac diem ds (y het thong_tin_phu cua sasrec_diem_tiep.py)."""
        la, lo = self.lat[a], self.lon[a]
        km = 6371 * 2 * np.arcsin(np.sqrt(np.sin((la - self.lat[ds]) / 2) ** 2 +
                                          np.cos(la) * np.cos(self.lat[ds]) * np.sin((lo - self.lon[ds]) / 2) ** 2))
        return np.digitize(np.log1p(np.nan_to_num(km, nan=1e4)), self.moc_nac)

    def bieu_dien(self, seq, seg, nguon=0):
        """seq: ma_dd (lich su + hanh trinh hien tai, theo thu tu), seg: 1 = lich su, 2 = hanh trinh hien tai -> h (d,)."""
        p, H = self.p, self.dau
        seq, seg = list(seq)[-DO_DAI:], list(seg)[-DO_DAI:]
        L = len(seq)
        x = p["W"][seq] + p["seg"][seg] + p["pos"][np.arange(L - 1, -1, -1)]
        d = x.shape[1]
        # 1 lop TransformerEncoderLayer(norm_first=True, activation=relu), khong dropout (suy luan)
        for i in range(int(p["so_lop"])):
            q_ = f"l{i}_"
            y = _ln(x, p[q_ + "ln1_g"], p[q_ + "ln1_b"])
            qkv = y @ p[q_ + "in_w"].T + p[q_ + "in_b"]
            q, k, v = np.split(qkv, 3, axis=1)
            dh = d // H
            out = np.empty_like(q)
            for h in range(H):
                s = slice(h * dh, (h + 1) * dh)
                a = q[:, s] @ k[:, s].T / np.sqrt(dh)
                a = np.exp(a - a.max(1, keepdims=True))
                out[:, s] = (a / a.sum(1, keepdims=True)) @ v[:, s]
            x = x + out @ p[q_ + "out_w"].T + p[q_ + "out_b"]
            y = _ln(x, p[q_ + "ln2_g"], p[q_ + "ln2_b"])
            x = x + np.maximum(y @ p[q_ + "ff1_w"].T + p[q_ + "ff1_b"], 0) @ p[q_ + "ff2_w"].T + p[q_ + "ff2_b"]
        h = _ln(x[-1], p["ln_g"], p["ln_b"])
        return h + p["nguon"][nguon]

    def diem(self, tien, truoc=(), nguon=0, vung=None):
        """diem tho cho MOI diem cua vung (ma vung_id; mac dinh vung cua diem vua ghe), chua ghe trong hanh trinh
        -> (ma_dd ung vien, diem). Luc train, ung vien = diem thuoc VUNG CUA HANH TRINH (co the khac vung cua diem vua
        ghe o ngay tour lien tinh) -> truyen vung khi biet."""
        tien, truoc = [int(x) for x in tien], [int(x) for x in truoc]
        h = self.bieu_dien(truoc + tien, [1] * len(truoc) + [2] * len(tien), nguon)
        vua = tien[-1]
        ds = np.flatnonzero(self.vung_id == (self.vung_id[vua] if vung is None else vung))
        ds = ds[~np.isin(ds, tien)]
        z = self.p["W"][ds] @ h + self.p["b"][ds, 0] + self.p["kc"][self._nac(vua, ds), 0]
        return ds, z

    def dac_trung(self, ung, tien, truoc=(), nguon=0):
        """(len(ung), 3): [diem, xac suat softmax, log hang] - softmax / hang tren toan vung CUA UNG VIEN (vung chiem da
        so trong ung); ung ngoai vung do -> NaN."""
        vung = int(np.bincount(self.vung_id[np.asarray(ung, int)]).argmax()) if len(ung) else None
        ds, z = self.diem(tien, truoc, nguon, vung)
        e = np.exp(z - z.max())
        xs = e / e.sum()
        hang = np.log((-z).argsort().argsort() + 1.0)
        vt = {int(k): i for i, k in enumerate(ds)}
        F = np.full((len(ung), 3), np.nan)
        for j, k in enumerate(ung):
            i = vt.get(int(k))
            if i is not None:
                F[j] = (z[i], xs[i], hang[i])
        return F

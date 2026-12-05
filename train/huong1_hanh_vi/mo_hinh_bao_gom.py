# -*- coding: utf-8 -*-
"""
MO HINH "BAO GOM" CHO LICH NHIEU NGAY (13/11/2026) - huong a cua muc 88 ghi_chu_han_che.md.

VAN DE: o lich nhieu ngay, hoc may (mo hinh hanh vi "diem ghe NGAY SAU") khong giup so voi "do noi tieng + luat"
(C: giong tour -0,020*, +3,5 km/ngay*). Gia thuyet: MUC TIEU HOC LECH - bo lap lich can biet "diem nao NAM TRONG mot ngay
tour cua vung", khong phai "diem nao ngay sau diem vua ghe".
MO HINH: LightGBM LambdaMART, moi NHOM = 1 ngay tour that (>= 2 diem app) cua 1 vung; ung vien = moi diem app cua vung;
nhan = diem co trong ngay do. Dac trung TINH cua diem (khong phu thuoc diem vua ghe):
  lt  = log1p(so ngay tour co diem, tap hoc, BO CHINH NGAY DANG XET - leave-one-out), lt_ph (phan vi trong vung)
  la  = log1p(so nguoi chup anh (YFCC + Commons) tap hoc), la_ph
  nt  = muc noi tieng hien tai cua bo lap lich: max(chuan(lt), chuan(la)) trong vung
  nhom (ma loai), the (bien / nui / khac), phut, log gia_ve, km toi tam khach san vung, log so diem vung, log so ngay tour vung
Diem cua mo hinh trong bo lap lich (lap_lich_vn: BoLapLichVN.bao_gom) THAY cho diem mo hinh hanh vi trong
base = w_hv * mo_hinh + (1 - w_hv) * noi_tieng (dac trung LOO chi dung khi HOC; luc dung: dem day du tap hoc).

KHONG RO RI (giong danh_gia_toan_quoc_app.py): ban "A" hoc tren ngay tour A (dung cho danh gia tren B), ban "AB" hoc tren
A+B voi CUNG tham so + so cay (dung cho C); so dem tour / anh chi tu tap hoc.

QUY TAC DAT TRUOC (viet TRUOC khi chay bat ky ket qua nao, 13/11/2026):
 1. Mo hinh: luoi num_leaves {7, 15} x min_child_samples {20, 50}, learning_rate 0,05, dung som 50 vong theo NDCG@10 tren
    NGAY TOUR B (xep hang diem cua vung cho moi ngay); chon NDCG@10 B cao nhat. Bao cao them moc "nt" (noi tieng hien tai).
 2. Lich (danh_gia_toan_quoc_app.py --tap B, 108 lich, chia_lai, SO_LOI_GIAI = 150, MO_RONG = 0), 4 cau hinh:
      day_du (hien tai) | chi_pho_bien (huong b) | bao_gom_05 (w_hv 0,5, w_cung 0,3, mo_hinh = bao gom) |
      bao_gom_10 (w_hv 1,0, w_cung 0: chi diem bao gom).
    HOP LE neu phu_phai_di >= day_du - 0,02 va ngay_it_diem <= day_du + 0,02. Chon giong_tour cao nhat; cau hinh trong
    vong 0,003 cua cau hinh tot nhat -> chon km_giua_diem thap hon. Cau hinh chon = MAC DINH cho lich >= 2 ngay; lich 1
    ngay, nut "Doi", goi y KHONG doi.
 3. Bao cao MOT LAN tren C (120 lich, 4 cau hinh), bootstrap ghep cap 2.000 lan so voi day_du va chi_pho_bien.
    Luu y: day_du / chi_pho_bien tren C DA duoc xem o cac lan do truoc -> so sanh huong b tren C khong con "mu"; huong a
    (bao_gom_*) la moi.
Ra: models/bao_gom_A.json, models/bao_gom_AB.json, results/bao_gom.md (phan mo hinh)
CHAY (tu tripbuilder):  set MO_RONG=0 && .venv\\Scripts\\python.exe train/huong1_hanh_vi/mo_hinh_bao_gom.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.environ.setdefault("MO_RONG", "0")
os.chdir(os.path.join(GOC, "ung_dung"))
import lightgbm as lgb  # noqa: E402

import lap_lich_vn as L  # noqa: E402

TQ_TRAIN = os.path.join(GOC, "du_lieu_train", "toan_quoc")
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
DT = ["lt", "lt_ph", "la", "la_ph", "nt", "nhom", "the", "phut", "gia", "km_tam", "n_vung", "ngay_vung"]
LUOI = [dict(num_leaves=nl, min_child_samples=mc) for nl in (7, 15) for mc in (20, 50)]


def ndcg10(diem, nhan):
    o = np.argsort(-diem)[:10]
    dcg = sum(nhan[i] / np.log2(r + 2) for r, i in enumerate(o))
    idcg = sum(1 / np.log2(r + 2) for r in range(min(10, int(nhan.sum()))))
    return dcg / idcg if idcg else 0.0


class DuLieu:
    def __init__(self):
        self.b = b = L.BoLapLichVN()
        ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
        lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig").merge(
            ht[["trail_id", "nguon", "nguoi_dung", "vung", "tap"]], on="trail_id")
        ma_vung = dict(zip(*pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")[["ten_vung", "ma_vung"]].T.values))
        chi_so = {}
        for k in range(b.n_ra_soat, len(b.dd)):
            chi_so.setdefault(int(b.dd[k]["ma_dd"]), k)
        lg = lg.assign(k=lg.ma_dd.map(chi_so), v=lg.vung.map(ma_vung)).dropna(subset=["k", "v"])
        lg["k"] = lg.k.astype(int)
        lg = lg[[b.dd[k]["vung"] == v for k, v in zip(lg.k, lg.v)]]
        self.lg = lg
        self.vung = {}
        for k in range(b.n_ra_soat, len(b.dd)):
            if k not in b.loai_bo:
                self.vung.setdefault(b.dd[k]["vung"], []).append(k)
        self.tam = {v: (float(r.khach_san_lat), float(r.khach_san_lon)) for v, r in b.cp.iterrows()}

    def dem(self, tap_hoc):
        g = self.lg[self.lg.tap.isin(list(tap_hoc))]
        t = g[g.nguon == "tour"]
        return (t.groupby("k").trail_id.nunique().to_dict(), g[g.nguon != "tour"].groupby("k").nguoi_dung.nunique().to_dict(),
                t.groupby("v").trail_id.nunique().to_dict())

    def ngay(self, tap):
        t = self.lg[(self.lg.nguon == "tour") & (self.lg.tap.isin(list(tap)))]
        out = []
        for (tid, v), g in t.groupby(["trail_id", "v"]):
            s = set(g.k)
            if len(s) >= 2 and v in self.vung:
                out.append((v, s))
        return out

    def dac_trung_vung(self, v, so_t, so_a, ngay_v, loo=()):
        """ma tran dac trung cho moi diem cua vung v; loo = cac diem cua ngay dang xet (tru 1 o so ngay tour)."""
        b, ks = self.b, self.vung[v]
        lt = np.log1p(np.array([so_t.get(k, 0) - (1 if k in loo else 0) for k in ks], float))
        la = np.log1p(np.array([so_a.get(k, 0) for k in ks], float))
        ph = lambda x: pd.Series(x).rank(pct=True).to_numpy()            # noqa: E731
        ch = lambda x: x / x.max() if x.max() > 0 else x                 # noqa: E731
        nhom_ma = {n: i for i, n in enumerate(L.NHOM)}
        the_ma = {"bien": 1, "nui": 2}
        la_t, lo_t = self.tam.get(v, (np.nan, np.nan))
        km = np.ravel(L.km_duong(la_t, lo_t, np.array([b.dd[k]["lat"] for k in ks]), np.array([b.dd[k]["lon"] for k in ks])))
        return np.column_stack([lt, ph(lt), la, ph(la), np.maximum(ch(lt), ch(la)),
                                [nhom_ma.get(b.dd[k]["nhom"], -1) for k in ks], [the_ma.get(b.the_cua(k), 0) for k in ks],
                                [b.dd[k]["phut"] for k in ks], [np.log1p(b.dd[k]["gia_ve"]) for k in ks], km,
                                np.full(len(ks), np.log(len(ks))), np.full(len(ks), np.log1p(ngay_v.get(v, 0)))])

    def mau(self, ngay, so_t, so_a, ngay_v, loo):
        X, y, nhom = [], [], []
        for v, s in ngay:
            X.append(self.dac_trung_vung(v, so_t, so_a, ngay_v, s if loo else ()))
            y.append(np.array([k in s for k in self.vung[v]], int))
            nhom.append(len(self.vung[v]))
        return np.vstack(X), np.concatenate(y), nhom


def danh_gia(d, mh, ngay, so_t, so_a, ngay_v, cot=None):
    kq = []
    for v, s in ngay:
        X = d.dac_trung_vung(v, so_t, so_a, ngay_v)
        diem = X[:, DT.index(cot)] if cot else mh.predict(X)
        kq.append(ndcg10(diem, np.array([k in s for k in d.vung[v]], float)))
    return float(np.mean(kq))


def diem_ra(d, mh, so_t, so_a, ngay_v):
    out = {}
    for v in d.vung:
        p = mh.predict(d.dac_trung_vung(v, so_t, so_a, ngay_v))
        out.update({int(d.b.dd[k]["ma_dd"]): float(x) for k, x in zip(d.vung[v], p)})
    return out


def main():
    d = DuLieu()
    nA, nB = d.ngay("A"), d.ngay("B")
    tA, aA, vA = d.dem("A")
    XA, yA, gA = d.mau(nA, tA, aA, vA, loo=True)
    XB, yB, gB = d.mau(nB, tA, aA, vA, loo=False)            # B: dem tu A (khong co ngay B trong dem) -> khong can LOO
    print(f"ngay tour A {len(nA)}, B {len(nB)}; mau A {len(yA)}, B {len(yB)}", flush=True)
    luoi = []
    for ts in LUOI:
        mh = lgb.LGBMRanker(objective="lambdarank", n_estimators=2000, learning_rate=0.05, subsample=0.8, subsample_freq=1,
                            colsample_bytree=0.8, verbose=-1, random_state=0, **ts)
        mh.fit(XA, yA, group=gA, eval_set=[(XB, yB)], eval_group=[gB], eval_at=[10],
               callbacks=[lgb.early_stopping(50, verbose=False)], categorical_feature=[DT.index("nhom"), DT.index("the")])
        nd = danh_gia(d, mh, nB, tA, aA, vA)
        luoi.append(dict(ts, so_cay=int(mh.best_iteration_ or mh.n_estimators), ndcg10_B=nd))
        print(luoi[-1], flush=True)
    tot = max(luoi, key=lambda x: x["ndcg10_B"])
    moc = {c: danh_gia(d, None, nB, tA, aA, vA, cot=c) for c in ("nt", "lt", "la")}
    print("chon", tot, "| moc B:", moc, flush=True)
    ts = {k: tot[k] for k in ("num_leaves", "min_child_samples")}
    # ban A (cho danh gia tren B)
    mhA = lgb.LGBMRanker(objective="lambdarank", n_estimators=tot["so_cay"], learning_rate=0.05, subsample=0.8,
                         subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=0, **ts)
    mhA.fit(XA, yA, group=gA, categorical_feature=[DT.index("nhom"), DT.index("the")])
    json.dump(dict(tap="A", tham_so=tot, diem=diem_ra(d, mhA, tA, aA, vA)),
              open(os.path.join(GOC, "models", "bao_gom_A.json"), "w", encoding="utf-8"))
    # ban AB (cho C) - cung tham so + so cay
    nAB = d.ngay("AB")
    tAB, aAB, vAB = d.dem("AB")
    XAB, yAB, gAB = d.mau(nAB, tAB, aAB, vAB, loo=True)
    mhAB = lgb.LGBMRanker(objective="lambdarank", n_estimators=tot["so_cay"], learning_rate=0.05, subsample=0.8,
                          subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=0, **ts)
    mhAB.fit(XAB, yAB, group=gAB, categorical_feature=[DT.index("nhom"), DT.index("the")])
    json.dump(dict(tap="AB", tham_so=tot, diem=diem_ra(d, mhAB, tAB, aAB, vAB)),
              open(os.path.join(GOC, "models", "bao_gom_AB.json"), "w", encoding="utf-8"))
    qt = dict(zip(DT, mhAB.booster_.feature_importance("gain").round(1).tolist()))
    dong = ["# Mô hình “bao gồm” cho lịch nhiều ngày (hướng a)", "",
            "Tạo bởi `train/huong1_hanh_vi/mo_hinh_bao_gom.py` (quy tắc đặt trước trong docstring). Mỗi nhóm = 1 ngày tour "
            "thật; xếp hạng mọi điểm của vùng; nhãn = điểm có trong ngày.", "",
            f"Ngày tour A {len(nA)}, B {len(nB)}.", "", "## Lưới trên B (NDCG@10 xếp hạng điểm của ngày tour B)", "",
            "| num_leaves | min_child_samples | số cây | NDCG@10 B |", "|---|---|---|---|"]
    dong += [f"| {x['num_leaves']} | {x['min_child_samples']} | {x['so_cay']} | {x['ndcg10_B']:.4f} |" for x in luoi]
    dong += ["", f"Mốc trên B: mức nổi tiếng hiện tại (nt) {moc['nt']:.4f} · chỉ số ngày tour (lt) {moc['lt']:.4f} · chỉ số "
             f"người chụp ảnh (la) {moc['la']:.4f}.", "",
             f"**Chọn:** num_leaves {tot['num_leaves']}, min_child_samples {tot['min_child_samples']}, {tot['so_cay']} cây "
             f"(NDCG@10 B {tot['ndcg10_B']:.4f}).", "", "Độ quan trọng (gain, bản AB): " +
             ", ".join(f"{k} {v:.0f}" for k, v in sorted(qt.items(), key=lambda x: -x[1]))]
    open(os.path.join(GOC, "results", "bao_gom.md"), "w", encoding="utf-8").write("\n".join(dong) + "\n")
    print("\n".join(dong))


def ban_app():
    """ban cho UNG DUNG: hoc tren MOI ngay tour (A+B+C), CUNG tham so + so cay da chon (models/bao_gom_A.json)."""
    ts = json.load(open(os.path.join(GOC, "models", "bao_gom_A.json"), encoding="utf-8"))["tham_so"]
    d = DuLieu()
    n = d.ngay("ABC")
    t, a, v = d.dem("ABC")
    X, y, g = d.mau(n, t, a, v, loo=True)
    mh = lgb.LGBMRanker(objective="lambdarank", n_estimators=ts["so_cay"], learning_rate=0.05, subsample=0.8,
                        subsample_freq=1, colsample_bytree=0.8, verbose=-1, random_state=0,
                        num_leaves=ts["num_leaves"], min_child_samples=ts["min_child_samples"])
    mh.fit(X, y, group=g, categorical_feature=[DT.index("nhom"), DT.index("the")])
    json.dump(dict(tap="ABC", tham_so=ts, diem=diem_ra(d, mh, t, a, v)),
              open(os.path.join(GOC, "models", "bao_gom_app.json"), "w", encoding="utf-8"))
    print("ghi models/bao_gom_app.json -", len(n), "ngay tour")


if __name__ == "__main__":
    ban_app() if "--app" in sys.argv else main()

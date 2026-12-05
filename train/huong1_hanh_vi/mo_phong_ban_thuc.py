# -*- coding: utf-8 -*-
"""
SINH NHAT KY APP BAN THUC (SEMI-SYNTHETIC) - CUNG LUOC DO hanh_vi.db. KHONG PHAI DU LIEU NGUOI DUNG THAT.

Khac mo_phong_nhat_ky_app.py (so thich do minh dat trong khong gian nhung):
  * SO THICH LAY TU NGUOI THAT: moi phien gia = 1 cap (nguoi_dung, vung) THAT trong hanh_trinh.csv toan quoc, tap B/C
    (do pho bien trong app chi dem tu tap A -> khong ro ri), da ghe >= 3 diem app trong vung do.
    Lien quan R = 1 neu nguoi do da ghe diem do that, nguoc lai R = 0.
  * CACH BAM THEO MO HINH CLICK DA CONG BO (khong tu dat so):
      pbm            Joachims, Swaminathan, Schnabel (WSDM 2017) "Unbiased Learning-to-Rank with Biased Feedback":
                     xem vi tri r voi xac suat (1/r)^eta (mac dinh eta = 1); da xem: bam neu R=1 voi eps+ = 1,
                     neu R=0 voi eps- = 0,1.
      perfect / navigational / informational
                     mo hinh thac (cascade), Oosterhuis & de Rijke (CIKM 2018) "Differentiable Unbiased Online Learning
                     to Rank", Bang 2; R=0 -> muc 0, R=1 -> muc 4 cua bang:
                     perfect       P(bam) 0,0 / 1,0   P(dung | bam) 0,0 / 0,0
                     navigational  P(bam) 0,05 / 0,95 P(dung | bam) 0,2 / 0,9
                     informational P(bam) 0,4 / 0,9   P(dung | bam) 0,1 / 0,5
    "Bam" tren lich trinh = Thich, tren khung goi y rieng = Them.
  * GIA DINH KHONG CO NGUON (ghi ro, chay do nhay): p_che = xac suat bam Khong thich mot diem DA XEM ma R=0 va khong
    bam (mac dinh 0,2; 30% trong so do la Doi); p_chot = 0,75; lich ban dau = 8 diem rut theo pho bien trong vung;
    toi da 3 vong sua lich. Khong sinh cham sao.
Ghi vao --db (BAT BUOC khac nhat ky that). train_phan_hoi_app.py --ban-thuc --ra ... de train/danh gia.

CHAY (tu thu muc tripbuilder):
  python train/huong1_hanh_vi/mo_phong_ban_thuc.py --db THU_MUC/ban_thuc.db [--kieu pbm] [--eta 1] [--p-che 0.2]
"""
import argparse
import copy
import datetime as dt
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
DB_THAT = os.path.join(HERE, "ung_dung", "du_lieu_app", "hanh_vi.db")
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)

# Oosterhuis & de Rijke 2018, Bang 2: (P(bam|R=0), P(bam|R=1)), (P(dung|bam,R=0), P(dung|bam,R=1))
THAC = {"perfect": ((0.0, 1.0), (0.0, 0.0)),
        "navigational": ((0.05, 0.95), (0.2, 0.9)),
        "informational": ((0.4, 0.9), (0.1, 0.5))}
EPS = (0.1, 1.0)   # Joachims et al. 2017: eps-, eps+


def ho_so_that(bo, tap=("B", "C"), toi_thieu=3):
    """[(nguoi_dung, vung app, tap, set chi so diem app da ghe)] tu hanh trinh that."""
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig")
    lg = lg.merge(ht[ht.tap.isin(tap)][["trail_id", "nguon", "nguoi_dung", "tap"]], on="trail_id")
    chi_so = {}
    for k, d in enumerate(bo.dd):
        m = int(float(d["ma_dd"]))
        if m >= 0:
            chi_so.setdefault(m, []).append(k)
    ra = []
    for (nd, tp, ng), g in lg.groupby(["nguoi_dung", "tap", "nguon"]):
        theo_vung = {}
        for m in g.ma_dd.unique():
            for k in chi_so.get(int(m), []):
                theo_vung.setdefault(bo.dd[k]["vung"], set()).add(k)
        ra += [(nd, v, tp, ng, s) for v, s in theo_vung.items() if len(s) >= toi_thieu]
    return ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--kieu", default="pbm", choices=["pbm", *THAC])
    ap.add_argument("--eta", type=float, default=1.0, help="chi dung voi pbm")
    ap.add_argument("--p-che", type=float, default=0.2)
    ap.add_argument("--p-chot", type=float, default=0.75)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    if os.path.abspath(a.db) == os.path.abspath(DB_THAT):
        sys.exit("khong ghi du lieu gia vao nhat ky that")
    if os.path.exists(a.db):
        os.remove(a.db)
    os.environ["HANH_VI_DB"] = os.path.abspath(a.db)
    import ghi_hanh_vi
    ghi_hanh_vi.DB, ghi_hanh_vi.THU_MUC = os.path.abspath(a.db), os.path.dirname(os.path.abspath(a.db))
    from ca_nhan_hoa import HoSo
    from lap_lich_vn import BoLapLichVN
    bo = BoLapLichVN()
    goc = HoSo(bo)
    r = np.random.default_rng(a.seed)
    vung = np.array([d["vung"] for d in bo.dd])
    pop = np.log1p(bo.so_tour + bo.so_yfcc)
    hs_that = ho_so_that(bo)
    r.shuffle(hs_that)
    c = ghi_hanh_vi._ket_noi()
    t0 = dt.datetime(2026, 11, 1, 8, 0)
    dem = [0]

    def ghi(mp, loai, ma_lich, k=None, hang=None, ngay=None, thu_tu=None, **dl):
        dem[0] += 1
        t = (t0 + dt.timedelta(seconds=dem[0])).isoformat(timespec="seconds")
        c.execute("INSERT INTO su_kien (ma_phien, t, loai, ma_lich, ten, vung, hang, ngay, thu_tu, du_lieu) "
                  "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                  (mp, t, loai, ma_lich, bo.dd[k]["ten"] if k is not None else None,
                   bo.dd[k]["vung"] if k is not None else None, hang, ngay, thu_tu,
                   json.dumps(dl, ensure_ascii=False) if dl else None))

    def xem(ds, rel):
        """-> (bam, che): chi so trong ds duoc bam / bi che theo mo hinh click da chon."""
        bam, che = [], []
        for i, k in enumerate(ds):
            R = int(k in rel)
            if a.kieu == "pbm":
                if r.random() >= (1.0 / (i + 1)) ** a.eta:
                    continue
                if r.random() < EPS[R]:
                    bam.append(i)
                elif R == 0 and r.random() < a.p_che:
                    che.append(i)
            else:
                p_bam, p_dung = THAC[a.kieu]
                if r.random() < p_bam[R]:
                    bam.append(i)
                    if r.random() < p_dung[R]:
                        break
                elif R == 0 and r.random() < a.p_che:
                    che.append(i)
        return bam, che

    nguon_dem = {}
    for p, (nd, v, tp, ng, rel) in enumerate(hs_that):
        nguon_dem[ng] = nguon_dem.get(ng, 0) + 1
        mp = f"bt{p:05d}"
        c.execute("INSERT INTO phien VALUES (?, ?, ?)", (mp, t0.isoformat(), 1))
        ds = np.where(vung == v)[0]
        hs = copy.copy(goc)
        hs.w = {}
        ma_lich = 1
        ghi(mp, "tao_lich", ma_lich, tuyen=[v])
        w = np.exp(pop[ds] - pop[ds].max())
        lich = list(r.choice(ds, size=min(8, len(ds)), replace=False, p=w / w.sum()))
        tranh = set()
        for vong in range(3):
            for i, k in enumerate(lich):
                ghi(mp, "hien_lich_trinh", ma_lich, k, ngay=i // 4, thu_tu=i % 4, gio="08:00", roi="09:00")
            bam, che = xem(lich, rel)
            for i in bam:
                ghi(mp, "giu", ma_lich, lich[i], ngay=i // 4, thu_tu=i % 4)
                hs.cap_nhat("giu", lich[i])
            bo_di = []
            for i in che:
                loai = "doi" if r.random() < 0.3 else "bo"
                ghi(mp, loai, ma_lich, lich[i], ngay=i // 4, thu_tu=i % 4)
                hs.cap_nhat(loai, lich[i])
                bo_di.append(lich[i])
            tranh |= set(bo_di)
            them = []
            he = hs.he_so()
            if he:
                ung = [k for k in ds if k not in lich and k not in tranh]
                gy = sorted(ung, key=lambda k: -he.get(k, 1.0))[:5]
                for h, k in enumerate(gy):
                    ghi(mp, "hien_goi_y_rieng", ma_lich, k, hang=h + 1)
                for i in xem(gy, rel)[0]:
                    ghi(mp, "them", ma_lich, gy[i], ngay=0, thu_tu=0)
                    hs.cap_nhat("giu", gy[i])
                    them.append(gy[i])
            if not bo_di and not them:
                break
            giu = [k for k in lich if k not in tranh] + them
            con = [k for k in ds if k not in giu and k not in tranh]
            if len(giu) < 8 and con:
                w = np.exp(pop[con] - pop[con].max())
                giu += list(r.choice(con, size=min(8 - len(giu), len(con)), replace=False, p=w / w.sum()))
            lich = giu[:8]
        if r.random() < a.p_chot:
            for i, k in enumerate(lich):
                ghi(mp, "chot", ma_lich, k, ngay=i // 4, thu_tu=i % 4, gio="08:00", roi="09:00")
    c.commit()
    n = c.execute("SELECT loai, COUNT(*) FROM su_kien GROUP BY loai").fetchall()
    c.close()
    json.dump(dict(kieu=a.kieu, eta=a.eta, p_che=a.p_che, p_chot=a.p_chot, seed=a.seed, so_phien=len(hs_that),
                   theo_nguon=nguon_dem, su_kien=dict(n)),
              open(os.path.splitext(a.db)[0] + "_cau_hinh.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({f"bt{p:05d}": sorted(int(k) for k in x[4]) for p, x in enumerate(hs_that)},
              open(os.path.splitext(a.db)[0] + "_so_thich.json", "w", encoding="utf-8"))
    print("ghi", a.db, len(hs_that), "phien", nguon_dem, dict(n))


if __name__ == "__main__":
    main()

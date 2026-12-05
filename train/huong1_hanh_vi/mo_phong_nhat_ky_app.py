# -*- coding: utf-8 -*-
"""
SINH NHAT KY APP GIA LAP (CUNG LUOC DO hanh_vi.db) - CHI DE KIEM TRA DUONG ONG tao_du_lieu_tu_app.py /
train_phan_hoi_app.py khi chua co nguoi dung that. KHONG dung so lieu tu day de bao cao.

Moi nguoi gia: chon 1 vung, so thich AN = huong trung binh nhung cua 2 nhom dia diem + nhieu; do hop
u_k = 2,5 cos(e_k, so thich) + 0,4 z(pho bien) + nhieu. Phien:
  lap lich (8 diem theo pho bien) -> hien_lich_trinh -> Thich / Khong thich / Doi theo u_k (diem dau lich de duoc
  chu y hon) -> khung goi y rieng (xep theo he so ho so cua app) -> hien_goi_y_rieng -> Them theo u_k va hang
  -> lap lai lich -> ... -> chot (75%) + cham sao.
Ghi vao --db (BAT BUOC khac nhat ky that).

CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/mo_phong_nhat_ky_app.py --db THU_MUC/gia_lap.db [--n 400]
"""
import argparse
import copy
import datetime as dt
import json
import os
import sqlite3
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
DB_THAT = os.path.join(HERE, "ung_dung", "du_lieu_app", "hanh_vi.db")


def sig(x):
    return 1 / (1 + np.exp(-x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--n", type=int, default=400, help="so phien gia")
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
    nhom = np.array([d["nhom"] for d in bo.dd])
    pop = np.log1p(bo.so_tour + bo.so_yfcc)
    ds_vung = [v for v in sorted(set(vung)) if (vung == v).sum() >= 20]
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

    for p in range(a.n):
        mp = f"gia{p:05d}"
        c.execute("INSERT INTO phien VALUES (?, ?, ?)", (mp, t0.isoformat(), 1))
        v = ds_vung[r.integers(len(ds_vung))]
        ds = np.where(vung == v)[0]
        nh = r.choice(sorted(set(nhom[ds])), size=min(2, len(set(nhom[ds]))), replace=False)
        t = goc.E[ds[np.isin(nhom[ds], nh)]].mean(0)
        t = t / np.linalg.norm(t) + 0.5 * r.normal(size=t.shape) / np.sqrt(t.size)
        t = t / np.linalg.norm(t)
        zp = (pop[ds] - pop[ds].mean()) / (pop[ds].std() + 1e-9)
        u = dict(zip(ds, 2.5 * (goc.E[ds] @ t) / max(np.abs(goc.E[ds] @ t).max(), 1e-9) + 0.4 * zp
                     + 0.5 * r.normal(size=len(ds))))
        hs = copy.copy(goc)
        hs.w = {}
        ma_lich = 1
        ghi(mp, "tao_lich", ma_lich, tuyen=[v])
        w = np.exp(pop[ds] - pop[ds].max())
        lich = list(r.choice(ds, size=min(8, len(ds)), replace=False, p=w / w.sum()))
        tranh = set()
        for vong in range(r.integers(1, 4)):
            for i, k in enumerate(lich):
                ghi(mp, "hien_lich_trinh", ma_lich, k, ngay=i // 4, thu_tu=i % 4, gio="08:00", roi="09:00")
            bo_di = []
            for i, k in enumerate(lich):
                x = r.random()
                if x < sig(u[k] - 1.2 - 0.1 * i):
                    ghi(mp, "giu", ma_lich, k, ngay=i // 4, thu_tu=i % 4)
                    hs.cap_nhat("giu", k)
                elif x > 1 - sig(-u[k] - 1.0):
                    loai = "doi" if r.random() < 0.3 else "bo"
                    ghi(mp, loai, ma_lich, k, ngay=i // 4, thu_tu=i % 4)
                    hs.cap_nhat(loai, k)
                    bo_di.append(k)
            tranh |= set(bo_di)
            them = []
            he = hs.he_so()
            if he:
                ung = [k for k in ds if k not in lich and k not in tranh]
                gy = sorted(ung, key=lambda k: -he.get(k, 1.0))[:5]
                for h, k in enumerate(gy):
                    ghi(mp, "hien_goi_y_rieng", ma_lich, k, hang=h + 1)
                for h, k in enumerate(gy):
                    if r.random() < sig(u[k] - 0.8 - 0.35 * h) and len(them) < 2:
                        ghi(mp, "them", ma_lich, k, ngay=0, thu_tu=0)
                        hs.cap_nhat("giu", k)
                        them.append(k)
            if not bo_di and not them:
                break
            giu = [k for k in lich if k not in tranh] + them
            con = [k for k in ds if k not in giu and k not in tranh]
            if len(giu) < 8 and con:
                w = np.exp(pop[con] - pop[con].max())
                giu += list(r.choice(con, size=min(8 - len(giu), len(con)), replace=False, p=w / w.sum()))
            lich = giu[:8]
        if r.random() < 0.75:
            for i, k in enumerate(lich):
                ghi(mp, "chot", ma_lich, k, ngay=i // 4, thu_tu=i % 4, gio="08:00", roi="09:00")
            sao = int(np.clip(round(3 + np.mean([u[k] for k in lich])), 1, 5))
            ghi(mp, "danh_gia", ma_lich, sao=sao)
    c.commit()
    n = c.execute("SELECT loai, COUNT(*) FROM su_kien GROUP BY loai").fetchall()
    c.close()
    print("ghi", a.db, dict(n))


if __name__ == "__main__":
    main()

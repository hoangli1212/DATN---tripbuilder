# -*- coding: utf-8 -*-
"""
HUONG 1 - CHUYEN NHAT KY HANH VI TRONG UNG DUNG (ung_dung/du_lieu_app/hanh_vi.db, ung_dung/ghi_hanh_vi.py)
THANH DU LIEU TRAIN.

MAC DINH = BO TOAN QUOC (app 818 diem). Dia diem khop theo (ten, vung app) voi ung_dung/dia_diem_app_toan_quoc.csv
-> ma_dd cua data_vn/toan_quoc. Dau ra du_lieu_train/toan_quoc/app/ (doi bang --ra):
  hanh_trinh_app.csv, luot_ghe_app.csv
      lich trinh nguoi dung DA CHOT: moi ngay x moi vung toan quoc = 1 hanh trinh (nguon "app", nguoi_dung =
      "app:<ma phien>"), CUNG COT voi hanh_trinh.csv / luot_ghe.csv; cot tap A/B/C chia theo ma phien (bam md5, 60/20/20)
      -> train_hanh_vi_toan_quoc.py --app ghep vao
  phan_hoi_app.csv   (ma_phien, ma_lich, chi_so_app, ma_dd, nhan, loai, hang)
      nhan: +1 Thich / Them tu goi y rieng / nam trong lich da chot; -0,5 Doi diem khac; -1 Khong thich;
             0 = duoc hien (goi y theo cau / goi y rieng) nhung khong duoc chon (am YEU, thien lech vi tri -> cot hang)
      (mo hinh phan hoi train_phan_hoi_app.py doc THANG nhat ky de giu thu tu su kien; file nay de thong ke / doc tay)
  cau_nguoi_dung_that.csv, thong_ke_app.json   (nhu ban 3 vung)
--ba-vung: ban cu cho app 3 vung (APP_TOAN_QUOC=0): khop voi du_lieu_train/ba_vung/ba_vung-dia-diem.csv (ma clus), ra
  du_lieu_train/ba_vung/ba_vung-{luot-ghe,hanh-trinh,phan-hoi}-app.csv cho train_hanh_vi_ba_vung.py.

CHAY (tu thu muc tripbuilder):  python train/huong1_hanh_vi/tao_du_lieu_tu_app.py  [--db duong_dan.db] [--ra thu_muc] [--ba-vung]
"""
import argparse
import hashlib
import json
import os
import sqlite3

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
DB = os.path.join(HERE, "ung_dung", "du_lieu_app", "hanh_vi.db")
NHAN = {"giu": 1.0, "them": 1.0, "luu": 1.0, "chot": 1.0, "doi": -0.5, "bo": -1.0, "bo_luu": -1.0}   # them = them diem tu "Goi y rieng"
HIEN = ("hien_goi_y", "hien_goi_y_rieng", "hien_kham_pha")                                # luot hien -> am yeu neu khong duoc chon
TRAIL_APP = 10_000_000                                                    # trail_id app khong trung bo goc


def tap_cua(ma_phien):
    """chia theo NGUOI (ma phien) 60/20/20, co dinh - cung ham cho moi script."""
    h = int(hashlib.md5(str(ma_phien).encode()).hexdigest(), 16) % 10
    return "A" if h < 6 else ("B" if h < 8 else "C")


def doc_db(duong_dan):
    c = sqlite3.connect(duong_dan)
    ph = pd.read_sql("SELECT * FROM phien", c)
    sk = pd.read_sql("SELECT * FROM su_kien", c)
    ks = pd.read_sql("SELECT * FROM khao_sat", c)
    c.close()
    return ph, sk.sort_values("id").reset_index(drop=True), ks


def thong_ke(ph, sk, ks, chot, so_ht, phd, cau):
    sus = ks[[f"sus_{i}" for i in range(1, 11)]].to_numpy()
    diem_sus = 2.5 * ((sus[:, 0::2] - 1).sum(1) + (5 - sus[:, 1::2]).sum(1)) if len(ks) else np.array([])
    # cham sao: nguoi dung co the doi so sao nhieu lan -> chi lay LAN CUOI cho moi lich trinh (phien, ma_lich)
    dg = sk[sk.loai == "danh_gia"].sort_values("id").groupby(["ma_phien", "ma_lich"]).tail(1)
    sao = [json.loads(d)["sao"] for d in dg.du_lieu]
    return dict(phien=len(ph), phien_dong_y=int(ph.dong_y.sum()), phien_co_su_kien=int(sk.ma_phien.nunique()),
                su_kien=len(sk), su_kien_theo_loai=sk.loai.value_counts().to_dict(),
                lich_trinh_da_chot=int(chot.groupby(["ma_phien", "ma_lich"]).ngroups) if len(chot) else 0,
                hanh_trinh_ngay=so_ht, phan_hoi=phd.loai.value_counts().to_dict(),
                danh_gia_sao=dict(so=len(sao), trung_binh=float(np.mean(sao)) if sao else None),
                khao_sat=len(ks),
                SUS=dict(trung_binh=float(diem_sus.mean()) if len(ks) else None,
                         do_lech=float(diem_sus.std(ddof=1)) if len(ks) > 1 else None),
                cau_hoi_1_5={k: float(ks[k].mean()) for k in ("hai_long", "hop_so_thich", "hop_ngan_sach", "se_dung")}
                if len(ks) else {},
                cau_mong_muon=len(cau))


def cau_that(ks):
    return [dict(ma_phien=r.ma_phien, cau=l.strip()) for r in ks.itertuples()
            for l in str(r.cau_mong_muon or "").split("\n") if len(l.strip().split()) >= 3]


def phan_hoi(sk, chot, khoa):
    """khoa: cot ma dia diem (clus | chi_so_app). Phan hoi truc tiep + luot hien khong duoc chon (am yeu)."""
    rows = []
    for r in sk[sk.loai.isin(list(NHAN)) & sk[khoa].notna()].itertuples():
        rows.append(dict(ma_phien=r.ma_phien, ma_lich=r.ma_lich, ma=getattr(r, khoa), nhan=NHAN[r.loai], loai=r.loai,
                         hang=r.hang))
    chon = set(zip(chot.ma_phien, chot[khoa])) | set(zip(sk[sk.loai.isin(["giu", "them", "luu"])].ma_phien,
                                                         sk[sk.loai.isin(["giu", "them", "luu"])][khoa]))
    for r in sk[sk.loai.isin(HIEN) & sk[khoa].notna()].itertuples():
        if (r.ma_phien, getattr(r, khoa)) not in chon:
            rows.append(dict(ma_phien=r.ma_phien, ma_lich=r.ma_lich, ma=getattr(r, khoa), nhan=0.0,
                             loai=r.loai.replace("hien_", "") + "_khong_chon", hang=r.hang))
    return pd.DataFrame(rows, columns=["ma_phien", "ma_lich", "ma", "nhan", "loai", "hang"])


def toan_quoc(a, ph, sk, ks):
    ra = a.ra or os.path.join(TQ_TRAIN, "app")
    os.makedirs(ra, exist_ok=True)
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8-sig")
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig").set_index("ma_dd")
    chi_so = {(t, v): i for i, (t, v) in enumerate(zip(app.ten, app.vung))}
    sk["chi_so_app"] = [chi_so.get((t, v)) for t, v in zip(sk.ten, sk.vung)]
    sk["ma_dd"] = [int(app.ma_dd.iat[int(i)]) if i == i and i is not None else None for i in sk.chi_so_app]
    khong_khop = sk[sk.ten.notna() & sk.chi_so_app.isna()].ten.unique()
    if len(khong_khop):
        print("CANH BAO - khong khop duoc ten dia diem:", list(khong_khop)[:10])

    # ---- 1. lich da chot -> hanh trinh (moi ngay x moi vung toan quoc; app 'da_nang_hoi_an' = 2 vung toan quoc)
    # diem app chua co trong bo toan quoc (ma_dd = -1: diem them tu Wikidata / OSM) -> khong vao hanh trinh
    chot = sk[(sk.loai == "chot") & sk.ma_dd.notna() & (sk.ma_dd >= 0)].copy()
    chot["vung_tq"] = [dd.vung.at[int(m)] for m in chot.ma_dd]
    luot, ht = [], []
    tid = TRAIL_APP
    for (mp, ml, ng, vtq), g in chot.groupby(["ma_phien", "ma_lich", "ngay", "vung_tq"], sort=True):
        g = g.sort_values("thu_tu").drop_duplicates("ma_dd")
        ngay0 = pd.Timestamp(g.t.iat[0][:10]) + pd.Timedelta(days=int(ng))
        for j, r in enumerate(g.itertuples()):
            dl = json.loads(r.du_lieu or "{}")
            t_dau = ngay0 + pd.Timedelta(dl.get("gio", "08:00") + ":00")
            t_cuoi = ngay0 + pd.Timedelta(dl.get("roi", dl.get("gio", "08:00")) + ":00")
            luot.append(dict(trail_id=tid, thu_tu=j, ma_dd=int(r.ma_dd), t_dau=t_dau, t_cuoi=t_cuoi, so_anh=0))
        ht.append(dict(trail_id=tid, nguon="app", nhom=f"app:{mp}", nguoi_dung=f"app:{mp}", cong_ty=None, url=None,
                       ngay_thu=f"Ngày {int(ng) + 1}", trail_goc=None, vung=vtq, so_diem=len(g),
                       ngay_that=str(ngay0.date()), tap=tap_cua(mp)))
        tid += 1
    pd.DataFrame(luot, columns=["trail_id", "thu_tu", "ma_dd", "t_dau", "t_cuoi", "so_anh"]).to_csv(
        os.path.join(ra, "luot_ghe_app.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(ht, columns=["trail_id", "nguon", "nhom", "nguoi_dung", "cong_ty", "url", "ngay_thu", "trail_goc",
                              "vung", "so_diem", "ngay_that", "tap"]).to_csv(
        os.path.join(ra, "hanh_trinh_app.csv"), index=False, encoding="utf-8-sig")

    # ---- 2. phan hoi tung dia diem
    phd = phan_hoi(sk, chot, "chi_so_app").rename(columns={"ma": "chi_so_app"})
    phd.insert(3, "ma_dd", [int(app.ma_dd.iat[int(i)]) for i in phd.chi_so_app])
    phd.to_csv(os.path.join(ra, "phan_hoi_app.csv"), index=False, encoding="utf-8-sig")

    # ---- 3. cau mong muon that + 4. thong ke
    cau = cau_that(ks)
    pd.DataFrame(cau, columns=["ma_phien", "cau"]).assign(vung="", phu_hop="", tap="test").to_csv(
        os.path.join(ra, "cau_nguoi_dung_that.csv"), index=False, encoding="utf-8-sig")
    tk = thong_ke(ph, sk, ks, chot, len(ht), phd, cau)
    tk["hanh_trinh_theo_tap"] = pd.Series([h["tap"] for h in ht]).value_counts().to_dict()
    return ra, tk


def ba_vung(a, ph, sk, ks):
    ra = a.ra or B
    os.makedirs(ra, exist_ok=True)
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig")
    ma = {(t, v): k for t, v, k in zip(dd.ten, dd.vung, dd.clus)}
    sk["clus"] = [ma.get((t, v)) for t, v in zip(sk.ten, sk.vung)]
    khong_khop = sk[sk.ten.notna() & sk.clus.isna()].ten.unique()
    if len(khong_khop):
        print("CANH BAO - khong khop duoc ten dia diem:", list(khong_khop)[:10])
    chot = sk[(sk.loai == "chot") & sk.clus.notna()].copy()
    luot, ht = [], []
    tid = 1_000_000
    for (mp, ml, ng), g in chot.groupby(["ma_phien", "ma_lich", "ngay"], sort=True):
        g = g.sort_values("thu_tu")
        ngay0 = pd.Timestamp(g.t.iat[0][:10]) + pd.Timedelta(days=int(ng))
        for r in g.itertuples():
            dl = json.loads(r.du_lieu or "{}")
            t_dau = ngay0 + pd.Timedelta(dl.get("gio", "08:00") + ":00")
            t_cuoi = ngay0 + pd.Timedelta(dl.get("roi", dl.get("gio", "08:00")) + ":00")
            luot.append(dict(trail_id=tid, user_id=f"app:{mp}", clus=int(r.clus), so_anh=0, t_dau=t_dau, t_cuoi=t_cuoi))
        ht.append(dict(trail_id=tid, nguon="app", nhom=f"app:{mp}", vung=g.vung.iat[0], so_diem=len(g)))
        tid += 1
    pd.DataFrame(luot, columns=["trail_id", "user_id", "clus", "so_anh", "t_dau", "t_cuoi"]).to_csv(
        os.path.join(ra, "ba_vung-luot-ghe-app.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(ht, columns=["trail_id", "nguon", "nhom", "vung", "so_diem"]).to_csv(
        os.path.join(ra, "ba_vung-hanh-trinh-app.csv"), index=False, encoding="utf-8-sig")
    phd = phan_hoi(sk, chot, "clus").rename(columns={"ma": "clus"})
    phd["clus"] = phd.clus.astype(int)
    phd.to_csv(os.path.join(ra, "ba_vung-phan-hoi-app.csv"), index=False, encoding="utf-8-sig")
    cau = cau_that(ks)
    pd.DataFrame(cau, columns=["ma_phien", "cau"]).assign(vung="", phu_hop="", tap="test").to_csv(
        os.path.join(ra, "cau_nguoi_dung_that.csv"), index=False, encoding="utf-8-sig")
    return ra, thong_ke(ph, sk, ks, chot, len(ht), phd, cau)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.environ.get("HANH_VI_DB", DB))
    ap.add_argument("--ra", default=None)
    ap.add_argument("--ba-vung", action="store_true", help="ban app 3 vung (APP_TOAN_QUOC=0)")
    a = ap.parse_args()
    if not os.path.exists(a.db):
        print("chua co nhat ky:", a.db)
        return
    ph, sk, ks = doc_db(a.db)
    ra, tk = (ba_vung if a.ba_vung else toan_quoc)(a, ph, sk, ks)
    json.dump(tk, open(os.path.join(ra, "thong_ke_app.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=str)
    print("ra:", ra)
    for k, v in tk.items():
        print(f"  {k:<20} {v}")


if __name__ == "__main__":
    main()

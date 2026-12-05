# -*- coding: utf-8 -*-
"""
NHAN CAU TIM KIEM CUA NGUOI DUNG THAT -> CHON LAI CAU HINH "TIM DIEM DEN THEO CAU" (11/2026)

Han che cua results/tim_vung.md: cau hinh chon tren cau MO TA TOUR (cong ty viet), khong phai cau nguoi dung go. Script
nay lay nhan tu nhat ky an danh (ung_dung/du_lieu_app/hanh_vi.db, chi phien DONG Y):
  chon_vung_tim (cau, vung, hang)  - nguoi dung bam the vung trong ket qua tim (web/backend: /api/ghi/chon_vung_tim)
  NHAN MANH = sau do, CUNG phien, trong CUA_SO_PHUT, co tao_lich voi tuyen chua vung do  (nguoi dung thuc su lap lich)
  NHAN YEU  = chi bam (khong dung de danh gia - bam thu / tham khao)
Moi (phien, cau) giu 1 nhan manh dau tien.

QUY TAC DAT TRUOC (viet 14/11/2026, TRUOC khi co du lieu - khong doi sau khi nhin ket qua):
  1. Chi danh gia khi >= TOI_THIEU_NHAN nhan manh tu >= TOI_THIEU_PHIEN phien. Chua du -> chi dem, khong chay.
  2. Chia dev / test 50 / 50 THEO PHIEN (bam sha1 ma phien, khong ngau nhien lai).
  3. Luoi (a, K, LAM) giong danh_gia_tim_vung.py; chon theo MRR tren dev; bao cao test MOT LAN: cau hinh chon vs cau
     hinh app (a_lai cua tep vector, K = 3, LAM = 0), bootstrap theo phien 2.000 lan, KTC 95 %.
  4. Chi DE NGHI doi cau hinh app khi can duoi KTC chenh MRR > 0; ghi models/tim_vung_nguoi_dung.json, KHONG tu doi app.
LECH CHON (ghi trong bao cao): nguoi dung thuong bam vung ap da hien (6 the cua cau hinh hien tai) -> nhan nghieng ve
cau hinh hien tai; cau hinh moi muon thang phai xep vung do cao hon nua -> danh gia THAN TRONG voi thay doi.
Cau nguoi dung la du lieu ca nhan an danh: tep nhan o ung_dung/du_lieu_app/ (khong o results/); bao cao chi co so dem.

CHAY (tu thu muc tripbuilder):
  python train/huong2_cosine/nhan_cau_nguoi_dung.py            # dem nhan
  python train/huong2_cosine/nhan_cau_nguoi_dung.py --danh-gia # danh gia neu du (can may chu nhung cau dang chay)
"""
import argparse
import datetime as dt
import hashlib
import itertools
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))

TOI_THIEU_NHAN = 200
TOI_THIEU_PHIEN = 100
CUA_SO_PHUT = 60
LUOI = dict(a=[0.0, 0.3, 0.5, 0.7, 0.9, 1.0], k=[1, 3, 5, 10], lam=[0.0, 0.1, 0.25, 0.5, 1.0])
F_NHAN = os.path.join(HERE, "ung_dung", "du_lieu_app", "nhan_cau_nguoi_dung.csv")
F_BAO_CAO = os.path.join(HERE, "results", "nhan_cau_nguoi_dung.md")


def trich_nhan(f_db):
    c = sqlite3.connect(f"file:{f_db}?mode=ro", uri=True)
    try:
        ev = pd.read_sql_query("SELECT s.ma_phien, s.t, s.loai, s.vung, s.hang, s.du_lieu FROM su_kien s JOIN phien p "
                               "ON p.ma_phien = s.ma_phien WHERE p.dong_y = 1 AND s.loai IN ('chon_vung_tim', 'tao_lich')",
                               c)
    finally:
        c.close()
    ev["t"] = pd.to_datetime(ev.t)
    ev["dl"] = ev.du_lieu.map(lambda s: json.loads(s) if s else {})
    ra = []
    for ma, g in ev.sort_values("t").groupby("ma_phien"):
        lap = [(r.t, set(r.dl.get("tuyen") or [])) for r in g.itertuples() if r.loai == "tao_lich"]
        da = set()
        for r in g.itertuples():
            if r.loai != "chon_vung_tim":
                continue
            cau, vung = r.dl.get("cau", ""), r.vung
            manh = any(r.t <= t_ <= r.t + pd.Timedelta(minutes=CUA_SO_PHUT) and vung in tu for t_, tu in lap)
            if manh and cau in da:
                continue
            if manh:
                da.add(cau)
            ra.append(dict(phien=hashlib.sha1(ma.encode()).hexdigest()[:12], cau=cau, vung=vung,
                           hang=int(r.hang) if pd.notna(r.hang) else None,
                           nguon=r.dl.get("nguon"), manh=manh))
    return pd.DataFrame(ra, columns=["phien", "cau", "vung", "hang", "nguon", "manh"])


def danh_gia(N, f_vector):
    """N = nhan manh -> (bang luoi dev, ket qua test, de nghi)."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from kham_pha import pho_bien_vung
    from tim_kiem_cau import TimKiemCau
    z = np.load(f_vector, allow_pickle=True)
    tk = TimKiemCau(z)
    try:
        Q = tk._nhung(N.cau.tolist())
    except Exception as e:                                               # noqa: BLE001
        raise SystemExit(f"Cần máy chủ nhúng câu (ung_dung/nhung_cau_server.py) đang chạy: {e!r}")
    vung = np.asarray(z["vung"])
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(z["tai_lieu"])
    COS, TF = Q @ z["vec"].T, (tf.transform(N.cau) @ tf.transform(z["tai_lieu"]).T).toarray()
    zz = lambda M: (M - M.mean(1, keepdims=True)) / (M.std(1, keepdims=True) + 1e-9)       # noqa: E731
    ZC, ZT = zz(COS), zz(TF)
    vs = sorted(set(vung))
    I = {v: np.where(vung == v)[0] for v in vs}
    uu = pho_bien_vung(("A", "B", "C"))
    p_ = np.array([uu.get(v, 0.0) for v in vs])
    zp = (p_ - p_.mean()) / (p_.std() + 1e-9)
    d = np.array([vs.index(v) if v in vs else -1 for v in N.vung])

    def chay(m, a, k, lam):
        S = a * ZC[m] + (1 - a) * ZT[m]
        R = np.column_stack([-np.sort(-S[:, I[v]], axis=1)[:, :k].mean(1) + lam * zp[j] if len(I[v]) >= k
                             else np.full(int(m.sum()), -np.inf) for j, v in enumerate(vs)])
        dd_ = d[m]
        ok = dd_ >= 0
        hang = (R > R[np.arange(len(dd_)), np.maximum(dd_, 0)][:, None]).sum(1) + 1
        return np.where(ok, 1.0 / hang, 0.0), (hang <= 6) & ok, (hang == 1) & ok
    dev = N.phien.map(lambda h: int(h, 16) % 2 == 0).to_numpy()
    luoi = sorted(((float(chay(dev, a, k, lam)[0].mean()), a, k, lam) for a, k, lam in itertools.product(*LUOI.values())),
                  reverse=True)
    _, a, k, lam = luoi[0]
    a0 = float(z["a_lai"]) if "a_lai" in z.files else 0.9
    test = ~dev
    r_c, r_a = chay(test, a, k, lam), chay(test, a0, 3, 0.0)
    nhom = N.phien[test].to_numpy()
    g = pd.Series(r_c[0] - r_a[0]).groupby(nhom).agg(["sum", "count"])
    rng = np.random.default_rng(0)
    x = [g["sum"].to_numpy()[i].sum() / g["count"].to_numpy()[i].sum()
         for i in (rng.integers(0, len(g), len(g)) for _ in range(2000))]
    ci = (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)))
    kq = dict(chon=dict(a=a, k=k, lam=lam), app=dict(a=a0, k=3, lam=0.0), so_dev=int(dev.sum()), so_test=int(test.sum()),
              MRR_chon=float(r_c[0].mean()), MRR_app=float(r_a[0].mean()), Hit6_chon=float(r_c[1].mean()),
              Hit6_app=float(r_a[1].mean()), chenh_MRR=float((r_c[0] - r_a[0]).mean()), KTC95=ci, de_nghi_doi=ci[0] > 0)
    return luoi[:8], kq


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.environ.get("HANH_VI_DB") or os.path.join(HERE, "ung_dung", "du_lieu_app", "hanh_vi.db"))
    ap.add_argument("--danh-gia", action="store_true")
    ap.add_argument("--vector", default=os.path.join(HERE, "ung_dung", "vector_dia_diem_mo_rong.npz"))
    a = ap.parse_args()
    if not os.path.exists(a.db):
        raise SystemExit(f"Không có {a.db}")
    N = trich_nhan(a.db)
    manh = N[N.manh.astype(bool)]
    dem = dict(lan_bam=len(N), nhan_manh=len(manh), phien_co_nhan_manh=int(manh.phien.nunique()),
               ty_le_bam_trong_6_the=float((N.hang <= 6).mean()) if len(N) else None)
    print(dem)
    os.makedirs(os.path.dirname(F_NHAN), exist_ok=True)
    N.to_csv(F_NHAN, index=False, encoding="utf-8-sig")
    du = len(manh) >= TOI_THIEU_NHAN and manh.phien.nunique() >= TOI_THIEU_PHIEN
    dong = ["# Nhãn câu tìm kiếm của người dùng thật – trạng thái", "",
            f"Cập nhật {dt.date.today():%d/%m/%Y}. Quy tắc đặt trước 14/11/2026 (docstring "
            "`train/huong2_cosine/nhan_cau_nguoi_dung.py`): đánh giá khi ≥ "
            f"{TOI_THIEU_NHAN} nhãn mạnh từ ≥ {TOI_THIEU_PHIEN} phiên; chia dev / test theo phiên; báo cáo test một lần.", "",
            f"- Lượt bấm thẻ vùng sau khi tìm: **{dem['lan_bam']}**",
            f"- Nhãn mạnh (bấm rồi lập lịch có vùng đó trong {CUA_SO_PHUT} phút): **{dem['nhan_manh']}** từ "
            f"{dem['phien_co_nhan_manh']} phiên", ""]
    if not du:
        dong.append("**Chưa đủ nhãn – chưa đánh giá** (không chạy lưới để tránh chọn trên dữ liệu quá ít).")
    elif a.danh_gia:
        luoi, kq = danh_gia(manh.reset_index(drop=True), a.vector)
        dong += ["## Lưới trên dev (8 tốt nhất theo MRR)", "", "| MRR | a | K | λ |", "|---|---|---|---|"]
        dong += [f"| {m:.3f} | {x} | {k} | {l} |" for m, x, k, l in luoi]
        dong += ["", "## Test (một lần)", "", f"- Chọn trên dev {kq['chon']}: MRR {kq['MRR_chon']:.3f}, Hit@6 {kq['Hit6_chon']:.3f}",
                 f"- Cấu hình app {kq['app']}: MRR {kq['MRR_app']:.3f}, Hit@6 {kq['Hit6_app']:.3f}",
                 f"- Chênh MRR {kq['chenh_MRR']:+.3f} [{kq['KTC95'][0]:+.3f}; {kq['KTC95'][1]:+.3f}] (bootstrap theo phiên 2.000)",
                 "", "**Đề nghị đổi cấu hình app**" if kq["de_nghi_doi"] else "**Giữ cấu hình app** (chưa hơn có ý nghĩa)",
                 "", "Lệch chọn: người dùng chủ yếu bấm vùng đã hiện trong 6 thẻ của cấu hình hiện tại → nhãn nghiêng về cấu hình hiện tại."]
        json.dump(kq, open(os.path.join(HERE, "models", "tim_vung_nguoi_dung.json"), "w", encoding="utf-8"), indent=1)
    else:
        dong.append("Đủ nhãn – chạy lại với `--danh-gia` (cần máy chủ nhúng câu đang chạy).")
    open(F_BAO_CAO, "w", encoding="utf-8").write("\n".join(dong) + "\n")
    print("->", F_BAO_CAO)


if __name__ == "__main__":
    main()

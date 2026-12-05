# -*- coding: utf-8 -*-
"""
THEM HANH TRINH DU KHACH TU TUC TU ANH WIKIMEDIA COMMONS CHUP 2004-2014 (01/12/2026) - KHONG goi mang: doc lai bo nho dem
cua thu_thap/commons_toan_quoc.py (_commons_cache.json da co thong tin MOI tep quanh dia diem, ke ca tep truoc 2015 bi
bo luc dau vi so trung YFCC).

  1. tep chup 2004-2014, co toa do + thoi diem chup, khong phai tai khoan bot;
  2. BO TRUNG YFCC: anh Commons chep tu Flickr thuong co trong YFCC -> bo neu co anh YFCC cung thoi diem chup (den giay)
     trong ban kinh 300 m (cung mot anh);
  3. gan dia diem + tach chuyen y het tao_du_lieu_toan_quoc.anh_thanh_hanh_trinh (<= 100 m / 250 m thien nhien, cong
     vien; > 8 gio -> chuyen moi; anh lien tiep cung diem gop 1 luot);
  4. CHIA TAP KHONG RO RI: nguoi da co trong bo du lieu (nhom commons:<nguoi>) -> theo tap cu cua nguoi do; neu tap cu
     la B / C thi BO (giu nguyen B / C de so sanh cong bang); nguoi moi -> A.
Ra: du_lieu_train/toan_quoc/them_commons/{hanh_trinh_them.csv, luot_ghe_them.csv, thong_ke_them.json}
CHAY (tu thu muc tripbuilder):  .venv\\Scripts\\python.exe xu_ly\\them_commons_truoc_2015.py
"""
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
from tao_du_lieu_toan_quoc import anh_thanh_hanh_trinh, km  # noqa: E402

TQ = os.path.join(GOC, "data_vn", "toan_quoc")
TRAIN = os.path.join(GOC, "du_lieu_train", "toan_quoc")
RA = os.path.join(TRAIN, "them_commons")


def sach_thoi_gian(s):
    return pd.to_datetime(re.sub(r"^(\d{4}):(\d{2}):(\d{2})", r"\1-\2-\3", str(s or "")[:19]), errors="coerce")


def main():
    cache = json.load(open(os.path.join(TQ, "_commons_cache.json"), encoding="utf-8"))
    rows = []
    for k, x in cache.items():
        if not k.startswith("ii:") or not isinstance(x, dict):
            continue
        p = int(k[3:])
        co = cache.get(f"co:{p}")
        lat, lon = (x.get("lat"), x.get("lon")) if x.get("lat") is not None else (co or (None, None))
        t = sach_thoi_gian(x.get("chup"))
        if lat is None or pd.isna(t) or not 2004 <= t.year <= 2014 or re.search(r"bot\b", str(x.get("user", "")).lower()):
            continue
        nguoi = x["artist"] if 2 <= len(x.get("artist") or "") <= 80 else x.get("user", "")
        rows.append(dict(pageid=p, uid=str(nguoi), t=t, lat=float(lat), lon=float(lon)))
    a = pd.DataFrame(rows).drop_duplicates("pageid")
    tk = dict(commons_truoc_2015=len(a))
    print(f"Commons 2004-2014 co toa do + thoi diem: {len(a)} anh, {a.uid.nunique()} nguoi")
    # ---- bo trung YFCC (cung thoi diem chup den giay, <= 300 m)
    fs = [f for s in ["", "2", "3"] for f in glob.glob(os.path.join(GOC, "..", f"yfcc_vn{s}", "anh_*.csv"))]
    y = pd.concat([pd.read_csv(f, dtype={"uid": str}, usecols=["photoid", "datetaken", "lat", "lon"]) for f in fs])
    y["t"] = pd.to_datetime(y.datetaken, errors="coerce").dt.floor("s")
    y = y.dropna(subset=["t"]).drop_duplicates("photoid")
    m = a.assign(t=a.t.dt.floor("s")).reset_index().merge(y[["t", "lat", "lon"]], on="t", suffixes=("", "_y"))
    m = m[km(m.lat, m.lon, m.lat_y, m.lon_y) <= 0.3]
    trung = set(m["index"])
    a = a.drop(index=list(trung))
    tk.update(trung_yfcc=len(trung), con_lai=len(a))
    print(f"  trung YFCC (cung giay chup, <= 300 m): {len(trung)} -> con {len(a)} anh, {a.uid.nunique()} nguoi")
    # ---- gan dia diem + tach chuyen (cung quy tac bo du lieu goc)
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig")
    lg, n_gan = anh_thanh_hanh_trinh(a.copy(), dd)
    lg["ma_dd"] = dd.ma_dd.to_numpy()[lg.clus.to_numpy()] if len(lg) else []
    so = lg.groupby("trail_id").ma_dd.nunique() if len(lg) else pd.Series(dtype=int)
    tk.update(anh_gan_dia_diem=n_gan, hanh_trinh=int(len(so)), hanh_trinh_2_diem=int((so >= 2).sum()))
    print(f"  gan duoc dia diem: {n_gan} anh -> {len(so)} hanh trinh, {(so >= 2).sum()} co >= 2 diem")
    # ---- chia tap khong ro ri
    ht0 = pd.read_csv(os.path.join(TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    tap_cu = ht0.drop_duplicates("nguoi_dung").set_index("nguoi_dung").tap.to_dict()
    vung_dd = dd.set_index("ma_dd").vung.to_dict()
    id0 = int(ht0.trail_id.max()) + 1
    ht_ra, lg_ra, bo_bc = [], [], 0
    for i, (tid, g) in enumerate(lg.groupby("trail_id")):
        nd = f"commons:{g.user_id.iat[0]}"
        tap = tap_cu.get(nd, "A")
        if tap != "A":
            bo_bc += 1
            continue
        moi = id0 + 50_000 + i                       # tranh trung trail_id voi them/ (tour thu them)
        v = pd.Series([vung_dd.get(m_) for m_ in g.ma_dd]).dropna()
        ht_ra.append(dict(trail_id=moi, nguon="commons", nhom=nd, nguoi_dung=nd, cong_ty="", url="", ngay_thu="",
                          trail_goc=-1, vung=v.mode().iat[0] if len(v) else "", so_diem=len(g),
                          ngay_that=str(g.t_dau.iat[0])[:10], tap="A"))
        for j, r in enumerate(g.itertuples()):
            lg_ra.append(dict(trail_id=moi, thu_tu=j, ma_dd=int(r.ma_dd), t_dau=r.t_dau, t_cuoi=r.t_cuoi, so_anh=r.so_anh))
    ht_ra, lg_ra = pd.DataFrame(ht_ra), pd.DataFrame(lg_ra)
    tk.update(bo_vi_nguoi_o_B_C=bo_bc, them_vao_A=len(ht_ra),
              them_vao_A_2_diem=int((ht_ra.so_diem >= 2).sum()) if len(ht_ra) else 0,
              nguoi_moi=int(sum(1 for n in ht_ra.nguoi_dung.unique() if n not in tap_cu)) if len(ht_ra) else 0)
    os.makedirs(RA, exist_ok=True)
    ht_ra.to_csv(os.path.join(RA, "hanh_trinh_them.csv"), index=False, encoding="utf-8-sig")
    lg_ra.to_csv(os.path.join(RA, "luot_ghe_them.csv"), index=False, encoding="utf-8-sig")
    json.dump(tk, open(os.path.join(RA, "thong_ke_them.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(tk, ensure_ascii=False))


if __name__ == "__main__":
    main()

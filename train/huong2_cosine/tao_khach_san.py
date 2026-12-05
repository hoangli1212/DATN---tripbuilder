# -*- coding: utf-8 -*-
"""
HUONG 2 - CAP (CAU REVIEW, KHACH SAN) cho Da Nang - Hoi An - Hue, tu review TripAdvisor (Zenodo 7967494, CC BY 4.0;
da tien xu ly o data_vn/ngoai/).
  - chi khach san co >= 5 review (khong co review -> khong co gi de so khop cosine);
  - chi review tieng Viet va tieng Anh; tach cau, bo cau < 25 ky tu;
  - che ten khach san ("[địa điểm]", giong cau dia diem) va ten tinh / thanh pho; bo cau con < 6 tu;
  - toi da 100 cau / khach san; bo trung;
  - chia train / val / test 70 / 10 / 20 THEO REVIEW (1 review khong bi tach qua 2 tap);
  - khach san o Lang Co / Chan May: vung "hue" (dung dia gioi), con lai theo khung toa do.
Dau ra: du_lieu_train/ba_vung/ba_vung-khach-san.csv, du_lieu_train/ba_vung/ba_vung-khach-san-cau.jsonl

CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/tao_khach_san.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import random
import re
import zlib

import pandas as pd

from tour_chuoi import chuan
from tour_tai_lieu import TU_VUNG

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
N = os.path.join(HERE, "data_vn", "ngoai")
TOI_THIEU_REVIEW, TOI_DA_CAU = 5, 100
CHUNG = set("hotel resort spa villa villas homestay house hostel boutique the and of da nang danang hoi an hue beach".split())


def tach(s):
    return [x.strip() for x in re.split(r"(?<=[.!?;])\s+|\s{2,}|\n+", str(s)) if len(x.strip()) >= 25]


def nhom_tap(k):
    h = zlib.crc32(k.encode("utf-8")) % 10
    return "train" if h < 7 else "val" if h < 8 else "test"


def main():
    random.seed(0)
    h = pd.read_csv(os.path.join(N, "tripadvisor_khach_san.csv"))
    r = pd.read_csv(os.path.join(N, "tripadvisor_review.csv")).fillna("")
    r = r[r.ngon_ngu.isin(["vi", "en"])]
    so = r.groupby("khach_san_id").size()
    h = h[h.khach_san_id.map(so).fillna(0) >= TOI_THIEU_REVIEW].copy()
    h.loc[h.khu_vuc_goc.fillna("").str.contains("Lăng Cô|Lang Co|Chân Mây|Chan May", case=False), "vung"] = "hue"
    h["so_review_vi_en"] = h.khach_san_id.map(so).astype(int)
    rows, da = [], set()
    for ks in h.itertuples():
        ten = chuan(ks.ten)
        # cach goi rut gon: bo tu chung ("Hotel", "Resort"...), giu neu con >= 1 tu dac trung
        rut = " ".join(w for w in ten.split() if w not in CHUNG)
        cach_goi = sorted({t for t in (ten, rut) if len(t) >= 4}, key=len, reverse=True)
        ds = []
        for rv in r[r.khach_san_id == ks.khach_san_id].itertuples():
            for s in tach(rv.tieu_de + ". " + rv.noi_dung):
                x = " " + chuan(s) + " "
                for t in cach_goi:
                    x = x.replace(" " + t + " ", " [địa điểm] ")
                for v in TU_VUNG:
                    x = x.replace(" " + v + " ", " ")
                x = " ".join(x.split())
                k = (ks.khach_san_id, x[:200])
                if len(x.split()) < 6 or k in da:
                    continue
                da.add(k)
                ds.append(dict(ks_id=int(ks.khach_san_id), cau_che=x, cau_goc=s[:400], ngon_ngu=rv.ngon_ngu,
                               kieu_chuyen=rv.kieu_chuyen, nhom=f"review:{rv.review_id}",
                               tap=nhom_tap(f"review:{rv.review_id}")))
        random.shuffle(ds)
        rows += ds[:TOI_DA_CAU]
    c = pd.DataFrame(rows)
    so_cau = c.groupby("ks_id").size()
    h["so_cau"] = h.khach_san_id.map(so_cau).fillna(0).astype(int)
    h[["khach_san_id", "ten", "lat", "lon", "vung", "khu_vuc_goc", "so_review_vi_en", "diem_tb", "so_cau"]].rename(
        columns={"khach_san_id": "ks_id"}).to_csv(os.path.join(B, "ba_vung-khach-san.csv"), index=False, encoding="utf-8-sig")
    with open(os.path.join(B, "ba_vung-khach-san-cau.jsonl"), "w", encoding="utf-8") as f:
        for x in c.to_dict("records"):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(f"  khach san (>= {TOI_THIEU_REVIEW} review vi/en): {len(h)} {h.vung.value_counts().to_dict()}")
    print(f"  cau: {len(c):,} | theo tap {c.tap.value_counts().to_dict()} | ngon ngu {c.ngon_ngu.value_counts().to_dict()}")
    print(f"  cau / khach san: TB {so_cau.mean():.0f}, it nhat {so_cau.min()}, nhieu nhat {so_cau.max()}")
    print("  vi du:", c.sample(3, random_state=1).cau_che.str[:110].tolist())


if __name__ == "__main__":
    main()

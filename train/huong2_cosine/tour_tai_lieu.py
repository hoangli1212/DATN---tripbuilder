# -*- coding: utf-8 -*-
"""
HUONG 2 - BUOC 1: TAI LIEU MO TA DIA DIEM + CAP (CAU MO TA -> DIA DIEM) tu van ban lich trinh tour, de so khop cau
nguoi dung nhap voi dia diem bang DO TUONG DONG COSINE (tour_cosine.py).

  - Moi ngay lich trinh trong du_lieu_train/tour_vn (tour_chuoi.py) da biet cac dia diem (clus). Tach mo ta ngay thanh cau;
    cau nao chua TEN cua 1 dia diem THUOC NGAY DO -> cau mo ta dia diem do (chi xet dia diem cua chinh ngay -> chinh xac).
  - Cau duoc CHE TEN dia diem ("[dia diem]") va bo ten tinh / thanh pho -> dung lam "cau hoi" mo phong cau nguoi dung
    (mo hinh phai hieu NOI DUNG, khong khop ten).
  - Chia theo NHOM TOUR gan trung (cung cach voi tour_train.py): 70% train / 10% val / 20% test (seed 0).
    TAI LIEU cua moi dia diem CHI ghep tu cau cua tour TRAIN (ten + nhom + toi da 12 cau); cau hoi danh gia lay tu tour
    VAL / TEST -> khong ro ri.

Ket qua: du_lieu_train/tour_vn/tai_lieu_dia_diem.jsonl  ({clus, ten, nhom, vung, tai_lieu, so_cau_train})
         du_lieu_train/tour_vn/cau_hoi.jsonl            ({clus, cau_che, cau_goc, tap: train|val|test, nhom_tour})

CHAY (tu thu muc tripbuilder):
    python train/huong2_cosine/tour_tai_lieu.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import glob
import json
import os
import re
import unicodedata
from collections import defaultdict

import numpy as np
import pandas as pd

from tour_chuoi import chuan, bo_dau, VUNG, TINH_63

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # thu muc goc tripbuilder
TEN_BO = os.environ.get("TEN_BO_TOUR", "tour_vn")   # vd TEN_BO_TOUR=tour_vn2 (ban co tour moi, khong ghi de tour_vn)
D = os.path.join(HERE, "du_lieu_train", TEN_BO)
TOI_DA_CAU = 12
TU_VUNG = sorted({chuan(v) for v in VUNG} | {chuan(x) for x in TINH_63} |
                 {"hội an", "đà nẵng", "huế", "nha trang", "đà lạt", "phú quốc", "sa pa", "sapa", "hạ long", "hà nội",
                  "sài gòn", "ninh bình", "quy nhơn", "côn đảo", "cần thơ"}, key=len, reverse=True)


def tach_cau(s):
    s = re.sub(r"\s+", " ", s.replace("\n", ". "))
    return [c.strip(" .;-–•") for c in re.split(r"(?<=[.!?;])\s+|\s+[-–•]\s+", s) if len(c.strip()) >= 25]


def che(cau_chuan, ten):
    x = (" " + cau_chuan + " ").replace(" " + ten + " ", " [địa điểm] ")
    for v in TU_VUNG:
        x = x.replace(" " + v + " ", " ")
    return " ".join(x.split())


def nhom_tap(nhom_tour):
    h = int(np.random.default_rng(int(nhom_tour) * 7919 + 0).integers(0, 10))     # co dinh theo nhom
    return "train" if h < 7 else "val" if h < 8 else "test"


def main():
    dd = pd.read_csv(os.path.join(D, f"{TEN_BO}-dia-diem.csv"), encoding="utf-8-sig").set_index("clus")
    lg = pd.read_csv(os.path.join(D, f"{TEN_BO}-luot-ghe.csv"), encoding="utf-8-sig")
    N = pd.read_csv(os.path.join(D, f"{TEN_BO}-ngay.csv"), encoding="utf-8-sig")
    poi_ngay = lg.groupby("trail_id")["clus"].apply(list)
    tour = {}
    for f in glob.glob(os.path.join(HERE, "data_tour", "*", "*.json")):
        t = json.load(open(f, encoding="utf-8"))
        tour[t["url"]] = t
    cau_hoi, cau_train = [], defaultdict(list)
    for r in N.itertuples():
        t = tour.get(r.url)
        if t is None or r.trail_id not in poi_ngay.index:
            continue
        nd = [x for x in t["ngay"] if x["ngay"] == r.ngay]
        if not nd:
            continue
        tap = nhom_tap(r.nhom_tour)
        for c in tach_cau(nd[0]["mo_ta"]):
            cc = chuan(c)
            for clus in dict.fromkeys(poi_ngay[r.trail_id]):
                ten = dd.at[clus, "ten"]
                if f" {ten} " in f" {cc} ":
                    cau_che = che(cc, ten)
                    if len(cau_che.split()) < 6:
                        continue
                    cau_hoi.append(dict(clus=int(clus), cau_che=cau_che, cau_goc=c[:400], tap=tap,
                                        nhom_tour=int(r.nhom_tour)))
                    if tap == "train":
                        cau_train[int(clus)].append(c[:400])
    # tai lieu: ten + nhom + vung + cac cau train (bo trung, uu tien cau dai vua phai)
    tl = []
    for clus, r in dd.iterrows():
        ds = list(dict.fromkeys(cau_train.get(int(clus), [])))
        ds = sorted(ds, key=lambda x: abs(len(x) - 180))[:TOI_DA_CAU]
        tai_lieu = f"{r['ten']}. Loại: {r['nhom']}. Vùng: {r['vung'] if isinstance(r['vung'], str) else ''}. " + " ".join(ds)
        tl.append(dict(clus=int(clus), ten=r["ten"], nhom=r["nhom"], vung=r["vung"] if isinstance(r["vung"], str) else "",
                       tai_lieu=tai_lieu, so_cau_train=len(ds)))
    with open(os.path.join(D, "tai_lieu_dia_diem.jsonl"), "w", encoding="utf-8") as fo:
        for x in tl:
            fo.write(json.dumps(x, ensure_ascii=False) + "\n")
    with open(os.path.join(D, "cau_hoi.jsonl"), "w", encoding="utf-8") as fo:
        for x in cau_hoi:
            fo.write(json.dumps(x, ensure_ascii=False) + "\n")
    q = pd.DataFrame(cau_hoi)
    print(f"cau mo ta dia diem: {len(q)} | theo tap: {q['tap'].value_counts().to_dict()} | "
          f"dia diem co >=1 cau train: {sum(x['so_cau_train'] > 0 for x in tl)}/{len(tl)}")
    print("vi du:")
    for x in q[q.tap == "test"].sample(5, random_state=1).itertuples():
        print(f"  [{dd.at[x.clus, 'ten']}] {x.cau_che[:160]}")


if __name__ == "__main__":
    main()

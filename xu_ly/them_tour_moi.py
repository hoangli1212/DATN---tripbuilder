# -*- coding: utf-8 -*-
"""
THEM HANH TRINH TU TOUR MOI THU THAP (data_tour/<nguon>/*.json lay sau moc thoi gian) VAO TAP HUAN LUYEN A,
KHONG dung lai pipeline day du (tao_du_lieu_toan_quoc.py dung lai se doi ma dia diem va chia lai A/B/C).

1. Loc tour trong nuoc (tour_chuoi.trong_nuoc).
2. Moi ngay: tim ten dia diem cua DANH MUC HIEN CO (data_vn/toan_quoc/dia_diem_day_du.csv: ten, ten_khac, ov_ten),
   khop cum dai nhat truoc, co dau va khong dau (tour tieng Anh); vung cua ngay = vung duoc nhieu ten CHI CO 1 VI TRI
   nhat; ten trung nhieu noi -> diem thuoc vung cua ngay; bo diem ngoai vung; giu thu tu xuat hien, bo lap.
3. Ngay co >= 2 diem -> 1 hanh trinh (nguon "tour", gio gia lap 08:00 + 90 phut x vi tri nhu bo goc).
4. CHONG RO RI: tour moi co tap dia diem trung >= 0,6 (Jaccard, nhu quy tac gom nhom tour cua tour_chuoi.py) voi MOT tour
   bat ky thuoc B hoac C (khong xet cong ty - chat hon bo goc) -> BO. Con lai: gom nhom gan trung trong tour moi, tap = A.
5. Kiem tra bo trich: chay tren tour DA CO trong bo du lieu, so voi chuoi pipeline goc (ti le diem trung).
Ra: du_lieu_train/toan_quoc/them/hanh_trinh_them.csv, luot_ghe_them.csv, thong_ke_them.json
CHAY (tu thu muc tripbuilder): python xu_ly/them_tour_moi.py <moc_unix_giay>
"""
import glob
import json
import os
import re
import sys
from collections import Counter

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "xu_ly"))
from tour_chuoi import bo_dau, chuan, trong_nuoc  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TRAIN = os.path.join(HERE, "du_lieu_train", "toan_quoc")
RA = os.path.join(TRAIN, "them")
TU_CHUNG = {"cho dem", "bai bien", "nha tho", "cho", "bao tang", "cong vien", "pho di bo", "nha hang", "khach san",
            "trung tam", "san bay", "ben tau", "nha ga", "cang", "quang truong"}


def tu_dien_ten(dd):
    """bien the ten (khong dau, >= 2 am tiet) -> [ma_dd]."""
    m = {}
    for r in dd.itertuples():
        ten = [r.ten] + [x for x in str(r.ten_khac).split(" | ") if x and x != "nan"] + \
              ([r.ov_ten] if isinstance(r.ov_ten, str) else [])
        for t in ten:
            k = bo_dau(chuan(t))
            if len(k.split()) >= 2 and len(k) >= 6 and k not in TU_CHUNG:
                m.setdefault(k, set()).add(int(r.ma_dd))
    return {k: sorted(v) for k, v in m.items()}


def tim(text, td, toi_da=8):
    """khop cum dai nhat truoc (2..8 am tiet), trai -> phai; tra ve [(vi_tri, ten)]."""
    am = bo_dau(chuan(text)).split()
    i, kq = 0, []
    while i < len(am):
        for n in range(min(toi_da, len(am) - i), 1, -1):
            k = " ".join(am[i:i + n])
            if k in td:
                kq.append((i, k))
                i += n
                break
        else:
            i += 1
    return kq


def chuoi_ngay(ngay, td, vung_cua_dd):
    ten = tim(ngay["tieu_de"] + " . " + ngay["mo_ta"], td)
    if not ten:
        return None, []
    phieu = Counter(vung_cua_dd[td[k][0]] for _, k in ten if len(td[k]) == 1)
    if not phieu:
        return None, []
    v = phieu.most_common(1)[0][0]
    ds = []
    for _, k in ten:
        trong = [x for x in td[k] if vung_cua_dd[x] == v]
        if len(trong) == 1 and trong[0] not in ds:
            ds.append(trong[0])
    return v, ds


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def main():
    moc = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig")
    td = tu_dien_ten(dd)
    vung_cua_dd = dict(zip(dd.ma_dd, dd.vung))
    ht = pd.read_csv(os.path.join(TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig")
    lg = pd.read_csv(os.path.join(TRAIN, "luot_ghe.csv"), encoding="utf-8-sig")
    tour_ht = ht[ht.nguon == "tour"]
    url_cu = set(tour_ht.url.dropna())
    # ---- 5. kiem tra bo trich tren tour da co: chuoi trich lai so voi chuoi goc (cung url + ngay)
    lg_t = lg[lg.trail_id.isin(tour_ht.trail_id)].groupby("trail_id").ma_dd.apply(list)
    goc = {(r.url, str(r.ngay_thu)): lg_t.get(r.trail_id, []) for r in tour_ht.itertuples()}
    tep_cu = [f for f in glob.glob(os.path.join(HERE, "data_tour", "*", "*.json")) if os.path.getmtime(f) < moc]
    rng = np.random.default_rng(0)
    mau = rng.choice(len(tep_cu), size=min(400, len(tep_cu)), replace=False)
    trung, tong_goc, tong_moi = 0, 0, 0
    for i in mau:
        t = json.load(open(tep_cu[i], encoding="utf-8"))
        if t["url"] not in url_cu:
            continue
        for n in t["ngay"]:
            g = goc.get((t["url"], n["ngay"]))
            if not g:
                continue
            _, ds = chuoi_ngay(n, td, vung_cua_dd)
            trung += len(set(g) & set(ds))
            tong_goc += len(set(g))
            tong_moi += len(set(ds))
    kiem = dict(diem_goc=tong_goc, diem_trich_lai=tong_moi, diem_trung=trung,
                do_phu=round(trung / max(tong_goc, 1), 3), do_chinh_xac=round(trung / max(tong_moi, 1), 3))
    print("kiem tra tren tour da co:", kiem)
    # ---- 1-3. tour moi
    tep = [f for f in glob.glob(os.path.join(HERE, "data_tour", "*", "*.json")) if os.path.getmtime(f) >= moc]
    tours, bo_nuoc_ngoai = [], 0
    for f in tep:
        t = json.load(open(f, encoding="utf-8"))
        if t["url"] in url_cu:
            continue
        if not trong_nuoc(t):
            bo_nuoc_ngoai += 1
            continue
        ngay = []
        for n in t["ngay"]:
            v, ds = chuoi_ngay(n, td, vung_cua_dd)
            if len(ds) >= 2:
                ngay.append(dict(ngay=n["ngay"], vung=v, diem=ds))
        if ngay:
            tours.append(dict(url=t["url"], cong_ty=t["nguon"], ngay=ngay, tap_dd=set(x for n in ngay for x in n["diem"])))
    print(f"tep moi {len(tep)}, bo nuoc ngoai {bo_nuoc_ngoai}, tour co >= 1 ngay hop le {len(tours)}")
    # ---- 4. chong ro ri voi B / C
    tap_tour_cu = tour_ht.merge(lg[["trail_id", "ma_dd"]], on="trail_id").groupby(["url", "tap"]).ma_dd.apply(set).reset_index()
    bc = [s for s, tp in zip(tap_tour_cu.ma_dd, tap_tour_cu.tap) if tp in ("B", "C")]
    giu, bo_ro_ri = [], 0
    for t in tours:
        if any(jaccard(t["tap_dd"], s) >= 0.6 for s in bc if s & t["tap_dd"]):
            bo_ro_ri += 1
        else:
            giu.append(t)
    # nhom gan trung trong tour moi (cung cong ty, Jaccard >= 0,6)
    cha = list(range(len(giu)))

    def goc_(i):
        while cha[i] != i:
            cha[i] = cha[cha[i]]
            i = cha[i]
        return i
    for a in range(len(giu)):
        for b in range(a + 1, len(giu)):
            if giu[a]["cong_ty"] == giu[b]["cong_ty"] and jaccard(giu[a]["tap_dd"], giu[b]["tap_dd"]) >= 0.6:
                cha[goc_(b)] = goc_(a)
    # ---- ghi
    id0 = int(ht.trail_id.max()) + 1
    H, L = [], []
    for i, t in enumerate(giu):
        nh = f"tour:moi_{goc_(i)}"
        for n in t["ngay"]:
            tid = id0 + len(H)
            H.append(dict(trail_id=tid, nguon="tour", nhom=nh, nguoi_dung=nh, cong_ty=t["cong_ty"], url=t["url"],
                          ngay_thu=n["ngay"], trail_goc=-1, vung=n["vung"], so_diem=len(n["diem"]), ngay_that="", tap="A"))
            t0 = pd.Timestamp("2023-08-27 08:00:00")
            for k, x in enumerate(n["diem"]):
                L.append(dict(trail_id=tid, thu_tu=k, ma_dd=x, t_dau=t0 + pd.Timedelta(minutes=90 * k),
                              t_cuoi=t0 + pd.Timedelta(minutes=90 * k + 60), so_anh=1))
    os.makedirs(RA, exist_ok=True)
    H, L = pd.DataFrame(H), pd.DataFrame(L)
    H.to_csv(os.path.join(RA, "hanh_trinh_them.csv"), index=False, encoding="utf-8-sig")
    L.to_csv(os.path.join(RA, "luot_ghe_them.csv"), index=False, encoding="utf-8-sig")
    tk = dict(moc=moc, tep_moi=len(tep), bo_nuoc_ngoai=bo_nuoc_ngoai, tour_hop_le=len(tours), bo_vi_trung_B_C=bo_ro_ri,
              tour_giu=len(giu), nhom_moi=len({goc_(i) for i in range(len(giu))}), hanh_trinh_them=len(H),
              luot_ghe_them=len(L), theo_cong_ty=H.cong_ty.value_counts().to_dict() if len(H) else {},
              kiem_tra_bo_trich=kiem)
    json.dump(tk, open(os.path.join(RA, "thong_ke_them.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(tk, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

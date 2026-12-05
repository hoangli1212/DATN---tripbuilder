# -*- coding: utf-8 -*-
"""
HOAN THIEN BO DU LIEU TOAN QUOC (chay SAU tao_du_lieu_toan_quoc.py va cac script thu_thap/*_toan_quoc.py, khi_hau_vung.py):
  - dia_diem_day_du.csv : dia_diem.csv + thuoc tinh OSM (gio mo cua, thu phi, website) + co bai Wikipedia + do pho bien
  - kiem tra toan ven (ma_dd / trail_id hop le, khong ro ri nhom giua cac tap, toa do trong Viet Nam)
  - thong_ke_day_du.json + in bang tom tat cho README
CHAY (tu thu muc tripbuilder):  python xu_ly/hoan_thien_toan_quoc.py
"""
import glob
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)


def doc(ten):
    # hanh trinh / luot ghe nam o du_lieu_train/toan_quoc, file khac o data_vn/toan_quoc
    return pd.read_csv(os.path.join(TQ_TRAIN if os.path.exists(os.path.join(TQ_TRAIN, ten)) else TQ, ten), encoding="utf-8-sig")


def main():
    dd, vg, ht, lg = doc("dia_diem.csv"), doc("vung.csv"), doc("hanh_trinh.csv"), doc("luot_ghe.csv")
    loi = []
    # ---------------- kiem tra toan ven
    if not lg.ma_dd.isin(dd.ma_dd).all():
        loi.append("luot_ghe co ma_dd khong ton tai")
    if not lg.trail_id.isin(ht.trail_id).all():
        loi.append("luot_ghe co trail_id khong ton tai")
    if ht.groupby("nhom").tap.nunique().max() > 1:
        loi.append("RO RI: 1 nhom nam o nhieu tap")
    if not (dd.latitude.between(8.3, 23.5) & dd.longitude.between(102.1, 109.6)).all():
        loi.append("toa do ngoai Viet Nam")
    if dd.duplicated(["ten", "vung"]).any():
        loi.append("trung ten trong cung vung: " + ", ".join(dd[dd.duplicated(["ten", "vung"], keep=False)].ten.unique()[:10]))
    if lg.duplicated(["trail_id", "thu_tu"]).any():
        loi.append("trung thu tu trong hanh trinh")
    # ---------------- ghep thuoc tinh: OSM / Wikipedia gan lai ma_dd theo (ten bo dau, vung) - duy nhat trong vung,
    # khong doi khi dung lai dia_diem.csv (ma_dd thi doi) -> khong phai goi lai Overpass / Wikipedia
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tao_du_lieu_toan_quoc import bo_dau
    khoa = {(bo_dau(t), v): m for t, v, m in zip(dd.ten, dd.vung, dd.ma_dd)}

    def gan_lai(x, ten_tep):
        """gan lai ma_dd; GHI LAI TEP DAY DU (dong khong khop -> ma_dd = -1, KHONG xoa: lan dung bo sau con dung de
        xac nhan dia diem) va tra ve cac dong khop de ghep."""
        x = x.copy()
        x["ma_dd"] = [khoa.get((bo_dau(t), v), -1) for t, v in zip(x.ten, x.vung)]
        x["ma_dd"] = x.ma_dd.astype(int)
        f = os.path.join(TQ, ten_tep)
        if ten_tep.endswith(".jsonl"):
            x.to_json(f, orient="records", lines=True, force_ascii=False)
        else:
            x.to_csv(f, index=False, encoding="utf-8-sig")
        mat = int((x.ma_dd < 0).sum())
        if mat:
            print(f"  {ten_tep}: {mat} dong khong khop dia diem hien tai (da gop / loai) -> giu trong tep, khong ghep")
        return x[x.ma_dd >= 0]

    day = dd.copy()
    f = os.path.join(TQ, "dia_diem_osm.csv")
    if os.path.exists(f):
        o = pd.read_csv(f, encoding="utf-8-sig", dtype=str).fillna("")
        o = gan_lai(o, "dia_diem_osm.csv").drop_duplicates("ma_dd")
        day = day.merge(o[["ma_dd", "osm", "opening_hours", "mo", "dong", "nghi", "nghi_trua", "fee", "website"]]
                        .rename(columns={"mo": "gio_mo_osm", "dong": "gio_dong_osm", "nghi": "ngay_nghi_osm",
                                         "nghi_trua": "nghi_trua_osm", "fee": "thu_phi_osm"}), on="ma_dd", how="left")
    f = os.path.join(TQ, "wikipedia_dia_diem.jsonl")
    if os.path.exists(f):
        w = gan_lai(pd.read_json(f, lines=True), "wikipedia_dia_diem.jsonl").drop_duplicates(["ma_dd", "trang"])
        day["co_wiki_vi"] = day.ma_dd.isin(w[w.trang == "vi"].ma_dd)
        day["co_wiki_en"] = day.ma_dd.isin(w[w.trang == "en"].ma_dd)
        day["do_dai_wiki"] = day.ma_dd.map(w.groupby("ma_dd").noi_dung.apply(lambda s: int(s.str.len().sum()))).fillna(0).astype(int)
    f = os.path.join(TQ, "dia_diem_overture.csv")
    if os.path.exists(f):
        ov = gan_lai(pd.read_csv(f, encoding="utf-8-sig"), "dia_diem_overture.csv").drop_duplicates("ma_dd")
        day = day.merge(ov.drop(columns=["ten", "vung"]), on="ma_dd", how="left")
    f = os.path.join(TQ, "dia_diem_lam_giau.csv")
    if os.path.exists(f):
        lgu = gan_lai(pd.read_csv(f, encoding="utf-8-sig"), "dia_diem_lam_giau.csv").drop_duplicates("ma_dd")
        day = day.merge(lgu.drop(columns=["ten", "vung"]), on="ma_dd", how="left")
    q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    day["so_cau_mo_ta"] = day.ma_dd.map(q.groupby("ma_dd").size()).fillna(0).astype(int)
    # do pho bien chuan hoa trong vung (chi tu tap A -> dung lam dac trung khong ro ri)
    A = lg[lg.trail_id.isin(ht.trail_id[ht.tap == "A"])]
    day["so_luot_tap_A"] = day.ma_dd.map(A.groupby("ma_dd").size()).fillna(0).astype(int)
    day = day.fillna({"osm": "", "opening_hours": "", "gio_mo_osm": "", "gio_dong_osm": "", "ngay_nghi_osm": "",
                      "nghi_trua_osm": "", "thu_phi_osm": "", "website": ""})
    from gop_gia_gio import gop_gia_gio
    day = gop_gia_gio(day, bo_dau)
    day.to_csv(os.path.join(TQ, "dia_diem_day_du.csv"), index=False, encoding="utf-8-sig")
    # ---------------- thong ke
    h2 = ht[ht.so_diem >= 2]
    tk = json.load(open(os.path.join(TQ, "thong_ke.json"), encoding="utf-8"))
    tk.update(dict(
        loi_toan_ven=loi or "khong co",
        dia_diem_co_osm=int(day.osm.ne("").sum()) if "osm" in day else 0,
        dia_diem_co_gio_mo_cua_osm=int(day.gio_mo_osm.ne("").sum()) if "gio_mo_osm" in day else 0,
        dia_diem_co_wiki_vi=int(day.get("co_wiki_vi", pd.Series(dtype=bool)).sum()),
        dia_diem_co_wiki_en=int(day.get("co_wiki_en", pd.Series(dtype=bool)).sum()),
        dia_diem_co_cau_mo_ta=int((day.so_cau_mo_ta > 0).sum()),
        vung_co_khi_hau=int(doc("khi_hau_vung_thang.csv").ma_vung.nunique()) if os.path.exists(os.path.join(TQ, "khi_hau_vung_thang.csv")) else 0,
        vung_co_osrm=len(glob.glob(os.path.join(TQ, "osrm", "*.npz"))),
        dia_diem_ghep_overture=int(day.get("ov_id", pd.Series(dtype=str)).notna().sum()),
        wikivoyage_vung=(lambda w: f"{len(w)} bai / {w.ma_vung.nunique()} vung")(
            pd.read_json(os.path.join(TQ, "wikivoyage_vung.jsonl"), lines=True))
        if os.path.exists(os.path.join(TQ, "wikivoyage_vung.jsonl")) else 0,
        chuyen_diem_theo_tap={t: int((g.so_diem - 1).sum()) for t, g in h2.groupby("tap")},
        diem_tb_moi_hanh_trinh=round(float(ht.so_diem.mean()), 2),
    ))
    json.dump(tk, open(os.path.join(TQ, "thong_ke_day_du.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=int)
    for k, v in tk.items():
        print(f"  {k:<30} {v}")
    bang = vg[["ten_vung", "so_dia_diem", "so_ngay_tour", "so_hanh_trinh_yfcc"]].sort_values("so_ngay_tour", ascending=False)
    print(bang.to_string(index=False))


if __name__ == "__main__":
    main()

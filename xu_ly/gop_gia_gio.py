# -*- coding: utf-8 -*-
"""
GIA VE / GIO MO CUA HOP NHAT cho dia diem bo toan quoc - MOI GIA TRI GHI NGUON, khong co nguon -> de trong (khong doan).
Uu tien:
  1. doi chieu tay 3 vung chinh (ung_dung/xac_minh_gia_gio.csv)
  2. tra web, nguon chinh thuc / don vi van hanh (data_vn/toan_quoc/gia_gio_tra_web.csv)
  3. tra web, nguon khac (bao, trang du lich)
  4. muc liet ke Wikivoyage (gia_gio_wikivoyage.csv; gio la chuoi goc; GIA chi nhan khi lastedit >= 2022)
  5. OpenStreetMap (gio_mo_osm ...)
Ghep ten: giong >= 0,85 (bo dau) hoac ten nay chua tron ten kia (>= 6 ky tu va >= 60% do dai, tranh 'Chua Bai Dinh Trang An' nhan gia 'Trang An'), cung vung.
Goi tu hoan_thien_toan_quoc.py.
"""
import difflib
import os

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
BA_VUNG = ("Đà Nẵng", "Hội An", "Huế")


def gop_gia_gio(day, bo_dau):
    def khop(ten, vung, bang, co_vung=True):
        a = bo_dau(ten)
        tot = None
        for _, r in bang.iterrows():
            if co_vung and r["vung"] != vung:
                continue
            b = bo_dau(r["ten"])
            ngan, dai = sorted((a, b), key=len)
            s = 1.0 if (len(ngan) >= 6 and ngan in dai and len(ngan) >= 0.6 * len(dai)) else difflib.SequenceMatcher(None, a, b).ratio()
            if s >= 0.85 and (tot is None or s > tot[0]):
                tot = (s, r)
        return tot[1] if tot is not None else None

    xm = pd.read_csv(os.path.join(HERE, "ung_dung", "xac_minh_gia_gio.csv"), encoding="utf-8", dtype=str).fillna("")
    tw = os.path.join(TQ, "gia_gio_tra_web.csv")
    t = pd.read_csv(tw, encoding="utf-8-sig", dtype=str).fillna("") if os.path.exists(tw) else pd.DataFrame(columns=["ten", "vung", "loai_nguon"])
    cth = t.loai_nguon.str.startswith("chinh_thuc") | t.loai_nguon.str.startswith("trang_don_vi")
    wv = os.path.join(TQ, "gia_gio_wikivoyage.csv")
    w = pd.read_csv(wv, encoding="utf-8-sig", dtype=str).fillna("") if os.path.exists(wv) else pd.DataFrame(columns=["ma_dd"])
    cot = ["gia_ve_vnd", "gia_ve_ghi_chu", "gia_ve_nguon", "gia_ve_url", "gio_mo", "gio_dong", "ngay_nghi", "gio_nguon"]
    out = {c: [] for c in cot}
    for r in day.itertuples():
        g = dict.fromkeys(cot, "")
        if r.vung in BA_VUNG:
            m = khop(r.ten, r.vung, xm, co_vung=False)
            if m is not None:
                if m.gia_ve != "" or m.loai_bo == "":
                    g.update(gia_ve_vnd=m.gia_ve or "0", gia_ve_ghi_chu=m.ghi_chu, gia_ve_nguon="doi_chieu_tay_3_vung",
                             gia_ve_url=m.nguon)
                if m.mo != "":
                    g.update(gio_mo=m.mo, gio_dong=m.dong, ngay_nghi=m.nghi, gio_nguon="doi_chieu_tay_3_vung")
        for ten_n, bang in (("tra_web_chinh_thuc", t[cth]), ("tra_web_khac", t[~cth])):
            if g["gia_ve_vnd"] != "" and g["gio_mo"] != "":
                break
            m = khop(r.ten, r.vung, bang)
            if m is None:
                continue
            if g["gia_ve_vnd"] == "" and m.gia_nguoi_lon_vnd != "":
                g.update(gia_ve_vnd=m.gia_nguoi_lon_vnd, gia_ve_ghi_chu=m.gia_ghi_chu,
                         gia_ve_nguon=f"{ten_n} ({m.loai_nguon}; {m.ngay_nguon})", gia_ve_url=m.nguon_url)
            if g["gio_mo"] == "" and m.gio_mo != "":
                g.update(gio_mo=m.gio_mo, gio_dong=m.gio_dong, ngay_nghi=m.ngay_nghi, gio_nguon=f"{ten_n} ({m.loai_nguon})")
        x = w[w.ma_dd == str(r.ma_dd)] if len(w) else w
        if len(x):
            x = x.iloc[0]
            moi = x.lastedit[:4].isdigit() and int(x.lastedit[:4]) >= 2022     # gia cu hon 2022 de lech -> khong dung
            if g["gia_ve_vnd"] == "" and moi and (x.gia_vnd_toi_thieu != "" or x.mien_phi == "True"):
                g.update(gia_ve_vnd="0" if x.mien_phi == "True" else x.gia_vnd_toi_thieu, gia_ve_ghi_chu=x.gia_wikivoyage,
                         gia_ve_nguon=f"wikivoyage (lastedit {x.lastedit})", gia_ve_url=x.nguon)
            if g["gio_mo"] == "" and x.gio_wikivoyage != "":
                g.update(gio_mo=x.gio_wikivoyage, gio_nguon=f"wikivoyage (lastedit {x.lastedit}; chuoi goc)")
        gm = str(getattr(r, "gio_mo_osm", "") or "")
        if g["gio_mo"] == "" and gm not in ("", "nan"):
            g.update(gio_mo=gm, gio_dong=r.gio_dong_osm, ngay_nghi=r.ngay_nghi_osm, gio_nguon="osm")
        for k in cot:
            out[k].append(g[k])
    for k, v in out.items():
        day[k] = v
    print(f"  gia ve co nguon: {sum(x != '' for x in out['gia_ve_vnd'])} dia diem | gio mo cua co nguon: "
          f"{sum(x != '' for x in out['gio_mo'])} dia diem")
    return day

# -*- coding: utf-8 -*-
"""
MA TRAN DUONG BO OSRM THEO TOA DO CUA APP (ung_dung/dia_diem_app_toan_quoc.csv) cho 30 vung moi.

Ma tran data_vn/toan_quoc/osrm/<vung>.npz (osrm_toan_quoc.py) tinh tren toa do GOC cua bo du lieu; diem app da SUA
toa do (ra soat Wikidata / OSM / 2 nguon) khong co trong do -> bo lap lich dung chim bay x he so vong. File nay tinh
lai bang dung toa do app + vi tri khach san cua vung (chi_phi_vn / chi_phi_vung_them: khach_san_lat, khach_san_lon)
-> chang tu / ve khach san cung theo duong that. Toa do da sua thu cong (truong lat_lon trong
ung_dung/sua_du_lieu_toan_quoc.csv) duoc ap truoc khi tinh (05/12/2026). Cung may chu, ham va nhip goi voi osrm_toan_quoc.py.
3 vung cu (Da Nang - Hoi An, Hue) giu ma tran cu (ung_dung/du_lieu_osrm.npz) -> ket qua da danh gia khong doi.
Ra: data_vn/toan_quoc/osrm_app/<vung>.npz (ten, lat, lon, km, phut, bat_m, ngay_lay)
CHAY (tu thu muc tripbuilder):  python thu_thap/osrm_app.py [--lam-lai]   (mac dinh bo qua vung da co va khong doi toa do;
vung co diem doi toa do: chi thay hang / cot cua diem do, cap diem khong doi giu so cu - xem gop_cu; --lam-lai: tinh moi het)
"""
import argparse
import datetime as dt
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from osrm_toan_quoc import ma_tran  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
RA = os.path.join(GOC, "data_vn", "toan_quoc", "osrm_app")
VUNG_CU = ("da_nang_hoi_an", "hue")


def main(lam_lai=False):
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8")[["vung", "ten", "lat", "lon"]]
    # DIEM THEM TINH (data_vn/toan_quoc/dia_diem_them_tinh.csv) cung vao ma tran vung cua no - vd vung them tay khe_sanh
    # 02/12/2026 chi co diem o day (bo lap lich tra ma tran theo TOA DO nen diem nao co trong npz deu dung duoc)
    f_tinh = os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_them_tinh.csv")
    if os.path.exists(f_tinh):
        app = pd.concat([app, pd.read_csv(f_tinh, encoding="utf-8")[["vung", "ten", "lat", "lon"]]], ignore_index=True)
    # TOA DO DA SUA THU CONG (ung_dung/sua_du_lieu_toan_quoc.csv, truong lat_lon - ap_sua_du_lieu cua lap_lich_vn ap khi
    # khoi dong): ma tran tinh tren toa do SAU sua, khop dung khoa (lat, lon) bo lap lich tra (05/12/2026)
    f_sua = os.path.join(UD, "sua_du_lieu_toan_quoc.csv")
    if os.path.exists(f_sua) and os.environ.get("SUA_DU_LIEU", "1") != "0":
        s = pd.read_csv(f_sua, encoding="utf-8", dtype=str).fillna("")
        for x in s[s.truong == "lat_lon"].itertuples():
            m = (app.vung == x.vung) & (app.ten == x.ten)
            if m.any():
                app.loc[m, ["lat", "lon"]] = [float(g) for g in x.gia_tri.split(";")]
    cp = pd.concat([pd.read_csv(os.path.join(UD, f), encoding="utf-8") for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")
                    if os.path.exists(os.path.join(UD, f))]).drop_duplicates("vung").set_index("vung")
    os.makedirs(RA, exist_ok=True)
    for v, g in app[~app.vung.isin(VUNG_CU)].groupby("vung"):
        ten = list(g.ten) + ["__khach_san__"]
        lat = np.r_[g.lat.to_numpy(float), float(cp.at[v, "khach_san_lat"])]
        lon = np.r_[g.lon.to_numpy(float), float(cp.at[v, "khach_san_lon"])]
        f = os.path.join(RA, f"{v}.npz")
        cu = dict(np.load(f)) if os.path.exists(f) and not lam_lai else None
        if cu is not None and len(cu["lat"]) == len(lat) and np.allclose(cu["lat"], lat) and np.allclose(cu["lon"], lon):
            continue                                      # toa do khong doi -> khong goi lai may chu
        km, phut, bat = ma_tran(lat, lon)
        km, phut, bat, doi = gop_cu(cu, ten, lat, lon, km, phut, bat)
        np.savez(f, ten=np.array(ten), lat=lat, lon=lon, km=km, phut=phut, bat_m=bat,
                 ngay_lay=np.array(dt.date.today().isoformat() if doi is None else str(cu["ngay_lay"])),
                 ngay_lay_diem_doi=np.array(dt.date.today().isoformat() if doi is not None else ""))
        print(f"{v}: {len(ten)} diem, thieu tuyen {int(np.isnan(km).sum())} o, bat > 1 km {int((bat > 1000).sum())}"
              + (f", chi thay {len(doi)} diem doi toa do" if doi is not None else ""), flush=True)


def gop_cu(cu, ten, lat, lon, km, phut, bat):
    """GIU MA TRAN CU cho cap diem KHONG doi toa do (05/12/2026): tinh lai ca vung theo ban do OSM moi lam doi ca quang
    duong giua cac diem khong sua (Ha Noi: 393 cap lech > 0,5 km) -> lich cu thay doi du toa do khong doi. Cung danh
    sach ten -> chi lay hang / cot moi cua diem doi toa do; khac danh sach (them / bot diem) -> dung ma tran moi.
    -> (km, phut, bat, chi so diem doi | None)."""
    if cu is None or list(cu["ten"]) != list(ten):
        return km, phut, bat, None
    doi = [i for i in range(len(ten)) if not np.allclose([cu["lat"][i], cu["lon"][i]], [lat[i], lon[i]])]
    k2, p2, b2 = cu["km"].copy(), cu["phut"].copy(), cu["bat_m"].copy()
    k2[doi, :], k2[:, doi] = km[doi, :], km[:, doi]
    p2[doi, :], p2[:, doi] = phut[doi, :], phut[:, doi]
    b2[doi] = bat[doi]
    return k2, p2, b2, doi


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lam-lai", action="store_true")
    main(ap.parse_args().lam_lai)

# -*- coding: utf-8 -*-
"""
KHI HAU THEO THANG CHO 33 VUNG CUA BO DU LIEU TOAN QUOC (cung chi so voi khi_hau_open_meteo.py cua 3 vung).

Nguon: Open-Meteo Historical Weather API (tai phan tich ERA5 / ERA5-Land), 2015-01-01 .. 2024-12-31, du lieu ngay tai
TAM VUNG (data_vn/toan_quoc/vung.csv). Them toc do gio lon nhat (bien / dao) va so gio nang khong co (ERA5 khong co).
Ra:
  data_vn/toan_quoc/khi_hau_ngay/<ma_vung>.csv  du lieu ngay goc
  data_vn/toan_quoc/khi_hau_vung_thang.csv     moi (vung, thang): mua_tb_mm, ngay_mua_lon (>= 20 mm), ngay_mua_rat_lon
      (>= 50 mm), tmax_tb, tmin_tb, ngay_nang_nong (Tmax >= 35 C), ngay_cam_giac_40, ngay_ret (Tmin <= 15 C, ret dam
      theo KTTV), gio_tb_max (km/h), ngay_gio_manh (>= 39 km/h, cap 6)
CHAY (tu thu muc tripbuilder):  python thu_thap/khi_hau_vung.py      (bo qua vung da tai)
"""
import os
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")


def tai(la, lo):
    for lan in range(4):
        try:
            r = requests.get("https://archive-api.open-meteo.com/v1/archive", timeout=120, params=dict(
                latitude=la, longitude=lo, start_date="2015-01-01", end_date="2024-12-31", timezone="Asia/Bangkok",
                daily="precipitation_sum,temperature_2m_max,temperature_2m_min,apparent_temperature_max,wind_speed_10m_max"))
            if r.status_code == 429:
                time.sleep(60 * (lan + 1))
                continue
            r.raise_for_status()
            return pd.DataFrame(r.json()["daily"])
        except requests.RequestException as e:
            print("   loi:", e, flush=True)
            time.sleep(20)
    raise RuntimeError("khong tai duoc")


def main():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    # VUNG THEM TAY cua app (co trong ung_dung/chi_phi_vung_them.csv nhung khong co trong vung.csv, vd khe_sanh
    # 02/12/2026): lay khi hau tai VI TRI KHACH SAN trung tam vung
    f_cp = os.path.join(GOC, "ung_dung", "chi_phi_vung_them.csv")
    if os.path.exists(f_cp):
        cp = pd.read_csv(f_cp, encoding="utf-8")
        tay = cp[~cp.vung.isin(vg.ma_vung)]
        vg = pd.concat([vg, pd.DataFrame(dict(ma_vung=tay.vung, ten_vung=tay.ten_vung, lat=tay.khach_san_lat,
                                              lon=tay.khach_san_lon))], ignore_index=True)
    os.makedirs(os.path.join(TQ, "khi_hau_ngay"), exist_ok=True)
    ra = []
    for v in vg.itertuples():
        f = os.path.join(TQ, "khi_hau_ngay", f"{v.ma_vung}.csv")
        if not os.path.exists(f):
            tai(v.lat, v.lon).to_csv(f, index=False)
            print(v.ten_vung, "tai xong", flush=True)
            time.sleep(3)
        d = pd.read_csv(f)
        d["time"] = pd.to_datetime(d["time"])
        d["thang"], d["nam"] = d.time.dt.month, d.time.dt.year
        g = d.groupby("thang")
        t = pd.DataFrame(dict(
            mua_tb_mm=d.groupby(["nam", "thang"]).precipitation_sum.sum().groupby("thang").mean().round(0),
            ngay_mua_lon=g.precipitation_sum.apply(lambda x: (x >= 20).mean()).round(3),
            ngay_mua_rat_lon=g.precipitation_sum.apply(lambda x: (x >= 50).mean()).round(3),
            tmax_tb=g.temperature_2m_max.mean().round(1), tmin_tb=g.temperature_2m_min.mean().round(1),
            ngay_nang_nong=g.temperature_2m_max.apply(lambda x: (x >= 35).mean()).round(3),
            ngay_cam_giac_40=g.apparent_temperature_max.apply(lambda x: (x >= 40).mean()).round(3),
            ngay_ret=g.temperature_2m_min.apply(lambda x: (x <= 15).mean()).round(3),
            gio_tb_max=g.wind_speed_10m_max.mean().round(1),
            ngay_gio_manh=g.wind_speed_10m_max.apply(lambda x: (x >= 39).mean()).round(3))).reset_index()
        t.insert(0, "ten_vung", v.ten_vung)
        t.insert(0, "ma_vung", v.ma_vung)
        ra.append(t)
    df = pd.concat(ra)
    df["nguon"] = "Open-Meteo Historical Weather API (ERA5), 2015-2024, tam vung"
    df.to_csv(os.path.join(TQ, "khi_hau_vung_thang.csv"), index=False, encoding="utf-8-sig")
    print(len(df), "dong")


if __name__ == "__main__":
    main()

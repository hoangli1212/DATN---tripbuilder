# -*- coding: utf-8 -*-
"""
KHI HAU THAT THEO THANG (thay cho THANG_MUA_MUA / THANG_NANG dat tay trong lap_lich_vn.py).

Nguon: Open-Meteo Historical Weather API (tai phan tich ERA5 / ERA5-Land, luoi ~10-25 km), 2015-01-01 .. 2024-12-31,
du lieu ngay: precipitation_sum, temperature_2m_max, apparent_temperature_max (gio dia phuong Asia/Bangkok = UTC+7).
Diem: Da Nang (khach san trung tam vung), Hoi An (pho co), Hue (khach san trung tam vung).
Ra: ung_dung/khi_hau_thang.csv, moi (diem, thang):
  mua_tb_mm        luong mua thang trung binh
  ngay_mua_lon     ty le ngay mua >= 20 mm  (mua to theo cach phan cap cua KTTV: 16-50 mm/24h la mua to)
  ngay_mua_rat_lon ty le ngay mua >= 50 mm  (mua rat to: > 50 mm/24h)
  tmax_tb          nhiet do cao nhat ngay trung binh
  ngay_nang_nong   ty le ngay Tmax >= 35 C  (dinh nghia 'nang nong' cua Trung tam Du bao KTTV quoc gia)
  ngay_cam_giac_40 ty le ngay nhiet do cam nhan cao nhat >= 40 C
CHAY: python khi_hau_open_meteo.py
"""
import os
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIEM = {"da_nang": (16.0615, 108.2440), "hoi_an": (15.8770, 108.3260), "hue": (16.4670, 107.5960)}


def main():
    ra = []
    for ten, (la, lo) in DIEM.items():
        r = requests.get("https://archive-api.open-meteo.com/v1/archive", timeout=120, params=dict(
            latitude=la, longitude=lo, start_date="2015-01-01", end_date="2024-12-31", timezone="Asia/Bangkok",
            daily="precipitation_sum,temperature_2m_max,apparent_temperature_max"))
        r.raise_for_status()
        d = pd.DataFrame(r.json()["daily"])
        d["time"] = pd.to_datetime(d["time"])
        d["thang"], d["nam"] = d["time"].dt.month, d["time"].dt.year
        d.to_csv(os.path.join(GOC, "data_vn", f"khi_hau_ngay_{ten}.csv"), index=False)
        mua_thang = d.groupby(["nam", "thang"])["precipitation_sum"].sum().groupby("thang").mean()
        g = d.groupby("thang")
        t = pd.DataFrame(dict(
            diem=ten, mua_tb_mm=mua_thang.round(0),
            ngay_mua_lon=g["precipitation_sum"].apply(lambda x: (x >= 20).mean()).round(3),
            ngay_mua_rat_lon=g["precipitation_sum"].apply(lambda x: (x >= 50).mean()).round(3),
            tmax_tb=g["temperature_2m_max"].mean().round(1),
            ngay_nang_nong=g["temperature_2m_max"].apply(lambda x: (x >= 35).mean()).round(3),
            ngay_cam_giac_40=g["apparent_temperature_max"].apply(lambda x: (x >= 40).mean()).round(3))).reset_index()
        ra.append(t)
        print(ten, "xong", flush=True)
        time.sleep(2)
    df = pd.concat(ra)
    df["nguon"] = "Open-Meteo Historical Weather API (ERA5), 2015-2024"
    df.to_csv(os.path.join(GOC, "ung_dung", "khi_hau_thang.csv"), index=False, encoding="utf-8")
    print(df.to_string())


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
TIM DIA CHI NOI XUAT PHAT (22/11/2026) - Photon (github.com/komoot/photon, Apache-2.0; geocoder du lieu OpenStreetMap, co
goi y khi dang go). CHI bat khi dat PHOTON_URL = may chu Photon TU CHAY (vd Docker voi ban du lieu Viet Nam): dia chi
nguoi dung go co the la nha rieng -> KHONG gui toi may chu cong khai cua komoot.
Chon 1 goi y -> toa do -> VUNG DU LICH GAN NHAT cua app (uoc luong chang di + ve, ghi ro "qua <vung>").
"""
import math
import os
import re

import requests

UA = {"User-Agent": "tripbuilder-geocode/1.0 (student project)"}
KHUNG_VN = "102.0,8.0,110.5,23.5"                                # chi tim trong Viet Nam


class LoiDiaChi(Exception):
    pass


def photon_url():
    return os.environ.get("PHOTON_URL", "").rstrip("/")


def goi_y(q, n=6):
    """-> [dict(nhan, lat, lon)] (toi da n). Chua cau hinh / loi -> raise LoiDiaChi."""
    goc = photon_url()
    if not goc:
        raise LoiDiaChi("chưa bật tìm địa chỉ (PHOTON_URL)")
    q = re.sub(r"\s+", " ", str(q or "")).strip()[:120]
    if len(q) < 3:
        return []
    try:
        r = requests.get(f"{goc}/api", params={"q": q, "limit": max(1, min(10, n)), "bbox": KHUNG_VN}, headers=UA, timeout=8)
        r.raise_for_status()
        j = r.json()
    except (requests.RequestException, ValueError) as e:
        raise LoiDiaChi(f"không gọi được dịch vụ tìm địa chỉ ({type(e).__name__})") from e
    ra = []
    for f in j.get("features") or []:
        p = f.get("properties") or {}
        try:
            lo, la = (float(v) for v in f["geometry"]["coordinates"][:2])
        except (KeyError, TypeError, ValueError):
            continue
        phan = [p.get("name"), p.get("street"), p.get("district") or p.get("locality"), p.get("city"), p.get("state")]
        nhan = ", ".join(dict.fromkeys(x for x in phan if x))
        if nhan:
            ra.append(dict(nhan=nhan[:160], lat=round(la, 5), lon=round(lo, 5)))
    return ra[:n]


def vung_gan_nhat(cp, lat, lon):
    """(ma vung, km duong chim bay) gan (lat, lon) nhat trong bang chi phi vung (toa do khu khach san)."""
    la1, lo1 = math.radians(float(lat)), math.radians(float(lon))
    tot = None
    for v, r in cp.iterrows():
        try:
            la2, lo2 = math.radians(float(r["khach_san_lat"])), math.radians(float(r["khach_san_lon"]))
        except (TypeError, ValueError):
            continue
        km = 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2
                                            + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
        if tot is None or km < tot[1]:
            tot = (v, km)
    return tot

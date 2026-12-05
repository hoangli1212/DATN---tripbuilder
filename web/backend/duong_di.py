# -*- coding: utf-8 -*-
"""
DUONG DI THAT TREN BAN DO (22/11/2026): hinh dang duong bo noi cac diem cua MOT ngay trong lich (thay duong thang).

- OSRM (https://github.com/Project-OSRM/osrm-backend, BSD-2) - dich vu `route`, ho so driving. Mac dinh dung may chu
  CONG KHAI router.project-osrm.org (chinh sach: dung nhe, <= 1 lan goi / giay, co User-Agent) - cung may chu da dung de
  lay ma tran khoang cach (thu_thap/osrm_ma_tran.py). Tu chay OSRM (Docker) -> dat OSRM_URL.
- Valhalla (https://github.com/valhalla/valhalla, MIT) - CHI khi dat VALHALLA_URL (may chu Valhalla cong khai cua FOSSGIS
  yeu cau KHONG ghi cung vao ung dung): xe may -> costing `motor_scooter` (tranh cao toc); them VUNG DI DUOC trong X phut
  (isochrone) quanh mot diem.

Rieng tu: chi gui TOA DO cac diem cong khai trong lich (khong ten, khong thong tin nguoi dung); toa do ngoai Viet Nam,
qua 25 diem -> tu choi. Ket qua luu dem SQLite (DUONG_DI_DB, mac dinh ung_dung/du_lieu_app/duong_di.db) LUU_DEM_NGAY ngay
-> mo lai lich khong goi lai dich vu ngoai.
Cau hinh: OSRM_URL ("" = tat), VALHALLA_URL, DUONG_DI_DB.
"""
import hashlib
import json
import os
import sqlite3
import threading
import time

import requests

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB = os.environ.get("DUONG_DI_DB") or os.path.join(GOC, "ung_dung", "du_lieu_app", "duong_di.db")
UA = {"User-Agent": "tripbuilder-route/1.0 (student project)"}
LUU_DEM_NGAY = 30
TOI_DA_DIEM = 25
GIAN_CACH_GIAY = 1.05                               # chinh sach may chu cong khai: <= 1 lan / giay
VN = (7.5, 24.0, 101.5, 110.5)                      # khung toa do Viet Nam (ca bien dao gan bo)

_khoa = threading.Lock()
_goi_cuoi = [0.0]


class LoiDuongDi(Exception):
    pass


def osrm_url():
    return os.environ.get("OSRM_URL", "https://router.project-osrm.org").rstrip("/")


def valhalla_url():
    return os.environ.get("VALHALLA_URL", "").rstrip("/")


def _db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.execute("CREATE TABLE IF NOT EXISTS dem (khoa TEXT PRIMARY KEY, t REAL, du_lieu TEXT)")
    return c


def _doc_dem(k):
    try:
        with _db() as c:
            r = c.execute("SELECT t, du_lieu FROM dem WHERE khoa = ?", (k,)).fetchone()
    except sqlite3.Error:
        return None
    if r and time.time() - r[0] < LUU_DEM_NGAY * 86400:
        return json.loads(r[1])
    return None


def _ghi_dem(k, v):
    try:
        with _db() as c:
            c.execute("INSERT OR REPLACE INTO dem VALUES (?, ?, ?)", (k, time.time(), json.dumps(v, ensure_ascii=False)))
    except sqlite3.Error as e:                      # luu dem la phu
        print("[duong_di] khong luu dem:", e)


def _kiem_diem(la, lo):
    try:
        la, lo = float(la), float(lo)
    except (TypeError, ValueError):
        raise LoiDuongDi("tọa độ không hợp lệ")
    if not (VN[0] <= la <= VN[1] and VN[2] <= lo <= VN[3]):
        raise LoiDuongDi("chỉ hỗ trợ tọa độ trong Việt Nam")
    return round(la, 5), round(lo, 5)


def _kiem_toa_do(toa_do):
    ds = []
    for p in toa_do or []:
        if not isinstance(p, (list, tuple)) or len(p) < 2:
            raise LoiDuongDi("tọa độ không hợp lệ")
        d = _kiem_diem(p[0], p[1])
        if not ds or d != ds[-1]:                   # bo diem trung lien tiep
            ds.append(d)
    if len(ds) < 2:
        raise LoiDuongDi("cần ít nhất 2 điểm khác nhau")
    if len(ds) > TOI_DA_DIEM:
        raise LoiDuongDi(f"tối đa {TOI_DA_DIEM} điểm")
    return ds


def _cho_luot():
    """giu khoang cach >= GIAN_CACH_GIAY giua 2 lan goi dich vu ngoai (ca tien trinh)."""
    with _khoa:
        cho = _goi_cuoi[0] + GIAN_CACH_GIAY - time.monotonic()
        if cho > 0:
            time.sleep(cho)
        _goi_cuoi[0] = time.monotonic()


def _goi_osrm(ds):
    goc = osrm_url()
    if not goc:
        raise LoiDuongDi("chưa bật dịch vụ đường đi (OSRM_URL trống)")
    duong = ";".join(f"{lo},{la}" for la, lo in ds)
    _cho_luot()
    try:
        r = requests.get(f"{goc}/route/v1/driving/{duong}", params={"overview": "simplified", "geometries": "geojson",
                                                                   "steps": "false"}, headers=UA, timeout=12)
        j = r.json()
    except (requests.RequestException, ValueError) as e:
        raise LoiDuongDi(f"không kết nối được dịch vụ đường đi ({type(e).__name__})") from e
    if r.status_code != 200 or j.get("code") != "Ok" or not j.get("routes"):
        raise LoiDuongDi(f"dịch vụ đường đi không tìm được đường ({j.get('code') or r.status_code})")
    tuyen = j["routes"][0]
    return dict(hinh=[[round(la, 5), round(lo, 5)] for lo, la in tuyen["geometry"]["coordinates"]],
                km=round(tuyen["distance"] / 1000, 1), phut=round(tuyen["duration"] / 60),
                nguon="OSRM · OpenStreetMap", che_do="ô tô")


def giai_polyline6(s):
    """giai ma chuoi polyline do chinh xac 6 chu so (Valhalla) -> [[lat, lon], ...]."""
    out, i, la, lo = [], 0, 0, 0
    while i < len(s):
        for chieu in (0, 1):
            ket, dich = 0, 0
            while True:
                b = ord(s[i]) - 63
                i += 1
                ket |= (b & 0x1F) << dich
                dich += 5
                if b < 0x20:
                    break
            d = ~(ket >> 1) if ket & 1 else ket >> 1
            if chieu == 0:
                la += d
            else:
                lo += d
        out.append([round(la / 1e6, 5), round(lo / 1e6, 5)])
    return out


def _goi_valhalla(duong, than):
    goc = valhalla_url()
    if not goc:
        raise LoiDuongDi("chưa cấu hình Valhalla (VALHALLA_URL)")
    _cho_luot()
    try:
        r = requests.post(f"{goc}/{duong}", json=than, headers=UA, timeout=15)
        j = r.json()
    except (requests.RequestException, ValueError) as e:
        raise LoiDuongDi(f"không kết nối được Valhalla ({type(e).__name__})") from e
    if r.status_code != 200:
        raise LoiDuongDi(f"Valhalla lỗi ({j.get('error') or r.status_code})")
    return j


def _goi_valhalla_xe_may(ds):
    j = _goi_valhalla("route", {"locations": [{"lat": la, "lon": lo} for la, lo in ds], "costing": "motor_scooter",
                                "directions_options": {"units": "kilometers"}})
    trip = j.get("trip") or {}
    hinh = [p for leg in trip.get("legs", []) for p in giai_polyline6(leg.get("shape", ""))]
    if not hinh:
        raise LoiDuongDi("Valhalla không trả về đường đi")
    tom = trip.get("summary") or {}
    return dict(hinh=hinh, km=round(float(tom.get("length", 0)), 1), phut=round(float(tom.get("time", 0)) / 60),
                nguon="Valhalla · OpenStreetMap", che_do="xe máy")


def duong_di(toa_do, phuong_tien="taxi"):
    """-> dict(co=True, hinh=[[lat, lon], ...], km, phut, nguon, che_do, tu_luu_dem) | raise LoiDuongDi."""
    ds = _kiem_toa_do(toa_do)
    xe_may = phuong_tien == "xe_may" and bool(valhalla_url())
    k = hashlib.sha1(json.dumps([ds, "xe_may" if xe_may else "oto"]).encode()).hexdigest()
    x = _doc_dem(k)
    if x:
        return dict(x, co=True, tu_luu_dem=True)
    x = _goi_valhalla_xe_may(ds) if xe_may else _goi_osrm(ds)
    _ghi_dem(k, x)
    return dict(x, co=True, tu_luu_dem=False)


def vung_di_duoc(lat, lon, phut=15, che_do="pedestrian"):
    """VUNG DI DUOC trong `phut` phut quanh (lat, lon) - Valhalla isochrone (chi khi co VALHALLA_URL).
    che_do: pedestrian (di bo) | motor_scooter (xe may) | auto. -> dict(co, vung=[[lat, lon], ...], phut, che_do)."""
    if che_do not in ("pedestrian", "motor_scooter", "auto"):
        raise LoiDuongDi("chế độ đi không hợp lệ")
    phut = max(5, min(60, int(phut)))
    la, lo = _kiem_diem(lat, lon)
    k = hashlib.sha1(json.dumps(["iso", la, lo, phut, che_do]).encode()).hexdigest()
    x = _doc_dem(k)
    if x:
        return dict(x, co=True, tu_luu_dem=True)
    j = _goi_valhalla("isochrone", {"locations": [{"lat": la, "lon": lo}], "costing": che_do,
                                    "contours": [{"time": phut}], "polygons": True, "denoise": 0.5, "generalize": 50})
    try:
        hinh = j["features"][0]["geometry"]["coordinates"]
        vong = hinh[0] if j["features"][0]["geometry"]["type"] == "Polygon" else hinh[0][0]
    except (KeyError, IndexError, TypeError):
        raise LoiDuongDi("Valhalla không trả về vùng đi được")
    x = dict(vung=[[round(b, 5), round(a, 5)] for a, b in vong], phut=phut, che_do=che_do, nguon="Valhalla · OpenStreetMap")
    _ghi_dem(k, x)
    return dict(x, co=True, tu_luu_dem=False)

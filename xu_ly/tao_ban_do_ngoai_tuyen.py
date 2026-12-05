# -*- coding: utf-8 -*-
"""
TAO BAN DO NGOAI TUYEN THEO VUNG (22/11/2026) -> data_vn/ban_do_ngoai_tuyen/<vung>.pmtiles + danh_muc.json

Cat ban do VECTOR OpenStreetMap tu ban dung hang ngay cua Protomaps (https://build.protomaps.com, du lieu OSM - giay phep
ODbL, ghi "© OpenStreetMap" tren ban do) theo khung toa do cua tung vung. Dung thu vien Python `pmtiles`
(github.com/protomaps/PMTiles, BSD-3) doc ban dung TOAN CAU qua HTTP Range: chi tai cac o nam trong khung (vai tram yeu
cau nho moi vung), KHONG tai ca tep ~140 GB. Giao dien (BanDo.jsx, protomaps-leaflet) cho nguoi dung "Tai ban do ngoai
tuyen" vung dang xem vao trinh duyet -> mat song (Ha Giang, Con Dao...) van xem duoc ban do + duong + diem.

Khung vung = hop cua bach phan vi 2-98 % toa do DIEM THAM QUAN cua vung (ung_dung/dia_diem_app_toan_quoc.csv - de phu
ca diem ngoai trung tam, vd lang vua Hue) va 3-97 % toa do cho o Overture (data_vn/toan_quoc/cho_o_overture.csv) + le
0,02 do, toi da 0,6 x 0,6 do. Zoom 0-14 (giao dien phong to tiep tu du lieu z14).

CHAY (tu thu muc tripbuilder):
    .venv\\Scripts\\python.exe xu_ly\\tao_ban_do_ngoai_tuyen.py hue sa_pa          (cac vung chi dinh)
    .venv\\Scripts\\python.exe xu_ly\\tao_ban_do_ngoai_tuyen.py --tat_ca           (moi vung - vai tram MB)
    them --zoom 15 de chi tiet hon (tep lon gap ~3 lan), --ban_dung 20261122 de chon ban dung.
"""
import argparse
import datetime as dt
import json
import math
import os
import sys
import time

import pandas as pd
import requests
from pmtiles.reader import Reader
from pmtiles.tile import zxy_to_tileid
from pmtiles.writer import Writer

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RA = os.path.join(GOC, "data_vn", "ban_do_ngoai_tuyen")
UA = {"User-Agent": "tripbuilder-offline-map/1.0 (student project)"}
NGUON = "© OpenStreetMap (ODbL) · Protomaps"


def ban_dung_moi_nhat():
    r = requests.get("https://build-metadata.protomaps.dev/builds.json", headers=UA, timeout=30)
    r.raise_for_status()
    return sorted(x["key"] for x in r.json() if str(x.get("key", "")).endswith(".pmtiles"))[-1].replace(".pmtiles", "")


def nguon_http(url):
    """get_bytes(offset, length) qua HTTP Range; LUU DEM moi doan da tai (Reader.get doc lai header + thu muc o moi lan)."""
    phien = requests.Session()
    phien.headers.update(UA)
    dem, so = {}, [0]

    def get_bytes(offset, length):
        k = (offset, length)
        if k not in dem:
            for lan in range(4):
                try:
                    r = phien.get(url, headers={"Range": f"bytes={offset}-{offset + length - 1}"}, timeout=60)
                    if r.status_code == 206 and len(r.content) == length:
                        break
                except requests.RequestException:
                    pass
                time.sleep(2 ** lan)
            else:
                raise RuntimeError(f"khong tai duoc doan {offset}+{length}")
            dem[k] = r.content
            so[0] += 1
        return dem[k]
    return get_bytes, so


def o_trong_khung(z, w, s, e, n):
    def xy(lon, lat):
        k = 2 ** z
        x = int((lon + 180) / 360 * k)
        la = math.radians(max(-85.05, min(85.05, lat)))
        y = int((1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * k)
        return max(0, min(k - 1, x)), max(0, min(k - 1, y))
    x0, y0 = xy(w, n)
    x1, y1 = xy(e, s)
    return [(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def khung_vung(vung, cho_o, diem, le=0.02, toi_da=0.6):
    phan = []
    for d, q in ((diem[diem.vung == vung], 0.02), (cho_o[cho_o.vung == vung], 0.03)):
        la = pd.to_numeric(d.lat, errors="coerce").dropna()
        lo = pd.to_numeric(d.lon, errors="coerce").dropna()
        if len(la) >= 5 and len(lo) >= 5:
            phan.append((la.quantile(q), la.quantile(1 - q), lo.quantile(q), lo.quantile(1 - q)))
    if not phan:
        return None
    s, n = min(p[0] for p in phan) - le, max(p[1] for p in phan) + le
    w, e = min(p[2] for p in phan) - le, max(p[3] for p in phan) + le
    cy, cx = (s + n) / 2, (w + e) / 2
    nua_y, nua_x = min((n - s) / 2, toi_da / 2), min((e - w) / 2, toi_da / 2)
    return tuple(round(float(v), 4) for v in (cx - nua_x, cy - nua_y, cx + nua_x, cy + nua_y))


def cat_vung(doc, h_goc, meta, khung, zoom, ra):
    w, s, e, n = khung
    o = [t for z in range(0, zoom + 1) for t in o_trong_khung(z, w, s, e, n)]
    o.sort(key=lambda t: zxy_to_tileid(*t))
    so_o = 0
    with open(ra + ".tam", "wb") as f:
        wr = Writer(f)
        for i, (z, x, y) in enumerate(o):
            b = doc.get(z, x, y)
            if b:
                wr.write_tile(zxy_to_tileid(z, x, y), b)
                so_o += 1
            if (i + 1) % 100 == 0:
                print(f"    {i + 1}/{len(o)} o", flush=True)
        h = dict(tile_type=h_goc["tile_type"], tile_compression=h_goc["tile_compression"], min_zoom=0, max_zoom=zoom,
                 min_lon_e7=int(w * 1e7), min_lat_e7=int(s * 1e7), max_lon_e7=int(e * 1e7), max_lat_e7=int(n * 1e7),
                 center_zoom=min(zoom, 12), center_lon_e7=int((w + e) / 2 * 1e7), center_lat_e7=int((s + n) / 2 * 1e7))
        wr.finalize(h, meta)
    os.replace(ra + ".tam", ra)
    return so_o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vung", nargs="*")
    ap.add_argument("--tat_ca", action="store_true")
    ap.add_argument("--zoom", type=int, default=14)
    ap.add_argument("--ban_dung", default=None)
    a = ap.parse_args()
    cp = pd.concat([pd.read_csv(os.path.join(GOC, "ung_dung", f)) for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")
                    if os.path.exists(os.path.join(GOC, "ung_dung", f))]).drop_duplicates("vung").set_index("vung")
    cho_o = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "cho_o_overture.csv"), keep_default_na=False)
    diem = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_app_toan_quoc.csv"), usecols=["vung", "lat", "lon"])
    ds = list(cp.index) if a.tat_ca else a.vung
    sai = [v for v in ds if v not in cp.index]
    if not ds or sai:
        sys.exit(f"Chon vung (vd: hue sa_pa) hoac --tat_ca. Vung khong co: {sai}")
    bd = a.ban_dung or ban_dung_moi_nhat()
    url = f"https://build.protomaps.com/{bd}.pmtiles"
    print("Ban dung:", url)
    get_bytes, so_yc = nguon_http(url)
    doc = Reader(get_bytes)
    h_goc, meta = doc.header(), doc.metadata()
    meta = dict(meta, attribution=NGUON, description=f"Cat theo vung du lich tu ban dung Protomaps {bd}")
    os.makedirs(RA, exist_ok=True)
    f_dm = os.path.join(RA, "danh_muc.json")
    dm = json.load(open(f_dm, encoding="utf-8")) if os.path.exists(f_dm) else {}
    for v in ds:
        khung = khung_vung(v, cho_o, diem)
        if not khung:
            print(f"- {v}: thieu toa do cho o de lay khung, bo qua")
            continue
        ra = os.path.join(RA, f"{v}.pmtiles")
        print(f"- {v} ({cp.loc[v, 'ten_vung']}): khung {khung}, zoom 0-{a.zoom}", flush=True)
        n_o = cat_vung(doc, h_goc, meta, khung, a.zoom, ra)
        dm[v] = dict(vung=v, ten=str(cp.loc[v, "ten_vung"]), khung=list(khung), zoom=a.zoom, so_o=n_o,
                     kich_thuoc=os.path.getsize(ra), ban_dung=bd, ngay_tao=dt.date.today().isoformat(), nguon=NGUON)
        print(f"  -> {ra}: {n_o} o, {os.path.getsize(ra) / 1e6:.1f} MB (tong {so_yc[0]} yeu cau HTTP)", flush=True)
        json.dump(dm, open(f_dm, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

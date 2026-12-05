# -*- coding: utf-8 -*-
"""
CAP NHAT DU LIEU THUC TE DINH KY cho ung dung (chay tay hoac dat lich, vd Task Scheduler moi sang):
  1. du bao thoi tiet (Open-Meteo) cho 2 vung -> lam moi bo dem du_lieu_app/thoi_tiet_cache.json
  2. kiem tra lai nguon gia ve (kiem_tra_gia.py) -> ung_dung/kiem_tra_gia.csv     (--gia, nen chay hang tuan)
  3. gio mo cua tu OpenStreetMap (gio_mo_cua_osm.py) -> ung_dung/gio_mo_cua_osm.csv (--osm, nen chay hang thang)
  4. liet ke BAO SAI moi cua nguoi dung (bang bao_sai trong hanh_vi.db) de nguoi quan tri doi chieu va sua
     xac_minh_gia_gio.csv (khong tu sua gia theo bao cao chua kiem chung)
CHAY (tu thu muc tripbuilder\\thu_thap):  ..\\..\\massive_steps\\.venv\\Scripts\\python.exe cap_nhat_du_lieu.py [--gia] [--osm]
"""
import argparse
import os
import sqlite3
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ung_dung"))
sys.path.insert(0, HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gia", action="store_true")
    ap.add_argument("--osm", action="store_true")
    a = ap.parse_args()
    import thoi_tiet
    thoi_tiet.CACHE_GIO = 0                                    # ep tai moi
    for v in thoi_tiet.DIEM:
        n = thoi_tiet.du_bao_vung(v)
        print(f"thoi tiet {v}: {len(n)} ngay, cap nhat {thoi_tiet.luc_cap_nhat(v)}")
    if a.gia:
        import kiem_tra_gia
        kiem_tra_gia.main()
    if a.osm:
        import gio_mo_cua_osm
        gio_mo_cua_osm.main()
    from ghi_hanh_vi import DB
    if os.path.exists(DB):
        with sqlite3.connect(DB) as c:
            try:
                rows = c.execute("SELECT t, ten, loai, gia_tri, ghi_chu FROM bao_sai ORDER BY t DESC LIMIT 50").fetchall()
            except sqlite3.Error:
                rows = []
        print(f"{len(rows)} bao sai gan nhat:")
        for r in rows:
            print("  ", " | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()

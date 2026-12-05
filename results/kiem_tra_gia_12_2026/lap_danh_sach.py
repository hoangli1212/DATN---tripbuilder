# -*- coding: utf-8 -*-
"""
KIEM TRA LAI GIA VE TOAN BO 840 DIEM (12/2026) - buoc 1: lap danh sach lam viec (CHI DOC du lieu app + tai_khoan.db).
Ra: danh_sach.csv (moi diem app dang dung: vung, ten goc, ten hien thi tieng Viet, nhom, gia hien tai, trang thai nguon).
CHAY (tu thu muc tripbuilder):  .venv\\Scripts\\python.exe results\\kiem_tra_gia_12_2026\\lap_danh_sach.py
"""
import collections
import csv
import os
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
sys.path.insert(0, os.path.join(GOC, "web", "backend"))
os.chdir(os.path.join(GOC, "ung_dung"))
os.environ.setdefault("MO_RONG", "1")
import gia_ve_mua as G  # noqa: E402
import lap_lich_vn as L  # noqa: E402
from kiem_tra_gia_cu import doc_quan_tri  # noqa: E402
from ten_hien_thi import nap_ban_do  # noqa: E402

b = L.BoLapLichVN()
sua, gm = doc_quan_tri()
ds = G.ds_can_kiem_tra(b, sua_gia=sua, gia_mua=gm)
ten_vn = nap_ban_do()
ten_vung = {}
try:
    import pandas as pd
    v = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "vung.csv"), encoding="utf-8-sig")
    cot = "ten_vung" if "ten_vung" in v.columns else [c for c in v.columns if "ten" in c][0]
    ten_vung = dict(zip(v["vung"] if "vung" in v.columns else v.iloc[:, 0], v[cot]))
except Exception as e:                                               # noqa: BLE001
    print("khong doc duoc ten vung:", e)
dd = {(r["vung"], r["ten"]): r for r in b.dd}
with open(os.path.join(RA, "danh_sach.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["vung", "ten_vung", "ten", "ten_hien_thi", "nhom", "gia_ve", "trang_thai", "ngay_kiem_tra", "nguon",
                "muc_tin_cay", "lat", "lon"])
    for x in sorted(ds, key=lambda x: (x["vung"], x["nhom"], x["ten"])):
        r = dd.get((x["vung"], x["ten"]), {})
        w.writerow([x["vung"], ten_vung.get(x["vung"], x["vung"]), x["ten"], ten_vn.get(x["ten"], x["ten"]), x["nhom"],
                    int(x["gia_ve"]), x["trang_thai"], x["ngay_kiem_tra"] or "", x["nguon"],
                    str(r.get("muc_tin_cay", "")), r.get("lat", ""), r.get("lon", "")])
dem = collections.Counter(x["vung"] for x in ds)
print(len(ds), "diem;", len(dem), "vung")
for k, n in sorted(dem.items(), key=lambda t: -t[1]):
    print(f"  {k:18} {n}")

"""KIEM THU QUAN AN + CA PHE NOI TIENG (02/12/2026, thu_thap/quan_noi_tieng.py): du lieu nap dung, trang chi tiet diem co
'quan an / ca phe noi tieng gan day', lich co dong ca phe (toi da 2 / ngay, chi goi y), bua an Ha Noi co quan Michelin va
VAN co quan khi xa pho co (quan OSM du phong), Da Nang giu cach goi y cu. CSDL TAM - khong dung CSDL that.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_quan_noi_tieng.py"""
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_qnt_")
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["CAU_HINH_EMAIL"] = os.path.join(tmp, "email.json")
os.environ["ANH_THEM_CACHE"] = os.path.join(tmp, "anh_them.json")
os.environ["ANH_THEM"] = "0"
os.environ.setdefault("TU_BAT_NHUNG", "0")
os.environ["TRA_WEB_CACHE"] = ""
os.environ.setdefault("TRO_LY_THONG_KE", "")
os.environ.setdefault("TRO_LY_BO_NHO", "0")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktQuanNoiTieng01"}
    b = dv.b
    ma = lambda vung, ten: next(k for k, d in enumerate(b.dd) if d["vung"] == vung and d["ten"] == ten)  # noqa: E731

    # 1) du lieu
    kt("ca_phe_vn.csv nap >= 30 quan, >= 7 vung", len(b.cf) >= 30 and b.cf["vung"].nunique() >= 7,
       (len(b.cf), sorted(set(b.cf["vung"]))))
    vq = set(b.qa["vung"])
    kt("quan_an_vn.csv: them Ha Noi, TP.HCM, Da Lat, Nha Trang, Phu Quoc; giu Da Nang - Hoi An, Hue",
       {"ha_noi", "tphcm", "da_lat", "nha_trang", "phu_quoc", "da_nang_hoi_an", "hue"} <= vq, vq)
    kt("moi quan / ca phe co nguon http + toa do", all(str(x).startswith("http") for x in list(b.qa["nguon"]) + list(b.cf["nguon"]))
       and b.cf[["lat", "lon"]].notna().all().all())

    # 2) trang chi tiet: Ho Hoan Kiem -> ca phe Giang (39 Nguyen Huu Huan) + quan noi tieng gan
    hk = ma("ha_noi", "Hồ Hoàn Kiếm")
    r = c.get(f"/api/dia_diem/{hk}", headers=H).json()
    kt("chi tiet Ho Hoan Kiem: co ca_phe_gan (<= 1,5 km), co Cà phê Giảng",
       any(q["ten"] == "Cà phê Giảng" for q in r.get("ca_phe_gan", [])) and all(q["km"] <= 1.5 for q in r["ca_phe_gan"]),
       r.get("ca_phe_gan"))
    kt("chi tiet Ho Hoan Kiem: co quan_gan (quan an noi tieng, co gia + gio + nguon)",
       r.get("quan_gan") and all(q.get("gia") and q.get("gio_mo") and q.get("nguon") for q in r["quan_gan"]), r.get("quan_gan"))

    # 3) lich Ha Noi 3 ngay
    lich = c.post("/api/lap_lich", json={"tuyen": ["ha_noi"], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 10000000,
                                         "ngay_bd": "2026-12-10"}, headers=H).json()
    ngay = lich.get("ngay", [])
    cf_ngay = [[m["ca_phe"]["ten"] for m in n["muc"] if m.get("ca_phe")] for n in ngay]
    kt("lich Ha Noi: co dong ca phe gan diem", any(cf_ngay), cf_ngay)
    kt("lich Ha Noi: toi da 2 ca phe / ngay, khong lap trong ngay", all(len(x) <= 2 and len(set(x)) == len(x) for x in cf_ngay),
       cf_ngay)
    kt("ca phe trong lich: <= 1 km", all(m["ca_phe"]["km"] <= 1.0 for n in ngay for m in n["muc"] if m.get("ca_phe")))
    an = [m for n in ngay for m in n["muc"] if m.get("loai_nut") == "an" and not m.get("trong_khu")
          and ("trưa" in m.get("ten", "") or "tối" in m.get("ten", ""))]
    co_quan = [m for m in an if m.get("quan")]
    kt("lich Ha Noi: bua trua / toi co goi y quan (>= 80 %)", an and len(co_quan) >= 0.8 * len(an),
       [(m["ten"], (m.get("quan") or [{}])[0].get("ten")) for m in an])
    kt("lich Ha Noi: co it nhat 1 quan Michelin", any("Michelin" in q.get("ghi_nhan", "") for m in co_quan for q in m["quan"]),
       [(m.get("quan") or [{}])[0].get("ghi_nhan") for m in co_quan])

    # 4) diem xa pho co (Ho Tay): bua an van co quan (OSM du phong khi quan noi tieng > 3 km)
    import types
    yc = types.SimpleNamespace(vung="ha_noi", muc_an="trung_binh", so_thich={}, am_thuc=False)
    ht = b.dd[ma("ha_noi", "Hồ Tây")] if any(d["ten"] == "Hồ Tây" and d["vung"] == "ha_noi" for d in b.dd) else None
    if ht is not None:
        g = b.goi_y_quan(yc, ht["lat"], ht["lon"], 12 * 60, "trua", set())
        kt("bua trua o Ho Tay: van co quan goi y", len(g) > 0, g)

    # 5) Da Nang giu cach cu: quan goi y deu la quan ra soat (khong phai OSM)
    ld = c.post("/api/lap_lich", json={"tuyen": ["da_nang_hoi_an"], "so_ngay": 2, "so_nguoi": 2, "ngan_sach": 8000000,
                                       "ngay_bd": "2026-12-10"}, headers=H).json()
    q_dn = [q for n in ld.get("ngay", []) for m in n["muc"] for q in (m.get("quan") or [])]
    kt("Da Nang: quan goi y khong phai OSM (giu nhu cu)", q_dn and all(q.get("ghi_nhan") != "OpenStreetMap" for q in q_dn),
       [q.get("ghi_nhan") for q in q_dn][:6])

print(f"\n{dem[1]}/{dem[0]} dung")
sys.exit(0 if dem[0] == dem[1] else 1)

"""KIEM THU DI TU NHA / VE NHA (21/11/2026): YeuCauVN.noi_di -> lap_tuyen tinh chang di + ve vao ngan sach, doi gio ngay
dau / ngay cuoi; hieu "tu Ha Noi di ..." trong cau; chip sua noi di; uoc tinh som. CSDL TAM - khong dung CSDL that.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_noi_di.py"""
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_nd_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"),
                  CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), ANH_THEM="0")
os.environ.setdefault("TU_BAT_NHUNG", "0")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


def phut(s):
    h, m = str(s).split(":")
    return int(h) * 60 + int(m)


def diem(r):
    return [[m for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in r.get("ngay", [])]


with TestClient(main.app) as c:
    while not main.dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktNoiDi00002"}
    goc = dict(tuyen=["da_nang_hoi_an"], so_ngay=3, so_nguoi=2, ngan_sach=12000000, ngay_bd="2026-12-10")

    # 1) khong noi di / noi di trung diem den -> y nhu truoc
    r0 = c.post("/api/lap_lich", json=goc, headers=H).json()
    r0b = c.post("/api/lap_lich", json=dict(goc, noi_di=""), headers=H).json()
    r0c = c.post("/api/lap_lich", json=dict(goc, noi_di="da_nang_hoi_an"), headers=H).json()
    ten_ = lambda r: [[m["ten"] for m in d] for d in diem(r)]  # noqa: E731
    kt("khong noi di: KHONG co dong 'Đi lại khứ hồi'", not any(x["khoan"].startswith("Đi lại") for x in r0["chi_phi"]))
    kt("noi_di = '' -> lich + tong y het khi khong gui truong", ten_(r0) == ten_(r0b) and abs(r0["tong"] - r0b["tong"]) < 1)
    kt("noi di = diem den -> khong tinh chang nao, lich y het", ten_(r0) == ten_(r0c) and abs(r0["tong"] - r0c["tong"]) < 1)

    # 2) di tu Ha Noi (> 700 km -> may bay uoc luong)
    r = c.post("/api/lap_lich", json=dict(goc, noi_di="ha_noi"), headers=H).json()
    dl = next((x for x in r["chi_phi"] if x["khoan"].startswith("Đi lại khứ hồi")), None)
    kt("Ha Noi: dong 'Đi lại khứ hồi từ Hà Nội' dau bang chi phi", dl and r["chi_phi"][0] is dl and "Hà Nội" in dl["khoan"],
       r["chi_phi"][:1])
    kt("Ha Noi: may bay 2 nguoi x 2 chieu x 1,5 trieu (uoc luong) = 6.000.000", dl and round(dl["tien"]) == 6000000
       and "ước lượng" in dl["cach"], dl)
    kt("tong gom ca di lai va KHONG vuot ngan sach", r["tong"] <= 12000000 + 1 and r["tong"] >= 6000000, r["tong"])
    d1, dc = diem(r)[0], diem(r)[-1]
    kt("ngay dau: co chang di (gio den), diem dau tien sau khi toi noi + nhan phong",
       r["ngay"][0].get("di_chuyen") and (not d1 or phut(d1[0]["gio"]) >= phut(r["ngay"][0]["di_chuyen"]["gio_den"]) + 30),
       (r["ngay"][0].get("di_chuyen") or {}).get("gio_den"), )
    vn = r["ngay"][-1].get("ve_nha") or {}
    kt("ngay cuoi: co chang ve, diem cuoi ket thuc truoc gio roi diem den",
       vn.get("gio_di") and (not dc or phut(dc[-1]["roi"]) <= phut(vn["gio_di"])), (vn.get("gio_di"), [x["roi"] for x in dc]))
    kt("Ha Noi: van con diem tham quan ngay dau (toi luc ~10:30)", len(d1) >= 1, len(d1))
    bua_ = [m for m in r["ngay"][-1]["muc"] if m.get("loai_nut") == "an" and ":" in str(m.get("gio"))]
    kt("ngay cuoi: khong xep bua an sau gio roi diem den (vd an toi 18:00 khi 17:30 da ra san bay)",
       all(phut(m["roi"] or m["gio"]) <= phut(vn["gio_di"]) for m in bua_), [(m["ten"], m["gio"]) for m in bua_])

    # 3) gan (Hue -> Da Nang: xe), uoc tinh som
    r = c.post("/api/lap_lich", json=dict(goc, noi_di="hue"), headers=H).json()
    dl = next((x for x in r["chi_phi"] if x["khoan"].startswith("Đi lại khứ hồi")), {})
    kt("Hue -> Da Nang: duong bo (xe), re hon may bay", "xe" in dl.get("cach", "") and 0 < dl.get("tien", 0) < 2000000, dl)
    u = c.post("/api/uoc_tinh", json=dict(tuyen=["da_nang_hoi_an"], so_ngay=3, so_nguoi=2, ngan_sach=12000000,
                                          noi_di="ha_noi")).json()
    u0 = c.post("/api/uoc_tinh", json=dict(tuyen=["da_nang_hoi_an"], so_ngay=3, so_nguoi=2, ngan_sach=12000000)).json()
    kt("uoc tinh som: cong di lai khi co noi di", round(u["di_lai"]) == 6000000 and abs(u["uoc_tinh"] - u0["uoc_tinh"]
                                                                                       - 6000000) < 1, (u, u0))

    # 4) hieu cau
    r = c.post("/api/mot_cau", json={"cau": "từ Hà Nội đi Đà Nẵng 3 ngày 2 người 12 triệu", "ngay_bd": "2026-12-10"},
               headers=H).json()
    kt("cau 'tu Ha Noi di Da Nang': noi_di = Ha Noi, diem den chi Da Nang",
       (r["hieu"].get("noi_di") or {}).get("ma") == "ha_noi" and r["hieu"]["tuyen"] == ["da_nang_hoi_an"], r["hieu"].get("noi_di"))
    kt("lich mot cau co dong di lai", any(x["khoan"].startswith("Đi lại khứ hồi") for x in (r.get("lich") or {}).get(
        "chi_phi", [])))
    r = c.post("/api/mot_cau", json={"cau": "Đà Nẵng 3 ngày 2 người 12 triệu", "ngay_bd": "2026-12-10"}, headers=H).json()
    kt("cau khong noi noi di -> khong tinh", not r["hieu"].get("noi_di") and not any(
        x["khoan"].startswith("Đi lại") for x in r["lich"]["chi_phi"]))
    r = c.post("/api/mot_cau", json={"cau": "từ TP.HCM đi Đà Nẵng và Huế 5 ngày 2 người 20 triệu",
                                     "ngay_bd": "2026-12-10"}, headers=H).json()
    kt("'tu TP.HCM di Da Nang va Hue': TP.HCM la noi di (khong phai diem den)",
       (r["hieu"].get("noi_di") or {}).get("ma") == "tphcm" and "tphcm" not in r["hieu"]["tuyen"]
       and len(r["hieu"]["tuyen"]) == 2, (r["hieu"].get("noi_di"), r["hieu"]["tuyen"]))
    r = c.post("/api/mot_cau", json={"cau": "xuất phát từ Sài Gòn đi Phú Quốc 2 ngày 2 người 3 triệu",
                                     "ngay_bd": "2026-12-10"}, headers=H).json()
    kt("ngan sach khong du cho rieng di lai -> bao loi ro", "đi lại khứ hồi" in str((r.get("lich") or {}).get("loi")),
       (r.get("lich") or {}).get("loi"))

    # 5) chip sua: bo noi di / doi noi di
    cau = "từ Hà Nội đi Đà Nẵng 3 ngày 2 người 12 triệu"
    r = c.post("/api/mot_cau", json={"cau": cau, "ngay_bd": "2026-12-10", "sua": {"noi_di": ""}}, headers=H).json()
    kt("chip: bo noi di -> khong tinh chang di lai", not r["hieu"].get("noi_di") and not any(
        x["khoan"].startswith("Đi lại") for x in r["lich"]["chi_phi"]), r["hieu"].get("noi_di"))
    r = c.post("/api/mot_cau", json={"cau": cau, "ngay_bd": "2026-12-10", "sua": {"noi_di": "hue"}}, headers=H).json()
    kt("chip: doi noi di sang Hue", (r["hieu"].get("noi_di") or {}).get("ma") == "hue" and any(
        "Huế" in x["khoan"] for x in r["lich"]["chi_phi"]), r["hieu"].get("noi_di"))

    # 6) Doi 1 diem: van giu chang di lai
    r = c.post("/api/lap_lich", json=dict(goc, noi_di="ha_noi"), headers=H).json()
    ma = diem(r)[1][0]["ma"]
    r2 = c.post("/api/hanh_dong", json={"loai": "doi", "ma": ma, "i_ngay": 1}, headers=H).json()
    lich2 = r2.get("lich") or r2
    kt("bam Doi: lich moi van tinh di lai khu hoi", any(x["khoan"].startswith("Đi lại khứ hồi")
                                                       for x in lich2.get("chi_phi", [])), list(r2)[:6])
print(f"\n{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

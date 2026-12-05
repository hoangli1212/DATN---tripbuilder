"""KIEM THU VUNG THEM TAY KHE SANH (02/12/2026): vung khe_sanh chi co diem them tinh (data_vn/toan_quoc/
dia_diem_them_tinh.csv) + 1 dong ung_dung/chi_phi_vung_them.csv. Kiem: vung hien trong danh sach, lap lich 2-3 ngay,
diem an (Tà Puồng chi xep khi chon), nhan gia (co nguon / khong ban ve / chua ro phi), ma tran OSRM theo toa do, khi hau,
mien, cau "Khe Sanh 3 ngay". CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_vung_khe_sanh.py"""
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_ks_")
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


TA_CON, TA_PUONG = "Di tích sân bay Tà Cơn", "Thác Tà Puồng"
with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktKheSanh0000001"}
    b = dv.b
    ks = [k for k, d in enumerate(b.dd) if d["vung"] == "khe_sanh"]
    ma = {b.dd[k]["ten"]: k for k in ks}

    # 1) vung + diem
    vg = c.get("/api/khoi_tao", headers=H).json().get("vung", [])
    kt("khoi_tao: co vung khe_sanh 'Khe Sanh – Quảng Trị'",
       {"ma": "khe_sanh", "ten": "Khe Sanh – Quảng Trị"} in [{"ma": v.get("ma"), "ten": v.get("ten")} for v in vg], vg[:3])
    kt("10 diem khe_sanh trong danh muc", len(ks) == 10, len(ks))
    kt("Tà Puồng la diem an (chi xep khi nguoi dung chon)", b.dd[ma[TA_PUONG]].get("an") is True)
    kt("dia_diem_vung: 9 diem hien (bo diem an)", len(b.dia_diem_vung("khe_sanh")) == 9, len(b.dia_diem_vung("khe_sanh")))

    # 2) nhan gia
    from gia_ve_mua import loai_nguon
    tt = {t: dict(loai=loai_nguon(b.dd[k]), mo_ta=dv.trang_thai_gia(b.dd[k])["mo_ta"]) for t, k in ma.items()}
    kt("Tà Cơn 50.000 d, gia co nguon", b.dd[ma[TA_CON]]["gia_ve"] == 50000 and tt[TA_CON]["loai"] == "co_nguon",
       tt[TA_CON])
    kt("Nhà đày Lao Bảo 20.000 d, gia co nguon", b.dd[ma["Nhà đày Lao Bảo"]]["gia_ve"] == 20000
       and tt["Nhà đày Lao Bảo"]["loai"] == "co_nguon", tt["Nhà đày Lao Bảo"])
    kt("Tượng đài -> khong ban ve", tt["Tượng đài Chiến thắng Khe Sanh"]["loai"] == "khong_ban_ve",
       tt["Tượng đài Chiến thắng Khe Sanh"])
    kt("Làng Vây 0 d chua ro phi -> uoc luong (KHONG hien 'mien phi da doi chieu')",
       tt["Di tích chiến thắng Làng Vây"]["loai"] == "uoc_luong", tt["Di tích chiến thắng Làng Vây"])
    kt("Valley Farm vao cua mien phi theo nguon", tt["Khe Sanh Valley Farm"]["loai"] == "co_nguon",
       tt["Khe Sanh Valley Farm"])

    # 3) khi hau, mien, ma tran duong
    import gan_toi as GT
    import lap_lich_vn as L
    kt("khi hau thang 10 co so lieu (mua > 300 mm)", (b.khi_hau("khe_sanh", 10) or {}).get("mua_tb_mm", 0) > 300,
       b.khi_hau("khe_sanh", 10))
    kt("mien: trung", GT.mien_cua(b.cp, "khe_sanh") == "trung")
    kt("mua bao mien Trung ap cho khe_sanh", "khe_sanh" in L.MIEN_TRUNG)
    o = L._nap_osrm()
    tp = b.dd[ma[TA_PUONG]]
    kt("ma tran OSRM theo toa do co Tà Puồng", (round(tp["lat"], 5), round(tp["lon"], 5)) in o.get("tq_vt", {}))
    c_ = b.cp.loc["khe_sanh"]
    km_tp = float(L.km_duong(float(c_["khach_san_lat"]), float(c_["khach_san_lon"]), tp["lat"], tp["lon"]))
    kt("km khach san -> Tà Puồng theo duong that (~58 km, khong phai chim bay ~27 km)", 50 <= km_tp <= 65, km_tp)

    # 4) lap lich
    def lich(so_ngay, bb=(), ngan_sach=6000000):
        r = c.post("/api/lap_lich", json={"tuyen": ["khe_sanh"], "so_ngay": so_ngay, "so_nguoi": 2, "ngan_sach": ngan_sach,
                                          "ngay_bd": "2026-12-10", "bat_buoc": list(bb)}, headers=H).json()
        return r, [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in r.get("ngay", [])]

    r2, n2 = lich(2)
    kt("lich 2 ngay: 2 ngay, moi ngay >= 2 diem", len(n2) == 2 and all(len(x) >= 2 for x in n2), n2 or r2)
    kt("lich 2 ngay: co Tà Cơn, KHONG tu xep Tà Puồng", any(TA_CON in x for x in n2)
       and not any(TA_PUONG in x for x in n2), n2)
    # Tà Puồng cach khach san ~58 km duong nui: taxi khu hoi ~1,7 trieu / 2 nguoi -> ngan sach thap: KHONG vuot ngan
    # sach, bao ly do (quy tac 'phai di' khong vuot ngan sach); ngan sach du -> xep
    r3, n3 = lich(3, [ma[TA_PUONG]])
    kt("chon Tà Puồng, 6 trieu / 3 ngay -> khong xep + ly do vuot muc chi",
       not any(TA_PUONG in x for x in n3) and any(x.get("ten") == TA_PUONG and "vượt" in x.get("ly_do", "")
                                                   for x in r3.get("khong_xep", [])), r3.get("khong_xep"))
    r3, n3 = lich(3, [ma[TA_PUONG]], 15000000)
    kt("chon Tà Puồng, 15 trieu / 3 ngay -> co Tà Puồng", any(TA_PUONG in x for x in n3), (n3, r3.get("khong_xep")))
    print("   2 ngay:", n2)
    print("   3 ngay + Tà Puồng:", n3)

    # 5) mot cau
    r = c.post("/api/mot_cau", json={"cau": "Khe Sanh 3 ngày 2 người 6 triệu", "ngay_bd": "2026-12-10"},
               headers=H).json()
    ten_lich = [m["ten"] for n in r.get("lich", {}).get("ngay", []) for m in n.get("muc", [])
                if m.get("loai_nut") == "dia_danh"]
    kt("mot cau 'Khe Sanh 3 ngày' -> lich o Khe Sanh", ten_lich and all(t in ma for t in ten_lich),
       (ten_lich, str(r)[:300]))

print(f"\n{dem[1]}/{dem[0]} dung")
sys.exit(0 if dem[0] == dem[1] else 1)

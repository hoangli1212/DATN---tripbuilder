"""KIEM THU QUAN TRI THEM DIA DIEM MOI + NAP LAI DU LIEU (11/2026) tren CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) -
khong dung CSDL that. Nap bo lap lich that (~1 phut). Diem thu ten "ZZ ..." chi ton tai trong CSDL tam.
CHAY (tu web/backend):  python kiem_thu_dia_diem_moi.py   (moi truong co lightgbm, fastapi)"""
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp()
os.environ.setdefault("ANH_THEM", "0")          # khong goi Commons that khi kiem thu
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["SO_BO_LAP"] = "1"
os.environ["TU_BAT_NHUNG"] = "0"                 # khong tu bat may chu nhung cau e5 khi kiem thu
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
from fastapi.testclient import TestClient  # noqa: E402

os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
import main  # noqa: E402
import tai_khoan as tk  # noqa: E402

assert tk.DB == os.environ["TAI_KHOAN_DB"], tk.DB
tk.tao_quan_tri("qt@vidu.test", "QT", "MatKhau#2026x")
with TestClient(main.app) as c:
    main.dv.cho()
    n0 = len(main.dv._b0.dd)
    r = c.post("/api/tk/dang_nhap", json=dict(email="qt@vidu.test", mat_khau="MatKhau#2026x"))
    assert r.status_code == 200, r.text
    ok = lambda r, m=200: (r.status_code == m) or print("  !!", r.status_code, r.text[:300])  # noqa: E731
    dem = [0, 0]

    def kt(ten, dk):
        dem[0] += 1
        dem[1] += bool(dk)
        print(("OK  " if dk else "SAI ") + ten)

    r = c.get("/api/qt/dia_diem_moi/goi_y", params=dict(vung="da_nang_hoi_an", nhom="Bảo tàng & nghệ thuật",
                                                         lat=15.8770, lon=108.3290))
    kt("goi y mac dinh", ok(r) and r.json()["goi_y"].get("phut") and "km_tam" in r.json())
    print("   ", r.json()["goi_y"], "gan:", r.json()["gan"][:2], "km_tam", r.json()["km_tam"])
    co_ban = dict(vung="da_nang_hoi_an", ten="ZZ Điểm thử nghiệm Hội An", nhom="Bảo tàng & nghệ thuật", lat=15.8770,
                  lon=108.3290, phut=60, mo="08:00", dong="17:00", nghi=["T2"], gia_ve=50000, mo_ta="điểm thử",
                  nguon="thử nghiệm tự động", muc_noi_tieng="noi_tieng")
    for ten, sua, ma in [("thieu nguon", dict(nguon=""), 400), ("ngoai VN", dict(lat=35.0), 400),
                         ("xa vung", dict(lat=21.03, lon=105.85), 400), ("dong < mo", dict(dong="07:00"), 400),
                         ("khung < thoi luong", dict(mo="08:00", dong="08:30"), 400), ("loai sai", dict(nhom="Quán bar"), 400),
                         ("trung ten diem co", dict(ten="Phố cổ Hội An"), 400), ("nghi ca tuan", dict(nghi=["T2", "T3", "T4", "T5", "T6", "T7", "CN"]), 400),
                         ("muc noi tieng sai", dict(muc_noi_tieng="cuc_hot"), 422)]:
        r = c.post("/api/qt/dia_diem_moi", json=dict(co_ban, **sua))
        kt(f"tu choi: {ten} ({r.status_code}: {r.json().get('detail') if r.status_code != 422 else ''})", r.status_code == ma)
    r = c.post("/api/qt/dia_diem_moi", json=co_ban)
    kt("them hop le", ok(r))
    id1 = r.json()["id"]
    r = c.post("/api/qt/dia_diem_moi", json=co_ban)
    kt("them trung (cho nap) -> 409", r.status_code == 409)
    r = c.post("/api/qt/dia_diem_moi", json=dict(co_ban, ten="ZZ Điểm thử 2 Hội An", lat=15.8800, lon=108.3300))
    id2 = r.json()["id"]
    d = c.get("/api/qt/dia_diem_moi").json()
    kt("trang thai cho_nap", d["cho_nap"] == 2 and all(x["trang_thai"] == "cho_nap" for x in d["ds"]))
    kt("chua vao bo lap lich", len(main.dv._b0.dd) == n0)

    # phien nguoi dung truoc khi nap lai: thich 1 diem
    ph = main.dv.lay_phien("phien-thu")
    ph.hs.w[5] = 1.0
    r = c.post("/api/qt/nap_lai")
    kt("nap lai bat dau", ok(r))
    r2 = c.post("/api/qt/nap_lai")
    kt("nap lai lan 2 khi dang nap -> 409", r2.status_code == 409)
    bd = time.time()
    while main.dv.trang_thai_nap_lai().get("dang_nap") and time.time() - bd < 600:
        time.sleep(1)
    tt = main.dv.trang_thai_nap_lai()
    print("   ", tt)
    kt("nap lai xong", not tt.get("loi") and tt.get("so_diem") == n0 + 2)
    d = c.get("/api/qt/dia_diem_moi").json()
    kt("trang thai dang_dung", all(x["trang_thai"] == "dang_dung" for x in d["ds"]))
    print("    vec_nguon:", [x.get("vec_nguon") for x in d["ds"]])
    ph2 = main.dv.lay_phien("phien-thu")
    kt("phien giu nguyen + ho so moi", ph2 is ph and ph.hs.w.get(5) == 1.0 and ph.hs.E.shape[0] == n0 + 2)
    b = main.dv._b0
    k1 = next(k for k, r in enumerate(b.dd) if r["ten"] == co_ban["ten"])
    with main.dv.khoa_lap as bo:
        kt("ban trong kho co diem moi", len(bo.dd) == n0 + 2)
    # lap lich qua API cua dich vu (nhu nguoi dung)
    from lap_lich_vn import YeuCauVN
    with main.dv.khoa_lap as bo:
        kq = bo.lap(YeuCauVN(vung="da_nang_hoi_an", so_ngay=3, so_dem=2, so_nguoi=2, ngan_sach=12_000_000, bat_buoc=[k1]))
    kt("diem moi vao lich", any(x.get("ma") == k1 for n in kq["ngay"] for x in n["lich"]))
    r = c.get("/api/dia_diem/" + str(k1))
    kt(f"trang chi tiet dia diem ({r.status_code})", r.status_code == 200 and r.json().get("ten") == co_ban["ten"])
    r = c.get("/api/tim_diem", params=dict(vung="da_nang_hoi_an", q="thử nghiệm"))
    kt("tim theo ten thay diem moi", ok(r) and co_ban["ten"] in str(r.json()))
    r = c.post("/api/tim", json=dict(cau="điểm thử nghiệm Hội An"), headers={"X-Phien": "phien-thu"})
    kt(f"tim theo cau chay ({r.status_code})", r.status_code == 200)
    # go 1 diem: an ngay
    r = c.delete(f"/api/qt/dia_diem_moi/{id2}")
    kt("go diem", ok(r))
    k2 = next(k for k, r in enumerate(b.dd) if r["ten"] == "ZZ Điểm thử 2 Hội An")
    with main.dv.khoa_lap as bo:
        kt("go -> loai khoi goi y ngay (ban trong kho)", k2 in bo.loai_bo and k2 not in bo.dia_diem_vung("da_nang_hoi_an"))
    d = c.get("/api/qt/dia_diem_moi").json()
    kt("dem cho_go = 1", d["cho_go"] == 1)
    r = c.get("/api/qt/nhat_ky")
    kt("nhat ky co them / go / nap lai", ok(r) and {"them_dia_diem", "go_dia_diem", "nap_lai_du_lieu"} <=
       {x["hanh_dong"] for x in r.json()["ds"]})
    # nguoi dung thuong khong goi duoc
    c.post("/api/tk/dang_xuat")
    kt("khach -> 401/403", c.get("/api/qt/dia_diem_moi").status_code in (401, 403))
print(f"\n{dem[1]}/{dem[0]} phep thu dat")

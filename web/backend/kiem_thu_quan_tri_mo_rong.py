"""KIEM THU CAC CHUC NANG QUAN TRI MO RONG (11/2026) tren CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that:
chuyen lien vung co nguon, nghi van du lieu, chat luong goi y, sao luu / khoi phuc. Nap bo lap lich that (~1 phut).
CHAY (tu web/backend):  python kiem_thu_quan_tri_mo_rong.py   (moi truong co lightgbm, fastapi)"""
import os
import sys
import tempfile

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

assert tk.DB == os.environ["TAI_KHOAN_DB"]
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


tk.tao_quan_tri("qt@vidu.test", "QT", "MatKhau#2026x")
with TestClient(main.app) as c:
    main.dv.cho()
    kt("dang nhap", c.post("/api/tk/dang_nhap", json=dict(email="qt@vidu.test", mat_khau="MatKhau#2026x")).status_code == 200)
    kt("sao luu tu dong luc khoi dong", any("tu_dong" in x["ten"] for x in tk.ds_sao_luu()))

    # ------------------------------------------------ chuyen lien vung
    from lap_lich_vn import YeuCauVN, lap_tuyen
    yc = YeuCauVN(vung="ha_noi", so_ngay=4, so_dem=3, so_nguoi=2, ngan_sach=20_000_000)

    def chang():
        with main.dv.khoa_lap as bo:
            kq = lap_tuyen(bo, yc, ["ha_noi", "sa_pa"])
        return next(n["di_chuyen"] for n in kq["ngay"] if n.get("di_chuyen"))
    cu = chang()
    kt("chua co -> uoc luong", not cu.get("co_nguon"), str(cu))
    co_ban = dict(tu_vung="ha_noi", den_vung="sa_pa", phuong_tien="xe_khach", hang="Nhà xe thử", gio_di="06:00",
                  thoi_luong=330, gia=300000, ngay_chay=[], nguon="dữ liệu kiểm thử", hai_chieu=True)
    for ten, sua, ma in [("cung vung", dict(den_vung="ha_noi"), 400), ("thieu nguon", dict(nguon=""), 400),
                         ("gia 0", dict(gia=0), 400), ("gio sai", dict(gio_di="25:00"), 400),
                         ("ngay chay sai", dict(ngay_chay=["T8"]), 422 if False else 400),
                         ("vung khong co", dict(den_vung="sao_hoa"), 400), ("phuong tien sai", dict(phuong_tien="ten_lua"), 422)]:
        r = c.post("/api/qt/lien_vung", json=dict(co_ban, **sua))
        kt(f"tu choi: {ten} ({r.status_code})", r.status_code == ma, r.text[:120])
    r = c.post("/api/qt/lien_vung", json=co_ban)
    kt("them hai chieu", r.status_code == 200 and len(r.json()["ids"]) == 2, r.text[:200])
    moi = chang()
    kt("lich dung chuyen co nguon", moi.get("co_nguon") and moi["tien"] == 600000 and moi["gio_di"] == "05:30"
       and moi["phut"] == 360, str({k: moi.get(k) for k in ("phuong_tien", "tien", "gio_di", "gio_den", "phut")}))
    print("   ", moi["phuong_tien"], moi["gio_di"], "->", moi["gio_den"], moi["ghi_chu"][:120])
    ds = c.get("/api/qt/lien_vung").json()["ds"]
    kt("chieu nguoc khong chep gio khoi hanh", any(x["tu_vung"] == "sa_pa" and x["gio_di"] is None for x in ds))
    for x in ds:
        c.delete(f"/api/qt/lien_vung/{x['id']}")
    kt("go -> ve uoc luong", not chang().get("co_nguon"))

    # ------------------------------------------------ nghi van du lieu
    r = c.get("/api/qt/nghi_van")
    d = r.json()
    kt(f"nghi van ({d.get('tong')} dong, {d.get('dem')})", r.status_code == 200 and d["tong"] > 0)
    x = d["ds"][0]
    kt("bo qua nghi van", c.post("/api/qt/nghi_van/bo_qua", json=dict(vung=x["vung"], ten=x["ten"], luat=x["luat"])).status_code == 200)
    d2 = c.get("/api/qt/nghi_van").json()
    kt("bo qua -> khong hien lai", d2["tong"] == d["tong"] - 1)
    kt("khong con 'Quang Truong' bi bao nham", not any("Quảng Trường" in y["ten"] and y["luat"] == "kinh_doanh" for y in d2["ds"]))

    # ------------------------------------------------ chat luong (su kien gia trong CSDL hanh vi TAM)
    ph = main.dv.lay_phien("phien-thu-cl")
    ph.nk.dat_dong_y(True)
    with main.dv.khoa_lap as bo:
        kq = bo.lap(YeuCauVN(vung="hue", so_ngay=2, so_dem=1, so_nguoi=2, ngan_sach=8_000_000))
    for _ in range(6):
        ph.nk.ghi_lich_trinh(kq, main.dv.b)
        ph.nk.lich_moi()
    k0 = next(x["ma"] for n in kq["ngay"] for x in n["lich"] if x.get("loai_nut") == "dia_danh")
    for _ in range(3):
        ph.nk.ghi("bo", ten=main.dv.b.dd[k0]["ten"], vung="hue")
    r = c.get("/api/qt/chat_luong")
    d = r.json()
    hue = next(v for v in d["vung"] if v["ma"] == "hue")
    kt("chat luong theo vung", r.status_code == 200 and hue["so_lich"] == 6 and hue["bo"] == 3 and hue["ty_le_bo"] is not None,
       str(hue))
    kt("diem hay bi bo", d["diem_bi_bo"] and d["diem_bi_bo"][0]["ten"] == main.dv.b.dd[k0]["ten"])

    # ------------------------------------------------ sao luu / khoi phuc
    r = c.post("/api/qt/sao_luu")
    ten = r.json()["ten"]
    kt("sao luu thu cong", r.status_code == 200 and ten in [x["ten"] for x in c.get("/api/qt/sao_luu").json()["ds"]])
    r = c.get(f"/api/qt/sao_luu/{ten}")
    kt("tai ban sao luu", r.status_code == 200 and r.content[:15] == b"SQLite format 3")
    for p_ in ("/api/qt/sao_luu/..%2Ftk.db", "/api/qt/sao_luu/tk.db", "/api/qt/sao_luu/..%5C..%5Ctk.db"):
        r = c.get(p_)
        kt(f"duong dan la {p_} -> khong lo CSDL ({r.status_code})", not r.content.startswith(b"SQLite format 3"))
    tk.dang_ky("moi@vidu.test", "Người mới", "MatKhau#2026y")          # thay doi SAU khi sao luu
    kt("xac nhan sai -> 400", c.post(f"/api/qt/sao_luu/{ten}/khoi_phuc", json=dict(xac_nhan="khac")).status_code == 400)
    r = c.post(f"/api/qt/sao_luu/{ten}/khoi_phuc", json=dict(xac_nhan=ten))
    kt("khoi phuc", r.status_code == 200 and "truoc_khoi_phuc" in r.json()["truoc"], r.text[:200])
    with tk.ket_noi() as cc:
        kt("tai khoan tao sau sao luu da mat", cc.execute("SELECT COUNT(*) FROM nguoi_dung WHERE email = 'moi@vidu.test'").fetchone()[0] == 0)
    kt("co ban truoc khoi phuc", any("truoc_khoi_phuc" in x["ten"] for x in tk.ds_sao_luu()))
    import sqlite3
    f_hong = os.path.join(tk.thu_muc_sao_luu(), "tai_khoan_20000101_000000_hong.db")
    open(f_hong, "wb").write(b"khong phai sqlite")
    r = c.post("/api/qt/sao_luu/tai_khoan_20000101_000000_hong.db/khoi_phuc",
               json=dict(xac_nhan="tai_khoan_20000101_000000_hong.db"))
    kt("ban hong -> tu choi", r.status_code == 400, r.text[:150])
    c.post("/api/tk/dang_xuat")
    kt("khach -> 401/403", c.get("/api/qt/sao_luu").status_code in (401, 403) and
       c.get("/api/qt/lien_vung").status_code in (401, 403))
print(f"\n{dem[1]}/{dem[0]} phep thu dat")

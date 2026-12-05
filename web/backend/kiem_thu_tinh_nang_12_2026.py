"""KIEM THU TINH NANG MOI 03/12/2026: (2) tien ich thiet yeu gan toi (gan_toi.tien_ich_gan, OSM), (3) le hoi trong chuyen
(le_hoi.py, am lich), (5) "Day la dau?" nhan dien dia danh qua anh (nhan_dien_anh.py: EXIF GPS + CLIP), (6) qua dac san
mang ve (dac_san_qua.py). CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that; anh tao trong bo nho.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tinh_nang_12_2026.py"""
import datetime as dt
import io
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_tn12_")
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
import pandas as pd  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

import main  # noqa: E402

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


def anh_jpeg(gps=None, mau=(120, 160, 200)):
    """anh 320x240 trong bo nho; gps=(lat, lon) -> ghi EXIF GPSInfo (do, phut, giay)."""
    im = Image.new("RGB", (320, 240), mau)
    ex = Image.Exif()
    if gps:
        def dms(x):
            x = abs(x)
            d = int(x)
            m = int((x - d) * 60)
            return (float(d), float(m), round((x - d - m / 60) * 3600, 4))
        ex.get_ifd(0x8825).update({1: "N" if gps[0] >= 0 else "S", 2: dms(gps[0]),
                                   3: "E" if gps[1] >= 0 else "W", 4: dms(gps[1])})
    b = io.BytesIO()
    im.save(b, "JPEG", exif=ex)
    return b.getvalue()


with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktTinhNang12000001"}
    b = dv.b

    # ---------------------------------------------------------------- (3) le hoi + (6) qua dac san trong lich trinh
    r = c.post("/api/lap_lich", json={"tuyen": ["da_nang_hoi_an"], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 8000000,
                                      "ngay_bd": "2026-09-24"}, headers=H).json()
    lh = r.get("le_hoi") or []
    ten_lh = [x.get("ten", "") for x in lh]
    kt("lich Hội An 24-26/09/2026: co Tết Trung Thu (15/8 âm = 25/09/2026)",
       any("Trung Thu" in t for t in ten_lh), ten_lh)
    tt = next((x for x in lh if "Trung Thu" in x.get("ten", "")), {})
    kt("le hoi co ngay duong '25/09' va nguon http", "25/09" in " ".join(tt.get("ngay", []))
       and str(tt.get("nguon", "")).startswith("http"), tt)
    qd = r.get("qua_dac_san") or []
    kt("qua dac san: dung 1 vung da_nang_hoi_an, 1-3 mon", len(qd) == 1 and qd[0]["vung"] == "da_nang_hoi_an"
       and 1 <= len(qd[0]["mon"]) <= 3, qd)
    kt("qua dac san: moi mon co ten, noi mua, nguon http", qd and all(m["ten"] and m["mua_o"]
       and m["nguon"].startswith("http") for m in qd[0]["mon"]), qd)
    kt("qua dac san: co ten vung hien thi", qd and qd[0].get("ten_vung") and qd[0]["ten_vung"] != "da_nang_hoi_an", qd)

    import le_hoi
    kt("am lich: Tết 2027 = 06/02/2027", le_hoi.trong_chuyen([(dt.date(2027, 2, 6), "ha_noi")])
       and any("Tết" in x["ten"] for x in le_hoi.trong_chuyen([(dt.date(2027, 2, 6), "ha_noi")])))
    kt("le hoi vung khac khong lot vao (Festival hoa Đà Lạt khong hien cho Hà Nội 12/2026)",
       not any("Đà Lạt" in x["ten"] for x in le_hoi.trong_chuyen([(dt.date(2026, 12, 15), "ha_noi")])))
    kt("Đà Lạt 15/12/2027 (nam le): co Festival hoa",
       any("hoa" in x["ten"].lower() for x in le_hoi.trong_chuyen([(dt.date(2027, 12, 15), "da_lat")])),
       le_hoi.trong_chuyen([(dt.date(2027, 12, 15), "da_lat")]))
    kt("Đà Lạt 15/12/2026 (nam chan): KHONG co Festival hoa (2 nam 1 lan)",
       not any("hoa" in x["ten"].lower() for x in le_hoi.trong_chuyen([(dt.date(2026, 12, 15), "da_lat")])))
    r2 = c.post("/api/lap_lich", json={"tuyen": ["khe_sanh"], "so_ngay": 2, "so_nguoi": 2, "ngan_sach": 6000000,
                                       "ngay_bd": "2026-12-10"}, headers=H).json()
    kt("khe_sanh: qua dac san la ca phe Khe Sanh (vung them tay cung co du lieu)", r2.get("ngay")
       and [m["ten"] for v in r2.get("qua_dac_san") or [] for m in v["mon"]][:1] == ["Cà phê Khe Sanh"], r2.get("qua_dac_san"))

    import dac_san_qua
    vung_app = set(b.cp.index)
    sai = sorted({x["vung"] for x in dac_san_qua.bang()} - vung_app)
    kt("dac_san_qua.csv: moi ma vung ton tai trong app", not sai, sai)
    thieu = sorted(vung_app - {x["vung"] for x in dac_san_qua.bang()})
    kt(f"dac_san_qua.csv: du {len(vung_app)} vung, moi mon co nguon http", not thieu
       and all(x["nguon"].startswith("http") and x["mua_o"] for x in dac_san_qua.bang()), thieu)

    # ---------------------------------------------------------------- (03/12 dot 2) MUC 1: xep le hoi vao dung ngay
    lh_hn = c.post("/api/lap_lich", json={"tuyen": ["ha_noi"], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 9000000,
                                          "ngay_bd": "2027-02-20"}, headers=H).json()
    ch = next((x for x in lh_hn.get("le_hoi", []) if "Chùa Hương" in x["ten"]), {})
    kt("Hà Nội 20/02/2027: le hoi Chua Huong gan diem Động Hương Tích + 3 ngay co nut xep",
       ch.get("ten_diem") == "Động Hương Tích" and len(ch.get("xep") or []) == 3 and not any(y["da_co"] for y in ch["xep"]), ch)
    truoc = [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in lh_hn["ngay"]]
    o = c.post("/api/hanh_dong", json={"loai": "them_ngay", "ma": ch["ma"], "i_ngay": 0}, headers=H).json()
    sau = [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in o["lich"]["ngay"]]
    kt("them_ngay: Động Hương Tích vao DUNG ngay 1 (danh ngay vi o xa)", "Động Hương Tích" in sau[0]
       and "Đã dành ngày 1" in o.get("thong_bao", ""), (o.get("thong_bao"), sau))
    kt("them_ngay: diem noi tieng ngay 1 cu (Văn Miếu / Hồ Hoàn Kiếm) chuyen sang ngay khac, khong mat",
       all(any(t in n for n in sau[1:]) for t in ("Văn Miếu Quốc Tử Giám", "Hồ Hoàn Kiếm") if any(t in n for n in truoc)), sau)
    ch2 = next(x for x in o["lich"]["le_hoi"] if "Chùa Hương" in x["ten"])
    kt("sau khi xep: le hoi bao 'da co' ngay 1, het nut", ch2["xep"] == [{"i_ngay": 0, "ngay": "20/02", "da_co": True}], ch2)
    ht = c.post("/api/hoan_tac", json={}, headers=H).json()
    kt("hoan tac -> lich cu", [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in ht["lich"]["ngay"]]
       == truoc, ht.get("thong_bao"))
    kt("them_ngay i_ngay ngoai chuyen -> 400", c.post("/api/hanh_dong", json={"loai": "them_ngay", "ma": ch["ma"], "i_ngay": 9},
                                                      headers=H).status_code == 400)
    kt("hanh_dong ma ngoai danh muc -> 400", c.post("/api/hanh_dong", json={"loai": "them_ngay", "ma": 10 ** 7, "i_ngay": 0},
                                                    headers=H).status_code == 400)
    hue = c.post("/api/lap_lich", json={"tuyen": ["hue"], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 8000000,
                                        "ngay_bd": "2026-06-13"}, headers=H).json()
    fh = next((x for x in hue.get("le_hoi", []) if x["ten"].startswith("Festival Huế")), {})
    dn_ngay = [i for i, n in enumerate(hue["ngay"]) if any(m.get("ten") == "Đại Nội – Kinh thành Huế" for m in n["muc"])]
    kt("Festival Huế: Đại Nội da o 1 ngay festival -> chi bao 'da co', khong de nghi chuyen",
       (not dn_ngay) or (fh.get("xep") and all(y["da_co"] for y in fh["xep"])), (dn_ngay, fh.get("xep")))

    # ---------------------------------------------------------------- MUC 2: benh vien / nha thuoc tung ngay
    ty = [n.get("thiet_yeu") or [] for n in lh_hn["ngay"]]
    kt("lich Hà Nội: moi ngay co benh vien + nha thuoc gan cac diem (<= 5 km)",
       all({"y_te", "nha_thuoc"} <= {t["kieu"] for t in n} and all(t["km"] <= 5 for t in n) for n in ty), ty)
    kt("benh vien uu tien ten 'Bệnh viện' + link chi duong", all(
        any(t["kieu"] == "y_te" and t["kieu_ten"] == "Bệnh viện" and "google.com/maps/dir" in t["chi_duong"] for t in n)
        for n in ty), [[(t["ten"], t["kieu_ten"]) for t in n] for n in ty])

    # ---------------------------------------------------------------- MUC 3: goi y di bo chang 1-2 km
    import carbon
    l_ = {"so_nguoi": 2, "phuong_tien": "taxi", "ngay": [{"muc": [
        {"loai_nut": "xuat_phat", "ten": "KS"}, {"loai_nut": "dia_danh", "ten": "A", "km": 0.8, "phuong_tien": "đi bộ"},
        {"loai_nut": "dia_danh", "ten": "B", "km": 1.6, "phuong_tien": "taxi", "tien_xe": 35000},
        {"loai_nut": "dia_danh", "ten": "C", "km": 5, "phuong_tien": "taxi", "tien_xe": 80000}]}]}
    db_ = carbon.dau_chan(l_)["di_bo"]
    kt("carbon.di_bo: chi chang 1-2 km di xe (A->B 1,6 km, ~21 phut, 35.000 d)", len(db_) == 1 and db_[0]["tu"] == "A"
       and db_[0]["den"] == "B" and db_[0]["phut"] == 21 and db_[0]["tien"] == 35000 and db_[0]["kg"] > 0, db_)
    cb_ = lh_hn.get("carbon") or {}
    kt("lich that co truong carbon.di_bo (list)", isinstance(cb_.get("di_bo"), list), list(cb_)[:8])

    # ---------------------------------------------------------------- MUC 4: diem leo bac / doc
    import lap_lich_vn as LL
    dbac = LL.doc_bac()
    kt("doc_bac.csv: >= 15 diem, ten khop diem app, co nguon", len(dbac) >= 15 and all(
        any(d["ten"] == t and d["vung"] == v["vung"] for d in b.dd) and v["nguon"].startswith("http") for t, v in dbac.items()),
       [t for t, v in dbac.items() if not any(d["ten"] == t and d["vung"] == v["vung"] for d in b.dd)])
    nb = c.post("/api/lap_lich", json={"tuyen": ["ninh_binh"], "so_ngay": 2, "so_nguoi": 2, "ngan_sach": 6000000,
                                       "ngay_bd": "2026-12-10", "bat_buoc": [next(k for k, d in enumerate(b.dd)
                                                                                 if d["ten"] == "Hang Múa")]}, headers=H).json()
    hm = next((m for n in nb.get("ngay", []) for m in n["muc"] if m.get("ten") == "Hang Múa"), {})
    kt("lich Ninh Bình co Hang Múa -> the diem co doc_bac (486–500 bac, muc nhieu)", (hm.get("doc_bac") or {}).get("muc")
       == "nhieu" and "486" in hm["doc_bac"]["ghi_chu"], hm.get("doc_bac"))
    kt("he so thong tha: nhieu x0,5, vua x0,75", LL.HE_SO_DOC_BAC == {"nhieu": 0.5, "vua": 0.75})

    # ---------------------------------------------------------------- (2) tien ich thiet yeu
    import gan_toi as GT
    goc = GT._TIEN_ICH.get("d")
    GT._TIEN_ICH["d"] = pd.DataFrame([
        dict(vung="x", kieu="y_te", ten="BV A", dia_chi="", lat=16.0010, lon=108.0, mo="", dong="", osm="n1", ngay_lay=""),
        dict(vung="x", kieu="y_te", ten="BV B", dia_chi="", lat=16.0050, lon=108.0, mo="", dong="", osm="n2", ngay_lay=""),
        dict(vung="x", kieu="nha_thuoc", ten="", dia_chi="", lat=16.0005, lon=108.0, mo="07:00", dong="22:00", osm="n3",
             ngay_lay=""),
        dict(vung="x", kieu="atm", ten="ATM X", dia_chi="", lat=16.0300, lon=108.0, mo="", dong="", osm="n4", ngay_lay=""),
    ])
    ti = GT.tien_ich_gan(16.0, 108.0, 2.0, 600, 2, moi_kieu=1)
    kt("tien ich: loc ban kinh 2 km (bo ATM 3,3 km), moi kieu 1 noi gan nhat",
       [x["ten"] for x in ti][:1] == ["BV A"] and [x["kieu"] for x in ti] == ["y_te", "nha_thuoc"], ti)
    kt("tien ich: khong ten -> dung ten kieu; nguon OpenStreetMap",
       any(x["kieu"] == "nha_thuoc" and x["ten"] and x["nguon"] == "OpenStreetMap" for x in ti), ti)
    kt("tien ich: xep y_te truoc nha_thuoc", [x["kieu"] for x in ti][:2] == ["y_te", "nha_thuoc"], ti)
    rg = c.post("/api/gan_toi", json={"lat": 16.0, "lon": 108.0, "loai": "thiet_yeu", "bk": 2}).json()
    kt("/api/gan_toi loai=thiet_yeu tra ve danh sach thiet_yeu (3 noi trong 2 km)",
       len(rg.get("thiet_yeu", [])) == 3, rg)
    kt("/api/gan_toi loai sai -> 422", c.post("/api/gan_toi", json={"lat": 16, "lon": 108, "loai": "abc"}).status_code == 422)
    GT._TIEN_ICH.pop("d", None)
    if goc is not None:
        GT._TIEN_ICH["d"] = goc
    that = GT.bang_tien_ich()
    if len(that):
        hk = b.cp.loc["ha_noi"]
        ti2 = GT.tien_ich_gan(float(hk["khach_san_lat"]), float(hk["khach_san_lon"]), 2.0, 600, 2)
        kt(f"du lieu that ({len(that)} noi): quanh khach san Hà Nội co y te / ATM",
           {"y_te", "atm"} <= {x["kieu"] for x in ti2}, [x["kieu"] for x in ti2])
    else:
        print("(bo qua) chua co ung_dung/tien_ich_osm.csv")

    # ---------------------------------------------------------------- (5) Day la dau? (nhan dien qua anh)
    import nhan_dien_anh as ND
    k0 = next(k for k, d in enumerate(b.dd) if d["vung"] == "hue" and not d.get("an"))
    d0 = b.dd[k0]
    a_gps = anh_jpeg((float(d0["lat"]), float(d0["lon"])))
    g = ND.gps_exif(a_gps)
    kt("EXIF GPS doc lai dung toa do (sai < 0,0005 do)", g and abs(g[0] - d0["lat"]) < 5e-4
       and abs(g[1] - d0["lon"]) < 5e-4, (g, d0["lat"], d0["lon"]))
    kt("anh khong EXIF -> gps None", ND.gps_exif(anh_jpeg()) is None)
    rn = c.post("/api/nhan_dien_anh", files={"anh": ("a.jpg", a_gps, "image/jpeg")})
    j = rn.json() if rn.status_code == 200 else {}
    kt("/api/nhan_dien_anh anh co GPS -> 200, cach gps/gps+anh", rn.status_code == 200
       and j.get("cach") in ("gps", "gps+anh"), (rn.status_code, rn.text[:200]))
    kt("anh co GPS -> ung vien dau la diem tai toa do do", j.get("ung_vien")
       and j["ung_vien"][0].get("ten") == d0["ten"], (d0["ten"], [u.get("ten") for u in j.get("ung_vien", [])]))
    kt("ung vien co ly_do 'cách vị trí chụp'", j.get("ung_vien") and "cách vị trí chụp" in j["ung_vien"][0].get("ly_do", ""),
       j.get("ung_vien", [{}])[0])
    rk = c.post("/api/nhan_dien_anh", files={"anh": ("b.jpg", anh_jpeg(), "image/jpeg")})
    kt("anh khong GPS -> 200, cach anh/khong, gps None", rk.status_code == 200 and rk.json().get("gps") is None
       and rk.json().get("cach") in ("anh", "khong"), rk.text[:200])
    if rk.status_code == 200 and rk.json().get("cach") == "anh":
        kt("anh mot mau tron (khong phai dia danh) -> khong goi y bua (duoi nguong CLIP)",
           len(rk.json().get("ung_vien", [])) == 0, [u.get("ten") for u in rk.json().get("ung_vien", [])])
    ci = ND._chi_muc()
    if ci is not None:
        import numpy as np
        sys.path.insert(0, os.path.join(ND.GOC, "thu_thap"))
        from anh_nhan_dien import ten_dem
        z = np.load(os.path.join(ND.MO, "chi_muc_anh.npz"))
        f_ = ten_dem(str(z["tep"][0]).replace("File:", "", 1))
        if os.path.exists(f_):
            ma0 = int(z["ma_dd"][0])
            ten0 = next((d["ten"] for d in b.dd if int(float(d.get("ma_dd", -1))) == ma0), None)
            ra = c.post("/api/nhan_dien_anh", files={"anh": ("t.jpg", open(f_, "rb").read(), "image/jpeg")}).json()
            kt("anh Commons that (khong GPS) -> cach 'anh', diem dung dung dau, ly do 'ảnh giống'",
               ra.get("cach") == "anh" and ra.get("ung_vien") and ra["ung_vien"][0]["ten"] == ten0
               and "ảnh giống" in ra["ung_vien"][0]["ly_do"], (ten0, ra))
    kt("tep khong phai anh -> 400", c.post("/api/nhan_dien_anh", files={"anh": ("x.jpg", b"khong phai anh", "image/jpeg")})
       .status_code == 400)
    kt("thieu truong anh -> 400", c.post("/api/nhan_dien_anh", data={"x": "1"}).status_code == 400)
    kt("anh > 8 MB -> 413", c.post("/api/nhan_dien_anh", files={"anh": ("l.jpg", b"0" * (8 * 1024 * 1024 + 10),
                                                                         "image/jpeg")}).status_code == 413)
    kt("khong luu anh: khong co tep moi trong thu muc tam", not any(f.endswith((".jpg", ".jpeg")) for f in os.listdir(tmp)))

    # ---------------------------------------------------------------- (03/12 dot 3) PHUOT XE MAY + THEM NGAY O VUNG MOI
    import sua_bang_cau as SBC
    for cau_, ky_vong in (("kết hợp cho tôi thêm 2 ngày ở huế", ("hue", 2, 1)),
                          ("sau 3 ngày ở quảng bình thêm 2 ngày ở huế", ("hue", 2, 1)),
                          ("“Thêm 2 ngày ở Huế sau ngày 3” (đúng như trên)", ("hue", 2, 1)),
                          ("đi Huế 2 ngày nữa", ("hue", 2, 1)),
                          ("thêm 2 ngày Huế trước Quảng Bình", ("hue", 2, 0))):
        tv_, con_ = SBC.tach_them_vung(cau_, ["phong_nha"], 3)
        kt(f"tach_them_vung: '{cau_}' -> {ky_vong}", len(tv_) == 1 and (tv_[0]["vung"], tv_[0]["so_ngay"], tv_[0]["vi_tri"])
           == ky_vong and not con_.strip(), (tv_, con_))
    tv_, con_ = SBC.tach_them_vung("bỏ Đá Nhảy và thêm 2 ngày ở Huế", ["phong_nha"], 3)
    kt("tach_them_vung: giu ve 'bỏ Đá Nhảy' cho bo sua diem", len(tv_) == 1 and con_ == "bỏ Đá Nhảy", (tv_, con_))
    kt("tach_them_vung: 'giống như Huế' / 'thăm di tích sông Hương' -> khong phai them vung",
       SBC.tach_them_vung("giống như Huế", ["phong_nha"], 3)[0] == []
       and SBC.tach_them_vung("thăm quan di tích lịch sử ngắm sông Hương", ["phong_nha"], 3)[0] == [])
    kt("tach_them_vung: qua 14 ngay -> bao loi, khong lam", SBC.tach_them_vung("thêm 3 ngày ở Huế", ["phong_nha"], 12)[0][0]
       .get("loi"))
    HP = {"x-phien": "ktPhuotXeMay0001"}
    rp = c.post("/api/mot_cau", json={"cau": "Tôi muốn đi phượt bằng xe máy từ Đà Nẵng đến Quảng Bình với 2 người ngân sách "
                                             "10 triệu hãy cho tôi lịch trình cho 3 ngày", "ngay_bd": "2026-12-17"},
               headers=HP).json()
    cp_ = {x["khoan"]: x for x in rp["lich"]["chi_phi"]}
    kh_ = next((x for k_, x in cp_.items() if k_.startswith("Đi lại khứ hồi")), {})
    kt("phuot xe may tu Da Nang: chang di / ve = xe may tu chay (tien xang), khong phai xe khach",
       "xe máy (tự chạy)" in kh_.get("cach", "") and "xe khách" not in kh_.get("cach", "") and kh_.get("tien", 1e9) < 600_000, kh_)
    kt("phuot xe may: khong tinh 'Thuê xe theo ngày'", "Thuê xe theo ngày" not in cp_, list(cp_))
    kt("phuot xe may: chip 'App hieu la' ghi ro tu chay", any("tự chạy xe máy" in g for g in rp["hieu"].get("ghi_chu", [])))
    kt("thue xe may tai cho (khong noi phuot) van tinh thue xe", "Thuê xe theo ngày" in {x["khoan"] for x in c.post(
        "/api/mot_cau", json={"cau": "Huế 2 ngày 2 người 5 triệu đi xe máy", "ngay_bd": "2026-12-17"},
        headers={"x-phien": "ktThueXeMay00001"}).json()["lich"]["chi_phi"]})
    rs = c.post("/api/sua_bang_cau", json={"cau": "sau 3 ngày ở quảng bình thêm 2 ngày ở huế", "ap_dung": True},
                headers=HP).json()
    ls = rs.get("lich") or {}
    kt("them 2 ngay o Hue: tuyen Quang Binh -> Hue, 5 ngay, ngay 4-5 o Hue", [t["ma"] for t in ls.get("tuyen", [])]
       == ["phong_nha", "hue"] and ls.get("so_ngay") == 5 and [n.get("vung") for n in ls["ngay"]][3:] == ["hue", "hue"],
       (rs.get("ket_qua"), [n.get("vung") for n in ls.get("ngay", [])]))
    kt("them ngay: giu so nguoi, ngan sach, xe may tu chay; chang Phong Nha -> Hue bang xe may",
       ls.get("so_nguoi") == 2 and ls.get("ngan_sach") == 10_000_000 and
       "xe máy (tự chạy)" in str((ls["ngay"][3].get("di_chuyen") or {}).get("phuong_tien")), ls["ngay"][3].get("di_chuyen"))
    kt("them ngay: Hue co diem di tich (Đại Nội / lăng)", any(m.get("ten") in ("Đại Nội – Kinh thành Huế", "Lăng Tự Đức",
                                                                         "Lăng Khải Định", "Lăng Minh Mạng")
                                                          for n in ls["ngay"][3:] for m in n["muc"]))
    kt("them ngay: thong bao 'Đã thêm 2 ngày ở Huế (ngày 4–5)'", any("Đã thêm 2 ngày ở Huế (ngày 4–5)" in t
                                                                    for t in rs.get("ket_qua", [])), rs.get("ket_qua"))
    import tro_ly_ai as TLA
    kt("tro ly: mo ta cong cu sua_lich nhac 'thêm 2 ngày ở Huế'", any(t[0] == "sua_lich" and "thêm 2 ngày ở Huế" in t[1]
                                                                    for t in TLA.CONG_CU) if hasattr(TLA, "CONG_CU") else True)
    ht_ = c.post("/api/hoan_tac", json={}, headers=HP).json()
    kt("hoan tac -> ve 3 ngay Quang Binh", ht_["lich"]["so_ngay"] == 3 and [t["ma"] for t in ht_["lich"]["tuyen"]] == ["phong_nha"])

    # ---------------------------------------------------------------- (04/12) SUA THEO VUNG: them / bot ngay, bo, doi thu tu
    import sua_vung as SV
    T_, N_ = ["phong_nha", "hue"], [3, 2]
    for cau_, ky in (("thêm 1 ngày ở Quảng Bình", ("them_ngay_vung", "phong_nha", 1)),
                     ("ở Huế thêm 1 ngày", ("them_ngay_vung", "hue", 1)),
                     ("bớt 1 ngày ở Huế", ("them_ngay_vung", "hue", -1)),
                     ("thêm 1 ngày nữa", ("them_ngay_vung", "hue", 1)),
                     ("không đi Huế nữa", ("bo_vung", "hue", None)),
                     ("đi Huế trước rồi mới Quảng Bình", ("doi_thu_tu", None, None)),
                     ("Quảng Bình sau Huế", ("doi_thu_tu", None, None))):
        x_, con_ = SV.tach_sua_vung(cau_, T_, N_)
        ok_ = len(x_) == 1 and x_[0]["loai"] == ky[0] and not con_.strip() and (
            ky[0] != "them_ngay_vung" or (x_[0]["vung"], x_[0]["so_ngay"]) == ky[1:]) and (
            ky[0] != "bo_vung" or x_[0]["vung"] == ky[1]) and (
            ky[0] != "doi_thu_tu" or x_[0]["tuyen"] == ["hue", "phong_nha"])
        kt(f"tach_sua_vung: '{cau_}' -> {ky}", ok_, (x_, con_))
    kt("tach_sua_vung: 'bỏ Đại Nội' (diem) / 'thêm 2 ngày ở Hà Nội' (vung moi) -> khong dung",
       SV.tach_sua_vung("bỏ Đại Nội", T_, N_)[0] == [] and SV.tach_sua_vung("thêm 2 ngày ở Hà Nội", T_, N_)[0] == [])
    kt("tach_them_vung 'sau ngày 3' -> chen sau Quang Binh (vi_tri 1); 'trước ngày 1' -> dau chuyen",
       SBC.tach_them_vung("thêm 2 ngày ở Đà Lạt sau ngày 3", T_, 5, nmv=N_)[0][0]["vi_tri"] == 1
       and SBC.tach_them_vung("thêm 1 ngày ở Đà Lạt trước ngày 1", T_, 5, nmv=N_)[0][0]["vi_tri"] == 0)
    c.post("/api/sua_bang_cau", json={"cau": "thêm 2 ngày ở Huế", "ap_dung": True}, headers=HP)

    def lt_(cau_):
        r_ = c.post("/api/sua_bang_cau", json={"cau": cau_, "ap_dung": True}, headers=HP).json()
        l_ = r_.get("lich") or {}
        return r_, [t["ma"] for t in l_.get("tuyen", [])], [n.get("vung") for n in l_.get("ngay", [])]
    r_, tu_, ng_ = lt_("thêm 1 ngày ở Quảng Bình")
    kt("API: 'thêm 1 ngày ở Quảng Bình' -> QB 4 ngay + Hue 2 ngay", ng_ == ["phong_nha"] * 4 + ["hue"] * 2, (r_.get("ket_qua"), ng_))
    r_, tu_, ng_ = lt_("bớt 1 ngày ở Huế")
    kt("API: 'bớt 1 ngày ở Huế' -> Hue 1 ngay", ng_ == ["phong_nha"] * 4 + ["hue"], (r_.get("ket_qua"), ng_))
    r_, tu_, ng_ = lt_("bớt 1 ngày ở Huế")
    kt("API: bot khi Hue con 1 ngay -> khong lam, goi y 'bỏ Huế'", ng_ == ["phong_nha"] * 4 + ["hue"]
       and any("bỏ Huế" in t for t in r_.get("ket_qua", [])), r_.get("ket_qua"))
    r_, tu_, ng_ = lt_("đi Huế trước rồi mới Quảng Bình")
    kt("API: doi thu tu -> Hue truoc (1 ngay) roi QB (4 ngay)", tu_ == ["hue", "phong_nha"] and ng_ == ["hue"] + ["phong_nha"] * 4,
       (r_.get("ket_qua"), tu_, ng_))
    r_, tu_, ng_ = lt_("không đi Huế nữa")
    kt("API: 'không đi Huế nữa' -> chi con QB 4 ngay", tu_ == ["phong_nha"] and len(ng_) == 4, (r_.get("ket_qua"), tu_, ng_))
    r_, tu_, ng_ = lt_("bỏ Quảng Bình")
    kt("API: bo vung duy nhat -> khong lam (giu lich), bao chi co mot vung", tu_ == ["phong_nha"] and any("một vùng" in t for t in r_.get("ket_qua", [])), r_.get("ket_qua") or r_.get("khong_hieu"))
    hh = [c.post("/api/hoan_tac", json={}, headers=HP).json() for _ in range(5)]
    kt("hoan tac: 5 buoc that (lenh khong lam duoc KHONG ghi buoc hoan tac) -> ve QB 3 ngay",
       hh[-1].get("lich", {}).get("so_ngay") == 3 and "bỏ Quảng Bình" not in str([h.get("thong_bao") for h in hh])
       and str([h.get("thong_bao") for h in hh]).count("bớt 1 ngày") == 1,
       ([h.get("thong_bao") for h in hh], hh[-1].get("lich", {}).get("so_ngay")))

    # ---------------------------------------------------------------- (04/12) GIO DOAN TOUR DEN
    import gio_tour as GTO
    kt("gio_tour: >= 100 diem co du lieu (>= 5 lich trinh tour)", len(GTO.bang()) >= 100, len(GTO.bang()))
    ma_ca = next(int(float(d["ma_dd"])) for d in b.dd if d["ten"] == "Cầu sông Hàn (cầu quay)")
    xg = GTO.cua(ma_ca)
    kt("gio_tour: Cau song Han (cau quay) - doan tour dong nhat 18–20h", xg and xg["khung"][xg["ty_le"].index(1.0)] == "18–20h", xg)
    dg1, dg2 = GTO.danh_gia_luc_den(xg, "19:15", "19:00", "23:30"), GTO.danh_gia_luc_den(xg, "07:00", "", "")
    kt("gio_tour: 19:15 -> dong; 7:00 -> khong phai dong", dg1["luc_den"] == "dong" and dg2["luc_den"] != "dong", (dg1, dg2))
    kt("gio_tour: goi y khung vang chi trong gio mo cua", all(int(k.split("–")[0]) >= 19 for k in dg1["goi_y_khung"])
       or not dg1["goi_y_khung"], dg1)
    kt("gio_tour: diem khong du lieu -> None", GTO.cua(-1) is None and GTO.danh_gia_luc_den(None, "10:00") is None)
    ct_ = c.get(f"/api/dia_diem/{next(k for k, d in enumerate(b.dd) if d['ten'] == 'Cầu sông Hàn (cầu quay)')}").json()
    kt("API chi tiet dia diem co gio_tour (8 khung, max = 1)", (ct_.get("gio_tour") or {}).get("ty_le") and
       len(ct_["gio_tour"]["ty_le"]) == 8 and max(ct_["gio_tour"]["ty_le"]) == 1.0, ct_.get("gio_tour"))

    # ---------------------------------------------------------------- (04/12) XE LAN (OSM + bang leo bac)
    import lap_lich_vn as LX
    bxl = LX.xe_lan_bang()
    kt("xe_lan_osm.csv: >= 10 diem co the wheelchair (ghep theo ten chat), moi dong co link osm", len(bxl) >= 10
       and all(v["osm"].startswith(("node/", "way/", "relation/")) for v in bxl.values()), len(bxl))
    kt("muc_xe_lan: Hang Múa -> kho (suy tu leo bac); diem khong du lieu -> None",
       LX.muc_xe_lan("Hang Múa", "ninh_binh") == ("doc_nhieu", "doc_bac") and LX.muc_xe_lan("Không có điểm này", "hue") == (None, None))
    k_osm = next((k for k, d in enumerate(b.dd) if (d["ten"], d["vung"]) in bxl), None)
    ct_x = c.get(f"/api/dia_diem/{k_osm}").json() if k_osm is not None else {}
    kt("API chi tiet: diem co the OSM -> xe_lan.nguon = osm + link openstreetmap.org",
       (ct_x.get("xe_lan") or {}).get("nguon") == "osm" and "openstreetmap.org/" in (ct_x["xe_lan"].get("osm") or ""),
       ct_x.get("xe_lan"))
    rx = c.post("/api/mot_cau", json={"cau": "Hà Nội 2 ngày 2 người 6 triệu, mẹ tôi đi xe lăn", "ngay_bd": "2026-12-20"},
                headers={"x-phien": "ktXeLan00000001"}).json()
    kt("cau co 'xe lăn' -> chip hieu + canh bao 'Đi bằng xe lăn: N/M điểm…'",
       any("xe lăn" in g for g in rx["hieu"].get("ghi_chu", [])) and any(str(x).startswith("Đi bằng xe lăn") for x in
                                                                        rx["lich"].get("canh_bao", [])),
       (rx["hieu"].get("ghi_chu"), rx["lich"].get("canh_bao")))
    ten_x = [m["ten"] for n in rx["lich"]["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"]
    kt("che do xe lan: khong xep diem OSM ghi wheelchair=no", not [t for t in ten_x if (bxl.get((t, "ha_noi")) or {})
                                                                   .get("muc") == "no"], ten_x)

    # ---------------------------------------------------------------- MUC 5: cung sua lich
    import tai_khoan as TK
    A, B2, C3 = TestClient(main.app), TestClient(main.app), TestClient(main.app)
    for cl, e, t in ((A, "chu@kt.vn", "Chủ"), (B2, "ban@kt.vn", "Bạn B"), (C3, "la@kt.vn", "Người lạ")):
        kt(f"dang ky {t}", cl.post("/api/tk/dang_ky", json={"email": e, "ten": t, "mat_khau": "Kt@12345678"}).status_code == 200)
    HA, HB = {"x-phien": "ktCungSuaA000001"}, {"x-phien": "ktCungSuaB000001"}
    A.post("/api/lap_lich", json={"tuyen": ["hue"], "so_ngay": 2, "so_nguoi": 2, "ngan_sach": 6000000,
                                  "ngay_bd": "2026-12-10"}, headers=HA)
    id_l = A.post("/api/tk/lich", json={"ten": "Huế nhóm"}, headers=HA).json()["id"]
    ma = A.post(f"/api/tk/lich/{id_l}/cung_sua").json().get("ma")
    kt("chu tao link moi", bool(ma) and A.post(f"/api/tk/lich/{id_l}/cung_sua").json()["ma"] == ma)
    kt("nguoi chua dang nhap khong tham gia duoc", TestClient(main.app).post(f"/api/cung_sua/{ma}").status_code == 401)
    kt("B mo link -> tham gia, nhan id lich", B2.post(f"/api/cung_sua/{ma}").json().get("id") == id_l)
    dsb = B2.get("/api/tk/lich").json()["ds"]
    kt("danh sach cua B co lich chung (chung=1, ten_chu)", any(x["id"] == id_l and x["chung"] == 1 and x["ten_chu"] == "Chủ"
                                                               for x in dsb), dsb)
    kt("nguoi la (khong co link) khong xem / mo duoc", C3.get(f"/api/tk/lich/{id_l}").status_code == 404
       and C3.post(f"/api/tk/lich/{id_l}/mo", headers={"x-phien": "ktCungSuaC000001"}).status_code == 404)
    ma_a = A.post(f"/api/tk/lich/{id_l}/mo", headers=HA).json()
    ma_b = B2.post(f"/api/tk/lich/{id_l}/mo", headers=HB).json()
    kt("ca hai mo cung phien ban 0, vai tro chu / thanh_vien", ma_a["thong_tin"]["phien_ban"] == 0
       and ma_b["thong_tin"]["phien_ban"] == 0 and ma_b["thong_tin"]["vai_tro"] == "thanh_vien"
       and ma_a["thong_tin"]["vai_tro"] == "chu", (ma_a["thong_tin"], ma_b["thong_tin"]))
    k_bo = next(m["ma"] for n in ma_b["lich"]["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh")
    B2.post("/api/hanh_dong", json={"loai": "bo", "ma": k_bo, "i_ngay": 0}, headers=HB)
    rb = B2.post("/api/tk/lich", json={"id": id_l, "phien_ban": 0}, headers=HB)
    kt("B luu de (phien ban 0 -> 1)", rb.status_code == 200 and rb.json().get("phien_ban") == 1, rb.text[:200])
    k_bo2 = next(m["ma"] for n in ma_a["lich"]["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh" and m["ma"] != k_bo)
    A.post("/api/hanh_dong", json={"loai": "bo", "ma": k_bo2, "i_ngay": 0}, headers=HA)
    ra = A.post("/api/tk/lich", json={"id": id_l, "phien_ban": 0}, headers=HA)
    kt("A luu voi phien ban cu -> 409, bao ten B, KHONG ghi de", ra.status_code == 409 and "Bạn B" in ra.text, ra.text[:300])
    kt("lich van la ban cua B", TK.lay_lich(TK.ket_noi().execute("SELECT id FROM nguoi_dung WHERE email='chu@kt.vn'")
                                             .fetchone()[0], id_l)[0]["phien_ban"] == 1)
    ma_a2 = A.post(f"/api/tk/lich/{id_l}/mo", headers=HA).json()
    kt("A mo lai ban moi (phien ban 1, khong con diem B da bo)", ma_a2["thong_tin"]["phien_ban"] == 1 and not any(
        m.get("ma") == k_bo for n in ma_a2["lich"]["ngay"] for m in n["muc"]), ma_a2["thong_tin"])
    tt_ = A.get(f"/api/tk/lich/{id_l}/cung_sua").json()
    kt("lich su luu: Bạn B, tom tat co 'bỏ <diem>'", tt_["lich_su"] and tt_["lich_su"][0]["ten_nd"] == "Bạn B"
       and "bỏ " in tt_["lich_su"][0]["tom_tat"], tt_["lich_su"])
    kt("chu thay thanh vien + ma moi; B khong thay ma moi", [v["ten"] for v in tt_["thanh_vien"]] == ["Bạn B"]
       and tt_["ma_moi"] == ma and B2.get(f"/api/tk/lich/{id_l}/cung_sua").json()["ma_moi"] is None)
    kt("B dung chung chi tieu cua chuyen", B2.get(f"/api/tk/lich/{id_l}/chi_tieu").status_code == 200)
    kt("B khong doi ten / xoa / bat chia se lich cua A", B2.patch(f"/api/tk/lich/{id_l}", json={"ten": "x"}).status_code == 404
       and B2.delete(f"/api/tk/lich/{id_l}").status_code == 404
       and B2.post(f"/api/tk/lich/{id_l}/chia_se", json={"bat": True}).status_code in (403, 404)
       and B2.post(f"/api/tk/lich/{id_l}/cung_sua").status_code == 403)
    A.post(f"/api/tk/lich/{id_l}/cung_sua?doi=true")
    kt("doi link -> link cu het hieu luc", C3.post(f"/api/cung_sua/{ma}").status_code == 404)
    id_b = (B2.get("/api/tk/toi").json().get("nguoi_dung") or {}).get("id") or TK.ket_noi().execute("SELECT id FROM nguoi_dung WHERE email='ban@kt.vn'").fetchone()[0]
    kt("B tu roi lich", B2.delete(f"/api/tk/lich/{id_l}/cung_sua/{id_b}").status_code == 200
       and not any(x["id"] == id_l for x in B2.get("/api/tk/lich").json()["ds"]))
    kt("roi roi -> B khong mo duoc nua", B2.post(f"/api/tk/lich/{id_l}/mo", headers=HB).status_code == 404)
    kt("tom_tat_thay_doi: them / bo / doi thu tu", TK.tom_tat_thay_doi(
        {"ngay": [{"muc": [{"loai_nut": "dia_danh", "ten": "A"}, {"loai_nut": "dia_danh", "ten": "B"}]}]},
        {"ngay": [{"muc": [{"loai_nut": "dia_danh", "ten": "B"}, {"loai_nut": "dia_danh", "ten": "C"}]}]}) == "thêm C; bỏ A"
       and TK.tom_tat_thay_doi({"ngay": [{"muc": [{"loai_nut": "dia_danh", "ten": "A"}, {"loai_nut": "dia_danh", "ten": "B"}]}]},
                               {"ngay": [{"muc": [{"loai_nut": "dia_danh", "ten": "B"}, {"loai_nut": "dia_danh", "ten": "A"}]}]})
       == "đổi ngày / thứ tự điểm")

print(f"\n{dem[1]}/{dem[0]} dung")
sys.exit(0 if dem[0] == dem[1] else 1)

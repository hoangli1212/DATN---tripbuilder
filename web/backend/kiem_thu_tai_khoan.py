# -*- coding: utf-8 -*-
"""
KIEM THU TAI KHOAN + QUAN TRI (11/2026) qua API that (FastAPI TestClient, nap mo hinh that ~30-60 s).
Dung CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB trong thu muc tam) -> KHONG dong vao tai_khoan.db / hanh_vi.db that.

CHAY (tu tripbuilder\\web\\backend):
    ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tai_khoan.py
"""
import datetime as dt
import os
import sys
import tempfile
import time

TMP = tempfile.mkdtemp(prefix="kt_tk_")
os.environ.setdefault("ANH_THEM", "0")          # khong goi Commons that khi kiem thu
os.environ["TAI_KHOAN_DB"] = os.path.join(TMP, "tai_khoan.db")
os.environ["HANH_VI_DB"] = os.path.join(TMP, "hanh_vi.db")
os.environ.setdefault("SO_BO_LAP", "2")
import json as _json
_json.dump(dict(smtp_host="smtp.khong-gui-that.invalid", smtp_port=587, smtp_from="khong-tra-loi@vidu.vn",
                app_url="http://localhost:8000"), open(os.path.join(TMP, "email.json"), "w"))
os.environ["CAU_HINH_EMAIL"] = os.path.join(TMP, "email.json")     # cau hinh gia; gui_email bi thay khi kiem thu
os.environ["TU_BAT_NHUNG"] = "0"           # khong tu bat may chu nhung cau e5 khi kiem thu (NHUNG_PYTHON sai khong du: backend dung venv khac)
os.environ.setdefault("SO_LOI_GIAI", "150")

from fastapi.testclient import TestClient  # noqa: E402

os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
import main  # noqa: E402
import tai_khoan as tk  # noqa: E402

KQ = []


def dd0_ten(k):
    return main.dv._b0.dd[k]["ten"]


def kiem(ten, dk, chi_tiet=""):
    KQ.append((ten, bool(dk)))
    print(("DAT  " if dk else "TRUOT") + f" {ten}" + (f"  [{chi_tiet}]" if not dk and chi_tiet else ""))


def main_():
    assert tk.DB.startswith(TMP)
    with TestClient(main.app) as kh, TestClient(main.app) as qt:
        H = {"X-Phien": "kt_nguoi_1"}
        # ---------------------------------------------------------------- dang ky / dang nhap
        r = kh.post("/api/tk/dang_ky", json=dict(email="a@vidu.vn", ten="An", mat_khau="ngan"))
        kiem("mat khau ngan bi tu choi", r.status_code == 400, r.text)
        r = kh.post("/api/tk/dang_ky", json=dict(email="khong-phai-email", ten="An", mat_khau="matkhau123"))
        kiem("email sai dinh dang bi tu choi", r.status_code == 400, r.text)
        r = kh.post("/api/tk/dang_ky", json=dict(email="A@ViDu.vn", ten="An", mat_khau="matkhau123"), headers=H)
        kiem("dang ky thanh cong + tu dang nhap (cookie HttpOnly)", r.status_code == 200 and "tb_tk" in kh.cookies
             and "httponly" in r.headers.get("set-cookie", "").lower(), r.text)
        kiem("email chuan hoa chu thuong", r.json()["nguoi_dung"]["email"] == "a@vidu.vn")
        r = qt.post("/api/tk/dang_ky", json=dict(email="a@vidu.vn", mat_khau="matkhau123"))
        kiem("trung email -> 409", r.status_code == 409, r.text)
        with tk.ket_noi() as c:
            mk = c.execute("SELECT mat_khau FROM nguoi_dung WHERE email = 'a@vidu.vn'").fetchone()[0]
        kiem("mat khau luu dang bam PBKDF2 (khong luu ban ro)", mk.startswith("pbkdf2_sha256$") and "matkhau123" not in mk)
        kiem("/tk/toi tra nguoi dung", kh.get("/api/tk/toi").json()["nguoi_dung"]["ten"] == "An")
        kiem("nguoi thuong KHONG vao duoc API quan tri", kh.get("/api/qt/tong_quan").status_code == 403)
        kiem("chua dang nhap -> 401", qt.get("/api/tk/lich").status_code == 401)
        r = qt.post("/api/tk/dang_nhap", json=dict(email="a@vidu.vn", mat_khau="sai12345"))
        kiem("sai mat khau -> 401, thong bao chung", r.status_code == 401 and "Email hoặc mật khẩu" in r.json()["detail"])
        for _ in range(5):
            qt.post("/api/tk/dang_nhap", json=dict(email="do@vidu.vn", mat_khau="sai12345"))
        r = qt.post("/api/tk/dang_nhap", json=dict(email="do@vidu.vn", mat_khau="sai12345"))
        kiem("sai qua 5 lan -> tam khoa 429", r.status_code == 429, r.text)
        # ---------------------------------------------------------------- quan tri vien (tao bang dong lenh)
        tk.tao_quan_tri("admin@vidu.vn", "Quản trị", "quantri123")
        r = qt.post("/api/tk/dang_nhap", json=dict(email="admin@vidu.vn", mat_khau="quantri123"))
        kiem("quan tri vien dang nhap", r.status_code == 200 and r.json()["nguoi_dung"]["vai_tro"] == "admin", r.text)
        # cho mo hinh nap xong
        t0 = time.time()
        while not main.dv.san_sang.is_set() and time.time() - t0 < 300:
            time.sleep(1)
        kiem("mo hinh nap xong", main.dv.san_sang.is_set() and not main.dv.loi_khoi_dong, main.dv.loi_khoi_dong)
        # ---------------------------------------------------------------- lap lich -> luu -> mo lai -> sua tiep
        ngay = (dt.date.today() + dt.timedelta(days=20)).isoformat()
        r = kh.post("/api/lap_lich", headers=H, json=dict(tuyen=["hue"], so_ngay=2, so_nguoi=2, ngan_sach=6e6, ngay_bd=ngay))
        kiem("lap lich Hue 2 ngay", r.status_code == 200 and not r.json().get("loi"), r.text[:200])
        lich_goc = r.json()
        r = kh.post("/api/tk/lich", headers=H, json=dict(ten="Huế cuối tuần"))
        kiem("luu lich vao tai khoan", r.status_code == 200, r.text)
        id_lich = r.json()["id"]
        ds = kh.get("/api/tk/lich").json()["ds"]
        kiem("danh sach lich co 1 lich, dung ten / so ngay", len(ds) == 1 and ds[0]["ten"] == "Huế cuối tuần"
             and ds[0]["so_ngay"] == 2 and ds[0]["tuyen"] == "Huế")
        r = kh.get(f"/api/tk/lich/{id_lich}")
        kiem("xem ban chup lich", r.status_code == 200 and len(r.json()["lich"]["ngay"]) == 2)
        kiem("nguoi khac KHONG xem duoc lich cua minh", qt.get(f"/api/tk/lich/{id_lich}").status_code == 404)
        H2 = {"X-Phien": "kt_nguoi_1_may_khac"}
        r = kh.post(f"/api/tk/lich/{id_lich}/mo", headers=H2)
        ten_goc = [x["ten"] for n in lich_goc["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"]
        ten_mo = [x["ten"] for n in r.json()["lich"]["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"]
        kiem("mo lai lich o phien khac -> dung cac diem cu", r.status_code == 200 and ten_mo == ten_goc, r.text[:200])
        ma0 = next(x["ma"] for x in r.json()["lich"]["ngay"][0]["muc"] if x.get("loai_nut") == "dia_danh")
        r = kh.post("/api/hanh_dong", headers=H2, json=dict(loai="bo", ma=ma0, i_ngay=0))
        kiem("sua tiep lich da mo (Khong thich 1 diem)", r.status_code == 200 and ma0 not in [
            x.get("ma") for n in r.json()["lich"]["ngay"] for x in n["muc"]], r.text[:200])
        r = kh.post("/api/tk/lich", headers=H2, json=dict(id=id_lich, ten="Huế cuối tuần (sửa)"))
        kiem("ghi de lich da luu sau khi sua", r.status_code == 200 and len(kh.get("/api/tk/lich").json()["ds"]) == 1)
        r = kh.get(f"/api/xuat/ics?phien={H2['X-Phien']}")
        kiem("xuat .ics lich da mo lai", r.status_code == 200 and b"BEGIN:VCALENDAR" in r.content)
        kiem("doi ten lich", kh.patch(f"/api/tk/lich/{id_lich}", json=dict(ten="Huế 2N")).status_code == 200
             and kh.get("/api/tk/lich").json()["ds"][0]["ten"] == "Huế 2N")
        # ---------------------------------------------------------------- tien ich chuyen di
        r = kh.get(f"/api/dia_diem/{ma0}")
        kiem("chi tiet dia diem (gio, gia, lien quan, gan day)", r.status_code == 200 and r.json()["ten"] ==
             main.dv._b0.dd[ma0]["ten"] and "gan_day" in r.json() and r.json()["danh_gia"]["so"] == 0, r.text[:200])
        kiem("khach chua dang nhap van xem duoc chi tiet", qt.get(f"/api/dia_diem/{ma0}").status_code == 200)
        r = kh.post(f"/api/dia_diem/{ma0}/danh_gia", json=dict(sao=4, noi_dung="Đẹp, nên đi sáng sớm"))
        kiem("viet danh gia", r.status_code == 200 and r.json()["so"] == 1 and r.json()["tb"] == 4.0, r.text)
        r = kh.post(f"/api/dia_diem/{ma0}/danh_gia", json=dict(sao=5, noi_dung="Sửa lại: rất đẹp"))
        kiem("sua danh gia (moi nguoi 1 danh gia / diem)", r.json()["so"] == 1 and r.json()["tb"] == 5.0)
        kiem("sao ngoai 1-5 bi tu choi", kh.post(f"/api/dia_diem/{ma0}/danh_gia", json=dict(sao=6)).status_code == 422)
        kiem("chua dang nhap khong danh gia duoc", TestClient(main.app).post(f"/api/dia_diem/{ma0}/danh_gia",
                                                                              json=dict(sao=3)).status_code == 401)
        kiem("yeu thich", kh.post(f"/api/dia_diem/{ma0}/yeu_thich", json=dict(co=True)).status_code == 200
             and kh.get("/api/tk/yeu_thich").json()["ds"][0]["ten"] == dd0_ten(ma0)
             and kh.get(f"/api/dia_diem/{ma0}").json()["danh_gia"]["yeu_thich"] is True)
        # chia se
        r = kh.post(f"/api/tk/lich/{id_lich}/chia_se", json=dict(bat=True))
        ma_cs = r.json().get("ma_chia_se")
        kiem("bat chia se -> co ma", r.status_code == 200 and ma_cs and len(ma_cs) >= 12)
        an_danh = TestClient(main.app)
        r = an_danh.get(f"/api/chia_se/{ma_cs}")
        kiem("nguoi khong dang nhap xem duoc lich chia se, khong lo email", r.status_code == 200
             and len(r.json()["lich"]["ngay"]) == 2 and "vidu.vn" not in r.text)
        r = qt.post(f"/api/chia_se/{ma_cs}/sao_chep")
        kiem("nguoi khac sao chep lich chia se vao tai khoan", r.status_code == 200
             and qt.get("/api/tk/lich").json()["ds"][0]["ten"].endswith("(bản sao)"))
        ma_moi = kh.post(f"/api/tk/lich/{id_lich}/chia_se/doi").json()["ma_chia_se"]
        kiem("doi link -> link cu het hieu luc", an_danh.get(f"/api/chia_se/{ma_cs}").status_code == 404
             and an_danh.get(f"/api/chia_se/{ma_moi}").status_code == 200)
        kh.post(f"/api/tk/lich/{id_lich}/chia_se", json=dict(bat=False))
        kiem("tat chia se", an_danh.get(f"/api/chia_se/{ma_moi}").status_code == 404)
        kiem("nguoi khac khong bat chia se lich cua minh duoc",
             qt.post(f"/api/tk/lich/{id_lich}/chia_se", json=dict(bat=True)).status_code == 404)
        # chi tieu
        r = kh.put(f"/api/tk/lich/{id_lich}/thanh_vien", json=dict(ds=["An", "Bình", "Chi"]))
        kiem("dat thanh vien nhom", r.status_code == 200 and r.json()["thanh_vien"] == ["An", "Bình", "Chi"], r.text)
        kh.post(f"/api/tk/lich/{id_lich}/chi_tieu", json=dict(hang_muc="luu_tru", so_tien=900000, nguoi_tra="An"))
        r = kh.post(f"/api/tk/lich/{id_lich}/chi_tieu", json=dict(hang_muc="an_uong", so_tien=300000, nguoi_tra="Bình",
                                                                   chia_cho=["An", "Bình"]))
        sc = r.json()
        kiem("so chi tieu: tong + theo hang muc", sc["tong"] == 1200000 and
             next(x for x in sc["theo_hang_muc"] if x["ma"] == "luu_tru")["thuc_te"] == 900000)
        # An tra 900 chia 3 (300 moi nguoi) + an 150 -> phai tra 450, da tra 900 -> +450; Binh: tra 300, phai 450 -> -150;
        # Chi: phai 300 -> -300  => Binh -> An 150k, Chi -> An 300k
        tt_ = sorted((x["tu"], x["den"], x["so_tien"]) for x in sc["thanh_toan"])
        kiem("tinh ai tra ai dung", tt_ == [("Bình", "An", 150000), ("Chi", "An", 300000)], str(tt_))
        kiem("nguoi tra ngoai nhom bi tu choi", kh.post(f"/api/tk/lich/{id_lich}/chi_tieu", json=dict(
            hang_muc="khac", so_tien=1000, nguoi_tra="Lạ")).status_code == 400)
        kiem("xoa khoan chi", kh.delete(f"/api/tk/lich/{id_lich}/chi_tieu/{sc['ds'][0]['id']}").json()["tong"] == 300000)
        kiem("nguoi khac khong xem duoc chi tieu", qt.get(f"/api/tk/lich/{id_lich}/chi_tieu").status_code == 404)
        # hanh ly
        r = kh.get(f"/api/tk/lich/{id_lich}/hanh_ly")
        ds_hl = r.json()["ds"]
        kiem("hanh ly tu goi y lan dau", r.status_code == 200 and len(ds_hl) >= 15 and
             any(x["ten"] == "CCCD / hộ chiếu" for x in ds_hl), r.text[:200])
        kiem("tick hanh ly", kh.patch(f"/api/tk/lich/{id_lich}/hanh_ly/{ds_hl[0]['id']}", json=dict(xong=True)).status_code == 200)
        kh.post(f"/api/tk/lich/{id_lich}/hanh_ly", json=dict(nhom="Khác", ten="Máy ảnh"))
        r = kh.post(f"/api/tk/lich/{id_lich}/hanh_ly/goi_y")
        kiem("goi y lai khong nhan doi, giu dau tick + mon tu them", r.json()["them"] == 0 and
             any(x["ten"] == "Máy ảnh" for x in r.json()["ds"]) and
             next(x for x in r.json()["ds"] if x["id"] == ds_hl[0]["id"])["xong"] == 1)
        # dat cho
        r = kh.post(f"/api/tk/lich/{id_lich}/dat_cho", json=dict(loai="bay", ten="VN1541 Hà Nội → Huế", ma_dat_cho="ABC123",
                                                                  bat_dau="2026-12-02T07:00", ket_thuc="2026-12-02T08:15"))
        kiem("them dat cho", r.status_code == 200 and r.json()["ds"][0]["ma_dat_cho"] == "ABC123", r.text)
        kiem("ket thuc truoc bat dau bi tu choi", kh.post(f"/api/tk/lich/{id_lich}/dat_cho", json=dict(
            loai="khach_san", ten="KS", bat_dau="2026-12-03T14:00", ket_thuc="2026-12-02T12:00")).status_code == 400)
        ti_ = kh.get(f"/api/tk/lich/{id_lich}/tien_ich").json()
        kiem("tom tat tien ich chuyen + so khan cap", ti_["so_dat_cho"] == 1 and ti_["so_chi_tieu"] == 1
             and any(x["so"] == "115" for x in ti_["khan_cap"]))
        # ---------------------------------------------------------------- bao loi -> quan tri sua dia diem
        dd = main.dv._b0.dd[ma0]
        r = kh.post("/api/tk/bao_loi", json=dict(vung=dd["vung"], ten=dd["ten"], ma=ma0, loai="gia",
                                                   noi_dung="Giá vé hiện là 123.000 đ"))
        kiem("nguoi dung gui bao loi", r.status_code == 200, r.text)
        id_bao = r.json()["id"]
        bl = qt.get("/api/qt/bao_loi?trang_thai=cho").json()
        kiem("quan tri thay bao loi dang cho", bl["tong"] == 1 and bl["ds"][0]["ten"] == dd["ten"])
        gia_cu = dd["gia_ve"]
        r = qt.post("/api/qt/dia_diem", json=dict(vung=dd["vung"], ten=dd["ten"], truong="gia_ve", gia_tri="123000",
                                                    ly_do="theo báo lỗi", id_bao=id_bao))
        kiem("quan tri sua gia ve", r.status_code == 200, r.text)
        kiem("gia moi ap ngay vao ban goc", main.dv._b0.dd[ma0]["gia_ve"] == 123000.0)
        with main.dv.khoa_lap as b_:
            kiem("ban sao bo lap lich nhan gia moi khi duoc muon", b_.dd[ma0]["gia_ve"] == 123000.0)
        kiem("bao loi chuyen sang da_sua", kh.get("/api/tk/bao_loi").json()["ds"][0]["trang_thai"] == "da_sua")
        r = qt.post("/api/qt/dia_diem", json=dict(vung=dd["vung"], ten=dd["ten"], truong="mo_dong", gia_tri="25:00-7:00"))
        kiem("gio mo cua sai dinh dang bi tu choi", r.status_code == 400)
        r = qt.post("/api/qt/dia_diem", json=dict(vung=dd["vung"], ten=dd["ten"], truong="loai_bo", ly_do="đóng cửa"))
        kiem("quan tri loai diem khoi goi y", r.status_code == 200 and ma0 in main.dv._b0.loai_bo)
        r = kh.post("/api/lap_lich", headers=H, json=dict(tuyen=["hue"], so_ngay=2, so_nguoi=2, ngan_sach=6e6, ngay_bd=ngay))
        kiem("lich lap sau do KHONG con diem bi loai", ma0 not in [x.get("ma") for n in r.json()["ngay"] for x in n["muc"]])
        qd = qt.get(f"/api/qt/dia_diem?vung={dd['vung']}&q={dd['ten'][:6]}").json()
        x = next(x for x in qd["ds"] if x["ten"] == dd["ten"])
        kiem("trang dia diem quan tri hien trang thai + chinh sua", x["trang_thai"] == "loai_bo" and len(x["sua"]) == 2)
        id_sua_loai = next(s["id"] for s in x["sua"] if s["truong"] == "loai_bo")
        id_sua_gia = next(s["id"] for s in x["sua"] if s["truong"] == "gia_ve")
        kiem("huy loai bo -> diem tro lai", qt.delete(f"/api/qt/dia_diem/sua/{id_sua_loai}").status_code == 200
             and ma0 not in main.dv._b0.loai_bo)
        kiem("huy sua gia -> gia cu", qt.delete(f"/api/qt/dia_diem/sua/{id_sua_gia}").status_code == 200
             and main.dv._b0.dd[ma0]["gia_ve"] == gia_cu)
        # ---------------------------------------------------------------- gia ve theo ngay / mua
        d_ngay = dt.date.fromisoformat(ngay)
        gm = dict(vung=dd["vung"], ten=dd["ten"], tu_ngay=ngay, den_ngay=(d_ngay + dt.timedelta(days=5)).isoformat(),
                  loai_ngay="tat_ca", gia=777000, gia_tre=333000, nguon="https://vidu.vn/bang-gia")
        kiem("nguoi thuong khong them duoc gia mua", kh.post("/api/qt/gia_mua", json=gm).status_code == 403)
        r = qt.post("/api/qt/gia_mua", json=dict(gm, nguon=""))
        kiem("gia mua thieu nguon bi tu choi", r.status_code == 400, r.text)
        r = qt.post("/api/qt/gia_mua", json=dict(gm, den_ngay=(d_ngay - dt.timedelta(days=1)).isoformat()))
        kiem("gia mua den_ngay < tu_ngay bi tu choi", r.status_code == 400, r.text)
        r = qt.post("/api/qt/gia_mua", json=dict(gm, ten="Không có điểm này"))
        kiem("gia mua cho diem khong ton tai -> 404", r.status_code == 404, r.text)
        r = qt.post("/api/qt/gia_mua", json=gm)
        kiem("quan tri them gia mua", r.status_code == 200, r.text)
        id_gm = r.json()["id"]
        kiem("gia mua ap vao ban goc", len(main.dv._b0.dd[ma0].get("gia_mua", [])) == 1)
        with main.dv.khoa_lap as b_:
            b_.ngay_gia = d_ngay + dt.timedelta(days=1)
            g_trong = b_.gia_1(ma0)
            b_.ngay_gia = d_ngay + dt.timedelta(days=6)
            g_ngoai = b_.gia_1(ma0)
            b_.ngay_gia = None
        kiem("ngay trong khoang -> gia mua; ngoai khoang -> gia co ban", g_trong == 777000 and g_ngoai == gia_cu,
             f"{g_trong} / {g_ngoai}")
        r = kh.post("/api/lap_lich", headers=H, json=dict(tuyen=["hue"], so_ngay=2, so_nguoi=2, ngan_sach=6e6, ngay_bd=ngay))
        co = [x for n in r.json()["ngay"] for x in n["muc"] if x.get("ma") == ma0]
        kiem("lich co diem do -> dung gia mua + ghi chu", not co or (co[0]["gia_ve"] == 777000 and co[0].get("ghi_chu_gia")),
             str(co[:1])[:200])
        kiem("danh sach gia mua cua diem", len(qt.get(f"/api/qt/gia_mua?vung={dd['vung']}&ten={dd['ten']}").json()["ds"]) == 1)
        r = qt.get("/api/qt/gia_can_kiem_tra?trang_thai=con_han&vung=" + dd["vung"])
        kiem("diem vua them gia mua -> con han kiem tra", r.status_code == 200 and dd["ten"] in [x["ten"] for x in r.json()["ds"]]
             and r.json()["dem"].get("chua_co_nguon", 0) >= 0, r.text[:200])
        kiem("tong quan dem gia mua", qt.get("/api/qt/tong_quan").json()["tai_khoan"]["gia_mua"] == 1)
        kiem("huy gia mua -> het ap dung", qt.delete(f"/api/qt/gia_mua/{id_gm}").status_code == 200
             and main.dv._b0.dd[ma0].get("gia_mua") == [])
        # ---------------------------------------------------------------- thong bao cho nguoi dung
        kiem("nguoi thuong khong dang duoc thong bao", kh.post("/api/qt/thong_bao", json=dict(noi_dung="thử thông báo"))
             .status_code == 403)
        kiem("thong bao qua ngan bi tu choi", qt.post("/api/qt/thong_bao", json=dict(noi_dung="ab")).status_code == 422)
        r1 = qt.post("/api/qt/thong_bao", json=dict(noi_dung="Bảo trì hệ thống tối nay", muc="thong_tin"))
        r2 = qt.post("/api/qt/thong_bao", json=dict(noi_dung="Bão: tàu ra đảo tạm dừng", muc="canh_bao", vung="hue"))
        r3 = qt.post("/api/qt/thong_bao", json=dict(noi_dung="Lễ hội sắp tới", tu_ngay=(dt.date.today() + dt.timedelta(
            days=10)).isoformat(), den_ngay=(dt.date.today() + dt.timedelta(days=12)).isoformat()))
        kiem("quan tri dang 3 thong bao", all(x.status_code == 200 for x in (r1, r2, r3)), r2.text)
        tb = TestClient(main.app).get("/api/thong_bao").json()["ds"]
        kiem("khach thay thong bao dang hien (chung + vung, canh bao truoc), chua thay thong bao tuong lai",
             [x["noi_dung"] for x in tb] == ["Bão: tàu ra đảo tạm dừng", "Bảo trì hệ thống tối nay"]
             and tb[0]["ten_vung"] == "Huế", str(tb)[:200])
        kiem("go thong bao", qt.delete(f"/api/qt/thong_bao/{r1.json()['id']}").status_code == 200
             and len(kh.get("/api/thong_bao").json()["ds"]) == 1)
        # ---------------------------------------------------------------- chi phi theo vung
        cp = qt.get("/api/qt/chi_phi?vung=hue").json()
        ks0 = next(x["hien"] for x in cp["gia"] if x["truong"] == "ks_3sao")
        kiem("xem chi phi vung", ks0 > 0 and kh.get("/api/qt/chi_phi?vung=hue").status_code == 403)
        kiem("sua chi phi thieu ly do bi tu choi", qt.post("/api/qt/chi_phi", json=dict(vung="hue", truong="ks_3sao",
                                                                                      gia_tri=999000, ly_do="")).status_code == 400)
        r = qt.post("/api/qt/chi_phi", json=dict(vung="hue", truong="ks_3sao", gia_tri=999000, ly_do="bảng giá mới 11/2026"))
        kiem("quan tri sua gia phong 3 sao", r.status_code == 200, r.text)
        with main.dv.khoa_lap as b_:
            from lap_lich_vn import YeuCauVN
            yc_ = YeuCauVN(vung="hue", so_ngay=2, so_dem=1, so_nguoi=2, hang_ks="3sao")
            luu_tru = b_.chi_phi_co_dinh(yc_)["luu_tru"]
        kiem("ban sao bo lap lich dung gia phong moi", float(main.dv._b0.cp.loc["hue", "ks_3sao"]) == 999000
             and luu_tru == 999000, f"{luu_tru}")
        id_cp = qt.get("/api/qt/chi_phi?vung=hue").json()["sua"][0]["id"]
        kiem("huy sua chi phi -> ve gia goc", qt.delete(f"/api/qt/chi_phi/{id_cp}").status_code == 200
             and float(main.dv._b0.cp.loc["hue", "ks_3sao"]) == ks0)
        # ---------------------------------------------------------------- tai du lieu cua toi
        r = kh.get("/api/tk/xuat_du_lieu")
        dl = r.json() if r.status_code == 200 else {}
        kiem("tai du lieu cua toi (JSON, co lich + danh gia, khong co bam mat khau / phien)",
             r.status_code == 200 and dl["tai_khoan"]["email"] == "a@vidu.vn" and len(dl.get("lich_luu", [])) == 1
             and len(dl.get("danh_gia", [])) == 1 and "pbkdf2" not in r.text and "bam_token" not in r.text
             and "attachment" in r.headers.get("content-disposition", ""), r.text[:200])
        kiem("chua dang nhap khong tai duoc du lieu", TestClient(main.app).get("/api/tk/xuat_du_lieu").status_code == 401)
        dg = qt.get("/api/qt/danh_gia").json()
        kiem("quan tri thay danh gia", dg["tong"] == 1)
        kiem("quan tri an danh gia -> khong con tinh", qt.patch(f"/api/qt/danh_gia/{dg['ds'][0]['id']}", json=dict(an=True))
             .status_code == 200 and kh.get(f"/api/dia_diem/{ma0}").json()["danh_gia"]["so"] == 0)
        # ---------------------------------------------------------------- quan ly nguoi dung
        ds = qt.get("/api/qt/nguoi_dung?q=vidu").json()
        kiem("danh sach nguoi dung (2) + dem lich", ds["tong"] == 2 and
             next(u for u in ds["ds"] if u["email"] == "a@vidu.vn")["so_lich"] == 1)
        id_a = next(u["id"] for u in ds["ds"] if u["email"] == "a@vidu.vn")
        id_qt = next(u["id"] for u in ds["ds"] if u["email"] == "admin@vidu.vn")
        kiem("khong tu ha quyen chinh minh", qt.patch(f"/api/qt/nguoi_dung/{id_qt}", json=dict(vai_tro="user")).status_code == 400)
        kiem("khoa tai khoan -> dang xuat ngay", qt.patch(f"/api/qt/nguoi_dung/{id_a}", json=dict(khoa=True)).status_code == 200
             and kh.get("/api/tk/lich").status_code == 401)
        r = kh.post("/api/tk/dang_nhap", json=dict(email="a@vidu.vn", mat_khau="matkhau123"))
        kiem("tai khoan bi khoa khong dang nhap duoc", r.status_code == 403)
        qt.patch(f"/api/qt/nguoi_dung/{id_a}", json=dict(khoa=False))
        tam = qt.post(f"/api/qt/nguoi_dung/{id_a}/dat_lai_mat_khau").json()["mat_khau_tam"]
        r = kh.post("/api/tk/dang_nhap", json=dict(email="a@vidu.vn", mat_khau=tam))
        kiem("dang nhap bang mat khau tam -> phai doi", r.status_code == 200 and r.json()["nguoi_dung"]["phai_doi_mk"])
        kiem("chua doi mat khau tam -> chan chuc nang", kh.get("/api/tk/lich").status_code == 403)
        r = kh.post("/api/tk/doi_mat_khau", json=dict(mat_khau_cu=tam, mat_khau_moi="matkhaumoi9"))
        kiem("doi mat khau", r.status_code == 200 and not r.json()["nguoi_dung"]["phai_doi_mk"], r.text)
        kiem("lich da luu van con sau khi dat lai mat khau", len(kh.get("/api/tk/lich").json()["ds"]) == 1)
        kiem("nang quyen nguoi dung", qt.patch(f"/api/qt/nguoi_dung/{id_a}", json=dict(vai_tro="admin")).json()
             ["nguoi_dung"]["vai_tro"] == "admin")
        tq = qt.get("/api/qt/tong_quan").json()
        kiem("tong quan quan tri", tq["tai_khoan"]["nguoi_dung"] == 2 and tq["tai_khoan"]["lich_luu"] == 2 and tq["tien_ich"]["danh_gia"] == 1
             and "phien" in tq["hanh_vi"], str(tq)[:300])
        nk = qt.get("/api/qt/nhat_ky").json()
        kiem("nhat ky quan tri ghi cac thao tac", nk["tong"] >= 7)
        r = qt.get("/api/qt/xuat/nguoi_dung")
        kiem("xuat CSV nguoi dung khong co mat khau", r.status_code == 200 and b"a@vidu.vn" in r.content
             and b"pbkdf2" not in r.content)
        # ---------------------------------------------------------------- quen mat khau qua email (gui thu gia)
        hop_thu = []
        goc_gui = tk.gui_email
        tk.gui_email = lambda den, td, nd: hop_thu.append((den, td, nd))
        try:
            kiem("email da cau hinh -> giao dien hien chuc nang", kh.get("/api/tk/email_bat").json()["bat"] is True)
            an_danh = TestClient(main.app)
            r1 = an_danh.post("/api/tk/quen_mat_khau", json=dict(email="khong-co@vidu.vn"))
            r2 = an_danh.post("/api/tk/quen_mat_khau", json=dict(email="A@vidu.vn"))
            kiem("quen mat khau: cung thong bao du email co hay khong (khong lo tai khoan)", r1.status_code == r2.status_code
                 == 200 and r1.json() == r2.json() and len(hop_thu) == 1 and hop_thu[0][0] == "a@vidu.vn", str(hop_thu)[:200])
            import re as _re
            tok = _re.search(r"/dat-lai-mat-khau/([A-Za-z0-9_-]+)", hop_thu[0][2]).group(1)
            with tk.ket_noi() as c:
                kiem("CSDL chi luu ban bam cua token dat lai", not c.execute(
                    "SELECT 1 FROM dat_lai_mk WHERE bam_token = ?", (tok,)).fetchone())
            kiem("mat khau moi yeu bi tu choi", an_danh.post("/api/tk/dat_lai_mat_khau", json=dict(
                token=tok, mat_khau_moi="ngan")).status_code == 400)
            r = an_danh.post("/api/tk/dat_lai_mat_khau", json=dict(token=tok, mat_khau_moi="datlai2026x"))
            kiem("dat lai bang link -> dang nhap luon", r.status_code == 200 and r.json()["nguoi_dung"]["email"] == "a@vidu.vn")
            kiem("cac phien cu bi dang xuat", kh.get("/api/tk/lich").status_code == 401)
            kiem("link chi dung 1 lan", an_danh.post("/api/tk/dat_lai_mat_khau", json=dict(
                token=tok, mat_khau_moi="datlai2026y")).status_code == 400)
            kiem("dang nhap bang mat khau moi", kh.post("/api/tk/dang_nhap", json=dict(
                email="a@vidu.vn", mat_khau="datlai2026x")).status_code == 200)
            for _ in range(2):
                an_danh.post("/api/tk/quen_mat_khau", json=dict(email="a@vidu.vn"))
            kiem("gioi han 3 yeu cau / gio", an_danh.post("/api/tk/quen_mat_khau", json=dict(
                email="a@vidu.vn")).status_code == 429)
        finally:
            tk.gui_email = goc_gui
        # mat khau hien tai cua a@vidu.vn cho phan xoa tai khoan ben duoi
        r = kh.post("/api/tk/doi_mat_khau", json=dict(mat_khau_cu="datlai2026x", mat_khau_moi="matkhaumoi9"))
        # ---------------------------------------------------------------- xoa lich / tai khoan
        kiem("xoa lich", kh.delete(f"/api/tk/lich/{id_lich}").status_code == 200 and kh.get("/api/tk/lich").json()["ds"] == [])
        kiem("xoa tai khoan can dung mat khau", kh.post("/api/tk/xoa", json=dict(mat_khau="sai")).status_code == 401)
        kiem("xoa tai khoan", kh.post("/api/tk/xoa", json=dict(mat_khau="matkhaumoi9")).status_code == 200
             and kh.get("/api/tk/toi").json()["nguoi_dung"] is None)
        r = qt.post("/api/tk/xoa", json=dict(mat_khau="quantri123"))
        kiem("quan tri vien cuoi cung khong tu xoa duoc", r.status_code == 400, r.text)
        kiem("dang xuat", qt.post("/api/tk/dang_xuat").status_code == 200 and qt.get("/api/tk/toi").json()["nguoi_dung"] is None)
    dat = sum(d for _, d in KQ)
    print(f"{dat}/{len(KQ)} phep thu dat  (CSDL tam: {TMP})")
    return dat == len(KQ)


if __name__ == "__main__":
    sys.exit(0 if main_() else 1)

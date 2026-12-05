# -*- coding: utf-8 -*-
"""
KIEM THU DOT 5 (25/11/2026): tim nhanh toan app, so sanh vung, anh nhat ky (bo EXIF / GPS, chan anh bom, quyen chu lich,
don tep khi xoa), ghi chi tieu bang mot cau. (So ky niem, nghe gioi thieu, tu nhan diem: kiem_thu_giao_dien.py.)
CSDL + thu muc anh TAM, khong goi WeatherAPI / Groq / Tavily, ANH_THEM=0.
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_dot5.py
"""
import datetime as dt
import io
import os
import sqlite3
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_d5_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1", TY_GIA_FILE=os.path.join(tmp, "tg.json"),
                  ANH_NHAT_KY_DIR=os.path.join(tmp, "anh"), OSRM_URL="", SO_LOI_GIAI="150")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "VALHALLA_URL", "THOI_TIET_DU_PHONG", "GIOI_HAN_TAT"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

import main  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


def anh(w=400, h=300, fmt="JPEG", gps=False, xoay=None, mau=(200, 80, 40, 255)):
    im = Image.new("RGBA" if fmt == "PNG" else "RGB", (w, h), mau if fmt == "PNG" else mau[:3])
    ex = Image.Exif()
    if gps:
        ex[0x8825] = {1: "N", 2: (16.0, 28.0, 0.0), 3: "E", 4: (107.0, 35.0, 0.0)}    # GPSInfo
        ex[0x0110] = "Dien thoai cua toi"                                           # Model
    if xoay:
        ex[0x0112] = xoay                                                           # Orientation
    b = io.BytesIO()
    im.save(b, fmt, exif=ex.tobytes()) if fmt == "JPEG" else im.save(b, fmt)
    return b.getvalue()


GUI = {"Content-Type": "application/octet-stream"}
hn = dt.date.today()
with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    import tai_khoan as tk
    assert os.path.abspath(tk.DB).startswith(os.path.abspath(tmp)), tk.DB
    import anh_nhat_ky as ANK
    assert os.path.abspath(ANK.thu_muc()).startswith(os.path.abspath(tmp)), ANK.thu_muc()

    # ------------------------------------------------------------------ 1) TIM NHANH
    r = c.get("/api/tim_nhanh", params={"q": "dai noi"}).json()
    kt("'dai noi' (khong dau) -> Dai Noi Hue dau danh sach", r["dia_diem"] and "Đại Nội" in r["dia_diem"][0]["ten"]
       and r["dia_diem"][0]["vung"] == "hue", str(r["dia_diem"][:2]))
    r = c.get("/api/tim_nhanh", params={"q": "Hội An"}).json()
    kt("'Hội An' -> co vung Da Nang - Hoi An + dia diem", any(v["ma"] == "da_nang_hoi_an" for v in r["vung"]) and r["dia_diem"])
    kt("cum qua ngan -> rong", c.get("/api/tim_nhanh", params={"q": "a"}).json() == {"vung": [], "dia_diem": []})
    k_lb = next((k for k in b.loai_bo), None)
    if k_lb is not None:
        r = dv.tim_nhanh(b.dd[k_lb]["ten"])
        kt("diem da bi loai khong hien", k_lb not in [x["ma"] for x in r["dia_diem"]])
    r = dv.tim_nhanh("cho ben thanh")
    kt("sai chinh ta nhe / ten dai van tim duoc (Cho Ben Thanh)", any("Bến Thành" in x["ten"] for x in r["dia_diem"]), str(r)[:200])

    # ------------------------------------------------------------------ 2) SO SANH VUNG
    r = c.get("/api/so_sanh_vung", params={"vung": "hue,da_nang_hoi_an,sa_pa", "thang": 10, "tu": "tinh:1"})
    s = r.json()
    import thoi_diem_di as TD
    kt("3 vung: chi phi, thoi tiet thang 10 (cung danh gia 'Thang nen di'), thang hop, nhom, noi bat, di tu Ha Noi",
       r.status_code == 200 and [x["ma"] for x in s["vung"]] == ["hue", "da_nang_hoi_an", "sa_pa"]
       and all(x["muc"] == TD.muc_thang(dv, x["ma"], 10)["muc"] for x in s["vung"])
       and all(x["ngay_nguoi"] > 0 and x["noi_bat"] and x["nhom"] and "di_tu" in x for x in s["vung"]), r.text[:300])
    kt("Hue thang 10 khong hop (mua bao); Sa Pa co 'nui'", s["vung"][0]["muc"] == "khong_hop" and s["vung"][2]["nui"])
    kt("1 vung -> 400; thang 13 -> 422", c.get("/api/so_sanh_vung", params={"vung": "hue"}).status_code == 400
       and c.get("/api/so_sanh_vung", params={"vung": "hue,sa_pa", "thang": 13}).status_code == 422)

    # ------------------------------------------------------------------ dang nhap + lich + ghi chu
    tk.dang_ky("a5@vidu.test", "Người A", "MatKhau#2026a")
    tk.dang_ky("b5@vidu.test", "Người B", "MatKhau#2026b")
    cb_ = TestClient(main.app)
    c.post("/api/tk/dang_nhap", json=dict(email="a5@vidu.test", mat_khau="MatKhau#2026a"))
    cb_.post("/api/tk/dang_nhap", json=dict(email="b5@vidu.test", mat_khau="MatKhau#2026b"))
    H = {"x-phien": "ktDot5000000001"}
    c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 3 người 9 triệu", "ngay_bd": hn.isoformat()}, headers=H)
    id_l = c.post("/api/tk/lich", json={"ten": "Huế đợt 5"}, headers=H).json()["id"]
    gc = c.post(f"/api/tk/lich/{id_l}/ghi_chu", json={"ngay": 1, "noi_dung": "Đại Nội buổi sáng"}).json()
    id_gc = gc["ds"][0]["id"]
    A = f"/api/tk/lich/{id_l}/ghi_chu/{id_gc}/anh"

    # ------------------------------------------------------------------ 3) ANH NHAT KY
    r = c.post(A, content=anh(gps=True), headers=GUI)
    ds = r.json()["ds"][0]["anh"] if r.status_code == 200 else []
    p0 = os.path.join(ANK.thu_muc(), ds[0]["id"] + ".jpg") if ds else ""
    with Image.open(p0) as im:
        ex = im.getexif()
        kt("tai anh co GPS + ten may -> luu JPEG, BO SACH EXIF (khong con GPS / Model)", r.status_code == 200 and len(ds) == 1
           and im.format == "JPEG" and 0x8825 not in ex and 0x0110 not in ex and len(ex) == 0, str(dict(ex))[:200])
    r = c.post(A, content=anh(200, 100, xoay=6), headers=GUI)
    a2 = r.json()["ds"][0]["anh"][-1]
    kt("anh co Orientation=6 -> xoay dung truoc khi bo EXIF (200x100 -> 100x200)", (a2["rong"], a2["cao"]) == (100, 200), str(a2))
    r = c.post(A, content=anh(3200, 2400, fmt="PNG"), headers=GUI)
    a3 = r.json()["ds"][0]["anh"][-1]
    kt("PNG trong suot 3200x2400 -> JPEG thu nho canh dai 1600", r.status_code == 200 and (a3["rong"], a3["cao"]) == (1600, 1200),
       f"{r.status_code} {r.text[:200]} {a3}")
    kt("xem anh: chu lich 200 image/jpeg; nguoi khac / chua dang nhap / ma la -> 404 / 401",
       c.get(f"/api/tk/anh_nhat_ky/{a2['id']}").headers["content-type"] == "image/jpeg"
       and cb_.get(f"/api/tk/anh_nhat_ky/{a2['id']}").status_code == 404
       and TestClient(main.app).get(f"/api/tk/anh_nhat_ky/{a2['id']}").status_code == 401
       and "image" not in c.get("/api/tk/anh_nhat_ky/..%2F..%2Ftk.db").headers.get("content-type", "")
       and b"SQLite format" not in c.get("/api/tk/anh_nhat_ky/..%2F..%2Ftk.db").content)    # %2F -> trang SPA, khong lo tep
    kt("nguoi khac them anh vao ghi chu khong phai cua minh -> 404", cb_.post(A, content=anh(), headers=GUI).status_code == 404)
    bom = io.BytesIO()
    Image.new("1", (12000, 12000)).save(bom, "PNG")                   # ~144 trieu diem anh, tep vai chuc KB
    kt("tep khong phai anh -> 400; anh 'bom' do phan giai -> 400; > 8 MB -> 413",
       c.post(A, content=b"<html>khong phai anh</html>", headers=GUI).status_code == 400
       and c.post(A, content=bom.getvalue(), headers=GUI).status_code == 400
       and c.post(A, content=b"\xff\xd8" + b"0" * (8 * 1024 * 1024 + 10), headers=GUI).status_code == 413,
       str(len(bom.getvalue())))
    for _ in range(3):
        c.post(A, content=anh(), headers=GUI)
    kt("toi da 6 anh / ghi chu", c.post(A, content=anh(), headers=GUI).status_code == 400
       and len(c.get(f"/api/tk/lich/{id_l}/ghi_chu").json()["ds"][0]["anh"]) == 6)
    kt("xoa 1 anh -> mat tep; nguoi khac xoa -> 404", cb_.delete(f"/api/tk/anh_nhat_ky/{a2['id']}").status_code == 404
       and c.delete(f"/api/tk/anh_nhat_ky/{a2['id']}").status_code == 200
       and not os.path.exists(os.path.join(ANK.thu_muc(), a2["id"] + ".jpg")))
    c.delete(f"/api/tk/lich/{id_l}/ghi_chu/{id_gc}")
    con = [f for f in os.listdir(ANK.thu_muc()) if f.endswith(".jpg")]
    kt("xoa ghi chu -> xoa het tep anh cua no", con == [], str(con))
    gc2 = c.post(f"/api/tk/lich/{id_l}/ghi_chu", json={"ngay": 2, "noi_dung": "Chiều đi chùa"}).json()["ds"][0]["id"]
    c.post(f"/api/tk/lich/{id_l}/ghi_chu/{gc2}/anh", content=anh(), headers=GUI)
    c.delete(f"/api/tk/lich/{id_l}")
    kt("xoa lich -> xoa anh (CSDL cascade + don tep)", not [f for f in os.listdir(ANK.thu_muc()) if f.endswith(".jpg")])
    open(os.path.join(ANK.thu_muc(), "0" * 32 + ".jpg"), "wb").write(b"x")
    kt("don tep mo coi", ANK.don_anh_mo_coi() == 1)

    # ------------------------------------------------------------------ 4) GHI CHI TIEU BANG MOT CAU
    c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 3 người 9 triệu", "ngay_bd": hn.isoformat()}, headers=H)
    id_l = c.post("/api/tk/lich", json={"ten": "Huế chi tiêu"}, headers=H).json()["id"]
    c.put(f"/api/tk/lich/{id_l}/thanh_vien", json={"ds": ["Tôi", "Lan", "Minh"]})
    N = f"/api/tk/lich/{id_l}/chi_tieu/nhanh"
    r = c.post(N, json={"cau": "bún bò 2 người 90k Lan trả"}).json()["ban_nhap"]
    kt("'bún bò 2 người 90k Lan trả' -> 90.000, ăn uống, Lan trả, chia cả nhóm (chưa lưu)", r["so_tien"] == 90000
       and r["hang_muc"] == "an_uong" and r["nguoi_tra"] == "Lan" and len(r["chia_cho"]) == 3 and r["mo_ta"] == "bún bò 2 người"
       and not c.get(f"/api/tk/lich/{id_l}/chi_tieu").json()["ds"], str(r))
    CTN = __import__("chi_tieu_nhanh")
    tv = ["Tôi", "Lan", "Minh"]
    vd = {"khách sạn 1tr2 hôm qua": (1_200_000, "luu_tru", (hn - dt.timedelta(days=1)).isoformat()),
          "taxi 120.000": (120_000, "di_chuyen", hn.isoformat()), "vé Đại Nội 400 nghìn": (400_000, "ve", hn.isoformat()),
          "mua đặc sản 1,5 triệu": (1_500_000, "mua_sam", hn.isoformat()), "grab 85000đ": (85_000, "di_chuyen", hn.isoformat())}
    ok_ = all((x := CTN.hieu_chi_tieu(cau, tv, hn.isoformat(), 3, hn))["so_tien"] == v[0] and x["hang_muc"] == v[1]
              and x["ngay"] == v[2] for cau, v in vd.items())
    kt("1tr2 / 120.000 / 400 nghìn / 1,5 triệu / 85000đ + hạng mục + 'hôm qua'", ok_)
    x = CTN.hieu_chi_tieu("xăng 50k Minh trả", tv, hn.isoformat(), 3, hn)
    y = CTN.hieu_chi_tieu("mình trả ăn trưa 300k", tv, hn.isoformat(), 3, hn)
    z = CTN.hieu_chi_tieu("cà phê 45", tv, hn.isoformat(), 3, hn)
    w = CTN.hieu_chi_tieu("vé tham quan 200k chia Lan", tv, hn.isoformat(), 3, hn)
    kt("'Minh trả' la ten, 'mình trả' la nguoi noi; so tran -> nghin + bao doan; 'chia Lan' -> 2 nguoi",
       x["nguoi_tra"] == "Minh" and y["nguoi_tra"] == "Tôi" and z["so_tien"] == 45000 and z["doan_don_vi"]
       and w["chia_cho"] == ["Tôi", "Lan"], f"{x['nguoi_tra']} {y['nguoi_tra']} {z} {w['chia_cho']}")
    r = c.post(N, json={"cau": "phở ngày 2 120k Lan trả", "luu": True})
    so = r.json()["so"]
    kt("luu=True -> ghi vao so chi tieu (ngay 2 cua chuyen, Lan tra)", r.status_code == 200 and so["tong"] == 120000
       and so["ds"][0]["nguoi_tra"] == "Lan" and so["ds"][0]["ngay"] == (hn + dt.timedelta(days=1)).isoformat(), r.text[:200])
    kt("khong co so tien -> 400; lich nguoi khac -> 404", c.post(N, json={"cau": "ăn sáng"}).status_code == 400
       and cb_.post(N, json={"cau": "phở 50k"}).status_code == 404)

print(f"{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

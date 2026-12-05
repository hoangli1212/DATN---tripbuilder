# -*- coding: utf-8 -*-
"""
KIEM THU DOT 4 (24/11/2026): xuat / nhap GPX - KML - KMZ, nhap dat cho tu .ics, nhac gio dat cho (Web Push gia), chi tieu
theo ngay, binh chon ngay di, di ngay vai gio. (Co chu / tuong phan chi o trinh duyet -> kiem_thu_giao_dien.py.)
CSDL TAM, khong goi WeatherAPI / Groq / Tavily / dich vu day that, ANH_THEM=0.
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_dot4.py
"""
import datetime as dt
import io
import json
import os
import sqlite3
import sys
import tempfile
import zipfile

tmp = tempfile.mkdtemp(prefix="kt_d4_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1", TY_GIA_FILE=os.path.join(tmp, "tg.json"),
                  OSRM_URL="", SO_LOI_GIAI="150")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "VALHALLA_URL", "THOI_TIET_DU_PHONG", "GIOI_HAN_TAT"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from defusedxml import ElementTree as ET  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


def the(e):
    return e.tag.rsplit("}", 1)[-1]


def db():
    c_ = sqlite3.connect(os.environ["TAI_KHOAN_DB"])
    c_.row_factory = sqlite3.Row
    return c_


GUI = {"Content-Type": "application/octet-stream"}
hn = dt.date.today()
with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    import tai_khoan as tk
    assert os.path.abspath(tk.DB).startswith(os.path.abspath(tmp)), tk.DB
    PH = "ktDot4000000001"
    H = {"x-phien": PH}
    ngay_di = (hn + dt.timedelta(days=30)).isoformat()
    l = c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 7 triệu", "ngay_bd": ngay_di}, headers=H).json()["lich"]
    dd_lich = [m for n in l["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh" and m.get("lat") is not None]
    import tep_ban_do as TBD
    an_lich = [m for n in l["ngay"] for m in n["muc"] if m.get("loai_nut") == "an" and TBD._quan(m) is not None]

    # ------------------------------------------------------------------ 1) XUAT GPX / KML
    r = c.get(f"/api/xuat/gpx?phien={PH}")
    g = ET.fromstring(r.content)
    wpt = [e for e in g.iter() if the(e) == "wpt"]
    rte = [e for e in g.iter() if the(e) == "rte"]
    kt("GPX 1.1 hop le: wpt = diem tham quan + quan an co toa do; moi ngay 1 rte", r.status_code == 200
       and "gpx" in r.headers["content-type"] and the(g) == "gpx" and g.get("version") == "1.1"
       and len(wpt) == len(dd_lich) + len(an_lich) and len(rte) == sum(1 for n in l["ngay"] if sum(
           1 for m in n["muc"] if m.get("loai_nut") == "dia_danh" or (m.get("loai_nut") == "an" and TBD._quan(m))) > 1),
       f"{len(wpt)} vs {len(dd_lich)}+{len(an_lich)}")
    ten_w = {e.find("{http://www.topografix.com/GPX/1/1}name").text: e for e in wpt}
    w0 = next((e for t_, e in ten_w.items() if t_.endswith(" " + dd_lich[0]["ten"])), None)
    kt("GPX: ten wpt danh so ngay + thu tu, toa do dung", all(t_.startswith("N") and "." in t_.split(" ")[0] for t_ in ten_w)
       and w0 is not None and abs(float(w0.get("lat")) - float(dd_lich[0]["lat"])) < 1e-5, str(list(ten_w)[:3]))
    r = c.get(f"/api/xuat/kml?phien={PH}")
    k_ = ET.fromstring(r.content)
    folder = [e for e in k_.iter() if the(e) == "Folder"]
    pm = [e for e in k_.iter() if the(e) == "Placemark" and any(the(x) == "Point" for x in e.iter())]
    kt("KML 2.2 hop le: 1 Folder / ngay co diem, Placemark diem = so diem", r.status_code == 200 and the(k_) == "kml"
       and len(folder) == sum(1 for n in l["ngay"] if any(m.get("loai_nut") in ("dia_danh", "an") for m in n["muc"]))
       and len(pm) == len(dd_lich) + len(an_lich))
    import tep_ban_do as TBD
    gpx_dac_biet = TBD.tao_gpx(dict(tuyen=[dict(ten="A & B <x>")], ngay=[dict(so=1, ten_vung="Q&A", muc=[
        dict(loai_nut="dia_danh", ten='Quán "Bà & Con" <1>', lat=16.4, lon=107.5, gio="08:00", roi="09:00", nhom="x")])]))
    kt("ky tu dac biet trong ten (&, <, \") duoc thoat dung - van doc lai duoc", ET.fromstring(gpx_dac_biet.encode()) is not None
       and TBD.doc_diem(gpx_dac_biet.encode())[0]["ten"].startswith('N1.1 Quán "Bà & Con" <1>'))
    kt("chua co lich -> 400", c.get("/api/xuat/gpx?phien=ktDot4KhongCoLich").status_code == 400)

    # ------------------------------------------------------------------ 2) NHAP GPX / KML / KMZ
    gpx = c.get(f"/api/xuat/gpx?phien={PH}").content
    r = c.post("/api/nhap_diem?ten=lich.gpx", content=gpx, headers=GUI)
    kq = r.json()
    ma_lich = {m["ma"] for m in dd_lich}
    kt("GPX xuat ra -> nhap lai: moi diem tham quan khop dung ma (<= 300 m)", r.status_code == 200
       and ma_lich <= {x["ma"] for x in kq["khop"]} and all(x["cach_m"] <= 300 for x in kq["khop"]),
       str(ma_lich - {x["ma"] for x in kq.get("khop", [])}))
    kml = c.get(f"/api/xuat/kml?phien={PH}").content
    bo = io.BytesIO()
    with zipfile.ZipFile(bo, "w") as z:
        z.writestr("doc.kml", kml)
    r2 = c.post("/api/nhap_diem?ten=lich.kmz", content=bo.getvalue(), headers=GUI)
    kt("KML va KMZ (Google My Maps) cung doc duoc", c.post("/api/nhap_diem?ten=x.kml", content=kml, headers=GUI).status_code == 200
       and r2.status_code == 200 and ma_lich <= {x["ma"] for x in r2.json()["khop"]})
    k0 = dd_lich[0]
    kml_tay = f"""<?xml version="1.0"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>
      <Placemark><name>Nhà tôi</name><Point><coordinates>0.5,0.5,0</coordinates></Point></Placemark>
      <Placemark><name>{k0['ten']}</name><Point><coordinates>106.0,10.0,0</coordinates></Point></Placemark>
      <Placemark><name>Đường</name><LineString><coordinates>107,16 107.1,16.1</coordinates></LineString></Placemark>
    </Document></kml>""".encode()
    r = c.post("/api/nhap_diem?ten=tay.kml", content=kml_tay, headers=GUI).json()
    kt("diem xa moi noi -> 'chua co trong app'; ten trung khop theo ten; duong (LineString) bo qua",
       r["so_diem"] == 2 and [x["ten"] for x in r["khong_khop"]] == ["Nhà tôi"] and [x["ma"] for x in r["khop"]] == [k0["ma"]], str(r)[:300])
    bom = b"""<?xml version="1.0"?><!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">
    <!ENTITY lol3 "&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;&lol2;">]><gpx><wpt lat="1" lon="1"><name>&lol3;</name></wpt></gpx>"""
    xxe = b"""<?xml version="1.0"?><!DOCTYPE g [<!ENTITY x SYSTEM "file:///C:/Windows/win.ini">]><gpx><wpt lat="1" lon="1"><name>&x;</name></wpt></gpx>"""
    kt("XML bomb / thuc the ngoai (XXE) -> 400 (defusedxml chan)", c.post("/api/nhap_diem", content=bom, headers=GUI).status_code == 400
       and c.post("/api/nhap_diem", content=xxe, headers=GUI).status_code == 400)
    nhieu = ('<gpx xmlns="http://www.topografix.com/GPX/1/1">' + "".join(
        f'<wpt lat="16.{i:04d}" lon="107.5"><name>d{i}</name></wpt>' for i in range(501)) + "</gpx>").encode()
    kt("tep rac -> 400; > 500 diem -> 400; > 2 MB -> 413", c.post("/api/nhap_diem", content=b"hello", headers=GUI).status_code == 400
       and c.post("/api/nhap_diem", content=nhieu, headers=GUI).status_code == 400
       and c.post("/api/nhap_diem", content=b"<gpx>" + b" " * (2 * 1024 * 1024 + 10) + b"</gpx>", headers=GUI).status_code == 413)

    # ------------------------------------------------------------------ dang nhap
    tk.dang_ky("a4@vidu.test", "Người A", "MatKhau#2026a")
    tk.dang_ky("b4@vidu.test", "Người B", "MatKhau#2026b")
    cb_ = TestClient(main.app)
    c.post("/api/tk/dang_nhap", json=dict(email="a4@vidu.test", mat_khau="MatKhau#2026a"))
    cb_.post("/api/tk/dang_nhap", json=dict(email="b4@vidu.test", mat_khau="MatKhau#2026b"))
    id_a = tk.tu_token(c.cookies.get("tb_tk"))["id"]
    r = c.post("/api/tk/yeu_thich/nhieu", json={"ma": [x["ma"] for x in kq["khop"]][:5] + [10 ** 9]})
    yt = c.get("/api/tk/yeu_thich").json()["ds"]
    kt("luu nhieu diem vao Yeu thich mot lan (bo ma la); chua dang nhap -> 401", r.json()["da_luu"] == 5 and len(yt) == 5
       and TestClient(main.app).post("/api/tk/yeu_thich/nhieu", json={"ma": [1]}).status_code == 401, r.text)

    # ------------------------------------------------------------------ 3) NHAP DAT CHO TU .ics
    c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 7 triệu", "ngay_bd": hn.isoformat()}, headers=H)
    id_l = c.post("/api/tk/lich", json={"ten": "Huế đợt 4"}, headers=H).json()["id"]
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nSUMMARY:Khách sạn Sông Hương – nhận phòng\r\n"
           "DTSTART;VALUE=DATE:20261206\r\nDTEND;VALUE=DATE:20261208\r\nLOCATION:12 Lê Lợi\\, Huế\r\n"
           "DESCRIPTION:Booking code: HT9X2K\\nCảm ơn quý khách\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\n"
           "SUMMARY:Chuyến bay VN1541 Hà Nội → Huế\r\nDTSTART:20261205T013000Z\r\nDTEND:20261205T024000Z\r\n"
           "DESCRIPTION:Mã đặt chỗ: abc123. Hành lý 23kg\\, vui lòng có mặt sớm. Chuỗi rất dài được gấp\r\n"
           "  dòng theo RFC 5545\r\nEND:VEVENT\r\nBEGIN:VEVENT\r\nSUMMARY:Xe limousine Huế – Đà Nẵng\r\n"
           "DTSTART;TZID=Asia/Ho_Chi_Minh:20261208T140000\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n").encode()
    r = c.post(f"/api/tk/lich/{id_l}/dat_cho/nhap_ics", content=ics, headers=GUI)
    ds = r.json().get("ds", [])
    kt("doc 3 su kien, xep theo gio: may bay (UTC -> 08:30 gio VN), khach san (ca ngay), xe (TZID giu gio)",
       r.status_code == 200 and [x["loai"] for x in ds] == ["bay", "khach_san", "xe"]
       and ds[0]["bat_dau"] == "2026-12-05T08:30" and ds[1]["bat_dau"] == "2026-12-06" and ds[2]["bat_dau"] == "2026-12-08T14:00",
       str([(x["loai"], x["bat_dau"]) for x in ds]))
    kt("ma dat cho (ABC123 / HT9X2K), dia chi bo ky tu thoat, mo ta noi dong gap", ds and ds[0]["ma_dat_cho"] == "ABC123"
       and ds[1]["ma_dat_cho"] == "HT9X2K" and ds[1]["dia_chi"] == "12 Lê Lợi, Huế" and "được gấp dòng theo" in ds[0]["ghi_chu"]
       and "23kg, vui" in ds[0]["ghi_chu"], str(ds)[:300])
    r_luu = c.post(f"/api/tk/lich/{id_l}/dat_cho", json={k: v for k, v in ds[0].items()})
    kt("luu ban nhap nhu dat cho thuong", r_luu.status_code == 200 and r_luu.json()["ds"][0]["ma_dat_cho"] == "ABC123", r_luu.text[:200])
    kt("khong phai .ics -> 400; > 512 KB -> 413; lich nguoi khac -> 404; chua dang nhap -> 401",
       c.post(f"/api/tk/lich/{id_l}/dat_cho/nhap_ics", content=b"xin chao", headers=GUI).status_code == 400
       and c.post(f"/api/tk/lich/{id_l}/dat_cho/nhap_ics", content=b"BEGIN:VCALENDAR" + b"x" * 600_000, headers=GUI).status_code == 413
       and cb_.post(f"/api/tk/lich/{id_l}/dat_cho/nhap_ics", content=ics, headers=GUI).status_code == 404
       and TestClient(main.app).post(f"/api/tk/lich/{id_l}/dat_cho/nhap_ics", content=ics, headers=GUI).status_code == 401)

    # ------------------------------------------------------------------ 4) NHAC GIO DAT CHO (Web Push gia)
    import thong_bao_day as TB
    da_gui = []
    TB._webpush = lambda **k: da_gui.append(json.loads(k["data"]))
    TB.dang_ky(id_a, {"endpoint": "https://push.vidu.test/dot4abcdefgh", "keys": {"p256dh": "B" * 87, "auth": "A" * 22}})
    bg = dt.datetime(2026, 12, 4, 10, 0)
    with db() as c_:
        c_.execute("DELETE FROM dat_cho WHERE id_lich = ?", (id_l,))
        for loai, ten, bd in (("bay", "VN1541 Hà Nội → Huế", "2026-12-05T08:30"), ("khach_san", "KS Sông Hương", "2026-12-04T14:00"),
                              ("xe", "Limousine", "2026-12-04"), ("tau", "SE1", "2026-12-01T08:00")):
            c_.execute("INSERT INTO dat_cho (id_lich, loai, ten, ma_dat_cho, bat_dau) VALUES (?, ?, ?, 'ABC123', ?)",
                       (id_l, loai, ten, bd))
    n1 = TB.quet_dat_cho(bg)
    tieu = sorted(x["tieu_de"] for x in da_gui)
    kt("22,5 gio truoc chuyen bay -> nhac check-in; 4 gio truoc nhan phong -> nhac KS; khong gio / da qua -> bo qua",
       n1 == 2 and tieu == ["✈️ Mở check-in trực tuyến", "🏨 Hôm nay nhận phòng"] and any("Mã: ABC123" in x["noi_dung"] for x in da_gui),
       str(da_gui))
    kt("chay lai -> khong gui trung", TB.quet_dat_cho(bg + dt.timedelta(minutes=30)) == 0)
    da_gui.clear()
    kt("2 gio truoc gio bay -> nhac 'Sắp tới giờ bay'", TB.quet_dat_cho(dt.datetime(2026, 12, 5, 6, 30)) == 1
       and da_gui[0]["tieu_de"] == "✈️ Sắp tới giờ bay")
    with db() as c_:
        c_.execute("INSERT INTO dat_cho (id_lich, loai, ten, bat_dau) VALUES (?, 'bay', 'VJ123', '2026-12-10T09:00')", (id_l,))
    da_gui.clear()
    kt("lan dau quet da con 2 gio -> chi gui moc gan (khong gui ca 2 thong bao)", TB.quet_dat_cho(dt.datetime(2026, 12, 10, 7, 0)) == 1
       and len(da_gui) == 1 and da_gui[0]["tieu_de"] == "✈️ Sắp tới giờ bay"
       and TB.quet_dat_cho(dt.datetime(2026, 12, 10, 7, 30)) == 0)

    # ------------------------------------------------------------------ 5) CHI TIEU THEO NGAY
    c.post(f"/api/tk/lich/{id_l}/chi_tieu", json={"ngay": hn.isoformat(), "hang_muc": "an_uong", "mo_ta": "Bún bò",
                                                 "so_tien": 500000, "nguoi_tra": "Tôi", "chia_cho": []})
    s = c.get(f"/api/tk/lich/{id_l}/chi_tieu").json()
    tn = s.get("theo_ngay") or []
    kt("theo ngay: 3 ngay, hom nay da chi 500.000, du kien moi ngay > 0, tong du kien ~ tong lich",
       len(tn) == 3 and tn[0]["ngay"] == hn.isoformat() and tn[0]["thuc_te"] == 500000 and all(x["du_kien"] > 0 for x in tn)
       and abs(sum(x["du_kien"] for x in tn) - s["du_kien_tong"]) <= 3 and tn[0]["con"] == tn[0]["du_kien"] - 500000,
       str(tn))
    kt("trung binh / ngay co chi va / nguoi / ngay", s["tb_ngay"] == 500000 and s["tb_nguoi_ngay"] == round(500000 / len(s["thanh_vien"])))

    # ------------------------------------------------------------------ 6) BINH CHON NGAY DI
    d1, d2 = (hn + dt.timedelta(days=10)).isoformat(), (hn + dt.timedelta(days=17)).isoformat()
    r = c.put(f"/api/tk/lich/{id_l}/ngay_de_xuat", json={"ds": [d2, d1, d1]})
    kt("chu lich de xuat ngay: bo trung, xep tang", r.status_code == 200 and [x["ngay"] for x in r.json()["ds"]] == [d1, d2], r.text)
    kt("ngay qua khu -> 400; > 6 ngay -> 422; nguoi khac -> 404",
       c.put(f"/api/tk/lich/{id_l}/ngay_de_xuat", json={"ds": ["2020-01-01"]}).status_code == 400
       and c.put(f"/api/tk/lich/{id_l}/ngay_de_xuat", json={"ds": [d1] * 7}).status_code == 422
       and cb_.put(f"/api/tk/lich/{id_l}/ngay_de_xuat", json={"ds": [d1]}).status_code == 404)
    ma = c.post(f"/api/tk/lich/{id_l}/chia_se", json={"bat": True}).json()["ma_chia_se"]
    k1, k2 = "a" * 32, "b" * 32
    r = TestClient(main.app).post(f"/api/chia_se/{ma}/binh_chon_ngay", json={"ma_khach": k1, "ten": "Lan", "ngay": d1, "co": 1})
    TestClient(main.app).post(f"/api/chia_se/{ma}/binh_chon_ngay", json={"ma_khach": k2, "ten": "Minh", "ngay": d1, "co": 0})
    r2 = TestClient(main.app).post(f"/api/chia_se/{ma}/binh_chon_ngay", json={"ma_khach": k2, "ten": "Minh", "ngay": d2, "co": 1})
    t2 = {x["ngay"]: x for x in r2.json()["ds"]}
    kt("ban dong hanh binh chon khong can tai khoan: dem di duoc / khong, ten, phieu cua toi",
       r.status_code == 200 and t2[d1]["co"] == ["Lan"] and t2[d1]["khong"] == ["Minh"] and t2[d2]["so_co"] == 1
       and t2[d2]["cua_toi"] == 1 and t2[d1]["cua_toi"] == 0, r2.text[:300])
    kt("2 ngay hoa (1 phieu) -> ca 2 danh dau nhieu nhat", t2[d1]["nhieu_nhat"] and t2[d2]["nhieu_nhat"])
    kt("ngay khong de xuat / ma trinh duyet sai -> 400",
       TestClient(main.app).post(f"/api/chia_se/{ma}/binh_chon_ngay", json={"ma_khach": k1, "ten": "Lan", "ngay": "2030-01-01",
                                                                           "co": 1}).status_code == 400
       and TestClient(main.app).post(f"/api/chia_se/{ma}/binh_chon_ngay", json={"ma_khach": "x", "ten": "Lan", "ngay": d1,
                                                                               "co": 1}).status_code == 400)
    xem = TestClient(main.app).get(f"/api/chia_se/{ma}?k={k1}").json()
    kt("trang chia se kem ngay de xuat + phieu cua nguoi xem", [x["cua_toi"] for x in xem["ngay_de_xuat"]] == [1, None])
    c.put(f"/api/tk/lich/{id_l}/ngay_de_xuat", json={"ds": [d1]})
    with db() as c_:
        con2 = c_.execute("SELECT COUNT(*) FROM phieu_ngay WHERE id_lich = ? AND ngay = ?", (id_l, d2)).fetchone()[0]
    kt("bo 1 ngay -> xoa phieu cua ngay do", con2 == 0)
    c.delete(f"/api/tk/lich/{id_l}")
    with db() as c_:
        con3 = c_.execute("SELECT (SELECT COUNT(*) FROM phieu_ngay WHERE id_lich = ?) + (SELECT COUNT(*) FROM ngay_de_xuat "
                          "WHERE id_lich = ?)", (id_l, id_l)).fetchone()[0]
    kt("xoa lich -> xoa ngay de xuat + phieu (ON DELETE CASCADE)", con3 == 0)

    # ------------------------------------------------------------------ 7) DI NGAY VAI GIO
    import gan_toi as GT
    hue = [k for k, r_ in enumerate(b.dd) if r_["vung"] == "hue" and k not in b.loai_bo and not r_.get("an")]
    k_tt = max(hue, key=lambda k: b.so_tour[k])
    la0, lo0 = b.dd[k_tt]["lat"], b.dd[k_tt]["lon"]
    luc = dt.datetime(2026, 11, 23, 8, 30, tzinfo=GT.GIO_VN)            # thu Hai
    kh = GT.ke_hoach_ngay(dv, la0, lo0, 3, "di_bo", luc)
    ph_ = lambda s_: int(s_[:2]) * 60 + int(s_[3:])                     # noqa: E731
    dd_ = [x for x in kh["muc"] if x["loai"] == "dia_danh"]
    ok_gio = all(ph_(x["gio_den"]) >= b.dd[x["ma"]]["mo_phut"] and ph_(x["gio_roi"]) <= b.dd[x["ma"]]["dong_phut"] for x in dd_)
    kt("di bo 3 gio tu diem noi tieng nhat Hue luc 8:30: co diem, gio tang dan, trong 3 gio, moi diem dang mo khi toi",
       dd_ and ok_gio and [ph_(x["gio_den"]) for x in kh["muc"]] == sorted(ph_(x["gio_den"]) for x in kh["muc"])
       and ph_(kh["muc"][-1]["gio_roi"]) <= 8 * 60 + 30 + 180 and len({x["ma"] for x in dd_}) == len(dd_), str(kh)[:300])
    kt("di bo: moi chang <= 2,5 km, link chi duong chi co diem den", all(x["km"] <= 2.5 and "destination=" in x["chi_duong"]
                                                                        and "origin=" not in x["chi_duong"] for x in kh["muc"]))
    kh2 = GT.ke_hoach_ngay(dv, la0, lo0, 3, "xe", dt.datetime(2026, 11, 23, 11, 15, tzinfo=GT.GIO_VN))
    kt("11:15 + 3 gio -> co chen bua trua", any(x["loai"] == "an" and x["bua"] == "trưa" for x in kh2["muc"]), str(kh2["muc"])[:300])
    kt("23:00 -> khong con gi de di (ket thuc toi da 22:30)", GT.ke_hoach_ngay(dv, la0, lo0, 3, "di_bo",
                                                                         dt.datetime(2026, 11, 23, 23, 0, tzinfo=GT.GIO_VN))["muc"] == [])
    r = c.post("/api/di_ngay", json={"lat": la0, "lon": lo0, "gio": 2, "che_do": "xe"})
    kt("API /api/di_ngay: 200; che do la -> 422; GET khong tra ket qua", r.status_code == 200 and "muc" in r.json()
       and c.post("/api/di_ngay", json={"lat": la0, "lon": lo0, "che_do": "bay"}).status_code == 422
       and "muc" not in c.get(f"/api/di_ngay?lat={la0}&lon={lo0}").text)

print(f"{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

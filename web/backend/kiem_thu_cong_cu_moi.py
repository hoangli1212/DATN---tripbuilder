# -*- coding: utf-8 -*-
"""
KIEM THU CAC CONG CU MA NGUON MO THEM VAO (22/11/2026): gioi han tan suat (slowapi), ngay le Viet Nam (holidays), ...
Moi phan dung CSDL TAM + dich vu GIA (khong goi Groq / Tavily / ban do / thoi tiet that).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_cong_cu_moi.py
"""
import datetime as dt
import os
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_ccm_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  # muc gioi han NHO de kiem thu nhanh (gioi_han.py doc luc import)
                  GIOI_HAN_LAP="3/minute", GIOI_HAN_CHAT="2/minute", GIOI_HAN_CHAT_TOAN_APP="4/day",
                  GIOI_HAN_DANG_NHAP="3/minute", VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "GIOI_HAN_TAT", "OSRM_URL", "VALHALLA_URL"):
    os.environ.pop(k, None)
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
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


with TestClient(main.app) as c:
    main.dv.cho()

    # 1) GIOI HAN TAN SUAT (slowapi)
    import gioi_han as GH
    kt("mo ta gioi han bang tieng Viet", GH.mo_ta("10 per 1 minute") == "tối đa 10 lần mỗi phút"
       and GH.mo_ta("300 per 1 day") == "tối đa 300 lần mỗi ngày" and GH.mo_ta("5 per 2 hour") == "tối đa 5 lần trong 2 giờ")
    sai = {"loai": "xyz", "ma": 0, "i_ngay": 0}                   # hop le ve kieu -> vao ham -> 400 (van tinh 1 lan)
    H1 = {"x-phien": "ktCongCuMoi0001"}
    ma_ = [c.post("/api/hanh_dong", json=sai, headers=H1).status_code for _ in range(4)]
    kt("lap / sua lich: lan thu 4 trong 1 phut cung phien -> 429", ma_ == [400, 400, 400, 429], str(ma_))
    r = c.post("/api/hanh_dong", json=sai, headers=H1)
    kt("429 kem loi tieng Viet ro muc gioi han", r.status_code == 429 and "tối đa 3 lần mỗi phút" in r.json()["detail"], r.text)
    kt("phien khac khong bi anh huong", c.post("/api/hanh_dong", json=sai, headers={"x-phien": "ktCongCuMoi0002"}).status_code
       == 400)
    kt("header phien rac -> tinh theo IP (khong ne duoc gioi han)", GH.khoa_phien(type("R", (), {
        "headers": {"x-phien": "../../x"}, "client": type("C", (), {"host": "1.2.3.4"})()})()) == "ip:1.2.3.4")
    main.limiter.reset()
    H3 = {"x-phien": "ktCongCuMoi0003"}
    ma_ = [c.post("/api/chat", json={"tin_nhan": "xin chào"}, headers=H3).status_code for _ in range(3)]
    kt("tro ly AI: lan thu 3 trong 1 phut cung phien -> 429", ma_ == [200, 200, 429], str(ma_))
    main.limiter.reset()
    ma_ = [c.post("/api/chat", json={"tin_nhan": "xin chào"}, headers={"x-phien": f"ktCongCuMoiTA{i:03d}"})
           for i in range(5)]
    kt("tro ly AI: tran CHUNG ca app / ngay (4) -> phien moi cung bi 429 + bao het luot hom nay",
       [x.status_code for x in ma_] == [200, 200, 200, 200, 429] and "hôm nay" in ma_[-1].json()["detail"],
       str([x.status_code for x in ma_]) + ma_[-1].text[:120])
    main.limiter.reset()
    ma_ = [c.post("/api/tk/dang_nhap", json={"email": f"khong{i}@vidu.vn", "mat_khau": "sai12345"}).status_code
           for i in range(4)]
    kt("dang nhap: qua 3 lan / phut tu cung IP (nhieu email khac nhau) -> 429", ma_[:3] != [429] * 3 and ma_[3] == 429,
       str(ma_))
    main.limiter.reset()

    # 2) NGAY LE CHINH THUC (holidays): nghi bu, ngay le moi -> loai 'le' (gia mua ngay le) + canh bao trong lich
    from lap_lich_vn import BoLapLichVN, ngay_le_vn
    kt("ngay nghi BU Gio To 27/04/2026 (quy tac cu khong co) -> 'le'", "le" in BoLapLichVN.loai_ngay(dt.date(2026, 4, 27)))
    kt("Ngay Van hoa Viet Nam 24/11/2026 -> 'le'; 25/11 khong", "le" in BoLapLichVN.loai_ngay(dt.date(2026, 11, 24))
       and "le" not in BoLapLichVN.loai_ngay(dt.date(2026, 11, 25)))
    kt("ten le tieng Viet", ngay_le_vn(2026).get(dt.date(2026, 9, 2)) == "Quốc khánh", str(ngay_le_vn(2026).get(dt.date(2026, 9, 2))))

    def canh_bao_(cau, ngay_bd, ma):
        r_ = c.post("/api/mot_cau", json={"cau": cau, "ngay_bd": ngay_bd}, headers={"x-phien": ma}).json()
        return r_.get("lich", {}).get("canh_bao") or []
    cb = canh_bao_("Huế 3 ngày 2 người 6 triệu", "2026-04-29", "ktCongCuMoiLe01")
    kt("chuyen 29/4-1/5 -> canh bao trung ky nghi le (30/04, 01/05)", any("trùng kỳ nghỉ lễ" in x and "30/04" in x and "01/05" in x
                                                                      for x in cb), str(cb)[:300])
    cb = canh_bao_("Huế 2 ngày 2 người 5 triệu", "2027-02-05", "ktCongCuMoiLe02")
    kt("chuyen dip Tet Nguyen Dan -> them canh bao quan an / cua hang nghi Tet", any("Tết Nguyên Đán" in x for x in cb)
       and any("quán ăn, cửa hàng nghỉ" in x for x in cb), str(cb)[:300])
    cb = canh_bao_("Huế 2 ngày 2 người 5 triệu", "2027-01-01", "ktCongCuMoiLe03")
    kt("Tet Duong lich: canh bao ky nghi le nhung KHONG canh bao nghi Tet", any("Tết Dương lịch" in x for x in cb)
       and not any("quán ăn, cửa hàng nghỉ" in x for x in cb), str(cb)[:300])
    cb = canh_bao_("Huế 2 ngày 2 người 5 triệu", "2026-12-10", "ktCongCuMoiLe04")
    kt("ngay thuong -> khong canh bao le", not any("kỳ nghỉ lễ" in x for x in cb), str(cb)[:200])
    main.limiter.reset()

    # 3) DUONG DI THAT (OSRM gia / Valhalla gia) + CHO O QUANH KHU NGU
    import duong_di as DD
    import requests as _rq
    DD.GIAN_CACH_GIAY = 0
    goi_ngoai = []

    class _Tra:
        def __init__(self, j, ma=200):
            self._j, self.status_code = j, ma

        def json(self):
            return self._j

    def _ma_hoa6(ds):                                   # ma hoa polyline 6 chu so (nhu Valhalla)
        out, la0, lo0 = [], 0, 0
        for la, lo in ds:
            for d in (round(la * 1e6) - la0, round(lo * 1e6) - lo0):
                v = ~(d << 1) if d < 0 else d << 1
                while v >= 0x20:
                    out.append(chr((0x20 | (v & 0x1F)) + 63))
                    v >>= 5
                out.append(chr(v + 63))
            la0, lo0 = round(la * 1e6), round(lo * 1e6)
        return "".join(out)

    class _Requests:
        RequestException = _rq.RequestException

        def get(self, url, params=None, headers=None, timeout=None):
            goi_ngoai.append(("get", url, params))
            return _Tra({"code": "Ok", "routes": [{"geometry": {"coordinates": [[107.59, 16.46], [107.6, 16.47], [107.61, 16.48]]},
                                                   "distance": 5300, "duration": 720}]})

        def post(self, url, json=None, headers=None, timeout=None):
            goi_ngoai.append(("post", url, json))
            if url.endswith("/isochrone"):
                return _Tra({"features": [{"geometry": {"type": "Polygon",
                                                        "coordinates": [[[107.59, 16.46], [107.6, 16.47], [107.58, 16.47]]]}}]})
            return _Tra({"trip": {"legs": [{"shape": _ma_hoa6([(16.46, 107.59), (16.47, 107.6)])}],
                                  "summary": {"length": 4.2, "time": 600}}})
    DD.requests = _Requests()
    os.environ.pop("VALHALLA_URL", None)
    td = [[16.46, 107.59], [16.48, 107.61]]
    r = c.post("/api/duong_di", json={"toa_do": td}).json()
    kt("OSRM: hinh duong doi [lon,lat] -> [lat,lon], km, phut, nguon", r.get("co") and r["hinh"][0] == [16.46, 107.59]
       and r["km"] == 5.3 and r["phut"] == 12 and "OSRM" in r["nguon"], str(r)[:200])
    kt("OSRM: dung dich vu route/driving, toa do lon,lat", goi_ngoai and "/route/v1/driving/107.59,16.46;107.61,16.48"
       in goi_ngoai[-1][1], str(goi_ngoai[-1:]))
    n0 = len(goi_ngoai)
    r = c.post("/api/duong_di", json={"toa_do": td}).json()
    kt("goi lai cung duong -> lay luu dem, khong goi dich vu ngoai", r.get("tu_luu_dem") and len(goi_ngoai) == n0)
    r = c.post("/api/duong_di", json={"toa_do": [[48.85, 2.35], [48.86, 2.36]]}).json()
    kt("toa do ngoai Viet Nam -> tu choi, khong goi ngoai", not r["co"] and "Việt Nam" in r["loi"] and len(goi_ngoai) == n0)
    kt("qua 25 diem -> 422", c.post("/api/duong_di", json={"toa_do": [[16.4 + i / 1000, 107.5] for i in range(26)]})
       .status_code == 422)
    os.environ["OSRM_URL"] = ""
    r = c.post("/api/duong_di", json={"toa_do": [[16.40, 107.50], [16.41, 107.52]]}).json()
    kt("OSRM_URL trong -> co=False (giao dien giu duong net dut)", not r["co"] and "chưa bật" in r["loi"], str(r))
    kt("dich_vu_ban_do: tat het", c.get("/api/dich_vu_ban_do").json() == {"duong_di": False, "xe_may": False,
                                                                           "vung_di_duoc": False})
    os.environ.pop("OSRM_URL")
    os.environ["VALHALLA_URL"] = "http://valhalla.thu"
    r = c.post("/api/duong_di", json={"toa_do": [[16.40, 107.50], [16.42, 107.53]], "phuong_tien": "xe_may"}).json()
    kt("xe may + VALHALLA_URL -> Valhalla motor_scooter, giai ma polyline6", r.get("co") and r["che_do"] == "xe máy"
       and goi_ngoai[-1][2]["costing"] == "motor_scooter" and r["hinh"] == [[16.46, 107.59], [16.47, 107.6]], str(r)[:200])
    r = c.get("/api/vung_di_duoc?lat=16.46&lon=107.59&phut=15").json()
    kt("vung di duoc 15 phut di bo (isochrone) -> da giac [lat,lon]", r.get("co") and r["vung"][0] == [16.46, 107.59]
       and goi_ngoai[-1][2]["contours"] == [{"time": 15}] and goi_ngoai[-1][2]["costing"] == "pedestrian", str(r)[:160])
    kt("dich_vu_ban_do: Valhalla bat -> co vung di duoc + xe may", c.get("/api/dich_vu_ban_do").json()["vung_di_duoc"])
    os.environ.pop("VALHALLA_URL")
    kt("vung di duoc khi chua cau hinh Valhalla -> co=False", not c.get("/api/vung_di_duoc?lat=16.4&lon=107.5").json()["co"])
    r = c.get("/api/cho_o_quanh?vung=hue&lat=16.4637&lon=107.5909&hang_ks=3sao").json()
    kt("cho o quanh khu ngu: nhieu cho, co toa do de ve len ban do", len(r["ds"]) >= 20 and all(
        isinstance(z["lat"], float) and isinstance(z["lon"], float) for z in r["ds"]), str(len(r["ds"])))
    kt("cho o quanh: vung khong co -> 404", c.get("/api/cho_o_quanh?vung=khong_co&lat=16.4&lon=107.5").status_code == 404)
    r = c.post("/api/mot_cau", json={"cau": "Sa Pa 2 ngày 1 người 3 triệu đi xe máy, ở homestay", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktCongCuMoiBD01"}).json()
    kt("lich tra them phuong_tien + hang_ks cho ban do", r["lich"].get("phuong_tien") == "xe_may"
       and r["lich"].get("hang_ks") == "tiet_kiem", str({k: r["lich"].get(k) for k in ("phuong_tien", "hang_ks")}))
    main.limiter.reset()

    # 4) BAN DO NGOAI TUYEN (PMTiles theo vung, data_vn/ban_do_ngoai_tuyen - tep that da tao bang xu_ly/tao_ban_do_ngoai_tuyen.py)
    ds_bd = c.get("/api/ban_do_ngoai_tuyen").json()["ds"]
    hue_bd = next((x for x in ds_bd if x["vung"] == "hue"), None)
    kt("danh muc ban do ngoai tuyen co Hue + url + kich thuoc", hue_bd and hue_bd["url"] == "/ban_do_ngoai_tuyen/hue.pmtiles"
       and hue_bd["kich_thuoc"] > 100_000, str(ds_bd)[:200])
    if hue_bd:
        r = c.get(hue_bd["url"], headers={"Range": "bytes=0-126"})
        kt("tai theo Range (protomaps-leaflet doc tung doan) -> 206 + dau tep 'PMTiles'", r.status_code == 206
           and r.content[:7] == b"PMTiles" and len(r.content) == 127, f"{r.status_code} {r.content[:8]!r}")
        from pmtiles.reader import MmapSource, Reader as _Rd
        with open(os.path.join(main.DIR_BD, "hue.pmtiles"), "rb") as f_:
            rd = _Rd(MmapSource(f_))
            h_ = rd.header()
            kt("tep PMTiles hop le: zoom 0-14, co o z12 o trung tam Hue", h_["max_zoom"] == 14 and rd.get(12, 3272, 1858) is not None,
               str({k: h_[k] for k in ("min_zoom", "max_zoom")}))
    r_lo = c.get("/ban_do_ngoai_tuyen/..%2Fmain.py")            # client chuan hoa ../ -> trang SPA, khong lo ma nguon
    kt("ten tep la / ../ -> khong lo tep ma nguon; ten sai dang -> 404", (r_lo.status_code == 404 or b"BACKEND FASTAPI"
       not in r_lo.content) and c.get("/ban_do_ngoai_tuyen/HUE.pmtiles").status_code == 404, str(r_lo.status_code))

    # 5) THOI TIET DU PHONG Open-Meteo (TU BAT, mac dinh tat - giu lua chon "chi WeatherAPI"); Open-Meteo GIA, luu dem TAM
    import requests as _rq2
    import thoi_tiet as TT
    TT.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")       # khong ghi vao luu dem thoi tiet that
    TT._ht.clear()
    goi_om = []

    class _Tra2:
        status_code = 200

        def __init__(self, j):
            self._j = j

        def json(self):
            return self._j

        def raise_for_status(self):
            return None

    def _om_get(url, params=None, timeout=None, **k_):
        goi_om.append(url)
        if "marine" in url:
            return _Tra2({"daily": {"time": ["2026-11-22", "2026-11-23"], "wave_height_max": [1.2, 2.4]}})
        if params and "minutely_15" in params:
            return _Tra2({"current": {"time": "2026-11-22T10:00", "temperature_2m": 26.0, "apparent_temperature": 28.0,
                                      "precipitation": 0.0, "weather_code": 2, "wind_speed_10m": 12.0, "is_day": 1,
                                      "relative_humidity_2m": 80},
                          "minutely_15": {"time": ["2026-11-22T10:15"], "precipitation": [0.6],
                                          "precipitation_probability": [70]}})
        return _Tra2({"daily": {"time": ["2026-11-22", "2026-11-23"], "precipitation_sum": [3.0, 25.0],
                                "precipitation_probability_max": [40, 90], "temperature_2m_max": [29, 27],
                                "temperature_2m_min": [22, 21], "apparent_temperature_max": [32, 29],
                                "wind_speed_10m_max": [15, 42], "weather_code": [2, 63]},
                      "hourly": {"time": ["2026-11-22T09:00"], "precipitation": [0.0], "precipitation_probability": [10],
                                 "temperature_2m": [26], "apparent_temperature": [28]},
                      "current": {"time": "2026-11-22T10:00", "temperature_2m": 26.0, "weather_code": 2, "is_day": 1}})
    goc_get = _rq2.get
    _rq2.get = _om_get
    khoa_wa = os.environ.pop("WEATHERAPI_KEY", None)
    try:
        os.environ.pop("THOI_TIET_DU_PHONG", None)
        kt("mac dinh (khong bat du phong) + thieu khoa WeatherAPI -> khong du bao, KHONG goi Open-Meteo",
           TT.du_bao_vung("hue") == {} and goi_om == [], str(goi_om))
        os.environ["THOI_TIET_DU_PHONG"] = "open_meteo"
        db = TT.du_bao_vung("hue")
        kt("bat du phong -> du bao Open-Meteo (mua, gio, song bien), ghi nguon", db.get("2026-11-23", {}).get("mua_mm") == 25.0
           and db["2026-11-23"]["song"] == 2.4 and TT.nguon_vung("hue") == "Open-Meteo", str(db)[:200])
        ht = TT.hien_tai("hue")
        kt("thoi tiet hien tai qua Open-Meteo: mo ta + sap mua 10:15 + nguon", ht and ht["mo_ta"] and ht["sap_mua"] == "10:15"
           and ht.get("nguon") == "Open-Meteo", str(ht)[:200])
    finally:
        _rq2.get = goc_get
        os.environ.pop("THOI_TIET_DU_PHONG", None)
        if khoa_wa:
            os.environ["WEATHERAPI_KEY"] = khoa_wa
        TT._ht.clear()

    # 6) 34 TINH / THANH tu 1/7/2025 (vietnamadminunits): noi xuat phat la tinh bat ky, ca TEN CU
    ds_t = main.dv._tinh_thanh()[0]
    kt("danh muc 34 tinh / thanh, moi tinh co vung du lich gan nhat", len(ds_t) == 34 and all(
        r["vung_gan"] in main.dv.b.cp.index for r in ds_t), str(len(ds_t)))
    x_ = main.dv.tinh_xuat_phat("Từ Bình Dương đi Đà Lạt 3 ngày")
    kt("ten CU 'Binh Duong' -> TP Ho Chi Minh (sap nhap 2025)", x_ and x_[0]["ten_ngan"] == "Hồ Chí Minh" and x_[1] == "Bình Dương",
       str(x_ and (x_[0]["ten_ngan"], x_[1])))
    kt("'Binh Duong' khong co 'tu' dang truoc -> khong phai noi xuat phat", main.dv.tinh_xuat_phat("Bình Dương có gì chơi") is None)
    r = c.post("/api/mot_cau", json={"cau": "Từ Bắc Ninh đi Đà Lạt 3 ngày 2 người 10 triệu", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktCongCuMoiTinh1"}).json()
    nd_ = r["hieu"].get("noi_di") or {}
    kt("'tu Bac Ninh' (khong phai vung du lich) -> di qua Ha Noi, tinh ca chang di + ve", nd_.get("tinh") == "Bắc Ninh"
       and nd_.get("vung") == "ha_noi" and any(d_["khoan"].startswith("Đi lại khứ hồi") for d_ in r["lich"]["chi_phi"])
       and any("qua Hà Nội" in g for g in r["hieu"].get("ghi_chu", [])), str(nd_) + str(r["hieu"].get("ghi_chu"))[:200])
    r = c.post("/api/mot_cau", json={"cau": "Đà Lạt 3 ngày 2 người 10 triệu", "ngay_bd": "2026-12-10",
                                     "sua": {"noi_di": "tinh:24"}}, headers={"x-phien": "ktCongCuMoiTinh2"}).json()
    kt("chon tinh trong o 'Đi từ' (tinh:24 = Bac Ninh) -> giu ma tinh de o chon hien dung", (r["hieu"].get("noi_di") or {}).get("ma")
       == "tinh:24", str(r["hieu"].get("noi_di")))
    kt("khoi tao tra 34 tinh cho o 'Đi từ'", len(c.get("/api/khoi_tao").json().get("tinh_thanh", [])) == 34)
    main.limiter.reset()

    # 7) TRO LY TRA LOI DAN (SSE /api/chat_dong) - mo hinh GIA, khong goi Groq
    import json as _js
    import tro_ly_ai as T
    tl = T.TroLy(main.dv, lambda msgs, tools: {"role": "assistant", "content": "x"})
    luot = [0]

    def _dong_gia(msgs, tools):
        luot[0] += 1
        if luot[0] == 1:                                   # vong 1: viet vai chu roi goi cong cu thoi tiet
            yield "chu", "Để mình xem "
            yield "xong", {"role": "assistant", "content": "Để mình xem ", "tool_calls": [
                {"id": "c1", "type": "function", "function": {"name": "thoi_tiet", "arguments": '{"vung": "hue"}'}}]}
        else:
            for doan in ("Huế ", "hôm nay ", "trời đẹp."):
                yield "chu", doan
            yield "xong", {"role": "assistant", "content": "Huế hôm nay trời đẹp."}
    tl.goi_dong = _dong_gia
    sk = list(tl.tra_loi_dong(main.ph("ktCongCuMoiSSE1"), "Huế hôm nay thế nào?"))
    loai_ = [e["loai"] for e in sk]
    kt("luong su kien: chu -> lam_lai -> cong_cu -> chu x3 -> xong", loai_ == ["chu", "lam_lai", "cong_cu", "chu", "chu", "chu", "xong"]
       and sk[2]["ten"] == "thoi_tiet", str(loai_))
    kt("su kien xong = ket qua da loc nhu /api/chat (tra_loi + cong_cu + the)", sk[-1]["tra_loi"] == "Huế hôm nay trời đẹp."
       and [x["ten"] for x in sk[-1]["cong_cu"]] == ["thoi_tiet"] and "the" in sk[-1], str(sk[-1])[:200])
    goc_def = T.TroLy.__init__.__defaults__
    T.TroLy.__init__.__defaults__ = (lambda msgs, tools: {"role": "assistant", "content": "Bạn nên ghé Hòn Chén Temple."},
                                     ) + goc_def[1:]
    try:
        r = c.post("/api/chat_dong", json={"tin_nhan": "Điện Hòn Chén có gì?"}, headers={"x-phien": "ktCongCuMoiSSE2"})
        ev = [_js.loads(d_[5:].strip()) for d_ in r.text.replace("\r\n", "\n").split("\n") if d_.startswith("data:")]
        kt("/api/chat_dong: text/event-stream, su kien cuoi 'xong' da doi ten tieng Viet", r.status_code == 200
           and "text/event-stream" in r.headers.get("content-type", "") and ev and ev[-1]["loai"] == "xong"
           and "Điện Hòn Chén" in ev[-1]["tra_loi"] and "Temple" not in ev[-1]["tra_loi"], r.text[:300])
        main.limiter.reset()
        H_ = {"x-phien": "ktCongCuMoiSSE3"}
        ma_ = [c.post("/api/chat", json={"tin_nhan": "a"}, headers=H_).status_code for _ in range(2)]
        ma_.append(c.post("/api/chat_dong", json={"tin_nhan": "a"}, headers=H_).status_code)
        kt("/api/chat va /api/chat_dong DUNG CHUNG bo dem gioi han (2/phut) -> lan 3 = 429", ma_ == [200, 200, 429], str(ma_))
    finally:
        T.TroLy.__init__.__defaults__ = goc_def
        main.limiter.reset()

    # 8) KIEM THAM SO CONG CU (Pydantic): sai luoc do -> loi cu the -> mo hinh tu sua o vong sau
    kt("ma dang chuoi so '78' -> 78 (chuan hoa)", T.kiem_tham_so("chi_tiet_dia_diem", {"ma": "78"}) == ({"ma": 78}, None))
    _, l1 = T.kiem_tham_so("chi_tiet_dia_diem", {"ma": "abc"})
    _, l2 = T.kiem_tham_so("lap_lich", {"cau": "Huế 2 ngày", "ngay_bat_dau": "10/12/2026"})
    _, l3 = T.kiem_tham_so("thoi_tiet", {"vung": None})
    kt("sai kieu / sai dinh dang ngay / thieu vung -> loi neu ro truong", l1 and "ma" in l1["loi"] and l2
       and "ngay_bat_dau" in l2["loi"] and l3 and "vung" in l3["loi"], str((l1, l2, l3))[:300])
    kt("ten tham so cu ma_vung van nhan", T.kiem_tham_so("thoi_tiet", {"ma_vung": "hue"})[0] == {"vung": "hue"})
    nk_ = []

    def _sai_roi_sua(msgs, tools):
        nk_.append(list(msgs))
        if len(nk_) == 1:
            return {"role": "assistant", "content": "", "tool_calls": [{"id": "a1", "type": "function", "function": {
                "name": "chi_tiet_dia_diem", "arguments": '{"ma": "abc"}'}}]}
        if len(nk_) == 2:
            return {"role": "assistant", "content": "", "tool_calls": [{"id": "a2", "type": "function", "function": {
                "name": "chi_tiet_dia_diem", "arguments": '{"ma": 78}'}}]}
        return {"role": "assistant", "content": "Đây là thông tin."}
    r = T.TroLy(main.dv, _sai_roi_sua).tra_loi(main.ph("ktCongCuMoiTS01"), "điểm 78 có gì?")
    tool_ = [_js.loads(m_["content"]) for m_ in nk_[-1] if m_.get("role") == "tool"]
    kt("mo hinh goi sai -> nhan loi tham so -> goi lai dung -> tra loi", r["tra_loi"] == "Đây là thông tin." and len(tool_) == 2
       and "tham số không hợp lệ" in tool_[0].get("loi", "") and "loi" not in tool_[1], str(tool_)[:300])

    # 9) THONG BAO DAY (Web Push): dang ky, nhac "mai di" 1 lan / ngay, dang ky het han -> xoa. Ham gui GIA (khong goi FCM)
    import thong_bao_day as TBD
    main.limiter.reset()
    k_ = c.get("/api/day/khoa").json()
    kt("khoa VAPID cong khai (65 byte -> 87 ky tu base64url)", k_["bat"] and len(k_["khoa"]) == 87, str(k_)[:120])
    kt("dang ky khi chua dang nhap -> 401", c.post("/api/day/dang_ky", json={"endpoint": "https://x.vd/a", "keys": {}})
       .status_code in (401, 403))
    HD = {"x-phien": "ktCongCuMoiDay1"}
    c.post("/api/tk/dang_ky", json={"email": "kt-day@vd.vn", "ten": "KT", "mat_khau": "Kt@12345678"}, headers=HD)
    sub_ = {"endpoint": "https://push.vidu.test/dang-ky/abcdefghijk", "keys": {"p256dh": "B" * 87, "auth": "a" * 22}}
    r = c.post("/api/day/dang_ky", json=sub_)
    kt("dang ky nhan thong bao (da dang nhap)", r.status_code == 200 and r.json()["so"] == 1, r.text[:200])
    kt("endpoint khong phai https -> 400", c.post("/api/day/dang_ky", json={"endpoint": "http://x.vd/abcdefghijk",
                                                                          "keys": sub_["keys"]}).status_code == 400)
    mai_ = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    c.post("/api/mot_cau", json={"cau": "Huế 2 ngày 2 người 5 triệu", "ngay_bd": mai_}, headers=HD)
    kt("luu lich bat dau NGAY MAI", c.post("/api/tk/lich", json={"ten": "Huế mai đi"}, headers=HD).status_code == 200)
    da_gui = []
    goc_wp = TBD._webpush
    TBD._webpush = lambda **k_: da_gui.append(_js.loads(k_["data"])) or "ok"
    try:
        n1 = TBD.quet_nhac(main.dv, mai_di=True, du_bao=False)
        n2 = TBD.quet_nhac(main.dv, mai_di=True, du_bao=False)
        kt("nhac 'mai bat dau chuyen' 1 lan, quet lai cung ngay -> khong gui trung", n1 == 1 and n2 == 0 and da_gui
           and "Mai bắt đầu" in da_gui[0]["tieu_de"] and "Huế mai đi" in da_gui[0]["noi_dung"], str(da_gui)[:200])
        kt("gui thu -> 1 thiet bi", c.post("/api/day/thu").json()["da_gui"] == 1)

        class _HetHan(Exception):
            response = type("R", (), {"status_code": 410})()

        def _loi410(**k_):
            raise _HetHan()
        TBD._webpush = _loi410
        c.post("/api/day/thu")
        kt("dich vu bao dang ky het han (410) -> tu xoa", c.get("/api/day/trang_thai").json()["so"] == 0)
    finally:
        TBD._webpush = goc_wp

    # 10) DANG NHAP BANG GOOGLE (Authlib) - nha cung cap GIA (khong goi Google that)
    for k_ in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"):
        os.environ.pop(k_, None)
    kt("chua cau hinh -> an nut (bat=False), /api/tk/google -> 404", c.get("/api/tk/google/bat").json() == {"bat": False}
       and c.get("/api/tk/google", follow_redirects=False).status_code == 404)
    os.environ.update(GOOGLE_CLIENT_ID="gia", GOOGLE_CLIENT_SECRET="gia")
    nguoi_gg = [{"email": "kt-gg@vd.vn", "email_verified": True, "name": "Gia Google"}]

    class _Google:
        async def authorize_redirect(self, request, uri):
            from starlette.responses import RedirectResponse as _RR
            return _RR("https://accounts.google.com/o/oauth2/v2/auth?redirect_uri=" + uri, status_code=302)

        async def authorize_access_token(self, request):
            return {"userinfo": nguoi_gg[0]}
    main._OAUTH[:] = [type("O", (), {"google": _Google()})()]
    try:
        c.post("/api/tk/dang_xuat")
        r = c.get("/api/tk/google", follow_redirects=False)
        kt("bat -> chuyen sang Google kem dia chi goi lai /api/tk/google/goi_lai", r.status_code == 302
           and "/api/tk/google/goi_lai" in r.headers.get("location", ""), str(r.headers.get("location"))[:160])
        r = c.get("/api/tk/google/goi_lai", follow_redirects=False)
        kt("email DA xac minh -> tao tai khoan, dat cookie dang nhap, ve /tai-khoan/lich", r.status_code == 303
           and r.headers.get("location") == "/tai-khoan/lich"
           and (c.get("/api/tk/toi").json().get("nguoi_dung") or {}).get("email") == "kt-gg@vd.vn", r.text[:160])
        c.post("/api/tk/dang_xuat")
        nguoi_gg[0] = {"email": "chua-xm@vd.vn", "email_verified": False, "name": "X"}
        r = c.get("/api/tk/google/goi_lai", follow_redirects=False)
        kt("email CHUA xac minh -> khong dang nhap, bao loi", r.headers.get("location") == "/?dang_nhap=chua_xac_minh"
           and c.get("/api/tk/toi").json().get("nguoi_dung") is None)
    finally:
        main._OAUTH.clear()
        for k_ in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"):
            os.environ.pop(k_, None)

    # 11) TRA GIA WEB qua SearXNG tu chay + trafilatura (dich vu GIA): khong khoa Tavily / Tavily het han muc -> SearXNG
    import tra_web as TW
    goi_sx = []

    class _TraSX:
        def __init__(self, ma, j=None):
            self.status_code, self._j, self.text = ma, j or {}, ""

        def json(self):
            return self._j

    def _sx_get(url, params=None, headers=None, timeout=None):
        goi_sx.append(params)
        return _TraSX(200, {"results": [
            {"title": "Bảng giá vé Đại Nội Huế 2026", "url": "https://hueworldheritage.org.vn/gia-ve",
             "content": "Giá vé tham quan...", "publishedDate": "2026-10-01T00:00:00"},
            {"title": "Kinh nghiệm đi Huế", "url": "https://blog.vidu.vn/hue", "content": "Đi Huế mùa nào đẹp"}]})
    goc_get_tw, goc_post_tw, goc_doc = TW.requests.get, TW.requests.post, TW._doc_trang
    TW.requests.get = _sx_get
    TW._doc_trang = lambda url: ("Giờ mở cửa 7:00 – 17:30. Vé người lớn: 200.000đ/lượt. Trẻ em từ 7 đến 12 tuổi 40.000 đồng. "
                                 "Bãi đỗ xe rộng.") if "hueworldheritage" in url else "Huế đẹp quanh năm."
    khoa_tv = os.environ.pop("TAVILY_API_KEY", None)
    try:
        os.environ.pop("SEARXNG_URL", None)
        TW._luu.clear()
        try:
            TW.tra_gia("Đại Nội", "Huế")
            loi_ = ""
        except TW.LoiTraWeb as e:
            loi_ = str(e)
        kt("khong Tavily, khong SearXNG -> bao chua cau hinh", "chưa được cấu hình" in loi_, loi_)
        os.environ["SEARXNG_URL"] = "http://searxng.thu:8080"
        TW._luu.clear()
        kq = TW.tra_gia("Đại Nội", "Huế")
        kt("chi co SearXNG -> tim duoc, dinh dang JSON, nguon ghi SearXNG", kq["ket_qua"] and "SearXNG" in kq["nguon"]
           and goi_sx[-1]["format"] == "json" and goi_sx[-1]["q"].startswith("giá vé Đại Nội"), str(kq)[:200])
        kt("trafilatura: doan trich = cau CO GIA cua noi dung chinh (bo cau khong lien quan)",
           "200.000đ" in kq["ket_qua"][0]["trich"] and "Bãi đỗ xe" not in kq["ket_qua"][0]["trich"], kq["ket_qua"][0]["trich"])
        os.environ["TAVILY_API_KEY"] = "gia"
        TW.requests.post = lambda *a_, **k_: _TraSX(432)
        TW._luu.clear()
        TW._dem.update(ngay=None, so=0)
        kq = TW.tra_gia("Lăng Tự Đức", "Huế")
        kt("Tavily het han muc thang (432) -> tu chuyen SearXNG", "SearXNG" in kq["nguon"] and kq["ket_qua"], str(kq)[:160])
    finally:
        TW.requests.get, TW.requests.post, TW._doc_trang = goc_get_tw, goc_post_tw, goc_doc
        os.environ.pop("SEARXNG_URL", None)
        os.environ.pop("TAVILY_API_KEY", None)
        if khoa_tv:
            os.environ["TAVILY_API_KEY"] = khoa_tv
        TW._luu.clear()

    # 12) underthesea NER: noi den app chua co -> noi ro ten + goi y vung du lich gan nhat (tinh, ca ten cu)
    la_ = main.dv.dia_danh_la("Tôi muốn đi Bắc Giang 2 ngày")
    kt("NER bat 'Bắc Giang' (tinh cu, nay thuoc Bac Ninh) -> goi y vung gan nhat", la_ and la_[0][0] == "Bắc Giang"
       and la_[0][1] and la_[0][1]["tinh"] == "Bắc Ninh" and la_[0][1]["ten_cu"] == "Bắc Giang", str(la_))
    kt("dia danh app DA co (Huế) -> khong coi la la", not main.dv.dia_danh_la("đi Huế 3 ngày"))
    r = c.post("/api/mot_cau", json={"cau": "Tôi muốn đi Bắc Giang 2 ngày 2 người 4 triệu", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktCongCuMoiNER1"}).json()
    kt("mot_cau: ghi chu noi ro 'chưa có lịch cho Bắc Giang' + vung gan nhat", any("chưa có lịch cho Bắc Giang" in g
       and "gần nhất" in g for g in (r.get("hieu") or {}).get("ghi_chu", [])), str((r.get("hieu") or {}).get("ghi_chu"))[:300])

    # 13) TIM DIA CHI NOI DI (Photon tu chay - GIA): goi y khi go -> toa do -> vung gan nhat, tinh chang di + ve
    import tim_dia_chi as TDC
    os.environ.pop("PHOTON_URL", None)
    kt("chua cau hinh Photon -> bat=False, khoi_tao an o go dia chi", c.get("/api/dia_chi?q=Cau Giay").json()["bat"] is False
       and c.get("/api/khoi_tao").json().get("tim_dia_chi") is False)
    os.environ["PHOTON_URL"] = "http://photon.thu:2322"
    goc_get_dc = TDC.requests.get
    goi_dc = []

    class _TraDC:
        def __init__(self, j):
            self._j = j

        def json(self):
            return self._j

        def raise_for_status(self):
            return None

    def _photon(url, params=None, headers=None, timeout=None):
        goi_dc.append((url, params))
        return _TraDC({"features": [{"geometry": {"coordinates": [105.7938, 21.0362]},
                                     "properties": {"name": "Cầu Giấy", "city": "Hà Nội", "country": "Việt Nam"}}]})
    TDC.requests.get = _photon
    try:
        r = c.get("/api/dia_chi?q=Cầu Giấy").json()
        kt("goi y dia chi (Photon): nhan + toa do, tim trong khung Viet Nam", r["bat"] and r["ds"][0]["nhan"] == "Cầu Giấy, Hà Nội"
           and goi_dc[-1][1]["bbox"] == TDC.KHUNG_VN and goi_dc[-1][0].endswith("/api"), str(r)[:200])
        r = c.post("/api/mot_cau", json={"cau": "Đà Lạt 3 ngày 2 người 10 triệu", "ngay_bd": "2026-12-10",
                                         "sua": {"noi_di": "toa_do:21.0362,105.7938|Cầu Giấy, Hà Nội"}},
                   headers={"x-phien": "ktCongCuMoiDC01"}).json()
        nd_ = (r.get("hieu") or {}).get("noi_di") or {}
        kt("chon dia chi -> qua vung gan nhat (Ha Noi), tinh chang di + ve, giu ma de o chon hien lai", nd_.get("vung") == "ha_noi"
           and nd_.get("ma", "").startswith("toa_do:") and any(d_["khoan"].startswith("Đi lại khứ hồi") for d_ in r["lich"]["chi_phi"]),
           str(nd_))
    finally:
        TDC.requests.get = goc_get_dc
        os.environ.pop("PHOTON_URL", None)

    # 14) NHAN DANG GIONG NOI TREN MAY CHU (PhoWhisper) - ham nhan dang GIA (khong nap mo hinh)
    import nhan_giong_noi as NGN
    os.environ.pop("ASR_BAT", None)
    kt("chua bat ASR -> bat=False, gui ghi am -> 404", c.get("/api/giong_noi/bat").json() == {"bat": False}
       and c.post("/api/giong_noi", content=b"abc", headers={"content-type": "audio/webm"}).status_code == 404)
    os.environ["ASR_BAT"] = "1"
    goc_nd = NGN.nhan_dang
    NGN.nhan_dang = lambda du: "Huế ba ngày hai người sáu triệu" if du else ""
    try:
        r = c.post("/api/giong_noi", content=b"webm-gia", headers={"content-type": "audio/webm"})
        kt("bat ASR -> doan ghi am -> chu tieng Viet", r.status_code == 200 and r.json()["chu"].startswith("Huế"), r.text[:120])
        r = c.post("/api/giong_noi", content=b"x", headers={"content-type": "audio/webm",
                                                            "content-length": str(NGN.TOI_DA_BYTE + 1)})
        kt("ghi am qua 2 MB -> 413 (chua doc than)", r.status_code == 413, str(r.status_code))
    finally:
        NGN.nhan_dang = goc_nd
        os.environ.pop("ASR_BAT", None)

    # 15) SENTRY: chi bat khi co SENTRY_DSN; loc du lieu ca nhan truoc khi gui
    import giam_sat_loi as GSL
    os.environ.pop("SENTRY_DSN", None)
    kt("khong co SENTRY_DSN -> khong bat", GSL.bat() is False)
    ev_ = {"request": {"url": "http://localhost/api/mot_cau", "data": {"cau": "Huế 3 ngày, sđt 0912345678"},
                       "cookies": {"tb_tk": "bi-mat"}, "query_string": "email=a@b.vn",
                       "headers": {"X-Phien": "abc", "Cookie": "tb_tk=bi-mat", "Content-Type": "application/json"}},
           "user": {"email": "a@b.vn"},
           "exception": {"values": [{"stacktrace": {"frames": [{"function": "f", "vars": {"mat_khau": "123"}}]}}]}}
    lc = GSL.loc_su_kien(ev_)
    kt("Sentry: an noi dung yeu cau, cookie, header phien, truy van, nguoi dung, bien cuc bo; giu URL + Content-Type",
       lc["request"]["data"] == GSL.AN and lc["request"]["cookies"] == GSL.AN and lc["request"]["query_string"] == GSL.AN
       and lc["request"]["headers"]["X-Phien"] == GSL.AN and lc["request"]["headers"]["Content-Type"] == "application/json"
       and "user" not in lc and "vars" not in lc["exception"]["values"][0]["stacktrace"]["frames"][0]
       and lc["request"]["url"].endswith("/api/mot_cau"), str(lc)[:300])

print(f"\n{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

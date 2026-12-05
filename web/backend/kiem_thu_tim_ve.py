"""KIEM THU TIM VE XE / TAU / MAY BAY (tim_ve.py, 04/12/2026): dau moi san bay / ga, /api/tim_ve (nhom, duong dan, loi),
gia co nguon, tra gia web (tra_web.tim_web GIA), gia may bay hien tai qua SerpApi (requests.get GIA - KHONG goi mang).
CSDL TAM + bo dem / luu dem tam; bo moi khoa API that khoi moi truong truoc khi chay.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tim_ve.py"""
import datetime as dt
import json
import os
import sys
import tempfile
import time
import urllib.parse

tmp = tempfile.mkdtemp(prefix="kt_tim_ve_")
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["CAU_HINH_EMAIL"] = os.path.join(tmp, "email.json")
os.environ["ANH_THEM_CACHE"] = os.path.join(tmp, "anh_them.json")
os.environ["ANH_THEM"] = "0"
os.environ.setdefault("TU_BAT_NHUNG", "0")
os.environ["TRA_WEB_CACHE"] = ""
os.environ["VE_MAY_BAY_CACHE"] = os.path.join(tmp, "ve_may_bay.json")
os.environ.setdefault("TRO_LY_THONG_KE", "")
os.environ.setdefault("TRO_LY_BO_NHO", "0")
for k in ("SERPAPI_KEY", "SERPAPI_TOI_DA_THANG", "TAVILY_API_KEY"):   # khong bao gio goi dich vu that trong kiem thu
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import tim_ve as TV  # noqa: E402
import tra_web as TW  # noqa: E402

dem = [0, 0]
KHOA_GIA = "khoa-gia-kiem-thu-XYZ987"   # khoa GIA (khong phai khoa that) - kiem tra khong lo ra phan hoi


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


class TraLoiGia:
    def __init__(self, ma, j):
        self.status_code, self._j = ma, j

    def json(self):
        if isinstance(self._j, Exception):
            raise self._j
        return self._j


goi_serp = []


def serp_gia(tra):
    def f(url, params=None, headers=None, timeout=None):
        goi_serp.append(dict(url=url, params=dict(params or {}), headers=dict(headers or {})))
        return tra() if callable(tra) else tra
    return f


def chuyen(hang, so, di, den, gio_di, gio_den, phut, gia, dung=0):
    f = [dict(airline=hang, flight_number=so, departure_airport=dict(id=di, time=f"2027-01-03 {gio_di}"),
              arrival_airport=dict(id=den if not dung else "SGN", time=f"2027-01-03 {gio_den}"))]
    if dung:
        f.append(dict(airline=hang, flight_number=so + "b", departure_airport=dict(id="SGN", time="x"),
                      arrival_airport=dict(id=den, time=f"2027-01-03 {gio_den}")))
    return dict(flights=f, total_duration=phut, price=gia)


MAU_SERP = dict(
    best_flights=[chuyen("Vietjet Air", "VJ 511", "HAN", "DAD", "06:00", "07:20", 80, 1290000)],
    other_flights=[chuyen("Vietnam Airlines", "VN 155", "HAN", "DAD", "08:00", "09:20", 80, 1890000),
                   chuyen("Bamboo Airways", "QH 101", "HAN", "DAD", "10:00", "15:00", 300, 1290000, dung=1),
                   dict(flights=[], price=1),                                      # khong co chang -> bo
                   chuyen("Hang X", "XX 1", "HAN", "DAD", "11:00", "12:20", 80, None)],   # khong co gia -> bo
    price_insights=dict(lowest_price=1290000, price_level="low", typical_price_range=[1400000, 2100000]))


with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    b = dv.b
    ten = {v: t for v, t in dv.vung.items()}

    def ma(chuoi):
        return next(v for v, t in ten.items() if chuoi.lower() in t.lower())

    HN, DN, SP, PQ, CD, HL = "ha_noi", "da_nang_hoi_an", "sa_pa", "phu_quoc", "con_dao", "ha_long"
    HCM = "tphcm"
    NGAY = (dt.date.today() + dt.timedelta(days=30)).isoformat()
    NGAY_VE = (dt.date.today() + dt.timedelta(days=34)).isoformat()

    # ---------------------------------------------------------------- 1. dau moi
    print("--- 1. dau moi san bay / ga")
    dm = {v: TV.dau_moi(b, v) for v in dv.vung}
    kt("du dau moi cho moi vung (%d)" % len(dm), all(x["san_bay"]["ma"] and x["ga"]["ten"] for x in dm.values()))
    kt("Ha Noi -> HAN, ga Ha Noi", dm[HN]["san_bay"]["ma"] == "HAN" and dm[HN]["co_san_bay"]
       and dm[HN]["ga"]["ten"] == "Hà Nội" and dm[HN]["co_ga"], dm[HN])
    kt("Da Nang -> DAD + ga Da Nang", dm[DN]["san_bay"]["ma"] == "DAD" and dm[DN]["co_ga"], dm[DN])
    kt("Phu Quoc -> PQC, khong co ga", dm[PQ]["san_bay"]["ma"] == "PQC" and not dm[PQ]["co_ga"], dm[PQ])
    kt("Con Dao -> VCS", dm[CD]["san_bay"]["ma"] == "VCS" and dm[CD]["co_san_bay"], dm[CD])
    kt("san bay dao (PQC / VCS) chi dung cho chinh dao do",
       all(x["san_bay"]["ma"] not in TV.SAN_BAY_DAO or TV.SAN_BAY_DAO[x["san_bay"]["ma"]] == v for v, x in dm.items()),
       {v: x["san_bay"]["ma"] for v, x in dm.items()})
    kt("TP.HCM -> SGN + ga Sai Gon", dm[HCM]["san_bay"]["ma"] == "SGN" and dm[HCM]["ga"]["ten"] == "Sài Gòn", dm[HCM])
    kt("moi co_ga deu trong %d km" % TV.GA_TOI_DA_KM,
       all((x["ga"]["km"] <= TV.GA_TOI_DA_KM + 1) == x["co_ga"] or abs(x["ga"]["km"] - TV.GA_TOI_DA_KM) <= 1
           for x in dm.values()))
    kt("Da Lat khong lay ga Thap Cham", not (dm["da_lat"]["co_ga"] and "Tháp Chàm" in dm["da_lat"]["ga"]["ten"]),
       dm["da_lat"])

    # ---------------------------------------------------------------- 2. /api/tim_ve
    print("--- 2. /api/tim_ve")
    r = c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY, so_nguoi=2))
    kt("HN -> DN: 200", r.status_code == 200, r.text)
    j = r.json()
    nh = {n["loai"]: n for n in j["nhom"]}
    kt("co 3 nhom may_bay / tau_hoa / xe_khach, khong co tau_thuy",
       set(nh) == {"may_bay", "tau_hoa", "xe_khach"}, list(nh))
    kt("may bay co, HAN -> DAD", nh["may_bay"]["co"] and nh["may_bay"]["dau_moi"]["di"]["ma"] == "HAN"
       and nh["may_bay"]["dau_moi"]["den"]["ma"] == "DAD", nh["may_bay"]["dau_moi"])
    lk = {x["ten"]: x for x in nh["may_bay"]["lien_ket"]}
    gf = urllib.parse.urlparse(lk["Google Flights"]["url"])
    q = urllib.parse.parse_qs(gf.query)
    kt("Google Flights: dung host + q chua HAN, DAD, ngay", gf.netloc == "www.google.com" and gf.path == "/travel/flights"
       and q["q"][0] == f"One-way flights from HAN to DAD on {NGAY}" and q["curr"] == ["VND"], lk["Google Flights"])
    yymmdd = dt.date.fromisoformat(NGAY).strftime("%y%m%d")
    kt("Skyscanner: /han/dad/YYMMDD/?adultsv2=2",
       lk["Skyscanner"]["url"] == f"https://www.skyscanner.com.vn/transport/flights/han/dad/{yymmdd}/?adultsv2=2",
       lk["Skyscanner"]["url"])
    kt("trang hang bay: dien_san=False, https", all(not lk[t]["dien_san"] and lk[t]["url"].startswith("https://")
                                                     for t, _ in TV.HANG_BAY))
    kt("1 chieu: khong co lien_ket_ve, ngay_ve None", not nh["may_bay"]["lien_ket_ve"] and j["ngay_ve"] is None)
    kt("tau hoa co, dsvn", nh["tau_hoa"]["co"] and nh["tau_hoa"]["lien_ket"][0]["url"] == "https://dsvn.vn/")
    xk = {x["ten"]: x for x in nh["xe_khach"]["lien_ket"]}
    gm = urllib.parse.parse_qs(urllib.parse.urlparse(xk["Google Maps (chỉ đường xe công cộng)"]["url"]).query)
    kt("xe khach: Vexere + FUTA + Google Maps transit", "Vexere" in xk and "FUTA Bus Lines" in xk
       and gm.get("api") == ["1"] and gm.get("travelmode") == ["transit"] and "," in gm["origin"][0], xk)
    u = j["uoc_luong"]["di"]
    kt("uoc luong chieu di: tien > 0, tien_nguoi = tien / 2", u["tien"] > 0 and abs(u["tien_nguoi"] * 2 - u["tien"]) <= 1, u)
    kt("so_nguoi = 2, ten vung hien thi", j["so_nguoi"] == 2 and j["den"]["ten"] == ten[DN], j["den"])

    import lap_lich_vn as L
    x = L.di_chuyen_lien_tinh(b, HN, DN, 2)
    kt("uoc luong khop lap lich (di_chuyen_lien_tinh)", round(float(x["tien"])) == u["tien"], (x["tien"], u["tien"]))

    r = c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY, so_nguoi=1, ngay_ve=NGAY_VE)).json()
    nh = {n["loai"]: n for n in r["nhom"]}
    lk_ve = {x["ten"]: x["url"] for x in nh["may_bay"]["lien_ket_ve"]}
    kt("khu hoi: uoc_luong.ve + lien ket chieu ve DAD -> HAN",
       r["uoc_luong"]["ve"] and f"from DAD to HAN on {NGAY_VE}" in urllib.parse.unquote_plus(lk_ve["Google Flights"]), lk_ve)

    r = c.get("/api/tim_ve", params=dict(tu=HN, den=SP, ngay=NGAY)).json()
    nh = {n["loai"]: n for n in r["nhom"]}
    kt("HN -> Sa Pa: khong co may bay, ly do nhac san bay gan nhat",
       not nh["may_bay"]["co"] and "chưa có sân bay" in (nh["may_bay"]["ly_do"] or "") and not nh["may_bay"]["lien_ket"],
       nh["may_bay"])
    kt("HN -> Sa Pa: co tau (ga Lao Cai)", nh["tau_hoa"]["co"] and nh["tau_hoa"]["dau_moi"]["den"]["ten"] == "Lào Cai",
       nh["tau_hoa"]["dau_moi"])

    r = c.get("/api/tim_ve", params=dict(tu=HCM, den=PQ, ngay=NGAY)).json()
    nh = {n["loai"]: n for n in r["nhom"]}
    kt("TP.HCM -> Phu Quoc: may bay SGN -> PQC", nh["may_bay"]["co"] and nh["may_bay"]["dau_moi"]["den"]["ma"] == "PQC")
    kt("TP.HCM -> Phu Quoc: khong co xe khach thang", not nh["xe_khach"]["co"] and not nh["xe_khach"]["lien_ket"])
    kt("TP.HCM -> Phu Quoc: co nhom tau / pha + ghi chu", "tau_thuy" in nh and nh["tau_thuy"]["ghi_chu"], list(nh))
    kt("TP.HCM -> Phu Quoc: khong co tau hoa", not nh["tau_hoa"]["co"] and nh["tau_hoa"]["ly_do"], nh["tau_hoa"])

    r = c.get("/api/tim_ve", params=dict(tu=HN, den=HL, ngay=NGAY)).json()
    nh = {n["loai"]: n for n in r["nhom"]}
    kt("HN -> Ha Long: may bay HAN -> VDO hop le hoac bi chan co ly do",
       nh["may_bay"]["co"] or nh["may_bay"]["ly_do"], nh["may_bay"])

    # loi
    kt("trung vung -> 400", c.get("/api/tim_ve", params=dict(tu=HN, den=HN, ngay=NGAY)).status_code == 400)
    kt("vung la -> 400", c.get("/api/tim_ve", params=dict(tu="xyz", den=HN, ngay=NGAY)).status_code == 400)
    qua_khu = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    kt("ngay qua khu -> 422", c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=qua_khu)).status_code == 422)
    kt("ngay sai dinh dang -> 422", c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay="04/12/2026")).status_code == 422)
    kt("ngay ve truoc ngay di -> 422", c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY_VE, ngay_ve=NGAY))
       .status_code == 422)
    xa = (dt.date.today() + dt.timedelta(days=400)).isoformat()
    kt("ngay qua 330 ngay -> 422", c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=xa)).status_code == 422)
    r = c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY, so_nguoi=99)).json()
    kt("so_nguoi kep toi da 20", r["so_nguoi"] == 20, r["so_nguoi"])

    # ---------------------------------------------------------------- 3. gia co nguon (bo.lien_vung)
    print("--- 3. gia co nguon")
    cu = getattr(b, "lien_vung", None)
    b.lien_vung = {(HN, DN): [dict(phuong_tien="may_bay", hang="Vietjet Air", gio_di="06:00", thoi_luong=80, gia=1500000,
                                   ngay_chay="T2;T4", nguon="https://www.vietjetair.com/", ngay_kiem_tra="2026-12-01"),
                              dict(phuong_tien="tau_hoa", hang="SE1", gio_di="19:30", thoi_luong=960, gia=900000,
                                   ngay_chay="", nguon="https://dsvn.vn/", ngay_kiem_tra="2026-12-01")],
                   (DN, HN): [dict(phuong_tien="may_bay", hang="Vietnam Airlines", gio_di="18:00", thoi_luong=80,
                                   gia=2000000, ngay_chay="", nguon="https://www.vietnamairlines.com/",
                                   ngay_kiem_tra="2026-12-01")]}
    try:
        r = c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY, ngay_ve=NGAY_VE)).json()
        nh = {n["loai"]: n for n in r["nhom"]}
        mb = nh["may_bay"]["chuyen_co_nguon"]
        kt("may bay: 1 dong co nguon, ngay_chay 'T2, T4'", len(mb) == 1 and mb[0]["gia_nguoi"] == 1500000
           and mb[0]["ngay_chay"] == "T2, T4" and mb[0]["nguon"].startswith("https://"), mb)
        kt("tau hoa: dong SE1 vao dung nhom", [x["hang"] for x in nh["tau_hoa"]["chuyen_co_nguon"]] == ["SE1"])
        kt("xe khach: khong co dong co nguon", nh["xe_khach"]["chuyen_co_nguon"] == [])
        kt("chieu ve: dong DN -> HN", [x["hang"] for x in nh["may_bay"]["chuyen_co_nguon_ve"]] == ["Vietnam Airlines"])
        kt("uoc luong chieu di dung gia co nguon", r["uoc_luong"]["di"]["co_nguon"], r["uoc_luong"]["di"])
        r1 = c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY)).json()
        kt("1 chieu: khong lay dong chieu ve", all(n["chuyen_co_nguon_ve"] == [] for n in r1["nhom"]))
    finally:
        if cu is None:
            del b.lien_vung
        else:
            b.lien_vung = cu

    # ---------------------------------------------------------------- 4. tra gia web (tra_web.tim_web GIA)
    print("--- 4. tra gia web")
    cau_web = []
    tim_web_that = TW.tim_web

    def tim_web_gia(cau, loai="chung"):
        cau_web.append((cau, loai))
        return dict(cau_tim=cau, ket_qua=[dict(tieu_de="Giá vé", url="https://vi.example/ve", trich="từ 1.200.000đ",
                                              gia=["1.200.000đ"])], luu_y="chưa kiểm chứng", nguon="Tavily",
                    ngay_tra="2026-12-04", tu_luu_dem=False, khoa_bi_mat="khong-duoc-tra-ve")
    TW.tim_web = tim_web_gia
    try:
        r = c.get("/api/tim_ve/web", params=dict(tu=HN, den=DN, loai="tau_hoa"))
        j = r.json()
        kt("web: 200 + ket_qua", r.status_code == 200 and j["ket_qua"][0]["url"] == "https://vi.example/ve", r.text)
        kt("web: cau tim 'giá vé tàu hỏa Hà Nội đi ...', loai di_lai",
           cau_web and cau_web[-1][0].startswith("giá vé tàu hỏa " + ten[HN] + " đi ") and cau_web[-1][1] == "di_lai",
           cau_web)
        kt("web: chi tra cac truong cho phep", set(j) == {"cau_tim", "ket_qua", "luu_y", "nguon", "ngay_tra", "tu_luu_dem"},
           list(j))
        kt("web: loai la -> 400", c.get("/api/tim_ve/web", params=dict(tu=HN, den=DN, loai="ten_lua")).status_code == 400)

        def tim_web_loi(cau, loai="chung"):
            raise TW.LoiTraWeb("Chưa cấu hình tra web.")
        TW.tim_web = tim_web_loi
        r = c.get("/api/tim_ve/web", params=dict(tu=HN, den=DN, loai="may_bay"))
        kt("web: LoiTraWeb -> 503", r.status_code == 503, r.text)
    finally:
        TW.tim_web = tim_web_that

    # ---------------------------------------------------------------- 5. gia may bay hien tai (SerpApi GIA)
    print("--- 5. gia may bay (SerpApi gia)")
    get_that = TV.requests.get
    TV.requests.get = serp_gia(lambda: TraLoiGia(200, json.loads(json.dumps(MAU_SERP))))
    try:
        r = c.get("/api/tim_ve/trang_thai").json()
        kt("trang thai: tat khi chua co SERPAPI_KEY", r["bat"] is False and r["con_lai"] == 0, r)
        nh = {n["loai"]: n for n in c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY)).json()["nhom"]}
        kt("tra_gia_may_bay = False khi tat", nh["may_bay"]["tra_gia_may_bay"] is False)
        r = c.get("/api/tim_ve/may_bay", params=dict(di="HAN", den="DAD", ngay=NGAY))
        kt("may_bay khi tat -> 503, khong goi mang", r.status_code == 503 and not goi_serp, (r.status_code, len(goi_serp)))

        os.environ["SERPAPI_KEY"] = KHOA_GIA
        os.environ["SERPAPI_TOI_DA_THANG"] = "3"
        nh = {n["loai"]: n for n in c.get("/api/tim_ve", params=dict(tu=HN, den=DN, ngay=NGAY)).json()["nhom"]}
        kt("tra_gia_may_bay = True khi bat", nh["may_bay"]["tra_gia_may_bay"] is True)
        r = c.get("/api/tim_ve/may_bay", params=dict(di="han", den="DAD", ngay=NGAY))
        j = r.json()
        kt("may_bay: 200", r.status_code == 200, r.text)
        p = goi_serp[-1]["params"] if goi_serp else {}
        kt("tham so SerpApi: google_flights, 1 chieu, 1 nguoi lon, VND",
           p.get("engine") == "google_flights" and p.get("type") == 2 and p.get("adults") == 1
           and p.get("departure_id") == "HAN" and p.get("arrival_id") == "DAD" and p.get("outbound_date") == NGAY
           and p.get("currency") == "VND", p)
        kt("UA chung, khong co thong tin ca nhan", goi_serp and goi_serp[-1]["headers"].get("User-Agent")
           == "tripbuilder-research/1.0" and set(p) == {"engine", "departure_id", "arrival_id", "outbound_date", "type",
                                                         "adults", "travel_class", "currency", "hl", "gl", "api_key"}, p)
        ds = j.get("chuyen") or []
        kt("bo chuyen khong co chang / khong co gia -> con 3", len(ds) == 3, ds)
        kt("xep theo gia roi thoi gian", [(x["gia_nguoi"], x["phut"]) for x in ds]
           == [(1290000, 80), (1290000, 300), (1890000, 80)], ds)
        kt("chuyen noi: diem_dung 1, ha_canh lay chang cuoi", ds[1]["diem_dung"] == 1 and ds[1]["ha_canh"] == "15:00"
           and ds[1]["so_hieu"] == "QH 101, QH 101b" and ds[1]["hang"] == "Bamboo Airways", ds[1])
        kt("gio cat canh HH:MM", ds[0]["cat_canh"] == "06:00" and ds[0]["ha_canh"] == "07:20", ds[0])
        kt("price_insights", j["thap_nhat"] == 1290000 and j["muc_gia"] == "low"
           and j["khoang_thuong_gap"] == [1400000, 2100000], j)
        kt("tu_luu_dem False lan dau", j["tu_luu_dem"] is False)
        kt("khoa API khong lo ra phan hoi", KHOA_GIA not in r.text)
        n0 = len(goi_serp)
        j2 = c.get("/api/tim_ve/may_bay", params=dict(di="HAN", den="DAD", ngay=NGAY)).json()
        kt("lan 2: tu luu dem, khong goi mang", j2["tu_luu_dem"] is True and len(goi_serp) == n0, (j2.get("tu_luu_dem"), n0))
        with open(os.environ["VE_MAY_BAY_CACHE"], encoding="utf-8") as f:
            tep = f.read()
        kt("tep luu dem tam: co muc HAN-DAD, khong chua khoa", f"HAN-DAD-{NGAY}" in tep and KHOA_GIA not in tep)
        st = c.get("/api/tim_ve/trang_thai").json()
        kt("trang thai: da dung 1 / 3", st["bat"] and st["da_dung_thang"] == 1 and st["con_lai"] == 2, st)

        # loi tham so
        kt("ma san bay la -> 400", c.get("/api/tim_ve/may_bay", params=dict(di="XXX", den="DAD", ngay=NGAY))
           .status_code == 400)
        try:
            TV.gia_may_bay("HAN", "HAN", NGAY)
            kt("trung san bay -> LoiTimVe 400", False)
        except TV.LoiTimVe as e:
            kt("trung san bay -> LoiTimVe 400", e.ma == 400)

        # dich vu bao loi / khong co ket qua / mat ket noi (goi ham truc tiep - tranh gioi han 6/phut)
        n_ngay = [(dt.date.today() + dt.timedelta(days=40 + i)).isoformat() for i in range(6)]
        TV.requests.get = serp_gia(TraLoiGia(200, {"error": "Google Flights hasn't returned any results for this query."}))
        k = TV.gia_may_bay("HAN", "SGN", n_ngay[0])
        kt("khong co ket qua -> 200 voi danh sach rong", k["chuyen"] == [] and k["thap_nhat"] is None, k)
        TV.requests.get = serp_gia(TraLoiGia(401, {"error": "Invalid API key. " + KHOA_GIA}))
        try:
            TV.gia_may_bay("HAN", "SGN", n_ngay[1])
            kt("401 -> LoiTimVe 502", False)
        except TV.LoiTimVe as e:
            kt("401 -> LoiTimVe 502, thong bao khong chua khoa", e.ma == 502 and KHOA_GIA not in str(e), (e.ma, str(e)))
        # het tran thang (3): da dung 1 + 1 + 1 = 3 -> lan tiep 429
        try:
            TV.gia_may_bay("HAN", "SGN", n_ngay[2])
            kt("vuot tran thang -> 429", False)
        except TV.LoiTimVe as e:
            kt("vuot tran thang -> 429", e.ma == 429, (e.ma, str(e)))
        kt("vuot tran: khong goi them mang", len(goi_serp) == n0 + 2, len(goi_serp))
        r = c.get("/api/tim_ve/may_bay", params=dict(di="HAN", den="DAD", ngay=NGAY))
        kt("van doc duoc luu dem khi het tran", r.status_code == 200 and r.json()["tu_luu_dem"], r.status_code)

        os.environ["SERPAPI_TOI_DA_THANG"] = "100"
        import requests as RQ

        def mat_mang(*a, **k):
            raise RQ.ConnectionError("x " + KHOA_GIA)
        TV.requests.get = mat_mang
        try:
            TV.gia_may_bay("HAN", "SGN", n_ngay[3])
            kt("mat ket noi -> 503", False)
        except TV.LoiTimVe as e:
            kt("mat ket noi -> 503, khong lo khoa", e.ma == 503 and KHOA_GIA not in str(e), str(e))
        TV.requests.get = serp_gia(TraLoiGia(500, ValueError("khong phai json")))
        try:
            TV.gia_may_bay("HAN", "SGN", n_ngay[4])
            kt("500 khong phai JSON -> 503", False)
        except TV.LoiTimVe as e:
            kt("500 khong phai JSON -> 503", e.ma == 503, e.ma)
        os.environ["SERPAPI_TOI_DA_THANG"] = "abc"
        kt("SERPAPI_TOI_DA_THANG sai -> mac dinh 200", TV.toi_da_thang() == 200)
    finally:
        TV.requests.get = get_that
        os.environ.pop("SERPAPI_KEY", None)
        os.environ.pop("SERPAPI_TOI_DA_THANG", None)

    # ---------------------------------------------------------------- 6. lich trinh co noi_di
    print("--- 6. lich trinh tra noi_di")
    H = {"x-phien": "ktTimVe0000000001"}
    r = c.post("/api/lap_lich", json={"tuyen": [DN], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 25000000,
                                      "ngay_bd": NGAY, "noi_di": HN}, headers=H).json()
    kt("lich co truong noi_di", "noi_di" in r, (r.get("loi"), list(r)[:30]))
    kt("noi_di = ha_noi khi chon noi di", r.get("noi_di") == HN, r.get("noi_di"))
    r = c.post("/api/lap_lich", json={"tuyen": [DN], "so_ngay": 2, "so_nguoi": 1, "ngan_sach": 5000000,
                                      "ngay_bd": NGAY}, headers=H).json()
    kt("khong chon noi di -> noi_di rong", r.get("noi_di") == "", r.get("noi_di"))

print(f"\n=== {dem[1]}/{dem[0]} ===")
sys.exit(0 if dem[0] == dem[1] else 1)

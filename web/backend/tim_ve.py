# -*- coding: utf-8 -*-
"""
TIM VE XE / TAU / MAY BAY GIUA 2 VUNG (04/12/2026).

Ung dung KHONG ban ve, KHONG giu cho: tra cuu + so sanh roi dua nguoi dung sang trang dat ve that.
  1) Dau moi: san bay / ga tau GAN NHAT moi vung (toa do khach san trung tam cua vung, khoang cach duong chim bay).
     Vung khong co san bay trong 130 km -> bao "chua co san bay gan" + san bay gan nhat; ga tau trong 50 km.
  2) Gia CO NGUON do quan tri nhap (bang chuyen_lien_vung, bo.lien_vung) + UOC LUONG cua app (di_chuyen_lien_tinh, cung so voi
     lich trinh). Khong bia gia.
  3) Duong dan sang trang dat ve: Google Flights / Skyscanner (dien san san bay + ngay; dinh dang duong dan theo tai lieu
     ben thu ba - co the doi), trang chu hang bay, dsvn.vn, Vexere, FUTA, Google Maps chi duong cong cong (Maps URLs API).
     Khong tu lay du lieu (scrape) trang nao.
  4) tra_web(): gia tren web (tra_web.tim_web, Tavily, co luu dem) - trich doan CHUA KIEM CHUNG.
  5) gia_may_bay(): GIA MAY BAY HIEN TAI qua SerpApi (Google Flights), TUY CHON - chi bat khi dat SERPAPI_KEY. Goi mien phi
     250 luot / thang -> chi goi khi nguoi dung BAM, luu dem 6 gio (VE_MAY_BAY_CACHE), tran SERPAPI_TOI_DA_THANG (mac dinh
     200) / thang. Luon hoi 1 nguoi lon, mot chieu (type=2) -> gia 1 nguoi. Chi gui ma san bay + ngay (khong thong tin ca nhan).
"""
import datetime as dt
import json
import math
import os
import threading
import time
import urllib.parse

import requests

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UA = {"User-Agent": "tripbuilder-research/1.0"}
SAN_BAY_TOI_DA_KM = 130
GA_TOI_DA_KM = 50            # duong chim bay; 75 km cho ca Da Lat -> Thap Cham (tuyen khong chay khach) / My Tho
SAN_BAY_DAO = {"PQC": "phu_quoc", "VCS": "con_dao"}   # san bay tren dao chi dung cho chinh dao do (Ha Tien -> PQC phai qua bien)

# (ma IATA, ten, lat, lon) - san bay co chuyen thuong le noi dia (toa do xap xi nha ga)
SAN_BAY = [
    ("HAN", "Nội Bài (Hà Nội)", 21.2212, 105.8072), ("HPH", "Cát Bi (Hải Phòng)", 20.8194, 106.7250),
    ("VDO", "Vân Đồn (Quảng Ninh)", 21.1178, 107.4142), ("DIN", "Điện Biên Phủ", 21.3975, 103.0078),
    ("THD", "Thọ Xuân (Thanh Hóa)", 19.9017, 105.4678), ("VII", "Vinh (Nghệ An)", 18.7376, 105.6708),
    ("VDH", "Đồng Hới (Quảng Trị)", 17.5150, 106.5906), ("HUI", "Phú Bài (Huế)", 16.4015, 107.7030),
    ("DAD", "Đà Nẵng", 16.0439, 108.1994), ("VCL", "Chu Lai (Quảng Ngãi)", 15.4033, 108.7061),
    ("UIH", "Phù Cát (Quy Nhơn)", 13.9550, 109.0422), ("TBB", "Tuy Hòa", 13.0496, 109.3338),
    ("PXU", "Pleiku", 14.0045, 108.0172), ("BMV", "Buôn Ma Thuột", 12.6683, 108.1203),
    ("CXR", "Cam Ranh (Khánh Hòa)", 11.9982, 109.2194), ("DLI", "Liên Khương (Đà Lạt)", 11.7500, 108.3672),
    ("SGN", "Tân Sơn Nhất (TP.HCM)", 10.8188, 106.6520), ("VCS", "Côn Đảo", 8.7318, 106.6330),
    ("VCA", "Cần Thơ", 10.0851, 105.7119), ("VKG", "Rạch Giá", 9.9580, 105.1324),
    ("PQC", "Phú Quốc", 10.1698, 103.9931), ("CAH", "Cà Mau", 9.1777, 105.1778),
]
# (ten ga, lat, lon) - ga khach chinh tuyen Thong Nhat + Ha Noi - Lao Cai, Ha Noi - Hai Phong
GA = [
    ("Hà Nội", 21.0245, 105.8412), ("Lào Cai", 22.4946, 103.9708), ("Hải Phòng", 20.8561, 106.6870),
    ("Ninh Bình", 20.2565, 105.9758), ("Thanh Hóa", 19.8076, 105.7790), ("Vinh", 18.6862, 105.6650),
    ("Đồng Hới", 17.4726, 106.6077), ("Đông Hà", 16.8174, 107.0960), ("Huế", 16.4567, 107.5788),
    ("Đà Nẵng", 16.0717, 108.2094), ("Tam Kỳ", 15.5700, 108.4740), ("Quảng Ngãi", 15.1260, 108.7880),
    ("Diêu Trì (Quy Nhơn)", 13.8030, 109.1400), ("Tuy Hòa", 13.0880, 109.3020), ("Nha Trang", 12.2486, 109.1810),
    ("Tháp Chàm (Phan Rang)", 11.5880, 108.9440), ("Phan Thiết", 10.9480, 108.0990), ("Biên Hòa", 10.9500, 106.8180),
    ("Sài Gòn", 10.7823, 106.6772),
]
# dao CO san bay: chi neu ben tau (khong ghi gia - gia xem trang hang tau / "Tra giá trên web")
BEN_TAU_DAO = {"phu_quoc": "Tàu cao tốc từ Rạch Giá hoặc Hà Tiên ra Phú Quốc (bến Bãi Vòng); giá và giờ xem ở trang hãng "
                           "tàu hoặc bấm “Tra giá trên web”.",
               "con_dao": "Tàu cao tốc từ Trần Đề (Cần Thơ) hoặc Vũng Tàu ra Côn Đảo; giá và giờ xem ở trang hãng tàu "
                          "hoặc bấm “Tra giá trên web”."}
TEN_PT = {"may_bay": "Máy bay", "tau_hoa": "Tàu hỏa", "xe_khach": "Xe khách / limousine", "tau_thuy": "Tàu / phà ra đảo"}
HANG_BAY = [("Vietnam Airlines", "https://www.vietnamairlines.com/vn/vi/home"),
            ("Vietjet Air", "https://www.vietjetair.com/vi"), ("Bamboo Airways", "https://www.bambooairways.com/vn-vi/"),
            ("Vietravel Airlines", "https://www.vietravelairlines.com/vn/vi")]


class LoiTimVe(Exception):
    def __init__(self, ma, thong_bao):
        super().__init__(thong_bao)
        self.ma = ma


def _km(a, b, c, d):
    p = math.pi / 180
    h = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def _tam(b, v):
    c = b.cp.loc[v]
    return float(c["khach_san_lat"]), float(c["khach_san_lon"])


def dau_moi(b, v):
    """-> dict(san_bay=(ma, ten, km) gan nhat, ga=(ten, km) gan nhat, co_san_bay, co_ga)."""
    la, lo = _tam(b, v)
    sb = min(((m, t, _km(la, lo, x, y)) for m, t, x, y in SAN_BAY if SAN_BAY_DAO.get(m, v) == v), key=lambda z: z[2])
    ga = min(((t, _km(la, lo, x, y)) for t, x, y in GA), key=lambda z: z[1])
    return dict(san_bay=dict(ma=sb[0], ten=sb[1], km=round(sb[2])), co_san_bay=sb[2] <= SAN_BAY_TOI_DA_KM,
                ga=dict(ten=ga[0], km=round(ga[1])), co_ga=ga[1] <= GA_TOI_DA_KM)


def _ngay(s, ten="Ngày"):
    try:
        d = dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        raise LoiTimVe(422, f"{ten} không hợp lệ (định dạng YYYY-MM-DD).")
    if d < dt.date.today() or d > dt.date.today() + dt.timedelta(days=330):
        raise LoiTimVe(422, f"{ten} phải từ hôm nay đến 330 ngày tới.")
    return d


def _lien_ket_bay(sb_di, sb_den, ngay, so_nguoi):
    q = f"One-way flights from {sb_di} to {sb_den} on {ngay.isoformat()}"
    return [dict(ten="Google Flights", url="https://www.google.com/travel/flights?" + urllib.parse.urlencode(
                     dict(q=q, hl="vi", curr="VND")), dien_san=True),
            dict(ten="Skyscanner", url=f"https://www.skyscanner.com.vn/transport/flights/{sb_di.lower()}/{sb_den.lower()}/"
                                       f"{ngay.strftime('%y%m%d')}/?adultsv2={so_nguoi}", dien_san=True)] + \
           [dict(ten=t, url=u, dien_san=False) for t, u in HANG_BAY]


def _lien_ket_duong_bo(b, tu, den):
    (a, o), (c, d) = _tam(b, tu), _tam(b, den)
    maps = "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(
        dict(api=1, origin=f"{a:.5f},{o:.5f}", destination=f"{c:.5f},{d:.5f}", travelmode="transit"))
    return [dict(ten="Vexere", url="https://vexere.com/vi-VN", dien_san=False),
            dict(ten="FUTA Bus Lines", url="https://futabus.vn/", dien_san=False),
            dict(ten="Google Maps (chỉ đường xe công cộng)", url=maps, dien_san=True)]


def tim(dv, tu, den, ngay, so_nguoi=1, ngay_ve=None):
    """-> dict(tu, den, ngay, ngay_ve, so_nguoi, uoc_luong (app, cung so voi lich), nhom=[dict(loai, ten, co, ly_do,
    dau_moi, chuyen_co_nguon, lien_ket, tra_gia_may_bay)], luu_y)."""
    from lap_lich_vn import DAO_TAU, DAO_VN, TEN_PT_LV, di_chuyen_lien_tinh
    b = dv.b
    if tu not in dv.vung or den not in dv.vung:
        raise LoiTimVe(400, "Vùng không hợp lệ.")
    if tu == den:
        raise LoiTimVe(400, "Điểm đi và điểm đến trùng nhau.")
    so_nguoi = max(1, min(int(so_nguoi or 1), 20))
    d_di = _ngay(ngay, "Ngày đi")
    d_ve = _ngay(ngay_ve, "Ngày về") if ngay_ve else None
    if d_ve and d_ve < d_di:
        raise LoiTimVe(422, "Ngày về phải sau ngày đi.")
    m_tu, m_den = dau_moi(b, tu), dau_moi(b, den)
    co_nguon = list((getattr(b, "lien_vung", None) or {}).get((tu, den)) or [])
    co_nguon_ve = list((getattr(b, "lien_vung", None) or {}).get((den, tu)) or []) if d_ve else []

    def _uoc(a, c):
        x = dict(di_chuyen_lien_tinh(b, a, c, so_nguoi))
        return dict(phuong_tien=x["phuong_tien"], km=x.get("km"), phut=x.get("phut"), tien=round(float(x["tien"])),
                    tien_nguoi=round(float(x["tien"]) / so_nguoi), ghi_chu=x.get("ghi_chu"), co_nguon=bool(x.get("co_nguon")))
    uoc = dict(di=_uoc(tu, den), ve=_uoc(den, tu) if d_ve else None)

    def _dong(ds, loai):
        return [dict(hang=r.get("hang") or "", gio_di=r.get("gio_di") or "", phut=int(float(r.get("thoi_luong") or 0)),
                     gia_nguoi=round(float(r.get("gia") or 0)), ngay_chay=(r.get("ngay_chay") or "").replace(";", ", "),
                     nguon=r.get("nguon") or "", ngay_kiem_tra=r.get("ngay_kiem_tra") or "")
                for r in ds if r.get("phuong_tien") == loai]

    dao = {tu, den} & (set(DAO_VN) | set(DAO_TAU))
    nhom = []
    # --- may bay
    bay = m_tu["co_san_bay"] and m_den["co_san_bay"] and m_tu["san_bay"]["ma"] != m_den["san_bay"]["ma"]
    ly = None
    if not bay:
        thieu = [x for x, m in ((tu, m_tu), (den, m_den)) if not m["co_san_bay"]]
        ly = ("Hai vùng dùng chung sân bay " + m_tu["san_bay"]["ten"]) if not thieu else "; ".join(
            f"{dv.vung[x]} chưa có sân bay trong {SAN_BAY_TOI_DA_KM} km (gần nhất: {m['san_bay']['ten']}, ~{m['san_bay']['km']} km)"
            for x, m in ((tu, m_tu), (den, m_den)) if x in thieu)
    nhom.append(dict(loai="may_bay", ten=TEN_PT["may_bay"], co=bay, ly_do=ly,
                     dau_moi=dict(di=m_tu["san_bay"], den=m_den["san_bay"]),
                     chuyen_co_nguon=_dong(co_nguon, "may_bay"), chuyen_co_nguon_ve=_dong(co_nguon_ve, "may_bay"),
                     lien_ket=_lien_ket_bay(m_tu["san_bay"]["ma"], m_den["san_bay"]["ma"], d_di, so_nguoi) if bay else [],
                     lien_ket_ve=_lien_ket_bay(m_den["san_bay"]["ma"], m_tu["san_bay"]["ma"], d_ve, so_nguoi)
                     if bay and d_ve else [],
                     tra_gia_may_bay=bay and serpapi_bat()))
    # --- tau hoa
    tau = m_tu["co_ga"] and m_den["co_ga"] and m_tu["ga"]["ten"] != m_den["ga"]["ten"]
    ly = None
    if not tau:
        thieu = [(x, m) for x, m in ((tu, m_tu), (den, m_den)) if not m["co_ga"]]
        ly = ("Hai vùng dùng chung ga " + m_tu["ga"]["ten"]) if not thieu else "; ".join(
            f"{dv.vung[x]} không có ga tàu khách trong {GA_TOI_DA_KM} km" for x, _ in thieu)
    nhom.append(dict(loai="tau_hoa", ten=TEN_PT["tau_hoa"], co=tau, ly_do=ly,
                     dau_moi=dict(di=m_tu["ga"], den=m_den["ga"]),
                     chuyen_co_nguon=_dong(co_nguon, "tau_hoa"), chuyen_co_nguon_ve=_dong(co_nguon_ve, "tau_hoa"),
                     lien_ket=[dict(ten="Đường sắt Việt Nam (dsvn.vn)", url="https://dsvn.vn/", dien_san=False)] if tau else []))
    # --- xe khach (dao khong co san bay -> duong bo + tau; Phu Quoc / Con Dao -> khong co xe thang)
    xe = not ({tu, den} & set(DAO_VN))
    nhom.append(dict(loai="xe_khach", ten=TEN_PT["xe_khach"], co=xe,
                     ly_do=None if xe else "Phú Quốc / Côn Đảo không có xe khách đi thẳng (đi máy bay hoặc xe + tàu)",
                     chuyen_co_nguon=_dong(co_nguon, "xe_khach"), chuyen_co_nguon_ve=_dong(co_nguon_ve, "xe_khach"),
                     lien_ket=_lien_ket_duong_bo(b, tu, den) if xe else []))
    # --- tau / pha ra dao
    if dao or _dong(co_nguon, "tau_thuy"):
        ghi = [DAO_TAU[x][2] for x in dao if x in DAO_TAU] + [BEN_TAU_DAO[x] for x in dao if x in BEN_TAU_DAO]
        nhom.append(dict(loai="tau_thuy", ten=TEN_PT["tau_thuy"], co=True, ly_do=None, ghi_chu=ghi,
                         chuyen_co_nguon=_dong(co_nguon, "tau_thuy"), chuyen_co_nguon_ve=_dong(co_nguon_ve, "tau_thuy"),
                         lien_ket=[]))
    return dict(tu=dict(ma=tu, ten=dv.vung[tu]), den=dict(ma=den, ten=dv.vung[den]), ngay=d_di.isoformat(),
                ngay_ve=d_ve.isoformat() if d_ve else None, so_nguoi=so_nguoi, uoc_luong=uoc, nhom=nhom,
                ten_pt=TEN_PT_LV,
                luu_y="Ứng dụng không bán vé. Giá “có nguồn” do quản trị nhập kèm trang nguồn; giá “ước lượng” tính theo "
                      "quãng đường như trong lịch trình. Giá và chỗ thật xem ở trang đặt vé.")


def tra_web(dv, tu, den, loai):
    """gia ve tren web (Tavily qua tra_web.tim_web, luu dem 24 gio) cho 1 loai phuong tien."""
    import tra_web as TW
    if tu not in dv.vung or den not in dv.vung or loai not in TEN_PT:
        raise LoiTimVe(400, "Tham số không hợp lệ.")
    ten = {"may_bay": "giá vé máy bay", "tau_hoa": "giá vé tàu hỏa", "xe_khach": "giá vé xe khách giường nằm",
           "tau_thuy": "giá vé tàu cao tốc"}[loai]
    try:
        kq = TW.tim_web(f"{ten} {dv.vung[tu]} đi {dv.vung[den]}", "di_lai")
    except TW.LoiTraWeb as e:
        raise LoiTimVe(503, str(e))
    return {k: kq.get(k) for k in ("cau_tim", "ket_qua", "luu_y", "nguon", "ngay_tra", "tu_luu_dem")}


# ================================================================== gia may bay hien tai (SerpApi, tuy chon)
SERPAPI_URL = "https://serpapi.com/search.json"
LUU_GIO = 6
_khoa = threading.Lock()
_luu = {}


def serpapi_bat():
    return bool(os.environ.get("SERPAPI_KEY"))


def toi_da_thang():
    try:
        return max(0, int(os.environ.get("SERPAPI_TOI_DA_THANG", "200")))
    except ValueError:
        return 200


def _tep():
    v = os.environ.get("VE_MAY_BAY_CACHE")
    return v if v is not None else os.path.join(GOC, "ung_dung", "du_lieu_app", "ve_may_bay_cache.json")


def _nap():
    if "_da_nap" in _luu:
        return
    _luu["_da_nap"] = True
    p = _tep()
    if p and os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                x = json.load(f)
            _luu.update(x.get("muc") and {"muc": x["muc"]} or {})
            _luu["dem"] = x.get("dem") or {}
        except (OSError, ValueError):
            pass
    _luu.setdefault("muc", {})
    _luu.setdefault("dem", {})


def _ghi():
    p = _tep()
    if not p:
        return
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    bay_gio = time.time()
    muc = {k: v for k, v in _luu["muc"].items() if bay_gio - v[0] < LUU_GIO * 3600}
    with open(p + ".tam", "w", encoding="utf-8") as f:
        json.dump(dict(muc=muc, dem=_luu["dem"]), f, ensure_ascii=False)
    os.replace(p + ".tam", p)


def trang_thai():
    with _khoa:
        _nap()
        thang = dt.date.today().strftime("%Y-%m")
        da = int(_luu["dem"].get(thang, 0))
    return dict(bat=serpapi_bat(), da_dung_thang=da, toi_da_thang=toi_da_thang(),
                con_lai=max(0, toi_da_thang() - da) if serpapi_bat() else 0)


def _gon_chuyen(x):
    f = x.get("flights") or []
    if not f:
        return None
    return dict(hang=", ".join(dict.fromkeys(str(c.get("airline") or "") for c in f if c.get("airline"))),
                so_hieu=", ".join(str(c.get("flight_number") or "") for c in f if c.get("flight_number")),
                cat_canh=str((f[0].get("departure_airport") or {}).get("time") or "")[-5:],
                ha_canh=str((f[-1].get("arrival_airport") or {}).get("time") or "")[-5:],
                phut=x.get("total_duration"), diem_dung=max(0, len(f) - 1), gia_nguoi=x.get("price"))


def gia_may_bay(sb_di, sb_den, ngay):
    """gia ve may bay 1 chieu, 1 nguoi lon, hang pho thong (Google Flights qua SerpApi). Luu dem 6 gio."""
    ma_sb = {m for m, *_ in SAN_BAY}
    sb_di, sb_den = str(sb_di).upper(), str(sb_den).upper()
    if sb_di not in ma_sb or sb_den not in ma_sb or sb_di == sb_den:
        raise LoiTimVe(400, "Mã sân bay không hợp lệ.")
    d = _ngay(ngay, "Ngày bay")
    khoa = f"{sb_di}-{sb_den}-{d.isoformat()}"
    with _khoa:
        _nap()
        x = _luu["muc"].get(khoa)
        if x and time.time() - x[0] < LUU_GIO * 3600:
            return dict(x[1], tu_luu_dem=True)
        if not serpapi_bat():
            raise LoiTimVe(503, "Chức năng giá máy bay hiện tại chưa được bật trên máy chủ (thiếu SERPAPI_KEY).")
        thang = dt.date.today().strftime("%Y-%m")
        if int(_luu["dem"].get(thang, 0)) >= toi_da_thang():
            raise LoiTimVe(429, "Đã dùng hết lượt tra giá máy bay của tháng này – hãy mở Google Flights / Skyscanner.")
        _luu["dem"] = {thang: int(_luu["dem"].get(thang, 0)) + 1}     # chi giu thang hien tai
        _ghi()
    try:
        r = requests.get(SERPAPI_URL, params=dict(engine="google_flights", departure_id=sb_di, arrival_id=sb_den,
                                                  outbound_date=d.isoformat(), type=2, adults=1, travel_class=1,
                                                  currency="VND", hl="vi", gl="vn", api_key=os.environ["SERPAPI_KEY"]),
                         headers=UA, timeout=40)
    except requests.RequestException as e:
        raise LoiTimVe(503, f"Không kết nối được dịch vụ giá máy bay ({type(e).__name__}).")
    try:
        j = r.json()
    except ValueError:
        j = {}
    if r.status_code != 200 or j.get("error"):
        loi = str(j.get("error") or f"HTTP {r.status_code}")
        if "hasn't returned any results" in loi or "no results" in loi.lower():
            j = {}
        else:
            raise LoiTimVe(503 if r.status_code >= 500 or r.status_code == 200 else 502,
                           "Dịch vụ giá máy bay báo lỗi" + (" (hết lượt của tài khoản)" if r.status_code == 429 else "") + ".")
    ds = [c for c in (_gon_chuyen(x) for x in (j.get("best_flights") or []) + (j.get("other_flights") or [])) if c]
    ds = [c for c in ds if isinstance(c.get("gia_nguoi"), (int, float))]
    ds.sort(key=lambda c: (c["gia_nguoi"], c["phut"] or 0))
    pi = j.get("price_insights") or {}
    out = dict(san_bay_di=sb_di, san_bay_den=sb_den, ngay=d.isoformat(), chuyen=ds[:12],
               thap_nhat=pi.get("lowest_price"), muc_gia=pi.get("price_level"),
               khoang_thuong_gap=pi.get("typical_price_range"),
               nguon="Google Flights (qua SerpApi)", luc=dt.datetime.now().isoformat(timespec="minutes"),
               luu_y="Giá 1 người lớn, một chiều, hạng phổ thông lúc tra; có thể đổi khi đặt. Ứng dụng không bán vé.")
    with _khoa:
        _luu["muc"][khoa] = (time.time(), out)
        _ghi()
    return dict(out, tu_luu_dem=False)

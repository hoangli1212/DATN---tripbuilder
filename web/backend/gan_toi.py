# -*- coding: utf-8 -*-
"""
GAN TOI + DIEM DUNG DOC DUONG (22/11/2026) - tham khao Wanderlog "Nearby", Roadtrippers "Places along the route".

1) gan_toi(dv, lat, lon, loai, bk): dia diem tham quan / quan an / cho o trong ban kinh bk km quanh VI TRI HIEN TAI cua
   nguoi dung (trinh duyet hoi quyen Geolocation). Du lieu CO SAN tren may (danh muc dia diem, quan an Michelin + OSM, cho
   o Overture) -> khong goi dich vu ngoai. Kem TRANG THAI MO CUA luc nay (gio theo du lieu cua app - co the doi) va link
   chi duong Google Maps (chi co DIEM DEN; diem di de Google Maps tu lay vi tri tren may nguoi dung).
   RIENG TU: toa do gui bang POST (khong nam trong URL -> khong vao nhat ky truy cap cua may chu), KHONG luu, KHONG ghi
   nhat ky hanh vi; ket qua chi tra ve toa do da lam tron 3 chu so (~100 m).
2) diem_dung_doc_duong(dv, a, c): goi y <= 4 diem ghe tren chang duong bo giua 2 vung (khach san trung tam -> khach san
   trung tam): diem nam trong hanh lang LECH_KM quanh DOAN THANG noi 2 vung, o khoang 10-90 % quang duong va cach ca 2
   dau >= CACH_DAU_KM; xep theo muc noi tieng (so_tour). UOC THEO DUONG THANG (chua co hinh duong bo that) -> giao dien
   ghi ro, kem link Google Maps de nguoi dung tu kiem tra truoc khi ghe.
"""
import datetime as dt
import math
from urllib.parse import quote

import numpy as np

LOAI = ("tat_ca", "tham_quan", "an_uong", "cho_o", "thiet_yeu")
# TIEN ICH THIET YEU (03/12/2026, thu_thap/tien_ich_osm.py -> ung_dung/tien_ich_osm.csv, OSM): kieu -> ten hien thi
KIEU_TIEN_ICH = {"y_te": "Bệnh viện, phòng khám", "nha_thuoc": "Nhà thuốc", "atm": "ATM, ngân hàng", "xang": "Cây xăng",
                 "ve_sinh": "Nhà vệ sinh công cộng", "sac_dien": "Trạm sạc xe điện", "cong_an": "Công an"}
TIEN_ICH_MOI_KIEU = {"tat_ca": 3, "mot_loai": 8}       # so noi gan nhat moi kieu (tat ca nhom / chi nhom thiet yeu)
_TIEN_ICH = {}


def bang_tien_ich():
    """ung_dung/tien_ich_osm.csv (doc 1 lan) -> DataFrame co mo_phut / dong_phut; khong co tep -> rong."""
    if "d" not in _TIEN_ICH:
        import os
        import pandas as pd
        f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung",
                         "tien_ich_osm.csv")
        d = pd.read_csv(f, encoding="utf-8", dtype={"mo": str, "dong": str}).fillna(
            {"ten": "", "dia_chi": "", "mo": "", "dong": ""}) if os.path.exists(f) else pd.DataFrame()
        _TIEN_ICH["d"] = d
    return _TIEN_ICH["d"]
BK_MIN, BK_MAX = 0.3, 30.0
TOI_DA = {"tat_ca": 12, "mot_loai": 30}
TOC_DO_DI_BO = 4.5                                  # km/h -> uoc so phut di bo (<= 2 km)
LECH_KM = 12.0                                      # hanh lang quanh duong thang noi 2 vung
CACH_DAU_KM = 15.0                                  # bo diem qua gan diem di / diem den (da la "trong vung")
GIO_VN = dt.timezone(dt.timedelta(hours=7))

# 3 MIEN cho thong ke "Hanh trinh cua toi" (33 vung cua app; Tay Nguyen tinh vao mien Trung - cach chia "Trung Bo va Tay
# Nguyen" cua Tong cuc Thong ke). Vung moi chua co trong bang -> suy theo vi do (mien_cua).
MIEN = {
    **{v: "bac" for v in ("ha_noi", "ha_long", "ninh_binh", "sa_pa", "cao_bang", "cat_ba", "ha_giang", "mai_chau",
                          "moc_chau", "tay_bac")},
    **{v: "trung" for v in ("da_nang_hoi_an", "hue", "nha_trang", "quy_nhon", "phu_yen", "phong_nha", "ly_son",
                            "ninh_thuan", "phan_thiet", "da_lat", "tay_nguyen", "khe_sanh")},
    **{v: "nam" for v in ("phu_quoc", "can_tho", "con_dao", "chau_doc", "ca_mau", "cat_tien", "ha_tien",
                          "my_tho_ben_tre", "tphcm", "tay_ninh", "vung_tau")},
}
TEN_MIEN = {"bac": "Miền Bắc", "trung": "Miền Trung & Tây Nguyên", "nam": "Miền Nam"}


def mien_cua(cp, v):
    if v in MIEN:
        return MIEN[v]
    try:
        la, lo = float(cp.loc[v, "khach_san_lat"]), float(cp.loc[v, "khach_san_lon"])
    except (KeyError, TypeError, ValueError):
        return None
    return "bac" if la >= 20.0 else "trung" if la >= 11.5 or (la >= 10.5 and lo >= 107.8) else "nam"


def km_mang(lat, lon, la2, lo2):
    """khoang cach (km) duong chim bay tu 1 diem toi mang diem (haversine)."""
    la, lo = np.radians(float(lat)), np.radians(float(lon))
    la2, lo2 = np.radians(np.asarray(la2, float)), np.radians(np.asarray(lo2, float))
    return 2 * 6371 * np.arcsin(np.sqrt(np.sin((la2 - la) / 2) ** 2 + np.cos(la) * np.cos(la2) * np.sin((lo2 - lo) / 2) ** 2))


def _gio(p):
    p = int(p) % 1440 if p is not None and int(p) < 1440 else 1440
    return "24:00" if p >= 1440 else f"{p // 60:02d}:{p % 60:02d}"


def _phut_chuoi(s):
    try:
        h, m = str(s).strip().split(":")
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def trang_thai_mo(mo, dong, phut, thu, nghi_so=(), nghi_trua=None):
    """trang thai mo cua LUC NAY (phut trong ngay, thu 0 = Thu Hai). mo / dong = phut trong ngay (None / < 0 = chua ro).
    -> dict(ma: mo | sap_dong | chua_mo | da_dong | nghi | nghi_trua | chua_ro, gio: moc gio lien quan "HH:MM" | None,
    chu: cau tieng Viet). Giao dien tu ghep nhan theo ma + gio (dich duoc sang tieng Anh)."""
    if thu in (nghi_so or ()):
        return dict(ma="nghi", gio=None, chu="Hôm nay nghỉ")
    if mo is None or dong is None or mo < 0 or dong < 0:
        return dict(ma="chua_ro", gio=None, chu="Chưa rõ giờ mở cửa")
    if mo <= 0 and dong >= 1439:
        return dict(ma="mo", gio=None, chu="Mở cả ngày")
    qua_dem = dong <= mo                               # vd cho dem 17:00 - 01:00
    dang_mo = (phut >= mo or phut < dong) if qua_dem else (mo <= phut < dong)
    if dang_mo and nghi_trua and len(nghi_trua) == 2 and nghi_trua[0] <= phut < nghi_trua[1]:
        return dict(ma="nghi_trua", gio=_gio(nghi_trua[1]), chu=f"Nghỉ trưa · mở lại {_gio(nghi_trua[1])}")
    if dang_mo:
        con = (dong - phut) % 1440 if qua_dem else dong - phut
        if con <= 60:
            return dict(ma="sap_dong", gio=_gio(dong), chu=f"Sắp đóng cửa · {_gio(dong)}")
        return dict(ma="mo", gio=_gio(dong), chu=f"Đang mở · đóng lúc {_gio(dong)}")
    if phut < mo:
        return dict(ma="chua_mo", gio=_gio(mo), chu=f"Chưa mở · mở lúc {_gio(mo)}")
    mai_nghi = (thu + 1) % 7 in (nghi_so or ())
    return dict(ma="da_dong", gio=None if mai_nghi else _gio(mo),
                chu="Đã đóng cửa" + ("" if mai_nghi else f" · mai mở {_gio(mo)}"))


def _chi_duong(lat, lon, km):
    """link chi duong Google Maps: CHI diem den (diem di = vi tri hien tai Google Maps tu lay tren may nguoi dung)."""
    che_do = "walking" if km <= 1.5 else "driving"
    return f"https://www.google.com/maps/dir/?api=1&destination={lat:.6f},{lon:.6f}&travelmode={che_do}"


def _di_bo(km):
    return int(round(km / TOC_DO_DI_BO * 60 * 1.25)) if km <= 2.0 else None   # x1,25: duong that dai hon chim bay


def _mang_dd(b):
    """mang toa do (lat, lon) cua danh muc dia diem - luu dem tren bo lap lich (moi ban sao trong kho co dem rieng)."""
    m = getattr(b, "_mang_toa_do_dd", None)
    if m is None or m[0] != len(b.dd):
        lat = np.array([float(r.get("lat") if r.get("lat") is not None else np.nan) for r in b.dd], float)
        lon = np.array([float(r.get("lon") if r.get("lon") is not None else np.nan) for r in b.dd], float)
        m = (len(b.dd), lat, lon)
        b._mang_toa_do_dd = m
    return m[1], m[2]


def _trang_thai_dd(b, k, phut, thu):
    r = b.dd[k]
    sk = (getattr(b, "su_kien", None) or {}).get(k)
    if sk:                                           # su kien chi co vao mot so thu (vd cau Rong phun lua T7, CN)
        if thu in sk["thu"]:
            t = trang_thai_mo(sk["mo"], sk["dong"], phut, thu)
            if sk.get("ghi_chu"):
                t.update(ghi_chu=sk["ghi_chu"], chu=t["chu"] + f" · {sk['ghi_chu']}")
            return t
        if sk.get("chi_ngay"):
            return dict(ma="nghi", gio=None, ly_do="khong_su_kien", chu="Hôm nay không có sự kiện")
    return trang_thai_mo(r.get("mo_phut"), r.get("dong_phut"), phut, thu, r.get("nghi_so") or (), r.get("nghi_trua"))


def kiem_toa_do(lat, lon):
    try:
        lat, lon = float(lat), float(lon)
    except (TypeError, ValueError):
        raise ValueError("Tọa độ không hợp lệ")
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Tọa độ không hợp lệ")
    return lat, lon


def gan_toi(dv, lat, lon, loai="tat_ca", bk=2.0, luc=None):
    """xem docstring module. luc: datetime (mac dinh: bay gio, gio Viet Nam)."""
    from dich_vu import BIEU_TUONG, HANG_CHO_O
    lat, lon = kiem_toa_do(lat, lon)
    loai = loai if loai in LOAI else "tat_ca"
    try:
        bk = min(BK_MAX, max(BK_MIN, float(bk)))
    except (TypeError, ValueError):
        bk = 2.0
    luc = luc or dt.datetime.now(GIO_VN)
    phut, thu = luc.hour * 60 + luc.minute, luc.weekday()
    n_max = TOI_DA["tat_ca" if loai == "tat_ca" else "mot_loai"]
    b = dv.b
    out = dict(lat=round(lat, 3), lon=round(lon, 3), bk=bk, loai=loai, luc=f"{luc.hour:02d}:{luc.minute:02d}", thu=thu,
               tham_quan=[], an_uong=[], cho_o=[], thiet_yeu=[], vung_gan=None)
    try:
        from tim_dia_chi import vung_gan_nhat
        v_ = vung_gan_nhat(b.cp, lat, lon)
        if v_:
            out["vung_gan"] = dict(ma=v_[0], ten=dv.vung.get(v_[0], v_[0]), km=round(float(v_[1]), 1))
    except Exception:                                                   # noqa: BLE001 - chi la thong tin phu
        pass
    if loai in ("tat_ca", "tham_quan"):
        la_, lo_ = _mang_dd(b)
        km = km_mang(lat, lon, la_, lo_)
        ung = [int(k) for k in np.argsort(np.nan_to_num(km, nan=1e9)) if km[k] <= bk]
        loai_bo = getattr(b, "loai_bo", {}) or {}
        for k in ung:
            r = b.dd[k]
            if k in loai_bo or r.get("an"):
                continue
            the = dv.the_dia_diem(k, [])
            the.update(km=round(float(km[k]), 2), di_bo_phut=_di_bo(float(km[k])), trang_thai=_trang_thai_dd(b, k, phut, thu),
                       gio_mo=f"{r.get('mo', '')}–{r.get('dong', '')}" if r.get("mo") else "",
                       chi_duong=_chi_duong(float(r["lat"]), float(r["lon"]), float(km[k])),
                       bieu_tuong=BIEU_TUONG.get(r.get("nhom"), "📍"))
            out["tham_quan"].append(the)
            if len(out["tham_quan"]) >= n_max:
                break
    if loai in ("tat_ca", "an_uong"):
        ds = []
        for bang, noi_bat in ((getattr(b, "qa", None), True), (getattr(b, "qa_osm", None), False)):
            if bang is None or not len(bang):
                continue
            km = km_mang(lat, lon, bang["lat"].astype(float), bang["lon"].astype(float))
            for j in np.nonzero(km <= bk)[0]:
                z = bang.iloc[int(j)]
                mo_, dong_ = _phut_chuoi(z.get("mo")), _phut_chuoi(z.get("dong"))
                gia = ""
                if noi_bat and str(z.get("gia_min", "")) not in ("", "nan"):
                    try:
                        gia = f"{int(float(z['gia_min'])):,}–{int(float(z['gia_max'])):,} đ".replace(",", ".")
                    except (TypeError, ValueError):
                        gia = ""
                ds.append(dict(ten=str(z["ten"]), mon=str(z.get("mon") or ""), dia_chi=str(z.get("dia_chi") or ""),
                               km=round(float(km[j]), 2), di_bo_phut=_di_bo(float(km[j])),
                               lat=round(float(z["lat"]), 6), lon=round(float(z["lon"]), 6), gia=gia,
                               noi_bat=noi_bat, ghi_nhan=str(z.get("ghi_nhan") or "") if noi_bat else "",
                               nguon="Michelin / báo chí (rà soát tay)" if noi_bat else "OpenStreetMap",
                               trang_thai=trang_thai_mo(mo_, dong_, phut, thu),
                               chi_duong=_chi_duong(float(z["lat"]), float(z["lon"]), float(km[j]))))
        # quan ra soat tay (Michelin / bao chi) len truoc neu gan nhu nhau (lech < 300 m), con lai theo khoang cach
        ds.sort(key=lambda x: x["km"] - (0.3 if x["noi_bat"] else 0.0))
        out["an_uong"] = ds[:n_max]
    if loai in ("tat_ca", "thiet_yeu"):
        out["thiet_yeu"] = tien_ich_gan(lat, lon, bk, phut, thu, TIEN_ICH_MOI_KIEU["tat_ca" if loai == "tat_ca" else "mot_loai"])
    if loai in ("tat_ca", "cho_o"):
        d = dv._bang_cho_o()
        if len(d):
            km = km_mang(lat, lon, d.lat.to_numpy(float), d.lon.to_numpy(float))
            idx = [int(j) for j in np.argsort(km) if km[j] <= bk][:n_max]
            for j in idx:
                z = d.iloc[j]
                web = str(z.get("website") or "").strip()
                dc = str(z.get("dia_chi") or "").strip()
                out["cho_o"].append(dict(
                    ten=str(z["ten"]), loai=dv._loai_cho_o(z["ten"], z.get("loai")), hang=HANG_CHO_O.get(z.get("hang"), ""),
                    km=round(float(km[j]), 2), di_bo_phut=_di_bo(float(km[j])), dia_chi=dc,
                    lat=round(float(z["lat"]), 6), lon=round(float(z["lon"]), 6),
                    website=web if web.startswith(("http://", "https://")) and " " not in web else "",
                    chi_duong=_chi_duong(float(z["lat"]), float(z["lon"]), float(km[j])),
                    ban_do="https://www.google.com/maps/search/?api=1&query=" + quote(", ".join(t for t in (str(z["ten"]), dc) if t))))
    return out


def tien_ich_gan(lat, lon, bk, phut, thu, moi_kieu=3):
    """tien ich thiet yeu (OSM) trong bk km: moi kieu lay moi_kieu noi gan nhat; xep theo kieu roi khoang cach."""
    d = bang_tien_ich()
    if not len(d):
        return []
    km = km_mang(lat, lon, d["lat"].to_numpy(float), d["lon"].to_numpy(float))
    out, dem = [], {}
    for j in np.argsort(km):
        if km[j] > bk:
            break
        z = d.iloc[int(j)]
        k = str(z["kieu"])
        if dem.get(k, 0) >= moi_kieu:
            continue
        dem[k] = dem.get(k, 0) + 1
        mo_, dong_ = _phut_chuoi(z["mo"]), _phut_chuoi(z["dong"])
        out.append(dict(ten=str(z["ten"]) or KIEU_TIEN_ICH.get(k, k), kieu=k, kieu_ten=KIEU_TIEN_ICH.get(k, k),
                        dia_chi=str(z["dia_chi"]), km=round(float(km[j]), 2), di_bo_phut=_di_bo(float(km[j])),
                        lat=round(float(z["lat"]), 6), lon=round(float(z["lon"]), 6),
                        trang_thai=trang_thai_mo(mo_, dong_, phut, thu), nguon="OpenStreetMap",
                        chi_duong=_chi_duong(float(z["lat"]), float(z["lon"]), float(km[j]))))
    thu_tu = list(KIEU_TIEN_ICH)
    return sorted(out, key=lambda x: (thu_tu.index(x["kieu"]) if x["kieu"] in thu_tu else 99, x["km"]))


BV_KM = 5.0                                         # benh vien / nha thuoc quanh cum diem cua 1 ngay


def thiet_yeu_quanh(lat, lon, bk=BV_KM):
    """(03/12/2026) benh vien (uu tien ten co 'Bệnh viện' / 'Hospital' - OSM gop hospital / clinic / doctors chung kieu
    y_te) + nha thuoc gan nhat trong bk km quanh (lat, lon) -> [dict(kieu, kieu_ten, ten, dia_chi, km, lat, lon,
    chi_duong)] (0-2 noi). Dung cho tung ngay cua lich trinh."""
    d = bang_tien_ich()
    if not len(d):
        return []
    km = km_mang(lat, lon, d["lat"].to_numpy(float), d["lon"].to_numpy(float))
    out = []
    for kieu, uu in (("y_te", ("bệnh viện", "hospital", "trung tâm y tế")), ("nha_thuoc", ())):
        idx = [int(j) for j in np.argsort(km) if km[j] <= bk and d["kieu"].iat[int(j)] == kieu]
        if not idx:
            continue
        tot = [j for j in idx if any(t in str(d["ten"].iat[j]).lower() for t in uu)] if uu else []
        j = (tot or idx)[0]
        z = d.iloc[j]
        out.append(dict(kieu=kieu, kieu_ten="Bệnh viện" if tot else KIEU_TIEN_ICH.get(kieu, kieu),
                        ten=str(z["ten"]) or KIEU_TIEN_ICH.get(kieu, kieu), dia_chi=str(z["dia_chi"]),
                        km=round(float(km[j]), 1), lat=round(float(z["lat"]), 6), lon=round(float(z["lon"]), 6),
                        chi_duong=_chi_duong(float(z["lat"]), float(z["lon"]), float(km[j]))))
    return out


# ================================================================================ diem dung doc duong
def la_duong_bo(chang):
    """chang di chuyen bang duong bo (khong may bay / tau) -> moi goi y diem ghe tren duong."""
    pt = str((chang or {}).get("phuong_tien") or "").lower()
    return bool(chang) and "máy bay" not in pt and "tàu" not in pt and "thuyền" not in pt


def diem_dung_doc_duong(dv, a, c, bo_qua=(), n=4):
    """xem docstring module -> None (khong goi y) hoac dict(tu, den, km_thang, ds=[...], ghi_chu)."""
    from dich_vu import BIEU_TUONG
    b = dv.b
    if not a or not c or a == c or a not in b.cp.index or c not in b.cp.index:
        return None
    la1, lo1 = float(b.cp.loc[a, "khach_san_lat"]), float(b.cp.loc[a, "khach_san_lon"])
    la2, lo2 = float(b.cp.loc[c, "khach_san_lat"]), float(b.cp.loc[c, "khach_san_lon"])
    kx, ky = 111.32 * math.cos(math.radians((la1 + la2) / 2)), 110.57       # chieu phang cuc bo (sai so < 1 % / 500 km)
    bx, by = (lo2 - lo1) * kx, (la2 - la1) * ky
    dai = math.hypot(bx, by)
    if dai < 2 * CACH_DAU_KM + 10:                    # chang ngan (< 40 km) -> khong can ghe giua duong
        return None
    la_, lo_ = _mang_dd(b)
    px, py = (lo_ - lo1) * kx, (la_ - la1) * ky
    t = (px * bx + py * by) / (dai * dai)
    lech = np.abs(px * by - py * bx) / dai
    da, dc = np.hypot(px, py), np.hypot(px - bx, py - by)
    ok = (t >= 0.1) & (t <= 0.9) & (lech <= LECH_KM) & (da >= CACH_DAU_KM) & (dc >= CACH_DAU_KM)
    loai_bo = getattr(b, "loai_bo", {}) or {}
    chi_qua = getattr(b, "chi_di_qua", set()) or set()
    bo_qua = set(bo_qua or ())
    so_tour = getattr(b, "so_tour", None)
    ung = [int(k) for k in np.nonzero(ok)[0]
           if int(k) not in loai_bo and int(k) not in chi_qua and int(k) not in bo_qua and not b.dd[int(k)].get("an")]
    if not ung:
        return None
    ung.sort(key=lambda k: (-(float(so_tour[k]) if so_tour is not None and k < len(so_tour) else 0.0), float(lech[k])))
    chon = sorted(ung[:n], key=lambda k: float(t[k]))                 # theo thu tu gap tren duong
    ds = []
    for k in chon:
        r = b.dd[k]
        ds.append(dict(ma=k, ten=r["ten"], nhom=r.get("nhom"), bieu_tuong=BIEU_TUONG.get(r.get("nhom"), "📍"),
                       ten_vung=dv.vung.get(r.get("vung"), r.get("vung")), lech_km=round(float(lech[k]), 1),
                       cach_km=int(round(float(t[k]) * dai)), phut=int(float(r.get("phut") or 0)),
                       gio_mo=f"{r.get('mo', '')}–{r.get('dong', '')}" if r.get("mo") else "",
                       lat=round(float(r["lat"]), 6), lon=round(float(r["lon"]), 6),
                       ban_do=f"https://www.google.com/maps/search/?api=1&query={float(r['lat']):.6f},{float(r['lon']):.6f}"))
    return dict(tu=dv.vung.get(a, a), den=dv.vung.get(c, c), km_thang=int(round(dai)), ds=ds,
                ghi_chu="Ước theo đường thẳng giữa hai vùng (chưa theo đường bộ thật) – dành cho khi đi xe riêng / tự "
                        "lái; xem bản đồ trước khi ghé.")


# ================================================================================ phuong an ngay mua (23/11/2026)
def phuong_an_mua(dv, muc, vung, thu, bo_qua=(), n=3, ban_kinh_km=10.0):
    """KE HOACH B KHI MUA cho 1 ngay: ngay co diem NGOAI TROI (lap_lich_vn.NHOM_NGOAI_TROI) -> <= n diem TRONG NHA
    (NHOM_TRONG_NHA: bao tang, cho / mua sam) cung vung, mo cua thu do, chua co trong lich, gan trong tam cac diem cua
    ngay (<= ban_kinh_km; xep: noi tieng truoc, gan hon). -> None neu ngay khong co diem ngoai troi / khong co diem thay."""
    from dich_vu import BIEU_TUONG
    from lap_lich_vn import NHOM_NGOAI_TROI, NHOM_TRONG_NHA
    b = dv.b
    dd = [x for x in muc or [] if x.get("loai_nut") == "dia_danh" and x.get("lat") is not None]
    ngoai = [x for x in dd if x.get("nhom") in NHOM_NGOAI_TROI]
    if not ngoai or vung not in b.cp.index:
        return None
    la0 = sum(float(x["lat"]) for x in dd) / len(dd)
    lo0 = sum(float(x["lon"]) for x in dd) / len(dd)
    bo_qua = set(bo_qua or ())
    ung = [k for k in b.dia_diem_vung(vung) if b.dd[k]["nhom"] in NHOM_TRONG_NHA and k not in bo_qua
           and thu not in (b.dd[k].get("nghi_so") or ())]
    if not ung:
        return None
    km = km_mang(la0, lo0, [b.dd[k]["lat"] for k in ung], [b.dd[k]["lon"] for k in ung])
    so_tour = getattr(b, "so_tour", None)
    ch = [(k, float(km[i])) for i, k in enumerate(ung) if km[i] <= ban_kinh_km]
    ch.sort(key=lambda z: (-(float(so_tour[z[0]]) if so_tour is not None else 0.0), z[1]))
    if not ch:
        return None
    ds = []
    for k, kk in ch[:n]:
        r = b.dd[k]
        ds.append(dict(ma=int(k), ten=r["ten"], nhom=r["nhom"], bieu_tuong=BIEU_TUONG.get(r["nhom"], "📍"), km=round(kk, 1),
                       gio_mo=f"{r.get('mo', '')}–{r.get('dong', '')}" if r.get("mo") else "",
                       gia=float(b.gia_1(k, "viet") or 0)))
    return dict(ngoai_troi=[x["ten"] for x in ngoai], ds=ds)


# ================================================================================ ⚡ di ngay vai gio (24/11/2026)
BUA_AN = (("trưa", 11 * 60 + 30, 13 * 60 + 30), ("tối", 18 * 60, 20 * 60))
GIO_KET_THUC_TOI_DA = 22 * 60 + 30


def _phut_di(km, che_do):
    if che_do == "di_bo" or km <= 0.8:
        return km * 1.25 / TOC_DO_DI_BO * 60, "đi bộ"
    return 5 + km / 22.0 * 60, "xe"                   # cung toc do noi thanh cua bo lap lich (+ 5 phut goi xe)


def ke_hoach_ngay(dv, lat, lon, gio=3.0, che_do="di_bo", luc=None):
    """KE HOACH VAI GIO TOI TU CHO DANG DUNG (Google Maps "plan your day", Visit A City): chon THAM LAM diem dang / sap mo
    cua gan nhat - noi tieng nhat (diem = muc noi tieng - phat thoi gian di / cho), tham quan theo thoi luong thuong le cua
    diem (toi da 2 gio), phai xong truoc gio dong cua va truoc khi het quy thoi gian; roi vao gio an trua / toi -> chen quan
    an gan (uu tien quan ra soat tay). Khong luu vi tri. -> dict(muc=[...], bat_dau, ket_thuc, tong_km, che_do)."""
    from dich_vu import BIEU_TUONG
    lat, lon = kiem_toa_do(lat, lon)
    gio = min(8.0, max(1.0, float(gio or 3)))
    che_do = che_do if che_do in ("di_bo", "xe") else "di_bo"
    luc = luc or dt.datetime.now(GIO_VN)
    t, thu = luc.hour * 60 + luc.minute, luc.weekday()
    het = min(t + gio * 60, GIO_KET_THUC_TOI_DA)
    b = dv.b
    la_, lo_ = _mang_dd(b)
    km0 = km_mang(lat, lon, la_, lo_)
    bk = 2.5 if che_do == "di_bo" else 10.0
    loai_bo = getattr(b, "loai_bo", {}) or {}
    chi_qua = getattr(b, "chi_di_qua", set()) or set()
    sk_ = getattr(b, "su_kien", None) or {}
    ung = [int(k) for k in np.nonzero(np.nan_to_num(km0, nan=1e9) <= bk)[0]
           if int(k) not in loai_bo and int(k) not in chi_qua and not b.dd[int(k)].get("an")
           and thu not in (b.dd[int(k)].get("nghi_so") or ())
           and not (int(k) in sk_ and sk_[int(k)].get("chi_ngay") and thu not in sk_[int(k)]["thu"])]
    st = getattr(b, "so_tour", None)
    pop = {k: math.log1p(float(st[k])) if st is not None else 0.0 for k in ung}
    p_max = max(pop.values(), default=0.0) or 1.0
    vt, muc, km_tong, da_an = (lat, lon), [], 0.0, set()
    an_ = [(bang, nb) for bang, nb in ((getattr(b, "qa", None), True), (getattr(b, "qa_osm", None), False))
           if bang is not None and len(bang)]

    def them_an(ten_bua):
        nonlocal t, vt, km_tong
        tot = None
        for bang, nb in an_:
            km = km_mang(vt[0], vt[1], bang["lat"].astype(float), bang["lon"].astype(float))
            for j in np.nonzero(km <= 1.5)[0]:
                z = bang.iloc[int(j)]
                pd_, _ = _phut_di(float(km[j]), che_do)
                tt = trang_thai_mo(_phut_chuoi(z.get("mo")), _phut_chuoi(z.get("dong")), int(t + pd_), thu)
                if tt["ma"] not in ("mo", "sap_dong", "chua_ro"):
                    continue
                khoa = (float(km[j]) - (0.4 if nb else 0.0) + (0.3 if tt["ma"] == "chua_ro" else 0.0))
                if tot is None or khoa < tot[0]:
                    tot = (khoa, z, float(km[j]), nb, tt)
        if tot is None:
            return False
        _, z, kk, nb, tt = tot
        pd_, cach = _phut_di(kk, che_do)
        den = t + pd_
        roi = den + 45
        if roi > het:
            return False
        muc.append(dict(loai="an", ten=str(z["ten"]), mon=str(z.get("mon") or ""), bua=ten_bua, km=round(kk, 2),
                        phut_di=int(round(pd_)), cach_di=cach, gio_den=_gio(den), gio_roi=_gio(roi), noi_bat=nb,
                        chua_ro_gio=tt["ma"] == "chua_ro", lat=round(float(z["lat"]), 6), lon=round(float(z["lon"]), 6),
                        chi_duong=_chi_duong(float(z["lat"]), float(z["lon"]), kk)))
        t, vt, km_tong = roi, (float(z["lat"]), float(z["lon"])), km_tong + kk
        return True

    chon = set()
    while t < het - 20:
        for ten_bua, a, z_ in BUA_AN:                              # toi (hoac sap toi 15 phut) gio an -> xep quan an truoc
            if ten_bua not in da_an and a - 15 <= t < z_:
                da_an.add(ten_bua)
                if them_an(ten_bua):
                    break
        if t >= het - 20:
            break
        # bua an CON CHO phia truoc (trong quy thoi gian): khong nhan diem tham quan lan qua 30 phut vao gio an
        cho_an = [(a, z_) for ten_bua, a, z_ in BUA_AN if ten_bua not in da_an and t < a < het - 20]
        tot = None
        con = [k for k in ung if k not in chon]
        km = km_mang(vt[0], vt[1], [b.dd[k]["lat"] for k in con], [b.dd[k]["lon"] for k in con])
        for i, k in enumerate(con):
            r = b.dd[k]
            pd_, cach = _phut_di(float(km[i]), che_do)
            den = t + pd_
            mo, dong = r.get("mo_phut"), r.get("dong_phut")
            if mo is None or dong is None or mo < 0:
                continue
            bd = max(den, mo)
            if bd - den > 30:                                      # chua mo, phai cho qua 30 phut
                continue
            o_lai = min(float(r.get("phut") or 60), 120.0)
            if bd + o_lai > min(dong if dong > mo else 1440, het):
                continue
            if any(bd < z_ and bd + o_lai > a + 30 for a, z_ in cho_an):
                continue
            diem = pop[k] / p_max - 0.35 * pd_ / 30 - 0.3 * (bd - den) / 60
            if tot is None or diem > tot[0]:
                tot = (diem, k, float(km[i]), pd_, cach, bd, o_lai)
        if tot is None:
            if cho_an:                                             # khong diem nao vua truoc bua an -> cho toi gio an
                t = max(t, cho_an[0][0] - 15)
                continue
            break
        _, k, kk, pd_, cach, bd, o_lai = tot
        r = b.dd[k]
        chon.add(k)
        muc.append(dict(loai="dia_danh", ma=int(k), ten=r["ten"], nhom=r.get("nhom"), bieu_tuong=BIEU_TUONG.get(r.get("nhom"), "📍"),
                        km=round(kk, 2), phut_di=int(round(pd_)), cach_di=cach, gio_den=_gio(bd), gio_roi=_gio(bd + o_lai),
                        cho_phut=int(round(bd - t - pd_)) if bd > t + pd_ else 0, gia=float(b.gia_1(k, "viet") or 0),
                        lat=round(float(r["lat"]), 6), lon=round(float(r["lon"]), 6),
                        chi_duong=_chi_duong(float(r["lat"]), float(r["lon"]), kk)))
        t, vt, km_tong = bd + o_lai, (float(r["lat"]), float(r["lon"])), km_tong + kk
    return dict(bat_dau=_gio(luc.hour * 60 + luc.minute), ket_thuc=_gio(t), gio=gio, che_do=che_do, tong_km=round(km_tong, 1),
                muc=muc, ghi_chu="Giờ mở cửa và thời gian tham quan theo dữ liệu của app; thời gian đi là ước lượng.")


# ================================================================================ 🧭 di tiep dau? (01/12/2026)
DANG_O_M = 250                                      # cach mot diem <= 250 m -> coi nhu dang o diem do
DI_TIEP_BK = {"di_bo": 2.5, "xe": 10.0}
DI_TIEP_TOI_DA_UNG = 80                             # chi cham toi da 80 diem gan nhat (nhanh, du rong cho 2,5-10 km)
DI_TIEP_TOI_DA_DA_DI = 30


def di_tiep(dv, lat, lon, da_di=(), che_do="di_bo", luc=None, n=5):
    """🧭 DI TIEP DAU? - goi y DIEM KE TIEP tu cho dang dung, dung DUNG bai toan cua mo-dun 1 (mo hinh goi y diem tiep
    theo, ban app 01/12/2026 thien ve du khach tu tuc - app goi voi nguon_that = 1).
      - LICH SU: da_di = cac diem nguoi dung danh dau "da den" hom nay (chi so app, luu tren TRINH DUYET, theo thu tu
        di) + diem dang dung (cach <= DANG_O_M m, cuoi danh sach = diem vua roi).
      - UNG VIEN: diem trong ban kinh (di bo 2,5 km / xe 10 km), chua di, khong bi loai / an, hom nay mo cua, toi noi
        cho mo cua <= 30 phut va con du thoi gian tham quan thuong le (toi da 2 gio) truoc gio dong cua.
      - XEP: co lich su + co mo hinh -> diem mo hinh (dang dung tai mot diem: chi diem mo hinh, vi mo hinh da tinh
        khoang cach tu diem cuoi; khong o diem nao: hang phan vi mo hinh - phat thoi gian di); khong co lich su ->
        noi tieng + gan (nhu "Di ngay vai gio") va noi ro.
      - LY DO: so hanh trinh trong du lieu hoc di thang tu diem cuoi toi ung vien (>= 2) / co ca hai diem (>= 2).
    Vi tri KHONG luu; ket qua khong chua toa do nguoi dung."""
    from dich_vu import BIEU_TUONG
    lat, lon = kiem_toa_do(lat, lon)
    che_do = che_do if che_do in DI_TIEP_BK else "di_bo"
    luc = luc or dt.datetime.now(GIO_VN)
    t, thu = luc.hour * 60 + luc.minute, luc.weekday()
    b = dv.b
    nd = len(b.dd)
    loai_bo = getattr(b, "loai_bo", {}) or {}
    chi_qua = getattr(b, "chi_di_qua", set()) or set()
    sk_ = getattr(b, "su_kien", None) or {}
    la_, lo_ = _mang_dd(b)
    km0 = np.nan_to_num(km_mang(lat, lon, la_, lo_), nan=1e9)
    # ---- lich su: da di (theo thu tu) + diem dang dung (cuoi)
    da = []
    for k in list(da_di or [])[:DI_TIEP_TOI_DA_DA_DI]:
        try:
            k = int(k)
        except (TypeError, ValueError):
            continue
        if 0 <= k < nd and k not in da:
            da.append(k)
    dang_o = None
    for k in np.argsort(km0)[:5]:
        k = int(k)
        if km0[k] * 1000 > DANG_O_M:
            break
        if k not in loai_bo and not b.dd[k].get("an"):
            dang_o = k
            break
    tien = [k for k in da if k != dang_o] + ([dang_o] if dang_o is not None else [])
    # ---- ung vien
    bk = DI_TIEP_BK[che_do]
    ung, info = [], {}
    for k in np.argsort(km0):
        k = int(k)
        if km0[k] > bk or len(ung) >= DI_TIEP_TOI_DA_UNG:
            break
        r = b.dd[k]
        if (k in tien or k in loai_bo or k in chi_qua or r.get("an") or thu in (r.get("nghi_so") or ())
                or (k in sk_ and sk_[k].get("chi_ngay") and thu not in sk_[k]["thu"])):
            continue
        mo, dong = r.get("mo_phut"), r.get("dong_phut")
        if mo is None or dong is None or mo < 0:
            continue
        pd_, cach = _phut_di(float(km0[k]), che_do)
        den = t + pd_
        bd = max(den, mo)
        o_lai = min(float(r.get("phut") or 60), 120.0)
        if bd - den > 30 or bd + o_lai > min(dong if dong > mo else 1440, GIO_KET_THUC_TOI_DA):
            continue
        ung.append(k)
        info[k] = (float(km0[k]), pd_, cach, bd, o_lai)
    # ---- xep
    hv = getattr(b, "hv", None)
    diem_mh = {}
    if hv is not None and tien and ung:
        try:
            diem_mh = hv.diem(ung, tien, t / 60, (luc.month - 1) // 3)
        except Exception as e:                                          # noqa: BLE001 - mo hinh loi -> xep du phong
            print(f"[di_tiep] mo hinh loi: {e}")
            diem_mh = {}
    nguon_xep = "mo_hinh" if diem_mh else "pho_bien"
    if nguon_xep == "mo_hinh":
        thu_tu = sorted(diem_mh, key=lambda k: diem_mh[k])
        pct = {k: (i + 1) / len(thu_tu) for i, k in enumerate(thu_tu)}
        if dang_o is not None:
            khoa = {k: (diem_mh.get(k, -1e9), -info[k][1]) for k in ung}
        else:
            khoa = {k: (pct.get(k, 0.0) - 0.25 * info[k][1] / 30, 0) for k in ung}
    else:
        st = getattr(b, "so_tour", None)
        pop = {k: math.log1p(float(st[k])) if st is not None else 0.0 for k in ung}
        p_max = max(pop.values(), default=0.0) or 1.0
        khoa = {k: (pop[k] / p_max - 0.35 * info[k][1] / 30 - 0.3 * (info[k][3] - t - info[k][1]) / 60, 0) for k in ung}
    chon = sorted(ung, key=lambda k: khoa[k], reverse=True)[:max(1, min(int(n or 5), 10))]
    # ---- ly do tu thong ke cua mo hinh (so hanh trinh trong du lieu hoc)
    tk, ma = getattr(hv, "tk", None), getattr(hv, "ma", None)
    T_, C_ = getattr(tk, "T", None), getattr(tk, "C", None)            # so chuyen thang / so hanh trinh co ca hai diem
    cuoi = tien[-1] if tien else None

    def ly_do(k):
        if nguon_xep != "mo_hinh":
            return "Nổi tiếng và gần bạn" if info[k][0] <= 1.5 else "Nổi tiếng quanh đây"
        if ma is not None and cuoi is not None and ma[cuoi] >= 0 and ma[k] >= 0:
            a, c = int(ma[cuoi]), int(ma[k])
            n_t = int(T_[a, c]) if T_ is not None else 0
            n_c = int(C_[a, c]) if C_ is not None else 0
            ten = b.dd[cuoi]["ten"]
            if n_t >= 2:
                return f"{n_t} hành trình đi thẳng từ {ten} tới đây"
            if n_c >= 2:
                return f"{n_c} hành trình có cả {ten} và nơi này"
        return "Hợp với những nơi bạn vừa đi, đang mở cửa"

    ds = []
    for h, k in enumerate(chon, 1):
        r = b.dd[k]
        kk, pd_, cach, bd, o_lai = info[k]
        ds.append(dict(hang=h, ma=int(k), ten=r["ten"], nhom=r.get("nhom"), bieu_tuong=BIEU_TUONG.get(r.get("nhom"), "📍"),
                       km=round(kk, 2), phut_di=max(1, int(round(pd_))), cach_di=cach,
                       cho_phut=int(round(bd - t - pd_)) if bd > t + pd_ else 0,
                       gio_den=_gio(bd), gio_roi=_gio(bd + o_lai), trang_thai=_trang_thai_dd(b, k, t, thu),
                       gia=float(b.gia_1(k, "viet") or 0), ly_do=ly_do(k),
                       lat=round(float(r["lat"]), 6), lon=round(float(r["lon"]), 6),
                       chi_duong=_chi_duong(float(r["lat"]), float(r["lon"]), kk)))
    return dict(luc=_gio(t), che_do=che_do, nguon_xep=nguon_xep, mo_hinh=getattr(hv, "phien_ban", None) or "",
                dang_o=dict(ma=int(dang_o), ten=b.dd[dang_o]["ten"], m=int(round(km0[dang_o] * 1000))) if dang_o is not None else None,
                da_di=[dict(ma=int(k), ten=b.dd[k]["ten"]) for k in da], so_ung_vien=len(ung), ds=ds,
                ghi_chu=("Xếp bằng mô hình gợi ý điểm tiếp theo (học từ hành trình thật của du khách), chỉ tính nơi đang "
                         "mở cửa và còn đủ giờ tham quan." if nguon_xep == "mo_hinh" else
                         "Chưa biết bạn vừa đi đâu nên xếp theo độ nổi tiếng + khoảng cách. Bấm “Đã đến” ở nơi bạn "
                         "vừa tham quan để gợi ý sát hơn."))

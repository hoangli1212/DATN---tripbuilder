# -*- coding: utf-8 -*-
"""
DU BAO THOI TIET THUC TE theo ngay cho lich trinh (cap nhat lien tuc, luu dem).

Nguon (20/11/2026, nguoi dung chon DOI HOAN TOAN tu Open-Meteo): WeatherAPI.com goi MIEN PHI - Forecast API (3 NGAY:
mua, kha nang mua, nhiet do, cam nhan, gio, ma thoi tiet; theo gio) va Marine API (1 ngay: do cao song co nghia). Can khoa
WEATHERAPI_KEY (bien moi truong; khong ghi vao ma / tep). Ban Open-Meteo cu (16 ngay, song 7 ngay):
_sao_luu_open_meteo_20261120/thoi_tiet.py. Ma thoi tiet WeatherAPI duoc doi sang ma WMO (bang _WA_WMO) de phan con lai cua
app (mo ta, tinh mua) KHONG doi; truong noi bo giu ten cu (temperature_2m...). Thieu khoa / loi mang -> khong co du bao,
bo lap lich dung khi hau trung binh nhieu nam (khi_hau_thang.csv: Open-Meteo / ERA5 2015-2024 da thu san, khong goi lai).
Luu dem: du_lieu_app/thoi_tiet_cache.json, lam moi sau CACHE_GIO gio (du bao cap nhat vai lan / ngay). Loi mang / ngay
ngoai tam du bao -> None (bo lap lich dung khi hau trung binh nhieu nam).

Quy uoc dung trong bo lap lich (ghi ro trong app):
  MUC MUA ngay = kha nang mua x min(1, luong mua / 20 mm)   (20 mm / ngay ~ mua to, nhu khi_hau_thang.csv)
  NANG NONG ngay: nhiet do cao nhat >= 35 C (dinh nghia nang nong cua TT Du bao KTTV quoc gia)
  BIEN DONG: gio >= 39 km/h (cap 6) hoac song >= 2 m (cap song 'bien dong' theo phan cap KTTV) -> tau ra dao co the tam
  dung (bien phong cap phep theo du bao; khong co nguong cong bo chinh thuc - vnexpress.net "Ca no lat o Cu Lao Cham").

TOA DO (sua 13/11/2026): truoc chi co Da Nang - Hoi An va Hue -> 30/32 vung KHONG BAO GIO co du bao (lap lich am tham dung
khi hau TB). Nay vung khac dung toa do khu khach san trong chi_phi_vn.csv / chi_phi_vung_them.csv (cung diem tinh chi phi
taxi); song: Marine API chi cho vung VEN BIEN (VUNG_BIEN) - vung trong dat lien chi xet gio.

HAN DU BAO (quy uoc 13/11/2026, khong chon tren du lieu danh gia): do chinh xac du bao giam theo so ngay toi ngay di -
  gio mua tung gio : chi dung khi ngay di cach hom nay <= HAN_GIO_MUA ngay (thoi diem mua rao nhiet doi kho doan som hon)
  muc mua ca ngay  : <= HAN_MUA ngay; xa hon -> bo lap lich dung khi hau trung binh thang (van hien du bao de tham khao)
  bien dong        : <= HAN_BIEN ngay (song: goi mien phi chi 1 ngay; gio: 3 ngay)
  (goi mien phi WeatherAPI chi du bao 3 ngay -> HAN_MUA 7 thuc te chi con 3 ngay; xa hon dung khi hau trung binh)
  Truoc ngay di, nut "Cap nhat du bao" (thay_doi) so du bao moi voi luc lap va de nghi lap lai.

NGUON DU PHONG (22/11/2026, TUY CHON - mac dinh TAT de giu lua chon 20/11/2026 "chi WeatherAPI"): dat bien moi truong
THOI_TIET_DU_PHONG=open_meteo -> khi thieu WEATHERAPI_KEY / WeatherAPI loi, lay du bao tu Open-Meteo (open-meteo.com,
github.com/open-meteo/open-meteo; KHONG can khoa, mien phi cho muc dich phi thuong mai, du lieu CC BY 4.0; 7 ngay + song).
Luu dem ghi ro nguon tung vung (nguon_vung) -> canh bao trong lich ghi dung nguon dang dung.
"""
import datetime as dt
import json
import os
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
F_CACHE = os.path.join(HERE, "du_lieu_app", "thoi_tiet_cache.json")
CACHE_GIO = 1.0                   # lam moi moi gio (du bao cap nhat vai gio / lan)
URL_WA = "https://api.weatherapi.com/v1"
SO_NGAY_DU_BAO = 3                # goi mien phi WeatherAPI: 3 ngay (goi tra phi: 7-14)
NGUON = "WeatherAPI.com"
NGUON_OM = "Open-Meteo"           # nguon du phong (THOI_TIET_DU_PHONG=open_meteo)
SO_NGAY_OM = 7
# vung ven bien -> lay do cao song (Marine API tra song cua bien gan nhat ca cho diem trong dat lien -> chi hoi vung co bien)
VUNG_BIEN = {"da_nang_hoi_an", "hue", "nha_trang", "phu_quoc", "ha_long", "quy_nhon", "phu_yen", "con_dao", "cat_ba",
             "ha_tien", "ly_son", "ninh_thuan", "phan_thiet", "vung_tau"}
MUA_GIO_MM = 1.0                  # GIO MUA: luong mua >= 1 mm / gio (giua mua nho va mua vua; WMO: mua vua tu 2,5 mm / gio)
MUA_GIO_P = 0.7                   # ... va kha nang mua >= 70% -> diem ngoai troi tranh gio do
HAN_GIO_MUA = 2
HAN_MUA = 7
HAN_BIEN = 3
DIEM = {"da_nang_hoi_an": (16.0615, 108.2440), "hue": (16.4670, 107.5960)}
DIEM_BIEN = {"da_nang_hoi_an": (15.95, 108.50), "hue": (16.60, 107.75)}     # ngoai khoi (Cu Lao Cham / Thuan An)
MUA_TO_MM = 20.0
GIO_THAM_QUAN = (7, 21)           # gio dung tinh muc mua ban ngay (lich tham quan 8:00-22:00)
NANG_NONG_C = 35.0
GIO_BIEN_DONG = 39.0
SONG_BIEN_DONG = 2.0
WMO = {0: "☀️ quang", 1: "🌤️ ít mây", 2: "⛅ có mây", 3: "☁️ nhiều mây", 45: "🌫️ sương mù", 48: "🌫️ sương mù",
       51: "🌦️ mưa phùn", 53: "🌦️ mưa phùn", 55: "🌦️ mưa phùn", 61: "🌧️ mưa nhỏ", 63: "🌧️ mưa vừa", 65: "🌧️ mưa to",
       80: "🌦️ mưa rào", 81: "🌧️ mưa rào", 82: "⛈️ mưa rào to", 95: "⛈️ dông", 96: "⛈️ dông", 99: "⛈️ dông",
       66: "🌧️ mưa băng", 67: "🌧️ mưa băng", 71: "🌨️ tuyết nhẹ", 73: "🌨️ tuyết", 75: "🌨️ tuyết dày"}
# ma dieu kien WeatherAPI (weatherapi.com/docs/weather_conditions.json) -> ma WMO tuong duong
_WA_WMO = {1000: 0, 1003: 2, 1006: 3, 1009: 3, 1030: 45, 1135: 45, 1147: 48, 1063: 80, 1150: 51, 1153: 53, 1168: 55,
           1171: 55, 1180: 61, 1183: 61, 1186: 63, 1189: 63, 1192: 65, 1195: 65, 1198: 66, 1201: 67, 1240: 80, 1243: 81,
           1246: 82, 1087: 95, 1273: 95, 1276: 96, 1279: 95, 1282: 96, 1066: 71, 1069: 66, 1072: 66, 1114: 73, 1117: 75,
           1204: 66, 1207: 67, 1210: 71, 1213: 71, 1216: 73, 1219: 73, 1222: 75, 1225: 75, 1237: 75, 1249: 66, 1252: 67,
           1255: 71, 1258: 75, 1261: 71, 1264: 75}
_khoa = threading.Lock()


_TOA_DO = None


def toa_do(vung):
    """(lat, lon) diem du bao cua vung: DIEM (2 vung cu) hoac khu khach san trong bang chi phi; None neu khong co."""
    global _TOA_DO
    if vung in DIEM:
        return DIEM[vung]
    if _TOA_DO is None:
        import csv
        _TOA_DO = {}
        for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv"):
            try:
                with open(os.path.join(HERE, f), encoding="utf-8-sig") as fh:
                    for r in csv.DictReader(fh):
                        _TOA_DO.setdefault(r["vung"], (float(r["khach_san_lat"]), float(r["khach_san_lon"])))
            except (OSError, ValueError, KeyError):
                pass
    return _TOA_DO.get(vung)


def _goi_wa(duong, **ts):
    """1 lan goi WeatherAPI -> JSON. Khoa doc tu bien moi truong (khong bao gio in / ghi)."""
    import requests
    khoa = os.environ.get("WEATHERAPI_KEY", "").strip()
    if not khoa:
        raise RuntimeError("thiếu WEATHERAPI_KEY")
    r = requests.get(f"{URL_WA}/{duong}.json", params=dict(key=khoa, **ts), timeout=20)
    r.raise_for_status()
    return r.json()


def _ma(dk):
    """dieu kien WeatherAPI {code, text} -> ma WMO (None neu la)."""
    return _WA_WMO.get((dk or {}).get("code"))


def _gio_wa(h):
    """1 gio WeatherAPI -> (gio, kha nang mua 0-1, mm, nhiet, cam nhan) - cung dang voi ban Open-Meteo."""
    p = max(h.get("chance_of_rain") or 0, h.get("chance_of_snow") or 0) / 100
    return (int(h["time"][11:13]), p, h.get("precip_mm") or 0.0, h.get("temp_c"), h.get("feelslike_c"))


def _hien_tai_wa(c):
    """khoi 'current' WeatherAPI -> truong noi bo (giu ten cu de dich_vu / app khong doi)."""
    return dict(time=str(c.get("last_updated", "")).replace(" ", "T"), temperature_2m=c.get("temp_c"),
                apparent_temperature=c.get("feelslike_c"), precipitation=c.get("precip_mm"),
                weather_code=_ma(c.get("condition")), wind_speed_10m=c.get("wind_kph"), is_day=c.get("is_day", 1),
                do_am=c.get("humidity"), mo_ta_goc=(c.get("condition") or {}).get("text"))


def _tai(vung):
    la, lo = toa_do(vung)
    j = _goi_wa("forecast", q=f"{la},{lo}", days=SO_NGAY_DU_BAO, aqi="no", alerts="no")
    song = {}
    if vung in VUNG_BIEN:
        lb = DIEM_BIEN.get(vung) or toa_do(vung)
        for _ in range(2):                               # loi mang thoang qua -> thu lai; song la phu
            try:
                m = _goi_wa("marine", q=f"{lb[0]},{lb[1]}", days=1)
                for fd in m.get("forecast", {}).get("forecastday", []):
                    cao = [h.get("sig_ht_mt") for h in fd.get("hour", []) if h.get("sig_ht_mt") is not None]
                    if cao:
                        song[fd["date"]] = max(float(x) for x in cao)
                break
            except Exception:                                             # noqa: BLE001
                import time
                time.sleep(1)
    out = {}
    for fd in j["forecast"]["forecastday"]:
        d, gio_ = fd["day"], fd.get("hour", [])
        cam = [h.get("feelslike_c") for h in gio_ if h.get("feelslike_c") is not None]
        out[fd["date"]] = dict(mua_mm=d.get("totalprecip_mm"),
                               p_mua=max(d.get("daily_chance_of_rain") or 0, d.get("daily_chance_of_snow") or 0) / 100,
                               tmax=d.get("maxtemp_c"), tmin=d.get("mintemp_c"),
                               cam_giac=max(cam) if cam else d.get("maxtemp_c"), gio=d.get("maxwind_kph"),
                               ma=_ma(d.get("condition")), song=song.get(fd["date"]),
                               theo_gio=[_gio_wa(h) for h in gio_])
    out["_hien_tai"] = _hien_tai_wa(j.get("current") or {})
    return out


def du_phong_bat():
    return os.environ.get("THOI_TIET_DU_PHONG", "").strip().lower() == "open_meteo"


def _tai_om(vung):
    """DU BAO Open-Meteo (du phong) -> cung dang voi _tai (WeatherAPI): {ngay: {...}, "_hien_tai": {...}}."""
    import requests
    la, lo = toa_do(vung)
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=20, params=dict(
        latitude=la, longitude=lo, timezone="Asia/Bangkok", forecast_days=SO_NGAY_OM,
        daily="precipitation_sum,precipitation_probability_max,temperature_2m_max,temperature_2m_min,"
              "apparent_temperature_max,wind_speed_10m_max,weather_code",
        hourly="precipitation,precipitation_probability,temperature_2m,apparent_temperature",
        current="temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,is_day"))
    r.raise_for_status()
    j = r.json()
    d, h = j["daily"], j.get("hourly", {})
    theo_gio = {}
    for i, t in enumerate(h.get("time", [])):
        theo_gio.setdefault(t[:10], []).append((int(t[11:13]), (h["precipitation_probability"][i] or 0) / 100,
                                                h["precipitation"][i] or 0.0, h["temperature_2m"][i],
                                                h["apparent_temperature"][i]))
    song = {}
    if vung in VUNG_BIEN:
        lb = DIEM_BIEN.get(vung) or toa_do(vung)
        try:
            m = requests.get("https://marine-api.open-meteo.com/v1/marine", timeout=20, params=dict(
                latitude=lb[0], longitude=lb[1], timezone="Asia/Bangkok", forecast_days=HAN_BIEN, daily="wave_height_max"))
            m.raise_for_status()
            song = dict(zip(m.json()["daily"]["time"], m.json()["daily"]["wave_height_max"]))
        except Exception:                                                 # noqa: BLE001 - song la phu
            song = {}
    out = {}
    for i, ngay in enumerate(d["time"]):
        out[ngay] = dict(mua_mm=d["precipitation_sum"][i], p_mua=(d["precipitation_probability_max"][i] or 0) / 100,
                         tmax=d["temperature_2m_max"][i], tmin=d["temperature_2m_min"][i],
                         cam_giac=d["apparent_temperature_max"][i], gio=d["wind_speed_10m_max"][i],
                         ma=d["weather_code"][i], song=song.get(ngay), theo_gio=theo_gio.get(ngay, []))
    out["_hien_tai"] = dict(j.get("current") or {})
    return out


def _tai_hien_tai_om(vung):
    """thoi tiet HIEN TAI Open-Meteo (du phong) + mua 3 gio toi (moi 15 phut)."""
    import requests
    la, lo = toa_do(vung)
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=15, params=dict(
        latitude=la, longitude=lo, timezone="Asia/Bangkok", forecast_days=1,
        current="temperature_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,is_day,relative_humidity_2m",
        minutely_15="precipitation,precipitation_probability", forecast_minutely_15=12))
    r.raise_for_status()
    j = r.json()
    x = dict(j["current"])
    x["do_am"] = x.pop("relative_humidity_2m", None)
    m = j.get("minutely_15") or {}
    x["sap_toi"] = [dict(gio=t[11:16], mm=mm or 0.0, p=(p or 0) / 100) for t, mm, p in
                    zip(m.get("time", []), m.get("precipitation", []), m.get("precipitation_probability", []))]
    x["nguon"] = NGUON_OM
    return x


def nguon_vung(vung):
    """nguon cua ban du bao dang luu cho vung (WeatherAPI.com / Open-Meteo)."""
    return (_nap_cache().get(vung) or {}).get("nguon") or NGUON


def _nap_cache():
    try:
        return json.load(open(F_CACHE, encoding="utf-8"))
    except Exception:                                                     # noqa: BLE001
        return {}


def du_bao_vung(vung):
    """{ngay ISO: {...}} cho vung (luu dem CACHE_GIO gio); {} neu khong tai duoc."""
    if toa_do(vung) is None:
        return {}
    with _khoa:
        c = _nap_cache()
        x = c.get(vung)
        if x and x.get("nguon") != NGUON and not (du_phong_bat() and x.get("nguon") == NGUON_OM):
            x = None                                           # ban Open-Meteo cu (truoc 20/11/2026) / du phong da tat
        if (x and "_hien_tai" in x["ngay"]                     # ban dem cu (truoc khi co du bao theo gio) -> tai lai
                and (dt.datetime.now() - dt.datetime.fromisoformat(x["luc"])).total_seconds() < CACHE_GIO * 3600):
            return x["ngay"]
        nguon = NGUON
        try:
            ngay = _tai(vung)
        except Exception:                                                 # noqa: BLE001 - mat mang / thieu khoa
            if not du_phong_bat():
                return x["ngay"] if x else {}
            try:
                ngay, nguon = _tai_om(vung), NGUON_OM                     # du phong Open-Meteo (tu bat)
            except Exception:                                             # noqa: BLE001
                return x["ngay"] if x else {}
        c[vung] = dict(luc=dt.datetime.now().isoformat(timespec="minutes"), ngay=ngay, nguon=nguon)
        os.makedirs(os.path.dirname(F_CACHE), exist_ok=True)
        json.dump(c, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        return ngay


def luc_cap_nhat(vung):
    return (_nap_cache().get(vung) or {}).get("luc")


HIEN_TAI_PHUT = 30                # WeatherAPI 'current' cap nhat ~15 phut; luu dem 30 phut de giu han muc 100.000 luot/thang
_ht = {}                          # vung -> (luc tai, du lieu) - trong bo nho, khong ghi tep


def _tai_hien_tai(vung):
    """thoi tiet hien tai + mua 3 gio toi (WeatherAPI khong co du bao 15 phut -> dung du bao THEO GIO)."""
    la, lo = toa_do(vung)
    j = _goi_wa("forecast", q=f"{la},{lo}", days=2, aqi="no", alerts="no")   # 2 ngay: 3 gio toi co the qua 0 h
    x = _hien_tai_wa(j.get("current") or {})
    bay_gio = str(j.get("location", {}).get("localtime", ""))[:13]          # "2026-11-20 13" (gio dia phuong)
    gio_ = [h for fd in j.get("forecast", {}).get("forecastday", []) for h in fd.get("hour", [])]
    x["sap_toi"] = [dict(gio=h["time"][11:16], mm=h.get("precip_mm") or 0.0, p=(h.get("chance_of_rain") or 0) / 100)
                    for h in gio_ if h["time"][:13] >= bay_gio][:3]
    return x


def hien_tai(vung):
    """thoi tiet HIEN TAI (WeatherAPI 'current', cap nhat ~15 phut) + mua 3 gio toi (theo gio). Luu dem HIEN_TAI_PHUT phut trong bo nho; loi mang -> ban 'current' trong luu dem du bao (co the cu toi 1 gio).
    -> dict(mo_ta, temperature_2m, ..., dang_mua, sap_mua (gio bat dau mua trong 3 gio toi hoac None), cu (phut))."""
    if toa_do(vung) is None:
        return None
    now = dt.datetime.now()
    c = _ht.get(vung)
    if not c or (now - c[0]).total_seconds() > HIEN_TAI_PHUT * 60:
        try:
            c = _ht[vung] = (now, _tai_hien_tai(vung))
        except Exception:                                                 # noqa: BLE001 - mat mang -> ban cu
            try:
                if not du_phong_bat():
                    raise RuntimeError("không bật dự phòng")
                c = _ht[vung] = (now, _tai_hien_tai_om(vung))             # du phong Open-Meteo (tu bat)
            except Exception:                                             # noqa: BLE001
                x = du_bao_vung(vung).get("_hien_tai")
                if not x and not c:
                    return None
                c = c or (now, dict(x, sap_toi=[]))
    x = dict(c[1])
    ma = x.get("weather_code")
    mo_ta = WMO.get(ma, "")
    if not x.get("is_day", 1) and ma in (0, 1, 2):                        # ban dem: khong hien mat troi
        mo_ta = {0: "🌙 trời quang", 1: "🌙 ít mây", 2: "☁️ có mây"}[ma]
    x["mo_ta"] = mo_ta
    x["dang_mua"] = (x.get("precipitation") or 0) >= 0.2 or ma in (61, 63, 65, 80, 81, 82, 95, 96, 99)
    x["sap_mua"] = next((s["gio"] for s in x.get("sap_toi", []) if s["mm"] >= 0.5 and s["p"] >= 0.5), None)
    try:
        x["cu"] = int((now - dt.datetime.fromisoformat(x["time"])).total_seconds() // 60)
    except (KeyError, ValueError, TypeError):
        x["cu"] = None
    return x


def gio_mua(theo_gio):
    """[(phut bat dau, phut ket thuc)] cac khoang GIO MUA lien tiep trong ngay (theo quy uoc MUA_GIO_MM / MUA_GIO_P)."""
    out = []
    for gio_, p, mm, *_ in theo_gio:
        if p >= MUA_GIO_P and mm >= MUA_GIO_MM:
            if out and out[-1][1] == gio_ * 60:
                out[-1] = (out[-1][0], (gio_ + 1) * 60)
            else:
                out.append((gio_ * 60, (gio_ + 1) * 60))
    return out


def ngay_du_bao(vung, ngay):
    """du bao 1 ngay (date / ISO) + cac chi so suy ra; None neu ngoai tam du bao."""
    if not ngay:
        return None
    k = ngay if isinstance(ngay, str) else ngay.isoformat()
    x = du_bao_vung(vung).get(k)
    if not x or x.get("mua_mm") is None:
        return None
    x = dict(x)
    x["muc_mua"] = round(x["p_mua"] * min(1.0, (x["mua_mm"] or 0.0) / MUA_TO_MM), 3)
    ban_ngay = [g for g in (x.get("theo_gio") or []) if GIO_THAM_QUAN[0] <= g[0] < GIO_THAM_QUAN[1]]
    if len(ban_ngay) >= 10:              # MUC MUA BAN NGAY (sua 13/11/2026): mua dem (Sa Pa 0-4 h) khong anh huong tham quan
        mm = sum(g[2] for g in ban_ngay)
        nguong = MUA_TO_MM * (GIO_THAM_QUAN[1] - GIO_THAM_QUAN[0]) / 24     # 20 mm / ngay -> ti le theo so gio
        x["muc_mua_ca_ngay"] = x["muc_mua"]
        x["muc_mua"] = round(max(g[1] for g in ban_ngay) * min(1.0, mm / nguong), 3)
        x["mua_ban_ngay_mm"] = round(mm, 1)
    x["nang_nong"] = (x["tmax"] or 0) >= NANG_NONG_C
    x["bien_dong"] = (x["gio"] or 0) >= GIO_BIEN_DONG or (x["song"] or 0) >= SONG_BIEN_DONG
    x["mo_ta"] = WMO.get(x["ma"], "")
    x["gio_mua"] = gio_mua(x.get("theo_gio") or [])
    x["luc"] = luc_cap_nhat(vung)
    return ap_han(x, (dt.date.fromisoformat(k) - dt.date.today()).days)


def ap_han(x, truoc):
    """bo cac chi so vuot HAN du bao (xem docstring module); giu ban goc o *_xa de hien thi tham khao."""
    x["truoc"] = truoc
    if truoc > HAN_GIO_MUA and x.get("gio_mua"):
        x["gio_mua_xa"], x["gio_mua"] = x["gio_mua"], []
    if truoc > HAN_BIEN:                     # song / gio xa: bo -> bo lap lich dung quy tac an toan theo khi hau
        x["bien_dong_xa"], x["bien_dong"] = bool(x.get("bien_dong")), False
        x["song_xa"], x["song"] = x.get("song"), None
    if truoc > HAN_MUA:
        x["muc_mua_xa"], x["muc_mua"] = x["muc_mua"], None          # bo lap lich dung khi hau trung binh
    return x


def thay_doi(cu, moi):
    """mo ta thay doi DANG KE giua du bao luc lap lich (cu) va du bao moi (moi) cua 1 ngay; [] neu khong dang ke."""
    if not cu or not moi:
        return []
    out = []
    if (moi.get("muc_mua") is not None and cu.get("muc_mua") is not None
            and abs(moi["muc_mua"] - cu["muc_mua"]) >= 0.3):
        out.append(f"mức mưa {cu['muc_mua']:.2f} → {moi['muc_mua']:.2f}")
    gio = lambda x: {h for a, b in (x.get("gio_mua") or []) for h in range(a // 60, b // 60)}
    if len(gio(cu) ^ gio(moi)) >= 2:
        out.append("giờ mưa đổi: " + (", ".join(f"{a // 60}–{b // 60}h" for a, b in moi.get("gio_mua") or []) or "không mưa đáng kể"))
    for k_, ten in (("nang_nong", "nắng nóng ≥ 35 °C"), ("bien_dong", "biển động")):
        if bool(cu.get(k_)) != bool(moi.get(k_)):
            out.append(("nay có " if moi.get(k_) else "hết ") + ten)
    return out

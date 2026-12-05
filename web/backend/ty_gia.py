# -*- coding: utf-8 -*-
"""
TY GIA THAM KHAO (22/11/2026) - quy doi chi phi chuyen di (VND) sang ngoai te cho khach quoc te / nguoi dung muon so sanh.

Nguon: ExchangeRate-API ban mo (https://open.er-api.com/v6/latest/VND): KHONG can khoa, cap nhat 1 lan / ngay; dieu khoan
ban mo yeu cau GHI NGUON (giao dien hien "Rates By Exchange Rate API" kem link). Yeu cau chi chua MA TIEN TE (VND) - khong co
du lieu nguoi dung. Luu dem CACHE_GIO gio trong tep; loi mang -> dung ban cu (ghi ro luc cap nhat), chua co ban nao -> co=False
(giao dien an o quy doi). Ty gia THAM KHAO, khong phai gia mua / ban cua ngan hang.
Cau hinh: TY_GIA_URL (doi nguon cung dinh dang; "" -> tat), TY_GIA_FILE (tep luu dem; kiem thu dung tep tam).
"""
import datetime as dt
import json
import os
import threading
import urllib.request

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
URL_MAC_DINH = "https://open.er-api.com/v6/latest/VND"
CACHE_GIO = 12
TIEN = ("USD", "EUR", "GBP", "JPY", "KRW", "CNY", "SGD", "THB", "AUD")
TEN_TIEN = {"USD": "Đô la Mỹ", "EUR": "Euro", "GBP": "Bảng Anh", "JPY": "Yên Nhật", "KRW": "Won Hàn Quốc",
            "CNY": "Nhân dân tệ", "SGD": "Đô la Singapore", "THB": "Baht Thái", "AUD": "Đô la Úc"}
KY_HIEU = {"USD": "US$", "EUR": "€", "GBP": "£", "JPY": "¥", "KRW": "₩", "CNY": "CN¥", "SGD": "S$", "THB": "฿", "AUD": "A$"}
NGUON = dict(ten="Rates By Exchange Rate API", url="https://www.exchangerate-api.com")
_khoa = threading.Lock()


def url():
    return os.environ.get("TY_GIA_URL", URL_MAC_DINH).strip()


def f_cache():
    return os.environ.get("TY_GIA_FILE") or os.path.join(GOC, "ung_dung", "du_lieu_app", "ty_gia.json")


def _goi(u):                                             # tach ra de kiem thu thay bang ham gia (khong goi mang)
    req = urllib.request.Request(u, headers={"User-Agent": "tripbuilder/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def _chuan(d):
    if not isinstance(d, dict) or d.get("result") != "success" or not isinstance(d.get("rates"), dict):
        raise ValueError("Dữ liệu tỷ giá không hợp lệ")
    if str(d.get("base_code") or "VND").upper() != "VND":
        raise ValueError("Tỷ giá không theo VND")
    ty = {}
    for k in TIEN:
        try:
            v = float(d["rates"].get(k))
        except (TypeError, ValueError):
            continue
        if 0 < v < 1:                                       # 1 VND = v ngoai te (luon < 1)
            ty[k] = v
    if "USD" not in ty:
        raise ValueError("Thiếu tỷ giá USD")
    return dict(ty_gia=ty, cap_nhat=str(d.get("time_last_update_utc") or "")[:40],
                luc_tai=dt.datetime.now().isoformat(timespec="minutes"))


def _doc():
    try:
        with open(f_cache(), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _ra(c, cu=False):
    return dict(co=True, co_so="VND", ty_gia=c["ty_gia"], cap_nhat=c.get("cap_nhat"), luc_tai=c.get("luc_tai"), cu=cu,
                tien=[dict(ma=k, ten=TEN_TIEN[k], ky_hieu=KY_HIEU[k]) for k in TIEN if k in c["ty_gia"]], nguon=NGUON)


def ty_gia(bay_gio=None):
    u = url()
    if not u:
        return dict(co=False, ly_do="Quy đổi tiền tệ đang tắt")
    bg = bay_gio or dt.datetime.now()
    with _khoa:
        c = _doc()
        if c and c.get("ty_gia"):
            try:
                tuoi = (bg - dt.datetime.fromisoformat(c["luc_tai"])).total_seconds()
            except (KeyError, TypeError, ValueError):
                tuoi = 1e9
            if 0 <= tuoi < CACHE_GIO * 3600:
                return _ra(c)
        try:
            moi = _chuan(_goi(u))
        except Exception as e:                                  # noqa: BLE001 - mat mang / nguon loi
            print(f"[ty_gia] khong tai duoc ({type(e).__name__})")
            return _ra(c, cu=True) if c and c.get("ty_gia") else dict(co=False, ly_do="Chưa tải được tỷ giá")
        try:
            os.makedirs(os.path.dirname(f_cache()), exist_ok=True)
            with open(f_cache(), "w", encoding="utf-8") as f:
                json.dump(moi, f, ensure_ascii=False)
        except OSError:
            pass
        return _ra(moi)

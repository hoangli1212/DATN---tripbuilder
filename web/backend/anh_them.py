# -*- coding: utf-8 -*-
"""
BO SUNG ANH DIA DIEM TU WIKIMEDIA COMMONS khi mo trang chi tiet (21/11/2026).
Du lieu anh thu san (commons_anh.csv + Wikidata P18, kham_pha.KhamPha.anh_ds) chi phu 343 / 840 diem tu xep, 108 diem co
>= 3 anh (vd Dai Noi Hue: 0 anh). Diem co < SO_TOI_THIEU anh -> tim them bang Commons API (generator=geosearch quanh toa
do, chi tep anh), CHI NHAN anh co ten tep trung ten diem hoac ten bai Wikipedia (vi / en) cua diem: trung >= min(2, so tu
rieng) tu rieng (bo tu chi loai dia diem - kham_pha.TU_LOAI_DD) - cung quy uoc kham_pha._anh.

Chi gui toa do + ban kinh (thong tin cong khai) toi commons.wikimedia.org; User-Agent chung, khong kem thong tin nguoi dung.
Luu dem theo ma_dd vao tep JSON (mac dinh ung_dung/du_lieu_app/anh_them_cache.json, doi bang ANH_THEM_CACHE): ket qua
thanh cong giu LUU_NGAY ngay, loi mang giu 1 ngay (khong goi lai lien tuc). Tat bang ANH_THEM=0.
"""
import datetime as dt
import json
import os
import re
import threading
import unicodedata
from urllib.parse import quote

import requests

API = "https://commons.wikimedia.org/w/api.php"
UA = "tripbuilder-do-an/1.0 (ung dung du lich - do an tot nghiep; educational, non-commercial)"
SO_TOI_THIEU = 3
SO_TOI_DA = 8
LUU_NGAY = 30
F_MAC_DINH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                          "ung_dung", "du_lieu_app", "anh_them_cache.json")
_khoa = threading.Lock()
_bo_nho = None


def _tep():
    return os.environ.get("ANH_THEM_CACHE") or F_MAC_DINH


def _doc():
    global _bo_nho
    if _bo_nho is None:
        try:
            _bo_nho = json.load(open(_tep(), encoding="utf-8"))
        except (OSError, ValueError):
            _bo_nho = {}
    return _bo_nho


def _ghi():
    try:
        os.makedirs(os.path.dirname(_tep()), exist_ok=True)
        tam = _tep() + ".tmp"
        json.dump(_bo_nho, open(tam, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tam, _tep())
    except OSError:
        pass


def tu(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return set(re.findall(r"[a-z]{2,}", "".join(c for c in s if unicodedata.category(c) != "Mn")))


def _sach_html(s):
    return " ".join(re.sub(r"<[^>]+>", " ", str(s or "")).split())[:120]


def khop_ten(tieu_de_tep, cac_ten, tu_loai):
    """so tu rieng trung lon nhat giua ten tep va 1 trong cac ten (dat nguong min(2, so tu rieng cua ten do)); 0 = khong."""
    tt = tu(tieu_de_tep) - tu_loai - {"jpg", "jpeg", "png", "file", "img", "dsc", "webp", "tif", "tiff"}
    tot = 0
    for t in cac_ten:
        r = tu(t) - tu_loai
        if r and len(tt & r) >= min(2, len(r)):
            tot = max(tot, len(tt & r))
    return tot


def tim_commons(lat, lon, cac_ten, tu_loai, ban_kinh_m=1000, bo_qua=()):
    """-> [anh dict nhu KhamPha.anh_ds] (toi da SO_TOI_DA), xep: trung ten nhieu truoc, roi gan."""
    ts = {"action": "query", "format": "json", "generator": "geosearch", "ggscoord": f"{lat}|{lon}",
          "ggsradius": int(min(10000, ban_kinh_m)), "ggsnamespace": 6, "ggslimit": 100, "prop": "imageinfo|coordinates",
          "iiprop": "url|extmetadata|mime", "iiurlwidth": 240, "iiextmetadatafilter": "Artist|LicenseShortName"}
    r = requests.get(API, params=ts, headers={"User-Agent": UA}, timeout=8)
    r.raise_for_status()
    trang = (r.json().get("query") or {}).get("pages") or {}
    ung = []
    for p in trang.values():
        tieu_de = str(p.get("title", ""))
        ii = (p.get("imageinfo") or [{}])[0]
        if not tieu_de.startswith("File:") or not str(ii.get("mime", "")).startswith("image/") or \
                ii.get("mime") == "image/svg+xml" or tieu_de in bo_qua:
            continue
        diem = khop_ten(tieu_de[5:].rsplit(".", 1)[0], cac_ten, tu_loai)
        if not diem:
            continue
        md = ii.get("extmetadata") or {}
        q = quote(tieu_de[5:])
        ung.append((-diem, p.get("index", 999), dict(
            url=f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1024",
            nho=f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=240",
            trang=f"https://commons.wikimedia.org/wiki/File:{q}", tep=tieu_de,
            tac_gia=_sach_html((md.get("Artist") or {}).get("value")) or "Wikimedia Commons",
            giay_phep=_sach_html((md.get("LicenseShortName") or {}).get("value")) or "xem trang ảnh")))
    ung.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in ung[:SO_TOI_DA]]


def bo_sung(ma_dd, lat, lon, cac_ten, tu_loai, co_san, ban_kinh_m=1000):
    """anh co san (list) + anh tim them neu < SO_TOI_THIEU. Khong bao gio nem loi (trang chi tiet van mo duoc)."""
    if os.environ.get("ANH_THEM", "1") == "0" or len(co_san) >= SO_TOI_THIEU or lat is None or lon is None:
        return co_san
    k = str(int(ma_dd))
    hom_nay = dt.date.today()
    with _khoa:
        x = _doc().get(k)
    if x and (hom_nay - dt.date.fromisoformat(x["ngay"])).days < (LUU_NGAY if x.get("ok") else 1):
        them = x.get("anh", [])
    else:
        try:
            them, ok = tim_commons(lat, lon, cac_ten, tu_loai, ban_kinh_m), True
        except (requests.RequestException, ValueError, KeyError):
            them, ok = [], False
        with _khoa:
            _doc()[k] = {"ngay": hom_nay.isoformat(), "ok": ok, "anh": them}
            _ghi()
    trang_co = {a["trang"] for a in co_san}
    return (co_san + [dict(a, bo_sung=True) for a in them if a["trang"] not in trang_co])[:SO_TOI_DA]


def anh_luu_dem(ma_dd):
    """anh dau tien DA LUU DEM cua diem (khong goi mang) - dung cho anh nho trong lich; None neu chua co."""
    if os.environ.get("ANH_THEM", "1") == "0":
        return None
    with _khoa:
        x = _doc().get(str(int(ma_dd)))
    return dict(x["anh"][0], bo_sung=True) if x and x.get("anh") else None


_dang_tai = set()


def tai_nen(viec):
    """viec = [(ma_dd, ham khong doi so)] -> chay ngam (1 luong), bo qua diem dang tai; khong chan yeu cau hien tai."""
    if os.environ.get("ANH_THEM", "1") == "0":
        return
    with _khoa:
        viec = [(m, f) for m, f in viec if m not in _dang_tai and str(int(m)) not in _doc()]
        _dang_tai.update(m for m, _ in viec)
    if not viec:
        return

    def chay():
        for m, f in viec:
            try:
                f()
            except Exception:                                  # noqa: BLE001 - tai ngam loi khong anh huong app
                pass
            finally:
                with _khoa:
                    _dang_tai.discard(m)
    threading.Thread(target=chay, daemon=True).start()

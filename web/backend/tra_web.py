# -*- coding: utf-8 -*-
"""
TRA THONG TIN TREN WEB cho tro ly AI - Tavily Search API (https://docs.tavily.com) + SearXNG tu chay (du phong).
21/11/2026: tra gia ve 1 dia diem. 23/11/2026 (theo yeu cau: tro ly LAY GIA TREN WEB, khong dung gia tham khao cua app):
  - tra_gia(ten, vung): gia ve moi nhat 1 dia diem - cau tim do MAY CHU ghep ("giá vé <ten> <vung> <nam>").
  - tim_web(cau, loai): tim thong tin MOI (gia phong, ve xe / tau / may bay, gio mo cua, le hoi, quy dinh...) - cau tim do
    TRO LY viet tu cau hoi, may chu LOC thong tin ca nhan truoc khi gui (email, so dien thoai, day so dai, duong dan) va cat
    ngan; KHONG gui nguyen van cau chat, email hay tai khoan.
  - TRICH SO TIEN kem ngu canh tu tung trich doan (trich_gia) -> tro ly dan dung con so + ten trang + ngay dang.
  - Uu tien trang MOI: Tavily time_range="year" voi cau hoi gia / lich chay / gio mo cua; trang .gov.vn, trang nguon ung dung
    dang dung, trang trong TRANG_CHINH_THUC (bien moi truong) duoc danh dau chinh thuc va xep truoc.
  - LUU DEM XUONG DIA (TRA_WEB_CACHE, mac dinh ung_dung/du_lieu_app/tra_web_cache.json): gia 72 gio, thong tin chung 24
    gio, toi da LUU_TOI_DA cau tim -> khoi dong lai may chu khong ton them luot Tavily.
Ket qua web KHONG BAO GIO ghi vao du lieu ung dung (muon sua gia: quan tri vien duyet "Bao sai thong tin").
Cau hinh (bien moi truong):
  TAVILY_API_KEY        nguon chinh (khong co + khong co SEARXNG_URL -> cong cu bao "chua cau hinh")
  TRA_WEB_TOI_DA_NGAY   so lan goi Tavily toi da / ngay (mac dinh 30; goi mien phi 1.000 credit / thang, 1 lan = 1 credit)
  SEARXNG_URL           may tim kiem SearXNG TU CHAY (github.com/searxng/searxng): khong gioi han luot; dung khi khong co
                        khoa Tavily hoac Tavily het han muc. SearXNG chi tra doan ngan -> trafilatura
                        (github.com/adbar/trafilatura) doc noi dung chinh vai trang dau, giu cau co gia.
  TRANG_CHINH_THUC      ten mien chinh thuc them (phan cach dau phay), vd "hueworldheritage.org.vn,vanmieu.gov.vn"
  TRA_WEB_CACHE         tep luu dem ("" = chi luu trong bo nho)
"""
import datetime as dt
import json
import os
import re
import threading
import time
from urllib.parse import urlparse

import requests

URL = "https://api.tavily.com/search"
LUU_DEM_GIO = {"gia": 72, "gio_mo_cua": 72, "di_lai": 24, "luu_tru": 24, "su_kien": 24, "chung": 24}
LUU_TOI_DA = 400
SO_KET_QUA = 5
DO_DAI_TRICH = 400
NGUON = "Tavily (tìm kiếm web)"
NGUON_SX = "SearXNG tự chạy + trafilatura (tìm kiếm web)"
LOAI_TIM = ("gia", "gio_mo_cua", "di_lai", "luu_tru", "su_kien", "chung")
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_khoa = threading.Lock()
_dem = {"ngay": None, "so": 0}
_luu = {}                                                       # khoa -> (thoi diem, ket qua)
_da_nap = [False]


class LoiTraWeb(Exception):
    pass


def toi_da_ngay():
    try:
        return max(0, int(os.environ.get("TRA_WEB_TOI_DA_NGAY", "30")))
    except ValueError:
        return 30


def searxng_url():
    return os.environ.get("SEARXNG_URL", "").rstrip("/")


def da_cau_hinh():
    return bool(os.environ.get("TAVILY_API_KEY") or searxng_url())


def f_luu():
    v = os.environ.get("TRA_WEB_CACHE")
    if v is not None:
        return v.strip()
    return os.path.join(GOC, "ung_dung", "du_lieu_app", "tra_web_cache.json")


# ================================================================================ cau tim
_NHAY_CAM = [
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), ""),                         # email
    (re.compile(r"https?://\S+|www\.\S+"), ""),                                # duong dan
    (re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\d)"), ""),          # so dien thoai VN
    (re.compile(r"(?<![\d.,])\d{6,}(?![\d.,])"), ""),                          # day so dai (CCCD, tai khoan, ma)
]


def lam_sach_cau_tim(cau, toi_da=120):
    """cau tim do tro ly viet -> bo thong tin ca nhan, gon khoang trang, cat ngan. Rong / qua ngan -> LoiTraWeb."""
    s = str(cau or "")
    for mau, thay in _NHAY_CAM:
        s = mau.sub(thay, s)
    s = re.sub(r"[\"'<>{}\[\]|\\^`]", " ", s)
    s = " ".join(s.split())[:toi_da].strip(" ,.;:-")
    if len(re.findall(r"[^\W\d_]", s)) < 3:
        raise LoiTraWeb("câu tìm không hợp lệ (chỉ tìm thông tin du lịch công khai)")
    return s


def cau_tim(ten, ten_vung=None, nam=None):
    """cau tim GIA VE do MAY CHU ghep (khong lay nguyen van tu mo hinh / nguoi dung)."""
    ten = re.sub(r"\s+", " ", str(ten or "")).strip()[:80]
    if not ten:
        raise LoiTraWeb("thiếu tên địa điểm")
    if "@" in ten or re.search(r"\d{6,}", ten) or re.search(r"https?://", ten):
        raise LoiTraWeb("tên địa điểm không hợp lệ (chỉ tra tên địa điểm công khai)")
    vung = re.sub(r"\s+", " ", str(ten_vung or "")).strip()[:40]
    nam = nam or dt.date.today().year
    phan = ["giá vé", ten] + ([vung] if vung and vung.lower() not in ten.lower() else []) + [str(nam)]
    return " ".join(phan)


# ================================================================================ trich so tien
_TIEN = re.compile(r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)\s*(đồng|đ|vnđ|vnd|k|nghìn|ngàn|triệu|tr)(?![^\W\d_])", re.I)
_GIA = re.compile(r"(?:\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:đ|đồng|vnđ|vnd|k|nghìn|ngàn)\b", re.I)


def _so_vnd(so, dv):
    dv = dv.lower()
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", so):
        v = float(re.sub(r"[.,]", "", so))
    else:
        v = float(so.replace(",", "."))
    if dv in ("k", "nghìn", "ngàn"):
        v *= 1000
    elif dv in ("triệu", "tr"):
        v *= 1_000_000
    return int(round(v))


def trich_gia(chu, toi_da=4):
    """cac MUC GIA trong 1 doan chu -> [{so_tien (VND), ngu_canh}] (1.000 d - 100 trieu d, bo trung)."""
    chu = str(chu or "")
    ra, da = [], set()
    for m in _TIEN.finditer(chu):
        try:
            v = _so_vnd(m.group(1), m.group(2))
        except ValueError:
            continue
        if not 1_000 <= v <= 100_000_000 or v in da:
            continue
        da.add(v)
        a, b = max(0, m.start() - 60), min(len(chu), m.end() + 30)
        ra.append(dict(so_tien=v, ngu_canh=("…" if a else "") + " ".join(chu[a:b].split()) + ("…" if b < len(chu) else "")))
        if len(ra) >= toi_da:
            break
    return ra


# (04/12/2026, danh gia that q3) GOM GIA PHONG / DEM tu trich doan web cho mo hinh: trich_gia chi lay so DUNG CANH don vi
# -> "700.000 – 1.000.000 VNĐ" mat dau duoi; mo hinh gap 5 trich doan lon xon + "7xxK" thi bo ca gia web, chi neu gia app.
_SO = r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"
_DV = r"(đồng|đ|vnđ|vnd|k|nghìn|ngàn|triệu|tr)"
_KHOANG = re.compile(_SO + r"\s*" + _DV + r"?\s*(?:-|–|—|đến|tới)\s*" + _SO + r"\s*" + _DV + r"(?![^\W\d_])", re.I)
GIA_DEM = (150_000, 20_000_000)        # gia phong / dem hop ly (bo phi dich vu, gia tour, so le)


def gia_trong_trich(chu):
    """moi muc gia trong doan chu, KE CA dau duoi cua khoang ("700.000 – 1.000.000 VNĐ" -> 700000, 1000000)."""
    chu = str(chu or "")
    ra = set()
    for m in _KHOANG.finditer(chu):
        try:
            ra.add(_so_vnd(m.group(1), m.group(2) or m.group(4)))
            ra.add(_so_vnd(m.group(3), m.group(4)))
        except ValueError:
            continue
    for m in _TIEN.finditer(chu):
        try:
            ra.add(_so_vnd(m.group(1), m.group(2)))
        except ValueError:
            continue
    return sorted(ra)


def khoang_gia_luu_tru(ket_qua):
    """gia phong / dem cac trang web nhac toi -> dict(thap_nhat, cao_nhat, theo_trang=[{trang, tu, den}]) | None.
    Chi so ro rang 150.000 d - 20 trieu d (so an "7xxK", "1.xxx" khong khop mau so nen tu bo)."""
    theo = []
    for r in ket_qua or []:
        vs = [v for v in gia_trong_trich(f"{r.get('tieu_de', '')} {r.get('trich', '')}") if GIA_DEM[0] <= v <= GIA_DEM[1]]
        if vs and r.get("trang") not in {x["trang"] for x in theo}:
            theo.append(dict(trang=r.get("trang"), tu=min(vs), den=max(vs)))
    if not theo:
        return None
    return dict(thap_nhat=min(x["tu"] for x in theo), cao_nhat=max(x["den"] for x in theo), theo_trang=theo[:5])


# ================================================================================ goi dich vu
def _mien(url):
    try:
        h = urlparse(url).hostname or ""
    except ValueError:
        return ""
    return h[4:] if h.startswith("www.") else h


def _gon(s, n=DO_DAI_TRICH):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def _goi_tavily(q, time_range=None):
    khoa = os.environ.get("TAVILY_API_KEY")
    if not khoa:
        raise LoiTraWeb("Chức năng tìm kiếm web chưa được cấu hình (thiếu TAVILY_API_KEY trên máy chủ).")
    than = {"query": q, "search_depth": "basic", "max_results": SO_KET_QUA, "topic": "general", "country": "vietnam",
            "include_answer": False, "include_raw_content": False, "include_published_date": True}
    if time_range:
        than["time_range"] = time_range
    try:
        r = requests.post(URL, json=than, headers={"Authorization": f"Bearer {khoa}"}, timeout=20)
        if r.status_code == 400 and time_range and "time_range" in r.text:   # phien ban API khong nhan -> bo tham so
            than.pop("time_range")
            r = requests.post(URL, json=than, headers={"Authorization": f"Bearer {khoa}"}, timeout=20)
    except requests.RequestException as e:
        raise LoiTraWeb(f"không kết nối được dịch vụ tìm kiếm web ({type(e).__name__})") from e
    if r.status_code == 401:
        raise LoiTraWeb("khóa TAVILY_API_KEY không hợp lệ")
    if r.status_code in (432, 433):
        raise LoiTraWeb("đã hết hạn mức tìm kiếm web của tháng")
    if r.status_code == 429:
        raise LoiTraWeb("dịch vụ tìm kiếm web đang bận, thử lại sau ít phút")
    if r.status_code != 200:
        raise LoiTraWeb(f"dịch vụ tìm kiếm web lỗi (HTTP {r.status_code})")
    return r.json()


UA = {"User-Agent": "Mozilla/5.0 (compatible; tripbuilder-price-check/1.0)"}
SO_TRANG_DOC = 3                                                # trafilatura doc toi da 3 trang dau (SearXNG)


def _goi_searxng(q):
    """SearXNG (tu chay) -> cung dang ket qua voi Tavily: {results: [{title, url, content, published_date}]}."""
    goc = searxng_url()
    if not goc:
        raise LoiTraWeb("chưa cấu hình SearXNG (SEARXNG_URL)")
    try:
        r = requests.get(f"{goc}/search", params={"q": q, "format": "json", "language": "vi-VN", "safesearch": 1},
                         headers=UA, timeout=20)
    except requests.RequestException as e:
        raise LoiTraWeb(f"không kết nối được máy tìm kiếm SearXNG ({type(e).__name__})") from e
    if r.status_code == 403:
        raise LoiTraWeb("SearXNG chưa bật định dạng JSON (settings.yml: search.formats thêm json)")
    if r.status_code != 200:
        raise LoiTraWeb(f"SearXNG lỗi (HTTP {r.status_code})")
    kq = []
    for x in (r.json().get("results") or [])[:SO_KET_QUA]:
        kq.append(dict(title=x.get("title"), url=x.get("url"), content=x.get("content"),
                       published_date=x.get("publishedDate") or x.get("published_date")))
    for x in kq[:SO_TRANG_DOC]:                                  # doan ngan -> doc noi dung chinh, giu cau co gia
        cau = _cau_co_gia(x.get("url") or "")
        if cau:
            x["content"] = cau
    return {"results": kq}


def _doc_trang(url):
    """trafilatura: tai trang + lay NOI DUNG CHINH (bo menu, quang cao, binh luan). Loi -> ''."""
    try:
        import trafilatura
        html = trafilatura.fetch_url(url)
        return trafilatura.extract(html, include_comments=False, include_tables=True, favor_precision=True) or "" if html else ""
    except Exception:                                            # noqa: BLE001 - trang loi / chan -> bo qua
        return ""


def _cau_co_gia(url):
    """toi da 2 cau co con so tien (gia ve) trong noi dung chinh cua trang."""
    if not url.startswith(("http://", "https://")):
        return ""
    chu = _doc_trang(url)
    cau = [c.strip() for c in re.split(r"(?<=[.!?\n])\s+", chu) if _GIA.search(c) and len(c.strip()) <= 300]
    uu = [c for c in cau if re.search(r"vé|giá", c, re.I)] or cau
    return " … ".join(uu[:2])


# ================================================================================ luu dem (dia)
def _nap_luu():
    if _da_nap[0]:
        return
    _da_nap[0] = True
    p = f_luu()
    if not p:
        return
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for k, v in (d or {}).items():
            if isinstance(v, list) and len(v) == 2 and isinstance(v[1], dict):
                _luu[k] = (float(v[0]), v[1])
    except (OSError, ValueError):
        pass


def _ghi_luu():
    p = f_luu()
    if not p:
        return
    if len(_luu) > LUU_TOI_DA:                                    # bo cau tim cu nhat
        for k in sorted(_luu, key=lambda k: _luu[k][0])[: len(_luu) - LUU_TOI_DA]:
            _luu.pop(k, None)
    try:
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        tam = p + ".tam"
        with open(tam, "w", encoding="utf-8") as f:
            json.dump({k: [t, v] for k, (t, v) in _luu.items()}, f, ensure_ascii=False)
        os.replace(tam, p)
    except OSError:
        pass


def xoa_luu_dem():
    """(kiem thu / quan tri) xoa luu dem trong bo nho + nap lai tu dia o lan tim sau."""
    with _khoa:
        _luu.clear()
        _da_nap[0] = False


# ================================================================================ tim
def _tim(q, loai, mien_ud=(), time_range=None):
    khoa = f"{loai}|{q}"
    nguon = NGUON
    with _khoa:
        _nap_luu()
        x = _luu.get(khoa)
        # ket qua RONG chi luu 1 gio (23/11/2026: "Thác Bản Giốc giá vé 2026" rong bi giu 72 gio -> hoi lai van rong)
        if x and time.time() - x[0] < (LUU_DEM_GIO.get(loai, 24) if x[1].get("ket_qua") else 1) * 3600:
            return dict(x[1], tu_luu_dem=True)
        hom_nay = dt.date.today().isoformat()
        if _dem["ngay"] != hom_nay:
            _dem.update(ngay=hom_nay, so=0)
        dung_tavily = bool(os.environ.get("TAVILY_API_KEY")) and _dem["so"] < toi_da_ngay()
        if not dung_tavily and not searxng_url():
            if os.environ.get("TAVILY_API_KEY"):
                raise LoiTraWeb("đã đạt giới hạn số lần tìm trên web hôm nay của ứng dụng")
            raise LoiTraWeb("Chức năng tìm kiếm web chưa được cấu hình (thiếu TAVILY_API_KEY / SEARXNG_URL trên máy chủ).")
        if dung_tavily:
            _dem["so"] += 1
    if dung_tavily:
        try:
            j = _goi_tavily(q, time_range)
        except LoiTraWeb as e:
            if not (searxng_url() and "hạn mức" in str(e)):        # het luot thang -> chuyen SearXNG neu co
                raise
            j, nguon = _goi_searxng(q), NGUON_SX
    else:
        j, nguon = _goi_searxng(q), NGUON_SX
    mo_rong = False
    if nguon == NGUON and not j.get("results"):
        # TAVILY RONG voi bo loc 1 nam / cau co nam (vd "... giá vé 2026" cuoi nam) -> tim RONG HON 1 lan: bo time_range
        # va so nam (them 1 luot, van tinh vao gioi han ngay); trang co the cu -> luu_y noi ro
        q2 = " ".join(re.sub(r"(?<!\d)(?:19|20)\d{2}(?!\d)", " ", q).split()) or q
        if time_range or q2 != q:
            with _khoa:
                con_luot = _dem["so"] < toi_da_ngay()
                if con_luot:
                    _dem["so"] += 1
            if con_luot:
                try:
                    j2 = _goi_tavily(q2, None)
                    if j2.get("results"):
                        j, mo_rong = j2, True
                except LoiTraWeb:
                    pass
    chinh = set(mien_ud) | {m.strip().lower() for m in os.environ.get("TRANG_CHINH_THUC", "").split(",") if m.strip()}
    ds = []
    for r in (j.get("results") or [])[:SO_KET_QUA]:
        url = str(r.get("url") or "")
        if not url.startswith(("http://", "https://")):
            continue
        m = _mien(url)
        ngay = re.search(r"\d{4}-\d{2}-\d{2}", str(r.get("published_date") or ""))
        noi_dung = str(r.get("content") or "")
        ds.append(dict(tieu_de=_gon(r.get("title"), 140), trang=m, url=url, ngay_dang=ngay.group(0) if ngay else None,
                       trich=_gon(noi_dung), gia=trich_gia(noi_dung) if loai in ("gia", "luu_tru", "di_lai", "chung") else [],
                       chinh_thuc=m.endswith(".gov.vn") or m in chinh))
    # trang chinh thuc truoc, roi trang moi hon (khong ro ngay xep cuoi)
    ds.sort(key=lambda d: (not d["chinh_thuc"], -int((d["ngay_dang"] or "0").replace("-", ""))))
    out = dict(cau_tim=q, loai=loai, ket_qua=ds, nguon=nguon, ngay_tra=dt.date.today().isoformat(),
               luu_y="Trích đoạn từ các trang web, CHƯA KIỂM CHỨNG và không phải dữ liệu của ứng dụng; trang có thể cũ "
                     "hoặc không chính thức. chinh_thuc = trang .gov.vn / trang chính thức đã biết."
                     + (" Bộ lọc 1 năm qua không ra trang nào (nhiều trang không ghi ngày đăng) – đã tìm rộng hơn, không "
                        "giới hạn thời gian: trang không ghi ngày thì giá có thể đã đổi; vẫn dùng được, nêu kèm tên trang."
                        if mo_rong else ""))
    if mo_rong:
        out["tim_rong_hon"] = True
    with _khoa:
        _luu[khoa] = (time.time(), out)
        _ghi_luu()
    return dict(out, tu_luu_dem=False)


def tra_gia(ten, ten_vung=None, nguon_ung_dung=""):
    """GIA VE moi nhat 1 dia diem -> dict(cau_tim, ket_qua=[{tieu_de, trang, url, ngay_dang, trich, gia, chinh_thuc}],
    luu_y, nguon, tu_luu_dem). nguon_ung_dung: url nguon gia cua ung dung (trang do coi la chinh thuc)."""
    q = cau_tim(ten, ten_vung)
    mien_ud = {_mien(u.strip()) for u in re.split(r"[;\s]+", nguon_ung_dung or "") if u.startswith("http")}
    return _tim(q, "gia", mien_ud, time_range="year")


def tim_web(cau, loai="chung"):
    """THONG TIN MOI tren web (cau do tro ly viet, DA LOC thong tin ca nhan). loai: gia | gio_mo_cua | di_lai | luu_tru |
    su_kien | chung. Cau hoi gia / lich / gio -> them nam hien tai neu chua co + chi lay trang trong 1 nam."""
    loai = loai if loai in LOAI_TIM else "chung"
    q = lam_sach_cau_tim(cau)
    nam = str(dt.date.today().year)
    if loai in ("gia", "di_lai", "luu_tru", "gio_mo_cua", "su_kien") and nam not in q:
        q = f"{q} {nam}"
    return _tim(q, loai, time_range=None if loai == "chung" else "year")


# ================================================================================ lich dien (23/11/2026)
# diem BIEU DIEN (rap xiec, nha hat, mua roi, show...): app chi co gio mo cua uoc luong, KHONG co suat dien -> tra web lich
# dien thang do; trich GIO DIEN ("19h30", "20:00", "9 giờ") va NGAY duoc nhac ("28/11") tu trich doan.
_GIO = re.compile(r"(?<![\d/.,:])([01]?\d|2[0-3])\s*(?:h|giờ|:)\s*([0-5]\d)?(?![\d/])", re.I)
_NGAY = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:/(\d{4}))?(?![\d/])")


def trich_gio(chu):
    """cac gio dien trong doan chu -> ['19:30', '20:00'] (6:00 - 23:59, bo trung)."""
    ra = []
    for m in _GIO.finditer(str(chu or "")):
        h, p = int(m.group(1)), int(m.group(2) or 0)
        if 6 <= h <= 23:
            g = f"{h:02d}:{p:02d}"
            if g not in ra:
                ra.append(g)
    return ra[:8]


def lich_dien(ten, ten_vung=None, ngay=None):
    """lich dien cua 1 diem bieu dien quanh NGAY (date / ISO). Cau tim do MAY CHU ghep tu ten diem cong khai.
    -> ket qua tim web + moi trang: gio (gio dien nhac toi), co_ngay (trang co nhac dung ngay dd/mm)."""
    ten = re.sub(r"\s+", " ", str(ten or "")).strip()[:80]
    if not ten or "@" in ten or re.search(r"\d{6,}", ten):
        raise LoiTraWeb("tên địa điểm không hợp lệ")
    d = dt.date.fromisoformat(str(ngay)[:10]) if ngay else dt.date.today()
    vung = re.sub(r"\s+", " ", str(ten_vung or "")).strip()[:40]
    q = " ".join(["lịch diễn", ten] + ([vung] if vung and vung.lower() not in ten.lower() else [])
                 + [f"tháng {d.month}/{d.year}"])
    kq = _tim(q, "su_kien", time_range="year")
    for x in kq["ket_qua"]:
        chu = f"{x.get('tieu_de', '')} {x.get('trich', '')}"
        x["gio"] = trich_gio(x.get("trich"))
        x["co_ngay"] = any(int(m.group(1)) == d.day and int(m.group(2)) == d.month for m in _NGAY.finditer(chu))
    return dict(kq, ngay=d.isoformat())

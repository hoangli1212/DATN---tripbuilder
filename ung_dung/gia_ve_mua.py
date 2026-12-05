# -*- coding: utf-8 -*-
"""
GIA VE CAN KIEM TRA LAI + PHAT HIEN TRANG NGUON DOI GIA (11/2026). Dung chung cho trang quan tri (web/backend) va
xu_ly/kiem_tra_gia_cu.py. KHONG tu sua gia: chi danh dau de nguoi duyet vao xem.

1) ds_can_kiem_tra(b): moi diem dang dung trong ung dung (khong loai bo / an) -> trang thai gia:
     chua_co_nguon  gia uoc luong theo loai (chua tra duoc nguon nao)
     qua_han        co nguon nhung lan kiem tra gan nhat cu hon `han_ngay` ngay (hoac khong ro ngay)
     con_han        co nguon, kiem tra trong `han_ngay` ngay
     khong_ban_ve   0 d theo kiem tay loai diem (den chua, tuong dai, cho...) - khong can kiem tra dinh ky
   Ngay kiem tra = moi nhat trong: nhan tin cay (“tra web 11/2026”, “đã đối chiếu web (10/2026)”, “lastedit
   2025-11-08”, “; 2026)”), ung_dung/kiem_tra_gia.csv (ngay_kiem_tra), chinh sua gia cua quan tri (t), bang gia mua
   (ngay_kiem_tra). Thang/nam khong co ngay -> ngay 1 (bao thu: coi nhu cu hon).
2) so_gia(html) / so_sanh_trang(url, gia_dang_luu, cu): tai trang nguon, lay TAP SO DANG GIA (>= 10.000 d, "300.000",
   "300,000", "300k") -> dau van tay. Tap doi so voi lan truoc -> "trang_doi"; gia dang luu khong con xuat hien -> canh bao.
   Chi gui URL cong khai (nguon da ghi trong du lieu), khong gui thong tin nguoi dung.
"""
import datetime as dt
import hashlib
import os
import re

GOC = os.path.dirname(os.path.abspath(__file__))
F_KIEM_TRA = os.path.join(GOC, "kiem_tra_gia.csv")
HAN_NGAY = 180

_THANG_NAM = re.compile(r"(?<![\d/])(\d{1,2})/(20\d\d)\b")
_NGAY_ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
_NAM = re.compile(r";\s*(20\d\d)\)")


def _ngay_tu_nhan(tc):
    """cac ngay kiem tra doc duoc tu nhan tin cay (chi phan noi ve GIA neu tach duoc)."""
    ra = []
    tc = re.sub(r"rà soát \d{1,2}/20\d\d", "", tc)          # ngay ra soat du lieu, khong phai ngay tra gia
    for m in _NGAY_ISO.finditer(tc):
        try:
            ra.append(dt.date(int(m[1]), int(m[2]), int(m[3])))
        except ValueError:
            pass
    for m in _THANG_NAM.finditer(tc):
        if 1 <= int(m[1]) <= 12:
            ra.append(dt.date(int(m[2]), int(m[1]), 1))
    for m in _NAM.finditer(tc):
        ra.append(dt.date(int(m[1]), 1, 1))
    return ra


def _doc_kiem_tra():
    import csv
    if not os.path.exists(F_KIEM_TRA):
        return {}
    ra = {}
    with open(F_KIEM_TRA, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r.get("trang_thai") == "khop" and r.get("ngay_kiem_tra"):
                try:
                    ra[r["ten"]] = max(ra.get(r["ten"], dt.date.min), dt.date.fromisoformat(r["ngay_kiem_tra"]))
                except ValueError:
                    pass
    return ra


def loai_nguon(r):
    """'co_nguon' | 'khong_ban_ve' | 'uoc_luong' theo nhan tin cay cua diem."""
    tc = str(r.get("muc_tin_cay", ""))
    # 02/12/2026: quan tri ghi "không bán vé" (khong gian cong cong / da gom trong ve diem khac) -> khong_ban_ve, khong
    # hien thanh "mien phi (da doi chieu)" va khong can kiem tra dinh ky
    qt = tc.split("quản trị viên sửa", 1)[1] if "quản trị viên sửa" in tc else ""
    if "không bán vé" in qt:
        return "khong_ban_ve"
    if "chưa thấy thông tin thu phí" in qt:                  # ha gia uoc luong ve 0 d nhung CHUA co nguon -> van can kiem tra
        return "uoc_luong"
    if any(x in tc for x in ("giá theo", "đã đối chiếu web", "miễn phí theo", "quản trị viên sửa")):
        return "co_nguon"
    if "không bán vé" in tc:
        return "khong_ban_ve"
    return "uoc_luong"


def ds_can_kiem_tra(b, han_ngay=HAN_NGAY, hom_nay=None, sua_gia=None, gia_mua=None):
    """b: BoLapLichVN. sua_gia: {(vung, ten): ngay sua gia gan nhat}; gia_mua: {(vung, ten): [dong gia mua]}.
    -> list dict, sap xep: chua_co_nguon / qua_han truoc, roi gia cao, roi pho bien."""
    hom_nay = hom_nay or dt.date.today()
    kt = _doc_kiem_tra()
    sua_gia, gia_mua = sua_gia or {}, gia_mua or {}
    ra = []
    for k, r in enumerate(b.dd):
        if k in b.loai_bo or r.get("an"):
            continue
        kh = (r["vung"], r["ten"])
        loai = loai_nguon(r)
        ngay = _ngay_tu_nhan(str(r.get("muc_tin_cay", "")))
        if r["ten"] in kt:
            ngay.append(kt[r["ten"]])
            loai = "co_nguon" if loai == "uoc_luong" else loai
        if kh in sua_gia:
            ngay.append(sua_gia[kh])
            # quan tri ghi "không bán vé" / "chưa thấy thông tin thu phí" (nhan da ap vao muc_tin_cay) -> giu loai do
            if not ("quản trị viên sửa" in str(r.get("muc_tin_cay", "")) and loai in ("khong_ban_ve", "uoc_luong")):
                loai = "co_nguon"
        gm = gia_mua.get(kh, [])
        for g in gm:
            ngay.append(dt.date.fromisoformat(g["ngay_kiem_tra"]))
            loai = "co_nguon"
        moi = max(ngay) if ngay and loai == "co_nguon" else None
        if loai == "co_nguon":
            tt = "con_han" if moi and (hom_nay - moi).days <= han_ngay else "qua_han"
        else:
            tt = "chua_co_nguon" if loai == "uoc_luong" else "khong_ban_ve"
        con_hl = [g for g in gm if (g.get("den_ngay") or g.get("den")) >= hom_nay.isoformat()]   # dang CSDL / lap_lich
        ra.append(dict(ma=k, vung=r["vung"], ten=r["ten"], nhom=r["nhom"], gia_ve=float(r["gia_ve"] or 0),
                       trang_thai=tt, ngay_kiem_tra=moi.isoformat() if moi else None,
                       so_ngay=(hom_nay - moi).days if moi else None, nguon=str(r.get("nguon") or ""),
                       pho_bien=int(float(r.get("so_tour") or 0) + float(r.get("so_yfcc") or 0)), tu_xep=not r.get("an"),
                       gia_mua=len(gm), gia_mua_het_han=bool(gm) and not con_hl))
    ra.sort(key=lambda x: (muc_uu_tien(x), -x["pho_bien"], -x["gia_ve"]))
    return ra


def muc_uu_tien(x):
    """0 = kiem tra truoc. Gia > 0 anh huong chi phi lich -> truoc gia 0 d (cho, ho, cau...)."""
    if x["gia_mua_het_han"]:
        return 0
    co_gia = x["gia_ve"] > 0
    return {("chua_co_nguon", True): 1, ("qua_han", True): 2, ("qua_han", False): 3, ("chua_co_nguon", False): 4,
            ("con_han", True): 5, ("con_han", False): 5}.get((x["trang_thai"], co_gia), 6)


# ---------------------------------------------------------------- phat hien trang nguon doi gia
_SO_GIA = re.compile(r"(?<![\d.,])(\d{1,3}(?:[.,]\d{3})+|\d{2,4}\s?[kK])(?![\d.,]*\d)")


def so_gia(html):
    """tap so dang gia (dong) xuat hien trong trang (bo the HTML / script)."""
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", html)
    t = re.sub(r"<[^>]+>", " ", t)
    ra = set()
    for m in _SO_GIA.finditer(t):
        s = m.group(1)
        g = int(re.sub(r"\D", "", s)) * (1000 if s[-1] in "kK" else 1)
        if 10_000 <= g <= 20_000_000:
            ra.add(g)
    return ra


def dau_van_tay(tap):
    return hashlib.sha256(",".join(map(str, sorted(tap))).encode()).hexdigest()[:16]


def tai_trang(url, timeout=20):
    import urllib.request
    rq = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (tripbuilder price check)"})
    with urllib.request.urlopen(rq, timeout=timeout) as f:      # noqa: S310 - URL nguon gia da ghi trong du lieu
        return f.read(3_000_000).decode(f.headers.get_content_charset() or "utf-8", "replace")


def so_sanh_trang(html, gia_dang_luu, cu=None):
    """-> dict(dau, so_gia, ket_luan): 'lan_dau' | 'khong_doi' | 'trang_doi'; con_gia: gia dang luu con tren trang."""
    tap = so_gia(html)
    dau = dau_van_tay(tap)
    kl = "lan_dau" if not cu else ("khong_doi" if cu.get("dau") == dau else "trang_doi")
    moi = sorted(tap - set(cu.get("so_gia", []))) if cu else []
    return dict(dau=dau, so_gia=sorted(tap), ket_luan=kl, so_moi=moi[:20],
                con_gia=(int(gia_dang_luu) in tap) if gia_dang_luu else None)

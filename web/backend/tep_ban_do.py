# -*- coding: utf-8 -*-
"""
TEP BAN DO GPX / KML (24/11/2026) - tham khao AdventureLog, TREK, wanderer (GitHub: xuat / nhap GPX, KML).

XUAT: lich dang xem -> GPX 1.1 (diem tham quan + bua an = wpt; moi ngay 1 rte) hoac KML 2.2 (moi ngay 1 Folder: Placemark +
  duong noi) de mo trong ung dung ban do NGOAI TUYEN (Organic Maps, OsmAnd) hoac Google My Maps. Duong noi la DUONG THANG giua
  cac diem theo thu tu (ung dung ban do tu tim duong khi dan duong).
NHAP: tep GPX / KML / KMZ nguoi dung tai len (vd danh sach "Muon di" xuat tu Google My Maps) -> cac diem (ten, toa do) ->
  KHOP voi danh muc dia diem cua app: trong ban kinh KHOP_M met (ten giong nhat), khong co toa do / khong gan diem nao thi
  khop theo TEN (do giong >= NGUONG_TEN). Doc XML bang defusedxml (chan XML bomb / thuc the ngoai); gioi han kich thuoc, so
  diem, kich thuoc giai nen KMZ. Tep KHONG duoc luu - chi doc trong bo nho.
"""
import difflib
import io
import re
import zipfile
from xml.sax.saxutils import escape

import numpy as np

TOI_DA_BYTE = 2 * 1024 * 1024
TOI_DA_GIAI_NEN = 8 * 1024 * 1024
TOI_DA_DIEM = 500
KHOP_M = 300
NGUONG_TEN = 0.86


class LoiTep(ValueError):
    pass


# ================================================================================ xuat
def _quan(m):
    """quan an chinh cua bua (lich: danh sach goi y -> phan tu dau; the Hom nay: 1 dict) neu co toa do."""
    q = m.get("quan")
    if isinstance(q, list):
        q = q[0] if q else None
    return q if isinstance(q, dict) and q.get("lat") is not None and q.get("lon") is not None else None


def _diem_ngay(n):
    """[(ten, lat, lon, mo_ta)] cac diem tham quan + quan an CO TOA DO cua 1 ngay (giao dien ket_qua), theo thu tu."""
    ra = []
    for m in n.get("muc") or []:
        if m.get("loai_nut") == "dia_danh" and m.get("lat") is not None:
            ra.append((m["ten"], float(m["lat"]), float(m["lon"]),
                       f"{m.get('gio', '')}–{m.get('roi', '')} · {m.get('nhom', '')}".strip(" ·–")))
        elif m.get("loai_nut") == "an" and _quan(m) is not None:
            q = _quan(m)
            ra.append((f"🍜 {q.get('ten') or m.get('ten')}", float(q["lat"]), float(q["lon"]),
                       f"{m.get('ten', '')} {m.get('gio', '')} · {q.get('mon') or ''} {q.get('dia_chi') or ''}".strip()))
    return ra


def _ten_chuyen(l):
    return " → ".join(t.get("ten", "") for t in l.get("tuyen") or []) or "Lịch trình"


def tao_gpx(l):
    x = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<gpx version="1.1" creator="Đi đâu đây – tripbuilder" xmlns="http://www.topografix.com/GPX/1/1">',
         f"<metadata><name>{escape(_ten_chuyen(l))}</name>"
         f"<desc>{escape('Đường nối là đường thẳng giữa các điểm theo thứ tự, không phải đường đi thật.')}</desc></metadata>"]
    rte = []
    for n in l.get("ngay") or []:
        ds = _diem_ngay(n)
        for j, (ten, la, lo, mt) in enumerate(ds):
            x.append(f'<wpt lat="{la:.6f}" lon="{lo:.6f}"><name>{escape(f"N{n.get("so")}.{j + 1} {ten}")}</name>'
                     f"<desc>{escape(f'Ngày {n.get("so")} · {mt}')}</desc><type>{escape(f'Ngày {n.get("so")}')}</type></wpt>")
        if len(ds) > 1:
            rte.append(f"<rte><name>{escape(f'Ngày {n.get("so")} – {n.get("ten_vung") or ""}'.strip(' –'))}</name>"
                       + "".join(f'<rtept lat="{la:.6f}" lon="{lo:.6f}"><name>{escape(ten)}</name></rtept>'
                                 for ten, la, lo, _ in ds) + "</rte>")
    return "\n".join(x + rte + ["</gpx>"]) + "\n"


def tao_kml(l):
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2">',
         f"<Document><name>{escape(_ten_chuyen(l))}</name>"]
    for n in l.get("ngay") or []:
        ds = _diem_ngay(n)
        if not ds:
            continue
        x.append(f"<Folder><name>{escape(f'Ngày {n.get("so")} – {n.get("ten_vung") or ""}'.strip(' –'))}</name>")
        for j, (ten, la, lo, mt) in enumerate(ds):
            x.append(f"<Placemark><name>{escape(f'{j + 1}. {ten}')}</name><description>{escape(mt)}</description>"
                     f"<Point><coordinates>{lo:.6f},{la:.6f},0</coordinates></Point></Placemark>")
        if len(ds) > 1:
            x.append(f"<Placemark><name>{escape(f'Thứ tự ngày {n.get("so")} (đường thẳng)')}</name><LineString><coordinates>"
                     + " ".join(f"{lo:.6f},{la:.6f},0" for _, la, lo, _ in ds) + "</coordinates></LineString></Placemark>")
        x.append("</Folder>")
    return "\n".join(x + ["</Document></kml>"]) + "\n"


# ================================================================================ nhap
def _ten_the(e):
    return e.tag.rsplit("}", 1)[-1].lower()


def _con(e, ten):
    return next((c for c in e if _ten_the(c) == ten), None)


def _toa(lat, lon):
    try:
        la, lo = float(lat), float(lon)
    except (TypeError, ValueError):
        return None
    return (la, lo) if -90 <= la <= 90 and -180 <= lo <= 180 and (la or lo) else None


def doc_diem(du_lieu, ten_tep=""):
    """bytes GPX / KML / KMZ -> [dict(ten, lat, lon)] (wpt, rtept; Placemark co Point). Bo diem vet (trkpt) va duong."""
    from defusedxml import ElementTree as ET
    if not du_lieu:
        raise LoiTep("Tệp trống")
    if len(du_lieu) > TOI_DA_BYTE:
        raise LoiTep("Tệp quá lớn (tối đa 2 MB)")
    if du_lieu[:2] == b"PK" or str(ten_tep).lower().endswith(".kmz"):
        try:
            z = zipfile.ZipFile(io.BytesIO(du_lieu))
            kml = next((i for i in z.infolist() if i.filename.lower().endswith(".kml")), None)
            if kml is None or kml.file_size > TOI_DA_GIAI_NEN:
                raise LoiTep("Tệp KMZ không có KML hợp lệ hoặc quá lớn")
            du_lieu = z.read(kml)
        except zipfile.BadZipFile:
            raise LoiTep("Tệp KMZ hỏng")
    try:
        goc = ET.fromstring(du_lieu)
    except Exception:                                               # noqa: BLE001 - XML hong / bi chan (bomb, DTD)
        raise LoiTep("Không đọc được tệp – cần tệp GPX, KML hoặc KMZ hợp lệ")
    ra = []
    loai = _ten_the(goc)
    if loai == "gpx":
        for e in goc.iter():
            if _ten_the(e) in ("wpt", "rtept"):
                t = _toa(e.get("lat"), e.get("lon"))
                ten = _con(e, "name")
                if t:
                    ra.append(dict(ten=(ten.text or "").strip()[:150] if ten is not None else "", lat=t[0], lon=t[1]))
    elif loai == "kml":
        for e in goc.iter():
            if _ten_the(e) != "placemark":
                continue
            pt = next((c for c in e.iter() if _ten_the(c) == "point"), None)
            co = _con(pt, "coordinates") if pt is not None else None
            if co is None or not (co.text or "").strip():
                continue
            p = co.text.strip().split()[0].split(",")
            t = _toa(p[1] if len(p) > 1 else None, p[0])
            ten = _con(e, "name")
            if t:
                ra.append(dict(ten=(ten.text or "").strip()[:150] if ten is not None else "", lat=t[0], lon=t[1]))
    else:
        raise LoiTep("Chỉ nhận tệp GPX, KML hoặc KMZ")
    if len(ra) > TOI_DA_DIEM:
        raise LoiTep(f"Tệp có quá nhiều điểm (tối đa {TOI_DA_DIEM})")
    return ra


def _gon(s):
    from tim_kiem_cau import bo_dau
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", bo_dau(str(s or ""))).split())


def khop(dv, ds):
    """ghep diem trong tep voi danh muc app -> dict(khop=[{ten_tep, cach_m, the...}], khong_khop=[{ten, lat, lon}])."""
    from gan_toi import _mang_dd, km_mang
    b = dv.b
    la_, lo_ = _mang_dd(b)
    loai_bo = getattr(b, "loai_bo", {}) or {}
    hop_le = np.array([k not in loai_bo and not b.dd[k].get("an") for k in range(len(b.dd))])
    ten_dd = None
    khop_, khong, da = [], [], set()
    for x in ds:
        km = km_mang(x["lat"], x["lon"], la_, lo_)
        km = np.where(hop_le, np.nan_to_num(km, nan=1e9), 1e9)
        gan = [int(k) for k in np.nonzero(km <= KHOP_M / 1000)[0]]
        g = _gon(x["ten"])
        k_chon, cach = None, None
        if gan:
            k_chon = max(gan, key=lambda k: (difflib.SequenceMatcher(None, g, _gon(b.dd[k]["ten"])).ratio() if g else 0,
                                             -km[k]))
            cach = int(round(float(km[k_chon]) * 1000))
        elif g:
            if ten_dd is None:
                ten_dd = [(k, _gon(r["ten"])) for k, r in enumerate(b.dd) if hop_le[k]]
            tot = max(ten_dd, key=lambda z: difflib.SequenceMatcher(None, g, z[1]).ratio())
            if difflib.SequenceMatcher(None, g, tot[1]).ratio() >= NGUONG_TEN:
                k_chon = tot[0]
                cach = int(round(float(km[k_chon]) * 1000))
        if k_chon is None or k_chon in da:
            if k_chon is None:
                khong.append(dict(ten=x["ten"], lat=round(x["lat"], 6), lon=round(x["lon"], 6)))
            continue
        da.add(k_chon)
        the = dv.the_dia_diem(k_chon, [])
        the.update(ten_tep=x["ten"], cach_m=cach)
        khop_.append(the)
    return dict(khop=khop_, khong_khop=khong[:100], so_diem=len(ds))

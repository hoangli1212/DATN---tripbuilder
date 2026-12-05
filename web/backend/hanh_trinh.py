# -*- coding: utf-8 -*-
"""
HANH TRINH CUA TOI (22/11/2026) - tham khao AdventureLog (ban do noi da den, thong ke) va Polarsteps (tong km, so nuoc / vung
da di, huy hieu).

Tinh TU CAC LICH DA LUU cua nguoi dung (ban chup anh_chup - khong mo lai trang thai bo lap lich):
  - mac dinh chi tinh lich CO NGAY DI DA QUA (da xong / dang di) - ghi ro "theo lich da luu", app khong biet nguoi dung co
    di that hay khong; tat_ca=True -> tinh ca lich sap toi / chua dat ngay (de xem truoc).
  - so chuyen, so ngay, so diem (duy nhat theo vung + ten), so vung / tong vung cua app, ~km (tong km giua cac diem trong
    ngay + chang lien vung / di tu nha / ve nha - deu la so uoc luong cua bo lap lich), 3 mien, nhom dia diem hay di.
  - HUY HIEU: dieu kien ro rang, co tien do x / y (khong an huy hieu chua dat).
Khong goi dich vu ngoai; khong ghi nhat ky.
"""
import datetime as dt
import json

import tai_khoan as tk
from gan_toi import TEN_MIEN, mien_cua

NHOM_DI_SAN = {"Di tích lịch sử", "Bảo tàng & nghệ thuật", "Đền, chùa & nhà thờ"}
NHOM_THIEN_NHIEN = {"Thiên nhiên", "Công viên, hồ & cảnh quan"}
TOI_DA_DIEM_BAN_DO = 600


def _huy_hieu(so_chuyen, so_vung, mien, so_di_san, so_tn, km, so_ngay, so_diem):
    ds = [("chuyen_dau", "🎒", "Chuyến đi đầu tiên", "Hoàn thành 1 chuyến đi", so_chuyen, 1),
          ("nam_vung", "🗺️", "Năm vùng đất", "Đến 5 vùng du lịch khác nhau", so_vung, 5),
          ("ba_mien", "🧭", "Đủ ba miền", "Đi cả miền Bắc, miền Trung & Tây Nguyên, miền Nam", len(mien), 3),
          ("di_san", "🏯", "Người mê di sản", "Ghé 10 di tích, bảo tàng, đền chùa", so_di_san, 10),
          ("thien_nhien", "🏝️", "Yêu thiên nhiên", "Ghé 10 điểm thiên nhiên, công viên, hồ", so_tn, 10),
          ("ngan_km", "🛣️", "Ngàn cây số", "Đi tổng cộng 1.000 km", int(km), 1000),
          ("ba_muoi_ngay", "📅", "Ba mươi ngày rong ruổi", "Tổng 30 ngày trên đường", so_ngay, 30),
          ("tram_diem", "💯", "Trăm điểm đến", "Ghé 100 địa điểm khác nhau", so_diem, 100)]
    return [dict(ma=m, bieu_tuong=bt, ten=t, mo_ta=mt, tien_do=min(int(x), y), muc_tieu=y, dat=int(x) >= y)
            for m, bt, t, mt, x, y in ds]


def _trang_thai(bd, so_ngay, hn):
    if bd is None:
        return "chua_dat_ngay"
    if bd + dt.timedelta(days=max(1, so_ngay)) <= hn:
        return "da_di"
    return "dang_di" if bd <= hn else "sap_di"


def hanh_trinh(dv, id_nd, tat_ca=False, hom_nay=None):
    hn = hom_nay or dt.date.today()
    with tk.ket_noi() as c:
        rows = [dict(r) for r in c.execute("SELECT id, ten, so_ngay, ngay_bd, tuyen, anh_chup FROM lich_luu "
                                           "WHERE id_nd = ? ORDER BY COALESCE(ngay_bd, t_tao)", (id_nd,))]
    cp = dv.b.cp
    chuyen, diem, vung, nhom = [], {}, {}, {}
    km = 0.0
    so_ngay_tong = 0
    for r in rows:
        try:
            bd = dt.date.fromisoformat(str(r["ngay_bd"])[:10]) if r["ngay_bd"] else None
        except ValueError:
            bd = None
        try:
            anh = json.loads(r["anh_chup"] or "{}")
        except ValueError:
            anh = {}
        ngay = anh.get("ngay") or []
        so_ngay = int(r["so_ngay"] or len(ngay) or 1)
        tt = _trang_thai(bd, so_ngay, hn)
        tinh = tt in ("da_di", "dang_di") or tat_ca
        vung_chuyen = []
        for n in ngay:
            v = n.get("vung")
            if v and v not in vung_chuyen:
                vung_chuyen.append(v)
        chuyen.append(dict(id=r["id"], ten=r["ten"], ngay_bd=bd.isoformat() if bd else None, so_ngay=so_ngay,
                           trang_thai=tt, tinh=tinh, vung=[dv.vung.get(v, v) for v in vung_chuyen]))
        if not tinh:
            continue
        so_ngay_tong += so_ngay
        for n in ngay:
            v = n.get("vung")
            if v:
                g = vung.setdefault(v, dict(ma=v, ten=dv.vung.get(v, v), so_chuyen=set(), so_ngay=0))
                g["so_chuyen"].add(r["id"])
                g["so_ngay"] += 1
            for k in ("di_chuyen", "ve_nha"):
                try:
                    km += float((n.get(k) or {}).get("km") or 0)
                except (TypeError, ValueError):
                    pass
            for m in n.get("muc") or []:
                try:
                    km += float(m.get("km") or 0)
                except (TypeError, ValueError):
                    pass
                if m.get("loai_nut") != "dia_danh" or not m.get("ten"):
                    continue
                kh = (v or "", m["ten"])
                if kh not in diem:
                    diem[kh] = dict(ten=m["ten"], vung=v, nhom=m.get("nhom"), lat=m.get("lat"), lon=m.get("lon"),
                                    ma=m.get("ma"), so_lan=0)
                    nhom[m.get("nhom") or "Khác"] = nhom.get(m.get("nhom") or "Khác", 0) + 1
                diem[kh]["so_lan"] += 1
    mien = {}
    for v in vung:
        m = mien_cua(cp, v)
        if m:
            mien.setdefault(m, []).append(dv.vung.get(v, v))
    so_di_san = sum(1 for x in diem.values() if x["nhom"] in NHOM_DI_SAN)
    so_tn = sum(1 for x in diem.values() if x["nhom"] in NHOM_THIEN_NHIEN)
    so_chuyen = sum(1 for x in chuyen if x["tinh"])
    ds_vung = []
    for v, g in vung.items():
        try:
            lat, lon = float(cp.loc[v, "khach_san_lat"]), float(cp.loc[v, "khach_san_lon"])
        except (KeyError, TypeError, ValueError):
            lat = lon = None
        ds_vung.append(dict(ma=v, ten=g["ten"], so_chuyen=len(g["so_chuyen"]), so_ngay=g["so_ngay"], lat=lat, lon=lon,
                            mien=mien_cua(cp, v)))
    ds_vung.sort(key=lambda x: (-x["so_ngay"], x["ten"]))
    ban_do = [x for x in diem.values() if x["lat"] is not None and x["lon"] is not None]
    ban_do.sort(key=lambda x: -x["so_lan"])
    return dict(
        tat_ca=bool(tat_ca), so_chuyen=so_chuyen, so_ngay=so_ngay_tong, so_diem=len(diem), so_vung=len(vung),
        tong_vung=int(len(cp.index)), km=int(round(km)),
        mien=[dict(ma=m, ten=TEN_MIEN[m], vung=sorted(mien.get(m, [])), da_den=m in mien) for m in ("bac", "trung", "nam")],
        nhom=[dict(ten=k, so=v) for k, v in sorted(nhom.items(), key=lambda x: -x[1])][:6],
        huy_hieu=_huy_hieu(so_chuyen, len(vung), mien, so_di_san, so_tn, int(round(km)), so_ngay_tong, len(diem)),
        vung=ds_vung, diem=ban_do[:TOI_DA_DIEM_BAN_DO], chuyen=chuyen[::-1],
        sap_toi=sum(1 for x in chuyen if x["trang_thai"] in ("sap_di", "chua_dat_ngay")),
        ghi_chu="Tính theo các lịch đã lưu có ngày đi đã qua (app không biết bạn có đi thật hay không); km là số ước "
                "lượng của bộ lập lịch.")

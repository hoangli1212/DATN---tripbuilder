# -*- coding: utf-8 -*-
"""
DAU CHAN CARBON CUA CHUYEN DI (23/11/2026; nhu Google Flights / Rome2Rio ghi CO2 tung phuong an).

He so: "Carbon footprint of travel per kilometer" - Our World in Data, du lieu UK Government DESNZ, Greenhouse gas reporting:
conversion factors 2022 (g CO2e / hanh khach-km; may bay gom anh huong khi thai o do cao; o to / xe may tinh cho 1 xe 1
nguoi ngoi). Day la he so THAM KHAO QUOC TE - xe, ty le lap day, nguon dien o Viet Nam khac -> giao dien ghi ro "uoc luong".
  - chang lien vung / di tu nha / ve nha: may bay (noi dia) hoac xe khach (coach), nhan so nguoi
  - di lai trong vung: taxi = o to (1 xe / 4 khach), xe may (1 xe / 2 nguoi), xe rieng (1 xe / 7 cho); doan di bo = 0
Goi y DI BO (03/12/2026): chang trong ngay 1-2 km dang di xe -> so phut di bo, tien xe va CO2 tiet kiem.
Goi y XANH HON: chang may bay giua 2 vung tren dat lien -> neu di xe khach thi bao nhieu kg, them bao nhieu gio (cung cach
uoc thoi gian xe cua lap_lich_vn.di_chuyen_lien_tinh: 55 km/h > 150 km, + 30 phut).
"""
import math

HE_SO_G = {"may_bay": 245.87, "xe_khach": 27.33, "o_to": 170.48, "xe_may": 113.55, "pha": 18.74, "tau_hoa": 35.49}
NGUON = dict(ten="Our World in Data – UK DESNZ conversion factors 2022",
             url="https://ourworldindata.org/travel-carbon-footprint")
CHO_XE = {"taxi": 4, "xe_may": 2, "xe_rieng": 7}
HE_SO_XE = {"taxi": "o_to", "xe_may": "xe_may", "xe_rieng": "o_to"}
DI_BO_TU_KM, DI_BO_DEN_KM, TOC_DO_DI_BO = 1.0, 2.0, 4.5   # khop lap_lich_vn.DI_BO_TOI_DA_KM / TOC_DO_DI_BO


def _loai_chang(pt):
    pt = str(pt or "").lower()
    if "máy bay" in pt:
        return "may_bay"
    if "tàu hỏa" in pt or "tàu hoả" in pt:
        return "tau_hoa"
    return "xe_khach" if "xe" in pt or "limousine" in pt else "o_to"


def _gio_xe(km):
    return km / (55.0 if km > 150 else 45.0) + 0.5


def dau_chan(lich, ten_dao=()):
    """lich = ket qua dich_vu.ket_qua (dict giao dien). ten_dao: ten hien thi cac vung la dao khong co duong bo (Phu Quoc,
    Con Dao) -> khong goi y xe khach. -> dict(tong_kg, moi_nguoi_kg, phan=[...], chang=[...], goi_y=[...], nguon) hoac None."""
    if not lich or not lich.get("ngay"):
        return None
    n = max(1, int(lich.get("so_nguoi") or 1))
    pt_vung = lich.get("phuong_tien") or "taxi"
    chang, goi_y = [], []
    kg_xa = 0.0
    for nd in lich["ngay"]:
        for k in ("di_chuyen", "ve_nha"):
            c = nd.get(k)
            if not c or not c.get("km"):
                continue
            km = float(c["km"])
            loai = _loai_chang(c.get("phuong_tien"))
            kg = km * HE_SO_G[loai] * n / 1000
            kg_xa += kg
            chang.append(dict(tu=c.get("tu"), den=c.get("den"), km=round(km), loai=loai, kg=round(kg, 1)))
            if loai == "may_bay" and c.get("tu") not in ten_dao and c.get("den") not in ten_dao:
                kg_xe = km * HE_SO_G["xe_khach"] * n / 1000
                goi_y.append(dict(tu=c.get("tu"), den=c.get("den"), kg_may_bay=round(kg, 1), kg_xe_khach=round(kg_xe, 1),
                                  giam_phan_tram=round((1 - kg_xe / kg) * 100), them_gio=round(_gio_xe(km) - 4.5, 1)))
    km_vung = 0.0
    for nd in lich["ngay"]:
        for m in nd.get("muc") or []:
            if "đi bộ" in str(m.get("phuong_tien") or ""):
                continue
            try:
                km_vung += float(m.get("km") or 0)
            except (TypeError, ValueError):
                pass
    so_xe = math.ceil(n / CHO_XE.get(pt_vung, 4))
    kg_vung = km_vung * HE_SO_G[HE_SO_XE.get(pt_vung, "o_to")] * so_xe / 1000
    tong = kg_xa + kg_vung
    # (03/12/2026) GOI Y DI BO: chang trong ngay 1-2 km dang di xe (<= 1 km bo lap lich da cho di bo) -> di bo ~13-27
    # phut, tiet kiem tien xe + CO2 (cung he so xe o tren). Chi goi y - khong doi lich.
    di_bo = []
    for i, nd in enumerate(lich["ngay"]):
        truoc = None
        for m in nd.get("muc") or []:
            pt = str(m.get("phuong_tien") or "").lower()
            try:
                km = float(m.get("km") or 0)
            except (TypeError, ValueError):
                km = 0.0
            if (truoc and DI_BO_TU_KM < km <= DI_BO_DEN_KM and pt and "đi bộ" not in pt and "tàu" not in pt
                    and m.get("loai_nut") == "dia_danh"):
                di_bo.append(dict(ngay=i + 1, tu=truoc, den=m.get("ten"), km=round(km, 1),
                                  phut=round(km / TOC_DO_DI_BO * 60), tien=round(float(m.get("tien_xe") or 0)),
                                  kg=round(km * HE_SO_G[HE_SO_XE.get(pt_vung, "o_to")] * so_xe / 1000, 2)))
            if m.get("ten") and m.get("loai_nut") in ("dia_danh", "an", "xuat_phat", "gui_do"):
                truoc = m.get("ten")
    return dict(tong_kg=round(tong, 1), moi_nguoi_kg=round(tong / n, 1), so_nguoi=n, di_bo=di_bo,
                phan=[dict(ma="di_lai_xa", kg=round(kg_xa, 1)), dict(ma="trong_vung", kg=round(kg_vung, 1),
                                                                     km=round(km_vung), so_xe=so_xe, phuong_tien=pt_vung)],
                chang=chang, goi_y=goi_y, nguon=NGUON, he_so_g_km=HE_SO_G)

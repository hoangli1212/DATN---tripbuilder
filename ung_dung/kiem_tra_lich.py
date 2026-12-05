# -*- coding: utf-8 -*-
"""
BO KIEM TRA LOI THUC TE CUA MOT LICH (tren du lieu cua app), dung cho kich ban thu nguoi dung:
cham lich cua app va lich do nguoi dung chep lai tu cong cu khac bang cung mot thuoc do.
  diem_khong_co   ty le diem khong co trong co so du lieu cua vung (ma = None)
  vuot_ngan_sach  tong chi TINH LAI = phong + an (chi_phi_vn) + ve (gia app) + taxi / tau giua cac diem lien tiep
  sai_gio         luot tham quan bat dau truoc gio mo / ket thuc sau gio dong / roi vao ngay nghi
  khong_kip       khoang trong giua 2 diem lien tiep < thoi gian di chuyen (km duong bo, mo hinh toc do cua app)
  mat_an_toan     thang mua bao (muc mua >= 0,5) ma xep diem phai di tau / bai tam; diem dao roi sau chuyen tau cuoi
  trung_diem      1 diem xep >= 2 lan trong chuyen
"""
import re

import numpy as np

import lap_lich_vn as L


def phut(s):
    m = re.match(r"^\s*(\d{1,2})[:hH.](\d{2})", str(s))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def tu_kq(kq):
    """ket qua lap_tuyen -> [[(ma, ten, bat_dau, ket_thuc)], ...]"""
    return [[(x["ma"], x["ten"], L._phut(x["gio"]), L._phut(x["roi"])) for x in n.get("lich", [])
             if x.get("loai_nut") == "dia_danh" and x.get("roi")] for n in kq.get("ngay", [])]


def kiem_tra(bo, yc, lich, chi_khai_bao=None):
    """lich: [[(ma | None, ten, bat_dau, ket_thuc)], ...] -> dict chi so."""
    co_dinh = bo.chi_phi_co_dinh(yc)
    tong = co_dinh["luu_tru"] + co_dinh["an_uong"]
    n_diem = khong_co = sai_gio = khong_kip = an_toan = 0
    da = {}
    mua_bao = bo.muc_mua(yc.vung, yc.thang) >= L.MUC_MUA_CANH_BAO
    for i, ngay in enumerate(lich):
        thu = (yc.thu_bat_dau + i) % 7
        truoc = None
        for ma, ten, bd, kt in ngay:
            n_diem += 1
            if ma is None:
                khong_co += 1
                truoc = None
                continue
            d = bo.dd[ma]
            da[ma] = da.get(ma, 0) + 1
            tong += bo.ve_nhom(ma, yc)
            kh = bo.khung(ma, thu)
            if bd is not None and kt is not None and (kh is None or bd < kh[0] - 1 or kt > kh[1] + 1):
                sai_gio += 1
            if mua_bao and (ma in bo.tau_km or bo.mua_mua.get(ma, 1.0) <= 0.25 or re.search(L.DI_THUYEN, d["ten"].lower())):
                an_toan += 1
            if ma in bo.tau_km and kt is not None and kt > L.TAU_CUOI:
                an_toan += 1
            if truoc is not None:
                dt = bo.dd[truoc[0]]
                km = float(np.ravel(L.km_duong(dt["lat"], dt["lon"], np.array([d["lat"]]), np.array([d["lon"]])))[0])
                tong += 0.0 if km <= L.DI_BO_TOI_DA_KM else bo.taxi(km, yc.so_nguoi, yc.vung)
                if (ma in bo.tau_km) != (truoc[0] in bo.tau_km):      # ra dao / ve bo; dao -> dao cung chuyen
                    tong += L.GIA_TAU * yc.so_nguoi
                if bd is not None and truoc[1] is not None and bd - truoc[1] < L.BoLapLichVN.phut_di(km) - 1:
                    khong_kip += 1
            truoc = (ma, kt)
    return dict(so_diem=n_diem, diem_khong_co=khong_co / max(n_diem, 1), tong_tinh_lai=round(tong),
                vuot_ngan_sach=int(tong > yc.ngan_sach), sai_gio=sai_gio, khong_kip=khong_kip, mat_an_toan=an_toan,
                trung_diem=sum(c - 1 for c in da.values() if c > 1),
                chi_khai_bao=chi_khai_bao, chi_khai_bao_lech=(None if not chi_khai_bao else round(tong - chi_khai_bao)))

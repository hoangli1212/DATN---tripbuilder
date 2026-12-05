# -*- coding: utf-8 -*-
# """
# G dung de huan luyen / danh gia mo hinh.

# NGAN SACH (do NGUOI DUNG NHAP) LA RANG BUOC KHONG DUOC VUOT:
#   co dinh  = phong (so dem x so phong x gia hang khach san) + an uong (so ngay x so nguoi x muc an)
#   con lai  = ngan sach - co dinh - du phong            (neu < 0 -> bao khong kha thi + goi y ha hang)
#   moi ngay: OR-Tools chon dia diem toi da tong diem thuong voi
#      - chieu THOI GIAN: tham quan + di chuyen, gio mo cua (cho phep cho), nghi trua & nghi toi (break), het gio
#      - chieu CHI PHI (nghin dong): ve x so nguoi + taxi (so xe x cuoc Grab) <= tran chi phi cua ngay
#        (tran ngay = phan con lai / so ngay con lai; tien chua dung chuyen sang ngay sau)
#   Di chuyen: <= 1 km di bo (mien phi), xa hon di taxi (cuoc GrabCar 4 cho, 1 xe / 4 nguoi).

# Phan thuong dia diem v = [a * chuan(diem mo hinh hanh vi) + (1 - a) * chuan(pho bien)] * he_so_so_thich(nhom(v)).
# MO HINH HANH VI (tu 22/10/2026): train/huong1_hanh_vi/mo_hinh_hanh_vi.py - LightGBM LambdaMART 19 dac trung (chuyen tiep, cung
# chuyen, khoang cach, gio, mua, cosine...) hoc tren YFCC + tour + TripAdvisor cho DU 156 dia diem 3 vung
# (train_hanh_vi_ba_vung.py). Neu chua co file mo hinh -> dung LightGBM tour cu (MoHinhTour, chi 60 diem co ma tour).
# TU 26/10/2026 MAC DINH dung mo hinh TOAN QUOC (train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py, 22 dac trung, 13.122 hanh
# trinh 33 vung; 150/156 diem app noi duoc qua ung_dung/anh_xa_toan_quoc.csv). Bien moi truong HANH_VI_TOAN_QUOC=0 -> ban cu.
# HUONG 2 (cau nguoi dung) GIU NGUYEN: do trong boi canh app, mo hinh toan quoc khong hon (results/cosine_app_cau_hinh.md).
# """

import datetime as _dt_mod
import math
import re
import csv
import os
import sys
from dataclasses import dataclass, field, replace

import numpy as np
import pandas as pd
import lightgbm as lgb
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

GOC = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
sys.path[:0] = [os.path.join(GOC, d) for d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]   # script chia theo thu muc

from ms_train_ranker import build_catalog, haversine_vec, fit_ranker_model     # noqa: E402

# ---------------------------------------------------------------- DUONG BO THAT (OSRM / OpenStreetMap)
# thu_thap/osrm_ma_tran.py -> ung_dung/du_lieu_osrm.npz: km duong bo giua moi toa do co dinh (dia diem, khach san, san
# bay / ga, quan an). Cap toa do co trong ma tran -> km duong bo that; con lai (diem bat duong > 1 km: Ba Na (cap treo),
# Cu Lao Cham (dao), dam / vinh; hoac toa do la) -> duong chim bay x HE SO VONG TRUNG VI THEO KHOANG CACH do tu chinh ma
# tran (thay cho 1,3 dat tay). Thoi gian di van theo mo hinh toc do noi thanh (OSRM la toc do duong vang, qua nhanh).
_OSRM = {}


def _nap_osrm():
    if _OSRM:
        return _OSRM
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "du_lieu_osrm.npz")
    _OSRM["co"] = os.path.exists(f)
    if not _OSRM["co"]:
        return _OSRM
    z = np.load(f, allow_pickle=True)
    ok = (z["bat_m"] <= 1000) & np.isfinite(z["km"]).all(1)
    _OSRM["km"] = z["km"]
    _OSRM["vt"] = {(round(float(a), 5), round(float(b), 5)): i for i, (a, b) in enumerate(zip(z["lat"], z["lon"]))
                   if ok[i]}
    lat, lon = z["lat"], z["lon"]
    H = np.vstack([haversine_vec(lat[i], lon[i], lat, lon) for i in range(len(lat))])
    m = ok[:, None] & ok[None, :] & (H > 0.3)
    r, h = z["km"][m] / H[m], H[m]
    _OSRM["moc"] = np.array([2.0, 5.0, 15.0, 40.0])
    _OSRM["he"] = np.array([np.median(r[(h >= a) & (h < b)]) for a, b in
                            zip([0.0, 2.0, 5.0, 15.0, 40.0], [2.0, 5.0, 15.0, 40.0, 1e9])])
    # MA TRAN TOAN QUOC (data_vn/toan_quoc/osrm/<vung>.npz, giua cac dia diem cung vung): toa do -> (vung, chi so)
    _OSRM["tq_vt"], _OSRM["tq_km"] = {}, []
    # UU TIEN ma tran theo DUNG TOA DO APP + khach san vung (thu_thap/osrm_app.py): phu ca diem da sua toa do va chang
    # tu / ve khach san; nap TRUOC nen setdefault ben duoi khong ghi de
    import glob
    for f in sorted(glob.glob(os.path.join(GOC, "data_vn", "toan_quoc", "osrm_app", "*.npz"))):
        z = np.load(f)
        j = len(_OSRM["tq_km"])
        _OSRM["tq_km"].append(z["km"])
        for i, (a, b_, m_) in enumerate(zip(z["lat"], z["lon"], z["bat_m"])):
            if m_ <= 1000:
                _OSRM["tq_vt"].setdefault((round(float(a), 5), round(float(b_), 5)), (j, i))
    f_dd = os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem.csv")
    if os.path.exists(f_dd):
        import glob
        tq = pd.read_csv(f_dd, encoding="utf-8-sig", usecols=["ma_dd", "latitude", "longitude"]).set_index("ma_dd")
        for f in sorted(glob.glob(os.path.join(GOC, "data_vn", "toan_quoc", "osrm", "*.npz"))):
            z = np.load(f)
            j = len(_OSRM["tq_km"])
            _OSRM["tq_km"].append(z["km"])
            for i, (m, b) in enumerate(zip(z["ma_dd"], z["bat_m"])):
                if m >= 0 and b <= 1000 and m in tq.index:
                    x = tq.loc[m]
                    _OSRM["tq_vt"].setdefault((round(float(x.latitude), 5), round(float(x.longitude), 5)), (j, i))
    return _OSRM


def he_so_vong(h):
    o = _nap_osrm()
    if not o.get("co"):
        return np.full_like(np.asarray(h, dtype=float), DUONG_VONG)
    return o["he"][np.searchsorted(o["moc"], np.asarray(h, dtype=float), side="right")]


def km_duong(lat_a, lon_a, lat_b, lon_b):
    """km DUONG BO tu (lat_a, lon_a) toi (cac) diem b; cung dang voi haversine_vec."""
    h = np.asarray(haversine_vec(lat_a, lon_a, lat_b, lon_b), dtype=float)
    out = h * he_so_vong(h)
    o = _nap_osrm()
    if not o.get("co"):
        return out
    ka = (round(float(lat_a), 5), round(float(lon_a), 5))
    ia = o["vt"].get(ka)
    ta = o["tq_vt"].get(ka) if ia is None else None     # 3 vung giu ma tran cu (ket qua da danh gia khong doi)
    if ia is None and ta is None:
        return out
    lb, ob = np.atleast_1d(np.asarray(lat_b, dtype=float)), np.atleast_1d(np.asarray(lon_b, dtype=float))
    flat = np.array(out, dtype=float).reshape(-1)
    for j, (a, b) in enumerate(zip(lb, ob)):
        kb = (round(float(a), 5), round(float(b), 5))
        ib = o["vt"].get(kb) if ia is not None else None
        if ib is not None:
            flat[j] = o["km"][ia, ib]
            continue
        tb = o["tq_vt"].get(kb) if ta is not None else None
        if tb is not None and tb[0] == ta[0] and np.isfinite(o["tq_km"][ta[0]][ta[1], tb[1]]):
            flat[j] = o["tq_km"][ta[0]][ta[1], tb[1]]
    return flat.reshape(np.shape(out))
from tb_chuoi import StatsChuoi                                                # noqa: E402
from tb_lich_trinh import mau, thuong_lgbm_nhieu_buoc, chuan                    # noqa: E402
from tb_train import tach_mau                                                  # noqa: E402
from tb_v2 import du_lieu_huan_luyen                                           # noqa: E402
from tour_train import chia_theo_nhom                                          # noqa: E402
from vn_train import doc_vn                                                    # noqa: E402

DUONG_VONG = 1.3                  # chi con dung khi KHONG co du_lieu_osrm.npz (xem km_duong)
DI_BO_TOI_DA_KM = 1.0
TOC_DO_DI_BO = 4.5
HE_SO_SO_THICH = {0: 0.2, 1: 1.0, 2: 2.5}
TRONG_SO_COSINE = 0.5             # huong 2: trong so do tuong dong cosine voi cau nguoi dung (khi co)
ALPHA = 0.75                      # chon tren validation trong tour_lich_trinh.py (5/5 seed chon 0.75)
DU_PHONG = 0.05                   # giu lai 5% ngan sach phong phat sinh
NHOM = ["Di tích lịch sử", "Bảo tàng & nghệ thuật", "Đền, chùa & nhà thờ", "Chợ & mua sắm",
        "Công viên, hồ & cảnh quan", "Quảng trường, phố & công trình", "Thiên nhiên", "Vui chơi giải trí"]
HANG_KS = {"tiet_kiem": "Tiết kiệm", "3sao": "3 sao", "4_5sao": "4–5 sao"}
MUC_AN = {"tiet_kiem": "Bình dân", "trung_binh": "Trung bình", "cao": "Nhà hàng"}
TEN_THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
THU = {"T2": 0, "T3": 1, "T4": 2, "T5": 3, "T6": 4, "T7": 5, "CN": 6}
BUA = {"trua": dict(ten="Ăn trưa", som=11 * 60, muon=14 * 60, phut=60, ty_le=0.35),
       "toi": dict(ten="Ăn tối", som=18 * 60, muon=20 * 60 + 30, phut=75, ty_le=0.40)}
# TOC DO (11/2026): lap lai ngay da duoc GIAO SAN tap diem (chia lai / gom cum) la bai toan nho -> gioi han ngan hon;
# bai toan nhieu xe "chia lai" ~15 diem; chi lap lai khi uoc tinh giam >= 3 % km (truoc: luon lap lai, ~70 % bi bo)
SOLVER_MS_GIAO = int(os.environ.get("SOLVER_MS_GIAO", "250"))
CHIA_LAI_MS = int(os.environ.get("CHIA_LAI_MS", "300"))
NGUONG_CHIA_LAI = float(os.environ.get("NGUONG_CHIA_LAI", "0.97"))
SOLVER_MS = 500                   # CHON TREN TAP B (results/toi_uu_bo_giai.md): GLS hoi tu truoc 500 ms - 500 / 1000 / 1500
                                  # / 3000 ms cho CUNG loi giai; 500 ms nhanh hon 2,7 lan
CHIEN_LUOC_DAU = "PARALLEL_CHEAPEST_INSERTION"   # chon tren B: tong thuong +0,06 (KTC 95% > 0) so voi PATH_CHEAPEST_ARC
META = "GUIDED_LOCAL_SEARCH"      # chon tren B: hon SIMULATED_ANNEALING (giong tour 0,540 / 0,522), TABU (thuong -0,022)
# > 0: dung OR-Tools sau N loi giai (TAT DINH) thay vi theo thoi gian. Ung dung giu 0 (500 ms): chay 1 minh da cho cung lich
# (10/10 yeu cau lap lai giong het), nhanh gap ~3,5 lan N = 150 ma thuong ngang (98,93 / 99,00). Lech chi khi NHIEU tien
# trinh chay song song (tranh CPU) -> script DANH GIA dat bien moi truong SO_LOI_GIAI=150 de so lieu tai lap (11/2026).
SO_LOI_GIAI = int(os.environ.get("SO_LOI_GIAI", "0"))
HE_SO_NGOAI_CUM = 0.5              # gom cum mem: diem ngoai cum cua ngay x 0,5 thuong (quy uoc, thu nghiem 11/2026)
# CHE DO THUC TE (22/10/2026) - xem train/danh_gia_app/danh_gia_thuc_te.py
W_HANH_VI = 0.5                    # thuong = W * diem mo hinh hanh vi + (1 - W) * muc noi tieng (log so nguoi / doan ghe)
# CHAM DIEM DONG (lap lich tuan tu): sau khi giai 1 ngay, cham lai diem mo hinh hanh vi theo NGU CANH LICH vua lap (diem o
# vi tri j: tien to = j diem truoc no; diem chua chon: "diem tiep theo" sau ca lich), tron voi diem tinh theo LAM_DONG,
# giai lai OR-Tools (giu moi rang buoc); lap SO_VONG_DONG lan. 0 = tat (nhu cu). Chon tren B: train/danh_gia_app/
# danh_gia_toan_quoc_app.py --vong --lam (results/lap_lich_tuan_tu.md)
SO_VONG_DONG = 0
LAM_DONG = 0.5
HE_SO_KHONG_TOUR = 0.25          # diem chua tung co trong lich trinh tour nao (chi anh YFCC chup khi di qua)
HE_SO_DIEM_PHU = 0.35             # diem chua tung co ai ghe (YFCC + tour) -> giam thuong (tranh "lap cho")
MU_THOI_LUONG = 0.5               # CHON TREN B (luoi 3x3 voi PHAT_DIEM_THEM, results/luoi_phat_thoi_luong.md); thuong x (phut / 60) ^ mu: diem lon ton thoi gian (Ba Na, Dai Noi) khong thua
                                  # 6 diem le 15 phut
# SU KIEN THEO AM LICH (am_lich.py): dem 14 am lich hang thang pho co Hoi An tat den dien, chi thap den long, tha hoa dang
# song Hoai (madmonkeyhostels.com, vinwonders.com, vnexpress.net "Cao cao den long Hoi An") -> de danh pho co cho dem do
DI_THUYEN = r"(cù lao|(?<!bán )đảo|lặn biển|câu mực)"
# DAO NHO / TOUR VINH phai di thuyen nhung ten khong co "dao" (Hon Kho, Hon Mot, Hon Mat...; them 11/2026). Tru cac "Hon"
# tren dat lien: Hon Chen (den, Hue), Hon Chong, Hon Dat Bai Xep, Hon Ba (nui, Khanh Hoa), Hon La (cang). CHI ap khi du bao
# bien dong hoac MUA BAO mien Trung (mua_bao) - khong chan tour vinh Ha Long / dao nho mien Bac mua he.
HON_DI_THUYEN = r"^hòn (?!chén|chồng|đất|bà$|la$)|^vịnh (nha trang|vĩnh hy)"
# DIEM PHAI DI TAU / CA NO (xu_ly/diem_can_tau.py: tuyen OSRM co pha, hoac toa do cach duong bo > 1 km va Wikidata / ten la
# dao) - vd Hon Mun, Binh Ba (Nha Trang), cac hon quanh Phu Quoc, Con Dao. Chang cham diem nay = duong bo toi bo + tau.
TOC_DO_TAU = 20.0                 # km/h, tau / ca no ra dao (Hon Mun ~20-30 phut tu cang Cau Da - vinwonders.com)
CHO_TAU_PHUT = 20                 # cho ghep khach / len xuong tau moi luot (tau thuong doi du nguoi moi chay)
GIA_TAU = 300_000                 # d/nguoi/luot, MUC CAO: ca no Cau Da - Hon Mun ~300.000 (tau 250.000) - vinwonders.com
#                                   (Binh Ba: ca no 100.000, tau go 25.000-40.000 - vnexpress.net) -> khong vuot ngan sach
CHI_KHACH_VIET = {"Đảo Bình Ba": "đảo quân sự, khách nước ngoài không được lên đảo (vnexpress.net, 12/4/2022)"}
TAU_CUOI = 16 * 60                # tau ve dat lien chuyen cuoi ~16:00-16:30 (Binh Ba - vnexpress.net): roi dao truoc 16:00   # 'Ban dao Son Tra' di duong bo -> khong tinh
# NGAY DU BAO MUA TO (muc mua >= MUC_MUA_CANH_BAO): KHONG xep tam bien / ra dao / di thuyen tren song, dam, rung dua (an toan,
# trai nghiem); diem NGOAI TROI khac x HE_SO_NGOAI_TROI_MUA theo muc mua; diem TRONG NHA duoc mien loc 'diem yeu'
DI_NUOC = r"(^sông |thuyền|^phá |^đầm |rừng dừa)"
NHOM_NGOAI_TROI = ("Thiên nhiên", "Công viên, hồ & cảnh quan", "Quảng trường, phố & công trình", "Di tích lịch sử")
NHOM_SO_MUA = ("Thiên nhiên", "Công viên, hồ & cảnh quan", "Vui chơi giải trí")   # tranh GIO MUA (du bao tung gio);
# di tich / pho van di duoc. "Vui chơi giải trí" them 13/11/2026: khu du lich suoi, cong vien nuoc, VinWonders chu yeu ngoai
# troi (truoc: Suoi Tranh van xep dung gio du bao mua). Chi tac dung khi co du bao tung gio (<= HAN_GIO_MUA ngay).
#                                  khi mua (mai che, o; tour van chay) -> chi giam uu tien theo muc mua ca ngay
HE_SO_NGOAI_TROI_MUA = 0.6        # = he so mua cua nui / deo trong dieu_chinh_dia_diem.csv   # diem phai di thuyen ra bien -> bo khi du bao bien dong (thoi_tiet.py)
SU_KIEN_AM = {"Phố cổ Hội An": (14, "Đêm phố cổ (14 âm lịch): tắt đèn điện, chỉ thắp đèn lồng, thả hoa đăng sông Hoài")}
HE_SO_NGAY_KHONG_SU_KIEN = 0.5    # vd cau Rong ngay thuong (khong phun lua) -> thuong x 0,5
THANG_MUA_MUA = (9, 10, 11, 12)   # CHI DUNG KHI THIEU khi_hau_thang.csv; co du lieu -> muc_mua(vung, thang) lien tuc
# KHI HAU THAT (thu_thap/khi_hau_open_meteo.py -> khi_hau_thang.csv; Open-Meteo / ERA5 2015-2024):
#   muc_mua = ty le ngay mua to (>= 20 mm) cua thang / thang mua nhieu nhat cua vung (0..1) -> he so mua_mua cua dia diem
#   ap theo MUC (thang 10 ap du, thang 9 ~ 1/3, thang 1 ~ 1/4) thay cho tap thang co dinh
#   nang nong: ty le ngay Tmax >= 35 C (dinh nghia nang nong cua TT Du bao KTTV quoc gia) >= NGUONG_NANG_NONG
NGUONG_NANG_NONG = 0.10           # >= 10% so ngay (~3 ngay / thang) nang nong -> tranh trua ngoai troi (quy uoc)
MUC_MUA_CANH_BAO = 0.5            # muc_mua >= 0,5 -> canh bao mua mua bao (thang 10-12); 0,25-0,5 -> luu y nhe
# NGUONG TUYET DOI (sua 11/2026): muc_mua = p_mua / max(p_mua thang mua nhat cua vung, P_MUA_THAM_CHIEU). Truoc chi chia
# cho thang mua nhat CUA VUNG -> vung kho (Phan Thiet: thang mua nhat chi 5 % so ngay mua to) bi coi la "dinh mua mua"
# ngang Hue (24 %) va bi chan tam bien. 0,15 ~ 4-5 ngay mua to / thang (quy uoc, khong chon tren du lieu danh gia).
P_MUA_THAM_CHIEU = 0.15
# THANG HOP DI BIEN (goi y vung / tim theo cau / lich): khong vao mua mua (muc_mua < MUC_MUA_CANH_BAO) va trua du am de
# tam (tmax TB thang >= 27 C; Ha Long / Cat Ba thang 11-3 ~17-26 C: hop ngam vinh hon tam bien). Quy uoc.
TMAX_TAM_BIEN = 27.0
# mua mua bao, CHUA co du bao: the "bien" (bai bien, dao) / "nui" cua diem toan quoc chua co he so rieng trong
# dieu_chinh_dia_diem.csv (chi 3 vung goc co) -> he so mua mac dinh (truoc = 1,0: mua bao khong anh huong bien o 29 vung)
HE_SO_BIEN_MUA_MUA = 0.4
# luat an toan "bien thuong dong, khong nen tam" khi mua mua bao: moi bai bien (truoc chi ten bat dau "biển / bãi biển /
# bãi tắm" -> Bai Ky Co, Bai Xep, Soi Beach lot qua)
BAI_BIEN_AN_TOAN = r"^(biển|bãi)\b|\bbeach\b"
HE_SO_TRONG_NHA_MUA_MUA = 1.3     # bao tang (trong nha) uu tien hon trong mua mua
DIEM_THEM_TOI_DA = 2              # gioi han so diem / ngay la MEM: duoc them toi da 2 diem neu con thoi gian ...
PHAT_DIEM_THEM = 0.5              # CHON TREN B (luoi 3x3) ... diem thu 5, 6 bi phat 0,5 (thang thuong: diem tot nhat ngay = 1) -> chi them diem du gia tri
MOT_LOAI_MOI_NGAY = {"chợ đêm": r"chợ đêm", "bãi biển": r"^(biển|bãi biển|bãi tắm)\b", "chợ": r"^chợ (?!đêm)"}   # toi da 1 / ngay
TU_DO_PHUT = 45                   # khoang trong >= 45 phut -> danh dau "thoi gian tu do" tren lich
# PHUONG TIEN (uoc luong tu trang cho thue, tra cuu 10/2026 - kiem tra lai truoc khi di):
THUE_XE_MAY = 130_000             # dong / xe / ngay: Da Nang 100-150k (muaban.net bang gia Hai Chau T9/2026), Hue 120-150k
XANG_XE_MAY_KM = 600              # dong / km / xe (khoang 2 l / 100 km)
NGUOI_MOI_XE_MAY = 2
XE_RIENG_NGAY = 500_000           # dong / xe 4 cho / ngay toi thieu: Da Nang - Hoi An khu hoi 500k, - Ba Na 550k
XE_BUYT_DN_HA = (20_000, 35_000, "5:45–18:00")   # xe buyt lien tinh Da Nang - Hoi An (tuyen LK02): 20-35 nghin / nguoi
                                  # / luot, 15-30 phut / chuyen (sunparadiseland.com 2025; sggp.org.vn; baomoi.com)
XE_RIENG_KM = 9_000               # dong / km (tuyen dai ~10.000 d / km) -> chi phi ngay = max(toi thieu, km x gia km)
HE_SO_XE_7_CHO = 1.15             # xe 7 cho (5-7 nguoi): 650k so voi 550k
TEN_PHUONG_TIEN = {"taxi": "taxi", "xe_may": "xe máy", "xe_rieng": "xe riêng"}
# KHU LUU TRU: vung rong co 2 khu o (Da Nang - Hoi An cach ~30 km). Toa do khu: khach san trong chi_phi_vn.csv
# (None) hoac TOA DO DIA DIEM co ten nay trong du lieu (khong tu dat toa do)
KHU_O = {"da_nang_hoi_an": [("Đà Nẵng", None), ("Hội An", "Phố cổ Hội An")]}
# DIEM DEN / VE (toa do cong trinh giao thong): (ten, lat, lon, phut tu luc den toi luc ra khoi (lay hanh ly),
# phut can co mat truoc gio di)
DIEM_DEN_VE = {"san_bay_da_nang": ("Sân bay Đà Nẵng", 16.0544, 108.2022, 30, 90),
               "ga_da_nang": ("Ga Đà Nẵng", 16.0717, 108.2096, 10, 30),
               "san_bay_phu_bai": ("Sân bay Phú Bài (Huế)", 16.4015, 107.7026, 30, 90),
               "ga_hue": ("Ga Huế", 16.4567, 107.5786, 10, 30)}
XA_TRUNG_TAM_KM = 15              # diem cach khach san trung tam vung > 15 km: it taxi quay dau -> chang DON tinh nhu
                                  # xe chay tu trung tam ra (cuoc GrabCar theo km) - uoc luong, chua co nguon phi cho
# THE dia diem theo TEN (de "thich bien" / "khong thich leo nui" khong anh huong ca nhom Thien nhien); kiem 'nui' truoc
THE_DIA_DIEM = (("nui", r"(núi|đèo|bán đảo|vườn quốc gia|bà nà|ngũ hành sơn|đồi |hải vân|bạch mã|thần tài)"),
                ("bien", r"(biển(?! mây)|bãi |vịnh|cù lao|đảo|lặn|\bbeach\b)"))   # "biển mây" (Sa Pa) khong phai bien
DOC_BAC = ("Lăng Khải Định", "Ngũ Hành Sơn")      # nhieu bac thang / leo doc -> giam uu tien khi di thong tha
# (03/12/2026) bang co nguon data_vn/toan_quoc/doc_bac.csv (ten, vung, muc nhieu|vua, ghi_chu, ho_tro, nguon) thay DOC_BAC
# (tuple tren chi con du phong khi thieu tep). Nhip thong tha: muc "nhieu" (>= ~300 bac / leo lau) x0,5, "vua" x0,75.
HE_SO_DOC_BAC = {"nhieu": 0.5, "vua": 0.75}
_DOC_BAC = {}
# (04/12/2026) xe lan: the wheelchair cua OSM (ung_dung/xe_lan_osm.csv, thu_thap/xe_lan_osm.py) + bang leo bac
HE_SO_XE_LAN = {"yes": 1.1, "limited": 0.7, "no": 0.15, "doc_nhieu": 0.2, "doc_vua": 0.5}
_XE_LAN = {}


def xe_lan_bang():
    """(ten, vung) -> dict(muc yes | limited | no, osm, ten_osm) (doc 1 lan)."""
    if "b" not in _XE_LAN:
        f = os.path.join(GOC, "ung_dung", "xe_lan_osm.csv")
        b = {}
        try:
            with open(f, encoding="utf-8-sig", newline="") as t:
                for r in csv.DictReader(t):
                    b[(r["ten"], r["vung"])] = dict(muc=r["xe_lan"], osm=r["osm"], ten_osm=r.get("ten_osm") or "")
        except FileNotFoundError:
            pass
        _XE_LAN["b"] = b
    return _XE_LAN["b"]


def muc_xe_lan(ten, vung):
    """-> (khoa HE_SO_XE_LAN, nguon "osm" | "doc_bac") | (None, None) khi chua co du lieu."""
    x = xe_lan_bang().get((ten, vung))
    if x:
        return x["muc"], "osm"
    d = doc_bac().get(ten)
    if d and d.get("vung") in ("", vung):
        return ("doc_nhieu" if d["muc"] == "nhieu" else "doc_vua"), "doc_bac"
    return None, None


def doc_bac():
    """ten diem -> dict(muc, ghi_chu, ho_tro, nguon) (doc 1 lan)."""
    if "b" not in _DOC_BAC:
        f = os.path.join(GOC, "data_vn", "toan_quoc", "doc_bac.csv")
        try:
            with open(f, encoding="utf-8-sig", newline="") as t:
                _DOC_BAC["b"] = {r["ten"]: {k: (r.get(k) or "").strip() for k in ("vung", "muc", "ghi_chu", "ho_tro", "nguon")}
                                 for r in csv.DictReader(t) if r.get("ten")}
        except FileNotFoundError:
            _DOC_BAC["b"] = {t: dict(vung="", muc="nhieu", ghi_chu="nhiều bậc thang / dốc", ho_tro="", nguon="")
                             for t in DOC_BAC}
    return _DOC_BAC["b"]
NGUONG_GIA_TRI = 0.55             # diem CHUA TUNG CO TRONG TOUR va thuong < 55% diem thu 10 cua VUNG -> khong xep
                                  # (chi goi y lap khoang trong); ap cho moi diem thi lam hut diem phai di (tap B)
BIEN_TRANH = (10 * 60, 15 * 60)   # bai bien: tam sang som hoac chieu, khong xep cham 10:00-15:00
GUI_DO_PHUT = 20                  # ghe khach san gui hanh ly (ngay den / ngay doi khu khi di taxi, xe may)
# diem ngoai troi rong, it bong mat: thang nang (4-8) KHONG xep tham quan de vao 11:00-14:00
TRANH_NANG_TRUA = ("Thánh địa Mỹ Sơn", "Lăng Khải Định", "Lăng Tự Đức", "Lăng Minh Mạng", "Lăng Gia Long",
                   "Đại Nội – Kinh thành Huế")
CO_XE_TUYEN = ("Sun World Bà Nà Hills",)  # co dich vu xe tuyen Da Nang <-> Ba Na (Grab) -> khong tinh xe ra don
# DO HOP NHAU TRONG NGAY (train/huong1_hanh_vi/hoc_cung_ngay.py, NPMI cung ngay tu 614 ngay tour + 451 ngay YFCC):
# noi 2 diem i -> j trong ngay bi PHAT W_CUNG_NGAY x (1 - s(i, j)) (cung thang do voi thuong diem, toi da 1)
W_CUNG_NGAY = 0.3                 # chon tren tap B (chia A / B / C can so ngay): 0,3 > 0,45 > 0,6 ve giong tour (co y nghia)
SO_DIEM_XUAT_PHAT = 10            # dau ngay: trung binh diem hanh vi khi xuat phat tu 10 diem pho bien nhat
W_VUOT_KM = 0.01                  # moi km VUOT tran km / ngay (hoc tu tour) bi phat 0,01 (thang thuong 1e6); chon tren tap B
# W_KM: 0,001 -> 0,003 (11/2026, train/danh_gia_app/so_sanh_chien_luoc_ngay.py: chon tren B theo quy tac dat truoc,
# C: -6,8 km/ngay [-9,5; -4,5]*, phu phai di -0,008*, giong tour / diem / ngay khong doi - results/chien_luoc_ngay.md)
W_KM_IT_DI = 0.01                 # tuy chon "it di chuyen": B (so_sanh_chien_luoc_ngay.py) km ca ngay 98 -> 67, -0,2 diem / ngay
TY_LE_DIEM_IT_DI = 0.75           # ... nhung khong cat qua 1/4 so diem cua lich thuong
W_KM = 0.003                      # phat theo km moi chang (thang thuong 1e6): nho, chu yeu SAP THU TU tranh zic zac;
                                  # muc 0,005-0,01 lam giam phu diem phai di tren tap B (75% so voi 80%) nen khong dung
NGUONG_BU = 0.3                   # diem co thuong < 30% diem tot nhat chi duoc bu mot phan (khong thanh diem "lap cho")
THANG_NANG = (4, 5, 6, 7, 8)      # CHI DUNG KHI THIEU khi_hau_thang.csv (xem nang_nong)
LAP_TRONG_PHUT = 120              # khoang trong >= 2 gio -> goi y diem gan do (khong bat buoc, ghi ro gia)
SUC_CHUA_NGAY = 3                 # chia ngay tuyen nhieu vung: vung co n diem nhan toi da ceil(n / 3) ngay
QUAN_XA_KM = 6.0                  # quan goi y xa nhat (truoc 12 km: lang tam Hue -> quan cach 9 km giua buoi trua)
QUAN_OSM_KM = 1.5                 # quan OSM (chua ra soat): chi goi y khi rat gan, khong thi "an tai khu tham quan"
CA_PHE_KM = 1.0                   # 02/12/2026: ca phe noi tieng goi y duoi 1 diem trong lich (di bo / chay xe ngan)
CA_PHE_TOI_DA_NGAY = 2            # toi da 2 dong ca phe / ngay -> dong thoi gian van gon (DESIGN.md: lo trinh la trung tam)
NHOM_TRONG_NHA = ("Bảo tàng & nghệ thuật", "Chợ & mua sắm")
# xe rieng Da Nang <-> Hue: ghe tren duong (thu tu tu Da Nang ra Hue)
TREN_DUONG_DN_HUE = ("Đèo Hải Vân", "Vịnh Lăng Cô")
HE_SO_KHAC_KHU = 0.2              # diem gan khach san khu KIA hon -> thuong x 0,2 (van chon duoc neu rat dang di)
TRON_NGAY_PHUT = 300              # diem >= 300 phut (Ba Na, Cu Lao Cham, Bach Ma) = di TRON NGAY, an trua trong khu
HE_SO_TRAN_NGAY = 2.0             # 1 ngay duoc chi toi 2 x muc trung binh con lai (ngay di Ba Na ve dat); TONG chuyen
                                  # van khong vuot ngan sach vi tien da chi tru dan sau moi ngay


@dataclass
class YeuCauVN:
    vung: str = "ha_noi"
    so_ngay: int = 3
    so_dem: int = 2
    so_nguoi: int = 1
    ngan_sach: float = 8_000_000          # TONG ngan sach (dong) do nguoi dung nhap
    hang_ks: str = "3sao"
    muc_an: str = "trung_binh"
    so_thich: dict = field(default_factory=dict)       # nhom -> 0 (khong thich) / 1 / 2 (rat thich)
    thu_bat_dau: int = 0
    ngay_bat_dau: str = ""                              # "YYYY-MM-DD" (neu biet) -> su kien theo AM LICH
    gio_bat_dau: int = 8 * 60
    gio_ket_thuc: int = 22 * 60                       # hoat dong buoi toi (cau Rong phun lua 21:00) ket thuc ~22:00
    bat_buoc: list = field(default_factory=list)       # chi so dia diem
    # (20/11/2026) diem NGUOI DUNG THAT SU CHON trong bat_buoc. Sau "Bo" / "Doi" app GHIM moi diem con lai (bat_buoc) de lich
    # it xao tron -> truoc day ca lich hien "Ban chon bat buoc ghe" va "khong di chua nua" khong bo duoc diem bi ghim.
    # None = nhu cu (moi diem bat_buoc la nguoi dung chon) -> script danh gia / Kham pha khong doi.
    nguoi_chon: list = None
    # (23/11/2026) diem NGUOI DUNG CHU DONG THEM ("thêm Thác Bản Giốc") nhung khong vua tran tien ngay (diem xa, taxi
    # 86 km moi chieu) -> CHO VUOT ngan sach dung bang tien toi diem do (tien_toi_diem): ngay xep diem duoc cong them,
    # tong chuyen co the vuot ngan sach - giao dien / tro ly bao ro so tien vuot. Rong = khong bao gio vuot (nhu cu).
    vuot_ngan_sach: list = field(default_factory=list)
    tranh: list = field(default_factory=list)
    toi_da_diem: int = 6
    gom_tu_dong: bool = True                            # gom ca diem bo sung tu du lieu tour (thong tin uoc luong)
    diem_cau: dict = field(default_factory=dict)       # HUONG 2: chi so dia diem -> cosine(cau nguoi dung, tai lieu)
    thang: int = 0                                      # thang khoi hanh (1-12, 0 = khong biet) -> dac trung mua
    phuong_tien: str = "taxi"                           # taxi | xe_may (thue tu lai) | xe_rieng (xe + tai xe theo ngay)
    khach: str = "viet"                                 # viet | quoc_te -> gia ve (pho co Hoi An, My Son khac gia)
    so_tre_em: int = 0                                  # tre 6-11 tuoi (nam trong so_nguoi) -> gia ve tre em neu co nguon
    so_tre_nho: int = 0                                 # tre duoi 6 tuoi (nam trong so_nguoi)
    the: dict = field(default_factory=dict)             # the dia diem -> 0 / 1 / 2 (vd {"bien": 2, "nui": 0})
    am_thuc: bool = False                               # thich am thuc -> uu tien quan ngon (khong day lich vao cho)
    thong_tha: bool = False                             # di cung nguoi gia / tre nho: khong them diem, giam noi leo doc
    it_di_chuyen: bool = False                          # NGUOI DUNG CHON "di thong tha, it di chuyen" -> lap.: phuong an it km
                                                        # nhat (phat km manh / gom cum); C: -24 km / ngay, -0,4 diem / ngay
                                                        # - results/chien_luoc_ngay.md
    ca_nhan: dict = field(default_factory=dict)         # HANH VI trong app (ca_nhan_hoa.HoSo.he_so): chi so -> he so
    ca_nhan_ly_do: dict = field(default_factory=dict)   # chi so -> "giong X ban da thich"
    noi_den: str = ""                                   # khoa DIEM_DEN_VE ("" = khong tinh ngay den)
    gio_den: int = 0                                    # phut trong ngay, gio may bay / tau DEN
    noi_ve: str = ""
    gio_ve: int = 0                                     # phut trong ngay, gio may bay / tau DI ngay cuoi
    # (21/11/2026) DI TU NHA / VE NHA: ma vung NOI DI ("" = khong tinh, nhu truoc). lap_tuyen tinh chang di + ve bang
    # di_chuyen_lien_tinh (chuyen co nguon neu quan tri da nhap), tru vao ngan sach, doi gio ngay dau / ngay cuoi.
    noi_di: str = ""
    # (03/12/2026) PHUOT / TU CHAY XE MAY cua minh giua cac tinh (phuong_tien xe_may): chang lien vung = tien XANG (khong
    # phai ve xe khach), khong tinh tien thue xe theo ngay. False = thue xe may tai cho nhu truoc.
    xe_may_tu_chay: bool = False
    # (04/12/2026) DI XE LAN: giam manh uu tien diem OSM ghi wheelchair=no / bang leo bac "nhieu" (khong loai han -
    # nguoi dung van "thêm" duoc), uu tien nhe diem OSM ghi yes; canh bao so diem chua co du lieu.
    xe_lan: bool = False
    gio_bd_ngay_dau: int = 0                            # (noi bo) phut trong ngay toi noi + nhan phong ngay dau; 0 = khong
    gio_kt_ngay_cuoi: int = 0                           # (noi bo) phut phai roi diem den ngay cuoi de ve nha; 0 = khong
    # (22/11/2026) KEO THA: [[chi so diem theo THU TU mong muon] cho tung ngay] do nguoi dung sap xep. Co -> moi ngay CHI
    # xep dung tap diem do (bat buoc), giu thu tu (rang buoc thoi gian OR-Tools), khong dung cac chien luoc chia ngay khac.
    phan_ngay: list = None
    giu_thu_tu: bool = True                             # keo tha: False -> chi giu NGAY, bo toi uu tu sap thu tu
    solver_ms: int = SOLVER_MS


def _phut(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _dong_ho(phut):
    phut = int(round(phut))
    return f"{phut // 60:02d}:{phut % 60:02d}"


def _gio_phut(phut):
    """95 -> '1 giờ 35 phút'; 40 -> '40 phút'."""
    phut = int(round(float(phut)))
    g, p_ = divmod(phut, 60)
    return (f"{g} giờ" if g else "") + (" " if g and p_ else "") + (f"{p_} phút" if p_ or not g else "")


def _so_tien(x):
    return f"{int(round(x / 1000.0)) * 1000:,}".replace(",", ".") + " đ"


def _trieu(x):
    """5500000 -> '5,5 triệu'."""
    return f"{x / 1e6:,.1f}".rstrip("0").rstrip(".").replace(".", ",") + " triệu"


def goi_y_sua_ngan_sach(yc, co_dinh_theo, cho_doi_ngay=True):
    """SUA NHANH KHI NGAN SACH KHONG DU (27/11/2026): cac phuong an MOT LAN BAM, moi phuong an DA KIEM kha thi
    (chi phi co dinh + du phong <= ngan sach) -> list dict(kieu, nhan, ... tham so de lap lai):
      ngan_sach  tang ngan sach len muc toi thieu (co dinh / (1 - du phong)) + 25 % cho ve va di lai, lam tron 0,5 trieu
      hang       giu ngan sach, ha hang khach san (giu muc an neu du; khong du thi ha ca muc an) - phuong an thoai mai nhat
      so_ngay    giu ngan sach, bot so ngay (so ngay lon nhat vua tien; chuyen 1 vung)
    co_dinh_theo(hang, an, so_ngay) -> luu tru + an uong (+ di lai lien tinh) cua phuong an."""
    ns, du = float(yc.ngan_sach), DU_PHONG * float(yc.ngan_sach)
    out = []
    can = co_dinh_theo(yc.hang_ks, yc.muc_an, yc.so_ngay) / (1 - DU_PHONG)
    moi = math.ceil(can * 1.25 / 5e5) * 5e5
    out.append(dict(kieu="ngan_sach", ngan_sach=moi, nhan=f"Tăng ngân sách lên {_trieu(moi)}",
                    phu=f"đủ ở + ăn như đã chọn, còn tiền cho vé và đi lại (tối thiểu {_trieu(math.ceil(can / 1e5) * 1e5)})"))
    hang = list(HANG_KS)                                  # tiet_kiem < 3sao < 4_5sao
    an = list(MUC_AN)
    ung = [(h, yc.muc_an) for h in reversed(hang[:hang.index(yc.hang_ks)])] + \
          [(h, a) for a in reversed(an[:an.index(yc.muc_an)]) for h in reversed(hang[:hang.index(yc.hang_ks) + 1])]
    for h, a in ung:
        if co_dinh_theo(h, a, yc.so_ngay) + du <= ns:
            out.append(dict(kieu="hang", hang=h, an=a,
                            nhan=f"Giữ {_trieu(ns)}: khách sạn {HANG_KS[h].lower()}"
                                 + (f", ăn {MUC_AN[a].lower()}" if a != yc.muc_an else ""),
                            phu="ít tiền cho vé – lịch ưu tiên điểm miễn phí"))
            break
    if cho_doi_ngay:
        for n in range(int(yc.so_ngay) - 1, 0, -1):
            if co_dinh_theo(yc.hang_ks, yc.muc_an, n) + du <= ns:
                out.append(dict(kieu="so_ngay", so_ngay=n, nhan=f"Giữ {_trieu(ns)}: rút còn {n} ngày",
                                phu="đi trong ngày, không ở lại đêm" if n == 1 else f"{n - 1} đêm"))
                break
    return out


class MoHinhTour:
    """LightGBM xep hang diem tiep theo, hoc tren du lieu lich trinh tour (train + test cua cach chia nhom seed 0;
    early stopping tren validation). Luu models/ranker_tour_vn.txt de lan sau khong phai huan luyen lai."""

    def __init__(self):
        df, _ = doc_vn("tour_vn")
        N = pd.read_csv(os.path.join(GOC, "du_lieu_train", "tour_vn", "tour_vn-ngay.csv"), encoding="utf-8-sig")
        goc, con = chia_theo_nhom(df, N.set_index("trail_id")["nhom_tour"], 0)
        tr = pd.concat([goc["train"], goc["test"]])
        goc_app = {"train": tr, "validation": goc["validation"]}
        con_app = {"train": tach_mau(tr), "validation": con["validation"]}
        f = os.path.join(GOC, "models", "ranker_tour_vn.txt")
        if os.path.exists(f):
            self.cat = build_catalog(tr)
            self.st = StatsChuoi(tr, self.cat, chuoi=True, top_n=80, extra=True)
            self.model = lgb.Booster(model_file=f)
        else:
            data = du_lieu_huan_luyen(goc_app, con_app, 0, chuoi=True)
            m = fit_ranker_model(data, 0)
            os.makedirs(os.path.dirname(f), exist_ok=True)
            m.booster_.save_model(f)
            self.cat, self.st, self.model = data["cat"], data["st"], m.booster_
        self.V = len(self.cat["venues"])
        self.pop = self.st.pop.astype(float)
        self.gap = 90.0

    def diem(self, prefix, gio, thu):
        """Xac suat ghe trong 2 buoc toi (theo chi so catalog)."""
        if not prefix:
            return np.zeros(self.V)
        s = mau(None, prefix, gio % 24, thu, self.gap)
        return thuong_lgbm_nhieu_buoc(self.model, self.st, self.cat, s, self.V)


CHI_BA_VUNG = True                # tap trung 3 vung chinh: Da Nang - Hoi An, Hue (ung_dung/dia_diem_ba_vung.csv)
# MO HINH HANH VI TOAN QUOC (26/10/2026): LightGBM 22 dac trung hoc tren 13.122 hanh trinh 33 vung (NDCG@10 0,651 tren C;
# train/huong1_hanh_vi/mo_hinh_hanh_vi_toan_quoc.py). False -> mo hinh 3 vung cu. Danh gia tren tap A / AB (dat_cung_ngay) van
# dung mo hinh 3 vung cu vi chia tap cua bo toan quoc khac.
HANH_VI_TOAN_QUOC = os.environ.get("HANH_VI_TOAN_QUOC", "1") == "1"
VUNG_CHINH = ["da_nang_hoi_an", "hue"]
MIEN_TRUNG = {"da_nang_hoi_an", "hue", "phong_nha", "ly_son", "quy_nhon", "phu_yen", "nha_trang", "ninh_thuan",
              "khe_sanh"}   # mua bao (khe_sanh: vung them tay 02/12/2026, Quang Tri)
# APP TOAN QUOC (26/10/2026): 156 diem ra soat cua 3 vung (giu nguyen, chi so 0..155) + diem 30 vung con lai tu bo toan
# quoc (xu_ly/tao_dia_diem_toan_quoc_app.py). Can mo hinh hanh vi toan quoc. APP_TOAN_QUOC=0 -> ban 3 vung.
APP_TOAN_QUOC = HANH_VI_TOAN_QUOC and os.environ.get("APP_TOAN_QUOC", "1") == "1"
F_DD_TOAN_QUOC = os.path.join(GOC, "ung_dung", "dia_diem_app_toan_quoc.csv")
F_VECTOR = os.path.join(GOC, "ung_dung", "vector_dia_diem_toan_quoc.npz" if APP_TOAN_QUOC else "vector_dia_diem.npz")
# DANH MUC MO RONG TU NGUON MO (xu_ly/them_dia_diem_mo_rong.py): 818 diem cu (giu NGUYEN thu tu) + diem moi tu Overture /
# Wikidata, muc noi tieng UOC LUONG bang mo hinh cold-start (results/cold_start.md); diem an (an = 1) chi xep khi nguoi
# dung chon them (A3). MAC DINH TAT o day -> moi script danh gia da bao cao chay y nhu cu; ung dung (web/backend,
# app_vn.py) bat bang MO_RONG=1 truoc khi import.
F_DD_MO_RONG = os.path.join(GOC, "ung_dung", "dia_diem_app_mo_rong.csv")
F_VECTOR_MO_RONG = os.path.join(GOC, "ung_dung", "vector_dia_diem_mo_rong.npz")
MO_RONG = (APP_TOAN_QUOC and os.environ.get("MO_RONG", "0") == "1" and os.path.exists(F_DD_MO_RONG)
           and os.path.exists(F_VECTOR_MO_RONG))
if MO_RONG:
    F_DD_TOAN_QUOC, F_VECTOR = F_DD_MO_RONG, F_VECTOR_MO_RONG


F_SUA_DU_LIEU = os.path.join(GOC, "ung_dung", "sua_du_lieu_toan_quoc.csv")   # xu_ly/ra_soat_du_lieu_toan_quoc.py

# ---- DIEM DO QUAN TRI VIEN THEM (web/backend, bang dia_diem_them trong tai_khoan.db, 11/2026). Noi vao CUOI danh muc
# (chi so diem cu khong doi) voi ma_dd = -1 nhu diem mo rong: mo hinh hanh vi / ma tran cung ngay chua co du lieu ->
# muc trung tinh; MUC NOI TIENG = phan vi so_tour cua cac diem dang hien trong vung theo muc quan tri chon (LUA CHON
# THIET KE, chua chon tren du lieu); vector mo ta = ma hoa "ten. Loai: nhom. mo ta" bang cung mo hinh (may chu nhung)
# hoac, khi may chu khong chay, trung binh vector cac diem cung loai trong vung. Lan tao lai du lieu / huan luyen lai
# sau (xu_ly/, train/) moi hoc that cho diem nay. Danh gia da bao cao KHONG dung tinh nang nay (mac dinh khong co diem).
PHAN_VI_NOI_TIENG = {"it": 0.25, "vua": 0.5, "noi_tieng": 0.75}


def _noi_diem_them(dd, ds):
    """dd (DataFrame danh muc) + ds (list dict quan tri them) -> DataFrame moi; cot thieu de trong."""
    if not ds:
        return dd
    hn = []
    for x in ds:
        r = {c: "" for c in dd.columns}
        r.update(vung=x["vung"], ten=x["ten"], clus="", nhom=x["nhom"], lat=str(x["lat"]), lon=str(x["lon"]),
                 phut=str(x["phut"]), mo=x["mo"], dong=x["dong"], nghi=x.get("nghi") or "", gia_ve=str(x["gia_ve"]),
                 muc_tin_cay=x.get("muc_tin_cay") or f"quản trị viên thêm ({str(x.get('t', ''))[:10]})",
                 ghi_chu=x.get("mo_ta") or "",
                 nguon=x["nguon"], ma_dd="-1", so_tour="0", so_yfcc="0", an=str(x.get("an") or "0"), mo_rong="0",
                 tu_dong=False)
        r["thay_cho"] = x.get("thay_cho") or ""          # chon diem nay -> tranh diem ten nay cung vung (vd thuyen rong)
        r["qt_them"] = str(x.get("id", ""))
        r["muc_noi_tieng"] = x.get("muc_noi_tieng") or "vua"
        r["tai_lieu"] = x.get("tai_lieu") or ""
        r["vec"] = x.get("vec")
        hn.append(r)
    out = pd.concat([dd, pd.DataFrame(hn)], ignore_index=True)
    for c in ("qt_them", "muc_noi_tieng", "tai_lieu", "thay_cho"):
        out[c] = out[c].fillna("")
    out["vec"] = out["vec"].astype(object).where(out["vec"].notna(), None)
    return out


_VEC_NPZ = {}


class BoVector(dict):
    """noi dung tep vector (giong np.load(...)) co .files -> dung duoc cho TimKiemCau."""
    @property
    def files(self):
        return list(self.keys())


def vector_app(bo=None):
    """vector mo ta dia diem KHOP CHI SO bo.dd: tep F_VECTOR + diem quan tri them (vector ma hoa san, hoac trung binh
    vector cung loai trong vung -> cung loai trong ca nuoc -> trung binh vung). -> BoVector(vec, ten, vung, tai_lieu, ...)."""
    if "z" not in _VEC_NPZ:
        _VEC_NPZ["z"] = BoVector(np.load(F_VECTOR, allow_pickle=True))
    z = _VEC_NPZ["z"]
    n0 = len(z["vec"])
    if bo is None or len(bo.dd) == n0:
        return z
    if getattr(bo, "_vec_app", None) is not None and len(bo._vec_app["vec"]) == len(bo.dd):
        return bo._vec_app
    them = bo.dd[n0:]
    assert all(r.get("qt_them") for r in them), "danh muc khong khop tep vector (chi diem quan tri them duoc noi vao cuoi)"
    V = z["vec"].astype(np.float32)
    vung0 = np.asarray(z["vung"])
    nhom0 = np.array([r["nhom"] for r in bo.dd[:n0]])
    moi, nguon = [], []
    for r in them:
        v = r.get("vec")
        if v is not None and len(v) == V.shape[1]:
            moi.append(np.asarray(v, np.float32))
            nguon.append("mo_hinh")
            continue
        for m in ((vung0 == r["vung"]) & (nhom0 == r["nhom"]), nhom0 == r["nhom"], vung0 == r["vung"]):
            if m.any():
                break
        u = V[m].mean(0) if m.any() else V.mean(0)
        moi.append((u / max(float(np.linalg.norm(u)), 1e-9)).astype(np.float32))
        nguon.append("trung_binh_loai")
    out = BoVector(z)
    out.update(vec=np.vstack([V, np.array(moi)]), ten=np.r_[np.asarray(z["ten"]), [r["ten"] for r in them]].astype(object),
               vung=np.r_[vung0, [r["vung"] for r in them]].astype(object),
               tai_lieu=np.r_[np.asarray(z["tai_lieu"]),
                              [r.get("tai_lieu") or f"{r['ten']}. Loại: {r['nhom']}." for r in them]].astype(object))
    for r, g in zip(them, nguon):
        r["vec_nguon"] = g
    bo._vec_app = out
    return out


def _bo_uoc(tc, truong):
    """Bo 'truong' (giá / giờ / thời lượng) khoi danh sach 'ước lượng theo loại (...)' trong muc_tin_cay."""
    a = tc.find("theo loại (")
    if a < 0:
        return tc
    b = tc.find(")", a)
    con = [x.strip() for x in tc[a + 11: b].split(",") if x.strip() != truong]
    if con:
        return tc[:a] + "theo loại (" + ", ".join(con) + ")" + tc[b + 1:]
    return (tc[:a].replace("ước lượng", "").strip() + tc[b + 1:]).strip("; ")


def ap_sua_du_lieu(dd, f=F_SUA_DU_LIEU):
    """Ap ket qua RA SOAT DU LIEU toan quoc (11/2026) len bang dia diem (khoa vung + ten). Quy tac tu dong chi sua truong
    dang la 'uoc luong theo loai' cua diem (khong de len gia / gio co nguon); sua thu cong (toa do Wikidata, loai khoi
    goi y) ap truc tiep. Tra ve {chi so dong: ly do} cac diem LOAI khoi goi y. Tat bang SUA_DU_LIEU=0 (do lai so cu)."""
    if os.environ.get("SUA_DU_LIEU", "1") == "0" or not os.path.exists(f):
        return {}
    s = pd.read_csv(f, encoding="utf-8", dtype=str).fillna("")
    vt = {}
    for i, (v, t) in enumerate(zip(dd["vung"], dd["ten"])):
        vt.setdefault((v, t), []).append(i)
    loai, cot = {}, dd.columns.get_loc
    for x in s.to_dict("records"):
        for i in vt.get((x["vung"], x["ten"]), []):
            tc = str(dd.iat[i, cot("muc_tin_cay")])
            uoc = tc[tc.find("theo loại (") + 11: tc.find(")", tc.find("theo loại ("))] if "theo loại (" in tc else ""
            t, g, tu_dong = x["truong"], x["gia_tri"], x["quy_tac"] != "thu_cong"
            if t == "loai_bo":
                loai[i] = x["ly_do"]
            elif t == "lat_lon":
                dd.iat[i, cot("lat")], dd.iat[i, cot("lon")] = g.split(";")
            elif t == "nhom":
                dd.iat[i, cot("nhom")] = g
            elif t == "an":                           # xac minh toan bo (11/2026): khong tu xep vao lich, van tim / them duoc
                if "an" in dd.columns:
                    dd.iat[i, cot("an")] = "1"
                tc = tc + "; " + x["ly_do"].split(" – ")[0]
                dd.iat[i, cot("muc_tin_cay")] = tc
            elif t == "gia_ve" and (not tu_dong or "giá" in uoc):
                dd.iat[i, cot("gia_ve")] = g
                if tu_dong:
                    dd.iat[i, cot("ghi_chu")] = (str(dd.iat[i, cot("ghi_chu")]) + " Giá vé vào cửa ước lượng theo các "
                                                 "điểm cùng loại có nguồn (" + x["ly_do"] + "); phí đò / cáp treo / gửi xe "
                                                 "nếu có tính riêng.").strip()
                else:                                 # tra web / kiem tay 11/2026: giá KHONG con la uoc luong theo loai
                    tc = _bo_uoc(tc, "giá") + "; " + x["ly_do"]
                    dd.iat[i, cot("muc_tin_cay")] = tc
            elif t == "phut" and (not tu_dong or "thời lượng" in uoc):
                dd.iat[i, cot("phut")] = g
            elif t == "mo_dong" and (not tu_dong or "giờ" in uoc):
                dd.iat[i, cot("mo")], dd.iat[i, cot("dong")] = g.split("-")
                if not tu_dong:
                    tc = _bo_uoc(tc, "giờ") + "; " + x["ly_do"]
                    dd.iat[i, cot("muc_tin_cay")] = tc
            else:
                continue
            if "rà soát 11/2026" not in tc:
                dd.iat[i, cot("muc_tin_cay")] = tc + "; rà soát 11/2026"
    return loai



# ---------------------------------------------------------------- NGAY LE CHINH THUC (thu vien holidays, 22/11/2026)
_LE_VN = {}


def ngay_le_vn(nam):
    """{date: ten tieng Viet} ngay nghi le CHINH THUC cua Viet Nam - thu vien holidays (github.com/vacanza/holidays, MIT):
    Tet Nguyen dan, Gio To, NGAY NGHI BU khi le trung cuoi tuan, ngay hoan doi nghi do Chinh phu cong bo. Thieu thu vien
    -> {} (van con quy tac Bo luat Lao dong trong loai_ngay)."""
    if nam not in _LE_VN:
        try:
            import holidays
            _LE_VN[nam] = dict(holidays.VN(years=int(nam), language="vi"))
        except Exception:  # noqa: BLE001 - thieu thu vien / nam ngoai pham vi
            _LE_VN[nam] = {}
    return _LE_VN[nam]

class BoLapLichVN:
    def __init__(self, diem_them=None):
        """diem_them: diem quan tri vien them (xem _noi_diem_them) - chi web/backend truyen; mac dinh khong co."""
        from mo_hinh_hanh_vi import MoHinhHanhVi
        # mo hinh hanh vi MOI (156 dia diem) neu da train; khong thi LightGBM tour cu (nap cham, chi 60 diem)
        self.hv = MoHinhHanhVi() if CHI_BA_VUNG and MoHinhHanhVi.co_san() else None
        self.mh = None if self.hv else MoHinhTour()
        f_bv = os.path.join(GOC, "ung_dung", "dia_diem_ba_vung.csv")          # tao_dia_diem_ba_vung.py
        self.toan_quoc = APP_TOAN_QUOC and os.path.exists(F_DD_TOAN_QUOC)
        loai_ra_soat = {}
        if self.toan_quoc:
            dd = pd.read_csv(F_DD_TOAN_QUOC, encoding="utf-8", dtype=str).fillna("")
            dd["tu_dong"] = dd["muc_tin_cay"].str.startswith("ước lượng")
            loai_ra_soat = ap_sua_du_lieu(dd)
        elif CHI_BA_VUNG and os.path.exists(f_bv):
            dd = pd.read_csv(f_bv, encoding="utf-8", dtype=str).fillna("")
            dd["tu_dong"] = dd["muc_tin_cay"].str.startswith("ước lượng")
        else:
            dd = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_vn.csv"), encoding="utf-8", dtype=str).fillna("")
            dd["tu_dong"] = False
            f_td = os.path.join(GOC, "ung_dung", "dia_diem_vn_tu_dong.csv")   # tao_dia_diem_tu_dong.py
            if os.path.exists(f_td):
                td = pd.read_csv(f_td, encoding="utf-8", dtype=str).fillna("")
                td["tu_dong"] = True
                dd = pd.concat([dd, td], ignore_index=True)
        n_truoc = len(dd)
        dd = _noi_diem_them(dd, diem_them)
        self.n_them = len(dd) - n_truoc
        self.cp =pd.read_csv(os.path.join(GOC, "ung_dung", "chi_phi_vn.csv"), encoding="utf-8").set_index("vung")
        if self.toan_quoc:                              # 17 vung chua co gia rieng: muc cao nhat (tao_dia_diem_toan_quoc_app)
            them = pd.read_csv(os.path.join(GOC, "ung_dung", "chi_phi_vung_them.csv"), encoding="utf-8").set_index("vung")
            self.cp = pd.concat([self.cp, them])
            self.cp = self.cp.loc[[v for v in self.cp.index if v in set(dd["vung"])]]
            import thoi_tiet                            # du bao thoi tiet tai khach san trung tam moi vung
            for v, c in self.cp.iterrows():
                thoi_tiet.DIEM.setdefault(v, (float(c["khach_san_lat"]), float(c["khach_san_lon"])))
        elif CHI_BA_VUNG:
            self.cp = self.cp.loc[VUNG_CHINH]
        self.ks = self.nap_khach_san()
        f_qa = os.path.join(GOC, "ung_dung", "quan_an_vn.csv")     # quan an noi tieng (Michelin 2026, bao chi)
        self.qa = pd.read_csv(f_qa, encoding="utf-8", dtype={"bua": str}).fillna("") if os.path.exists(f_qa) else pd.DataFrame()
        if not self.qa.empty:
            self.qa["mo_phut"] = self.qa["mo"].map(_phut)
            self.qa["dong_phut"] = self.qa["dong"].map(_phut)
            self.qa["gia_tb"] = (self.qa["gia_min"].astype(float) + self.qa["gia_max"].astype(float)) / 2
        # QUAN AN OSM cho vung CHUA co quan ra soat tay (thu_thap/quan_an_osm.py): ten + toa do OSM; gio chi khi OSM ghi
        # 1 khung don gian, khong co gia -> ghi ro "chua ro", tien an van theo muc an uong cua vung
        f_qo = os.path.join(GOC, "ung_dung", "quan_an_osm.csv")
        self.qa_osm = pd.read_csv(f_qo, encoding="utf-8", dtype={"mo": str, "dong": str}).fillna("")             if os.path.exists(f_qo) else pd.DataFrame()
        if not self.qa_osm.empty:
            self.qa_osm["mo_phut"] = self.qa_osm["mo"].map(lambda t: _phut(t) if t else -1)
            self.qa_osm["dong_phut"] = self.qa_osm["dong"].map(lambda t: _phut(t) if t else -1)
        # CA PHE NOI TIENG (thu_thap/quan_noi_tieng.py, 02/12/2026: bao / cong du lich, co nguon + toa do OSM): CHI goi y
        # gan diem (lich trinh, trang chi tiet), khong xep vao lich -> khong doi thoi gian / tien cua lich
        f_cf = os.path.join(GOC, "ung_dung", "ca_phe_vn.csv")
        self.cf = pd.read_csv(f_cf, encoding="utf-8").fillna({"mon": "", "ghi_chu": "", "ghi_nhan": "", "khu": ""}) \
            if os.path.exists(f_cf) else pd.DataFrame()
        if not self.cf.empty:
            self.cf["mo_phut"] = self.cf["mo"].map(_phut)
            self.cf["dong_phut"] = self.cf["dong"].map(_phut)
        # CA PHE OSM (thu_thap/ca_phe_osm.py, 03/12/2026): DU PHONG khi gan diem khong co quan ca phe noi tieng; gio chi khi
        # OSM ghi 1 khung don gian (khong co -> -1 = "gio chua ro", van goi y), khong co gia
        f_co = os.path.join(GOC, "ung_dung", "ca_phe_osm.csv")
        self.cf_osm = pd.read_csv(f_co, encoding="utf-8", dtype={"mo": str, "dong": str}).fillna(
            {"mo": "", "dong": "", "dia_chi": "", "mon": "", "khu": "", "ghi_chu": "", "ghi_nhan": "OpenStreetMap"}) \
            if os.path.exists(f_co) else pd.DataFrame()
        if not self.cf_osm.empty:
            self.cf_osm["mo_phut"] = self.cf_osm["mo"].map(lambda t: _phut(t) if t else -1)
            self.cf_osm["dong_phut"] = self.cf_osm["dong"].map(lambda t: _phut(t) if t else -1)
        vi = self.mh.cat["venue_index"] if self.mh else {}
        self.dd = []
        for r in dd.to_dict("records"):
            r["lat"], r["lon"] = float(r["lat"]), float(r["lon"])
            r["phut"] = float(r["phut"])
            r["gia_ve"] = float(r["gia_ve"] or 0)
            r["mo_phut"], r["dong_phut"] = _phut(r["mo"]), _phut(r["dong"])
            r["nghi_so"] = [THU[x.strip()] for x in r["nghi"].split(";") if x.strip()]
            r["idx"] = [vi[int(c)] for c in r["clus"].split(";") if c.strip() and int(c) in vi]
            r["chi_di_qua_app"] = str(r.pop("chi_di_qua", "") or "") in ("1", "1.0", "True")   # cau giao thong (toan quoc)
            r["an"] = str(r.get("an", "") or "") in ("1", "1.0", "True")      # diem an cua danh muc mo rong
            r["mo_rong"] = str(r.get("mo_rong", "") or "") in ("1", "1.0", "True")   # diem tu nguon mo (Overture / Wikidata)
            if r.get("nghi_trua"):                         # diem toan quoc: nghi trua theo OSM
                r["nghi_trua"] = tuple(_phut(t.strip()) for t in r["nghi_trua"].split("-"))
            else:
                r.pop("nghi_trua", None)
            self.dd.append(r)
        # bang tra theo TEN (xac minh gia, OSM, dieu chinh) chi ap cho 156 diem ra soat: diem toan quoc trung ten o vung
        # khac (vd "Chợ Đêm") khong duoc nhan gia / gio cua diem Da Nang
        self.n_ra_soat = 156 if self.toan_quoc else len(self.dd)
        _ten_rs = {r["ten"]: k for k, r in enumerate(self.dd[:self.n_ra_soat])}
        # ---- GIA VE / GIO MO CUA DA DOI CHIEU WEB (xac_minh_gia_gio.csv, tra cuu 10/2026; moi dong co nguon)
        self.loai_bo, self.gia_thuyen, self.cam_tre_nho, self.ve_tuy_chon = dict(loai_ra_soat), {}, set(), set()
        # ---- XAC MINH VI TRI (xu_ly/xac_minh_toan_bo.py, 11/2026): diem CHI co trong danh ba Overture -> ghi ro cho nguoi dung
        f_vt = os.path.join(GOC, "data_vn", "toan_quoc", "xac_minh_toan_bo.csv")
        if os.path.exists(f_vt):
            chua = set(pd.read_csv(f_vt, encoding="utf-8-sig", usecols=["vung", "ten", "muc"]).query(
                "muc in ['chi_overture', 'khong']")[["vung", "ten"]].itertuples(index=False, name=None))
            for r in self.dd:
                if (r["vung"], r["ten"]) in chua and "chưa xác minh vị trí" not in str(r.get("muc_tin_cay", "")).lower():
                    r["muc_tin_cay"] = (str(r.get("muc_tin_cay", "")) + "; chưa xác minh vị trí (chỉ có trong danh bạ "
                                        "Overture, không tìm thấy trên Wikidata / OpenStreetMap)").strip("; ")
        f_xm = os.path.join(GOC, "ung_dung", "xac_minh_gia_gio.csv")
        if os.path.exists(f_xm):
            vt = _ten_rs
            for x in pd.read_csv(f_xm, encoding="utf-8", dtype=str).fillna("").to_dict("records"):
                k = vt.get(x["ten"])
                if k is None:
                    continue
                r = self.dd[k]
                r["muc_tin_cay_goc"] = r["muc_tin_cay"]
                if x["gia_ve"] != "":
                    r["gia_ve"] = float(x["gia_ve"])
                    if x.get("gia_quoc_te"):
                        r["gia_ve_qt"] = float(x["gia_quoc_te"])
                    if x.get("gia_tre_em", "") != "":
                        r["gia_tre"] = float(x["gia_tre_em"])
                    if x.get("gia_tre_nho", "") != "":
                        r["gia_tre_nho"] = float(x["gia_tre_nho"])
                    if x["don_vi"] == "thuyen":               # gia CA THUYEN: so thuyen = ceil(so nguoi / suc chua)
                        self.gia_thuyen[k] = float(x["suc_chua"]) if x["suc_chua"] else 0.0
                if x.get("cam_tre_nho") == "1":
                    self.cam_tre_nho.add(k)
                if x.get("ve_tuy_chon") == "1":
                    self.ve_tuy_chon.add(k)
                if x["mo"]:
                    r.update(mo=x["mo"], mo_phut=_phut(x["mo"]))
                if x["dong"]:
                    r.update(dong=x["dong"], dong_phut=_phut(x["dong"]))
                if x["nghi"]:
                    r["nghi_so"] = [THU[t.strip()] for t in x["nghi"].split(";") if t.strip()]
                if x.get("nghi_trua", ""):                   # vd "11:30-13:30": dong cua giua trua
                    r["nghi_trua"] = tuple(_phut(t.strip()) for t in x["nghi_trua"].split("-"))
                if x["loai_bo"] == "1":
                    self.loai_bo[k] = x["ghi_chu"]
                r["muc_tin_cay"] = "đã đối chiếu web (10/2026)"
                r["nguon"] = x["nguon"]
                r["ghi_chu"] = x["ghi_chu"]
        # ---- GIO MO CUA TU OPENSTREETMAP (thu_thap/gio_mo_cua_osm.py): CHI cho diem chua doi chieu web; khop chat (<= 200 m
        # + ten giong >= 0,85). Uu tien: doi chieu web > khung gio hoc tu tour (dieu_chinh_dia_diem.csv) > OSM > uoc luong
        f_osm = os.path.join(GOC, "ung_dung", "gio_mo_cua_osm.csv")
        if os.path.exists(f_osm):
            vt = _ten_rs
            for x in pd.read_csv(f_osm, encoding="utf-8", dtype=str).fillna("").to_dict("records"):
                k = vt.get(x["ten"])
                if k is None or not x["mo"] or "đối chiếu" in str(self.dd[k]["muc_tin_cay"]):
                    continue
                r = self.dd[k]
                r["muc_tin_cay_goc"] = r.get("muc_tin_cay_goc", r["muc_tin_cay"])
                r.update(mo=x["mo"], mo_phut=_phut(x["mo"]), dong=x["dong"], dong_phut=_phut(x["dong"]))
                if x["nghi"]:
                    r["nghi_so"] = [THU[t.strip()] for t in x["nghi"].split(";") if t.strip()]
                if x["nghi_trua"]:
                    r["nghi_trua"] = tuple(_phut(t.strip()) for t in x["nghi_trua"].split("-"))
                r["muc_tin_cay"] = "giờ mở cửa theo OpenStreetMap; giá ước lượng"
                r["nguon"] = x["nguon"]
                r["ghi_chu"] = (str(r.get("ghi_chu") or "") + f" Giờ OSM: {x['opening_hours']}.").strip()
        if self.hv:                                     # chi so dia diem app = clus cua ba_vung-dia-diem.csv
            nr = self.n_ra_soat
            assert self.hv.n == nr and all(r["ten"] == t for r, t in zip(self.dd[:nr], self.hv.z["ten"]))
            from mo_hinh_hanh_vi_toan_quoc import MoHinhHanhViToanQuoc
            if self.toan_quoc:                          # diem moi: ma_dd co san; 156 diem cu: anh_xa_toan_quoc.csv
                # diem MO RONG (ma_dd = -1): so nguoi / doan ghe = muc UOC LUONG (cot so_tour) -> khong bi phat nhu diem
                # chua ai ghe; diem toan quoc cu (ma >= 0) lay tu thong ke (du phong khong dung)
                du_ = [float(r["so_tour"] or 0) if int(r["ma_dd"]) < 0 else 0.0 for r in self.dd[nr:]]
                self.hv = MoHinhHanhViToanQuoc([r["ten"] for r in self.dd],
                                               so_nguoi_du_phong=np.r_[self.hv.so_nguoi, du_],
                                               ma=[int(r["ma_dd"]) for r in self.dd])
            elif HANH_VI_TOAN_QUOC and MoHinhHanhViToanQuoc.co_san():   # mo hinh toan quoc; diem khong noi duoc: so nguoi cu
                self.hv = MoHinhHanhViToanQuoc([r["ten"] for r in self.dd], so_nguoi_du_phong=self.hv.so_nguoi)
        # ---- DIEU CHINH THUC TE: thoi luong + khung gio (hoc tu cau tour "Toi:/Chieu:") + diem cha - con
        self.cha, self._goc = {}, [dict(phut=r["phut"], mo_phut=r["mo_phut"], dong_phut=r["dong_phut"],
                                        mo=r["mo"], dong=r["dong"]) for r in self.dd]
        self._moi = [dict(x) for x in self._goc]
        self.tau_km = {}                                   # diem phai di tau -> km duong bien (xu_ly/diem_can_tau.py)
        f_tau = os.path.join(GOC, "data_vn", "toan_quoc", "diem_can_tau.csv")
        if os.path.exists(f_tau):
            t_ = pd.read_csv(f_tau, encoding="utf-8-sig")
            t_ = {(int(a), v): float(b) for a, v, b, c in zip(t_.ma_dd, t_.vung, t_.tau_km, t_.can_tau) if c}
            for k, r in enumerate(self.dd):
                m_ = str(r.get("ma_dd", "")).split(".")[0]
                if m_.isdigit() and (int(m_), r["vung"]) in t_:
                    self.tau_km[k] = t_[(int(m_), r["vung"])]
        f_dc = os.path.join(GOC, "ung_dung", "dieu_chinh_dia_diem.csv")
        self.su_kien, self.mua_mua = {}, {}
        self.chi_di_qua = {k for k, r in enumerate(self.dd) if r.get("chi_di_qua_app")}
        if os.path.exists(f_dc):
            vi_ten = _ten_rs
            for r in pd.read_csv(f_dc, encoding="utf-8").fillna("").to_dict("records"):
                k = vi_ten.get(r["ten"])
                if k is None:
                    continue
                if r.get("thu_su_kien"):                 # su kien chi co vao mot so ngay (cau Rong phun lua T7-CN)
                    self.su_kien[k] = dict(thu={THU[x.strip()] for x in str(r["thu_su_kien"]).split(";")},
                                           mo=_phut(r["mo_su_kien"]), dong=_phut(r["dong_su_kien"]),
                                           phut=float(r["phut_su_kien"]), chi_ngay=float(r["chi_ngay_su_kien"] or 0) == 1,
                                           ghi_chu=r["ghi_chu_su_kien"])
                if str(r.get("chi_di_qua", "")).strip() in ("1", "1.0"):   # cau giao thong: khong dung lai tham quan
                    self.chi_di_qua.add(k)
                if r.get("mua_mua") not in ("", None):
                    self.mua_mua[k] = float(r["mua_mua"])
                if r["phut"] != "":
                    self._moi[k]["phut"] = float(r["phut"])
                if r["mo"]:
                    self._moi[k].update(mo=r["mo"], mo_phut=_phut(r["mo"]))
                if r["dong"]:
                    self._moi[k].update(dong=r["dong"], dong_phut=_phut(r["dong"]))
                if r["cha"] and r["cha"] in vi_ten:
                    self.cha[k] = vi_ten[r["cha"]]
        self._lg = None
        self.tinh_noi_tieng()
        self._noi_tieng_diem_them()
        # thoi luong DANG TIN: co trong dieu_chinh_dia_diem.csv hoac khong phai 'uoc luong theo loai'
        self.phut_tin_cay = {k for k, (g, m) in enumerate(zip(self._goc, self._moi)) if g["phut"] != m["phut"]} | \
            {k for k, r in enumerate(self.dd) if "theo loại" not in str(r.get("muc_tin_cay_goc", r["muc_tin_cay"]))}
        self.con = {}
        for k, c in self.cha.items():
            self.con.setdefault(c, []).append(k)
        # DIEM CON KHONG GOP DUOC VI GIO MO CUA: con dong cua truoc khi kip tham sau gio cha mo (dong_con <= mo_cha +
        # phut_con) -> luot tham cha khong the gom con (vd nha co / bao tang pho co Hoi An 8:00-17:00, pho co tham tu
        # 16:00) -> con duoc xep RIENG (ban ngay); van la con trong self.con (tranh cha -> tranh con)
        self.tach_con = {k for k, c in self.cha.items()
                         if self._moi[k]["dong_phut"] <= self._moi[c]["mo_phut"] + self._moi[k]["phut"]}
        for k in self.tach_con:
            del self.cha[k]
        f_cn = os.environ.get("CUNG_NGAY_NPZ", os.path.join(GOC, "models", "cung_ngay_app_toan_quoc.npz" if self.toan_quoc
                                                            else "cung_ngay.npz"))   # bien the khi do luoi
        self._cn = dict(np.load(f_cn)) if os.path.exists(f_cn) else None
        if self._cn is not None and (MO_RONG or self.n_them):   # diem mo rong / quan tri them: chua co du lieu cung ngay -> TRUNG TINH
            n_, n0 = len(self.dd), None                   # (trung vi ngoai duong cheo = muc co rut cua NPMI)
            for k_, v_ in list(self._cn.items()):
                if v_.ndim == 2 and v_.shape[0] == v_.shape[1] and v_.shape[0] < n_:
                    n0 = v_.shape[0]
                    tt_ = float(np.median(v_[~np.eye(n0, dtype=bool)]))
                    m_ = np.full((n_, n_), tt_, v_.dtype)
                    m_[:n0, :n0] = v_
                    np.fill_diagonal(m_, np.diag(v_).mean() if n0 else 1.0)
                    self._cn[k_] = m_
        self.w_cung = W_CUNG_NGAY
        self.w_hv = W_HANH_VI
        self.so_vong_dong, self.lam_dong, self._mo_hinh_dong = SO_VONG_DONG, LAM_DONG, None
        self.w_km = W_KM
        self.bao_gom = None          # {chi so: diem} mo hinh "bao gom" (train/huong1_hanh_vi/mo_hinh_bao_gom.py) - None = tat
        self.w_vuot_km = W_VUOT_KM
        self.nguong_gia_tri = NGUONG_GIA_TRI
        self.so_loi_giai = SO_LOI_GIAI
        # chien luoc toi uu di chuyen nhieu ngay: goc (tham lam tung ngay) | cum (gom cum truoc) | chia_lai (chon roi chia
        # lai bang bai toan nhieu xe) - thu nghiem 11/2026, xem lap()
        # "chia_lai" mac dinh tu 11/2026 (so_sanh_chien_luoc_ngay.py vong 2: chon tren B theo quy tac dat truoc, C: -4,1 km/ngay
        # [-6,0; -2,4]*, diem lech ngay -5,1 %*, khong mat diem; ~+1 giay / lich) - results/chien_luoc_ngay.md
        self.chien_luoc_ngay = os.environ.get("CHIEN_LUOC_NGAY", "chia_lai")
        self.he_khong_tour = HE_SO_KHONG_TOUR
        self.dat_cung_ngay("all")
        self.dat_che_do(True)

    def tinh_noi_tieng(self, bo_trail=()):
        """so ngay tour / so nguoi YFCC co ghe moi diem (du_lieu_train/ba_vung) -> muc noi tieng; bo_trail: bo cac ngay nay
        (danh gia tren tap B khong ro ri)."""
        self.so_tour, self.so_yfcc = np.zeros(len(self.dd)), np.zeros(len(self.dd))
        for k in range(self.n_ra_soat, len(self.dd)):   # diem toan quoc: so luot tour / so nguoi chup anh (YFCC + Commons)
            self.so_tour[k] = float(self.dd[k]["so_tour"] or 0)
            self.so_yfcc[k] = float(self.dd[k]["so_yfcc"] or 0)
        f_lg = os.path.join(GOC, "du_lieu_train", "ba_vung", "ba_vung-luot-ghe.csv")
        if not (self.hv and os.path.exists(f_lg)):
            return
        if self._lg is None:
            self._lg = pd.read_csv(f_lg, encoding="utf-8-sig").merge(
                pd.read_csv(os.path.join(GOC, "du_lieu_train", "ba_vung", "ba_vung-hanh-trinh.csv"), encoding="utf-8-sig"),
                on="trail_id")
        lg = self._lg[~self._lg.trail_id.isin(set(bo_trail))].copy()
        # diem CON (Chua Cau, The Mieu, chua Linh Ung Non Nuoc...) tinh cho ca diem CHA: tour thuong ghi ten diem con
        lg["goc"] = lg.clus.map(lambda c: self.cha.get(c, c))
        for cot in ("clus", "goc"):
            for c_, n_ in lg[lg.nguon == "tour"].groupby(cot).trail_id.nunique().items():
                self.so_tour[c_] = max(self.so_tour[c_], n_)
            for c_, n_ in lg[lg.nguon == "yfcc"].groupby(cot).user_id.nunique().items():
                self.so_yfcc[c_] = max(self.so_yfcc[c_], n_)

    def _noi_tieng_diem_them(self):
        """diem quan tri them: muc noi tieng = phan vi (PHAN_VI_NOI_TIENG) so_tour cua cac diem DANG HIEN cung vung (sau
        tinh_noi_tieng: Da Nang / Hue dem tu luot ghe that) -> so_tour, va so nguoi du phong cua mo hinh hanh vi."""
        if not self.n_them:
            return
        n0 = len(self.dd) - self.n_them
        for k in range(n0, len(self.dd)):
            r = self.dd[k]
            cung = [j for j in range(n0) if self.dd[j]["vung"] == r["vung"] and not self.dd[j].get("an")
                    and j not in self.loai_bo]
            q = PHAN_VI_NOI_TIENG.get(r.get("muc_noi_tieng"), 0.5)
            u = float(np.quantile(self.so_tour[cung], q)) if cung else 0.0
            r["so_tour"] = f"{u:.2f}"
            self.so_tour[k] = u
            if self.hv is not None and hasattr(self.hv, "so_nguoi") and len(self.hv.so_nguoi) == len(self.dd):
                self.hv.so_nguoi[k] = u

    def dat_cung_ngay(self, tap="all"):
        """Phan du lieu dung de HOC moi thu tu du lieu (ma tran cung ngay, tran km, mo hinh hanh vi, muc noi tieng):
        'all' (ung dung) | 'A' (chon tham so, do tren tour B) | 'AB' (bao cao 1 lan tren tour C) - chia trong
        train/huong1_hanh_vi/hoc_cung_ngay.py, mo hinh hanh vi tung phan: train/huong1_hanh_vi/train_hanh_vi_tap_A.py --tap A|AB."""
        z = self._cn
        self.cung_ngay = None if z is None else z["s" if tap == "all" else f"s_{tap}"]
        # TRAN KM / NGAY (phan vi 90 cua ngay tour 1 vung, km giua cac diem lien tiep) - hoc_cung_ngay.py
        tien_to = "km_" if tap == "all" else f"km_{tap}_"
        self.km_tran = {} if z is None else {k[len(tien_to):]: float(v) for k, v in z.items() if k.startswith(tien_to)
                                              and (tap != "all" or not k.startswith(("km_A_", "km_AB_", "km_tq")))}
        if tap != "all" and z is not None and self.hv:
            from mo_hinh_hanh_vi import MoHinhHanhVi
            self.hv = MoHinhHanhVi(tap=tap)
            bo = set(z["tour_C"].tolist()) | (set(z["tour_B"].tolist()) if tap == "A" else set())
            self.tinh_noi_tieng(sorted(bo))

    def dat_tap_toan_quoc(self, tap):
        """DANH GIA CA UNG DUNG TREN 30 VUNG MOI (train/danh_gia_app/danh_gia_toan_quoc_app.py), KHONG RO RI: moi thu hoc tu
        tap A ('A': chon tham so, do tren tour B) hoac A+B ('AB': bao cao 1 lan tren tour C):
          - mo hinh hanh vi toan quoc HOC TREN A (models/lgbm_hanh_vi_toan_quoc.txt) + thong ke hanh vi tap A;
          - ma tran cung ngay s_tqA / s_tqAB va tran km km_tqA_ / km_tqAB_ (tao_dia_diem_toan_quoc_app.cung_ngay);
          - muc noi tieng (so ngay tour, so nguoi chup anh) chi dem hanh trinh cua tap duoc phep.
        3 vung cu: giu ban tap cu (dat_cung_ngay)."""
        assert self.toan_quoc and tap in ("A", "AB")
        self.dat_cung_ngay(tap)                             # khoi 3 vung + hv 3 vung (ghi de ben duoi)
        z = self._cn
        self.cung_ngay = z[f"s_tq{tap}"]
        self.km_tran.update({k[len(f"km_tq{tap}_"):]: float(v) for k, v in z.items() if k.startswith(f"km_tq{tap}_")})
        from mo_hinh_hanh_vi_toan_quoc import MoHinhHanhViToanQuoc
        nr = self.n_ra_soat
        self.hv = MoHinhHanhViToanQuoc([r["ten"] for r in self.dd], ma=[int(r["ma_dd"]) for r in self.dd], tap="A",
                                       so_nguoi_du_phong=np.r_[self.hv.so_nguoi[:nr], np.zeros(len(self.dd) - nr)])
        ht = pd.read_csv(os.path.join(GOC, "du_lieu_train", "toan_quoc", "hanh_trinh.csv"), encoding="utf-8-sig")
        lg = pd.read_csv(os.path.join(GOC, "du_lieu_train", "toan_quoc", "luot_ghe.csv"), encoding="utf-8-sig").merge(
            ht[ht.tap.isin(list(tap))][["trail_id", "nguon", "nguoi_dung"]], on="trail_id")
        so_t = lg[lg.nguon == "tour"].groupby("ma_dd").trail_id.nunique()
        so_a = lg[lg.nguon != "tour"].groupby("ma_dd").nguoi_dung.nunique()
        for k in range(nr, len(self.dd)):
            m_ = int(self.dd[k]["ma_dd"])
            self.so_tour[k], self.so_yfcc[k] = float(so_t.get(m_, 0)), float(so_a.get(m_, 0))

    def dat_bao_gom(self, f):
        """nap diem mo hinh 'bao gom' (theo ma_dd) -> self.bao_gom theo chi so dia diem; f = None -> tat."""
        if f is None:
            self.bao_gom = None
            return
        import json as _json
        d = _json.load(open(f, encoding="utf-8"))["diem"]
        self.bao_gom = {}
        for k, r in enumerate(self.dd):
            try:
                m = str(int(float(r.get("ma_dd"))))
            except (TypeError, ValueError):
                continue
            if m in d:
                self.bao_gom[k] = float(d[m])

    def dat_che_do(self, thuc_te=True):
        """thuc_te = True: dung dieu chinh thuc te; False: nhu truoc 22/10/2026 (de so sanh trong danh_gia_thuc_te.py)."""
        self.thuc_te = bool(thuc_te)
        for r, g in zip(self.dd, self._moi if self.thuc_te else self._goc):
            r.update(g)

    # ------------------------------------------------------------------
    @staticmethod
    def nap_khach_san():
        """Khach san co gia (Da Nang: data_vn/ngoai/khach_san_da_nang_gia.csv, 511 ks) + khach san co review TripAdvisor
        (du_lieu_train/ba_vung/ba_vung-khach-san.csv, chua co gia). Dung de GOI Y noi o vua hang va vua ngan sach."""
        ds = []
        f = os.path.join(GOC, "data_vn", "ngoai", "khach_san_da_nang_gia.csv")
        if os.path.exists(f):
            g = pd.read_csv(f, encoding="utf-8-sig")
            ds.append(pd.DataFrame({"vung": "da_nang_hoi_an", "ten": g.ten, "sao": g.sao, "khu": g.phuong + ", " + g.quan,
                                    "diem": g.diem, "so_danh_gia": g.so_danh_gia, "gia": g.gia_khuyen_mai,
                                    "tien_nghi": g.tien_nghi.fillna(""), "nguon": "giá tham khảo (dữ liệu HF, không rõ ngày)",
                                    "lat": np.nan, "lon": np.nan}))
        f = os.path.join(GOC, "du_lieu_train", "ba_vung", "ba_vung-khach-san.csv")
        if os.path.exists(f):
            t = pd.read_csv(f, encoding="utf-8-sig")
            ds.append(pd.DataFrame({"vung": t.vung, "ten": t.ten, "sao": np.nan, "khu": t.khu_vuc_goc.fillna(""),
                                    "diem": t.diem_tb * 2, "so_danh_gia": t.so_review_vi_en, "gia": np.nan,
                                    "tien_nghi": "", "nguon": "TripAdvisor (Zenodo 7967494)", "lat": t.lat, "lon": t.lon}))
        return pd.concat(ds, ignore_index=True) if ds else pd.DataFrame()

    def goi_y_khach_san(self, vung, hang_ks, gia_toi_da, n=5, gan=None, ban_kinh_km=8.0):
        """Goi y khach san cung vung, dung hang sao, GIA <= gia phong da dung de tinh ngan sach (de khong vuot ngan sach
        nguoi dung nhap). Vung khong co du lieu gia -> khach san co nhieu danh gia tot (ghi ro chua co gia).
        gan = [(lat, lon)] cac khu nguoi dung NGU (22/11/2026): khach san CHUA CO GIA (TripAdvisor - phan lon resort / bai
        bien xa trung tam, vd Lang Co cach Hue ~60 km) chi giu cai trong ban_kinh_km quanh mot khu ngu; khong co toa do
        -> bo. gan=None -> khong loc (nhu truoc)."""
        if self.ks.empty:
            return []
        k = self.ks[self.ks.vung == vung]
        co_gia = k[k.gia.notna()]
        if len(co_gia):
            sao = {"tiet_kiem": (0, 2), "3sao": (3, 3), "4_5sao": (4, 5)}[hang_ks]
            x = co_gia[co_gia.sao.between(*sao) & (co_gia.gia <= gia_toi_da)]
            x = x.sort_values(["diem", "so_danh_gia"], ascending=False).head(n)
            if len(x):
                return x.to_dict("records")
        x = k[k.gia.isna()]
        if gan is not None:
            la, lo = np.radians(x.lat.to_numpy(float)), np.radians(x.lon.to_numpy(float))
            giu = np.zeros(len(x), bool)
            for a, b in gan:
                a, b = np.radians(float(a)), np.radians(float(b))
                km = 2 * 6371 * np.arcsin(np.sqrt(np.sin((la - a) / 2) ** 2 + np.cos(a) * np.cos(la) * np.sin((lo - b) / 2) ** 2))
                giu |= km <= ban_kinh_km                    # NaN (khong co toa do) -> False
            x = x[giu]
        x = x.sort_values(["diem", "so_danh_gia"], ascending=False).head(n)
        return x.to_dict("records")

    def dia_diem_vung(self, vung, gom_tu_dong=True):
        # diem AN (danh muc mo rong, duoi nguong mo hinh / chua du 2 nguon) khong tu dong xep; chi vao lich khi nguoi
        # dung chon them (bat_buoc - _lap_ngay)
        ds = [i for i, r in enumerate(self.dd) if r["vung"] == vung and i not in self.loai_bo and not r.get("an")]
        nhap_tay = [i for i in ds if not self.dd[i]["tu_dong"]]
        # vung chua co diem nhap tay (10 vung moi) -> luon dung diem tu dong
        return ds if gom_tu_dong or len(nhap_tay) < 5 else nhap_tay

    # ------------------------------------------------------------ GIA VE THEO NGAY / MUA (11/2026)
    # dd[k]["gia_mua"] = [dict(id, tu, den ("YYYY-MM-DD"), loai tat_ca|ngay_thuong|cuoi_tuan|le, gia, gia_tre, gia_qt,
    # nguon, ngay_kiem_tra)] - quan tri vien nhap (tai_khoan.db bang gia_mua, web/backend). KHONG co he so mua uoc luong:
    # ngay khong khop dong nao -> gia co ban (gia_ve). self.ngay_gia = ngay dang lap (dat_am_lich) -> moi ngay mot gia.
    UU_TIEN_LOAI_NGAY = {"le": 3, "cuoi_tuan": 2, "ngay_thuong": 2, "tat_ca": 1}

    @staticmethod
    def loai_ngay(ngay):
        """-> tap loai ngay ma `ngay` (datetime.date) thuoc ve. 'le' = ngay nghi le theo Bo luat Lao dong 2019 (dieu 112):
        1/1, Tet Nguyen dan (30 thang Chap - mung 5 am lich; quy uoc), Gio To 10/3 am lich, 30/4, 1/5, 2/9 va 1 ngay lien
        ke (quy uoc 1/9). Them (22/11/2026): moi ngay trong ngay_le_vn (thu vien holidays: nghi bu, ngay hoan doi nghi,
        ngay le moi) cung la 'le'."""
        from am_lich import am_lich
        ra = {"tat_ca", "cuoi_tuan" if ngay.weekday() >= 5 else "ngay_thuong"}
        if (ngay.day, ngay.month) in {(1, 1), (30, 4), (1, 5), (1, 9), (2, 9)}:
            ra.add("le")
        else:
            d_, m_, _, nhuan = am_lich(ngay.day, ngay.month, ngay.year)
            mai = ngay + _dt_mod.timedelta(days=1)
            d2, m2, _, _ = am_lich(mai.day, mai.month, mai.year)
            if not nhuan and ((m_ == 1 and d_ <= 5) or (m_ == 3 and d_ == 10) or (m2 == 1 and d2 == 1)):
                ra.add("le")
        if ngay in ngay_le_vn(ngay.year):
            ra.add("le")
        return ra

    def gia_theo_ngay(self, k, ngay=None):
        """dong gia mua ap cho diem k vao `ngay` (date; None -> self.ngay_gia) hoac None. Uu tien: KHOANG NGAN HON (quan tri
        vien nhap rieng cho dot le / mua cao diem), roi loai ngay cu the hon (le > cuoi tuan / ngay thuong > tat ca), roi
        dong nhap sau."""
        ds = self.dd[k].get("gia_mua")
        ngay = ngay or getattr(self, "ngay_gia", None)
        if not ds or ngay is None:
            return None
        s, loai = ngay.isoformat(), self.loai_ngay(ngay)
        hop = [r for r in ds if r["tu"] <= s <= r["den"] and r["loai"] in loai]
        if not hop:
            return None
        return max(hop, key=lambda r: (-(_dt_mod.date.fromisoformat(r["den"]) - _dt_mod.date.fromisoformat(r["tu"])).days,
                                       self.UU_TIEN_LOAI_NGAY.get(r["loai"], 0), r.get("id", 0)))

    def ghi_chu_gia(self, k):
        r = self.gia_theo_ngay(k)
        if r is None:
            return ""
        ten = {"le": "ngày lễ", "cuoi_tuan": "cuối tuần", "ngay_thuong": "ngày thường", "tat_ca": "theo mùa"}[r["loai"]]
        return f"Giá {ten} {r['tu'][8:]}/{r['tu'][5:7]}–{r['den'][8:]}/{r['den'][5:7]}" + (
            f" (kiểm tra {r['ngay_kiem_tra']})" if r.get("ngay_kiem_tra") else "")

    def gia_1(self, k, khach="viet"):
        """Gia ve 1 nguoi (hoac 1 thuyen) theo doi tuong khach (va theo ngay dang lap neu co bang gia mua)."""
        d = self.dd[k]
        r = self.gia_theo_ngay(k)
        if r is not None:
            return r["gia_qt"] if khach == "quoc_te" and r.get("gia_qt") is not None else float(r["gia"])
        return d.get("gia_ve_qt", d["gia_ve"]) if khach == "quoc_te" else d["gia_ve"]

    def tien_ve(self, k, so_nguoi, khach="viet"):
        """Tien ve ca nhom: theo nguoi, hoac theo THUYEN (thuyen rong song Huong, thuyen thung rung dua)."""
        g = self.gia_1(k, khach)
        if k in self.gia_thuyen:
            suc = self.gia_thuyen[k]
            return g * (math.ceil(so_nguoi / suc) if suc else 1)
        return g * so_nguoi

    def the_cua(self, k):
        """'nui' / 'bien' / None theo ten dia diem (chi nhom Thien nhien va cong vien, canh quan)."""
        d = self.dd[k]
        if d["nhom"] not in ("Thiên nhiên", "Công viên, hồ & cảnh quan"):
            return None
        t = " " + d["ten"].lower() + " "
        import re as _re
        for the, mau in THE_DIA_DIEM:
            if _re.search(mau, t):
                return the
        return None

    def _ly_do_khong_xep(self, k, yc, ung, khung_ngay, di, tien_di, ve, end, tran_chi_phi, ten0):
        """LY DO CU THE (23/11/2026) mot diem bat buoc khong xep duoc vao ngay nay - thay cau chung "khong du thoi gian
        hoac vuot ngan sach ngay": thu rieng diem do (di thang tu cho o -> diem -> cho o) xem vuong GIO hay TIEN."""
        if k not in ung:
            return "không thuộc vùng / khu của ngày này" if self.dd[k]["vung"] != yc.vung else \
                "để dành cho ngày khác gần điểm này hơn"
        j = ung.index(k) + 1
        mo, dong, phut = khung_ngay[k][:3]
        t_di, t_ve = float(di[0, j]), float(di[j, end])
        den = yc.gio_bat_dau + t_di
        bd = max(den, mo)
        ly = []
        if yc.toi_da_diem <= 0:
            ly.append(f"ngày này chỉ đủ thời gian di chuyển ({_dong_ho(yc.gio_bat_dau)}–{_dong_ho(yc.gio_ket_thuc)}), "
                      "không còn giờ tham quan")
        elif bd + phut > dong:
            ly.append(f"đi từ {ten0} mất ~{_gio_phut(t_di)}, tới nơi khoảng {_dong_ho(int(den))} – không đủ "
                      f"{_gio_phut(phut)} tham quan trước giờ đóng cửa {_dong_ho(int(dong))}")
        elif bd + phut + t_ve > yc.gio_ket_thuc:
            ly.append(f"đi về mất ~{_gio_phut(t_di + t_ve)} + {_gio_phut(phut)} tham quan, không kịp xong trước "
                      f"{_dong_ho(int(yc.gio_ket_thuc))} (giờ kết thúc ngày / ra sân bay, ga)")
        tien = float(tien_di[0, j] + tien_di[j, end] + ve[j])
        if tien > tran_chi_phi + 1:
            ly.append(f"đi lại + vé ~{_so_tien(tien)} vượt mức chi còn lại của ngày ({_so_tien(max(0.0, tran_chi_phi))})")
        if not ly:
            ly.append(f"riêng điểm này vừa giờ và tiền (đi ~{_gio_phut(t_di)} mỗi chiều, ~{_so_tien(tien)}) nhưng không "
                      "ghép được với các điểm khác trong ngày – thử chuyển / bỏ bớt một điểm của ngày này")
        return "; ".join(ly)

    def tien_toi_diem(self, k, yc):
        """UOC TINH tien de DI MOT DIEM tu khach san trung tam vung (khu hoi) + ve ca nhom - dung cho diem nguoi dung chu
        dong them ma vuot tran tien ngay (vuot_ngan_sach). Cung cach tinh voi _lap_ngay: taxi di = km; diem xa
        (> XA_TRUNG_TAM_KM) chang roi diem tinh nhu goi xe tu trung tam ra don (km + km); cong 10 % du phong."""
        d = self.dd[k]
        try:
            c0 = self.cp.loc[d["vung"]]
            tam = [(x[1], x[2]) for x in (self.khu_o(d["vung"]) or [])] or \
                [(float(c0["khach_san_lat"]), float(c0["khach_san_lon"]))]
            dc = min(float(np.ravel(km_duong(a, b_, np.array([d["lat"]]), np.array([d["lon"]])))[0]) for a, b_ in tam)
        except (KeyError, TypeError, ValueError):
            return self.ve_nhom(k, yc)
        if not np.isfinite(dc):
            return self.ve_nhom(k, yc)
        di = self.taxi(dc, yc.so_nguoi, d["vung"]) if dc > DI_BO_TOI_DA_KM else 0.0
        ve = (self.taxi(2 * dc, yc.so_nguoi, d["vung"]) if dc > XA_TRUNG_TAM_KM and d["ten"] not in CO_XE_TUYEN else di)
        return 1.1 * (di + ve) + self.ve_nhom(k, yc)

    def bu_vuot_ngan_sach(self, yc):
        """{diem: tien cong them} cho cac diem nguoi dung chu dong them duoc phep vuot ngan sach (yc.vuot_ngan_sach)."""
        if not self.thuc_te:
            return {}
        return {k: self.tien_toi_diem(k, yc) for k in dict.fromkeys(getattr(yc, "vuot_ngan_sach", None) or [])
                if k in yc.bat_buoc and 0 <= k < len(self.dd)}

    def bao_vuot_ngan_sach(self, yc, kq, bu_):
        """lich vuot ngan sach vi diem nguoi dung chu dong them -> canh bao DAU danh sach + kq['vuot_ngan_sach']."""
        vuot = float(kq["tong"]) - float(yc.ngan_sach)
        if vuot <= 1 or not bu_:
            return
        xep = {x.get("ma") for n_ in kq["ngay"] for x in n_.get("lich", [])}
        ten = [self.dd[k]["ten"] for k in bu_ if k in xep]
        kq["vuot_ngan_sach"] = dict(so_tien=vuot, diem=ten)
        kq["canh_bao"] = [f"Vượt ngân sách {_so_tien(vuot)} vì bạn chủ động thêm {', '.join(ten) or 'điểm xa'} (đi lại + vé "
                          f"tới điểm xa ước tính {_so_tien(sum(bu_[k] for k in bu_ if k in xep))}) – muốn rẻ hơn: đi xe máy / "
                          "xe khách / tour ghép, hoặc bỏ bớt điểm khác."] + list(kq.get("canh_bao") or [])

    def ve_nhom(self, k, yc):
        """Tien ve ca nhom theo doi tuong: nguoi lon / tre 6-11 / tre duoi 6. Diem chua co gia tre em co nguon -> tinh
        gia nguoi lon (an toan cho ngan sach). Gia theo thuyen: khong phan biet."""
        if k in self.gia_thuyen:
            return self.tien_ve(k, yc.so_nguoi, yc.khach)
        if k in self.ve_tuy_chon and "tiet_kiem" in (yc.muc_an, yc.hang_ks):
            return 0.0                                   # di dao pho co khong can ve (chon muc tiet kiem)
        d, g = self.dd[k], self.gia_1(k, yc.khach)
        tre = max(0, min(yc.so_tre_em, yc.so_nguoi))
        nho = max(0, min(yc.so_tre_nho, yc.so_nguoi - tre))
        r = self.gia_theo_ngay(k)
        if r is not None:                                # gia mua: tre em theo dong gia mua (khong co -> gia nguoi lon)
            gt = float(r["gia_tre"]) if r.get("gia_tre") is not None else g
            return (yc.so_nguoi - tre - nho) * g + (tre + nho) * gt
        return (yc.so_nguoi - tre - nho) * g + tre * d.get("gia_tre", g) + nho * d.get("gia_tre_nho", d.get("gia_tre", g))

    def ten_vung(self, vung):
        return self.cp.loc[vung, "ten_vung"]

    def chi_phi_co_dinh(self, yc):
        c = self.cp.loc[yc.vung]
        so_phong = math.ceil(max(1, yc.so_nguoi - yc.so_tre_nho) / 2)       # tre duoi 6 tuoi ngu chung phong
        phong = yc.so_dem * so_phong * float(c[f"ks_{yc.hang_ks}"])
        an = yc.so_ngay * yc.so_nguoi * float(c[f"an_{yc.muc_an}"])
        return dict(luu_tru=phong, an_uong=an, so_phong=so_phong, gia_phong=float(c[f"ks_{yc.hang_ks}"]),
                    an_nguoi_ngay=float(c[f"an_{yc.muc_an}"]))

    def taxi(self, km, so_nguoi, vung):
        """Cuoc taxi (dong) cho ca nhom theo bang gia GrabCar 4 cho: gia mo cua cho km dau + gia moi km."""
        c = self.cp.loc[vung]
        mot_xe = float(c["taxi_mo_cua"]) + max(0.0, km - float(c["taxi_km_dau"])) * float(c["taxi_moi_km"])
        return mot_xe * math.ceil(so_nguoi / 4)

    def phuong_tien(self, yc):
        """(ten, co_dinh_ngay, ham_tien(km), ham_phut(km)) cua phuong tien nguoi dung chon; <= 1 km luon di bo."""
        pt = yc.phuong_tien if self.thuc_te else "taxi"
        if pt == "xe_may":
            so_xe = math.ceil(yc.so_nguoi / NGUOI_MOI_XE_MAY)
            return (pt, 0.0 if getattr(yc, "xe_may_tu_chay", False) else THUE_XE_MAY * so_xe,   # xe cua minh: khong thue
                    lambda km: 0.0 if km <= DI_BO_TOI_DA_KM else km * XANG_XE_MAY_KM * so_xe,
                    lambda km: km / TOC_DO_DI_BO * 60.0 if km <= DI_BO_TOI_DA_KM else 2.0 + km / (25.0 if km <= 15 else 35.0) * 60.0)
        if pt == "xe_rieng":
            so_xe = math.ceil(yc.so_nguoi / 7)
            he_so = HE_SO_XE_7_CHO if yc.so_nguoi > 4 else 1.0
            return (pt, XE_RIENG_NGAY * he_so * so_xe,
                    lambda km: 0.0 if km <= DI_BO_TOI_DA_KM else km * XE_RIENG_KM * he_so * so_xe,
                    lambda km: km / TOC_DO_DI_BO * 60.0 if km <= DI_BO_TOI_DA_KM else km / (22.0 if km <= 15 else 35.0) * 60.0)
        return ("taxi", 0.0, lambda km: 0.0 if km <= DI_BO_TOI_DA_KM else self.taxi(km, yc.so_nguoi, yc.vung), self.phut_di)

    @staticmethod
    def phut_di(km):
        if km <= DI_BO_TOI_DA_KM:
            return km / TOC_DO_DI_BO * 60.0
        toc_do = 22.0 if km <= 15 else 35.0                    # noi thanh / duong dai
        return 5.0 + km / toc_do * 60.0                        # + 5 phut goi xe

    def khung(self, k, thu):
        """(mo, dong, phut, he_so_thuong, ghi_chu) cua dia diem k vao thu `thu`; None neu hom do KHONG di duoc
        (su kien chi co vao mot so ngay, vd show Teh Dar nghi T2, T6)."""
        d = self.dd[k]
        ska = SU_KIEN_AM.get(d["ten"]) if self.thuc_te else None
        am = getattr(self, "am_hom_nay", None)
        if ska and am is not None:                       # SU KIEN AM LICH (vd dem pho co 14 am lich)
            if am == ska[0]:
                return d["mo_phut"], d["dong_phut"], d["phut"], 1.0, ska[1]
            if ska[0] in getattr(self, "am_con_lai", set()):
                return None                              # de danh cho dem su kien sau trong chuyen (cung vung)
        sk = self.su_kien.get(k) if self.thuc_te else None
        if not sk:
            return d["mo_phut"], d["dong_phut"], d["phut"], 1.0, ""
        if thu in sk["thu"]:
            return sk["mo"], sk["dong"], sk["phut"], 1.0, sk["ghi_chu"]
        if sk["chi_ngay"] or (sk["thu"] & getattr(self, "thu_con_lai", set())):
            return None                                  # khong co su kien hom nay / DE DANH cho ngay co su kien sau
        return (d["mo_phut"], d["dong_phut"], d["phut"], HE_SO_NGAY_KHONG_SU_KIEN,
                f"{TEN_THU[thu]} không có sự kiện – {sk['ghi_chu']}")

    def dat_am_lich(self, yc, i, con):
        """ngay thu i cua chuyen (tinh tu ngay bat dau) va con (so ngay CON LAI cung vung sau hom nay) -> dat
        am_hom_nay / am_con_lai cho khung()."""
        self.am_hom_nay, self.am_con_lai = None, set()
        self.ngay_gia = None
        if not yc.ngay_bat_dau:
            return
        import datetime as _dt
        from am_lich import am_lich
        d0 = _dt.date.fromisoformat(yc.ngay_bat_dau)
        self.ngay_gia = d0 + _dt.timedelta(days=i)              # gia ve theo ngay (gia_theo_ngay)
        am = lambda x: am_lich(*(lambda d_: (d_.day, d_.month, d_.year))(d0 + _dt.timedelta(days=x)))[0]
        self.am_hom_nay = am(i)
        self.am_con_lai = {am(i + x) for x in range(1, con + 1)}

    def dat_thoi_tiet(self, yc, i, vung):
        """du bao thuc te (WeatherAPI.com, 3 ngay) cho ngay thu i cua chuyen o vung -> tt_hom_nay (None neu khong biet ngay / ngoai
        16 ngay du bao / mat mang -> dung khi hau trung binh)."""
        self.tt_hom_nay = None
        if not (self.thuc_te and yc.ngay_bat_dau and getattr(self, "dung_du_bao", True)):
            return
        import datetime as _dt
        from thoi_tiet import ngay_du_bao
        self.tt_hom_nay = ngay_du_bao(vung, _dt.date.fromisoformat(yc.ngay_bat_dau) + _dt.timedelta(days=i))

    def khu_o(self, vung):
        """[(ten, lat, lon, i)] cac khu o cua vung (None neu vung chi co 1 khu / che do cu)."""
        if not self.thuc_te or vung not in KHU_O:
            return None
        c, ds = self.cp.loc[vung], []
        for i, (ten, dd) in enumerate(KHU_O[vung]):
            if dd is None:
                ds.append((f"{ten} ({c['khu_khach_san']})", float(c["khach_san_lat"]), float(c["khach_san_lon"]), i, "ks"))
            else:
                k = next((k for k, r in enumerate(self.dd) if r["ten"] == dd and r["vung"] == vung), None)
                if k is None:
                    return None
                ds.append((f"{ten} (gần {dd[0].lower() + dd[1:]})", self.dd[k]["lat"], self.dd[k]["lon"], i, "ks"))
        return ds

    def de_lai(self, yc, goc, dich, ks):
        """Diem BAT BUOC o khu khac (khong phai khu dem truoc / dem nay) ma con ngay o khu do -> de lai cho ngay do
        (khong ep xep hom nay roi chay 50 km)."""
        khu = self.khu_o(yc.vung)
        if goc is None or not ks or not khu:
            return set()
        duoc = {goc[3], (dich if dich is not None else goc)[3]}
        return {k for k in ks if self.khu_cua(khu, k) not in duoc
                and self.khu_cua(khu, k) in getattr(self, "khu_con_lai", set())}

    def khu_cua(self, khu, k):
        return int(np.argmin([haversine_vec(lat, lon, self.dd[k]["lat"], self.dd[k]["lon"]) for _, lat, lon, *_ in khu]))

    def chia_khu(self, yc, xet_den=True, xet_ve=True):
        """Chia DEM theo khu o: ty le dem o moi khu = ty le DIEM THUONG (mo hinh hanh vi + noi tieng + so thich + cau
        nhap) cua cac diem nguoi dung nhieu kha nang di nhat thuoc khu do. O khu gan san bay / ga (khu 0) truoc.
        Tra ve [(goc, dich)] cho tung ngay hoac None."""
        khu = self.khu_o(yc.vung)
        if not khu or yc.so_dem < 1:
            return None
        ds = [k for k in self.dia_diem_vung(yc.vung, yc.gom_tu_dong) if k not in yc.tranh and k not in self.cha
              and k not in self.chi_di_qua and yc.so_thich.get(self.dd[k]["nhom"], 1) > 0]
        th, _, _ = self.phan_thuong(yc, ds, [], yc.gio_bat_dau / 60, yc.thu_bat_dau % 7)
        th = np.array(th, float) + np.array([10.0 if k in yc.bat_buoc else 0.0 for k in ds])
        top = np.argsort(-th)[: max(3, yc.so_ngay * max(int(yc.toi_da_diem), 3))]
        g = np.array([self.khu_cua(khu, ds[i]) for i in top])
        ty_le = np.array([th[top][g == i].sum() for i in range(len(khu))]) / max(th[top].sum(), 1e-12)
        dem = np.floor(ty_le * yc.so_dem).astype(int)
        while dem.sum() < yc.so_dem:
            dem[int(np.argmax(ty_le * yc.so_dem - dem))] += 1
        dem_khu = [i for i in range(len(khu)) for _ in range(dem[i])]
        gan = lambda ma: int(np.argmin([haversine_vec(DIEM_DEN_VE[ma][1], DIEM_DEN_VE[ma][2], k[1], k[2]) for k in khu]))
        if xet_ve and yc.gio_ve and yc.noi_ve in DIEM_DEN_VE and yc.gio_ve - DIEM_DEN_VE[yc.noi_ve][4] < 12 * 60:
            i = gan(yc.noi_ve)                              # VE SOM: dem cuoi o khu gan san bay / ga
            dem_khu = sorted(dem_khu, key=lambda x: x == i) if i in dem_khu else dem_khu[:-1] + [i]
        if xet_den and yc.gio_den and yc.noi_den in DIEM_DEN_VE and yc.gio_den + DIEM_DEN_VE[yc.noi_den][3] > 18 * 60:
            dem_khu[0] = gan(yc.noi_den)                    # DEN MUON: dem dau o khu gan san bay / ga
        self.ty_le_khu = dict(zip([k[0] for k in khu], ty_le.round(2).tolist()))
        return [(khu[dem_khu[min(d - 1, len(dem_khu) - 1)] if d > 0 else dem_khu[0]],
                 khu[dem_khu[min(d, len(dem_khu) - 1)]]) for d in range(yc.so_ngay)]

    def ks_mac_dinh(self, vung):
        c = self.cp.loc[vung]
        return (str(c["khu_khach_san"]), float(c["khach_san_lat"]), float(c["khach_san_lon"]), 0, "ks")

    def ngay_den_ve(self, yc, yc_ngay, la_dau, la_cuoi, goc, dich):
        """NGAY DEN: xuat phat tu san bay / ga (gio den + lay hanh ly), ve khach san dem dau; NGAY VE: tu khach san dem
        cuoi toi san bay / ga, co mat truoc gio di. Tra ve (yc_ngay, goc, dich, an_sang)."""
        an_sang = True
        if not self.thuc_te:
            return yc_ngay, goc, dich, an_sang
        khu = self.khu_o(yc_ngay.vung)

        def diem(ma, gio, den):
            ten, lat, lon, ra, truoc = DIEM_DEN_VE[ma]
            i = int(np.argmin([haversine_vec(lat, lon, k[1], k[2]) for k in khu])) if khu else 0
            nhan = f"{ten} (đến {_dong_ho(gio)})" if den else f"{ten} (khởi hành {_dong_ho(gio)})"
            return (nhan, lat, lon, i, "den" if den else "ve"), (ra if den else truoc)

        if la_dau and yc.gio_den and yc.noi_den in DIEM_DEN_VE:
            goc, ra = diem(yc.noi_den, yc.gio_den, True)
            dich = dich or self.ks_mac_dinh(yc_ngay.vung)
            yc_ngay = replace(yc_ngay, gio_bat_dau=yc.gio_den + ra)
            an_sang = False
        if la_cuoi and yc.gio_ve and yc.noi_ve in DIEM_DEN_VE:
            dich, truoc = diem(yc.noi_ve, yc.gio_ve, False)
            goc = goc or self.ks_mac_dinh(yc_ngay.vung)
            yc_ngay = replace(yc_ngay, gio_ket_thuc=min(yc_ngay.gio_ket_thuc, yc.gio_ve - truoc))
        if la_dau and getattr(yc, "gio_bd_ngay_dau", 0):     # di tu nha: toi noi + gui do / nhan phong
            yc_ngay = replace(yc_ngay, gio_bat_dau=max(yc_ngay.gio_bat_dau, yc.gio_bd_ngay_dau))
            an_sang = an_sang and yc.gio_bd_ngay_dau <= 9 * 60
        if la_cuoi and getattr(yc, "gio_kt_ngay_cuoi", 0):   # ve nha: roi diem den kip ve truoc GIO_VE_NHA
            yc_ngay = replace(yc_ngay, gio_ket_thuc=max(yc_ngay.gio_bat_dau,
                                                         min(yc_ngay.gio_ket_thuc, yc.gio_kt_ngay_cuoi)))
        con = yc_ngay.gio_ket_thuc - yc_ngay.gio_bat_dau
        if con < 120:                                         # qua it thoi gian -> chi di chuyen, khong tham quan
            yc_ngay = replace(yc_ngay, toi_da_diem=0)
            if con < 60 and goc is not None and goc[4] == "den":   # den muon: tu san bay / ga ve thang khach san
                yc_ngay = replace(yc_ngay, gio_ket_thuc=yc_ngay.gio_bat_dau + 90)
            elif con < 60:                                   # ve som: roi khach san ~1 gio truoc gio co mat
                yc_ngay = replace(yc_ngay, gio_bat_dau=max(0, yc_ngay.gio_ket_thuc - 60))
                an_sang = an_sang and yc_ngay.gio_bat_dau >= 6 * 60 + 50
        return yc_ngay, goc, dich, an_sang

    # ------------------------------------------------------------------ KHI HAU THAT (Open-Meteo / ERA5 2015-2024)
    def _khi_hau(self):
        if not hasattr(self, "_kh"):
            f = os.path.join(GOC, "ung_dung", "khi_hau_thang.csv")
            self._kh = None
            if os.path.exists(f):
                k = pd.read_csv(f)
                k["vung"] = k["diem"].map({"da_nang": "da_nang_hoi_an", "hoi_an": "da_nang_hoi_an", "hue": "hue"})
                # vung Da Nang - Hoi An: lay muc BAT LOI hon giua 2 diem do (than trong)
                self._kh = k.groupby(["vung", "thang"]).agg(mua_tb_mm=("mua_tb_mm", "max"),
                                                            p_mua=("ngay_mua_lon", "max"),
                                                            p_nong=("ngay_nang_nong", "max"),
                                                            tmax=("tmax_tb", "min")).reset_index()
            f_tq = os.path.join(GOC, "data_vn", "toan_quoc", "khi_hau_vung_thang.csv")   # cung nguon ERA5, tam vung
            if getattr(self, "toan_quoc", False) and os.path.exists(f_tq):
                t = pd.read_csv(f_tq, encoding="utf-8-sig").rename(columns={"ma_vung": "vung", "ngay_mua_lon": "p_mua",
                                                                            "ngay_nang_nong": "p_nong",
                                                                            "tmax_tb": "tmax"})
                t = t[t.vung.isin(self.cp.index) & ~t.vung.isin(set(self._kh.vung) if self._kh is not None else set())]
                self._kh = pd.concat([self._kh, t[["vung", "thang", "mua_tb_mm", "p_mua", "p_nong", "tmax"]]],
                                     ignore_index=True)
        return self._kh

    def khi_hau(self, vung, thang):
        kh = self._khi_hau()
        if kh is None or not thang:
            return None
        r = kh[(kh.vung == vung) & (kh.thang == thang)]
        if r.empty:
            return None
        r = r.iloc[0]
        return dict(mua_tb_mm=float(r.mua_tb_mm), p_mua=float(r.p_mua), p_nong=float(r.p_nong), tmax=float(r.tmax),
                    muc_mua=float(r.p_mua) / max(float(kh[kh.vung == vung].p_mua.max()), P_MUA_THAM_CHIEU))

    def muc_mua(self, vung, thang):
        """0..1: muc mua mua bao cua thang so voi thang mua nhieu nhat cua vung (du lieu that); khong co du lieu ->
        1 neu thang thuoc THANG_MUA_MUA."""
        kh = self.khi_hau(vung, thang)
        if kh is None:
            return 1.0 if thang in THANG_MUA_MUA else 0.0
        return kh["muc_mua"]

    def mua_bao(self, vung, thang):
        """mua bao - lu mien Trung: vung MIEN_TRUNG, thang 9-12, >= P_MUA_THAM_CHIEU so ngay mua to (ERA5)."""
        if vung not in MIEN_TRUNG or thang not in (9, 10, 11, 12):
            return False
        kh = self.khi_hau(vung, thang)
        return bool(kh) and kh["p_mua"] >= P_MUA_THAM_CHIEU

    def danh_gia_thang(self, vung, thang):
        """Thang `thang` co hop di `vung` khong (khi hau ERA5 2015-2024) -> dict(mua: MUA LON nhieu ngay (>= P_MUA_THAM_CHIEU
        so ngay mua to - dung de XEP SAU trong goi y vung), mua_mua: mua mua theo muc tuong doi cua vung (muc_mua >=
        MUC_MUA_CANH_BAO, nhu canh bao trong lich), bien: 'tot' / 'lanh' / 'mua' (mua rao) / 'dong' / None (vung khong co
        >= 2 diem bien), ly_do: [chuoi ngan cho the goi y]). Dung chung cho goi y vung, tim theo cau, hieu cau.
        Nguong mua lon dung TUYET DOI: ban dau dung muc tuong doi -> mua mua mien Nam (mua rao, 8-12 % so ngay mua to) cung
        bi day xuong, 26 % lua chon that cua du khach roi vao vung bi day (results/xep_tang_khi_hau.md)."""
        kh = self.khi_hau(vung, thang)
        if kh is None:
            return dict(mua=False, mua_mua=False, bao=False, bien=None, ly_do=[], muc_mua=0.0)
        mua_mua = kh["muc_mua"] >= MUC_MUA_CANH_BAO
        mua = kh["p_mua"] >= P_MUA_THAM_CHIEU
        co_bien = sum(1 for k in self.dia_diem_vung(vung) if self.the_cua(k) == "bien") >= 2
        bien = None
        if co_bien:
            bien = ("dong" if mua else "mua" if mua_mua else
                    "lanh" if np.isfinite(kh["tmax"]) and kh["tmax"] < TMAX_TAM_BIEN else "tot")
        ly_do = []
        bao = mua and vung in MIEN_TRUNG and thang in (9, 10, 11, 12)     # mua bao - lu mien Trung: rui ro an toan
        if mua:
            ly_do.append(f"⚠ tháng {thang} mưa {'bão' if bao else 'lớn'} (~{kh['p_mua']:.0%} số ngày mưa to)"
                         + (" – biển động, không hợp tắm biển" if co_bien else ""))
        elif mua_mua:
            ly_do.append(f"🌦️ tháng {thang} mùa mưa – chủ yếu mưa rào (~{kh['p_mua']:.0%} số ngày mưa to)")
        elif bien == "lanh":
            ly_do.append(f"🌊 tháng {thang} trưa ~{kh['tmax']:.0f}°C – nước biển lạnh, hợp ngắm vịnh hơn tắm biển")
        elif bien == "tot":
            ly_do.append(f"🏖️ tháng {thang} hợp tắm biển (ít mưa, trưa ~{kh['tmax']:.0f}°C)")
        return dict(mua=mua, mua_mua=mua_mua, bao=bao, bien=bien, ly_do=ly_do, muc_mua=kh["muc_mua"])

    def nang_nong(self, vung, thang):
        kh = self.khi_hau(vung, thang)
        if kh is None:
            return thang in THANG_NANG
        return kh["p_nong"] >= NGUONG_NANG_NONG

    def canh_bao(self, yc, kq):
        """Canh bao thuc te cho ca chuyen (mua mua bao, nang nong, quy dinh xe)."""
        cb = []
        ten_lich = {x.get("ten") for n in kq.get("ngay", []) for x in n.get("lich", [])}
        if self.thuc_te and yc.phuong_tien == "xe_may" and "Bán đảo Sơn Trà" in ten_lich:
            cb.append("Bán đảo Sơn Trà: xe tay ga không được lên quá chùa Linh Ứng (xe số được lên đỉnh Bàn Cờ); đường "
                      "lên núi mở 7:30–17:30 (tháng 10–2) hoặc 7:30–18:30 (tháng 3–9).")
        vung_ = set(kq.get("tuyen") or [yc.vung])
        if self.thuc_te and yc.ngay_bat_dau:          # CHUYEN TRUNG KY NGHI LE (thu vien holidays, 22/11/2026)
            import datetime as _dt
            d0 = _dt.date.fromisoformat(yc.ngay_bat_dau)
            le = [(d_, ngay_le_vn(d_.year)[d_]) for d_ in (d0 + _dt.timedelta(days=i) for i in range(len(kq.get("ngay", []))))
                  if d_ in ngay_le_vn(d_.year)]
            if le:
                cb.append("Chuyến đi trùng kỳ nghỉ lễ: " + ", ".join(f"{d_:%d/%m} {t}" for d_, t in le) + " – điểm tham quan "
                          "và đường đi thường đông, giá phòng, vé xe / máy bay cao hơn ngày thường; nên đặt chỗ sớm và đến "
                          "các điểm nổi tiếng từ sáng sớm.")
                if any("Nguyên Đán" in t or "29 Tết" in t for _, t in le):       # khong tinh Tet Duong lich
                    cb.append("Dịp Tết Nguyên Đán: nhiều quán ăn, cửa hàng nghỉ từ giao thừa đến khoảng mùng 3–mùng 5; một "
                              "số điểm tham quan đổi giờ mở cửa – kiểm tra trước khi đi.")
        for n_ in kq.get("ngay", []):                 # diem SU KIEN nguoi dung muon xem bi xep vao ngay KHONG co su kien
            for x in n_.get("lich", []):
                k_ = x.get("ma")
                if (self.thuc_te and k_ in yc.bat_buoc and k_ in self.su_kien
                        and n_.get("thu") not in self.su_kien[k_]["thu"]):
                    sk = self.su_kien[k_]
                    cb.append(f"Bạn muốn xem {self.dd[k_]['ten']} nhưng chuyến ở vùng này vào {TEN_THU[n_['thu']]} – "
                              f"sự kiện chỉ có {', '.join(TEN_THU[t] for t in sorted(sk['thu']))} "
                              f"({sk['ghi_chu']}). Hãy đổi ngày khởi hành nếu muốn xem.")
        if self.thuc_te and yc.ngay_bat_dau and "da_nang_hoi_an" in vung_:      # DEM PHO CO (14 am lich)
            import datetime as _dt
            from am_lich import am_lich
            d0 = _dt.date.fromisoformat(yc.ngay_bat_dau)
            ngay_v = [d0 + _dt.timedelta(days=i) for i, n_ in enumerate(kq.get("ngay", []))
                      if n_.get("vung", yc.vung) == "da_nang_hoi_an"]
            trung = [d_ for d_ in ngay_v if am_lich(d_.day, d_.month, d_.year)[0] == 14]
            if trung:
                cb.append(f"Đêm {trung[0]:%d/%m} là 14 âm lịch – Đêm phố cổ Hội An (tắt đèn điện, chỉ thắp đèn lồng, "
                          "thả hoa đăng sông Hoài); lịch đã để phố cổ vào tối hôm đó.")
            else:
                gan = next((d0 + _dt.timedelta(days=x) for x in range(0, 31)
                            if am_lich(*(lambda d_: (d_.day, d_.month, d_.year))(d0 + _dt.timedelta(days=x)))[0] == 14),
                           None)
                if gan:
                    cb.append(f"Chuyến không trùng Đêm phố cổ Hội An (14 âm lịch hằng tháng); đêm gần nhất: {gan:%d/%m/%Y}.")
        if self.thuc_te and "da_nang_hoi_an" in vung_ and yc.phuong_tien == "taxi":
            cb.append(f"Đi giữa Đà Nẵng và Hội An có thể đi xe buýt liên tỉnh (tuyến LK02, khoảng "
                      f"{XE_BUYT_DN_HA[0]:,}–{XE_BUYT_DN_HA[1]:,} đ/người/lượt, {XE_BUYT_DN_HA[2]}, 15–30 phút/chuyến) "
                      "thay cho taxi nếu muốn tiết kiệm; lịch đang tính theo taxi.".replace(",", "."))
        co_dbao = [n_ for n_ in kq.get("ngay", []) if n_.get("thoi_tiet")]
        if self.thuc_te and co_dbao:                      # DU BAO THUC TE cho cac ngay trong tam 16 ngay
            from thoi_tiet import luc_cap_nhat, nguon_vung
            luc = luc_cap_nhat(co_dbao[0].get("vung", yc.vung))
            cb.append(f"Thời tiết theo dự báo thực tế {nguon_vung(co_dbao[0].get('vung', yc.vung))} cho "
                      f"{len(co_dbao)}/{len(kq['ngay'])} ngày"
                      + (f" (cập nhật {luc.replace('T', ' ')})" if luc else "") + "; các ngày khác dùng khí hậu trung bình "
                      "2015–2024. Dự báo thay đổi – mở lại app trước ngày đi để lập lịch theo dự báo mới nhất.")
        so_lieu = []
        for v_ in sorted(vung_):
            kh_ = self.khi_hau(v_, yc.thang)
            if kh_:
                so_lieu.append(f"{self.ten_vung(v_)}: mưa TB {kh_['mua_tb_mm']:.0f} mm/tháng, ~{kh_['p_mua']:.0%} số ngày "
                               f"mưa to ≥ 20 mm, ~{kh_['p_nong']:.0%} số ngày nắng nóng ≥ 35 °C")
        nguon_kh = (" (số liệu tháng " + str(yc.thang) + " – " + "; ".join(so_lieu) +
                    "; Open-Meteo/ERA5 2015–2024)") if so_lieu else ""
        muc = max((self.muc_mua(v_, yc.thang) for v_ in vung_), default=0.0)
        if self.thuc_te and muc >= MUC_MUA_CANH_BAO:
            rieng = ("phố cổ Hội An có thể ngập (thường tháng 10–11), tàu ra Cù Lao Chàm có thể tạm dừng, "
                     if "da_nang_hoi_an" in vung_ else "")
            mua_ = [v_ for v_ in sorted(vung_) if self.muc_mua(v_, yc.thang) >= MUC_MUA_CANH_BAO]
            noi_ = ("miền Trung" if set(mua_) <= MIEN_TRUNG else ", ".join(self.ten_vung(v_) for v_ in mua_))
            cb.append(f"Tháng {yc.thang} là mùa mưa{' bão' if set(mua_) & MIEN_TRUNG else ''} ở {noi_}{nguon_kh}: "
                      f"{rieng}mưa lớn có thể gây ngập cục bộ, "
                      "biển động. Lịch đã giảm ưu tiên biển, đảo, núi và ưu tiên điểm trong nhà – hãy xem dự báo thời "
                      "tiết trước mỗi ngày.")
        elif self.thuc_te and muc >= MUC_MUA_CANH_BAO / 2:
            cb.append(f"Tháng {yc.thang} có thể có mưa to vài ngày{nguon_kh}; lịch đã giảm nhẹ ưu tiên biển, đảo, núi.")
        # APP TOAN QUOC: minh bach phan chi phi la uoc luong (vung chua co gia rieng, diem chua co gia ve co nguon)
        uoc_vung = [self.ten_vung(v_) for v_ in sorted(vung_) if str(self.cp.loc[v_, "ghi_chu"]).startswith("CHƯA CÓ GIÁ RIÊNG")]
        if uoc_vung:
            cb.append(f"{', '.join(uoc_vung)}: chưa có số liệu giá phòng / ăn uống riêng của vùng – đang tính theo mức "
                      "CAO NHẤT của các vùng đã có (để không vượt ngân sách); vị trí khách sạn lấy ở tâm vùng.")
        uoc_ve = sorted({x.get("ten") for n_ in kq.get("ngay", []) for x in n_.get("lich", [])
                         if x.get("ma") is not None and "Chưa có giá vé có nguồn" in str(self.dd[x["ma"]].get("ghi_chu", ""))})
        if uoc_ve:
            cb.append(f"{len(uoc_ve)} điểm chưa có giá vé có nguồn ({', '.join(uoc_ve[:4])}{'…' if len(uoc_ve) > 4 else ''}): "
                      "đang tính theo giá phổ biến của điểm cùng loại (trung vị giá có nguồn; chùa, chợ, bãi biển: "
                      "miễn phí) – giá thật có thể khác.")
        for v_ in sorted(vung_):                      # vung IT DIEM (app chi giu diem co toa do xac nhan) -> ngay trong
            ng_v = [n_ for n_ in kq.get("ngay", []) if n_.get("vung", yc.vung) == v_]
            trong = sum(1 for n_ in ng_v if not any(x.get("loai_nut") == "dia_danh" for x in n_.get("lich", [])))
            so_dd = len(self.dia_diem_vung(v_, yc.gom_tu_dong))
            if trong and so_dd <= SUC_CHUA_NGAY * len(ng_v):
                cb.append(f"{self.ten_vung(v_)} chỉ có {so_dd} điểm tham quan đã xác minh tọa độ trong ứng dụng nên "
                          f"{trong}/{len(ng_v)} ngày ở đây chưa có điểm tham quan (để nghỉ / tự khám phá) – nên bớt ngày "
                          "ở vùng này hoặc ghép thêm vùng lân cận.")
        if self.thuc_te and yc.thong_tha:
            db = doc_bac()
            doc = [f"{x} ({db[x]['ghi_chu']}" + (f"; có {db[x]['ho_tro']}" if db[x]["ho_tro"] else "") + ")"
                   for x in sorted(set(ten_lich)) if x in db]
            cb.append("Nhịp thong thả (đi cùng người lớn tuổi / trẻ nhỏ): tối đa " + str(yc.toi_da_diem) +
                      " điểm mỗi ngày, có thời gian nghỉ trưa." +
                      (f" Lưu ý điểm phải leo bậc / dốc: {'; '.join(doc)}." if doc else ""))
        if self.thuc_te and getattr(yc, "xe_lan", False):
            ds_ = sorted(set(ten_lich))
            co = [x for x in ds_ if muc_xe_lan(x, next((d["vung"] for d in self.dd if d["ten"] == x), ""))[0]]
            kho = [x for x in ds_ if muc_xe_lan(x, next((d["vung"] for d in self.dd if d["ten"] == x), ""))[0]
                   in ("no", "doc_nhieu")]
            cb.append(f"Đi bằng xe lăn: {len(co)}/{len(ds_)} điểm trong lịch có thông tin tiếp cận (OpenStreetMap / bảng "
                      "leo bậc), các điểm còn lại chưa có dữ liệu – nên gọi trước hỏi lối vào."
                      + (f" Khó cho xe lăn: {', '.join(kho)} (bạn đã chọn hoặc không có điểm thay)." if kho else ""))
        if self.thuc_te and not yc.thong_tha and any(self.nang_nong(v_, yc.thang) for v_ in vung_):   # nhu truoc: elif
            cb.append(f"Tháng {yc.thang} nắng nóng{nguon_kh}: nên tránh hoạt động ngoài trời khoảng 11:00–14:00, "
                      "mang nước, kem chống nắng.")
        return cb

    def ngu_canh(self, ma, cu):
        """ngu canh cho ngay sau: 3 diem cuoi da ghe (mo hinh moi: chi so dia diem; mo hinh cu: chi so catalog tour)."""
        if self.hv:
            return list(ma[-3:]) if ma else cu
        idx = [self.dd[k]["idx"][0] for k in ma if self.dd[k]["idx"]]
        return idx[-3:] if idx else cu

    def phan_thuong(self, yc, ds, prefix_idx, gio, thu):
        if self.hv and self._mo_hinh_dong is not None:  # CHAM DIEM DONG (lap_ngay): diem da chuan [0, 1] theo ngu canh lich
            mo_hinh = np.array([self._mo_hinh_dong[k] for k in ds])
            pho_bien = np.array([float(self.hv.so_nguoi[k]) for k in ds])
        elif self.hv:                                   # MO HINH HANH VI MOI: diem cho moi dia diem chua ghe
            mua = (yc.thang - 1) // 3 if yc.thang else None
            # KHOP VOI LUC HUAN LUYEN: prefix_idx = diem da di TRONG NGAY (dau ngay: diem gan khach san nhat - dai dien
            # vi tri xuat phat), truoc = diem cua CAC NGAY TRUOC trong chuyen (truoc day dua nham vao prefix)
            truoc = tuple(getattr(self, "truoc_chuyen", ()))
            if prefix_idx is None:
                # DAU NGAY: mo hinh doan "diem TIEP THEO" (dac trung khoang cach manh) -> neu chi lay 1 diem xuat phat gan
                # khach san thi thien ve diem gan do. Lay TRUNG BINH CO TRONG SO du doan khi bat dau tu 10 diem pho bien
                # nhat chua di (trong so = muc pho bien) ~ "kha nang diem nay duoc ghe trong ngay".
                pb_ = np.maximum(chuan(np.log1p(self.so_tour[ds])), chuan(np.log1p(self.so_yfcc[ds])))
                cho = [ds[i] for i in np.argsort(-pb_) if ds[i] not in set(truoc)][:SO_DIEM_XUAT_PHAT]
                tong_, w_ = np.zeros(len(ds)), np.zeros(len(ds))
                for p_ in cho:
                    d1 = self.hv.diem(ds, [p_], gio, mua, truoc=truoc)
                    v_ = np.array([d1.get(k, np.nan) for k in ds])
                    ok_ = np.isfinite(v_)
                    wp = float(pb_[ds.index(p_)]) + 1e-6
                    tong_[ok_] += wp * v_[ok_]
                    w_[ok_] += wp
                tho = np.where(w_ > 0, tong_ / np.maximum(w_, 1e-12), np.nan)
            else:
                d = self.hv.diem(ds, prefix_idx, gio, mua, truoc=truoc)
                tho = np.array([d.get(k, np.nan) for k in ds])
            tho = np.where(np.isnan(tho), np.nanmedian(tho) if np.isfinite(tho).any() else 0.0, tho)
            # diem THO cua LightGBM xep hang co the AM -> chuan hoa MIN-MAX ve [0, 1] (chuan() = x / max chi dung cho x >= 0;
            # dung no voi diem am lam meo / doi dau diem hanh vi - loi cu, sua 22/10/2026)
            mo_hinh = (tho - tho.min()) / max(tho.max() - tho.min(), 1e-12)
            pho_bien = np.array([float(self.hv.so_nguoi[k]) for k in ds])
        else:
            p2 = self.mh.diem(prefix_idx, gio, thu)
            mo_hinh = np.array([max((p2[i] for i in self.dd[k]["idx"]), default=0.0) for k in ds])
            pho_bien = np.array([sum(self.mh.pop[i] for i in self.dd[k]["idx"]) for k in ds])
        if self.bao_gom is not None and self.thuc_te:   # MO HINH BAO GOM (lich nhieu ngay): "diem co trong ngay tour cua vung"
            bg = np.array([self.bao_gom.get(k, np.nan) for k in ds])
            bg = np.where(np.isfinite(bg), bg, np.nanmin(bg) if np.isfinite(bg).any() else 0.0)
            mo_hinh = (bg - bg.min()) / max(bg.max() - bg.min(), 1e-12)
        base = ALPHA * chuan(mo_hinh) + (1 - ALPHA) * chuan(pho_bien)
        base = np.maximum(base, 0.05)                          # diem khong co trong du lieu tour van co the chon
        if yc.diem_cau:                                         # HUONG 2: ket hop cosine voi cau nguoi dung nhap
            cs = np.array([yc.diem_cau.get(k, 0.0) for k in ds])
            if cs.max() > cs.min():
                cs = (cs - cs.min()) / (cs.max() - cs.min())
            base = TRONG_SO_COSINE * cs + (1 - TRONG_SO_COSINE) * chuan(base)
            base = np.maximum(base, 0.02)
        if self.hv and self.thuc_te:                    # THUC TE: muc noi tieng + phat diem phu + thoi luong
            # muc noi tieng = LON HON giua nguon tour va nguon YFCC (diem ngoai pho it anh YFCC nhu lang Khai Dinh khong
            # bi keo xuong; diem pho bien voi du khach tu tuc nhung tour it ghe cung khong bi bo qua)
            noi_tieng = np.maximum(chuan(np.log1p(self.so_tour[ds])), chuan(np.log1p(self.so_yfcc[ds])))
            base = self.w_hv * mo_hinh + (1 - self.w_hv) * noi_tieng
            base = np.maximum(base, 0.05) * np.where(pho_bien > 0, 1.0, HE_SO_DIEM_PHU) * \
                np.where(self.so_tour[ds] > 0, 1.0, self.he_khong_tour)
            if yc.diem_cau:
                # diem CHA nhan diem khop cau CAO NHAT cua cac diem con (vd 'chua co' khop chua Linh Ung Non Nuoc ->
                # Ngu Hanh Son), vi diem con khong con duoc xep rieng
                cs = np.array([max([yc.diem_cau.get(k, 0.0)] + [yc.diem_cau.get(c, 0.0) for c in self.con.get(k, [])])
                               for k in ds])
                if cs.max() > cs.min():
                    cs = (cs - cs.min()) / (cs.max() - cs.min())
                base = TRONG_SO_COSINE * cs + (1 - TRONG_SO_COSINE) * chuan(base)
                base = np.maximum(base, 0.02)
            base = base * np.array([(self.dd[k]["phut"] / 60.0) ** MU_THOI_LUONG if k in self.phut_tin_cay else 1.0
                                    for k in ds])
            tt_ = getattr(self, "tt_hom_nay", None)       # DU BAO THUC TE cua hom nay (thoi_tiet.py) neu co
            if tt_ is not None and tt_.get("muc_mua") is None:
                tt_ = None                                # ngay di xa hon HAN_MUA: du bao mua chua dang tin -> khi hau TB
            muc_ = tt_["muc_mua"] if tt_ else self.muc_mua(yc.vung, yc.thang)
            if muc_ > 0:                                # MUA MUA BAO (theo MUC that): bien / dao / nui giam, trong nha tang
                def hs_mua(k):
                    if k in self.mua_mua:
                        return self.mua_mua[k]
                    if self.dd[k]["nhom"] == "Bảo tàng & nghệ thuật":
                        return HE_SO_TRONG_NHA_MUA_MUA
                    # ngay co DU BAO that: moi diem ngoai troi deu bi mua anh huong
                    if tt_:
                        return HE_SO_NGOAI_TROI_MUA if self.dd[k]["nhom"] in NHOM_NGOAI_TROI else 1.0
                    # khi hau TB (mua mua bao): bien / dao, nui cua diem chua co he so rieng
                    the_ = self.the_cua(k) if self.thuc_te else None
                    return HE_SO_BIEN_MUA_MUA if the_ == "bien" else HE_SO_NGOAI_TROI_MUA if the_ == "nui" else 1.0
                base = base * np.array([1.0 + muc_ * (hs_mua(k) - 1.0) for k in ds])
        he_so = np.array([HE_SO_SO_THICH[yc.so_thich.get(self.dd[k]["nhom"], 1)] for k in ds])
        if yc.ca_nhan:                                       # GOI Y THEO HANH VI cua nguoi dung trong app
            he_so = he_so * np.array([yc.ca_nhan.get(k, 1.0) for k in ds])
        if self.thuc_te and (yc.the or yc.thong_tha):
            he_so = he_so * np.array([(HE_SO_SO_THICH[2] if yc.the.get(self.the_cua(k), 1) == 2 else 1.0) *
                                      (HE_SO_DOC_BAC.get(doc_bac().get(self.dd[k]["ten"], {}).get("muc"), 1.0)
                                       if yc.thong_tha else 1.0) for k in ds])
        if self.thuc_te and getattr(yc, "xe_lan", False):
            he_so = he_so * np.array([HE_SO_XE_LAN.get(muc_xe_lan(self.dd[k]["ten"], self.dd[k]["vung"])[0], 1.0)
                                      for k in ds])
        return base * he_so, mo_hinh, pho_bien

    # ------------------------------------------------------------------
    def diem_dong(self, yc, ds, P, gio, tinh):
        """diem mo hinh hanh vi theo NGU CANH LICH P (thu tu trong ngay), chuan [0, 1]:
        diem P[j] (j >= 1): tien to P[:j]; diem chua chon: diem tiep theo sau ca P; P[0] / diem khong cham duoc: diem tinh."""
        mua = (yc.thang - 1) // 3 if yc.thang else None
        truoc = tuple(getattr(self, "truoc_chuyen", ()))
        vt = {k: i for i, k in enumerate(ds)}
        tho = np.full(len(ds), np.nan)
        for k, v in self.hv.diem(ds, P, gio, mua, truoc=truoc).items():
            tho[vt[k]] = v
        for j in range(1, len(P)):
            if P[j] in vt:
                v = self.hv.diem([P[j]], P[:j], gio, mua, truoc=truoc).get(P[j])
                if v is not None:
                    tho[vt[P[j]]] = v
        ok = np.isfinite(tho)
        if ok.sum() < 2:
            return np.asarray(tinh, float)
        mm = (tho - tho[ok].min()) / max(tho[ok].max() - tho[ok].min(), 1e-12)
        return np.where(ok, mm, tinh)

    def lap_ngay(self, yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, goc=None, dich=None):
        """Lap lich 1 ngay; neu bat CHAM DIEM DONG (so_vong_dong > 0): cham lai theo lich vua lap va giai lai."""
        ng = self._lap_ngay_tinh(yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, goc, dich)
        if not (self.hv and self.thuc_te and self.so_vong_dong > 0 and self.w_hv > 0) or yc.toi_da_diem == 0:
            return ng
        ds = self.dia_diem_vung(yc.vung, yc.gom_tu_dong)
        gio = yc.gio_bat_dau / 60
        _, tinh, _ = self.phan_thuong(yc, ds, prefix_idx or None, gio, thu)
        for _ in range(self.so_vong_dong):
            P = [x["ma"] for x in ng.get("lich", []) if x.get("loai_nut") == "dia_danh" and x.get("ma") is not None]
            if ng.get("loi") or not P:
                break
            dong = self.diem_dong(yc, ds, P, gio, tinh)
            self._mo_hinh_dong = dict(zip(ds, (1 - self.lam_dong) * tinh + self.lam_dong * dong))
            try:
                ng2 = self._lap_ngay_tinh(yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, goc, dich)
            finally:
                self._mo_hinh_dong = None
            if ng2.get("loi"):
                break
            P2 = [x["ma"] for x in ng2.get("lich", []) if x.get("loai_nut") == "dia_danh" and x.get("ma") is not None]
            ng = ng2
            if P2 == P:                                         # hoi tu
                break
        return ng

    def _lap_ngay_tinh(self, yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, goc=None, dich=None):
        """Lap lich 1 ngay. CHE DO THUC TE: diem TRON NGAY (>= 300 phut) phu kin khung an trua nen OR-Tools (bat buoc chen
        nghi an trua 11:00-14:00) khong xep duoc -> giai them phuong an 'ngay tron tai diem do' (an trua trong khu,
        + cac diem buoi toi) va chon phuong an co TONG DIEM THUONG cao hon."""
        ng = self._lap_ngay(yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, goc=goc, dich=dich)
        if not self.thuc_te or yc.toi_da_diem == 0:
            return ng
        ds = self.dia_diem_vung(yc.vung, yc.gom_tu_dong)
        tron = [k for k in ds if self.dd[k]["phut"] >= TRON_NGAY_PHUT and k not in da_tham and k not in yc.tranh
                and thu not in self.dd[k]["nghi_so"] and (yc.so_thich.get(self.dd[k]["nhom"], 1) > 0 or k in bat_buoc)]
        con_bb = [k for k in bat_buoc if k not in da_tham]
        con_bb = [k for k in con_bb if k not in self.de_lai(yc, goc, dich, con_bb)]
        toi = [k for k in ds if self.dd[k]["mo_phut"] >= 17 * 60]
        co_ng0 = {x.get("ma") for x in ng.get("lich", [])}
        for k in tron:
            if con_bb and k not in con_bb:                     # con diem bat buoc khac -> giu phuong an thuong
                continue
            if k in co_ng0 or self.ve_nhom(k, yc) > tran_chi_phi:  # TOI UU: da co trong lich / ve vuot tien ngay -> bo qua
                continue
            v = self._lap_ngay(yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc,
                               chi_dinh=set([k] + toi), an_trua_trong=k, goc=goc, dich=dich)
            co_ng = {x.get("ma") for x in ng.get("lich", [])}
            if not v.get("loi") and k in {x.get("ma") for x in v["lich"]} and (
                    v["thuong"] > ng.get("thuong", 0) or (k in con_bb and k not in co_ng)):   # giu diem bat buoc
                ng = v
        return ng

    def _lap_ngay(self, yc, thu, tran_chi_phi, da_tham, prefix_idx, bat_buoc, chi_dinh=None, an_trua_trong=None,
                  goc=None, dich=None):
        """Lap lich 1 ngay xuat phat va ket thuc o khach san. Tra ve dict lich + chi phi bien doi.
        chi_dinh: chi xet cac dia diem nay; an_trua_trong: an trua TRONG khu dia diem nay (khong chen nghi trua)."""
        c = self.cp.loc[yc.vung]
        lat0, lon0 = float(c["khach_san_lat"]), float(c["khach_san_lon"])
        ten0 = "Khách sạn (" + c["khu_khach_san"] + ")"
        if goc is not None:                                    # KHU O / NGAY DEN: xuat phat o khach san dem truoc / san bay
            ten0, lat0, lon0 = ("Khách sạn – " if goc[4] == "ks" else "") + goc[0], goc[1], goc[2]
        ten1, lat1, lon1 = (ten0, lat0, lon0) if dich is None or dich[:3] == goc[:3] else \
            (("Khách sạn – " if dich[4] == "ks" else "") + dich[0], dich[1], dich[2])   # ... ket thuc o ks dem nay / san bay
        ks_dau_an_sang = (ten0, lat0, lon0)
        ghe_truoc = None
        if (self.thuc_te and goc is not None and dich is not None and dich[4] == "ks" and dich[:3] != goc[:3]
                and not getattr(self, "khong_gui_do", False)      # lap lai giua ngay (che do trong chuyen): khong gui do
                and yc.phuong_tien != "xe_rieng" and yc.toi_da_diem > 0):
            # GUI HANH LY: ngay den (tu san bay / ga) hoac ngay doi khu ma di taxi / xe may -> ve khach san moi gui do
            # truoc (di taxi), roi moi di choi tu do; xe rieng thi hanh ly de tren xe
            km_g = float(np.ravel(km_duong(lat0, lon0, np.array([lat1]), np.array([lon1])))[0])
            phut_g = int(math.ceil(self.phut_di(km_g))) + GUI_DO_PHUT
            if yc.gio_ket_thuc - yc.gio_bat_dau - phut_g >= 120:
                tien_g = self.taxi(km_g, yc.so_nguoi, yc.vung) if km_g > DI_BO_TOI_DA_KM else 0.0
                ghe_truoc = dict(ten=ten0, lat=lat0, lon=lon0, gio=yc.gio_bat_dau, phut=phut_g, km=round(km_g, 2),
                                 tien=tien_g, tu_san_bay=goc[4] == "den")
                yc = replace(yc, gio_bat_dau=yc.gio_bat_dau + phut_g)
                tran_chi_phi = max(0.0, tran_chi_phi - tien_g)
                goc = dich
                ten0, lat0, lon0 = ten1, lat1, lon1
        de_lai = self.de_lai(yc, goc, dich, bat_buoc)
        bat_buoc = [k for k in bat_buoc if k not in de_lai]
        ds_vung = self.dia_diem_vung(yc.vung, yc.gom_tu_dong)
        ds_vung += [k for k in bat_buoc if self.dd[k].get("an") and self.dd[k]["vung"] == yc.vung and k not in ds_vung]
        if not prefix_idx and self.hv and self.thuc_te:
            prefix_idx = None                                   # DAU NGAY: diem hanh vi trung binh tu nhieu diem xuat phat
        elif not prefix_idx:                                    # ngu canh ban dau: dia diem co du lieu gan khach san nhat
            co_dl = (lambda k: self.hv.so_nguoi[k] > 0) if self.hv else (lambda k: bool(self.dd[k]["idx"]))
            gan = sorted([k for k in ds_vung if co_dl(k)],
                         key=lambda k: haversine_vec(lat0, lon0, self.dd[k]["lat"], self.dd[k]["lon"]))
            prefix_idx = ([gan[0]] if self.hv else [self.dd[gan[0]]["idx"][0]]) if gan else []
        thuong, mo_hinh, pho_bien = self.phan_thuong(yc, ds_vung, prefix_idx, yc.gio_bat_dau / 60, thu)
        th = dict(zip(ds_vung, thuong))
        um_ = getattr(self, "_cum_mem_ngay", None)          # GOM CUM MEM: diem ngoai cum cua ngay giam thuong (khong cam)
        if um_ is not None:
            th = {k: (v if k in um_ else v * HE_SO_NGOAI_CUM) for k, v in th.items()}
        ung, ly_do_bo, khung_ngay = [], {}, {}
        an_toan = {}                         # diem KHONG bat buoc bi tranh vi an toan (bien dong, mua bao) -> bao rieng
        # GIA TRI so voi CA VUNG: diem thu 10 (theo thuong hom nay) lam moc; diem < 30% moc khong xep (chi goi y lap
        # khoang trong) -> cuoi chuyen dai khong bi lap bang cong vien / bao tang nho (truoc chuan hoa theo diem tot
        # nhat CON LAI trong ngay nen diem yeu trong nhu diem tot)
        gt_ = sorted((th[k] for k in ds_vung if k not in self.cha and k not in self.chi_di_qua), reverse=True)
        moc_gt = gt_[min(9, len(gt_) - 1)] if gt_ else 0.0
        bien_hom_nay = set()
        for k in ds_vung:
            r = self.dd[k]
            if k in da_tham or k in yc.tranh:
                continue
            if chi_dinh is not None and k not in chi_dinh:
                continue
            gh_ = getattr(self, "_gioi_han_ngay", None)     # chien luoc cum / chia_lai: diem duoc giao cho ngay khac
            if gh_ is not None and k not in gh_ and k not in bat_buoc:
                continue
            # THUC TE: diem con (Chua Cau, The Mieu...) da gop trong diem cha (pho co, Dai Noi) -> khong xep rieng,
            # tru khi nguoi dung chon bat buoc hoac da loai diem cha
            if self.thuc_te and k in self.cha and k not in bat_buoc:
                continue                                     # diem con: da gop trong diem cha (ke ca khi cha bi tranh)
            if thu in r["nghi_so"]:
                if k in bat_buoc:
                    ly_do_bo[k] = f"nghỉ {TEN_THU[thu]}"
                continue
            if yc.so_thich.get(r["nhom"], 1) == 0 and k not in bat_buoc:
                continue
            the_k = self.the_cua(k) if self.thuc_te else None
            tt_ = getattr(self, "tt_hom_nay", None) if self.thuc_te else None
            di_tau = k in self.tau_km or bool(re.search(DI_THUYEN, r["ten"].lower()))
            if re.search(HON_DI_THUYEN, r["ten"].lower()) and ((tt_ and tt_["bien_dong"]) or
                                                               self.mua_bao(yc.vung, yc.thang)):
                di_tau = True
            if tt_ and tt_["bien_dong"] and di_tau:
                (ly_do_bo if k in bat_buoc else an_toan)[k] = (f"dự báo biển động (gió {tt_['gio']:.0f} km/h"
                               + (f", sóng {tt_['song']:.1f} m" if tt_.get("song") else "") + ") – tàu có thể tạm dừng")
                continue                                     # DU BAO BIEN DONG: khong xep dao / di thuyen ra bien
            bien_ = self.mua_mua.get(k, 1.0) <= 0.25 or (the_k == "bien" and re.search(BAI_BIEN_AN_TOAN,
                                                                                          r["ten"].lower()))
            if ((tt_ is None or tt_.get("song") is None) and k not in bat_buoc and (di_tau or bien_)
                    and self.thuc_te and self.muc_mua(yc.vung, yc.thang) >= MUC_MUA_CANH_BAO):
                an_toan[k] = ("mùa mưa bão, chưa có dự báo sóng – " +
                               ("tàu ra đảo có thể tạm dừng" if di_tau else "biển thường động, không nên tắm"))
                continue                                     # KHONG co du bao song -> quy tac an toan theo khi hau
            mua_to_ =bool(tt_ and (tt_.get("muc_mua") or 0) >= MUC_MUA_CANH_BAO)
            if mua_to_ and k not in bat_buoc and (self.mua_mua.get(k, 1.0) <= 0.25 or re.search(DI_NUOC, r["ten"].lower())):
                continue                                     # DU BAO MUA TO: khong tam bien / di thuyen
            if the_k and yc.the.get(the_k, 1) == 0 and k not in bat_buoc:
                continue                                     # vd khong thich leo nui -> bo nui, VAN giu bien
            if (self.thuc_te and self.so_tour[k] == 0 and th[k] < self.nguong_gia_tri * moc_gt and k not in bat_buoc
                    and yc.diem_cau.get(k, 0.0) < 0.5 and yc.so_thich.get(r["nhom"], 1) < 2
                    and yc.the.get(the_k, 1) < 2 and yc.ca_nhan.get(k, 1.0) < 1.3
                    and not (mua_to_ and r["nhom"] in NHOM_TRONG_NHA)):
                continue                                     # qua yeu so voi ca vung -> khong xep (tru khi hanh vi
                #                                              trong app cho thay nguoi dung thich loai diem nay)
            # cau giao thong chi DI QUA -> khong xep lam diem dung, tru khi bat buoc / cau nhap noi ro ve no
            if self.thuc_te and k in self.chi_di_qua and k not in bat_buoc and yc.diem_cau.get(k, 0.0) < 0.9:
                continue
            if yc.khach == "quoc_te" and r["ten"] in CHI_KHACH_VIET:
                if k in bat_buoc:
                    ly_do_bo[k] = CHI_KHACH_VIET[r["ten"]]
                continue
            if yc.so_tre_nho > 0 and k in self.cam_tre_nho:      # vd show Teh Dar khong nhan tre duoi 5 tuoi
                if k in bat_buoc:
                    ly_do_bo[k] = "không nhận trẻ nhỏ"
                continue
            kh = self.khung(k, thu)
            if kh is None:                                   # su kien khong dien ra hom nay
                if k in bat_buoc:
                    ly_do_bo[k] = f"không diễn ra {TEN_THU[thu]}"
                continue
            if (self.thuc_te and the_k == "bien" and r["phut"] < TRON_NGAY_PHUT
                    and re.match(MOT_LOAI_MOI_NGAY["bãi biển"], r["ten"].lower())):
                # BAI BIEN: tam sang som (6:00) hoac chieu, khong cham 10:00-15:00 (truoc chi xep 15:00-19:00)
                kh = (min(kh[0], 6 * 60), max(kh[1], 19 * 60)) + tuple(kh[2:])
                bien_hom_nay.add(k)
            if self.thuc_te and k in self.tau_km:           # tau ve dat lien chuyen cuoi ~16:00 -> roi dao truoc do
                kh = (kh[0], min(kh[1], TAU_CUOI)) + tuple(kh[2:])
                if kh[1] - kh[0] < kh[2]:
                    continue
            khung_ngay[k] = kh
            ung.append(k)
        for k in ung:                                        # ngay khong co su kien (cau Rong ngay thuong) -> giam thuong
            th[k] = th[k] * khung_ngay[k][3]
        khac_khu = set()
        if goc is not None and self.khu_o(yc.vung):          # diem gan khu o KHAC (khong o dem truoc / dem nay) -> giam
            khu, duoc = self.khu_o(yc.vung), {goc[3], dich[3]}
            for k in ung:
                kk = self.khu_cua(khu, k)
                if kk not in duoc:                          # khu KHAC: giam thuong + khong chay ve sau 17:00
                    khac_khu.add(k)
                    th[k] = th[k] * HE_SO_KHAC_KHU
                    if yc.phuong_tien != "xe_rieng":         # xe rieng (co tai xe dua ve) thi van di toi duoc
                        mo_k, dong_k, *con_lai_k = khung_ngay[k]
                        khung_ngay[k] = (mo_k, min(dong_k, 17 * 60), *con_lai_k)
                elif kk == goc[3] != dich[3] and goc[4] == dich[4] == "ks":                # ngay chuyen khu: diem khu CU xong truoc 17:00, toi o khu moi
                    mo_k, dong_k, *con_lai_k = khung_ngay[k]
                    khung_ngay[k] = (mo_k, min(dong_k, 17 * 60), *con_lai_k)
        K = len(ung) + 1
        n, end = K + 1, K
        lat = np.array([lat0] + [self.dd[k]["lat"] for k in ung] + [lat1])     # nut cuoi = khach san dem nay
        lon = np.array([lon0] + [self.dd[k]["lon"] for k in ung] + [lon1])
        km = np.vstack([km_duong(lat[i], lon[i], lat, lon) for i in range(K + 1)])   # duong bo that (OSRM)
        tq = [0.0] + [khung_ngay[k][2] for k in ung] + [0.0]
        pt, co_dinh_xe, tien_1, phut_1 = self.phuong_tien(yc)
        di = np.vectorize(phut_1)(km)
        tien_di = np.vectorize(tien_1)(km)
        nut_xa = set()
        if self.thuc_te and pt == "taxi":                    # DIEM XA: chang roi diem nay = goi xe tu trung tam ra don
            c0 = self.cp.loc[yc.vung]                         # trung tam: cac khu o (Da Nang, Hoi An) hoac ks vung
            tam = [(x[1], x[2]) for x in (self.khu_o(yc.vung) or [])] or \
                [(float(c0["khach_san_lat"]), float(c0["khach_san_lon"]))]
            for i_, k_ in enumerate(ung, start=1):
                dc = min(float(np.ravel(km_duong(a, b_, np.array([self.dd[k_]["lat"]]),
                                                 np.array([self.dd[k_]["lon"]])))[0]) for a, b_ in tam)
                if dc > XA_TRUNG_TAM_KM and self.dd[k_]["ten"] not in CO_XE_TUYEN:
                    nut_xa.add(i_)
                    for j_ in range(K + 1):
                        if km[i_, j_] > DI_BO_TOI_DA_KM:
                            tien_di[i_, j_] = self.taxi(km[i_, j_] + dc, yc.so_nguoi, yc.vung)
        tien_tau = np.zeros_like(tien_di)
        qua_tau = np.zeros(tien_di.shape, bool)              # chang co di tau (ke ca dao -> dao khong mat them tien)
        if self.thuc_te and self.tau_km:
            # CHANG RA DAO: duong bo toi bo gan nhat + tau (km duong bien = khoang cach toa do dao toi duong bo, OSRM);
            # 2 diem deu tren dao: tau di thang. TINH THEO CHUYEN (nhu tour 4 dao / thue ca no ca ngay): luot ra dao va luot
            # ve bo moi luot GIA_TAU / nguoi (muc cao, khong vuot ngan sach); dao -> dao cung chuyen chi ton THOI GIAN
            tau = np.array([0.0] + [self.tau_km.get(k, 0.0) for k in ung] + [0.0])
            for i_ in range(K + 1):
                for j_ in range(K + 1):
                    if i_ == j_ or (tau[i_] == 0 and tau[j_] == 0):
                        continue
                    if tau[i_] > 0 and tau[j_] > 0:
                        bien_km, bo_km = float(haversine_vec(lat[i_], lon[i_], lat[j_], lon[j_])), 0.0
                    else:
                        bien_km = tau[i_] + tau[j_]
                        bo_km = max(0.0, float(km[i_, j_]) - bien_km)
                    tien_tau[i_, j_] = 0.0 if (tau[i_] > 0 and tau[j_] > 0) else GIA_TAU * yc.so_nguoi
                    qua_tau[i_, j_] = True
                    di[i_, j_] = (phut_1(bo_km) if bo_km > 0 else 0.0) + bien_km / TOC_DO_TAU * 60.0 + CHO_TAU_PHUT
                    tien_di[i_, j_] = (tien_1(bo_km) if bo_km > 0 else 0.0) + tien_tau[i_, j_]
                    km[i_, j_] = bo_km                       # tran km / ngay chi tinh duong bo
        tran_chi_phi_goc, tran_chi_phi = tran_chi_phi, max(0.0, tran_chi_phi - co_dinh_xe)   # tru tien thue xe ngay
        ve = [0.0] + [self.ve_nhom(k, yc) for k in ung]

        def nut(a):
            return a

        def t(i, j):                       # phut (lam tron len)
            return 0 if i == end else int(math.ceil(tq[i] + di[i, nut(j)]))

        def chi(i, j):                     # nghin dong: taxi i->j + ve tai j
            if i == end:
                return 0
            return int(math.ceil((tien_di[i, nut(j)] + (ve[j] if j != end else 0.0)) / 1000.0))

        mgr = pywrapcp.RoutingIndexManager(n, 1, [0], [end])
        r = pywrapcp.RoutingModel(mgr)
        quy = yc.gio_ket_thuc - yc.gio_bat_dau
        # TOI UU TOC DO: tinh san MA TRAN so nguyen (RegisterTransitMatrix) thay cho callback Python - cung gia tri, bo
        # giai khong phai goi Python hang tram nghin lan -> tim duoc nhieu loi giai hon trong cung thoi gian
        T_ = [[t(i, j) for j in range(n)] for i in range(n)]
        C_ = [[chi(i, j) for j in range(n)] for i in range(n)]
        ti = r.RegisterTransitMatrix(T_)
        r.AddDimension(ti, quy, quy, True, "tg")
        tg = r.GetDimensionOrDie("tg")
        tran = max(0, int(math.floor(tran_chi_phi / 1000.0)))
        cpi = r.RegisterTransitMatrix(C_)
        r.AddDimension(cpi, 0, tran, True, "tien")                    # KHONG VUOT ngan sach ngay
        if self.thuc_te and (self.w_km > 0 or (self.cung_ngay is not None and self.w_cung > 0 and K > 2)):
            # PHAT NOI 2 DIEM IT KHI DI CUNG NGAY (hoc tu ngay tour + YFCC) + PHAT THEO KM (tranh chay zic zac: tien taxi
            # ~10 don vi / km qua nho so voi thang thuong 1e6) + tien di chuyen (nghin dong)
            phat = np.zeros((max(K - 1, 1), max(K - 1, 1)), np.int64)
            if self.cung_ngay is not None and self.w_cung > 0 and K > 2:
                idx_u = np.array(ung)
                phat = np.rint(self.w_cung * 1_000_000 * (1.0 - self.cung_ngay[np.ix_(idx_u, idx_u)])).astype(np.int64)
            phat_km = np.rint(self.w_km * 1_000_000 * km).astype(np.int64)

            def gia_cung(i, j):
                c_ = chi(i, j) + (int(phat_km[i, j]) if i != end else 0)
                if 0 < i < K and 0 < j < K and i != j:
                    c_ += int(phat[i - 1, j - 1])
                return c_
            cst = r.RegisterTransitMatrix([[gia_cung(i, j) for j in range(n)] for i in range(n)])
            r.SetArcCostEvaluatorOfAllVehicles(cst)
        else:
            r.SetArcCostEvaluatorOfAllVehicles(cpi)                    # phu: uu tien di chuyen re
        dem = r.RegisterUnaryTransitVector([1 if 0 < i < K else 0 for i in range(n)])
        them = DIEM_THEM_TOI_DA if (self.thuc_te and yc.toi_da_diem > 0 and not yc.thong_tha) else 0
        r.AddDimension(dem, 0, int(yc.toi_da_diem) + them, True, "dem")
        if them:                                             # vuot so diem mong muon -> phat (chi them diem du gia tri)
            r.GetDimensionOrDie("dem").SetCumulVarSoftUpperBound(r.End(0), int(yc.toi_da_diem),
                                                                  int(PHAT_DIEM_THEM * 1_000_000))
        tg.SetSpanCostCoefficientForVehicle(1, 0)
        tran_km = getattr(self, "km_tran", {}).get(yc.vung) if self.thuc_te else None
        if tran_km and self.w_vuot_km > 0 and K > 2:
            # TRAN KM MEM / NGAY hoc tu tour that: tong km GIUA CAC DIEM (khong tinh chang tu / ve khach san) vuot phan vi
            # 90 cua ngay tour 1 vung -> phat theo tung 0,1 km (tranh ngay 165 km, chay nguoc huong)
            km10 = np.rint(km * 10).astype(np.int64)
            kmi = r.RegisterTransitMatrix([[int(km10[i, j]) if 0 < i < K and 0 < j < K else 0 for j in range(n)]
                                           for i in range(n)])
            # tran CUNG = 2 x P90 (khong ngay nao chay gap doi muc tour that), tru khi co diem nguoi dung bat buoc
            r.AddDimension(kmi, 0, 10 ** 7 if any(k in bat_buoc for k in ung) else int(round(2 * tran_km * 10)),
                           True, "km_ngay")
            r.GetDimensionOrDie("km_ngay").SetCumulVarSoftUpperBound(
                r.End(0), int(round(tran_km * 10)), max(1, int(round(self.w_vuot_km * 1_000_000 / 10))))
        pmax = max(max((th[k] for k in ung), default=1.0), 1e-12)
        for j in range(1, K):
            k = ung[j - 1]
            bu = (self.w_cung * min(1.0, th[k] / pmax / NGUONG_BU)                # diem it gia tri (lap cho)
                  if (self.thuc_te and self.cung_ngay is not None and k not in khac_khu) else 0.0)   # bu it
            r.AddDisjunction([mgr.NodeToIndex(j)], 10 ** 9 if k in bat_buoc else      # diem them 1 chang noi)
                             int(round(1_000_000 * (th[k] / pmax + bu))) + 1)
            mo_k, dong_k, phut_k = khung_ngay[k][:3]
            lo = max(0, mo_k - yc.gio_bat_dau)
            hi = min(dong_k, yc.gio_ket_thuc) - phut_k - yc.gio_bat_dau
            if hi < lo:
                r.solver().Add(r.ActiveVar(mgr.NodeToIndex(j)) == 0)
            else:
                tg.CumulVar(mgr.NodeToIndex(j)).SetRange(int(lo), int(min(hi, quy)))
                tranh_ = None
                tt_ = getattr(self, "tt_hom_nay", None)
                if (self.thuc_te and (tt_["nang_nong"] if tt_ else self.nang_nong(yc.vung, yc.thang))
                        and self.dd[k]["ten"] in TRANH_NANG_TRUA):
                    tranh_ = (11 * 60, 14 * 60)
                elif k in bien_hom_nay:
                    tranh_ = BIEN_TRANH
                if tranh_:
                    a = tranh_[0] - phut_k - yc.gio_bat_dau + 1           # bat dau trong [a, b] -> cham khung tranh
                    b2 = tranh_[1] - yc.gio_bat_dau - 1
                    if not (a <= lo and b2 >= min(hi, quy)) and a <= b2:
                        tg.CumulVar(mgr.NodeToIndex(j)).RemoveInterval(int(max(a, lo)), int(min(b2, quy)))
                        ghi_ = (f"tránh nắng trưa 11:00–14:00 (tháng {yc.thang})" if tranh_ == (11 * 60, 14 * 60)
                                else "tắm biển sáng sớm hoặc chiều, tránh nắng 10:00–15:00")
                        khung_ngay[k] = khung_ngay[k][:4] + ("; ".join(x for x in (khung_ngay[k][4], ghi_) if x),)
                tt_ = getattr(self, "tt_hom_nay", None) if self.thuc_te else None
                if tt_ and tt_.get("gio_mua") and (self.dd[k]["nhom"] in NHOM_SO_MUA or k in self.mua_mua):
                    # GIO MUA THEO DU BAO TUNG GIO (thoi_tiet.py): diem ngoai troi khong cham gio mua; phu kin khung gio
                    # cua diem -> bo diem hom nay (tru khi bat buoc)
                    for a0, b0 in tt_["gio_mua"]:
                        a = a0 - phut_k - yc.gio_bat_dau + 1
                        b2 = b0 - yc.gio_bat_dau - 1
                        if a > b2 or b2 < lo or a > min(hi, quy):
                            continue
                        if a <= lo and b2 >= min(hi, quy):
                            if k not in bat_buoc:
                                r.solver().Add(r.ActiveVar(mgr.NodeToIndex(j)) == 0)
                            continue
                        tg.CumulVar(mgr.NodeToIndex(j)).RemoveInterval(int(max(a, lo)), int(min(b2, quy)))
                        ghi_ = f"tránh giờ dự báo mưa {_dong_ho(a0)}–{_dong_ho(b0)}"
                        khung_ngay[k] = khung_ngay[k][:4] + ("; ".join(x for x in (khung_ngay[k][4], ghi_) if x),)
                nt_ = self.dd[k].get("nghi_trua") if self.thuc_te else None
                if nt_:                                       # NGHI TRUA (gio da doi chieu): luot tham khong cham khung
                    a = nt_[0] - phut_k - yc.gio_bat_dau + 1
                    b2 = nt_[1] - yc.gio_bat_dau - 1
                    if not (a <= lo and b2 >= min(hi, quy)) and a <= b2:
                        tg.CumulVar(mgr.NodeToIndex(j)).RemoveInterval(int(max(a, lo)), int(min(b2, quy)))
                        ghi_ = f"nghỉ trưa {_dong_ho(nt_[0])}–{_dong_ho(nt_[1])}"
                        khung_ngay[k] = khung_ngay[k][:4] + ("; ".join(x for x in (khung_ngay[k][4], ghi_) if x),)
        if self.thuc_te:                     # moi ngay toi da 1 cho dem, 1 cho, 1 bai bien (2 neu nguoi dung thich bien)
            import re as _re
            for loai_, mau in MOT_LOAI_MOI_NGAY.items():
                # bai bien: dem MOI bai (truoc chi ten bat dau "biển / bãi biển" -> Phu Quoc 1 ngay 4 bai Khem, Sao, Long
                # Beach, Bai Dai - hai dau dao cach ~50 km)
                tran_ = 1
                if loai_ == "bãi biển":
                    mau, tran_ = BAI_BIEN_AN_TOAN, (2 if yc.the.get("bien", 1) == 2 else 1)
                cung = [r.ActiveVar(mgr.NodeToIndex(j)) for j in range(1, K)
                        if _re.search(mau, self.dd[ung[j - 1]]["ten"].lower())]
                if len(cung) > tran_:
                    r.solver().Add(r.solver().Sum(cung) <= tran_)
        tt_keo = getattr(self, "_thu_tu_ngay", None)
        if tt_keo:                           # KEO THA: a truoc b -> den(a) + tham quan(a) <= den(b) (neu ca hai duoc xep)
            vt_ = {k: j for j, k in enumerate(ung, 1)}
            seq = [vt_[k] for k in tt_keo if k in vt_]
            for a_, b_ in zip(seq, seq[1:]):
                ia, ib = mgr.NodeToIndex(a_), mgr.NodeToIndex(b_)
                r.solver().Add(tg.CumulVar(ia) + int(math.ceil(tq[a_])) <= tg.CumulVar(ib)
                               + int(quy) * (2 - r.ActiveVar(ia) - r.ActiveVar(ib)))
        nghi = []
        for ma, b in BUA.items():           # bua an = khoang nghi (break) trong ngay
            if an_trua_trong is not None and ma == "trua":
                continue                     # an trua trong khu (Ba Na, dao...) - nam trong thoi gian tham quan
            if yc.gio_bat_dau <= b["muon"] - b["phut"] and yc.gio_ket_thuc >= b["som"] + b["phut"]:
                lo = max(0, b["som"] - yc.gio_bat_dau)
                hi = max(lo, b["muon"] - b["phut"] - yc.gio_bat_dau)
                iv = r.solver().FixedDurationIntervalVar(int(lo), int(hi), b["phut"], False, ma)
                nghi.append((ma, iv))
        if nghi:
            tg.SetBreakIntervalsOfVehicle([iv for _, iv in nghi], 0,
                                          [int(math.ceil(tq[i])) if i < K else 0 for i in range(n)])
            for _, iv in nghi:
                r.AddIntervalToAssignment(iv)
        p = pywrapcp.DefaultRoutingSearchParameters()
        p.first_solution_strategy = getattr(routing_enums_pb2.FirstSolutionStrategy, CHIEN_LUOC_DAU)
        p.local_search_metaheuristic = getattr(routing_enums_pb2.LocalSearchMetaheuristic, META)
        if self.so_loi_giai > 0:
            # TAT DINH: dung sau N loi giai cua tim kiem cuc bo (khong phu thuoc toc do may) - cung yeu cau -> cung lich;
            # gioi han thoi gian chi de an toan
            p.solution_limit = int(self.so_loi_giai)
            p.time_limit.FromMilliseconds(max(10 * yc.solver_ms, 15000))
        else:
            p.time_limit.FromMilliseconds(yc.solver_ms)
        sol = r.SolveWithParameters(p)
        if os.environ.get("DEBUG_LAP") and sol is not None:          # go loi: thuong / bu / co duoc chon
            chon = set()
            ix_ = r.Start(0)
            while not r.IsEnd(ix_):
                chon.add(mgr.IndexToNode(ix_))
                ix_ = sol.Value(r.NextVar(ix_))
            print(f"[DEBUG] {TEN_THU[thu]} bd {_dong_ho(yc.gio_bat_dau)} obj {sol.ObjectiveValue()} pmax {pmax:.3f}")
            for j in sorted(range(1, K), key=lambda j: -th[ung[j - 1]])[:12]:
                k = ung[j - 1]
                print(f"   {'*' if j in chon else ' '} {self.dd[k]['ten'][:26]:<26} th/pmax {th[k] / pmax:.2f} "
                      f"khung {khung_ngay[k][:3]} khac_khu {k in khac_khu}")
        if sol is None:
            return dict(lich=[], loi="Không tìm được lịch trình thỏa mọi ràng buộc cho ngày này – thường do tiền còn lại "
                                     "của ngày không đủ cho chặng di chuyển bắt buộc (về / chuyển khách sạn, ra sân bay). "
                                     "Hãy tăng ngân sách hoặc giảm hạng khách sạn / mức ăn.",
                        chi_phi=0.0, thu=thu, so_diem=0, tien_ve=0.0, tien_xe=0.0, thue_xe=0.0, thuong=0.0,
                        tran=tran_chi_phi, phuong_tien=yc.phuong_tien, bat_buoc_bi_bo={}, tranh_an_toan={}, bua_bo=[])
        lich, idx, truoc, tong = [], r.Start(0), 0, 0.0
        while True:
            j = mgr.IndexToNode(idx)
            den = sol.Value(tg.CumulVar(idx))
            if j == 0:
                lich.append(dict(loai_nut="xuat_phat", ten=ten0, lat=lat0, lon=lon0,
                                 den=0, gio=_dong_ho(yc.gio_bat_dau)))
            else:
                jj = nut(j)
                xe = km[truoc, jj] > DI_BO_TOI_DA_KM
                tien_xe = float(tien_di[truoc, jj])
                tau_ = float(tien_tau[truoc, jj])
                co_tau = bool(qua_tau[truoc, jj])
                if j == end:
                    if ten1 == ten0:
                        ten_kt = "Về khách sạn" + (" – nhận phòng" if ghe_truoc else "")
                    elif dich is not None and dich[4] == "ve":
                        ten_kt = f"Ra {ten1}" + ("" if goc is not None and goc[4] == "den" else
                                                 " (trả phòng buổi sáng, hành lý mang theo xe / gửi lễ tân)")
                    elif goc is not None and goc[4] == "den":
                        ten_kt = f"Nhận phòng {ten1}"
                    else:
                        ten_kt = (f"Nhận phòng {ten1} (đã trả phòng {ten0.replace('Khách sạn – ', '')} buổi sáng, "
                                  "mang hành lý theo xe / gửi lễ tân)")
                    lich.append(dict(loai_nut="ket_thuc", ten=ten_kt, lat=lat1, lon=lon1, den=den,
                                     gio=_dong_ho(yc.gio_bat_dau + den), km=round(float(km[truoc, jj]), 2),
                                     phuong_tien=((TEN_PHUONG_TIEN[pt] + " + " if xe else "") + "tàu / ca nô") if co_tau
                                     else (TEN_PHUONG_TIEN[pt] if xe else "đi bộ"), tien_xe=tien_xe, tien_tau=tau_,
                                     don_xa=truoc in nut_xa and xe))
                    tong += tien_xe
                    break
                k = ung[j - 1]
                d = self.dd[k]
                tien_ve = self.ve_nhom(k, yc)
                tong += tien_xe + tien_ve
                ly_do = []
                if k in (bat_buoc if yc.nguoi_chon is None else yc.nguoi_chon):
                    ly_do.append("Bạn chọn bắt buộc ghé")
                if yc.so_thich.get(d["nhom"], 1) == 2:
                    ly_do.append(f"Đúng sở thích: {d['nhom']}")
                if self.hv:
                    if mo_hinh[ds_vung.index(k)] >= np.sort(mo_hinh)[-min(5, len(mo_hinh))]:
                        ly_do.append("Mô hình hành vi: người đi trước hay ghé tiếp sau các điểm đã đi")
                    if pho_bien[ds_vung.index(k)] > 0:
                        ly_do.append(f"Được {int(pho_bien[ds_vung.index(k)])} người / đoàn ghé "
                                     + ("(ảnh du khách YFCC, Wikimedia Commons + lịch trình tour, dữ liệu toàn quốc)"
                                        if getattr(self.hv, "toan_quoc", False) else "(ảnh du khách YFCC + lịch trình tour)"))
                else:
                    if mo_hinh[ds_vung.index(k)] >= 0.5 * max(mo_hinh.max(), 1e-12):
                        ly_do.append("Mô hình dự đoán là điểm thường được ghé tiếp theo trong các lịch trình tour")
                    if d["idx"]:
                        ly_do.append(f"Được nhắc trong {int(pho_bien[ds_vung.index(k)])} ngày lịch trình tour")
                if yc.diem_cau and yc.diem_cau.get(k, -1) >= sorted(yc.diem_cau.values())[-min(5, len(yc.diem_cau))]:
                    ly_do.append(f"Mô tả khớp câu bạn nhập (điểm khớp {yc.diem_cau[k]:.2f})")
                if khung_ngay[k][4]:
                    ly_do.append(khung_ngay[k][4])
                if yc.ca_nhan.get(k, 1.0) >= 1.3:
                    ly_do.append("Hợp với lựa chọn của bạn trong app"
                                 + (f" ({yc.ca_nhan_ly_do[k]})" if yc.ca_nhan_ly_do.get(k) else ""))
                if k in self.ve_tuy_chon and tien_ve == 0 and d["gia_ve"] > 0:
                    ly_do.append(f"Đi dạo phố cổ không cần vé; vé {_so_tien(d['gia_ve'])}/người nếu vào nhà cổ, "
                                 "hội quán, bảo tàng (chưa tính vì bạn chọn mức tiết kiệm)")
                # SO LIEU AI THAT SU DUNG khi chon diem nay (hien cho nguoi dung / hoi dong): hang phan thuong trong cac ung
                # vien cua ngay, phan vi diem mo hinh hanh vi trong vung, muc noi tieng (that / uoc luong cold-start),
                # do khop cau nhap, he so ca nhan
                i_ = ds_vung.index(k)
                ai = dict(hang=1 + sum(1 for u in ung if th[u] > th[k]), so_ung_vien=len(ung),
                          phan_vi_mo_hinh=round(float((mo_hinh < mo_hinh[i_]).mean()), 3) if len(mo_hinh) else None,
                          noi_tieng=round(float(pho_bien[i_]), 1),
                          noi_tieng_nguon="ước lượng bằng mô hình cold-start (dữ liệu mở)" if d.get("mo_rong")
                          else "ước lượng theo mức quản trị viên chọn (điểm mới thêm)" if d.get("qt_them")
                          else "số người / đoàn đã ghé (tour + ảnh du khách)",
                          khop_cau=round(float(yc.diem_cau[k]), 3) if yc.diem_cau and k in yc.diem_cau else None,
                          ca_nhan=round(float(yc.ca_nhan.get(k, 1.0)), 2), so_thich=yc.so_thich.get(d["nhom"], 1) == 2)
                lich.append(dict(loai_nut="dia_danh", ma=k, ten=d["ten"], nhom=d["nhom"], lat=d["lat"], lon=d["lon"],
                                 den=den, gio=_dong_ho(yc.gio_bat_dau + den),
                                 roi=_dong_ho(yc.gio_bat_dau + den + khung_ngay[k][2]), tham_quan=khung_ngay[k][2],
                                 km=round(float(km[truoc, jj]), 2),
                                 phuong_tien=((TEN_PHUONG_TIEN[pt] + " + " if xe else "") + "tàu / ca nô") if co_tau else
                                 (TEN_PHUONG_TIEN[pt] if xe else "đi bộ"), tien_tau=tau_,
                                 tien_xe=tien_xe, tien_ve=tien_ve, gia_ve=self.gia_1(k, yc.khach), ghi_chu_gia=self.ghi_chu_gia(k), gio_mo=f"{d['mo']}–{d['dong']}",
                                 tin_cay=d["muc_tin_cay"], ghi_chu=d["ghi_chu"], nguon=d["nguon"], ly_do=ly_do, ai=ai,
                                 tu_dong=bool(d["tu_dong"]), don_xa=truoc in nut_xa and xe,
                                 gom=[self.dd[c]["ten"] for c in sorted(self.con.get(k, []),
                                      key=lambda c: -(self.hv.so_nguoi[c] if self.hv else 0))][:5]
                                 if self.thuc_te else []))
                truoc = jj
            idx = sol.Value(r.NextVar(idx))
        an_ngay = float(self.cp.loc[yc.vung, f"an_{yc.muc_an}"]) * yc.so_nguoi
        da_an, bua_bo = set(), []
        for ma, iv in nghi:                 # chen bua an vao dung vi tri thoi gian
            bd = sol.StartValue(iv)
            if bd >= lich[-1]["den"]:
                continue
            da_an.add(ma)
            vt = max(i for i, x in enumerate(lich[:-1]) if x["den"] + x.get("tham_quan", 0.0) <= bd + 1e-6) + 1
            lich.insert(vt, dict(loai_nut="an", ten=BUA[ma]["ten"], den=bd, gio=_dong_ho(yc.gio_bat_dau + bd),
                                 roi=_dong_ho(yc.gio_bat_dau + bd + BUA[ma]["phut"]), tham_quan=BUA[ma]["phut"],
                                 du_tinh=an_ngay * BUA[ma]["ty_le"]))
        if an_trua_trong is not None:       # an trua TRONG khu: ngay sau diem tron ngay trong lich
            vt = next((i + 1 for i, x in enumerate(lich) if x.get("ma") == an_trua_trong), None)
            if vt is not None:
                da_an.add("trua")
                lich.insert(vt, dict(loai_nut="an", ten=f"Ăn trưa tại {self.dd[an_trua_trong]['ten']}",
                                     den=lich[vt - 1]["den"], gio="trong khu", roi="", tham_quan=0.0,
                                     du_tinh=an_ngay * BUA["trua"]["ty_le"], trong_khu=True))
        for ma, b in BUA.items():           # bua chua nam trong lich (lich ket thuc som) -> an gan khach san
            if ma not in da_an:
                bd = max(b["som"], yc.gio_bat_dau + lich[-1]["den"])
                ve_nha_ = getattr(yc, "gio_kt_ngay_cuoi", 0) and yc.gio_ket_thuc <= yc.gio_kt_ngay_cuoi   # ngay ve nha
                if ((dich is not None and dich[4] == "ve") or ve_nha_) and bd + b["phut"] > yc.gio_ket_thuc:
                    bua_bo.append(ma)
                    continue                                 # da ra san bay / ga / len duong ve nha
                if yc.gio_bat_dau > b["muon"] - b["phut"]:  # bat dau ngay sau gio bua nay (den / chuyen vung)
                    bua_bo.append(ma)
                    continue                                 # den sau gio bua nay (an tren duong / may bay)
                lich.append(dict(loai_nut="an", ten=b["ten"] + " (gần khách sạn)", den=bd - yc.gio_bat_dau,
                                 gio=_dong_ho(bd), roi=_dong_ho(bd + b["phut"]), tham_quan=b["phut"],
                                 du_tinh=an_ngay * b["ty_le"], sau_khi_ve=True))
        if ghe_truoc:                       # chang dau: san bay / khach san cu -> khach san moi gui hanh ly
            g = ghe_truoc
            tong += g["tien"]
            lich[0].update(loai_nut="gui_do", ten=f"Gửi hành lý ở {ten0}" + (" (nhận phòng thường từ 14:00)"),
                           gio=_dong_ho(yc.gio_bat_dau - GUI_DO_PHUT), roi=_dong_ho(yc.gio_bat_dau), km=g["km"],
                           phuong_tien="taxi" if g["km"] > DI_BO_TOI_DA_KM else "đi bộ", tien_xe=g["tien"])
            lich.insert(0, dict(loai_nut="xuat_phat", ten=g["ten"] + ("" if g["tu_san_bay"] else " (trả phòng)"),
                                lat=g["lat"], lon=g["lon"], den=-g["phut"], gio=_dong_ho(g["gio"])))
        # TIEN THUE XE CA NGAY: xe may = tien thue; xe rieng = phan BU cho du muc toi thieu ngay
        thue_xe = 0.0
        if pt == "xe_may":
            thue_xe = co_dinh_xe
        elif pt == "xe_rieng":
            thue_xe = max(0.0, co_dinh_xe - sum(x.get("tien_xe", 0.0) - x.get("tien_tau", 0.0) for x in lich))
        tong += thue_xe
        self._danh_dau_tu_do(lich, yc)
        da_chon = {x.get("ma") for x in lich}
        for k in bat_buoc:
            if k not in da_chon and k not in ly_do_bo:
                ly_do_bo[k] = self._ly_do_khong_xep(k, yc, ung, khung_ngay, di, tien_di, ve, end, tran_chi_phi, ten0)
        return dict(lich=lich, chi_phi=tong, tran=tran_chi_phi_goc, thu=thu, phuong_tien=pt, thue_xe=thue_xe,
                    ks_dau=ks_dau_an_sang, ks_cuoi=(ten1, lat1, lon1), bua_bo=bua_bo,
                    thuong=float(sum(th[x["ma"]] for x in lich if x.get("loai_nut") == "dia_danh")),
                    so_diem=sum(1 for x in lich if x["loai_nut"] == "dia_danh"),
                    tien_ve=sum(x.get("tien_ve", 0.0) for x in lich), tien_xe=sum(x.get("tien_xe", 0.0) for x in lich),
                    bat_buoc_bi_bo={self.dd[k]["ten"]: l for k, l in ly_do_bo.items()},
                    tranh_an_toan={self.dd[k]["ten"]: l for k, l in an_toan.items()})

    def goi_y_thay_the(self, kq, i_ngay, ma_bo, yc, n=3):
        """DUNG MO HINH HANH VI DUNG BAI TOAN CUA NO (goi y DIEM KE TIEP): nguoi dung bam 'Doi' diem ma_bo o ngay i_ngay
        -> xep hang cac diem cung vung, chua co trong chuyen, mo cua hom do, biet cac diem DA DI TRUOC no trong ngay
        (tien) va cac ngay truoc (truoc). Tra ve [(chi so, diem mo hinh)] (rong neu khong co mo hinh)."""
        if not self.hv:
            return []
        ng = kq["ngay"][i_ngay]
        vung = ng.get("vung", yc.vung)
        lich = [x for x in ng["lich"] if x.get("loai_nut") == "dia_danh"]
        vt = next((i for i, x in enumerate(lich) if x["ma"] == ma_bo), 0)
        tien = [x["ma"] for x in lich[:vt]]
        truoc = [x["ma"] for n_ in kq["ngay"][:i_ngay] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
        co = {x.get("ma") for n_ in kq["ngay"] for x in n_["lich"]} | set(yc.tranh) | {ma_bo}
        ung = [k for k in self.dia_diem_vung(vung, yc.gom_tu_dong) if k not in co and k not in self.cha
               and k not in self.chi_di_qua and yc.so_thich.get(self.dd[k]["nhom"], 1) > 0
               and self.khung(k, ng["thu"]) is not None and ng["thu"] not in self.dd[k]["nghi_so"]]
        khu = self.khu_o(vung)
        if khu and any(self.khu_cua(khu, k) == self.khu_cua(khu, ma_bo) for k in ung):   # cung khu o voi diem bi doi
            ung = [k for k in ung if self.khu_cua(khu, k) == self.khu_cua(khu, ma_bo)]
        if any(self.so_tour[k] > 0 for k in ung):         # giong bo lap lich: diem chua tung co trong tour chi goi y
            ung = [k for k in ung if self.so_tour[k] > 0]  # khi khong con lua chon nao khac
        if not ung:
            return []
        gio = _phut(lich[vt]["gio"]) / 60 if lich else yc.gio_bat_dau / 60
        mua = (yc.thang - 1) // 3 if yc.thang else None
        if tien:                                           # mo hinh lai LightGBM + SASRec neu co (mo_hinh_hanh_vi_toan_quoc)
            d = getattr(self.hv, "diem_lai", self.hv.diem)(ung, tien, gio, mua, truoc=tuple(truoc))
        else:                                              # diem dau ngay: trung binh tu cac diem xuat phat pho bien
            self.truoc_chuyen = truoc
            d = dict(zip(ung, self.phan_thuong(replace(yc, vung=vung), ung, None, gio, ng["thu"])[1]))
        return sorted(d.items(), key=lambda x: -x[1])[:n]

    def goi_y_lap_trong(self, yc, ngay):
        """Khoang trong >= LAP_TRONG_PHUT: goi y toi da 2 diem CHUA co trong ca chuyen, gan diem truoc (<= 6 km), mo cua
        va du thoi gian trong khoang trong, vua tien con lai cua ngay; trua (11-15h) uu tien diem trong nha.
        Chi la GOI Y (khong tinh vao chi phi)."""
        if not self.thuc_te:
            return
        co = {x.get("ma") for n in ngay for x in n.get("lich", [])} | set(yc.tranh)
        for n in ngay:
            if n.get("loi") or "thu" not in n:
                continue
            vung = n.get("vung", yc.vung)
            ds = [k for k in self.dia_diem_vung(vung, yc.gom_tu_dong) if k not in co and k not in self.cha
                  and k not in self.chi_di_qua and yc.so_thich.get(self.dd[k]["nhom"], 1) > 0]
            if not ds:
                continue
            th = dict(zip(ds, self.phan_thuong(replace(yc, vung=vung), ds, [], 12.0, n["thu"])[0]))
            con_tien = n.get("tran", 0.0) - n.get("chi_phi", 0.0)
            vt = None
            for x in n.get("lich", []):
                tdt = x.get("tu_do_truoc")
                if tdt and tdt[1] >= LAP_TRONG_PHUT and vt is not None:
                    bd, dai = _phut(tdt[0]), tdt[1]
                    trua = bd < 15 * 60 and bd + dai > 11 * 60
                    ung = []
                    for k in [k for k in ds if k not in co]:
                        kh = self.khung(k, n["thu"])
                        if kh is None:
                            continue
                        km = float(np.ravel(km_duong(vt[0], vt[1], np.array([self.dd[k]["lat"]]),
                                                      np.array([self.dd[k]["lon"]])))[0])
                        di = self.phut_di(km)
                        vao = max(bd + di, kh[0])
                        if km > 6 or vao + kh[2] > min(kh[1], bd + dai - di):
                            continue
                        tien = self.ve_nhom(k, yc) + 2 * (
                            self.taxi(km, yc.so_nguoi, vung) if km > DI_BO_TOI_DA_KM else 0.0)
                        if tien > con_tien:
                            continue
                        uu = th[k] * (1.5 if trua and self.dd[k]["nhom"] in NHOM_TRONG_NHA else 1.0)
                        ung.append((uu, k, km, tien, vao))
                    ung.sort(reverse=True)
                    x["goi_y_lap"] = [dict(ma=k, ten=self.dd[k]["ten"], nhom=self.dd[k]["nhom"], km=round(km, 1),
                                           tien=tien, gio=_dong_ho(int(vao)), phut=int(self.dd[k]["phut"]),
                                           trong_nha=self.dd[k]["nhom"] in NHOM_TRONG_NHA)
                                      for _, k, km, tien, vao in ung[:2]]
                    for g in x["goi_y_lap"]:
                        co.add(g["ma"])                          # khong goi y trung o khoang trong khac
                if x.get("lat") is not None and x.get("loai_nut") in ("dia_danh", "xuat_phat", "gui_do"):
                    vt = (x["lat"], x["lon"])

    def _danh_dau_tu_do(self, lich, yc):
        """khoang trong >= TU_DO_PHUT giua 2 hoat dong (da tru thoi gian di chuyen) -> x['tu_do_truoc'] = (bat dau, phut)."""
        truoc = None
        for x in lich:
            if x.get("trong_khu") or not str(x.get("gio", ""))[:1].isdigit():
                continue
            bd = _phut(x["gio"])
            if truoc is not None:
                di_chuyen = self.phut_di(x["km"]) if x.get("km") else 0.0
                trong = bd - truoc - di_chuyen
                if trong >= TU_DO_PHUT:
                    x["tu_do_truoc"] = (_dong_ho(truoc), int(trong))
            ket = _phut(x["roi"]) if str(x.get("roi", ""))[:1].isdigit() else bd
            truoc = max(truoc or 0, ket)

    # ------------------------------------------------------------------
    def goi_y_quan(self, yc, lat, lon, phut, bua, da_dung, n=2):
        """Quan an noi tieng (quan_an_vn.csv) cho 1 bua: cung vung, ban bua nay, mo cua luc an, trong 3 km, gia vua muc
        an uong da chon; uu tien gan + Michelin (manh hon neu nguoi dung thich am thuc / mua sam)."""
        if self.qa.empty or not (self.qa["vung"] == yc.vung).any():
            return self.quan_osm(yc, lat, lon, phut, da_dung, n)
        q = self.qa[(self.qa["vung"] == yc.vung) & self.qa["bua"].str.contains(bua)]
        q = q[(q["mo_phut"] <= phut) & (q["dong_phut"] >= phut + 30) & ~q["ten"].isin(da_dung)]
        tran_gia = float(self.cp.loc[yc.vung, f"an_{yc.muc_an}"]) * {"sang": 0.25, "trua": 0.35, "toi": 0.40}[bua]
        q = q[q["gia_tb"] <= tran_gia * 1.5]
        if q.empty:                         # 02/12/2026: khong quan noi tieng nao hop -> quan OSM (Da Nang / Hue: [] nhu cu)
            return self.quan_osm(yc, lat, lon, phut, da_dung, n)
        km = km_duong(lat, lon, q["lat"].to_numpy(), q["lon"].to_numpy())
        thich = yc.so_thich.get("Chợ & mua sắm", 1) == 2 or yc.am_thuc
        thuong = q["ghi_nhan"].map(lambda g: (1.5 if thich else 0.8) if "Bib" in g else
                                   (0.9 if thich else 0.4) if "Selected" in g else 0.0).to_numpy()
        q = q.assign(km=km, diem=km - thuong)
        gan = q[q["km"] <= 3.0].sort_values("diem")
        if gan.empty and da_dung:           # het quan MOI trong 3 km -> lap lai quan da goi y gan do (truoc: quan moi xa 9 km)
            lai = [r for r in self.goi_y_quan(yc, lat, lon, phut, bua, set(), n) if r["km"] <= 3.0]
            if lai:
                return [dict(r, ghi_chu=(f"{r['ghi_chu']} " if isinstance(r.get("ghi_chu"), str) and r["ghi_chu"] else "")
                             + "(đã gợi ý ở bữa khác trong chuyến)") for r in lai]
        if gan.empty:                       # 02/12/2026: vung co IT quan noi tieng (vd Ha Noi ~9 quan Michelin o pho co) -> quan
            osm = self.quan_osm(yc, lat, lon, phut, da_dung, n)   # OSM gan do truoc khi lay quan noi tieng xa; Da Nang - Hoi
            if osm:                                                # An / Hue khong co quan OSM -> giu nguyen cach cu
                return osm
        if gan.empty:                       # dang o xa trung tam (ban dao, lang tam): quan gan nhat trong QUAN_XA_KM; xa hon
            gan = q[q["km"] <= QUAN_XA_KM].sort_values("km")   # -> khong goi y (app: "an tai khu tham quan / doc duong")
        return gan.head(n).to_dict("records")

    def _the_quan(self, r):
        """1 dong quan (quan_an_vn / ca_phe_vn) -> the hien cho nguoi dung (cung dang voi quan goi y cho bua an)."""
        return dict(ten=r["ten"], mon=r["mon"], dia_chi=r["dia_chi"], khu=r["khu"], km=round(float(r["km"]), 1),
                    ghi_nhan=r["ghi_nhan"], gia=(f"{_so_tien(r['gia_min'])}–{_so_tien(r['gia_max'])}/người"
                                                 if pd.notna(r["gia_min"]) and r["gia_min"] != "" else "giá chưa rõ"),
                    gio_mo=f"{r['mo']}–{r['dong']}" if r["mo"] else "giờ chưa rõ", ghi_chu=r["ghi_chu"], nguon=r["nguon"],
                    tin_cay=r["muc_tin_cay"], lat=float(r["lat"]), lon=float(r["lon"]))

    def quan_gan(self, bang, vung, lat, lon, n=3, km_max=1.5, phut=None, bo_qua=()):
        """Quan NOI TIENG gan 1 toa do (bang = self.qa quan an | self.cf ca phe), gan nhat truoc; phut: chi quan dang mo luc
        do (con >= 30 phut). Dung cho trang chi tiet diem va dong 'ca phe gan day' trong lich (02/12/2026)."""
        if bang is None or bang.empty:
            return []
        q = bang[(bang["vung"] == vung) & ~bang["ten"].isin(set(bo_qua))]
        if phut is not None:                 # mo_phut < 0 = quan OSM khong ghi gio -> van goi y ("gio chua ro")
            q = q[(q["mo_phut"] < 0) | ((q["mo_phut"] <= phut) & (q["dong_phut"] >= phut + 30))]
        if q.empty:
            return []
        q = q.assign(km=np.atleast_1d(km_duong(lat, lon, q["lat"].to_numpy(float), q["lon"].to_numpy(float))))
        return [self._the_quan(r) for r in q[q["km"] <= km_max].sort_values("km").head(n).to_dict("records")]

    def ca_phe_gan(self, vung, lat, lon, n=3, km_max=1.5, phut=None, bo_qua=()):
        """Ca phe gan 1 diem: quan NOI TIENG (ca_phe_vn) truoc, thieu thi bu quan OSM (ca_phe_osm, ghi 'chua ra soat')."""
        ds = self.quan_gan(getattr(self, "cf", None), vung, lat, lon, n, km_max, phut, bo_qua)
        if len(ds) < n:
            ds += self.quan_gan(getattr(self, "cf_osm", None), vung, lat, lon, n - len(ds), km_max, phut,
                                set(bo_qua) | {d["ten"] for d in ds})
        return ds

    def quan_osm(self, yc, lat, lon, phut, da_dung, n=2):
        """Quan OSM gan nhat (<= QUAN_OSM_KM) dang mo luc an (quan khong ghi gio: van goi y, ghi 'gio chua ro');
        uu tien quan co gio, mon Viet. Het quan moi -> lap lai quan da goi y gan do."""
        if self.qa_osm.empty:
            return []
        q = self.qa_osm[self.qa_osm["vung"] == yc.vung]
        if q.empty:
            return []
        co_gio = q["mo_phut"] >= 0
        q = q[~co_gio | ((q["mo_phut"] <= phut) & (q["dong_phut"] >= phut + 30))]
        km = km_duong(lat, lon, q["lat"].to_numpy(float), q["lon"].to_numpy(float))
        q = q.assign(km=km, co_gio=q["mo_phut"] >= 0, viet=q["mon"].str.contains("Việt|bún|phở|hải sản|đặc sản"))
        q = q[q["km"] <= QUAN_OSM_KM]
        moi = q[~q["ten"].isin(da_dung)]
        lap = moi.empty and not q.empty
        q = (q if lap else moi).sort_values(["co_gio", "viet", "km"], ascending=[False, False, True]).head(n)
        ten_v = self.ten_vung(yc.vung)
        return [dict(ten=r.ten, mon=r.mon, dia_chi=r.dia_chi or "–", khu=ten_v, km=float(r.km), ghi_nhan="OpenStreetMap",
                     gia_min=np.nan, gia_max=np.nan, mo=r.mo, dong=r.dong, muc_tin_cay="chưa kiểm chứng (OSM)",
                     ghi_chu=("(đã gợi ý ở bữa khác trong chuyến) " if lap else "") + "Quán từ OpenStreetMap, "
                     "chưa rà soát – giá chưa rõ (tiền ăn đã tính theo mức ăn uống của vùng)",
                     nguon=f"https://www.openstreetmap.org/{r.osm}", lat=float(r.lat), lon=float(r.lon))
                for r in q.itertuples()]

    def gan_quan_an(self, yc, ng, da_dung, an_sang=True):
        """Gan quan goi y cho tung bua trong lich ngay (them bua sang gan khach san truoc gio xuat phat; ngay
        chuyen tinh thi bua sang o noi cu nen khong them)."""
        c = self.cp.loc[yc.vung]
        ks = (float(c["khach_san_lat"]), float(c["khach_san_lon"]))
        an_ngay = float(c[f"an_{yc.muc_an}"]) * yc.so_nguoi
        if not ng.get("lich"):
            return
        ks_dau = tuple(ng["ks_dau"][1:3]) if ng.get("ks_dau") else ks
        ks_cuoi = tuple(ng["ks_cuoi"][1:3]) if ng.get("ks_cuoi") else ks
        if an_sang:
            bd_sang = max(6 * 60, yc.gio_bat_dau - 50)
            ng["lich"].insert(0, dict(loai_nut="an", ten="Ăn sáng (gần khách sạn)", den=bd_sang - yc.gio_bat_dau,
                                      gio=_dong_ho(bd_sang), roi=_dong_ho(bd_sang + 40), tham_quan=40.0,
                                      du_tinh=an_ngay * 0.25, truoc_xuat_phat=True))
        vi_tri = ks_dau
        lich_ = ng["lich"]
        da_cf = set()
        for i_x, x in enumerate(lich_):
            if x["loai_nut"] in ("dia_danh",) and "lat" in x:
                vi_tri = (x["lat"], x["lon"])
                if len(da_cf) < CA_PHE_TOI_DA_NGAY:      # ca phe noi tieng gan diem, dang mo luc roi diem (chi goi y)
                    try:
                        roi = _phut(x["roi"]) if x.get("roi") else None
                    except (ValueError, TypeError):
                        roi = None
                    cf = self.ca_phe_gan(yc.vung, x["lat"], x["lon"], n=1, km_max=CA_PHE_KM, phut=roi, bo_qua=da_cf)
                    if cf:
                        x["ca_phe"] = cf[0]
                        da_cf.add(cf[0]["ten"])
            if x["loai_nut"] != "an" or x.get("trong_khu"):     # an trong khu (Ba Na, dao): khong goi y quan ngoai
                continue
            bua = "sang" if "sáng" in x["ten"] else "trua" if "trưa" in x["ten"] else "toi"
            noi = ks_dau if x.get("truoc_xuat_phat") else ks_cuoi if x.get("sau_khi_ve") else vi_tri
            ds = self.goi_y_quan(yc, noi[0], noi[1], _phut(x["gio"]), bua, da_dung)
            if not (x.get("truoc_xuat_phat") or x.get("sau_khi_ve")):
                # an giua 2 diem: quan gan diem SAP DEN neu gan hon (truoc chi xet diem vua roi -> quan xa 10 km)
                sau = next(((y["lat"], y["lon"]) for y in lich_[i_x + 1:] if y.get("loai_nut") in ("dia_danh", "ket_thuc")
                            and "lat" in y), None)
                ds2 = self.goi_y_quan(yc, sau[0], sau[1], _phut(x["gio"]), bua, da_dung) if sau else []
                if ds2 and (not ds or ds2[0]["km"] < ds[0]["km"]):
                    ds = ds2
            if ds:
                da_dung.add(ds[0]["ten"])
                x["quan"] = [dict(ten=r["ten"], mon=r["mon"], dia_chi=r["dia_chi"], khu=r["khu"], km=round(r["km"], 1),
                                  ghi_nhan=r["ghi_nhan"], gia=(f"{_so_tien(r['gia_min'])}–{_so_tien(r['gia_max'])}/người"
                                                               if pd.notna(r["gia_min"]) else "giá chưa rõ"),
                                  gio_mo=f"{r['mo']}–{r['dong']}" if r["mo"] else "giờ chưa rõ",
                                  ghi_chu=r["ghi_chu"], nguon=r["nguon"],
                                  tin_cay=r["muc_tin_cay"], lat=r["lat"], lon=r["lon"]) for r in ds]

    # ------------------------------------------------------------------ TOI UU DI CHUYEN NHIEU NGAY (thu nghiem 11/2026)
    def _xy_km(self, ks):
        """toa do phang (km) cua cac dia diem: lon x cos(lat) x 111, lat x 111."""
        lat = np.array([self.dd[k]["lat"] for k in ks], float)
        lon = np.array([self.dd[k]["lon"] for k in ks], float)
        return np.c_[lon * np.cos(np.radians(lat.mean())) * 111.0, lat * 111.0]

    def cum_theo_ngay(self, yc):
        """GOM CUM TRUOC, XEP SAU: M = so ngay x (toi da diem + 2) ung vien thuong cao nhat -> so_ngay cum CAN BANG theo
        dia ly (k-means co gioi han kich thuoc, tam co trong so = diem thuong) -> [tap diem cua ngay d]; cum giau thuong
        nhat cho ngay 1. Tat dinh (khoi tao: diem thuong cao nhat roi diem xa nhat)."""
        D = yc.so_ngay
        ds = [k for k in self.dia_diem_vung(yc.vung, yc.gom_tu_dong)
              if k not in self.cha and k not in self.chi_di_qua and k not in yc.tranh
              and yc.so_thich.get(self.dd[k]["nhom"], 1) > 0]
        if len(ds) < 2 * D:
            return None
        truoc_ = list(getattr(self, "truoc_chuyen", []))
        self.truoc_chuyen = []
        try:
            th = dict(zip(ds, self.phan_thuong(yc, ds, None, yc.gio_bat_dau / 60, yc.thu_bat_dau % 7)[0]))
        finally:
            self.truoc_chuyen = truoc_
        M = min(len(ds), D * (int(yc.toi_da_diem) + 2))
        ung = sorted(ds, key=lambda k: -th[k])[:M]
        ung += [k for k in yc.bat_buoc if k in th and k not in ung]
        X, w = self._xy_km(ung), np.array([max(th[k], 1e-6) for k in ung])
        tam = [X[0]]
        while len(tam) < D:
            d2 = np.min([((X - c) ** 2).sum(1) for c in tam], axis=0)
            tam.append(X[int(np.argmax(d2))])
        tam = np.array(tam)
        cap = math.ceil(len(ung) / D) + 1
        gan = np.zeros(len(ung), int)
        for _ in range(30):
            kc = ((X[:, None, :] - tam[None, :, :]) ** 2).sum(2)
            dem, moi = np.zeros(D, int), -np.ones(len(ung), int)
            for i, c in sorted(((i, c) for i in range(len(ung)) for c in range(D)), key=lambda z: kc[z[0], z[1]]):
                if moi[i] < 0 and dem[c] < cap:
                    moi[i], dem[c] = c, dem[c] + 1
            if (moi == gan).all():
                break
            gan = moi
            tam = np.array([(X[gan == c] * w[gan == c, None]).sum(0) / w[gan == c].sum() if (gan == c).any() else tam[c]
                            for c in range(D)])
        cum = [{ung[i] for i in range(len(ung)) if gan[i] == c} for c in range(D)]
        return sorted(cum, key=lambda s: -sum(th[k] for k in s))

    def chia_lai_theo_ngay(self, yc, ds_ngay, ms=None):
        """CHON ROI CHIA LAI: tap diem cach tham lam da chon -> bai toan NHIEU XE (OR-Tools, moi ngay 1 xe xuat phat / ve
        khach san) chia lai diem cho cac ngay voi TONG KM DUONG BO nho nhat; rang buoc: so diem / ngay <= nhieu nhat cua lich
        goc, thoi gian (tham quan + di chuyen 25 km/h) <= khung ngay - 2,5 gio an uong, diem chi vao ngay mo cua / co su
        kien. -> [tap diem cua ngay d] hoac None."""
        P = [x["ma"] for n in ds_ngay for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh" and x.get("ma") is not None]
        D = yc.so_ngay
        if len(P) < 3 or len(ds_ngay) != D:
            return None
        c = self.cp.loc[yc.vung]
        lat0, lon0 = float(c["khach_san_lat"]), float(c["khach_san_lon"])
        lat = [lat0] + [self.dd[k]["lat"] for k in P]
        lon = [lon0] + [self.dd[k]["lon"] for k in P]
        n = len(lat)
        km = np.array([np.ravel(km_duong(lat[i], lon[i], np.array(lat), np.array(lon))) for i in range(n)])
        mgr = pywrapcp.RoutingIndexManager(n, D, 0)
        r = pywrapcp.RoutingModel(mgr)
        cst = r.RegisterTransitMatrix([[int(round(km[i, j] * 100)) for j in range(n)] for i in range(n)])
        r.SetArcCostEvaluatorOfAllVehicles(cst)
        dem = r.RegisterUnaryTransitVector([0] + [1] * (n - 1))
        so_max = max(n_.get("so_diem", 0) for n_ in ds_ngay)
        r.AddDimension(dem, 0, int(so_max), True, "dem")
        phut = [0] + [int(self.dd[k]["phut"]) for k in P]
        tgm = r.RegisterTransitMatrix([[int(phut[i] + km[i, j] / 25 * 60) for j in range(n)] for i in range(n)])
        r.AddDimension(tgm, 0, int(max(60, yc.gio_ket_thuc - yc.gio_bat_dau - 150)), True, "tg")
        for j, k in enumerate(P, start=1):
            duoc = [d for d in range(D) if (yc.thu_bat_dau + d) % 7 not in self.dd[k]["nghi_so"]
                    and self.khung(k, (yc.thu_bat_dau + d) % 7) is not None]
            if duoc and len(duoc) < D:
                r.VehicleVar(mgr.NodeToIndex(j)).SetValues([-1] + duoc)   # -1: diem bi bo (disjunction)
            r.AddDisjunction([mgr.NodeToIndex(j)], 10 ** 7)           # bo diem: phat rat nang (chi khi bat kha thi)
        p = pywrapcp.DefaultRoutingSearchParameters()
        p.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
        p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        if self.so_loi_giai > 0:
            p.solution_limit = int(self.so_loi_giai)
            p.time_limit.FromMilliseconds(15000)
        else:
            p.time_limit.FromMilliseconds(ms or CHIA_LAI_MS)
        sol = r.SolveWithParameters(p)
        if sol is None:
            return None
        # km (x100) cua cach chia HIEN TAI theo dung thu tu trong lich, cung ma tran -> khong giam du -> khong lap lai
        vt, cu = {k: j for j, k in enumerate(P, start=1)}, 0
        cu_tap = []
        for n_ in ds_ngay:
            q = [vt[x["ma"]] for x in n_.get("lich", []) if x.get("loai_nut") == "dia_danh" and x.get("ma") is not None]
            cu_tap.append({P[j - 1] for j in q})
            cu += sum(int(round(km[a, b] * 100)) for a, b in zip([0] + q, q + [0])) if q else 0
        if sol.ObjectiveValue() >= NGUONG_CHIA_LAI * cu:
            return None
        out = []
        for d in range(D):
            ix, s = r.Start(d), set()
            while not r.IsEnd(ix):
                nd = mgr.IndexToNode(ix)
                if nd > 0:
                    s.add(P[nd - 1])
                ix = sol.Value(r.NextVar(ix))
            out.append(s)
        return None if out == cu_tap else out

    def thay_cho_ds(self):
        """{chi so diem: chi so diem no THAY CHO} (cot thay_cho cua diem them tinh, 21/11/2026: 'Di thuyen rong tren song
        Huong' thay cho 'Song Huong' dao bo song) - chon diem nay thi khong xep diem kia (trung trai nghiem)."""
        if not hasattr(self, "_thay_cho"):
            vt = {(r["vung"], r["ten"]): k for k, r in enumerate(self.dd)}
            self._thay_cho = {k: vt[(r["vung"], r["thay_cho"])] for k, r in enumerate(self.dd)
                              if r.get("thay_cho") and (r["vung"], r["thay_cho"]) in vt}
        return self._thay_cho

    def lap(self, yc: YeuCauVN):
        """Lap lich nhieu ngay trong ngan sach nguoi dung nhap."""
        tc_ = self.thay_cho_ds()
        tranh_them = [tc_[k] for k in yc.bat_buoc if k in tc_ and tc_[k] not in yc.bat_buoc and tc_[k] not in yc.tranh]
        if tranh_them:
            yc = replace(yc, tranh=list(yc.tranh) + tranh_them)
        self.ngay_gia = _dt_mod.date.fromisoformat(yc.ngay_bat_dau) if yc.ngay_bat_dau else None   # gia truoc vong ngay
        cd = self.chi_phi_co_dinh(yc)
        co_dinh = cd["luu_tru"] + cd["an_uong"]
        du_phong = DU_PHONG * yc.ngan_sach
        con_lai = yc.ngan_sach - co_dinh - du_phong
        kq = dict(co_dinh=cd, du_phong=du_phong, ngan_sach=yc.ngan_sach, ngay=[], kha_thi=con_lai >= 0)
        if con_lai < 0:
            goi_y = []
            for h in ["tiet_kiem", "3sao", "4_5sao"]:
                for a in ["tiet_kiem", "trung_binh", "cao"]:
                    x = self.chi_phi_co_dinh(replace(yc, hang_ks=h, muc_an=a))
                    if x["luu_tru"] + x["an_uong"] + du_phong <= yc.ngan_sach:
                        goi_y.append(f"khách sạn {HANG_KS[h]} + ăn {MUC_AN[a].lower()}")
            kq["loi"] = (f"Ngân sách {_so_tien(yc.ngan_sach)} không đủ cho chi phí cố định "
                         f"{_so_tien(co_dinh)} (lưu trú + ăn uống) và dự phòng {_so_tien(du_phong)}.")
            kq["goi_y"] = goi_y

            def co_dinh_theo(h, a, n):
                x = self.chi_phi_co_dinh(replace(yc, hang_ks=h, muc_an=a, so_ngay=n,
                                                 so_dem=max(0, yc.so_dem - (yc.so_ngay - n))))
                return x["luu_tru"] + x["an_uong"]
            kq["goi_y_sua"] = goi_y_sua_ngan_sach(yc, co_dinh_theo)
            return kq
        # chia deu dia diem cho cac ngay (vung it dia diem khong bi don het vao ngay dau)
        so_dd = len(self.dia_diem_vung(yc.vung, yc.gom_tu_dong))
        yc = replace(yc, toi_da_diem=min(yc.toi_da_diem, math.ceil(so_dd / yc.so_ngay) + 1))
        khu = self.chia_khu(yc)
        tb0 = con_lai / yc.so_ngay
        bu_ = self.bu_vuot_ngan_sach(yc)                   # diem nguoi dung them, cho vuot ngan sach

        def chay(he_tran, khu=khu, theo_ngay=None, mem=False, chat=False):
            """lap tung ngay; 1 ngay duoc chi toi he_tran x muc trung binh con lai. Tra ve (ds ngay, co ngay bi thieu tien).
            theo_ngay: [tap dia diem] cho tung ngay (chien luoc cum / chia_lai) - ngay d chi xet tap do (+ diem bat buoc);
            ngay ra < 2 diem -> lap lai khong gioi han, lay phuong an thuong cao hon."""
            da_tham, con_bb, cl, ds_ngay, thieu = set(), list(yc.bat_buoc), con_lai, [], False
            da_dung_quan = set()                               # khong goi y lap lai 1 quan trong ca chuyen
            self.truoc_chuyen = []
            for d in range(yc.so_ngay):
                self.thu_con_lai = {(yc.thu_bat_dau + x) % 7 for x in range(d + 1, yc.so_ngay)}
                self.dat_am_lich(yc, getattr(self, "ngay_lech", 0) + d, yc.so_ngay - d - 1)
                self.dat_thoi_tiet(yc, getattr(self, "ngay_lech", 0) + d, yc.vung)
                tran = cl / (yc.so_ngay - d)
                if self.thuc_te:
                    tran = min(cl, he_tran * tran)
                thieu = thieu or (d > 0 and tran < 0.5 * tb0)    # ngay sau con < 1/2 muc trung binh ban dau
                tran += sum(bu_[k] for k in con_bb if k in bu_)   # ngay nay du tien cho diem nguoi dung chu dong them
                thu = (yc.thu_bat_dau + d) % 7
                self.khu_con_lai = {x[i][3] for x in (khu[d + 1:] if khu else []) for i in (0, 1)}
                yc_ngay, goc, dich, an_sang = self.ngay_den_ve(yc, yc, d == 0, d == yc.so_ngay - 1,
                                                               *(khu[d] if khu else (None, None)))
                g_ = (getattr(self, "gioi_han_ngay", None) or {}).get(getattr(self, "ngay_lech", 0) + d)
                if g_:                                       # nguoi dung yeu cau ngay nay nhe hon (chinh lich bang cau)
                    yc_ngay = replace(yc_ngay, toi_da_diem=min(yc_ngay.toi_da_diem, g_), thong_tha=True)
                self._gioi_han_ngay = set(theo_ngay[d]) if theo_ngay and not mem else None
                self._cum_mem_ngay = set(theo_ngay[d]) if theo_ngay and mem else None
                self._thu_tu_ngay = list(theo_ngay[d]) if chat and getattr(yc, "giu_thu_tu", True) else None
                # keo tha: diem bat buoc CUA NGAY NAY thoi (diem giao ngay khac khong duoc "loi" sang)
                bb_ = [k for k in con_bb if k in set(theo_ngay[d])] if chat else con_bb
                try:
                    if theo_ngay and not mem:                    # ngay da giao san tap diem -> bai toan nho
                        yc_ngay = replace(yc_ngay, solver_ms=min(yc_ngay.solver_ms, SOLVER_MS_GIAO))
                    ng = self.lap_ngay(yc_ngay, thu, tran, da_tham, [], bb_, goc, dich)
                finally:
                    self._gioi_han_ngay = self._cum_mem_ngay = self._thu_tu_ngay = None
                if theo_ngay and not mem and not chat and ng.get("so_diem", 0) < 2:   # cum / chia lai khong du -> xep tu do
                    ng_tu_do = self.lap_ngay(yc_ngay, thu, tran, da_tham, [], con_bb, goc, dich)
                    if ng_tu_do.get("thuong", 0.0) > ng.get("thuong", 0.0):
                        ng = ng_tu_do
                if self.thuc_te and not chat and ng.get("so_diem", 0) == 0 and tran > 0 and self.nguong_gia_tri > 0:
                    # NGAY TRONG (them 11/2026): diem con du tien thuong bi loc "gia tri thap" (diem ngoai tour < 30 % moc)
                    # -> lap lai ngay do KHONG loc: mot diem nho van hon ca ngay trong (Ha Long 7 trieu / 2 nguoi: ngay 2
                    # con ~1 trieu nhung 0 diem vi diem con lai hoac bi loc hoac la tour thuyen 1,6 trieu)
                    g_ = self.nguong_gia_tri
                    self.nguong_gia_tri = 0.0
                    try:
                        ng2 = self.lap_ngay(yc_ngay, thu, tran, da_tham, [], con_bb, goc, dich)
                    finally:
                        self.nguong_gia_tri = g_
                    if ng2.get("so_diem", 0) > 0:
                        ng = ng2
                self.gan_quan_an(yc_ngay, ng, da_dung_quan, an_sang=an_sang)
                if not an_sang and self.thuc_te:
                    ng.setdefault("bua_bo", []).append("sang")    # den sau gio an sang
                ng["thoi_tiet"] = self.tt_hom_nay if self.thuc_te else None
                ds_ngay.append(ng)
                cl -= ng["chi_phi"]
                ma = [x["ma"] for x in ng["lich"] if x.get("loai_nut") == "dia_danh"]
                # tien bu cua diem nguoi dung them la TUI RIENG: ngay xep duoc diem do -> khong tru vao ngay sau
                cl += min(ng["chi_phi"], sum(bu_[k] for k in ma if k in bu_))
                da_tham |= set(ma)
                con_bb = [k for k in con_bb if k not in ma]
                self.truoc_chuyen += ma
            return ds_ngay, thieu

        pn_ = getattr(yc, "phan_ngay", None)
        pn_ = [list(x) for x in pn_] if pn_ and len(pn_) == yc.so_ngay else None
        # keo tha: tran / ngay rong hon (nguoi dung tu dat nhieu diem vao 1 ngay; tong van <= ngan sach con lai)
        ds_ngay, thieu = chay(HE_SO_TRAN_NGAY * 3, khu, pn_, chat=True) if pn_ else chay(HE_SO_TRAN_NGAY)
        trong = any(n.get("so_diem", 0) == 0 and n.get("tran", 0) > 0 or n.get("so_diem", 0) == 0 and thieu
                    for n in ds_ngay)
        # (01/12/2026) tran / khu cua phuong an ngan sach DA CHON -> cac buoc toi uu di chuyen ben duoi lap lai ngay voi
        # CUNG cach chia tien (truoc luon dung HE_SO_TRAN_NGAY -> "chia lai" sau "chia deu" lai don tien vao ngay dau)
        he_chon, khu_chon = HE_SO_TRAN_NGAY, khu
        if self.thuc_te and (thieu or trong) and not pn_:
            # PHAN BO NGAN SACH / KHU O: ngay dau chi nhieu lam ngay sau thieu tien, hoac tien chuyen khu (taxi + hanh
            # ly) an het ngan sach ngay -> lap them phuong an CHIA DEU (tran = muc trung binh con lai) va phuong an O 1
            # KHU; giu phuong an co TONG DIEM THUONG (muc tieu cua bo lap lich) cao nhat
            # khoa so sanh: (so ngay KHONG co diem nao, -tong diem thuong). Truoc chi so tong diem thuong -> phuong an
            # don tien vao ngay dau (vd Ha Long: ngay 1 taxi 3,9 trieu di Yen Tu, ngay 3 con 67 nghin, trong) van thang
            # vi tong thuong cao hon; nguoi dung khong chap nhan mot ngay trong ca ngay.
            # (sua 01/12/2026) them "so ngay CHI CON <= 1 diem" truoc tong thuong: phuong an don tien van co the nhet 1
            # diem re vao ngay cuoi cho khoi "trong" (Ha Long 3 ngay 12 trieu, cau hinh mac dinh: [5, 4, 1] diem, ngay 3
            # chi con ~100 nghin -> Cho Cai Dam, thuong 7,22) va thang chia deu ([5, 4, 2] diem, thuong 7,18) chi vi hon
            # 0,04 diem thuong. Ngay bi bo doi chi con 1 diem nguoi dung cung coi nhu bo trong.
            tong = lambda ds: (-sum(1 for n in ds if n.get("so_diem", 0) == 0),  # noqa: E731
                               -sum(1 for n in ds if n.get("so_diem", 0) <= 1),
                               sum(n.get("thuong", 0.0) for n in ds))
            truoc_ = list(self.truoc_chuyen)
            for nhan_, he_, khu_ in (("chia_deu_ngan_sach", 1.0, khu), ("mot_khu", HE_SO_TRAN_NGAY, None)):
                # (sua 11/2026) truoc: "(khu_ is khu and ...) or (khu_ is None and not khu)" -> vung KHONG chia khu (khu =
                # None, phan lon vung) thi ve sau cung dung cho phuong an chia deu -> chia deu KHONG BAO GIO chay
                if (nhan_ == "chia_deu_ngan_sach" and HE_SO_TRAN_NGAY <= 1) or (nhan_ == "mot_khu" and not khu):
                    continue
                ds2, _ = chay(he_, khu_)
                if tong(ds2) > tong(ds_ngay):
                    ds_ngay, truoc_ = ds2, list(self.truoc_chuyen)
                    kq["phuong_an_ngan_sach"] = nhan_
                    he_chon, khu_chon = he_, khu_
            self.truoc_chuyen = truoc_
        diem_ = lambda ds: sum(n.get("so_diem", 0) for n in ds)  # noqa: E731
        trong_ = lambda ds: sum(1 for n in ds if n.get("so_diem", 0) == 0)  # noqa: E731
        mong_ = lambda ds: sum(1 for n in ds if n.get("so_diem", 0) <= 1)  # noqa: E731
        km_ = lambda ds: sum(float(x.get("km") or 0) for n in ds for x in n.get("lich", []))  # noqa: E731
        cl_ = getattr(self, "chien_luoc_ngay", "goc")
        if self.thuc_te and cl_ != "goc" and not khu and yc.so_ngay >= 2 and not pn_:
            # TOI UU DI CHUYEN NHIEU NGAY (thu nghiem 11/2026, train/danh_gia_app/so_sanh_chien_luoc_ngay.py)
            truoc_ = list(self.truoc_chuyen)
            theo_ngay = (self.cum_theo_ngay(yc) if cl_ in ("cum", "cum_mem") else
                         self.chia_lai_theo_ngay(yc, ds_ngay) if cl_ == "chia_lai" else None)
            if theo_ngay:
                ds2, _ = chay(he_chon, khu_chon, theo_ngay, mem=cl_ == "cum_mem")
                # cum: nhan neu khong them ngay trong; chia_lai: nhan neu KHONG mat diem, khong them ngay trong / ngay chi
                # con <= 1 diem (01/12/2026) va tong km giam
                nhan = (trong_(ds2) <= trong_(ds_ngay) if cl_ in ("cum", "cum_mem") else
                        diem_(ds2) >= diem_(ds_ngay) and trong_(ds2) <= trong_(ds_ngay) and mong_(ds2) <= mong_(ds_ngay)
                        and km_(ds2) < km_(ds_ngay))
                if nhan:
                    ds_ngay, truoc_ = ds2, list(self.truoc_chuyen)
                    kq["chien_luoc_ngay"] = cl_
            self.truoc_chuyen = truoc_
        if getattr(yc, "it_di_chuyen", False) and not pn_:
            # TUY CHON NGUOI DUNG "di thong tha, it di chuyen" (11/2026): thu 2 phuong an - phat km manh (W_KM_IT_DI) va
            # gom cum + phat km manh - NHAN phuong an it km nhat NEU it km hon lich thuong, khong them ngay trong, giu
            # >= TY_LE_DIEM_IT_DI so diem. (Gom cum mot minh co the LAM TANG km o vung co cum xa khach san - Da Lat,
            # Sa Pa, Nha Trang khi thu - nen khong dung truc tiep.)
            if self.thuc_te and yc.so_ngay >= 2:                       # vung chia khu: chi phat km (giu moi ngay 1 khu)
                truoc_, km0, ung, w_cu = list(self.truoc_chuyen), km_(ds_ngay), [], self.w_km
                try:
                    self.w_km = max(w_cu, W_KM_IT_DI)
                    ds_p, tc_p = chay(he_chon, khu_chon)[0], list(self.truoc_chuyen)
                    tn_cl = None if khu else self.chia_lai_theo_ngay(yc, ds_p)    # lich thuong da "chia lai" -> chia lai ca
                    if tn_cl:                                                    # phuong an phat km cho cong bang
                        ds_q = chay(he_chon, khu_chon, tn_cl)[0]
                        if diem_(ds_q) >= diem_(ds_p) and trong_(ds_q) <= trong_(ds_p) and km_(ds_q) < km_(ds_p):
                            ds_p, tc_p = ds_q, list(self.truoc_chuyen)
                    ung.append(("phat_km", ds_p, tc_p))
                    tn_ = None if khu else self.cum_theo_ngay(yc)
                    if tn_:
                        ung.append(("gom_cum", chay(he_chon, khu_chon, tn_)[0], list(self.truoc_chuyen)))
                finally:
                    self.w_km = w_cu
                hop_ = [u for u in ung if trong_(u[1]) <= trong_(ds_ngay) and km_(u[1]) < km0
                        and diem_(u[1]) >= TY_LE_DIEM_IT_DI * diem_(ds_ngay)]
                if hop_:
                    d0_ = diem_(ds_ngay)
                    ten_, ds_ngay, truoc_ = min(hop_, key=lambda u: km_(u[1]))
                    kq["chien_luoc_ngay"] = "it_di_chuyen"
                    kq["it_di_chuyen"] = dict(cach=ten_, km_ngay_truoc=km0 / yc.so_ngay, km_ngay_sau=km_(ds_ngay) / yc.so_ngay,
                                              diem_truoc=d0_, diem_sau=diem_(ds_ngay))
                else:
                    kq["chien_luoc_ngay_bo_qua"] = "lịch thường đã là lịch ít di chuyển nhất trong các phương án thử"
                self.truoc_chuyen = truoc_
            else:
                kq["chien_luoc_ngay_bo_qua"] = "chuyến 1 ngày" if yc.so_ngay < 2 else ""
        kq["ngay"] = ds_ngay
        kq["bien_doi"] = sum(n["chi_phi"] for n in kq["ngay"])
        co_dinh -= hoan_tien_an(self, yc, kq)
        kq["tong"] = co_dinh + kq["bien_doi"]
        kq["con_du"] = yc.ngan_sach - kq["tong"]
        assert kq["tong"] <= yc.ngan_sach + 1 + sum(bu_.values()), "vuot ngan sach"
        kq["canh_bao"] = self.canh_bao(yc, kq)
        self.bao_vuot_ngan_sach(yc, kq, bu_)
        _ten_xep = {self.dd[x["ma"]]["ten"] for n_ in kq["ngay"] for x in n_.get("lich", []) if x.get("ma") is not None}
        for n_ in kq["ngay"]:                       # diem bat buoc DA XEP o ngay khac -> khong bao "khong xep duoc"
            n_["bat_buoc_bi_bo"] = {t_: l_ for t_, l_ in n_.get("bat_buoc_bi_bo", {}).items() if t_ not in _ten_xep}
        self.goi_y_lap_trong(yc, kq["ngay"])
        return kq


# ======================================================================================================
# LICH TRINH NHIEU THANH PHO (tuyen): chia ngay theo vung, di chuyen lien tinh, ngan sach chung khong vuot
# ======================================================================================================
DAO_VN = {"phu_quoc", "con_dao"}
# DAO DI TAU (khong co san bay): (dong / nguoi / luot - muc CAO trong cac nguon, phut them gom cho tau, ghi chu)
DAO_TAU = {"ly_son": (237_000, 90, "tàu cao tốc Sa Kỳ – Lý Sơn ~237.000 đ/người/lượt (plo.vn; giá đổi theo nhiên liệu), "
                                   "đi tàu + chờ ~1,5 giờ"),
           "cat_ba": (350_000, 90, "tàu cao tốc Hải Phòng – Cát Bà 250.000–350.000 đ/người/lượt (sunparadiseland.com "
                                   "2026; tính mức cao), đi tàu + chờ ~1,5 giờ")}
GIO_KHOI_HANH = 7 * 60 + 30            # ngay chuyen tinh: roi khach san cu luc 7:30 sau bua sang


# CHUYEN LIEN VUNG CO NGUON (quan tri nhap, web/backend bang chuyen_lien_vung, 11/2026): bo.lien_vung = {(tu, den): [dong]}
# dong = dict(phuong_tien may_bay|tau_hoa|xe_khach|tau_thuy, hang, gio_di, thoi_luong (phut tren xe / tau / may bay),
# gia (nguoi / chieu), ngay_chay ("T2;T4" hoac ""), nguon, ngay_kiem_tra). Khong co dong -> giu uoc luong cu.
TEN_PT_LV = {"may_bay": "máy bay", "tau_hoa": "tàu hỏa", "xe_khach": "xe khách / limousine", "tau_thuy": "tàu / phà"}
THEM_PHUT_LV = {"may_bay": 150, "tau_hoa": 45, "xe_khach": 30, "tau_thuy": 45}   # ra san bay / ga / ben + cho (uoc luong)


def _chuyen_co_nguon(bo, a, b, pt_uoc, so_nguoi):
    ds = (getattr(bo, "lien_vung", None) or {}).get((a, b)) or []
    if not ds:
        return None
    hop = [x for x in ds if TEN_PT_LV.get(x["phuong_tien"], "") in pt_uoc] or ds   # uu tien cung loai voi uoc luong
    x = min(hop, key=lambda r: (float(r["gia"]), float(r["thoi_luong"])))
    ten = TEN_PT_LV.get(x["phuong_tien"], x["phuong_tien"]) + (f" ({x['hang']})" if x.get("hang") else "")
    them = THEM_PHUT_LV.get(x["phuong_tien"], 30)
    gc = (f"Theo {x['nguon']} (kiểm tra {x['ngay_kiem_tra']}): {int(x['thoi_luong'])} phút trên "
          f"{TEN_PT_LV.get(x['phuong_tien'], '')}" + (f", khởi hành {x['gio_di']}" if x.get("gio_di") else "")
          + (f", chạy {x['ngay_chay'].replace(';', ', ')}" if x.get("ngay_chay") else "")
          + f"; cộng ~{them} phút ra ga / bến / sân bay (ước lượng)")
    if len(ds) > 1:
        gc += f"; có {len(ds)} lựa chọn – xem bảng chuyến"
    return dict(phuong_tien=ten, phut=int(float(x["thoi_luong"]) + them), tien=float(x["gia"]) * so_nguoi,
                ghi_chu=gc, co_nguon=True, lua_chon=[dict(r) for r in ds],
                thang_toi_dao=x["phuong_tien"] == "tau_thuy",
                bat_dau=(_phut(x["gio_di"]) - them) if x.get("gio_di") else None)   # roi khach san (phut trong ngay)


TOC_DO_XE_MAY_DUONG_DAI = 40.0  # km/h tren quoc lo (gom cham qua thi tran) - uoc luong
NGHI_XE_MAY_MOI_100KM = 15       # phut nghi / 100 km khi chay xe may duong dai


def di_chuyen_lien_tinh(bo, a, b, so_nguoi, xe_may=False):
    """Uoc luong phuong tien, thoi gian (phut, tu cua den cua), chi phi (dong, ca nhom) giua 2 vung.
    Duong bo: km = duong bo that (OSRM) giua 2 khach san trung tam; toc do 55 km/h (> 150 km) hoac 45 km/h, + 30 phut; gia ~1.100 d/km/nguoi
    (toi thieu 150 nghin) - doi chieu: limousine Ha Noi - Sa Pa 250-450 nghin, 5-6 gio (vietnamtourism.com).
    May bay: > 700 km hoac den / di dao; 4,5 gio tu cua den cua; ~1,5 trieu/nguoi (bang gia Vietnam Airlines 2026:
    1,0-1,7 trieu/chieu da gom thue). Tat ca la UOC LUONG."""
    ca, cb = bo.cp.loc[a], bo.cp.loc[b]
    km = float(np.ravel(km_duong(float(ca["khach_san_lat"]), float(ca["khach_san_lon"]),
                                 np.array([float(cb["khach_san_lat"])]), np.array([float(cb["khach_san_lon"])])))[0])
    dao = (a in DAO_VN) or (b in DAO_VN) or a in DAO_TAU or b in DAO_TAU
    if xe_may and not dao and km <= 700:
        # (03/12/2026) tu chay xe may: xang theo km x so xe; khong co chuyen co nguon / tau
        so_xe = math.ceil(so_nguoi / NGUOI_MOI_XE_MAY)
        phut = km / TOC_DO_XE_MAY_DUONG_DAI * 60 + km / 100 * NGHI_XE_MAY_MOI_100KM + 30
        return dict(phuong_tien="xe máy (tự chạy)", km=round(km), phut=int(round(phut)),
                    tien=km * XANG_XE_MAY_KM * so_xe,
                    ghi_chu=(f"Tiền xăng ước lượng {so_xe} xe × ~{XANG_XE_MAY_KM} đ/km; ~"
                             f"{int(TOC_DO_XE_MAY_DUONG_DAI)} km/h, nghỉ ~{NGHI_XE_MAY_MOI_100KM} phút mỗi 100 km – "
                             "nên khởi hành sớm, tránh chạy đêm"))
    if km > 700 or (a in DAO_VN) != (b in DAO_VN) or (a in DAO_VN and b in DAO_VN and a != b):
        kq = dict(phuong_tien="máy bay", km=round(km), phut=270, tien=1_500_000 * so_nguoi,
                  ghi_chu="Ước lượng: ~2 giờ bay + 2,5 giờ ra sân bay / làm thủ tục; giá ~1,5 triệu/người/chiều")
    else:
        phut = (km / (55.0 if km > 150 else 45.0) + 0.5) * 60
        kq = dict(phuong_tien="xe limousine / xe khách", km=round(km), phut=int(round(phut)),
                  tien=max(150_000, 1_100 * km) * so_nguoi,
                  ghi_chu="Ước lượng theo quãng đường (~1.100 đ/km/người); kiểm tra giá nhà xe trước khi đi")
    co = _chuyen_co_nguon(bo, a, b, kq["phuong_tien"], so_nguoi)
    if co is not None:                                 # quan tri da nhap chuyen THAT co nguon cho chang nay
        co["km"] = kq["km"]
        kq = co
    for d in {a, b} & set(DAO_TAU):                    # dao khong co san bay: them chang tau
        if kq.get("thang_toi_dao"):                    # chuyen co nguon da di thang ra dao (tau / pha)
            break
        gia, them_phut, ten_tau = DAO_TAU[d]
        kq.update(phuong_tien=kq["phuong_tien"] + " + tàu", phut=kq["phut"] + them_phut, tien=kq["tien"] + gia * so_nguoi,
                  ghi_chu=kq["ghi_chu"] + f"; {ten_tau}")
    return kq


def hoan_tien_an(bo, yc, kq):
    """TIEN AN THEO BUA THUC TE: tru cac bua KHONG an trong chuyen (den sau gio an / da ra san bay). Tien an co dinh
    tinh truoc cho du moi ngay (an toan cho ngan sach), sau khi lap lich thi tra lai phan bua bo."""
    if not bo.thuc_te:
        return 0.0
    ty = {"sang": 0.25, **{m: b["ty_le"] for m, b in BUA.items()}}
    tien, so_bua = 0.0, 0
    for n in kq["ngay"]:
        an_ngay = float(bo.cp.loc[n.get("vung", yc.vung), f"an_{yc.muc_an}"]) * yc.so_nguoi
        for m in set(n.get("bua_bo", [])):
            tien += an_ngay * ty.get(m, 0.0)
            so_bua += 1
    kq["co_dinh"]["an_uong"] -= tien
    kq["co_dinh"]["bua_bo"] = so_bua
    return tien


def chia_ngay(bo, tuyen, so_ngay, gom_tu_dong=True):
    """Chia so ngay cho tung vung ty le voi so dia diem (moi vung >= 1 ngay). Vung IT DIEM (vd Ly Son 3 diem) khong nhan
    qua SUC_CHUA_NGAY diem / ngay -> ngay thua chuyen sang vung con cho; het cho moi vung moi vuot (canh_bao bao ngay trong)."""
    so_dd = np.array([len(bo.dia_diem_vung(v, gom_tu_dong)) for v in tuyen])
    w = np.maximum(4, so_dd).astype(float)
    suc_chua = np.maximum(1, np.ceil(so_dd / SUC_CHUA_NGAY)).astype(int)
    # vung den sau chang >= 5 gio (xe xa / tau ra dao): ngay den gan nhu het gio -> toi thieu 2 ngay neu du tong ngay
    toi_thieu = np.ones(len(tuyen), int)
    if so_ngay >= 2 * len(tuyen):
        for i in range(1, len(tuyen)):
            if di_chuyen_lien_tinh(bo, tuyen[i - 1], tuyen[i], 1)["phut"] >= 300 and so_dd[i] > SUC_CHUA_NGAY:
                toi_thieu[i] = 2
    d = np.maximum(toi_thieu, np.floor(so_ngay * w / w.sum())).astype(int)
    if suc_chua.sum() >= so_ngay:
        d = np.minimum(d, np.maximum(toi_thieu, suc_chua))
    while d.sum() < so_ngay:
        con_cho = d < suc_chua
        thieu = so_ngay * w / w.sum() - d
        d[int(np.argmax(np.where(con_cho, thieu, -np.inf) if con_cho.any() else thieu))] += 1
    while d.sum() > so_ngay:
        i = int(np.argmax(np.where(d > toi_thieu, d, -1)))
        d[i] -= 1
    return d.tolist()


GIO_ROI_NHA = 6 * 60          # di tu nha: roi nha luc 6:00 (uoc luong; chuyen co nguon co gio khoi hanh thi dung gio do)
GIO_VE_NHA = 22 * 60          # ngay cuoi: ve toi nha truoc 22:00
PHUT_NHAN_PHONG = 30          # toi noi -> gui do / nhan phong


def lap_tuyen(bo, yc, tuyen, ngay_moi_vung=None):
    """Lap lich cho tuyen (xem _lap_tuyen_trong) + (21/11/2026) CHANG DI TU NHA / VE NHA khi yc.noi_di la 1 vung cua app:
    tien di + ve (di_chuyen_lien_tinh: chuyen co nguon neu quan tri da nhap, khong thi uoc luong theo quang duong) TRU
    vao ngan sach truoc khi lap; ngay dau bat dau sau khi toi noi, ngay cuoi ket thuc kip ve truoc GIO_VE_NHA.
    noi_di rong / trung diem den -> y nhu truoc (so lieu danh gia da bao cao khong doi)."""
    noi_di = getattr(yc, "noi_di", "") or ""
    if not noi_di or noi_di not in bo.cp.index:
        return _lap_tuyen_trong(bo, yc, tuyen, ngay_moi_vung)
    xm = bool(getattr(yc, "xe_may_tu_chay", False)) and yc.phuong_tien == "xe_may"
    di = None if noi_di == tuyen[0] else dict(di_chuyen_lien_tinh(bo, noi_di, tuyen[0], yc.so_nguoi, xe_may=xm))
    ve = None if noi_di == tuyen[-1] else dict(di_chuyen_lien_tinh(bo, tuyen[-1], noi_di, yc.so_nguoi, xe_may=xm))
    tong = sum(c["tien"] for c in (di, ve) if c)
    if not di and not ve:
        return _lap_tuyen_trong(bo, yc, tuyen, ngay_moi_vung)
    ten_di = bo.ten_vung(noi_di)
    bd = kt = 0
    if di:
        roi = di.get("bat_dau") or GIO_ROI_NHA
        di.update(tu=ten_di, den=bo.ten_vung(tuyen[0]), gio_di=_dong_ho(roi), gio_den=_dong_ho(min(roi + di["phut"], 1439)),
                  chieu="di")
        bd = roi + di["phut"] + PHUT_NHAN_PHONG
    if ve:
        roi_ve = ve.get("bat_dau") or max(8 * 60, GIO_VE_NHA - ve["phut"])
        ve.update(tu=bo.ten_vung(tuyen[-1]), den=ten_di, gio_di=_dong_ho(roi_ve),
                  gio_den=_dong_ho(min(roi_ve + ve["phut"], 1439)), chieu="ve")
        kt = roi_ve - PHUT_NHAN_PHONG                        # tra phong / ra ben truoc gio di
    yc_t = replace(yc, noi_di="", ngan_sach=yc.ngan_sach - tong, gio_bd_ngay_dau=bd, gio_kt_ngay_cuoi=kt)
    den_ve = dict(tu=noi_di, ten_tu=ten_di, di=di, ve=ve, tong=tong)
    if yc_t.ngan_sach <= 0:
        return dict(ngan_sach=yc.ngan_sach, ngay=[], kha_thi=False, den_ve=den_ve, goi_y=[],
                    loi=f"Ngân sách {_so_tien(yc.ngan_sach)} không đủ cho riêng chặng đi lại khứ hồi từ {ten_di} "
                        f"(ước tính {_so_tien(tong)}).")
    kq = _lap_tuyen_trong(bo, yc_t, tuyen, ngay_moi_vung)
    kq["den_ve"] = den_ve
    kq["ngan_sach"] = yc.ngan_sach
    if kq.get("loi"):
        kq["loi"] = f"Sau khi trừ {_so_tien(tong)} đi lại khứ hồi từ {ten_di}: " + kq["loi"]
    if "tong" in kq:
        kq["tong"] += tong
        kq["con_du"] = yc.ngan_sach - kq["tong"]
    ng = kq.get("ngay") or []
    if ng and di and not ng[0].get("di_chuyen"):
        ng[0]["di_chuyen"] = di
    if ng and ve:
        ng[-1]["ve_nha"] = ve
    return kq


def _lap_tuyen_trong(bo, yc, tuyen, ngay_moi_vung=None):
    """Lap lich cho tuyen nhieu vung (vd ["da_nang_hoi_an", "hue"]). yc.so_ngay / yc.so_dem la TONG ca chuyen."""
    if len(tuyen) == 1:
        kq = bo.lap(replace(yc, vung=tuyen[0]))
        for n in kq.get("ngay", []):
            n["vung"] = tuyen[0]
        return kq
    bo.ngay_gia = _dt_mod.date.fromisoformat(yc.ngay_bat_dau) if yc.ngay_bat_dau else None
    d = list(ngay_moi_vung) if ngay_moi_vung else chia_ngay(bo, tuyen, yc.so_ngay, yc.gom_tu_dong)
    dem = list(d)
    dem[-1] = max(0, d[-1] - (sum(d) - yc.so_dem))           # dem cuoi cung tru di (ve trong ngay cuoi)
    so_phong = math.ceil(max(1, yc.so_nguoi - yc.so_tre_nho) / 2)
    luu_tru = sum(dem[i] * so_phong * float(bo.cp.loc[v, f"ks_{yc.hang_ks}"]) for i, v in enumerate(tuyen))
    an_uong = sum(d[i] * yc.so_nguoi * float(bo.cp.loc[v, f"an_{yc.muc_an}"]) for i, v in enumerate(tuyen))
    xm_ = bool(getattr(yc, "xe_may_tu_chay", False)) and yc.phuong_tien == "xe_may"
    chuyen = [di_chuyen_lien_tinh(bo, a, b, yc.so_nguoi, xe_may=xm_) for a, b in zip(tuyen[:-1], tuyen[1:])]
    qua_duong = {}                                              # chi so vung den -> [diem ghe tren duong]
    if bo.thuc_te and yc.phuong_tien == "xe_rieng":
        for i in range(1, len(tuyen)):
            if {tuyen[i - 1], tuyen[i]} == {"da_nang_hoi_an", "hue"}:
                ten_ghe = TREN_DUONG_DN_HUE if tuyen[i - 1] == "da_nang_hoi_an" else TREN_DUONG_DN_HUE[::-1]
                vt = {r["ten"]: k for k, r in enumerate(bo.dd[:bo.n_ra_soat])}
                ghe = [vt[t] for t in ten_ghe if t in vt and vt[t] not in yc.tranh and vt[t] not in bo.loai_bo]
                ca, cb = bo.cp.loc[tuyen[i - 1]], bo.cp.loc[tuyen[i]]
                diem = ([(float(ca["khach_san_lat"]), float(ca["khach_san_lon"]))] +
                        [(bo.dd[k]["lat"], bo.dd[k]["lon"]) for k in ghe] +
                        [(float(cb["khach_san_lat"]), float(cb["khach_san_lon"]))])
                chang = [float(np.ravel(km_duong(a[0], a[1], np.array([b[0]]), np.array([b[1]])))[0])
                         for a, b in zip(diem[:-1], diem[1:])]
                so_xe = math.ceil(yc.so_nguoi / 7)
                he = HE_SO_XE_7_CHO if yc.so_nguoi > 4 else 1.0
                lich_ghe, t_ = [], GIO_KHOI_HANH
                for k, c_km in zip(ghe, chang):
                    t_ += c_km / 40.0 * 60
                    lich_ghe.append((k, int(t_), round(c_km, 1)))
                    t_ += bo.dd[k]["phut"]
                t_ += chang[-1] / 40.0 * 60
                chuyen[i - 1] = dict(phuong_tien="xe riêng có tài xế (qua đèo Hải Vân)", km=round(sum(chang)),
                                     phut=int(t_ - GIO_KHOI_HANH),
                                     tien=max(XE_RIENG_NGAY, sum(chang) * XE_RIENG_KM) * he * so_xe,
                                     ghi_chu="Ghé " + ", ".join(bo.dd[k]["ten"] for k in ghe) + " trên đường; giá xe "
                                     "riêng ước lượng theo km như mục phương tiện (đường đèo, ~40 km/h)", ghe=lich_ghe)
                qua_duong[i] = ghe
    lien_tinh = sum(c["tien"] for c in chuyen)
    du_phong = DU_PHONG * yc.ngan_sach
    co_dinh = luu_tru + an_uong + lien_tinh
    con_lai = yc.ngan_sach - co_dinh - du_phong
    kq = dict(tuyen=tuyen, ngay_moi_vung=d, dem_moi_vung=dem, ngan_sach=yc.ngan_sach, du_phong=du_phong,
              co_dinh=dict(luu_tru=luu_tru, an_uong=an_uong, lien_tinh=lien_tinh, so_phong=so_phong),
              chuyen=chuyen, ngay=[], kha_thi=con_lai >= 0)
    if con_lai < 0:
        kq["loi"] = (f"Ngân sách {_so_tien(yc.ngan_sach)} không đủ cho chi phí cố định {_so_tien(co_dinh)} "
                     f"(lưu trú {_so_tien(luu_tru)}, ăn uống {_so_tien(an_uong)}, di chuyển liên tỉnh "
                     f"{_so_tien(lien_tinh)}) và dự phòng {_so_tien(du_phong)}.")
        kq["goi_y"] = []
        for h in ["tiet_kiem", "3sao", "4_5sao"]:
            for a in ["tiet_kiem", "trung_binh", "cao"]:
                cd = (sum(dem[i] * so_phong * float(bo.cp.loc[v, f"ks_{h}"]) for i, v in enumerate(tuyen)) +
                      sum(d[i] * yc.so_nguoi * float(bo.cp.loc[v, f"an_{a}"]) for i, v in enumerate(tuyen)) + lien_tinh)
                if cd + du_phong <= yc.ngan_sach:
                    kq["goi_y"].append(f"khách sạn {HANG_KS[h]} + ăn {MUC_AN[a].lower()}")

        def co_dinh_theo(h, a, _n):                      # nhieu vung: so ngay moi vung giu nguyen (khong goi y bot ngay)
            return (sum(dem[i] * so_phong * float(bo.cp.loc[v, f"ks_{h}"]) for i, v in enumerate(tuyen)) +
                    sum(d[i] * yc.so_nguoi * float(bo.cp.loc[v, f"an_{a}"]) for i, v in enumerate(tuyen)) + lien_tinh)
        kq["goi_y_sua"] = goi_y_sua_ngan_sach(yc, co_dinh_theo, cho_doi_ngay=False)
        return kq
    bo.truoc_chuyen = []
    da_tham, da_dung_quan = {k for g in qua_duong.values() for k in g}, set()   # diem tren duong: khong xep ngay khac
    con_bb = [b for b in yc.bat_buoc if b not in da_tham]
    bu_ = bo.bu_vuot_ngan_sach(yc)                       # diem nguoi dung them, cho vuot ngan sach (tui rieng)
    ngay_tong = 0
    for i, v in enumerate(tuyen):
        so_dd = len(bo.dia_diem_vung(v, yc.gom_tu_dong))
        yc_v = replace(yc, vung=v, toi_da_diem=min(yc.toi_da_diem, math.ceil(so_dd / d[i]) + 1))
        prefix = []
        khu = bo.chia_khu(replace(yc_v, so_ngay=d[i], so_dem=dem[i]), xet_den=i == 0, xet_ve=i == len(tuyen) - 1)
        for k in range(d[i]):
            thu = (yc.thu_bat_dau + ngay_tong) % 7
            bo.thu_con_lai = {(yc.thu_bat_dau + ngay_tong + x) % 7 for x in range(1, d[i] - k)}   # cung vung
            bo.dat_am_lich(yc, ngay_tong, d[i] - k - 1)
            bo.dat_thoi_tiet(yc, ngay_tong, v)
            yc_ngay, di = yc_v, None
            if k == 0 and i > 0:                           # ngay chuyen tinh
                kh_ = chuyen[i - 1].get("bat_dau") or GIO_KHOI_HANH   # chuyen co nguon co gio khoi hanh
                di = dict(chuyen[i - 1], tu=bo.ten_vung(tuyen[i - 1]), den=bo.ten_vung(v),
                          gio_di=_dong_ho(kh_), gio_den=_dong_ho(kh_ + chuyen[i - 1]["phut"]))
                bd = kh_ + chuyen[i - 1]["phut"] + 30
                if bd > yc.gio_ket_thuc - 90:
                    yc_ngay = replace(yc_v, gio_bat_dau=yc.gio_ket_thuc - 90, toi_da_diem=0)
                else:
                    yc_ngay = replace(yc_v, gio_bat_dau=max(yc.gio_bat_dau, bd))
            tran = con_lai / (yc.so_ngay - ngay_tong)
            if bo.thuc_te:
                tran = min(con_lai, HE_SO_TRAN_NGAY * tran)
            tran += sum(bu_[b] for b in con_bb if b in bu_ and bo.dd[b]["vung"] == v)   # diem nguoi dung chu dong them
            bo.khu_con_lai = {x[j][3] for x in (khu[k + 1:] if khu else []) for j in (0, 1)}
            yc_ngay, goc, dich, an_sang = bo.ngay_den_ve(yc, yc_ngay, ngay_tong == 0, ngay_tong == yc.so_ngay - 1,
                                                         *(khu[k] if khu else (None, None)))
            g_ = (getattr(bo, "gioi_han_ngay", None) or {}).get(ngay_tong)
            if g_:                                           # nguoi dung yeu cau ngay nay nhe hon (chinh lich bang cau)
                yc_ngay = replace(yc_ngay, toi_da_diem=min(yc_ngay.toi_da_diem, g_), thong_tha=True)
            pn_ = getattr(yc, "phan_ngay", None)
            pn_ = list(pn_[ngay_tong]) if pn_ and len(pn_) == yc.so_ngay else None
            bo._gioi_han_ngay, bo._thu_tu_ngay = ((set(pn_), pn_ if getattr(yc, "giu_thu_tu", True) else None)
                                                  if pn_ is not None else (None, None))
            try:
                ng = bo.lap_ngay(yc_ngay, thu, tran, da_tham, prefix,
                                 [b for b in con_bb if bo.dd[b]["vung"] == v and (pn_ is None or b in set(pn_))],
                                 goc, dich)
            finally:
                bo._gioi_han_ngay = bo._thu_tu_ngay = None
            bo.gan_quan_an(yc_ngay, ng, da_dung_quan, an_sang=an_sang and di is None)
            if not an_sang and bo.thuc_te:
                ng.setdefault("bua_bo", []).append("sang")    # den sau gio an sang
            ng.update(vung=v, ten_vung=bo.ten_vung(v), di_chuyen=di, thoi_tiet=bo.tt_hom_nay if bo.thuc_te else None)
            if di is not None and ng.get("lich") and ng["lich"][0].get("loai_nut") == "xuat_phat":
                x0 = ng["lich"][0]                                           # den vung moi: gui do / nhan phong
                x0.update(loai_nut="gui_do", ten=f"Gửi hành lý / nhận phòng ở {x0['ten']}", roi=x0["gio"])
            if di is not None and di.get("ghe") and ng.get("lich"):       # diem ghe tren duong -> dau lich ngay
                for vt_, (kg, phut_den, c_km) in enumerate(di["ghe"]):
                    dg = bo.dd[kg]
                    ng["lich"].insert(vt_, dict(
                        loai_nut="dia_danh", ma=kg, ten=dg["ten"], nhom=dg["nhom"], lat=dg["lat"], lon=dg["lon"],
                        den=phut_den - yc_ngay.gio_bat_dau, gio=_dong_ho(phut_den), roi=_dong_ho(phut_den + int(dg["phut"])),
                        tham_quan=dg["phut"], km=c_km, phuong_tien="xe riêng", tien_xe=0.0,
                        tien_ve=bo.ve_nhom(kg, yc), gia_ve=bo.gia_1(kg, yc.khach), ghi_chu_gia=bo.ghi_chu_gia(kg),
                        gio_mo=f"{dg['mo']}–{dg['dong']}", tin_cay=dg["muc_tin_cay"], ghi_chu=dg["ghi_chu"],
                        nguon=dg["nguon"], ly_do=["Ghé trên đường xe riêng Đà Nẵng ↔ Huế (tour thường đi đường đèo)"],
                        tu_dong=bool(dg["tu_dong"]), gom=[], tren_duong=True))
                ng["so_diem"] += len(di["ghe"])
                ng["chi_phi"] += sum(x.get("tien_ve", 0.0) for x in ng["lich"] if x.get("tren_duong"))
            kq["ngay"].append(ng)
            con_lai -= ng["chi_phi"]
            ma = [x["ma"] for x in ng["lich"] if x.get("loai_nut") == "dia_danh"]
            con_lai += min(ng["chi_phi"], sum(bu_[b] for b in ma if b in bu_))   # tien bu diem nguoi dung them: tui rieng
            da_tham |= set(ma)
            con_bb = [b for b in con_bb if b not in ma]
            bo.truoc_chuyen += ma
            prefix = []
            ngay_tong += 1
    kq["bien_doi"] = sum(n["chi_phi"] for n in kq["ngay"])
    co_dinh -= hoan_tien_an(bo, yc, kq)
    kq["tong"] = co_dinh + kq["bien_doi"]
    kq["con_du"] = yc.ngan_sach - kq["tong"]
    assert kq["tong"] <= yc.ngan_sach + 1 + sum(bu_.values()), "vuot ngan sach"
    kq["canh_bao"] = bo.canh_bao(yc, kq)
    bo.bao_vuot_ngan_sach(yc, kq, bu_)
    _ten_xep = {bo.dd[x["ma"]]["ten"] for n_ in kq["ngay"] for x in n_.get("lich", []) if x.get("ma") is not None}
    for n_ in kq["ngay"]:                       # diem bat buoc DA XEP o ngay khac -> khong bao "khong xep duoc"
        n_["bat_buoc_bi_bo"] = {t_: l_ for t_, l_ in n_.get("bat_buoc_bi_bo", {}).items() if t_ not in _ten_xep}
    bo.goi_y_lap_trong(yc, kq["ngay"])
    return kq

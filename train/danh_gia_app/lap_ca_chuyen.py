import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
LAP LICH CA CHUYEN MOT LAN (thu nghiem, so voi cach THAM LAM TUNG NGAY cua lap_lich_vn.BoLapLichVN.lap).

Mo hinh "team orienteering" co cua so thoi gian: MOI NGAY LA 1 XE (OR-Tools, nhieu xe chung 1 khach san) tren TRUC THOI
GIAN CHUNG (ngay d: d x 1440 + gio bat dau ... gio ket thuc).
  - khung gio tung dia diem = HOP cac khung cua tung ngay (bo.khung theo thu: su kien chi co vao T7-CN -> chi vao ngay
    do), tranh nang trua / bai bien 10-15h giong ban tham lam;
  - NGAN SACH la rang buoc TONG CA CHUYEN (khong chia truoc theo ngay);
  - an trua / an toi = khoang nghi (break) moi ngay; diem tron ngay (>= 300 phut) cho phep an trua TRONG khu
    (thoi gian tham quan khong chan khoang nghi);
  - so diem / ngay (mem), phat noi 2 diem it khi cung ngay (models/cung_ngay.npz), tran km / ngay (mem), phat km nho;
  - thuong moi diem tinh 1 lan cho ca chuyen (bo.phan_thuong, dau chuyen).
GIOI HAN (de so sanh cong bang, ban tham lam chay cung dieu kien): 1 vung, 1 khach san, taxi, khong ngay den / ve, khong
doi khu o, khong diem ghe tren duong.
"""
import math
import re
import time

import numpy as np
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

import lap_lich_vn as L


def lap_ca_chuyen(bo, yc, ms_moi_ngay=1500, khoi_tao=None, chien_luoc="PARALLEL_CHEAPEST_INSERTION"):
    """khoi_tao: danh sach (theo ngay) cac chi so dia diem cua 1 loi giai co san (vd ban THAM LAM) -> dung lam loi giai
    ban dau roi cai thien tren CA CHUYEN (ket qua theo ham muc tieu chung khong te hon diem xuat phat)."""
    cd = bo.chi_phi_co_dinh(yc)
    con_lai = yc.ngan_sach - cd["luu_tru"] - cd["an_uong"] - L.DU_PHONG * yc.ngan_sach
    kq = dict(co_dinh=cd, ngan_sach=yc.ngan_sach, ngay=[], kha_thi=con_lai >= 0)
    if con_lai < 0:
        kq["loi"] = "khong du ngan sach co dinh"
        return kq
    D = yc.so_ngay
    c = bo.cp.loc[yc.vung]
    lat0, lon0 = float(c["khach_san_lat"]), float(c["khach_san_lon"])
    ds = bo.dia_diem_vung(yc.vung, yc.gom_tu_dong)
    bo.truoc_chuyen = []
    th = dict(zip(ds, bo.phan_thuong(yc, ds, None if bo.hv else [], yc.gio_bat_dau / 60, yc.thu_bat_dau % 7)[0]))
    kq["th"] = th
    thu = [(yc.thu_bat_dau + d) % 7 for d in range(D)]
    gt_ = sorted((th[k] for k in ds if k not in bo.cha and k not in bo.chi_di_qua), reverse=True)
    moc = gt_[min(9, len(gt_) - 1)] if gt_ else 0.0
    ung, khung = [], {}
    for k in ds:
        r = bo.dd[k]
        if k in yc.tranh or k in bo.cha or k in bo.chi_di_qua or yc.so_thich.get(r["nhom"], 1) == 0:
            continue
        if bo.so_tour[k] == 0 and th[k] < bo.nguong_gia_tri * moc and k not in yc.bat_buoc:
            continue
        kh = {d: bo.khung(k, thu[d]) for d in range(D)}
        kh = {d: v for d, v in kh.items() if v is not None and thu[d] not in r["nghi_so"]}
        if not kh:
            continue
        ung.append(k)
        khung[k] = kh
    K = len(ung) + 1                                        # nut 0 = khach san
    lat = np.array([lat0] + [bo.dd[k]["lat"] for k in ung])
    lon = np.array([lon0] + [bo.dd[k]["lon"] for k in ung])
    km = np.vstack([L.haversine_vec(lat[i], lon[i], lat, lon) for i in range(K)]) * L.DUONG_VONG
    phut = [0.0] + [max(v[2] for v in khung[k].values()) for k in ung]
    di = np.vectorize(bo.phut_di)(km)
    tien_di = np.vectorize(lambda x: 0.0 if x <= L.DI_BO_TOI_DA_KM else bo.taxi(x, yc.so_nguoi, yc.vung))(km)
    ve = [0.0] + [bo.ve_nhom(k, yc) for k in ung]
    mgr = pywrapcp.RoutingIndexManager(K, D, [0] * D, [0] * D)
    r = pywrapcp.RoutingModel(mgr)
    NGAY = 1440

    def t_(i, j):
        return int(math.ceil(phut[i] + di[i, j]))
    ti = r.RegisterTransitCallback(lambda a, b: t_(mgr.IndexToNode(a), mgr.IndexToNode(b)))
    r.AddDimension(ti, NGAY, D * NGAY, False, "tg")
    tg = r.GetDimensionOrDie("tg")
    for d in range(D):
        tg.CumulVar(r.Start(d)).SetRange(d * NGAY + yc.gio_bat_dau, d * NGAY + yc.gio_bat_dau)
        tg.CumulVar(r.End(d)).SetRange(d * NGAY + yc.gio_bat_dau, d * NGAY + yc.gio_ket_thuc)
    # khung gio: HOP cac ngay
    tran_phat = []
    for j, k in enumerate(ung, start=1):
        cv = tg.CumulVar(mgr.NodeToIndex(j))
        cho = []
        for d, (mo, dong, p_, _, _) in khung[k].items():
            lo, hi = d * NGAY + max(mo, yc.gio_bat_dau), d * NGAY + min(dong, yc.gio_ket_thuc) - int(p_)
            if hi >= lo:
                cho.append((lo, hi, d))
        if not cho:
            r.solver().Add(r.ActiveVar(mgr.NodeToIndex(j)) == 0)
            continue
        cv.SetRange(min(x[0] for x in cho), max(x[1] for x in cho))
        cho.sort()
        for (a1, b1, _), (a2, b2, _) in zip(cho[:-1], cho[1:]):
            if a2 - b1 > 1:
                cv.RemoveInterval(b1 + 1, a2 - 1)
        # tranh nang trua / bai bien 10-15h (giong ban tham lam)
        ten = bo.dd[k]["ten"]
        tranh = None
        if yc.thang in L.THANG_NANG and ten in L.TRANH_NANG_TRUA:
            tranh = (11 * 60, 14 * 60)
        elif bo.the_cua(k) == "bien" and phut[j] < L.TRON_NGAY_PHUT and re.match(L.MOT_LOAI_MOI_NGAY["bãi biển"],
                                                                                 ten.lower()):
            tranh = L.BIEN_TRANH
        if tranh:
            for lo, hi, d in cho:
                a = d * NGAY + tranh[0] - int(phut[j]) + 1
                b2 = d * NGAY + tranh[1] - 1
                if not (a <= lo and b2 >= hi) and a <= b2:
                    cv.RemoveInterval(max(a, lo), min(b2, hi))
    # NGAN SACH TONG CA CHUYEN (nghin dong)
    def chi(i, j):
        return int(math.ceil((tien_di[i, j] + (ve[j] if j else 0.0)) / 1000.0))
    cpi = r.RegisterTransitCallback(lambda a, b: chi(mgr.IndexToNode(a), mgr.IndexToNode(b)))
    tran_k = int(con_lai // 1000)
    r.AddDimension(cpi, 0, tran_k, True, "tien")
    tien = r.GetDimensionOrDie("tien")
    r.solver().Add(r.solver().Sum([tien.CumulVar(r.End(d)) for d in range(D)]) <= tran_k)
    # so diem / ngay (mem)
    dem = r.RegisterUnaryTransitCallback(lambda a: 1 if mgr.IndexToNode(a) > 0 else 0)
    them = 0 if yc.thong_tha else L.DIEM_THEM_TOI_DA
    r.AddDimension(dem, 0, int(yc.toi_da_diem) + them, True, "dem")
    for d in range(D):
        if them:
            r.GetDimensionOrDie("dem").SetCumulVarSoftUpperBound(r.End(d), int(yc.toi_da_diem),
                                                                  int(L.PHAT_DIEM_THEM * 1_000_000))
    # tran km / ngay (mem)
    tran_km = bo.km_tran.get(yc.vung)
    if tran_km and bo.w_vuot_km > 0:
        km10 = np.rint(km * 10).astype(np.int64)
        kmi = r.RegisterTransitCallback(lambda a, b: int(km10[mgr.IndexToNode(a), mgr.IndexToNode(b)])
                                        if mgr.IndexToNode(a) > 0 and mgr.IndexToNode(b) > 0 else 0)
        r.AddDimension(kmi, 0, 10 ** 7, True, "km_ngay")
        for d in range(D):
            r.GetDimensionOrDie("km_ngay").SetCumulVarSoftUpperBound(r.End(d), int(round(tran_km * 10)),
                                                                      max(1, int(round(bo.w_vuot_km * 1e6 / 10))))
    # chi phi cung: tien + phat noi 2 diem it khi cung ngay + phat km
    pmax = max(max((th[k] for k in ung), default=1.0), 1e-12)
    S = bo.cung_ngay
    idx = np.array(ung)
    phat = (np.rint(bo.w_cung * 1e6 * (1.0 - S[np.ix_(idx, idx)])).astype(np.int64)
            if S is not None and bo.w_cung > 0 and len(ung) else None)
    phat_km = np.rint(bo.w_km * 1e6 * km).astype(np.int64)

    def gia(i, j):
        c_ = chi(i, j) + int(phat_km[i, j])
        if phat is not None and i > 0 and j > 0 and i != j:
            c_ += int(phat[i - 1, j - 1])
        return c_
    cst = r.RegisterTransitCallback(lambda a, b: gia(mgr.IndexToNode(a), mgr.IndexToNode(b)))
    r.SetArcCostEvaluatorOfAllVehicles(cst)
    for j, k in enumerate(ung, start=1):
        bu = bo.w_cung * min(1.0, th[k] / pmax / L.NGUONG_BU) if S is not None else 0.0
        r.AddDisjunction([mgr.NodeToIndex(j)], 10 ** 9 if k in yc.bat_buoc else int(round(1e6 * (th[k] / pmax + bu))) + 1)
    # toi da 1 cho dem / 1 bai bien / 1 cho / NGAY
    for mau in L.MOT_LOAI_MOI_NGAY.values():
        cung = [j for j, k in enumerate(ung, start=1) if re.search(mau, bo.dd[k]["ten"].lower())]
        if len(cung) > 1:
            for d in range(D):
                r.solver().Add(r.solver().Sum([r.solver().IsEqualCstVar(r.VehicleVar(mgr.NodeToIndex(j)), d)
                                               for j in cung]) <= 1)
    # AN TRUA / AN TOI moi ngay (diem tron ngay: an trua trong khu -> thoi gian tham quan khong chan khoang nghi)
    tron = [phut[j] >= L.TRON_NGAY_PHUT for j in range(K)]
    for d in range(D):
        nghi = []
        for ma, bu_ in L.BUA.items():
            if yc.gio_bat_dau <= bu_["muon"] - bu_["phut"] and yc.gio_ket_thuc >= bu_["som"] + bu_["phut"]:
                lo = d * NGAY + bu_["som"]
                hi = d * NGAY + bu_["muon"] - bu_["phut"]
                nghi.append(r.solver().FixedDurationIntervalVar(lo, hi, bu_["phut"], False, f"{ma}{d}"))
        if nghi:
            tg.SetBreakIntervalsOfVehicle(nghi, d, [0 if (j < K and tron[j]) else int(math.ceil(phut[j])) for j in range(K)])
    p = pywrapcp.DefaultRoutingSearchParameters()
    p.first_solution_strategy = getattr(routing_enums_pb2.FirstSolutionStrategy, chien_luoc)
    p.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    p.time_limit.FromMilliseconds(ms_moi_ngay * D * 2)
    t0 = time.time()
    sol = None
    if khoi_tao:
        vt = {k: j for j, k in enumerate(ung, start=1)}
        tuyen = [[mgr.NodeToIndex(vt[k]) for k in ngay if k in vt] for ngay in khoi_tao]
        r.CloseModelWithParameters(p)
        bd = r.ReadAssignmentFromRoutes(tuyen, True)
        kq["khoi_tao_hop_le"] = bd is not None
        if bd is not None:
            sol = r.SolveFromAssignmentWithParameters(bd, p)
    if sol is None:
        sol = r.SolveWithParameters(p)
    kq["giay"] = time.time() - t0
    if sol is None:
        kq["loi"] = "khong tim duoc loi giai"
        return kq
    tong = 0.0
    for d in range(D):
        lich, i_, truoc = [], r.Start(d), 0
        i_ = sol.Value(r.NextVar(i_))
        while not r.IsEnd(i_):
            j = mgr.IndexToNode(i_)
            den = sol.Value(tg.CumulVar(i_)) - d * NGAY
            k = ung[j - 1]
            lich.append(dict(loai_nut="dia_danh", ma=k, ten=bo.dd[k]["ten"], lat=bo.dd[k]["lat"], lon=bo.dd[k]["lon"],
                             gio=L._dong_ho(den), roi=L._dong_ho(den + int(phut[j])), tien_ve=ve[j],
                             tien_xe=float(tien_di[truoc, j]), km=float(km[truoc, j])))
            tong += tien_di[truoc, j] + ve[j]
            truoc = j
            i_ = sol.Value(r.NextVar(i_))
        tong += tien_di[truoc, 0]
        kq["ngay"].append(dict(lich=lich, thu=thu[d], so_diem=len(lich)))
    kq["bien_doi"] = tong
    kq["tong"] = cd["luu_tru"] + cd["an_uong"] + tong
    kq["thuong"] = float(sum(th[x["ma"]] for n in kq["ngay"] for x in n["lich"]))
    kq["th"] = th
    return kq

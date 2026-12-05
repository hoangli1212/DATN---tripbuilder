# -*- coding: utf-8 -*-
"""
KIEM THU DOT 7 (01/12/2026): (1) 🧭 DI TIEP DAU? (gan_toi.di_tiep, /api/di_tiep, /api/ghi/chon_di_tiep) - goi y diem ke
tiep bang mo hinh goi y diem tiep theo; (2) PHIEN BAN MO HINH trong nhat ky (hien_lich_trinh.mo_hinh) + phan tich theo
phien ban cho quan tri (phan_tich_hanh_vi.theo_mo_hinh, /api/qt/hanh_vi -> mo_hinh) tren nhat ky GIA lap biet truoc dap an.
CSDL tam, khong goi mang (ANH_THEM=0, khong Groq / Tavily / WeatherAPI). Gio co dinh (thu Tu 02/12/2026 09:30).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_dot7.py
"""
import datetime as dt
import json
import os
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_d7_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1", TY_GIA_FILE=os.path.join(tmp, "tg.json"),
                  ANH_NHAT_KY_DIR=os.path.join(tmp, "anh"), OSRM_URL="", GIOI_HAN_TAT="1")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "VALHALLA_URL", "THOI_TIET_DU_PHONG"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402  (them duong dan ung_dung -> import duoc ghi_hanh_vi)
import ghi_hanh_vi as GHV  # noqa: E402
import phan_tich_hanh_vi as ptv  # noqa: E402
import tai_khoan as tk  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()
assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB       # khong bao gio ghi vao CSDL that
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""), flush=True)


# =============================================================================== 1) phan tich theo phien ban (GIA lap)
def sk(phien, t, loai, lich=1, ten=None, hang=None, **d):
    return dict(phien=phien, t=t, tg=dt.datetime.fromisoformat(t), loai=loai, lich=lich, ten=ten, vung="ha_noi", hang=hang, d=d)


CU, MOI = "2026-11-25", "2026-12-01"
ds = []
for i in range(6):                                        # 6 lich ban cu, 5 diem / lich
    p = f"P{i}"
    ds += [sk(p, f"2026-11-2{i}T09:00:00", "hien_lich_trinh", ten=f"Điểm {j}", mo_hinh=CU) for j in range(5)]
ds += [sk("P0", "2026-11-20T09:05:00", "bo", ten="Điểm 4"),
       sk("P0", "2026-11-20T09:05:01", "hien_lich_trinh", ten="Điểm mới", mo_hinh=CU),   # hien lai sau khi bo: khong dem
       sk("P1", "2026-11-21T09:05:00", "doi", ten="Điểm 2"), sk("P2", "2026-11-22T09:05:00", "bo", ten="Điểm 1")]
ds += [sk(p, f"2026-11-2{i}T09:10:00", "chot", ten="Điểm 0") for i, p in enumerate(["P0", "P1", "P2"])]
ds += [sk("P0", "2026-11-20T09:11:00", "danh_gia", sao=4), sk("P1", "2026-11-21T09:11:00", "danh_gia", sao=5)]
for i in range(6):                                        # 6 lich ban moi
    q = f"Q{i}"
    ds += [sk(q, f"2026-11-2{i}T15:00:00", "hien_lich_trinh", ten=f"Điểm {j}", mo_hinh=MOI) for j in range(5)]
for q, n in (("Q0", 3), ("Q1", 2), ("Q2", 2), ("Q3", 2)):     # 9 lan bo / doi
    ds += [sk(q, f"2026-11-2{q[1]}T15:0{j + 1}:00", "bo" if j % 2 == 0 else "doi", ten=f"Điểm {j}") for j in range(n)]
ds += [sk("Q4", "2026-11-24T15:10:00", "chot", ten="Điểm 0")]
chon = {0: [1, 3], 1: [2], 3: [1], 4: [3]}                # goi y g0..g5 (mo hinh): lan chon (chi tinh lan DAU)
for i in range(6):
    ds.append(sk(f"Q{i}", f"2026-11-2{i}T16:00:00", "hien_di_tiep", lich=1, so=5, nguon_xep="mo_hinh", mo_hinh=MOI,
                 ma_goi_y=f"g{i}"))
    for j, h in enumerate(chon.get(i, [])):
        ds.append(sk(f"Q{i}", f"2026-11-2{i}T16:0{j + 1}:00", "chon_di_tiep", hang=h, so=5, nguon_xep="mo_hinh",
                     mo_hinh=MOI, ma_goi_y=f"g{i}", kieu="chi_duong"))
ds.append(sk("Q5", "2026-11-25T17:00:00", "hien_di_tiep", so=5, nguon_xep="pho_bien", mo_hinh=MOI, ma_goi_y="g9"))
ds.append(sk("Q5", "2026-11-25T17:01:00", "chon_di_tiep", hang=1, so=5, nguon_xep="pho_bien", mo_hinh=MOI, ma_goi_y="g9"))
ds += [sk("L0", "2026-11-10T09:00:00", "hien_lich_trinh", ten=f"Điểm {j}") for j in range(4)]       # truoc khi ghi phien ban
ds.sort(key=lambda x: x["t"])

r = ptv.theo_mo_hinh(ds)
kt("theo phien ban: thu tu moi nhat truoc, 'chua ghi' cuoi", [x["phien_ban"] for x in r] == [MOI, CU, ptv.CHUA_GHI],
   [x["phien_ban"] for x in r])
m, c_, l_ = r
kt("ban moi: 6 lich, 30 diem, 9 bo / doi (30 %), 4/6 lich co bo / doi, chot 1/6",
   (m["lich"], m["diem"], m["bo_doi"], m["ty_le_bo_doi"], m["ty_le_lich_bo_doi"], m["ty_le_chot"])
   == (6, 30, 9, 0.3, 0.6667, 0.1667), m)
kt("ban moi - Di tiep dau: 6 goi y mo hinh (bo goi y xep pho bien), 4 co chon, MRR = (1 + 1/2 + 0 + 1 + 1/3 + 0) / 6, "
   "chon so 1 = 2/4", (m["goi_y"], m["goi_y_co_chon"], m["ty_le_chon_goi_y"], m["mrr_goi_y"], m["ty_le_chon_so_1"])
   == (6, 4, 0.6667, 0.472, 0.5), m)
kt("ban cu: 30 diem (lan hien lai sau khi bo KHONG dem), 3 bo / doi (10 %), chot 3/6, sao TB 4,5 (2 danh gia)",
   (c_["lich"], c_["diem"], c_["bo_doi"], c_["ty_le_bo_doi"], c_["ty_le_chot"], c_["sao_tb"], c_["so_danh_gia"])
   == (6, 30, 3, 0.1, 0.5, 4.5, 2), c_)
kt("ban cu: khong co goi y -> MRR None; du du lieu (6 lich)", c_["goi_y"] == 0 and c_["mrr_goi_y"] is None and c_["du_du_lieu"])
kt("'chua ghi': 1 lich 4 diem, CHUA du du lieu", (l_["lich"], l_["diem"], l_["du_du_lieu"]) == (1, 4, False), l_)

# --- qua CSDL: phien KHONG dong y bi loai, nhan dinh + CSV
db_gia = os.path.join(tmp, "hv_gia.db")
db_api = GHV.DB
GHV.DB = db_gia
with GHV._ket_noi() as c:
    for p in sorted({x["phien"] for x in ds}) + ["X"]:
        c.execute("INSERT INTO phien VALUES (?, ?, ?)", (p, "2026-11-01T08:00:00", 0 if p == "X" else 1))
    rows = ds + [sk("X", "2026-11-26T10:00:00", "hien_lich_trinh", ten=f"Điểm {j}", mo_hinh=MOI) for j in range(5)] \
        + [sk("X", "2026-11-26T10:01:00", "bo", ten=f"Điểm {j}") for j in range(5)]
    for x in rows:
        c.execute("INSERT INTO su_kien (ma_phien, t, loai, ma_lich, ten, vung, hang, du_lieu) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                  (x["phien"], x["t"], x["loai"], x["lich"], x["ten"], x["vung"], x["hang"],
                   json.dumps(x["d"], ensure_ascii=False) if x["d"] else None))
with GHV._ket_noi() as c:
    R = ptv.phan_tich(c, ngay=0, bay_gio=dt.datetime(2026, 11, 30, 12), mo_hinh={"phien_ban": MOI, "dang_chay": MOI})
GHV.DB = db_api
pb = {x["phien_ban"]: x for x in R["mo_hinh"]["theo_phien_ban"]}
kt("phien KHONG dong y ghi bi loai khoi so lieu theo phien ban", pb[MOI]["lich"] == 6 and pb[MOI]["bo_doi"] == 9, pb[MOI])
kt("thong tin mo hinh di kem ket qua", R["mo_hinh"]["thong_tin"] == {"phien_ban": MOI, "dang_chay": MOI})
nd = [x for x in R["nhan_dinh"] if "Mô hình gợi ý" in x["chu"]]
kt("nhan dinh: so ty le bo / doi 2 ban (30 % vs 10 %), muc 'can chu y', ghi ro truoc / sau",
   len(nd) == 1 and nd[0]["muc"] == "canh" and "01/12/2026" in nd[0]["chu"] and "30 %" in nd[0]["chu"]
   and "10 %" in nd[0]["chu"] and "chưa phải thử nghiệm ngẫu nhiên" in nd[0]["chu"], nd)
bp = [x for x in ptv.bang_phang(R) if x["phan"] == "Mô hình gợi ý"]
kt("CSV co phan 'Mô hình gợi ý' (3 phien ban x 8 chi so)", len(bp) == 24 and any(x["chi_so"] == "Bản 01/12/2026 – MRR gợi ý"
                                                                                and x["gia_tri"] == 0.472 for x in bp), bp[:3])
r1 = ptv.theo_mo_hinh([x for x in ds if x["d"].get("mo_hinh") != MOI])
kt("chi 1 phien ban du du lieu -> khong nhan dinh so sanh", not [x for x in ptv.nhan_dinh(dict(
    R, mo_hinh=dict(thong_tin={}, theo_phien_ban=r1))) if "Mô hình gợi ý" in x["chu"]])

# =============================================================================== 2) DI TIEP DAU + API (CSDL tam)
import gan_toi as GT  # noqa: E402

GIO_VN = GT.GIO_VN
LUC = dt.datetime(2026, 12, 2, 9, 30, tzinfo=GIO_VN)            # thu Tu
tk.tao_quan_tri("qt7@vidu.test", "QT", "MatKhau#2026x")
with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    hv = b.hv
    GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))          # tripbuilder
    cfg = json.load(open(os.path.join(GOC, "models", "lgbm_hanh_vi_toan_quoc_cau_hinh.json"), encoding="utf-8"))
    kt("bo lap lich dung mo hinh app co phien ban = ngay trong cau hinh", getattr(hv, "phien_ban", None) == cfg["ngay"],
       getattr(hv, "phien_ban", None))
    loai_bo = getattr(b, "loai_bo", {}) or {}
    k_vm = next((k for k, r_ in enumerate(b.dd) if r_["vung"] == "ha_noi" and "Văn Miếu" in r_["ten"]
                 and k not in loai_bo), None)
    kt("tim thay Van Mieu (Ha Noi) trong danh muc", k_vm is not None)
    la0, lo0 = float(b.dd[k_vm]["lat"]), float(b.dd[k_vm]["lon"])

    # ---- 2a) dang dung tai Van Mieu (cach ~5 m), chua danh dau gi. Bat loi goi mo hinh ben trong di_tiep (dac trung
    # "hang khoang cach" phu thuoc ca tap ung vien -> phai so voi DUNG lan goi do)
    bat = {}
    diem_goc = hv.diem

    def diem_bat(ung, tien, gio, mua=None, truoc=()):
        out = diem_goc(ung, tien, gio, mua, truoc)
        bat.update(ung=list(ung), tien=list(tien), gio=gio, mua=mua, out=out)
        return out
    hv.diem = diem_bat
    try:
        r1 = GT.di_tiep(dv, la0 + 0.00005, lo0, [], "di_bo", luc=LUC)
    finally:
        del hv.diem                                        # tro lai phuong thuc cua lop
    kt("dung canh Van Mieu -> nhan ra 'dang o' Van Mieu", (r1["dang_o"] or {}).get("ma") == k_vm, r1["dang_o"])
    kt("co lich su (diem dang dung) -> xep bang mo hinh, ban app", r1["nguon_xep"] == "mo_hinh" and r1["mo_hinh"] == cfg["ngay"],
       (r1["nguon_xep"], r1["mo_hinh"]))
    kt("mo hinh duoc goi voi lich su = [Van Mieu], gio 9,5, mua 3 (thang 12)",
       bat.get("tien") == [k_vm] and bat.get("gio") == 9.5 and bat.get("mua") == 3, {k: bat.get(k) for k in ("tien", "gio", "mua")})
    kt("1-5 goi y, deu <= 2,5 km, khong goi y lai Van Mieu", 1 <= len(r1["ds"]) <= 5
       and all(x["km"] <= 2.5 for x in r1["ds"]) and k_vm not in [x["ma"] for x in r1["ds"]], [(x["ten"], x["km"]) for x in r1["ds"]])
    kt("moi goi y: gio den >= 09:30, cho mo cua <= 30 phut, hang 1..n", all(x["gio_den"] >= "09:30" and x["cho_phut"] <= 30
                                                                         for x in r1["ds"])
       and [x["hang"] for x in r1["ds"]] == list(range(1, len(r1["ds"]) + 1)))
    s_ = bat.get("out") or {}
    diem_ds = [s_.get(x["ma"], -1e9) for x in r1["ds"]]
    kt("thu tu goi y = thu tu diem mo hinh (giam dan), goi y so 1 = diem cao nhat trong moi ung vien",
       all(a >= b_ for a, b_ in zip(diem_ds, diem_ds[1:])) and s_ and r1["ds"][0]["ma"] == max(s_, key=s_.get), diem_ds)
    kt("ly do tu du lieu hoc: co goi y 'N hanh trinh ... Van Mieu'", any("hành trình" in x["ly_do"] and "Văn Miếu" in x["ly_do"]
                                                                         for x in r1["ds"]), [x["ly_do"] for x in r1["ds"]])
    kt("ket qua KHONG chua toa do nguoi dung (chi toa do dia diem)", not {"lat", "lon"} & set(r1)
       and f"{la0 + 0.00005:.6f}" not in json.dumps(r1), list(r1))

    # ---- 2b) cho khong o diem nao (> 300 m), chua danh dau gi -> pho bien + gan
    import numpy as np  # noqa: E402
    la_, lo_ = GT._mang_dd(b)
    xa = None
    for dy in np.linspace(-0.02, 0.02, 21):
        for dx in np.linspace(-0.02, 0.02, 21):
            km = np.nan_to_num(GT.km_mang(la0 + dy, lo0 + dx, la_, lo_), nan=1e9)
            if km.min() > 0.35 and (km <= 2.0).sum() >= 5:
                xa = (la0 + dy, lo0 + dx)
                break
        if xa:
            break
    kt("tim duoc cho dung cach moi diem > 350 m", xa is not None)
    r2 = GT.di_tiep(dv, xa[0], xa[1], [], "di_bo", luc=LUC)
    kt("khong o diem nao + chua danh dau -> xep pho bien + gan, noi ro ly do", r2["dang_o"] is None
       and r2["nguon_xep"] == "pho_bien" and "Chưa biết bạn vừa đi đâu" in r2["ghi_chu"] and r2["ds"], r2["nguon_xep"])
    # ---- 2c) cung cho do + da danh dau Van Mieu -> mo hinh, khong goi y lai
    r3 = GT.di_tiep(dv, xa[0], xa[1], [k_vm], "di_bo", luc=LUC)
    kt("da danh dau 'da den' Van Mieu -> xep bang mo hinh, Van Mieu khong nam trong goi y", r3["nguon_xep"] == "mo_hinh"
       and r3["da_di"] == [dict(ma=k_vm, ten=b.dd[k_vm]["ten"])] and k_vm not in [x["ma"] for x in r3["ds"]])
    # ---- 2d) da_di ban: so am / qua lon / chu / trung -> bo; > 30 -> cat
    r4 = GT.di_tiep(dv, xa[0], xa[1], [-1, 10 ** 9, "x", k_vm, k_vm, None], "di_bo", luc=LUC)
    kt("da_di khong hop le / trung bi bo qua", [x["ma"] for x in r4["da_di"]] == [k_vm], r4["da_di"])
    r5 = GT.di_tiep(dv, xa[0], xa[1], list(range(40)), "di_bo", luc=LUC)
    kt("da_di toi da 30 diem", len(r5["da_di"]) == 30)
    # ---- 2e) 23:00 -> khong con noi nao kip; xe -> ban kinh rong hon
    r6 = GT.di_tiep(dv, la0, lo0, [k_vm], "di_bo", luc=LUC.replace(hour=23, minute=0))
    kt("23:00 -> khong goi y noi nao (qua gio ket thuc 22:30)", r6["ds"] == [], len(r6["ds"]))
    r7 = GT.di_tiep(dv, la0, lo0, [k_vm], "xe", luc=LUC)
    kt("di xe: so ung vien >= di bo, moi goi y <= 10 km", r7["so_ung_vien"] >= r1["so_ung_vien"]
       and all(x["km"] <= 10 for x in r7["ds"]), (r7["so_ung_vien"], r1["so_ung_vien"]))
    # ---- 2f) khong co mo hinh -> du phong pho bien du co lich su
    b.hv = None
    try:
        r8 = GT.di_tiep(dv, la0 + 0.00005, lo0, [], "di_bo", luc=LUC)
    finally:
        b.hv = hv
    kt("khong co mo hinh -> xep pho bien (van chay)", r8["nguon_xep"] == "pho_bien" and r8["ds"], r8["nguon_xep"])
    try:
        GT.di_tiep(dv, float("nan"), 0)
        loi_td = False
    except ValueError:
        loi_td = True
    kt("toa do sai (NaN) -> ValueError", loi_td)

    # ---- 2g) API: gio co dinh (va di_tiep), dong y / khong dong y
    goc = GT.di_tiep
    GT.di_tiep = lambda *a, **k_: goc(*a, **{**k_, "luc": LUC})
    try:
        H0, H1 = {"x-phien": "ktDot7KhongDongY"}, {"x-phien": "ktDot7DongY00001"}
        q = c.post("/api/di_tiep", headers=H0, json=dict(lat=la0 + 0.00005, lon=lo0, da_di=[], che_do="di_bo"))
        kt("/api/di_tiep: 200, co ma_goi_y + goi y", q.status_code == 200 and q.json().get("ma_goi_y") and q.json()["ds"],
           q.text[:200])
        with GHV._ket_noi() as c_:
            n0 = c_.execute("SELECT COUNT(*) FROM su_kien WHERE ma_phien = ?", (H0["x-phien"],)).fetchone()[0]
        kt("phien CHUA dong y -> khong ghi nhat ky", n0 == 0, n0)
        kt("dong y ghi (CSDL tam)", c.post("/api/dong_y", json={"dong_y": True}, headers=H1).json() == {"dong_y": True})
        q = c.post("/api/di_tiep", headers=H1, json=dict(lat=la0 + 0.00005, lon=lo0, da_di=[], che_do="di_bo")).json()
        with GHV._ket_noi() as c_:
            ev = c_.execute("SELECT ten, vung, du_lieu FROM su_kien WHERE ma_phien = ? AND loai = 'hien_di_tiep'",
                            (H1["x-phien"],)).fetchall()
        d_ = json.loads(ev[0][2]) if ev else {}
        kt("hien_di_tiep: KHONG ten diem / vung / toa do; co so goi y, cach xep, phien ban, ma goi y",
           len(ev) == 1 and ev[0][0] is None and ev[0][1] is None and not {"lat", "lon", "ten", "ds"} & set(d_)
           and d_.get("mo_hinh") == cfg["ngay"] and d_.get("nguon_xep") == "mo_hinh" and d_.get("ma_goi_y") == q["ma_goi_y"]
           and d_.get("so") == len(q["ds"]) and d_.get("co_dang_o") is True, (ev, d_))
        kt("chon: sai ma_goi_y -> ok False", c.post("/api/ghi/chon_di_tiep", headers=H1, json=dict(
            ma_goi_y="sai", ma=q["ds"][0]["ma"])).json() == {"ok": False})
        kt("chon: diem khong co trong goi y -> ok False", c.post("/api/ghi/chon_di_tiep", headers=H1, json=dict(
            ma_goi_y=q["ma_goi_y"], ma=k_vm)).json() == {"ok": False})
        h2 = q["ds"][1]["ma"] if len(q["ds"]) > 1 else q["ds"][0]["ma"]
        rr = c.post("/api/ghi/chon_di_tiep", headers=H1, json=dict(ma_goi_y=q["ma_goi_y"], ma=h2, kieu="da_den")).json()
        kt("chon goi y so 2 (da den) -> ok, hang 2", rr == {"ok": True, "hang": 2 if len(q["ds"]) > 1 else 1}, rr)
        with GHV._ket_noi() as c_:
            ev = c_.execute("SELECT ten, hang, du_lieu FROM su_kien WHERE ma_phien = ? AND loai = 'chon_di_tiep'",
                            (H1["x-phien"],)).fetchall()
        kt("chon_di_tiep: ghi hang + kieu, KHONG ten diem", len(ev) == 1 and ev[0][0] is None and ev[0][1] == rr["hang"]
           and json.loads(ev[0][2]).get("kieu") == "da_den", ev)
        kt("kieu chon la -> 422", c.post("/api/ghi/chon_di_tiep", headers=H1, json=dict(
            ma_goi_y=q["ma_goi_y"], ma=h2, kieu="xoa")).status_code == 422)
        kt("toa do ngoai khoang -> 422", c.post("/api/di_tiep", json=dict(lat=95, lon=0)).status_code == 422)
        kt("da_di > 30 phan tu -> 422", c.post("/api/di_tiep", json=dict(lat=la0, lon=lo0, da_di=list(range(31))))
           .status_code == 422)
        kt("che_do la -> 422", c.post("/api/di_tiep", json=dict(lat=la0, lon=lo0, che_do="bay")).status_code == 422)
    finally:
        GT.di_tiep = goc

    # ---- 2h) lich trinh ghi phien ban mo hinh
    ngay_bd = (dt.date.today() + dt.timedelta(days=30)).isoformat()
    l_ = c.post("/api/lap_lich", headers=H1, json=dict(tuyen=["ha_noi"], so_ngay=2, so_nguoi=2, ngan_sach=6e6,
                                                         ngay_bd=ngay_bd)).json()
    kt("lap lich Ha Noi 2 ngay", not l_.get("loi"), l_.get("loi"))
    with GHV._ket_noi() as c_:
        pbs = {json.loads(x[0] or "{}").get("mo_hinh") for x in c_.execute(
            "SELECT du_lieu FROM su_kien WHERE ma_phien = ? AND loai = 'hien_lich_trinh'", (H1["x-phien"],))}
    kt("hien_lich_trinh ghi phien ban mo hinh dang dung", pbs == {cfg["ngay"]}, pbs)

    # ---- 2i) quan tri: thong tin mo hinh + bang theo phien ban
    kt("dang nhap quan tri", c.post("/api/tk/dang_nhap", json=dict(email="qt7@vidu.test", mat_khau="MatKhau#2026x"))
       .status_code == 200)
    d = c.get("/api/qt/hanh_vi?ngay=7").json()
    tt = d["mo_hinh"]["thong_tin"]
    kt("/api/qt/hanh_vi: thong tin mo hinh (phien ban tep = ban may chu dang chay, so cay, ban truoc, mo hinh lai)",
       tt.get("phien_ban") == cfg["ngay"] == tt.get("dang_chay") and tt.get("so_cay") == cfg["tham_so"]["n_estimators"]
       and (tt.get("truoc_do") or {}).get("ngay") and tt.get("lai", {}).get("phien_ban"), tt)
    pb = {x["phien_ban"]: x for x in d["mo_hinh"]["theo_phien_ban"]}.get(cfg["ngay"], {})
    kt("/api/qt/hanh_vi: dong cua ban dang dung co 1 lich + 1 goi y co chon", pb.get("lich") == 1 and pb.get("goi_y") == 1
       and pb.get("goi_y_co_chon") == 1, pb)
    q = c.get("/api/qt/xuat/hanh_vi?ngay=7")
    kt("CSV quan tri co phan 'Mô hình gợi ý'", q.status_code == 200 and "Mô hình gợi ý" in q.text)

print(f"\n{dem[1]}/{dem[0]} phep thu dat")
sys.exit(0 if dem[0] == dem[1] else 1)

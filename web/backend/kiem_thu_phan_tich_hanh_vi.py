# -*- coding: utf-8 -*-
"""
KIEM THU 27/11/2026: (1) PHAN TICH HANH VI KHACH HANG cho quan tri (phan_tich_hanh_vi.py, /api/qt/hanh_vi) tren nhat ky
GIA lap (biet truoc dap an); (2) MUC CHI TIEU CHON NHANH (/api/uoc_tinh -> muc) va (3) SUA NHANH KHI NGAN SACH KHONG DU
(lich.goi_y_sua -> lap lai qua /api/lap_lich va /api/mot_cau) + ghi nhat ky (tao_lich.muc, sua_nhanh, lich_loi,
hoi_tro_ly). CSDL tam, khong goi mang (ANH_THEM=0, khong Groq / Tavily).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_phan_tich_hanh_vi.py
"""
import datetime as dt
import json
import os
import sqlite3
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_ptv_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), GIOI_HAN_TAT="1")
for _k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY"):  # khong goi mo hinh that
    os.environ.pop(_k, None)
os.environ.pop("TAVILY_API_KEY", None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import phan_tich_hanh_vi as ptv  # noqa: E402
import tai_khoan as tk  # noqa: E402
import thoi_tiet  # noqa: E402
import ghi_hanh_vi as GHV  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")      # khong doc luu dem thoi tiet that
thoi_tiet._ht.clear()
assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB    # khong bao gio ghi vao CSDL that
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""), flush=True)


# =============================================================================== 1) phan tich tren nhat ky GIA lap
BAY_GIO = dt.datetime(2026, 11, 27, 21, 0, 0)


def them_su_kien(c, phien, t, loai, ma_lich=0, ten=None, vung=None, hang=None, ngay=None, thu_tu=None, **d):
    c.execute("INSERT INTO su_kien (ma_phien, t, loai, ma_lich, ten, vung, hang, ngay, thu_tu, du_lieu) VALUES "
              "(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (phien, t, loai, ma_lich, ten, vung, hang, ngay, thu_tu,
                                                  json.dumps(d, ensure_ascii=False) if d else None))


db_gia = os.path.join(tmp, "hv_gia.db")
os.environ["HANH_VI_DB"], GHV.DB, GHV.THU_MUC = db_gia, db_gia, tmp
with GHV._ket_noi() as c:
    for p, dy in (("A", 1), ("B", 1), ("C", 0), ("D", 1)):
        c.execute("INSERT INTO phien VALUES (?, ?, ?)", (p, "2026-10-01T08:00:00", dy))
    # phien A (2 ngay khac nhau -> quay lai): tim -> chon ket qua vi tri 2 -> lap lich Kham pha muc "vua" -> doi -> chot -> 4 sao
    them_su_kien(c, "A", "2026-11-20T09:05:00", "tim_kham_pha", vung="phu_quoc", cau="Biển yên tĩnh", thang=11,
                 ds_vung=["vung_tau", "phu_quoc"])
    them_su_kien(c, "A", "2026-11-20T09:06:00", "chon_vung_tim", vung="phu_quoc", hang=2, cau="Biển yên tĩnh", nguon="tim")
    them_su_kien(c, "A", "2026-11-20T09:10:00", "tao_lich", 1, nguon="kham_pha", tuyen=["phu_quoc"], so_ngay=3,
                 so_nguoi=2, so_thich=["Biển đảo"], ngan_sach=7e6, muc="vua")
    for j, ten in enumerate(["Dinh Cậu", "Bãi Sao", "Hòn Thơm"]):
        them_su_kien(c, "A", "2026-11-20T09:10:01", "hien_lich_trinh", 1, ten=ten, vung="phu_quoc", ngay=0, thu_tu=j)
    them_su_kien(c, "A", "2026-11-20T09:12:00", "doi", 1, ten="Bãi Sao", vung="phu_quoc", ngay=0)
    for j, ten in enumerate(["Dinh Cậu", "Bãi Kem", "Hòn Thơm"]):
        them_su_kien(c, "A", "2026-11-22T20:30:00", "chot", 1, ten=ten, vung="phu_quoc", ngay=0, thu_tu=j)
    them_su_kien(c, "A", "2026-11-22T20:31:00", "danh_gia", 1, sao=4)
    # phien B: tim cung cau (viet khac hoa / dau cham) khong chon; ke mot cau -> khong du ngan sach -> sua nhanh ->
    # co lich Da Nang; sua cach hieu so ngay; hoi tro ly 1 cau dung cong cu thoi tiet
    them_su_kien(c, "B", "2026-11-25T14:00:00", "tim_kham_pha", vung="vung_tau", cau="biển yên tĩnh.", thang=11,
                 ds_vung=["vung_tau"])
    them_su_kien(c, "B", "2026-11-25T14:02:00", "nhap_cau", 1, cau="Đà Nẵng 3 ngày 2 người 1 triệu", so_ngay=3,
                 so_nguoi=2, ngan_sach=1e6)
    them_su_kien(c, "B", "2026-11-25T14:02:01", "lich_loi", 1, ly_do="ngan_sach", ngan_sach=1e6, so_goi_y_sua=2)
    them_su_kien(c, "B", "2026-11-25T14:03:00", "sua_nhanh", 1, kieu="ngan_sach", nguon="mot_cau")
    them_su_kien(c, "B", "2026-11-25T14:03:00", "nhap_cau", 2, cau="Đà Nẵng 3 ngày 2 người 1 triệu", so_ngay=3,
                 so_nguoi=2, ngan_sach=6e6)
    for j, ten in enumerate(["Ngũ Hành Sơn", "Bán đảo Sơn Trà"]):
        them_su_kien(c, "B", "2026-11-25T14:03:01", "hien_lich_trinh", 2, ten=ten, vung="da_nang_hoi_an", ngay=0, thu_tu=j)
    them_su_kien(c, "B", "2026-11-25T14:05:00", "sua_hieu_cau", 2, cau="x", may_hieu={"so_ngay": 2, "tuyen": ["hue"]},
                 nguoi_sua={"so_ngay": 3, "tuyen": ["hue"]})
    them_su_kien(c, "B", "2026-11-25T14:06:00", "hoi_tro_ly", 2, cong_cu=["thoi_tiet"], loi=False)
    # phien C: RUT LAI dong y -> bi bo khoi moi so lieu
    them_su_kien(c, "C", "2026-11-26T10:00:00", "tim_kham_pha", cau="Biển yên tĩnh", ds_vung=["phu_quoc"])
    them_su_kien(c, "C", "2026-11-26T10:01:00", "chon_vung_tim", vung="phu_quoc", hang=1, cau="Biển yên tĩnh", nguon="tim")
    # phien D: 60 ngay truoc -> ngoai khoang 30 ngay, trong "toan bo"
    them_su_kien(c, "D", "2026-09-28T08:00:00", "tim_kham_pha", cau="núi săn mây", ds_vung=["sa_pa"])

with GHV._ket_noi() as c:
    r = ptv.phan_tich(c, ngay=30, ten_vung={"phu_quoc": "Phú Quốc", "da_nang_hoi_an": "Đà Nẵng – Hội An"}, bay_gio=BAY_GIO)
    r0 = ptv.phan_tich(c, ngay=0, bay_gio=BAY_GIO)
    r7 = ptv.phan_tich(c, ngay=7, bay_gio=BAY_GIO)
k = r["kpi"]
kt("30 ngay: 2 phien (bo phien rut dong y C va phien cu D)", k["phien"] == 2, k)
kt("toan bo: 3 phien (co D), van khong co C", r0["kpi"]["phien"] == 3, r0["kpi"]["phien"])
kt("7 ngay (21-27/11): A co su kien 22/11 -> 2 phien; truc ngay co 7 ngay", r7["kpi"]["phien"] == 2
   and len(r7["theo_ngay"]) == 7 and r7["theo_ngay"][0]["ngay"] == "2026-11-21", [r7["kpi"]["phien"], r7["theo_ngay"][0]])
kt("lich thanh cong = 2, phien co lich = 2, lich / phien = 1", k["lich"] == 2 and k["phien_co_lich"] == 2
   and k["lich_moi_phien"] == 1.0, k)
kt("ty le chot 1/2, sao TB 4, quay lai 1/2", k["ty_le_chot"] == 0.5 and k["sao_tb"] == 4.0 and k["phien_quay_lai"] == 1, k)
kt("yeu cau lap lich 3 (1 tao_lich + 2 nhap_cau), khong lap duoc 1", k["yeu_cau"] == 3 and k["lich_loi"] == 1
   and abs(k["ty_le_lich_loi"] - 1 / 3) < 1e-3, k)
kt("ty le chinh lich: A (doi) + B (sua nhanh) / 2", k["ty_le_tuong_tac"] == 1.0, k["ty_le_tuong_tac"])
kt("pheu: 2 -> 2 -> 2 -> 2 -> 1", [b["so"] for b in r["pheu"]] == [2, 2, 2, 2, 1], [b["so"] for b in r["pheu"]])
kt("pheu: buoc cuoi 50 % so voi buoc truoc", r["pheu"][-1]["ty_le_buoc"] == 0.5)
td = {x["ngay"]: x for x in r["theo_ngay"]}
kt("theo ngay: 20/11 co 1 phien + 1 lich, 25/11 co 1 lich", td["2026-11-20"]["phien"] == 1 and td["2026-11-20"]["lich"] == 1
   and td["2026-11-25"]["lich"] == 1 and len(r["theo_ngay"]) == 30, [td.get("2026-11-20"), td.get("2026-11-25")])
g = r["gio_thu"]
kt("gio x thu: chot dem 1 lan / lich (CN 22/11 20h: chot + danh gia = 2)", g[6][20] == 2, g[6][20])
kt("gio x thu: bo su kien hang loat (hien_lich_trinh) - T6 20/11 9h: tim + chon + tao + doi = 4", g[4][9] == 4, g[4][9])
kt("cao diem: T4 25/11 14h, 7 thao tac (khong tinh hien_lich_trinh)", r["cao_diem"][0] == dict(thu=2, gio=14, so=7),
   r["cao_diem"][:2])
v = {x["ma"]: x for x in r["vung"]}
kt("vung: Phu Quoc 1 lich, chot 1, chon tu tim 1; Da Nang 1 lich chua chot",
   v["phu_quoc"]["lich"] == 1 and v["phu_quoc"]["chot"] == 1 and v["phu_quoc"]["chon_tim"] == 1
   and v["da_nang_hoi_an"]["ty_le_chot"] == 0.0 and v["phu_quoc"]["ten"] == "Phú Quốc", r["vung"])
hs = r["ho_so"]
kt("ho so: 3 yeu cau 3 ngay, 2 nguoi", {x["nhan"]: x["so"] for x in hs["so_ngay"]}["3 ngày"] == 3
   and {x["nhan"]: x["so"] for x in hs["so_nguoi"]}["2 người"] == 3)
kt("ho so: ngan sach / nguoi / ngay (7tr/6 -> 1-2tr; 1tr/6 -> <500k; 6tr/6 -> 500k-1tr... = 1tr)",
   {x["nhan"]: x["so"] for x in hs["ngan_sach_nguoi_ngay"]} == {"< 500 nghìn": 1, "500 nghìn – 1 triệu": 0,
                                                                "1 – 2 triệu": 2, "≥ 2 triệu": 0, "Chưa nêu": 0},
   hs["ngan_sach_nguoi_ngay"])
kt("ho so: cach lap lich + muc chi tieu 'Vừa phải'", {x["nhan"]: x["so"] for x in hs["nguon"]} ==
   {"Trang Khám phá": 1, "Một câu / trợ lý AI": 2} and hs["muc_chi_tieu"] == [dict(nhan="Vừa phải", so=1)], hs)
tk_ = r["tim_kiem"]
kt("tim kiem: 2 luot, 1 co chon, MRR = (1/2 + 0) / 2", tk_["so_tim"] == 2 and tk_["so_co_chon"] == 1
   and tk_["mrr"] == 0.25, tk_)
kt("tim kiem: cau chuan hoa (hoa / dau cham) -> 1 cau, 2 phien -> hien", tk_["cau_pho_bien"] ==
   [dict(cau="biển yên tĩnh", so_phien=2)], tk_["cau_pho_bien"])
kt("tim kiem: cau khong chon chi 1 phien (< nguong 2) -> KHONG hien (rieng tu)", tk_["cau_khong_chon"] == [])
kt("tim kiem: vi tri duoc chon = vi tri 2", {x["nhan"]: x["so"] for x in tk_["vi_tri"]}["Vị trí 2"] == 1)
hc = r["hieu_cau"]
kt("hieu cau: 2 cau, 1 lan sua, chi truong DOI moi tinh (so ngay, khong tinh tuyen giu nguyen)",
   hc["so_cau"] == 2 and hc["so_sua"] == 1 and hc["truong"] == [dict(nhan="Số ngày", so=1)], hc)
kt("tro ly: 1 cau hoi, cong cu thoi_tiet", r["tro_ly"]["so_hoi"] == 1 and r["tro_ly"]["cong_cu"] ==
   [dict(nhan="thoi_tiet", so=1)], r["tro_ly"])
kt("sua nhanh: 1 lan tang ngan sach", r["sua_nhanh"]["theo_loai"] == [dict(nhan="Tăng ngân sách", so=1)])
with sqlite3.connect(":memory:") as c0:                  # CSDL rong (chua co bang) -> tao bang, khong loi
    c0.executescript("CREATE TABLE phien (ma_phien TEXT, t_bat_dau TEXT, dong_y INTEGER); CREATE TABLE su_kien "
                     "(id INTEGER PRIMARY KEY, ma_phien TEXT, t TEXT, loai TEXT, ma_lich INTEGER, ten TEXT, vung TEXT, "
                     "hang INTEGER, ngay INTEGER, thu_tu INTEGER, du_lieu TEXT);")
    r_ = ptv.phan_tich(c0, ngay=30, bay_gio=BAY_GIO)
kt("CSDL rong: so 0, ty le None, khong loi", r_["kpi"]["phien"] == 0 and r_["kpi"]["ty_le_chot"] is None
   and len(r_["theo_ngay"]) == 30)

# ---- 01/12/2026: loc vung, ky truoc, nhan dinh tu dong, bang CSV
with GHV._ket_noi() as c:
    rv = ptv.phan_tich(c, ngay=30, ten_vung={"phu_quoc": "Phú Quốc"}, bay_gio=BAY_GIO, vung="phu_quoc")
    rd = ptv.phan_tich(c, ngay=30, bay_gio=BAY_GIO, vung="da_nang_hoi_an")
    rx = ptv.phan_tich(c, ngay=30, bay_gio=BAY_GIO, vung="sa_pa")
kt("loc vung Phu Quoc: chi phien A (chon + lap lich PQ), ten vung trong khoang", rv["kpi"]["phien"] == 1
   and rv["kpi"]["lich"] == 1 and rv["khoang"]["ten_vung"] == "Phú Quốc", rv["kpi"])
kt("loc vung Da Nang: chi phien B (KHONG tinh vung chi xuat hien trong danh sach ket qua tim)", rd["kpi"]["phien"] == 1
   and rd["tim_kiem"]["so_tim"] == 1, rd["kpi"])
kt("loc vung Sa Pa: chi co trong ket qua tim cua phien D cu -> 0 phien", rx["kpi"]["phien"] == 0)
kt("ky truoc 7 ngay (14-20/11): phien A ngay 20/11", r7["kpi_truoc"]["phien"] == 1 and r7["kpi_truoc"]["lich"] == 1,
   r7["kpi_truoc"])
kt("ky truoc 30 ngay (29/9-28/10): phien D (28/9) nam ngoai -> 0; 'toan bo' khong co ky truoc",
   r["kpi_truoc"]["phien"] == 0 and r0["kpi_truoc"] is None, (r["kpi_truoc"]["phien"], r0["kpi_truoc"]))
kt("nhan dinh: du lieu nho (< 5 phien) -> khong ket luan bua", r["nhan_dinh"] == [], r["nhan_dinh"])
import copy  # noqa: E402
g_ = copy.deepcopy(r)                                     # gia lap so lieu du lon de kiem luat nhan dinh
g_["kpi"].update(phien=40, yeu_cau=20, ty_le_lich_loi=0.3, phien_co_lich=20, ty_le_chot=0.5, ty_le_quay_lai=0.25)
g_["kpi_truoc"] = dict(g_["kpi"], phien=20)
g_["vung"] = [dict(ma="da_lat", ten="Đà Lạt", lich=10, chot=1, ty_le_chot=0.1, chon_tim=3, khong_du_ngan_sach=4),
              dict(ma="hue", ten="Huế", lich=8, chot=5, ty_le_chot=0.625, chon_tim=1, khong_du_ngan_sach=1)]
g_["pheu"] = [dict(buoc="A", so=40, ty_le_dau=1, ty_le_buoc=None), dict(buoc="B", so=36, ty_le_dau=0.9, ty_le_buoc=0.9),
              dict(buoc="C", so=12, ty_le_dau=0.3, ty_le_buoc=0.33), dict(buoc="D", so=10, ty_le_dau=0.25, ty_le_buoc=0.83)]
g_["tim_kiem"].update(so_tim=10, ty_le_chon=0.3, cau_khong_chon=[dict(cau="phố cổ", so_phien=3)])
g_["hieu_cau"].update(so_cau=10, ty_le_sua=0.4, truong=[dict(nhan="Ngân sách", so=3)])
g_["cao_diem"] = [dict(thu=4, gio=20, so=9)]
nd = ptv.nhan_dinh(g_)
chu = " | ".join(x["chu"] for x in nd)
kt("nhan dinh: phien tang 100 % so voi ky truoc", any("tăng 100 %" in x["chu"] and x["muc"] == "tot" for x in nd), chu)
kt("nhan dinh: 30 % khong du ngan sach, nhieu nhat Da Lat -> mo the Chi phi vung",
   any("30 %" in x["chu"] and "Đà Lạt (4 lần)" in x["chu"] and x["den"] == "chi_phi" for x in nd), chu)
kt("nhan dinh: phieu roi nhieu nhat B -> C (33 %)", any("“B” → “C”" in x["chu"] and "33 %" in x["chu"] for x in nd), chu)
kt("nhan dinh: Da Lat it duoc chot (10 % so voi 50 %) -> the Chat luong",
   any("Đà Lạt ít được chốt" in x["chu"] and x["den"] == "chat_luong" for x in nd), chu)
kt("nhan dinh: canh bao dung truoc, toi da 7", len(nd) <= 7 and [x["muc"] for x in nd] ==
   sorted((x["muc"] for x in nd), key=lambda m: {"canh": 0, "tot": 1, "tt": 2}[m]), [x["muc"] for x in nd])
bp = ptv.bang_phang(dict(r, nhan_dinh=nd))
kt("bang CSV: co khoang, chi so + ky truoc, pheu, nhan dinh", any(x["phan"] == "Chỉ số" and x["chi_so"] == "Phiên hoạt động"
   and x["gia_tri"] == 2 and x["ky_truoc"] == 0 for x in bp) and any(x["phan"] == "Nhận định" for x in bp)
   and any(x["phan"] == "Phễu" for x in bp), bp[:5])

# tro ly AI: chi ghi TEN cong cu + loi, khong ghi noi dung
import tro_ly_ai  # noqa: E402


class _NkGia:
    def __init__(self):
        self.ds = []

    def ghi(self, loai, **d):
        self.ds.append((loai, d))


class _PhGia:
    nk = _NkGia()


tro_ly_ai.TroLy._ghi_nhat_ky(_PhGia, {"tra_loi": "Trời nắng", "cong_cu": [{"ten": "thoi_tiet", "tham_so": {"vung": "hue"}}]})
kt("tro ly ghi nhat ky: chi ten cong cu + loi, khong co cau tra loi / tham so",
   _PhGia.nk.ds == [("hoi_tro_ly", {"cong_cu": ["thoi_tiet"], "loi": False})], _PhGia.nk.ds)

# =============================================================================== 2) + 3) qua API that (CSDL tam)
db_api = os.path.join(tmp, "hv.db")
os.environ["HANH_VI_DB"], GHV.DB = db_api, db_api
tk.tao_quan_tri("qt@vidu.test", "QT", "MatKhau#2026x")
with TestClient(main.app) as c:
    main.dv.cho()
    H = {"x-phien": "ktPhanTich00001"}
    kt("phien da dong y ghi (CSDL tam)", c.post("/api/dong_y", json={"dong_y": True}, headers=H).json() == {"dong_y": True})
    ngay_bd = (dt.date.today() + dt.timedelta(days=40)).isoformat()
    # ---- muc chi tieu chon nhanh
    u = c.post("/api/uoc_tinh", json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2, ngan_sach=8e6)).json()
    m = {x["ma"]: x for x in u.get("muc", [])}
    kt("uoc tinh: 3 muc chi tieu tang dan, tron 0,5 trieu", list(m) == ["tiet_kiem", "vua", "thoai_mai"]
       and m["tiet_kiem"]["ngan_sach"] < m["vua"]["ngan_sach"] < m["thoai_mai"]["ngan_sach"]
       and all(x["ngan_sach"] % 500_000 == 0 for x in m.values()), [(x["ma"], x["ngan_sach"]) for x in m.values()])
    kt("muc tiet kiem cao hon chi phi co dinh toi thieu (o + an binh dan)",
       m["tiet_kiem"]["ngan_sach"] > c.post("/api/uoc_tinh", json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2,
            ngan_sach=1, hang="tiet_kiem", an="tiet_kiem")).json()["o_an"])
    for ma, x in m.items():
        l_ = c.post("/api/lap_lich", headers=H, json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2,
                    ngan_sach=x["ngan_sach"], ngay_bd=ngay_bd, hang=x["hang"], an=x["an"], muc=ma)).json()
        so_diem = sum(1 for n in l_.get("ngay", []) for y in n["muc"] if y.get("loai_nut") == "dia_danh")
        kt(f"muc '{x['ten']}' ({x['ngan_sach'] / 1e6:g} tr): lap duoc, khong vuot ngan sach, >= 2 diem / ngay",
           not l_.get("loi") and l_["tong"] <= x["ngan_sach"] and so_diem >= 6,
           f"{l_.get('loi')} {l_.get('tong')} {so_diem}")
    kt("muc chi tieu sai -> 422", c.post("/api/lap_lich", headers=H, json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2,
       ngan_sach=8e6, ngay_bd=ngay_bd, muc="vip")).status_code == 422)
    # ---- sua nhanh o Kham pha (Phu Quoc 3 ngay 2 nguoi 1,5 trieu)
    l_ = c.post("/api/lap_lich", headers=H, json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2, ngan_sach=1.5e6,
                                                       ngay_bd=ngay_bd)).json()
    gs = {g["kieu"]: g for g in l_.get("goi_y_sua", [])}
    kt("ngan sach 1,5 tr: bao loi + goi y sua nhanh (tang ngan sach, bot ngay)", l_.get("loi") and "ngan_sach" in gs
       and "so_ngay" in gs, l_.get("goi_y_sua"))
    kt("goi y tang ngan sach: lam tron 0,5 trieu, > chi phi co dinh", gs["ngan_sach"]["ngan_sach"] % 500_000 == 0
       and gs["ngan_sach"]["ngan_sach"] > 4.4e6 and "triệu" in gs["ngan_sach"]["nhan"], gs.get("ngan_sach"))
    for kieu, g in gs.items():
        tham = dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2, ngan_sach=1.5e6, ngay_bd=ngay_bd, sua_nhanh=kieu)
        if kieu == "ngan_sach":
            tham["ngan_sach"] = g["ngan_sach"]
        elif kieu == "hang":
            tham.update(hang=g["hang"], an=g["an"])
        else:
            tham["so_ngay"] = g["so_ngay"]
        l2 = c.post("/api/lap_lich", headers=H, json=tham).json()
        kt(f"bam sua nhanh '{g['nhan']}' -> lap duoc, khong vuot ngan sach", not l2.get("loi")
           and l2["tong"] <= tham["ngan_sach"], l2.get("loi"))
    # ---- sua nhanh o trang chinh (mot cau)
    r1 = c.post("/api/mot_cau", headers=H, json=dict(cau="Phú Quốc 3 ngày 2 người 1 triệu", ngay_bd=ngay_bd)).json()
    gs = {g["kieu"]: g for g in (r1.get("lich") or {}).get("goi_y_sua", [])}
    kt("mot cau 1 trieu: lich loi + goi y sua nhanh", (r1.get("lich") or {}).get("loi") and "ngan_sach" in gs, r1.get("lich"))
    h = r1["hieu"]
    r2 = c.post("/api/mot_cau", headers=H, json=dict(cau="Phú Quốc 3 ngày 2 người 1 triệu", ngay_bd=ngay_bd, sua=dict(
        tuyen=h["tuyen"], so_ngay=h["so_ngay"], so_nguoi=h["so_nguoi"], ngan_sach_tong=gs["ngan_sach"]["ngan_sach"],
        sua_nhanh="ngan_sach"))).json()
    kt("mot cau: bam 'tang ngan sach' -> co lich, hieu ngan sach moi", not r2["lich"].get("loi")
       and r2["hieu"]["ngan_sach_tong"] == gs["ngan_sach"]["ngan_sach"], r2["lich"].get("loi"))
    if "hang" in gs:
        r3 = c.post("/api/mot_cau", headers=H, json=dict(cau="Phú Quốc 3 ngày 2 người 1 triệu", ngay_bd=ngay_bd, sua=dict(
            hang_ks=gs["hang"]["hang"], muc_an=gs["hang"]["an"], sua_nhanh="hang"))).json()
        kt("mot cau: bam 'ha hang' -> co lich", not r3["lich"].get("loi"), r3["lich"].get("loi"))
    # ---- trang chinh: cau CHUA neu tien -> 3 muc chi tieu goi y -> bam 'Vua phai' -> co lich
    r4 = c.post("/api/mot_cau", headers=H, json=dict(cau="Đà Lạt 3 ngày 2 người", ngay_bd=ngay_bd)).json()
    mg = {x["ma"]: x for x in (r4.get("hieu") or {}).get("muc_goi_y", [])}
    kt("cau chua neu tien: hieu co 3 muc chi tieu goi y", list(mg) == ["tiet_kiem", "vua", "thoai_mai"],
       (r4.get("hieu") or {}).get("thieu"))
    h4 = r4["hieu"]
    r5 = c.post("/api/mot_cau", headers=H, json=dict(cau="Đà Lạt 3 ngày 2 người", ngay_bd=ngay_bd, sua=dict(
        tuyen=h4["tuyen"], so_ngay=h4["so_ngay"], so_nguoi=h4["so_nguoi"], ngan_sach_tong=mg["vua"]["ngan_sach"],
        hang_ks=mg["vua"]["hang"], muc_an=mg["vua"]["an"], muc="vua"))).json()
    kt("bam muc 'Vừa phải' -> co lich trong ngan sach, khong con thieu", (r5.get("lich") or {}).get("ngay")
       and not r5["lich"].get("loi") and r5["lich"]["tong"] <= mg["vua"]["ngan_sach"] and not r5["hieu"].get("thieu"),
       (r5.get("lich") or {}).get("loi"))
    kt("cau DA neu tien -> khong goi y muc", "muc_goi_y" not in r2["hieu"])
    # ---- nhat ky + trang quan tri
    with GHV._ket_noi() as c_:
        loai = [x[0] for x in c_.execute("SELECT loai FROM su_kien WHERE ma_phien = ?", (H["x-phien"],))]
        muc_ghi = [json.loads(x[0]).get("muc") for x in c_.execute(
            "SELECT du_lieu FROM su_kien WHERE loai = 'tao_lich' AND ma_phien = ?", (H["x-phien"],))]
    kt("nhat ky: tao_lich ghi muc chi tieu da chon", {"tiet_kiem", "vua", "thoai_mai"} <= set(muc_ghi), muc_ghi)
    kt("nhat ky: lich_loi + sua_nhanh (Kham pha + mot cau) + chon_muc, khong ghi sua_hieu_cau cho nut sua nhanh / muc",
       loai.count("lich_loi") >= 2 and loai.count("sua_nhanh") >= 3 and loai.count("chon_muc") == 1
       and "sua_hieu_cau" not in loai, {x: loai.count(x) for x in set(loai)})
    with GHV._ket_noi() as c_:
        vung_loi = {x[0] for x in c_.execute("SELECT vung FROM su_kien WHERE loai = 'lich_loi' AND ma_phien = ?",
                                             (H["x-phien"],))}
    kt("nhat ky: lich_loi ghi vung (de thong ke 'khong du ngan sach' theo vung)", vung_loi == {"phu_quoc"}, vung_loi)
    kt("/api/qt/hanh_vi: chua dang nhap -> tu choi", c.get("/api/qt/hanh_vi").status_code in (401, 403))
    kt("dang nhap quan tri", c.post("/api/tk/dang_nhap", json=dict(email="qt@vidu.test", mat_khau="MatKhau#2026x"))
       .status_code == 200)
    q = c.get("/api/qt/hanh_vi?ngay=7")
    d = q.json() if q.status_code == 200 else {}
    kt("/api/qt/hanh_vi (quan tri): 200, co du lieu phien vua chay", q.status_code == 200 and d["kpi"]["phien"] >= 1
       and d["sua_nhanh"]["so"] >= 3 and d["kpi"]["lich_loi"] >= 2, (q.status_code, d.get("kpi")))
    kt("/api/qt/hanh_vi: muc chi tieu dem du 3 muc", {x["nhan"] for x in d["ho_so"]["muc_chi_tieu"]} >=
       {"Tiết kiệm", "Vừa phải", "Thoải mái"}, d["ho_so"]["muc_chi_tieu"])
    kt("/api/qt/hanh_vi: ngay am / qua lon van chay", c.get("/api/qt/hanh_vi?ngay=-5").status_code == 200
       and c.get("/api/qt/hanh_vi?ngay=99999").status_code == 200)
    kt("/api/qt/hanh_vi: co ky truoc + nhan dinh + 'khong du ngan sach' theo vung", "kpi_truoc" in d
       and isinstance(d.get("nhan_dinh"), list) and any(v["ma"] == "phu_quoc" and v["khong_du_ngan_sach"] >= 1
                                                       for v in d["vung"]), [d.get("kpi_truoc"), d["vung"][:2]])
    q = c.get("/api/qt/hanh_vi?ngay=7&vung=phu_quoc")
    kt("/api/qt/hanh_vi?vung=phu_quoc: 200, ten vung", q.status_code == 200 and q.json()["khoang"]["ten_vung"] == "Phú Quốc",
       q.status_code)
    q = c.get("/api/qt/xuat/hanh_vi?ngay=7")
    kt("tai CSV bao cao hanh vi: 200, BOM + cot phan / chi_so / gia_tri / ky_truoc", q.status_code == 200
       and q.content.decode("utf-8").startswith("﻿phan,chi_so,gia_tri,ky_truoc") and "Phiên hoạt động" in q.text,
       (q.status_code, q.text[:80]))
    nk = c.get("/api/qt/nhat_ky").json()
    kt("tai CSV duoc ghi vao nhat ky quan tri", "hanh_vi" in json.dumps(nk, ensure_ascii=False), str(nk)[:200])

print(f"\n{dem[1]}/{dem[0]} phep thu dat")
sys.exit(0 if dem[0] == dem[1] else 1)

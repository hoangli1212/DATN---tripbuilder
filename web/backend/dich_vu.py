# -*- coding: utf-8 -*-
"""
LOP DICH VU CHO BACKEND FASTAPI - dung lai NGUYEN cac module cua ung_dung/ (lap_lich_vn, kham_pha, ca_nhan_hoa,
hieu_cau_ml, doc_cau_them, xuat_lich, ghi_hanh_vi); phan dieu phoi chuyen tu app_vn.py (Streamlit) sang ham thuan
(khong phu thuoc giao dien) de giao dien ViteJS goi qua API.

Moi phien nguoi dung (ma phien do trinh duyet tao, gui qua header X-Phien) giu tren may chu: ho so hanh vi (HoSo),
lich trinh dang xem (kq, yc), cac diem da chon. Ghi thao tac chi khi nguoi dung DONG Y (NhatKy, giong app_vn.py).
"""
import dataclasses
import datetime as dt
import json
import math
import os
import re
import sys
import threading
import urllib.request

import numpy as np

# DANH MUC MO RONG tu nguon mo (lap_lich_vn.MO_RONG; mac dinh TAT trong lap_lich_vn de script danh gia khong doi)
os.environ.setdefault("MO_RONG", "1")
UNG_DUNG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")
sys.path.insert(0, UNG_DUNG)
os.chdir(UNG_DUNG)                                # cac module doc tep theo duong dan tuong doi cua ung_dung/

from lap_lich_vn import (APP_TOAN_QUOC, DU_PHONG, F_VECTOR, HANG_KS, MUC_AN, NHOM, TEN_PHUONG_TIEN,  # noqa: E402
                         TEN_THU, BoLapLichVN, YeuCauVN, _so_tien, km_duong, lap_tuyen, replace as _rep)
from lap_lich_vn import doc_bac as _doc_bac  # noqa: E402
from ghi_hanh_vi import NhatKy, SUS, diem_sus  # noqa: E402

MAY_CHU_NHUNG = "http://127.0.0.1:8765/nhung"
A_LAI = 0.9                                      # mac dinh nhu app_vn.py; tep vector luu a_lai da chon tren dev
BIEU_TUONG = {"Di tích lịch sử": "🏯", "Bảo tàng & nghệ thuật": "🖼️", "Đền, chùa & nhà thờ": "⛩️",
              "Chợ & mua sắm": "🛍️", "Công viên, hồ & cảnh quan": "🌳", "Quảng trường, phố & công trình": "🌉",
              "Thiên nhiên": "🏝️", "Vui chơi giải trí": "🎡"}
CAU_TIM_NHANH = {"🏖️ Biển đảo": "tôi muốn đi biển, tắm biển, lặn ngắm san hô",
                 "⛰️ Núi, săn mây": "leo núi săn mây, ngắm ruộng bậc thang",
                 "🏯 Văn hóa, di tích": "tham quan di tích lịch sử, chùa cổ, bảo tàng",
                 "🍜 Ẩm thực, chợ": "ăn đặc sản, đi chợ, phố ẩm thực",
                 "🛶 Sông nước, miệt vườn": "đi thuyền trên sông, chợ nổi, miệt vườn",
                 "🎡 Vui chơi gia đình": "khu vui chơi giải trí cho gia đình có trẻ em"}
CAU_MAU = {"👨‍👩‍👧 Gia đình có trẻ nhỏ": "Gia đình 4 người có 1 bé 4 tuổi đi Đà Nẵng Hội An 3 ngày 2 đêm, tổng 12 triệu, "
                                       "đi thong thả, thích biển và ẩm thực",
           "🛵 Phượt xe máy tiết kiệm": "2 bạn trẻ phượt Huế 2 ngày bằng xe máy, mỗi người 2 triệu, thích di tích và đồ ăn "
                                      "đường phố",
           "💑 Cặp đôi miền Trung": "Cặp đôi đi Đà Nẵng, Hội An, Huế 5 ngày 4 đêm, 15 triệu cho 2 người, thích biển, "
                                   "phố cổ, không thích leo núi",
           "🏛️ Văn hóa – lịch sử": "Đi Huế 3 ngày một mình, 5 triệu, muốn xem Đại Nội và lăng Tự Đức, thích chùa cổ",
           "🏔️ Miền Bắc": "2 người đi Hà Nội rồi Sa Pa 5 ngày 4 đêm, tổng 16 triệu, thích núi và văn hóa, không thích mua sắm"}
NHOM_TU_SO_THICH = {"Ẩm thực": [], "Văn hóa & lịch sử": ["Di tích lịch sử", "Bảo tàng & nghệ thuật"],
                    "Mua sắm": ["Chợ & mua sắm"], "Tâm linh": ["Đền, chùa & nhà thờ"],
                    "Thiên nhiên & cảnh quan": ["Thiên nhiên", "Công viên, hồ & cảnh quan"],
                    "Giải trí về đêm": ["Vui chơi giải trí", "Quảng trường, phố & công trình"]}
MA_UNG_DUNG = {"da_nang": "da_nang_hoi_an", "hoi_an": "da_nang_hoi_an", "tp_hcm": "tphcm"}
# kham pha ngau nhien (giam thien lech hien thi cho mo hinh phan hoi, ghi_chu_han_che.md muc 53): ke "Duoc ghe nhieu
# nhat" (8 the) co xac suat EPS_KHAM_PHA thay the cuoi bang 1 diem ngau nhien deu trong vung (ngoai cac the da hien) va
# ghi xac suat hien -> uoc luong khong lech (IPS) khi co du lieu that. Gia tri la LUA CHON THIET KE, chua chon tren du lieu.
EPS_KHAM_PHA = 0.25
# THU NGHIEM SO SANH MU (tab "So sanh hai lich"): cung yeu cau, 2 cau hinh bo lap lich, thu tu ngau nhien. Giong ablation
# trong train/danh_gia_app/danh_gia_toan_quoc_app.py: day_du = app hien tai; chi_pho_bien = bo mo hinh hanh vi va ma tran
# cung ngay (chi muc noi tieng + luat thuc te). Khong dung ho so ca nhan / diem bat buoc -> chi do tac dung cua mo hinh.
CAU_HINH_SO_SANH = {"day_du": {}, "chi_pho_bien": {"w_hv": 0.0, "w_cung": 0.0}}
# THU NGHIEM 2 - CA NHAN HOA: nguoi dung danh dau thich / khong thich ~10 dia diem cua vung -> ho so (ca_nhan_hoa.HoSo)
# -> 2 lich cung cau hinh day_du: CO he so ca nhan / KHONG. Ghi so diem da thich / che nam trong moi lich de tach hieu
# ung truc tiep (lich chua dung diem vua thich) va khai quat (hop gu hon o diem chua danh dau).
# GHEP TUYEN cho vung IT DIEM (A4): tong so diem tham quan cua tuyen < DIEM_MOI_NGAY x so ngay -> de xuat vung lan can
# MUC CHI TIEU chon nhanh o buoc 3 Kham pha: ma -> (ten, hang khach san, muc an, he so ve + di lai, mo ta)
MUC_CHI_TIEU = {"tiet_kiem": ("Tiết kiệm", "tiet_kiem", "tiet_kiem", 0.7, "nhà nghỉ / khách sạn bình dân, ăn quán bình dân"),
                "vua": ("Vừa phải", "3sao", "trung_binh", 1.0, "khách sạn 3 sao, ăn uống trung bình"),
                "thoai_mai": ("Thoải mái", "4_5sao", "cao", 1.4, "khách sạn 4–5 sao, ăn nhà hàng")}
DI_LAI_NGAY = 400_000              # di lai trong vung / ngay khi uoc ngan sach (cung quy tac lap tu yeu thich)
DIEM_MOI_NGAY = 3                # ~ so diem / ngay cua lich (danh_gia_toan_quoc_app: TB 4,7 diem / ngay voi toi da 4 + 2 phu)
KM_GHEP_TOI_DA = 300              # chi de xuat vung cach vung cuoi tuyen <= 300 km (chim bay, tam khach san vung)
SO_DIEM_VUNG_GHEP = 5             # vung de xuat phai co it nhat 5 diem
CAU_HINH_CA_NHAN = {"ca_nhan": {"ho_so": True}, "khong_ca_nhan": {}}
SO_THE_CHAM = 10
# LICH NHIEU NGAY (>= 2 ngay, ghi_chu_han_che.md muc 89): cau hinh CHON TREN B theo quy tac dat truoc
# (train/huong1_hanh_vi/mo_hinh_bao_gom.py): diem thuong = mo hinh "bao gom" (diem co trong ngay tour cua vung), khong dung
# mo hinh "diem ghe ngay sau" va ma tran cung ngay. Lich 1 ngay / nut "Doi" / goi y: giu mo hinh hanh vi.
F_BAO_GOM_APP = os.path.join(os.path.dirname(UNG_DUNG), "models", "bao_gom_app.json")
# ra soat danh muc (17/11/2026): diem TRUNG voi diem khac da co (ban ten tieng Anh tu nguon "tim them") -> loai khoi goi y
# bang chinh co che 'loai_bo' cua quan tri; ap TRUOC chinh sua trong tai_khoan.db (quan tri van 'hien_lai' duoc)
F_SUA_DANH_MUC = os.path.join(os.path.dirname(UNG_DUNG), "data_vn", "toan_quoc", "sua_danh_muc.csv")
F_DIEM_TINH = os.path.join(os.path.dirname(UNG_DUNG), "data_vn", "toan_quoc", "dia_diem_them_tinh.csv")
# GOI Y CHO O CU THE (22/11/2026): khach san / homestay / resort... tu Overture Maps Places (xu_ly/loc_cho_o_overture.py).
# Overture KHONG co gia / hang sao -> hang (binh dan / tam trung / cao cap) DOAN theo ten + loai, ghi ro tren giao dien.
F_CHO_O = os.path.join(os.path.dirname(UNG_DUNG), "data_vn", "toan_quoc", "cho_o_overture.csv")
NGUON_CHO_O = "Overture Maps Places (CDLA-Permissive-2.0 / ODbL tùy nguồn)"
# 34 TINH / THANH tu 1/7/2025 (xu_ly/tao_tinh_thanh_34.py, vietnamadminunits): noi xuat phat la tinh BAT KY (ca ten cu)
F_TINH = os.path.join(os.path.dirname(UNG_DUNG), "data_vn", "toan_quoc", "tinh_thanh_34.csv")
HANG_CHO_O = {"tiet_kiem": "bình dân", "tam_trung": "tầm trung", "cao_cap": "cao cấp"}
HANG_KS_SANG_CHO_O = {"tiet_kiem": "tiet_kiem", "3sao": "tam_trung", "4_5sao": "cao_cap"}
LOAI_CHO_O = {"hotel": "khách sạn", "resort": "resort", "lodging": "chỗ ở", "private_lodging": "căn hộ / nhà riêng",
              "bed_and_breakfast": "homestay / B&B", "campground": "cắm trại", "inn": "nhà nghỉ"}
TU_LOAI_CHO_O = ((r"home ?stay", "homestay"), (r"hostel|backpacker", "hostel"), (r"nhà nghỉ|nha nghi|guest ?house|motel",
                 "nhà nghỉ"), (r"villa", "villa"), (r"resort", "resort"), (r"bungalow", "bungalow"),
                 (r"căn hộ|apartment", "căn hộ"), (r"khách sạn|hotel", "khách sạn"))
BAN_KINH_CHO_O_KM = (2.0, 4.0, 8.0)     # mo rong dan khi quanh khu o it cho dung hang
# HANG PHONG TU CAU (22/11/2026): hieu_cau.KHACH_SAN da nhan "4 sao" / "homestay"... nhung truoc day mot_cau luon dung 3 sao
HANG_TU_CAU = {"bình dân": "tiet_kiem", "3 sao": "3sao", "4 sao": "4_5sao", "cao cấp": "4_5sao"}


# tu CHUNG ("an uong binh dan", "chuyen di tiet kiem" khong phai hang phong) chi tinh khi di sau tu chi cho o
_TU_CHUNG_KS = ("binh dan", "gia re", "tiet kiem", "cao cap", "sang trong")
_GOI_KS = (r"(?<![a-z0-9])(?:(?:khach san|ks|phong|nha nghi|cho o|luu tru)(?:\s+(?:loai|hang|muc|kieu))?"
           r"|o(?:\s+(?:khach san|ks|phong))?)\s+")


def _hang_tu_cau(cau):
    """hang phong trong cau theo TU KHOA cua bo hieu cau luat (hieu_cau.KHACH_SAN: "4 sao", "homestay", "resort", "khách
    sạn giá rẻ"...) - cung quy tac 'tu khoa sau cung thang' nhu hieu_cau.hieu. Khong thay -> None (3 sao mac dinh)."""
    from hieu_cau import KHACH_SAN, bo_dau, tu
    t, ra = bo_dau(cau), None
    for ks, kws in KHACH_SAN.items():
        if any(re.search((_GOI_KS if k in _TU_CHUNG_KS else "") + tu(k), t) for k in kws):
            ra = ks
    return ra
F_DIEM_TINH_VEC = os.path.join(os.path.dirname(UNG_DUNG), "data_vn", "toan_quoc", "dia_diem_them_tinh_vec.json")
NHIEU_NGAY = dict(w_hv=1.0, w_cung=0.0)
TMAX_VUNG_NUI = 25.7              # C, nhiet do trua TB nam (ERA5): vung <= nguong la vung nui cao (quy uoc; xem vung_nui)


# ============================================================================ tien ich
# DIEM BIEU DIEN (23/11/2026): rap xiec, nha hat, mua roi, show... - du lieu app chi co gio mo cua (thuong la uoc luong),
# KHONG co suat dien -> lich danh dau `bieu_dien` de giao dien nhac + tro ly tra lich dien tren web (cong cu lich_dien)
BIEU_DIEN = re.compile(r"xiec|nha hat|mua roi|\bshow\b|san khau|bieu dien|ca tru|ca hue|don ca tai tu|\bxam\b|nhac nuoc|"
                       r"opera|\bkich\b|teh dar|a o show|ky uc hoi an|memories show|cirque|lune")


def la_bieu_dien(ten):
    return bool(BIEU_DIEN.search(dv_bo_dau(str(ten or "")).lower()))


def dv_bo_dau(s):
    from hieu_cau import bo_dau
    return bo_dau(s)


def sach(x):
    """doi ket qua (numpy, set, tuple, NaN, dataclass ...) thanh kieu JSON."""
    if isinstance(x, dict):
        return {str(k): sach(v) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [sach(v) for v in x]
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        return sach(dataclasses.asdict(x))
    if isinstance(x, np.ndarray):
        return sach(x.tolist())
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if math.isnan(v) or math.isinf(v) else v
    if isinstance(x, (dt.date, dt.datetime)):
        return x.isoformat()
    return x


def ngay_cua_thang(m):
    """ngay bat dau mac dinh cho thang m (nhu app_vn.py)."""
    hom_nay = dt.date.today()
    if m == hom_nay.month:
        mai = hom_nay + dt.timedelta(days=1)
        return mai if mai.month == m else hom_nay
    return dt.date(hom_nay.year + (m < hom_nay.month), m, 1)


# ============================================================================ phien nguoi dung
class Phien:
    def __init__(self, ma, dv):
        self.ma = ma
        self.ss = {"ma_phien": ma}                  # NhatKy chi can mot dict giong st.session_state
        self.nk = NhatKy(self.ss)
        from ca_nhan_hoa import HoSo
        self.hs = HoSo(dv.b)
        self.kq = self.yc = None
        self.tuyen_lap = None                       # (tuyen, ngay_moi_vung)
        self.bat_buoc_nguoi_dung = []
        self.da_chot = False
        self.sao = None
        self.so_sanh = None                         # lan so sanh mu dang cho nguoi dung chon
        self.so_lan_so_sanh = 0
        self.khoa = threading.Lock()
        # (22/11/2026) HOAN TAC: anh chup trang thai lich TRUOC moi thao tac sua (toi da DichVu.LICH_SU_TOI_DA)
        self.lich_su = []
        # KHOI PHUC khi tai lai trang: cach lich hien tai duoc tao (mot_cau / kham_pha / da_luu) + ban "App hieu la"
        self.hieu = self.cau = self.nguon_lich = None

    def ca_nhan_yc(self):
        he = self.hs.he_so()
        return dict(ca_nhan=he, ca_nhan_ly_do={k: self.hs.ly_do(k) for k, v in he.items() if v >= 1.3})


# ============================================================================ dich vu
class DichVu:
    def __init__(self):
        self.san_sang = threading.Event()
        self.loi_khoi_dong = None
        self.phien = {}
        self._khoa_phien = threading.Lock()
        # KHO BO LAP LICH (sua 11/2026): lap_tuyen ghi trang thai len BoLapLichVN (truoc_chuyen, thoi tiet hom nay...; so
        # sanh mu tam doi trong so) nen truoc day MOI lan lap lich giu 1 khoa chung -> nhieu nguoi dung phai cho lan luot.
        # Nay: SO_BO_LAP ban sao (deepcopy sau khi nap, ~180 MB / ban); moi yeu cau lap lich MUON 1 ban (`with
        # dv.khoa_lap` trong main.py) -> self.b trong luong do tro vao ban muon. Ngoai luc lap lich, self.b = ban goc
        # (chi doc: tim kiem, goi y vung...). Ban goc KHONG nam trong kho.
        self._luong = threading.local()
        self._kho = None
        self._b0 = None
        self.rng = np.random.default_rng()                # kham pha ngau nhien: KHONG co dinh seed (co ghi xac suat)

    @property
    def b(self):
        return getattr(self._luong, "b", None) or self._b0

    @b.setter
    def b(self, v):
        self._b0 = v

    @property
    def khoa_lap(self):
        """context manager: muon 1 bo lap lich trong kho cho luong hien tai (cho neu ca kho dang ban)."""
        dv = self

        class _Muon:
            def __enter__(self_):
                if getattr(dv._luong, "b", None) is not None:      # da muon (goi long nhau) -> dung tiep
                    self_.bo = None
                    return dv._luong.b
                self_.kho = dv._kho                            # nap lai du lieu co the thay kho -> tra dung kho cu
                self_.bo = self_.kho.get()
                with dv._khoa_va:                              # ban sao chua nhan chinh sua moi cua quan tri -> ap
                    for vung_, ten_, va_ in dv._ds_va[getattr(self_.bo, "_so_va", 0):]:
                        dv._ap_va(self_.bo, vung_, ten_, va_)
                    self_.bo._so_va = len(dv._ds_va)
                dv._luong.b = self_.bo
                return self_.bo

            def __exit__(self_, *a):
                if self_.bo is not None:
                    dv._luong.b = None
                    self_.kho.put(self_.bo)
                return False
        return _Muon()

    # ------------------------------------------------------------------ may chu hieu nghia cau (e5, tu bat)
    def bat_may_chu_nhung(self):
        """Neu may chu nhung cau chua chay va co moi truong PyTorch (venv_sthgcn) -> bat no o tien trinh rieng.
        Trong luc may chu nap (~30 s), tim kiem dung mo hinh chung cat chay CPU (tim_kiem_cau.py)."""
        self.tien_trinh_nhung = None
        if self._may_chu_chay():
            return "đang chạy sẵn"
        if os.environ.get("TU_BAT_NHUNG", "1") == "0":                  # kiem thu / chay thu: khong bat may chu that
            return "không tự bật (TU_BAT_NHUNG=0) – dùng mô hình rút gọn"
        goc = os.path.dirname(UNG_DUNG)                                  # thu muc tripbuilder
        ung = [os.environ.get("NHUNG_PYTHON"),                          # 1. chi dinh ro
               os.path.join(goc, ".venv_gpu", "Scripts", "python.exe"),  # 2. moi truong GPU rieng (requirements-gpu.txt)
               os.path.join(os.path.dirname(goc), "massive_steps", "external", "venv_sthgcn", "Scripts", "python.exe")]
        py = next((p for p in ung if p and os.path.exists(p)), "")      # 3. moi truong cu (tuong thich may tac gia)
        if not py:
            return "không có môi trường PyTorch – dùng mô hình rút gọn"
        import subprocess
        log = open(os.path.join(UNG_DUNG, "du_lieu_app", "nhung_cau_server.log"), "a", encoding="utf-8")
        self.tien_trinh_nhung = subprocess.Popen([py, os.path.join(UNG_DUNG, "nhung_cau_server.py")], cwd=UNG_DUNG,
                                                 stdout=log, stderr=log)
        return "đã bật"

    def tat_may_chu_nhung(self):
        """tat CA CAY tien trinh: tren Windows python.exe cua venv chi la trinh khoi chay, may chu that la tien trinh CON
        -> terminate() rieng trinh khoi chay de lai may chu chiem GPU (loi tim thay 17/11/2026)."""
        p = getattr(self, "tien_trinh_nhung", None)
        if p is None or p.poll() is not None:
            return
        if os.name == "nt":
            import subprocess
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            p.terminate()

    # ------------------------------------------------------------------ nap mo hinh (chay nen khi khoi dong)
    def nap(self):
        try:
            os.makedirs(os.path.join(UNG_DUNG, "du_lieu_app"), exist_ok=True)
            self.trang_thai_nhung = self.bat_may_chu_nhung()
            self.b = BoLapLichVN(diem_them=self._nap_diem_them())
            self._ap_gia_thuyen_tinh(self.b)
            from ca_nhan_hoa import CongDong
            cd = CongDong(self.b)
            self.b.so_phien_cong_dong = len(cd.phien)
            if cd.du:
                self.b.cung_ngay = cd.tron(self.b.cung_ngay)
            from kham_pha import GoiYVung, KhamPha
            self.kp = KhamPha(self.b)
            try:
                self.gyv = GoiYVung()
            except Exception:                                    # noqa: BLE001 - thieu du lieu mo hinh vung
                self.gyv = None
            import hieu_cau_ml
            self.hieu_cau = hieu_cau_ml.nap()
            try:                                                 # hieu so thich v2 (results/so_thich_v2.md)
                from so_thich_v2 import HieuSoThich
                self.so_thich_v2 = HieuSoThich()
            except Exception:                                    # noqa: BLE001 - thieu tep -> dung bo hieu cau cu
                self.so_thich_v2 = None
            from doc_cau_them import DocCauThem
            self.doc_them = DocCauThem(self.b)
            self.vector = self._nap_vector()
            self.vung = {v: str(r.ten_vung) for v, r in self.b.cp.iterrows()}
            self._bg = None                                      # diem mo hinh bao gom cho lich nhieu ngay
            if os.path.exists(F_BAO_GOM_APP) and os.environ.get("BAO_GOM", "1") != "0":
                self._b0.dat_bao_gom(F_BAO_GOM_APP)
                self._bg, self._b0.bao_gom = self._b0.bao_gom, None
            self._ds_va = []                                     # chinh sua dia diem cua quan tri SAU khi nap
            self._khoa_va = threading.Lock()
            if os.path.exists(F_SUA_DANH_MUC):                   # ra soat danh muc (tep, co ly do) -> ban goc
                import csv as _csv
                with open(F_SUA_DANH_MUC, encoding="utf-8") as fh_:
                    for s_ in _csv.DictReader(fh_):
                        try:
                            if s_["truong"] == "loai_bo":
                                va_ = {"loai_bo": "rà soát danh mục: " + s_.get("ly_do", "")}
                            elif s_["truong"] == "doi_nhom":     # loai sai (vd khu vui choi xep 'Di tich lich su')
                                if s_["gia_tri"] not in BIEU_TUONG:
                                    raise ValueError(f"loại không hợp lệ: {s_['gia_tri']}")
                                va_ = {"nhom": s_["gia_tri"]}
                            else:
                                va_ = self._va_tu_sua(s_["truong"], s_.get("gia_tri", ""), s_.get("ly_do", ""))
                            self._ap_va(self._b0, s_["vung"], s_["ten"], va_)
                        except Exception as e:                   # noqa: BLE001 - mot dong loi khong chan app
                            print("Bo qua dong sua danh muc:", s_.get("ten"), repr(e))
            try:                                                 # chinh sua con hieu luc (tai_khoan.db) -> ban goc
                import tai_khoan as _tk
                for s_ in _tk.ds_sua_hieu_luc():
                    self._ap_va(self._b0, s_["vung"], s_["ten"], self._va_tu_sua(s_["truong"], s_["gia_tri"], s_["ly_do"]))
                for (v_, t_), ds_ in self._nhom_gia_mua(_tk.ds_gia_mua()).items():   # gia ve theo ngay / mua
                    self._ap_va(self._b0, v_, t_, {"gia_mua": ds_})
                self._cp_goc = self._b0.cp.copy()            # chi phi vung goc (truoc chinh sua quan tri)
                self._b0.lien_vung = self._nhom_lien_vung(_tk.ds_chuyen_lien_vung())
                for s_ in _tk.ds_sua_chi_phi():
                    self._ap_va(self._b0, s_["vung"], self.VUNG_CP, {s_["truong"]: s_["gia_tri"]})
            except Exception as e:                               # noqa: BLE001 - loi du lieu quan tri khong chan app
                print("Bo qua chinh sua cua quan tri:", repr(e))
            import copy
            import queue
            self._kho = queue.Queue()
            for _ in range(max(1, int(os.environ.get("SO_BO_LAP", "3")))):
                self._kho.put(copy.deepcopy(self._b0))
            self.san_sang.set()
        except Exception as e:                                   # noqa: BLE001
            self.loi_khoi_dong = repr(e)
            self.san_sang.set()
            raise

    def cho(self):
        self.san_sang.wait()
        if self.loi_khoi_dong:
            raise RuntimeError("Không nạp được mô hình: " + self.loi_khoi_dong)

    def _nap_vector(self):
        from tim_kiem_cau import TimKiemCau
        if not os.path.exists(F_VECTOR):
            return None
        from lap_lich_vn import vector_app                       # F_VECTOR + diem quan tri them
        return TimKiemCau(vector_app(self.b), A_LAI)

    def lay_phien(self, ma):
        self.cho()
        ma = (ma or "khach")[:40]
        with self._khoa_phien:
            if ma not in self.phien:
                self.phien[ma] = Phien(ma, self)
            return self.phien[ma]

    # ------------------------------------------------------------------ du lieu khoi tao
    def khoi_tao(self):
        self.cho()
        from kham_pha import KIEU_VN, THE_CHU_DE
        hom_nay = dt.date.today()
        return dict(toan_quoc=bool(APP_TOAN_QUOC),
                    vung=[dict(ma=v, ten=t) for v, t in sorted(self.vung.items(), key=lambda x: x[1])],
                    chu_de=[dict(ten=t, bieu_tuong=bt) for t, bt in THE_CHU_DE.items()],
                    kieu=list(KIEU_VN), cau_tim=[dict(nhan=k, cau=v) for k, v in CAU_TIM_NHANH.items()],
                    cau_mau=[dict(nhan=k, cau=v) for k, v in CAU_MAU.items()],
                    nhom_so_thich=list(NHOM_TU_SO_THICH), nhip=["Thong thả", "Vừa phải", "Dày đặc"],
                    hang_ks=[dict(ma=k, ten=v) for k, v in HANG_KS.items()],
                    muc_an=[dict(ma=k, ten=v) for k, v in MUC_AN.items()],
                    phuong_tien=[dict(ma="taxi", ten="Taxi / Grab"), dict(ma="xe_may", ten="Xe máy tự lái (thuê)"),
                                 dict(ma="xe_rieng", ten="Xe riêng có tài xế")],
                    thang_nay=hom_nay.month, ngay_mac_dinh=ngay_cua_thang(hom_nay.month).isoformat(),
                    tim_dia_chi=bool(os.environ.get("PHOTON_URL")),       # o go dia chi (Photon tu chay)
                    tinh_thanh=[dict(ma=r["ma_chon"], ten=r["ten_ngan"]) for r in
                                sorted(self._tinh_thanh()[0], key=lambda r: dv_bo_dau(r["ten_ngan"]))],
                    co_hieu_nghia=self._may_chu_chay())

    def _may_chu_chay(self):
        try:
            req = urllib.request.Request(MAY_CHU_NHUNG, data=json.dumps({"cau": "biển"}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=3).read()
            return True
        except Exception:                                        # noqa: BLE001
            return False

    # ------------------------------------------------------------------ HUONG 2: so khop cau (nhu app_vn.diem_cosine)
    def diem_cosine(self, cau, tuyen, xep_lai=True):
        v = self.vector
        if v is None:
            return {}, "chưa có vector địa điểm"
        m = np.isin(v.vung, list(tuyen))
        s, cach, co_nhung = v.diem(cau, m)           # tim_kiem_cau.py: e5 / mo hinh chung cat, TF-IDF co / bo dau
        if s is None:
            return {}, cach
        if co_nhung and xep_lai:
            s, them = v.xep_lai(cau, s, m)
            cach += them
        chi_so = {(r["ten"], r["vung"]): k for k, r in enumerate(self.b.dd)}
        return {chi_so[(t, vg)]: float(x) for t, vg, x in zip(v.ten, v.vung, s)
                if vg in tuyen and (t, vg) in chi_so}, cach

    # ------------------------------------------------------------------ the hien thi
    def the_dia_diem(self, k, thich, chips=()):
        from kham_pha import THE_CHU_DE
        d = self.b.dd[k]
        khop = self.kp.khop(k, thich)
        return dict(ma=int(k), ten=d["ten"], nhom=d["nhom"], bieu_tuong=BIEU_TUONG.get(d["nhom"], "📍"),
                    vung=d["vung"], ten_vung=self.vung.get(d["vung"], d["vung"]),
                    anh=self._anh_lich(k, [])[0] or self.anh_minh_hoa(k),
                    gia=sach(self.b.gia_1(k, "viet")) or 0, **self.don_vi_gia(k),
                    chips=[dict(chu=f"{THE_CHU_DE.get(t, '')} {t}", loai="hop") for t in khop]
                    + [dict(chu=c, loai=l) for c, l in chips if l != "hop"],
                    lat=sach(d.get("lat")), lon=sach(d.get("lon")))

    def anh_minh_hoa(self, k):
        """ANH MINH HOA (07/12/2026) cho diem KHONG co anh that nao (Commons / Wikidata / anh bo sung deu khong co): anh
        THAT cua mot diem CUNG LOAI (nhom) trong CUNG VUNG (5 diem pho bien nhat co anh, chon theo k cho do lap lai), khong
        co thi anh bia vung. Danh dau minh_hoa=True + chup=<ten diem trong anh> -> giao dien ghi ro "Ảnh minh họa, không
        phải ảnh nơi này". Khong dung cho logic chon diem (chi hien thi)."""
        if not 0 <= k < len(self.b.dd):
            return None
        d = self.b.dd[k]
        dem_ = self.__dict__.setdefault("_anh_mh_dem", {})
        kieu = lambda j: str(self.b.dd[j]["ten"]).split(" ")[0].lower()   # noqa: E731 - "bãi", "thác", "chùa", "hòn"...
        khoa = (d["vung"], d.get("nhom"), kieu(k))
        if khoa not in dem_:
            try:
                pb = [j for j in self.kp.pho_bien(d["vung"], n=200) if self.kp.anh_cua(j)]
                cung = [j for j in pb if self.b.dd[j].get("nhom") == d.get("nhom")]
                # uu tien CUNG KIEU theo tu dau ten (bai bien -> anh bai bien), roi cung nhom, roi anh bia vung
                ung = [j for j in cung if kieu(j) == kieu(k)][:5] or cung[:5] or pb[:1]
                if not ung:                                      # vung chua co anh nao (vd Khe Sanh) -> vung GAN NHAT co anh
                    ung = self._anh_vung_gan(d["vung"], d.get("nhom"))
            except Exception:                                    # noqa: BLE001 - anh la phu
                ung = []
            dem_[khoa] = ung
        ung = [j for j in dem_[khoa] if j != k]
        if not ung:
            return None
        j = ung[k % len(ung)]
        dj = self.b.dd[j]
        chup = dj["ten"] if dj["vung"] == d["vung"] else f'{dj["ten"]} ({self.vung.get(dj["vung"], dj["vung"])})'
        return dict(self.kp.anh_cua(j), minh_hoa=True, chup=chup)

    def _anh_vung_gan(self, v, nhom):
        """[diem co anh] o vung GAN NHAT (tam cac diem) co anh: uu tien cung nhom."""
        def tam(vg):
            xs = [(self.b.dd[j]["lat"], self.b.dd[j]["lon"]) for j in self.kp.ung_vien(vg)]
            xs = [(float(a), float(b_)) for a, b_ in xs if a == a and b_ == b_]
            return (sum(a for a, _ in xs) / len(xs), sum(b_ for _, b_ in xs) / len(xs)) if xs else None
        t0 = tam(v)
        if t0 is None:
            return []
        xa = []
        for vg in self.vung:
            if vg == v:
                continue
            t1 = tam(vg)
            if t1:
                xa.append(((t1[0] - t0[0]) ** 2 + (t1[1] - t0[1]) ** 2, vg))
        for _, vg in sorted(xa):
            pb = [j for j in self.kp.pho_bien(vg, n=200) if self.kp.anh_cua(j)]
            if pb:
                cung = [j for j in pb if self.b.dd[j].get("nhom") == nhom]
                return cung[:3] or pb[:1]
        return []

    def anh_vung(self, v):
        """anh BIA cua vung (01/12/2026 - dau trang lich trinh): cung cach the vung o Kham pha (anh dau tien trong cac
        diem pho bien nhat co anh Commons) -> 2 noi nhat quan. Luu dem theo vung; khong co anh -> None."""
        dem_ = self.__dict__.setdefault("_anh_vung_dem", {})
        if v not in dem_:
            try:
                dem_[v] = next((self.kp.anh_cua(k) for k in self.kp.pho_bien(v, n=10) if self.kp.anh_cua(k)), None)
            except Exception:                                    # noqa: BLE001 - anh la phu
                dem_[v] = None
        return dem_[v]

    def the_vung(self, v, thich, chips=(), dau=False):
        from kham_pha import THE_CHU_DE
        tieu_bieu = (self.kp.theo_so_thich(v, thich, n=10) if thich else []) + self.kp.pho_bien(v, n=10)
        anh = next((self.kp.anh_cua(k) for k in tieu_bieu if self.kp.anh_cua(k)), None)
        dem = self.kp.khop_vung(v, thich)[1] if thich else {}
        return dict(ma=v, ten=self.vung.get(v, v), anh=anh, dau=dau,
                    noi_bat=list(dict.fromkeys(self.b.dd[k]["ten"] for k in tieu_bieu))[:3],
                    chips=[dict(chu=f"✓ {n} điểm {THE_CHU_DE.get(t, '')} {t.lower()}", loai="hop") for t, n in dem.items()]
                    + [dict(chu=c, loai=l) for c, l in chips])

    @staticmethod
    def chip_thoi_tiet(ld):
        ra = []
        for x in ld:
            if x.startswith("⚠"):
                ra.append((x.split("(")[0].strip(), "mua"))
            elif "khô ráo" in x:
                ra.append(("☀️ " + x.split("(")[0].strip(), "tt"))
            elif x.startswith("trưa"):
                ra.append(("🌡️ " + x, "tt"))
            else:
                ra.append(("🔥 " + x, "xu"))
        return ra

    # ------------------------------------------------------------------ KHI HAU THEO THANG (sua 11/2026)
    # Truoc: goi y vung theo thang xep THUAN theo mo hinh (hoc tu lua chon du khach TripAdvisor - nhieu nguoi van di Da
    # Nang thang 11), mua chi la nhan canh bao -> "thich bien" thang 11 van ra Nha Trang, Da Nang dau bang. Nay: cung thu
    # hang mo hinh nhung XEP TANG theo khi hau that (lap_lich_vn.danh_gia_thang): noi hop thang truoc, noi mua bao sau;
    # nguoi thich bien: bien tot -> nuoc lanh (Ha Long T11) -> vung khong co bien -> bien mua bao. Thu tu trong cung tang
    # giu nguyen thu tu mo hinh.
    def dem_the(self, v):
        if not hasattr(self, "_dem_the"):
            self._dem_the = {}
        if v not in self._dem_the:
            ds = self.b.dia_diem_vung(v)
            self._dem_the[v] = {t: sum(1 for k in ds if self.b.the_cua(k) == t) for t in ("bien", "nui")}
        return self._dem_the[v]

    def vung_nui(self, v):
        """vung NUI CAO: nhiet do trua TB nam <= TMAX_VUNG_NUI (ERA5) va khong phai vung bien (Cat Ba 25,8 C la dao) ->
        Ha Giang, Sa Pa, Cao Bang, Tay Bac, Da Lat, Moc Chau, Mai Chau. Thay cho dem chu "nui" trong ten diem (Chau Doc 5
        diem "Nui ..." > Sa Pa 4; "leo nui san may" ra Cat Tien, Vung Tau vi khop chu "May" / "Nui")."""
        if not hasattr(self, "_vung_nui"):
            self._vung_nui = {}
        if v not in self._vung_nui:
            t = [self.b.khi_hau(v, m) for m in range(1, 13)]
            t = [x["tmax"] for x in t if x and np.isfinite(x["tmax"])]
            self._vung_nui[v] = bool(t) and float(np.mean(t)) <= TMAX_VUNG_NUI and self.dem_the(v)["bien"] < 2
        return self._vung_nui[v]

    def tang_thang(self, v, thang, bien=False):
        dg = self.b.danh_gia_thang(v, int(thang)) if thang else dict(mua=False, bien=None, ly_do=[])
        if bien:
            return {"tot": 0, "lanh": 1, "mua": 1, None: 2, "dong": 3}[dg["bien"] if self.dem_the(v)["bien"] >= 2
                                                                       else None], dg
        # khong neu so thich: chi day xuong MUA BAO - LU mien Trung (thang 9-12). Ban dau day moi vung mua mua -> mat NDCG@10
        # 0,087 so voi lua chon that (26 % lua chon roi vao vung bi day); chi mua bao: -0,011 (results/xep_tang_khi_hau.md)
        return (1 if dg["bao"] else 0), dg

    def xep_theo_thang(self, ds, thang, bien=False, khoa=lambda x: x[0]):
        """sap xep ON DINH ds theo tang khi hau thang; -> [(phan tu, chip khi hau)]."""
        tg = [(self.tang_thang(khoa(x), thang, bien), i, x) for i, x in enumerate(ds)]
        tg.sort(key=lambda z: (z[0][0], z[1]))
        return [(x, [(l_, "mua" if l_.startswith("⚠") else "tt") for l_ in t_[1]["ly_do"]]) for t_, _, x in tg]

    def chip_khi_hau(self, ld, chip_thang):
        """chip khi hau: dung danh gia thang (ERA5) thay nhan mua cua mo hinh goi y vung (hai cach do co the lech nhau)."""
        return chip_thang + [c for c in self.chip_thoi_tiet(ld) if c[1] != "mua" and not (chip_thang and "khô ráo" in c[0])]

    @staticmethod
    def y_bien_nui(cau, yc_):
        """{'bien', 'nui'} nguoi dung muon: the THICH tu bo hieu cau + LUAT tu khoa du phong (cau ngan "di bien" mo hinh
        khong gan cum THICH)."""
        ra = {t_ for t_, ls_ in (getattr(yc_, "the", None) or {}).items() if "THICH" in ls_ and t_ in ("bien", "nui")}
        t = " " + re.sub(r"[^a-z0-9 ]", " ", dv_bo_dau(cau)) + " "
        if re.search(r" (di|tam|ra|o|bai|nghi duong) bien(?! may)| bien dao | lan (bien|ngam)| san ho ", t):
            ra.add("bien")
        if re.search(r" (leo|di|trekking|chinh phuc) nui | san may | deo | ruong bac thang ", t):
            ra.add("nui")
        return ra

    @staticmethod
    def bo_thang(cau):
        """bo cum thang / ngay khoi cau truoc khi so khop nghia ("di bien thang 11": "thang 11" khop nham tour Fansipan)."""
        cau = re.sub(r"(?i)\b(tháng|thang)\s+(mười một|mười hai|muoi mot|muoi hai|mười|muoi|giêng|gieng|chạp|chap|một|"
                     r"mot|hai|ba|tư|tu|bốn|bon|năm|nam|sáu|sau|bảy|bay|tám|tam|chín|chin|\d{1,2})\b", " ", cau)
        return re.sub(r"(?<![\d/])\d{1,2}\s*/\s*\d{1,2}(?:\s*/\s*\d{2,4})?(?![\d/])", " ", cau)

    # ------------------------------------------------------------------ BUOC 1: noi di
    def tim(self, ph, cau, thang=None):
        """thang: thang dang chon o trang Kham pha; cau co neu thang ("thang 11") -> uu tien thang trong cau."""
        try:
            yc_ = self.hieu_cau.hieu(cau)
        except Exception:                                        # noqa: BLE001
            yc_ = None
        thang = getattr(yc_, "thang", None) or thang
        the_ = self.y_bien_nui(cau, yc_)
        dc, cach = self.diem_cosine(self.bo_thang(cau), list(self.b.cp.index), xep_lai=False)
        diem = {k: s for k, s in dc.items() if not self.b.dd[k].get("chi_di_qua_app") and k not in self.b.loai_bo}
        xep = self.kp.xep_vung(diem, n=40 if the_ else 12)
        if "bien" in the_:           # "di bien": chi vung co >= 2 diem bien (truoc: Sa Pa, Ninh Binh lot vao vi khop chu)
            xep = [x for x in xep if self.dem_the(x[0])["bien"] >= 2] or xep
        if "nui" in the_:            # "leo nui / san may / ruong bac thang": vung nui cao len truoc, giu thu tu so khop
            xep = [x for x in xep if self.vung_nui(x[0])] + [x for x in xep if not self.vung_nui(x[0])]
        ten = [MA_UNG_DUNG.get(d, d) for d in getattr(yc_, "diem_den", None) or []]
        xep = [x for x in xep if x[0] in ten] + [x for x in xep if x[0] not in ten]       # cau co ten noi -> len dau
        for v in ten:
            if v in self.b.cp.index and v not in [x[0] for x in xep]:
                ds = sorted(((s, k) for k, s in diem.items() if self.b.dd[k]["vung"] == v), reverse=True)[:3]
                xep.insert(0, (v, float(np.mean([s for s, _ in ds])) if ds else 0.0, [k for _, k in ds]))
        if thang:                                  # noi ten trong cau giu dau; con lai xep theo khi hau thang
            dau_ = [x for x in xep if x[0] in ten]
            sau_ = self.xep_theo_thang([x for x in xep if x[0] not in ten], thang, "bien" in the_)
            ds = [(x, self.tang_thang(x[0], thang, "bien" in the_)[1]["ly_do"]) for x in dau_] + \
                 [(x, [c for c, _ in ch_]) for x, ch_ in sau_]
        else:
            ds = [(x, []) for x in xep]
        ds = ds[:6]
        # AM THUC (muc 2): cau nhac an uong -> them chip SO LIEU THAT cho moi the vung (quan co nguon danh gia / quan OSM /
        # ty le cau tour nhac trai nghiem am thuc) - KHONG doi thu tu xep hang (results/tim_vung.md)
        am_thuc = bool(re.search(r"ẩm thực|đặc sản|ăn uống|món ngon|ăn ngon|quán ăn|food|am thuc|dac san|an uong",
                                 cau, re.I)) or "Ẩm thực" in (getattr(yc_, "so_thich", None) or {})
        # vung RAT KHOP (6 dau theo do khop) nhung bi day ra ngoai 6 the vi MUA BAO thang nay -> van cho nguoi dung thay
        # (kem canh bao) thay vi giau; 6 the chinh giu nguyen quy tac da danh gia (results/xep_tang_khi_hau.md)
        con = {x[0] for x, _ in ds}
        mua_bao = [] if not thang else [(x, self.tang_thang(x[0], thang)[1]["ly_do"]) for x in xep[:6]
                                         if x[0] not in con and self.tang_thang(x[0], thang)[0] == 1]
        ph.ss["kp_kq"] = dict(cau=cau, diem=diem, ds_vung=[x[0] for x, _ in ds])
        ph.nk.ghi("tim_kham_pha", cau=cau, vung=[x[0] for x, _ in ds], thang=thang)
        return dict(cau=cau, cach=cach, chi_tu_khoa="chỉ so khớp từ khóa" in cach, rut_gon="rút gọn" in cach,
                    thang=thang,
                    vung=[dict(self.the_vung(v, [], [("🔎 có " + ", ".join(self.b.dd[k]["ten"] for k in mc[:2]), "tim")]
                                             + ([(self.chip_am_thuc(v), "tt")] if am_thuc and self.chip_am_thuc(v) else [])
                                             + [(l_, "mua" if l_.startswith("⚠") else "tt") for l_ in kh_],
                                             dau=i == 0), diem=round(s, 3))
                          for i, ((v, s, mc), kh_) in enumerate(ds)],
                    am_thuc=am_thuc,
                    mua_bao=[dict(self.the_vung(v, [], [("🔎 có " + ", ".join(self.b.dd[k]["ten"] for k in mc[:2]), "tim")]
                                                + [(l_, "mua" if l_.startswith("⚠") else "tt") for l_ in kh_]),
                                  diem=round(s, 3), hang_khop=1 + [x[0] for x in xep].index(v))
                             for (v, s, mc), kh_ in mua_bao])

    def chip_am_thuc(self, v):
        """so lieu that ve an uong cua vung (khong phai diem chat luong): quan co nguon danh gia (Michelin / bao chi,
        quan_an_vn.csv) hoac so quan OSM; ty le cau tour nhac trai nghiem am thuc (xu_ly/thong_ke_am_thuc_vung.py)."""
        if not hasattr(self, "_am_thuc"):
            f = os.path.join(UNG_DUNG, "am_thuc_vung.json")
            self._am_thuc = json.load(open(f, encoding="utf-8"))["vung"] if os.path.exists(f) else {}
        b, phan = self.b, []
        n_qa = int((b.qa.vung == v).sum()) if not b.qa.empty else 0
        n_osm = int((b.qa_osm.vung == v).sum()) if not b.qa_osm.empty else 0
        if n_qa:
            phan.append(f"{n_qa} quán được Michelin / báo chí giới thiệu")
        elif n_osm:
            phan.append(f"{n_osm} quán ăn trên bản đồ OSM")
        t = (self._am_thuc.get(v) or {}).get("ty_le_am_thuc")
        if t is not None:
            phan.append(f"{100 * t:.0f}% câu mô tả tour có trải nghiệm ẩm thực")
        return ("🍜 " + " · ".join(phan)) if phan else None

    def goi_y_vung(self, ph, thang, kieu, thich, da_xem):
        ung = set(self.b.cp.index)
        bien = "Biển, đảo" in (thich or [])
        ke = []
        if self.gyv is not None and da_xem:
            goc = [v for v in da_xem if v in ung][-1:]
            if goc:
                g = goc[0]
                ds = [self.the_vung(v, thich, [(f"👥 {self.gyv.cung_den(g, v)} du khách đến {self.vung[g]} cũng đến đây",
                                                "nguoi")] + self.chip_khi_hau(ld, ch_)[:1])
                      for (v, _, ld), ch_ in self.xep_theo_thang(
                          self.gyv.xep(thang, kieu, n=6, chi_vung=ung, truoc=[g]), thang, bien)[:3]]
                ke.append(dict(khoa="da_xem", tieu_de=f"👥 Vì bạn đã xem {self.vung[g]}",
                               phu="du khách từng đến đó thường đi tiếp những nơi này", the=ds))
        if thich:
            dem = sorted(((sum(self.kp.khop_vung(v, thich)[1].values()), v) for v in ung), reverse=True)
            dem = [x for x in dem if x[0] > 0][:8]
            ds = [self.the_vung(v, thich, ch_) for (n_, v), ch_ in self.xep_theo_thang(dem, thang, bien,
                                                                                    khoa=lambda x: x[1])[:3]]
            if ds:
                ke.append(dict(khoa="so_thich", tieu_de="⭐ Nhiều điểm đúng sở thích của bạn",
                               phu="đếm theo nhãn chủ đề thật của từng địa điểm"
                                   + (f"; ưu tiên nơi tháng {thang} hợp tắm biển" if bien else ""), the=ds))
        if self.gyv is not None:
            try:
                gy = self.gyv.xep(thang, kieu, n=40, chi_vung=ung)
                if thich:
                    hop = [x for x in gy if self.kp.hop_vung(x[0], thich)]
                    gy = hop + [x for x in gy if x not in hop]
                gy = self.xep_theo_thang(gy, thang, bien)
                ke.append(dict(khoa="thang", tieu_de=f"🔥 Tháng {thang}: nơi nhiều du khách chọn"
                               + (f" – {kieu.lower()}" if kieu else ""),
                               phu="xếp hạng bằng mô hình học từ lựa chọn thật của hàng nghìn du khách theo tháng, kiểu "
                                   "chuyến đi; " + ("nơi biển đang mưa lớn / nước lạnh" if bien else "miền Trung mùa mưa bão")
                                   + " được xếp sau (khí hậu ERA5 2015–2024)",
                               the=[self.the_vung(v, thich, self.chip_khi_hau(ld, ch_)[:2], dau=i == 0)
                                    for i, ((v, _, ld), ch_) in enumerate(gy[:9])]))
            except Exception:                                    # noqa: BLE001
                pass
        return ke

    # NOI XUAT PHAT (sua 13/11/2026): truoc "cuoi tuan di dau gan Sai Gon" -> lap lich O Sai Gon. Ten vung chi dung SAU
    # "gan / quanh / xung quanh / tu / xuat phat tu / khoi hanh tu / cach" -> la noi di, khong phai diem den.
    XUAT_PHAT = r"\b(?:gan|quanh|xung quanh|lan can|tu|xuat phat tu|khoi hanh tu|cach)\s+"
    GAN_KM = 250                                     # duong chim bay giua 2 khu khach san (quy uoc: ~1 ngay xe di - ve)

    def noi_xuat_phat(self, cau, tuyen):
        from hieu_cau_ml import DIEM_TAT_CA
        t = dv_bo_dau(cau)
        ra = []
        for v in tuyen:
            ten = {dv_bo_dau(self.vung.get(v, v)).strip()} | {
                x for ma, (_, ds) in DIEM_TAT_CA.items() if MA_UNG_DUNG.get(ma, ma) == v for x in ds}
            ten = sorted((x for x in ten if len(x) >= 3), key=len, reverse=True)
            lan = [m for x in ten for m in re.finditer(r"\b" + re.escape(x) + r"\b", t)]
            # 21/11/2026: bo lan khop NAM TRONG lan khop dai hon ("hcm" trong "tp.hcm" dung sau "tp." -> truoc day
            # "tu TP.HCM di Da Nang" khong nhan TP.HCM la noi xuat phat)
            lan = [m for m in lan if not any(n.start() <= m.start() and m.end() <= n.end()
                                             and n.end() - n.start() > m.end() - m.start() for n in lan)]
            if lan and all(re.search(self.XUAT_PHAT + r"$", t[:m.start()]) for m in lan):
                ra.append(v)
        return ra

    def _tinh_thanh(self):
        """danh muc 34 tinh / thanh (lazy): ds [dict], ten_tim [(ten khong dau, tinh, ten cu hay None)] dai truoc."""
        x = self.__dict__.get("_tinh_dem")
        if x is None:
            import pandas as pd
            ds, tim = [], []
            try:
                d = pd.read_csv(F_TINH, keep_default_na=False)
            except (OSError, ValueError):
                d = pd.DataFrame()
            for r in d.to_dict("records"):
                r["ma_chon"] = f"tinh:{int(r['ma'])}"
                ds.append(r)
                tim.append((dv_bo_dau(r["ten_ngan"]).strip(), r, None))
                for cu in [c for c in str(r["ten_cu"]).split(";") if c]:
                    tim.append((dv_bo_dau(cu).strip(), r, cu))
            tim = [t for t in tim if len(t[0]) >= 3]
            tim.sort(key=lambda t: len(t[0]), reverse=True)
            x = self.__dict__["_tinh_dem"] = (ds, tim)
        return x

    def tinh_xuat_phat(self, cau):
        """"tu Bac Ninh di Da Lat", "xuat phat tu Binh Duong" (TEN CU) -> (tinh moi, ten cu hoac None) | None."""
        t = dv_bo_dau(cau)
        for ten, r, cu in self._tinh_thanh()[1]:
            for m in re.finditer(r"\b" + re.escape(ten) + r"\b", t):
                if re.search(self.XUAT_PHAT + r"$", t[:m.start()]):
                    return r, cu
        return None

    def dia_danh_la(self, cau):
        """underthesea (github.com/undertheseanlp/underthesea, Apache-2.0; NER CRF chay tren may, khong gui cau di dau):
        ten DIA DANH (LOC) trong cau ma app CHUA co vung tuong ung -> [(ten, goi_y | None)], goi_y = vung du lich gan nhat
        neu ten la 1 trong 34 tinh / thanh (ca ten cu). Thieu thu vien / loi -> []."""
        try:
            from underthesea import ner
            nhan = ner(cau[:300])
        except Exception:                                       # noqa: BLE001
            return []
        cum, dang = [], []
        for x in nhan:
            tu, nh = x[0], x[-1]
            if nh == "B-LOC" or (nh == "I-LOC" and not dang):
                if dang:
                    cum.append(" ".join(dang))
                dang = [tu]
            elif nh == "I-LOC":
                dang.append(tu)
            else:
                if dang:
                    cum.append(" ".join(dang))
                dang = []
        if dang:
            cum.append(" ".join(dang))
        biet = {dv_bo_dau(t).strip() for t in self.vung.values()}
        tinh = {t: (r, cu) for t, r, cu in self._tinh_thanh()[1]}
        ra = []
        for ten in dict.fromkeys(cum):
            k = dv_bo_dau(ten).strip()
            if not k or k in biet or len(k) < 3:
                continue
            r = tinh.get(k)
            gy = None
            if r and r[0]["vung_gan"] in self.b.cp.index:
                gy = dict(ma=r[0]["vung_gan"], ten=self.vung.get(r[0]["vung_gan"]), km=int(r[0]["km_vung"]),
                          tinh=r[0]["ten_ngan"], ten_cu=r[1])
            ra.append((ten, gy))
        return ra

    def tinh_theo_ma(self, ma_chon):
        return next((r for r in self._tinh_thanh()[0] if r["ma_chon"] == ma_chon), None)

    def goi_y_noi_gan(self, goc, thang, n=4):
        cp = self.b.cp
        la0, lo0 = float(cp.loc[goc, "khach_san_lat"]), float(cp.loc[goc, "khach_san_lon"])
        ds = []
        for v in cp.index:
            if v == goc:
                continue
            km = float(np.ravel(km_duong(la0, lo0, np.array([float(cp.loc[v, "khach_san_lat"])]),
                                         np.array([float(cp.loc[v, "khach_san_lon"])])))[0])
            if km <= self.GAN_KM:
                ds.append((v, km))
        ds.sort(key=lambda x: (self.tang_thang(x[0], thang)[0], x[1]))
        return [dict(ma=v, ten=self.vung.get(v, v), ly_do=[f"~{km:.0f} km từ {self.vung.get(goc, goc)} (đường chim bay)"]
                     + list(self.tang_thang(v, thang)[1]["ly_do"][:1]))
                for v, km in ds[:n]]

    def goi_y_noi_cau(self, thang, the_cau, n=4):
        """cau chua noi di dau ("di bien thang 11 ...") -> goi y vung hop thang + y thich bien / nui de bam chon."""
        if self.gyv is None:
            return []
        bien = the_cau.get("bien") == 2
        gy = self.gyv.xep(thang, None, n=40, chi_vung=set(self.b.cp.index))
        if the_cau.get("bien") == 2:
            gy = [x for x in gy if self.dem_the(x[0])["bien"] >= 2]
        if the_cau.get("nui") == 2:
            gy = [x for x in gy if self.vung_nui(x[0])] or gy
        ra = []
        for (v, _, ld), ch_ in self.xep_theo_thang(gy, thang, bien)[:n]:
            ra.append(dict(ma=v, ten=self.vung.get(v, v), ly_do=[c for c, _ in self.chip_khi_hau(ld, ch_)[:2]]))
        return ra

    # ------------------------------------------------------------------ BUOC 2: diem muon ghe
    def dia_diem_vung(self, ph, v, thich, da_chon, them_vung, thang, kieu):
        ke, da_hien = [], set(da_chon)

        def them_ke(khoa, tieu_de, phu, ds, chips_cua, n=4, kham_pha=None):
            ds = [k for k in ds if k not in da_hien][:n]
            ngau = None
            if kham_pha is not None and len(ds) == n:        # o cuoi = diem NGAU NHIEN ngoai danh sach (xac suat EPS_KHAM_PHA)
                ngoai = [k for k in kham_pha if k not in da_hien and k not in ds]
                if ngoai and self.rng.random() < EPS_KHAM_PHA:
                    ds[-1] = ngau = ngoai[int(self.rng.integers(len(ngoai)))]
                    xs = EPS_KHAM_PHA / len(ngoai)
            if ds:
                ke.append(dict(khoa=khoa, tieu_de=tieu_de, phu=phu, the=[
                    self.the_dia_diem(k, thich, [("🎲 khám phá thêm – chọn ngẫu nhiên để bạn biết thêm nơi khác", "xu")]
                                      if k == ngau else chips_cua(k)) for k in ds]))
                da_hien.update(ds)
                if ph.ss.get(f"kp_ghi_{khoa}") != (v, tuple(ds)):   # luot hien (1 lan / bo the) -> nhan am yeu cho mo hinh
                    for h_, k in enumerate(ds):                       # phan hoi; o ngau nhien ghi kem xac suat hien (IPS)
                        ph.nk.ghi("hien_kham_pha", ten=self.b.dd[k]["ten"], vung=v, hang=h_ + 1, khu=khoa,
                                  **(dict(ngau_nhien=1, xac_suat=round(xs, 6)) if k == ngau else {}))
                    ph.ss[f"kp_ghi_{khoa}"] = (v, tuple(ds))
        goc = [k for k in reversed(da_chon) if self.b.dd[k]["vung"] == v][:1]
        if goc:
            g = goc[0]
            lq = [(j, c) for j, _, c in self.kp.lien_quan(g, n=12, bo_qua=da_chon) if c > 0]
            c_lq = dict(lq)
            them_ke("lien_quan", f"👥 Vì bạn chọn {self.b.dd[g]['ten']}",
                    "những nơi người đến đó cũng ghé trong cùng ngày (đếm từ hàng nghìn lịch trình tour và ảnh du lịch thật)",
                    [j for j, _ in lq], lambda k: [(f"👥 {c_lq.get(k, 0)} lịch trình có cả 2 điểm", "nguoi")])
        kq_tim = ph.ss.get("kp_kq")
        if kq_tim:
            khop = sorted((k for k in kq_tim["diem"] if self.b.dd[k]["vung"] == v), key=lambda k: -kq_tim["diem"][k])
            c_ = kq_tim["cau"]
            c_ = c_ if len(c_) <= 40 else c_[:40].rsplit(" ", 1)[0] + "…"
            them_ke("khop", f"🔎 Khớp với “{c_}”", "mô tả địa điểm gần nghĩa nhất với câu bạn gõ", khop,
                    lambda k: [("🔎 khớp câu tìm", "tim")])
        if thich:
            them_ke("so_thich", "⭐ Đúng sở thích của bạn", ", ".join(thich) + " – theo nhãn chủ đề của địa điểm",
                    self.kp.theo_so_thich(v, thich, n=12, bo_qua=da_chon), lambda k: [])
        rieng = [k for k in self.kp.danh_cho_ban(ph.hs, v, n=8, bo_qua=da_chon) if ph.hs.ly_do(k)]
        them_ke("rieng", "✨ Giống những nơi bạn đã thích", "từ các lần Thích / Chọn của bạn", rieng,
                lambda k: [("✨ " + ph.hs.ly_do(k), "hop")])
        them_ke("pho_bien", f"🔥 Được ghé nhiều nhất ở {self.vung[v]}", "theo số ngày tour và số người chụp ảnh tại điểm",
                self.kp.pho_bien(v, n=40, bo_qua=da_chon),
                lambda k: [(f"🔥 có trong {int(self.b.so_tour[k])} ngày tour", "xu")] if self.b.so_tour[k] >= 1 else [],
                n=8, kham_pha=[k for k in self.b.dia_diem_vung(v) if not self.b.dd[k].get("chi_di_qua_app")])
        di_tiep = []
        if self.gyv is not None:
            try:
                di_tiep = [dict(ma=w, ten=self.vung[w], chips=[dict(chu=c, loai=l) for c, l in
                                                               [(f"👥 {self.gyv.cung_den(v, w)} du khách đến cả 2 nơi",
                                                                 "nguoi")] + self.chip_thoi_tiet(ld)[:1]])
                           for w, _, ld in self.gyv.xep(thang, kieu, n=6, chi_vung=set(self.b.cp.index), truoc=[v])
                           if w not in them_vung][:3]
            except Exception:                                    # noqa: BLE001
                pass
        return dict(vung=v, ten_vung=self.vung[v], anh_vung=self.anh_vung(v), ke=ke, di_tiep=di_tiep,
                    da_chon=[self.the_dia_diem(k, thich) for k in da_chon])

    def chon_diem(self, ph, k, chon):
        d = self.b.dd[k]
        if chon:
            ph.hs.cap_nhat("giu", k)
            ph.nk.ghi("luu", ten=d["ten"], vung=d["vung"])
        else:
            ph.hs.w[k] = ph.hs.w.get(k, 0.0) - 1.0
            if abs(ph.hs.w[k]) < 1e-9:
                ph.hs.w.pop(k)
            ph.nk.ghi("bo_luu", ten=d["ten"], vung=d["vung"])

    # ------------------------------------------------------------------ BUOC 3: thong tin chuyen di
    def uoc_tinh(self, tuyen, so_ngay, so_nguoi, ngan_sach, hang="3sao", an="trung_binh", noi_di=""):
        cp = self.b.cp.loc[tuyen]
        so_ngay, so_nguoi = int(so_ngay), int(so_nguoi)

        def o_an(h, a):
            return ((so_ngay - 1) * -(-so_nguoi // 2) * float(cp[f"ks_{h}"].mean())
                    + so_ngay * so_nguoi * float(cp[f"an_{a}"].mean()))
        uoc = o_an(hang, an)
        di_lai = 0.0
        if noi_di and noi_di in self.b.cp.index and tuyen:         # di tu nha + ve nha (cung cach lap_tuyen)
            from lap_lich_vn import di_chuyen_lien_tinh
            di_lai = sum(di_chuyen_lien_tinh(self.b, a, c, so_nguoi)["tien"]
                         for a, c in ((noi_di, tuyen[0]), (tuyen[-1], noi_di)) if a != c)
        # MUC CHI TIEU CHON NHANH (27/11/2026): 3 muc ngan sach goi y = (o + an theo hang / muc an cua muc do + ve va di
        # lai trong vung) / (1 - du phong), lam tron len 0,5 trieu. Ve / ngay / nguoi = DIEM_MOI_NGAY x gia ve trung binh
        # cac diem cua vung (ca diem mien phi); di lai trong vung DI_LAI_NGAY / ngay (cung quy tac "lap tu yeu thich").
        ve_tb = self._ve_tb_vung(tuple(tuyen))
        muc = []
        for ma, (ten, h, a, he, mo_ta) in MUC_CHI_TIEU.items():
            them = so_ngay * (DI_LAI_NGAY + so_nguoi * DIEM_MOI_NGAY * ve_tb) * he
            ns = -(-(o_an(h, a) + them + di_lai) / (1 - DU_PHONG) // 500_000) * 500_000
            muc.append(dict(ma=ma, ten=ten, hang=h, an=a, ngan_sach=float(ns), mo_ta=mo_ta))
        return dict(uoc_tinh=uoc + di_lai, o_an=uoc, di_lai=di_lai, thap=ngan_sach < uoc * 1.15 + di_lai, muc=muc)

    def _ve_tb_vung(self, tuyen):
        """gia ve trung binh 1 nguoi / diem cua cac diem tu dong xep duoc trong cac vung (diem mien phi tinh 0)."""
        luu = self.__dict__.setdefault("_ve_tb_luu", {})
        if tuyen not in luu:
            ds = [float(self.b.gia_1(k) or 0) for v in tuyen for k in self.b.dia_diem_vung(v)]
            luu[tuyen] = sum(ds) / len(ds) if ds else 0.0
        return luu[tuyen]

    def yc_so_thich(self, thich):
        from kham_pha import THE_SANG_BIEN_NUI, THE_SANG_NHOM
        st_ = {n: 1 for n in NHOM}
        for t in thich:
            for n in THE_SANG_NHOM.get(t, []):
                st_[n] = 2
        return st_, {THE_SANG_BIEN_NUI[t]: 2 for t in thich if t in THE_SANG_BIEN_NUI}

    def lap_lich(self, ph, tuyen, so_ngay, so_nguoi, ngan_sach, ngay_bd, thich, bat_buoc, hang, an, phuong_tien,
                 it_di_chuyen=False, noi_di="", nguon="kham_pha", muc="", sua_nhanh=""):
        """muc: muc chi tieu chon nhanh o buoc 3 (tiet_kiem / vua / thoai_mai, "" = tu nhap); sua_nhanh: kieu nut sua nhanh
        vua bam khi lich truoc khong du ngan sach (ngan_sach / hang / so_ngay) - chi de ghi nhat ky phan tich."""
        ngay = dt.date.fromisoformat(ngay_bd)
        st_, the = self.yc_so_thich(thich)
        yc = YeuCauVN(vung=tuyen[0], so_ngay=int(so_ngay), so_dem=int(so_ngay) - 1, so_nguoi=int(so_nguoi),
                      ngan_sach=float(ngan_sach), hang_ks=hang, muc_an=an, so_thich=st_, the=the,
                      thu_bat_dau=ngay.weekday(), thang=ngay.month, ngay_bat_dau=ngay.isoformat(),
                      bat_buoc=[int(k) for k in bat_buoc], phuong_tien=phuong_tien, it_di_chuyen=bool(it_di_chuyen),
                      noi_di=noi_di if noi_di in self.b.cp.index else "", **ph.ca_nhan_yc())
        if sua_nhanh in ("ngan_sach", "hang", "so_ngay"):
            ph.nk.ghi("sua_nhanh", kieu=sua_nhanh, nguon=nguon)
        ph.nk.lich_moi()
        ph.nk.ghi("tao_lich", nguon=nguon, tuyen=tuyen, so_ngay=int(so_ngay), so_nguoi=int(so_nguoi),
                  so_thich=thich, ngan_sach=float(ngan_sach), bat_buoc=[self.b.dd[k]["ten"] for k in bat_buoc],
                  **({"muc": muc} if muc in MUC_CHI_TIEU else {}))
        kq = self._lap(self.b, yc, tuyen)
        self._luu_lich(ph, kq, yc, tuyen, None)
        ph.lich_su, ph.hieu, ph.cau, ph.nguon_lich = [], None, None, "kham_pha"
        return self.ket_qua(ph, thich)

    def lap_tu_yeu_thich(self, ph, vung, ds_ma, so_ngay=None, so_nguoi=2, ngay_bd=None, ngan_sach=None):
        """⭐ LAP LICH TU DANH SACH YEU THICH (22/11/2026; Wanderlog "saved places -> itinerary"): cac diem yeu thich cua 1
        vung = diem BAT BUOC (toi da 20). Mac dinh: so ngay ~4 diem / ngay (1-7), 2 nguoi, di sau 7 ngay; ngan sach = o + an
        (uoc_tinh) x1,2 + ve cac diem + 400 nghin di lai / ngay, lam tron len 500 nghin. Lich hien o trang chinh nhu lich
        lap bang mot cau (cau tom tat duoi day -> "Lap lai lich lan truoc" doc lai duoc ten diem)."""
        b = self.b
        if vung not in b.cp.index:
            raise ValueError("Không có vùng này")
        ks = []
        for k in ds_ma:
            k = int(k)
            if 0 <= k < len(b.dd) and b.dd[k]["vung"] == vung and k not in ks:
                ks.append(k)
        if not ks:
            raise ValueError("Chưa có điểm yêu thích nào còn trong danh mục của vùng này")
        ks = ks[:20]
        so_ngay = int(so_ngay or min(7, max(1, -(-len(ks) // 4))))
        so_nguoi = int(so_nguoi or 2)
        ngay_bd = ngay_bd or (dt.date.today() + dt.timedelta(days=7)).isoformat()
        dt.date.fromisoformat(ngay_bd)                                    # sai dinh dang -> ValueError
        if not ngan_sach:
            u = self.uoc_tinh([vung], so_ngay, so_nguoi, 0)
            ve = sum(float(b.gia_1(k, "viet") or 0) for k in ks) * so_nguoi
            ngan_sach = -(-(u["o_an"] * 1.2 + ve + 400_000 * so_ngay) // 500_000) * 500_000
        ngan_sach = float(ngan_sach)
        lich = self.lap_lich(ph, [vung], so_ngay, so_nguoi, ngan_sach, ngay_bd, [], ks, "3sao", "trung_binh", "taxi",
                             nguon="yeu_thich")
        trieu = f"{ngan_sach / 1e6:.1f}".rstrip("0").rstrip(".").replace(".", ",")
        cau = (f"Đi {self.vung.get(vung, vung)} {so_ngay} ngày, {so_nguoi} người, tổng {trieu} triệu, nhất định ghé "
               + ", ".join(b.dd[k]["ten"] for k in ks[:10]))
        ph.cau, ph.nguon_lich = cau, "mot_cau"
        return dict(cau=cau, ngay_bd=ngay_bd, ngan_sach=ngan_sach, so_ngay=so_ngay, so_nguoi=so_nguoi, so_diem=len(ks),
                    lich=lich)

    def _luu_lich(self, ph, kq, yc, tuyen, nmv):
        ph.kq, ph.yc, ph.tuyen_lap = kq, yc, (tuyen, nmv)
        # chi diem NGUOI DUNG CHON (khong phai moi diem app ghim lai sau Bo / Doi - xem YeuCauVN.nguoi_chon)
        ph.bat_buoc_nguoi_dung = list(yc.bat_buoc if getattr(yc, "nguoi_chon", None) is None else yc.nguoi_chon)
        ph.da_chot, ph.sao = False, None
        ph.nk.ghi_lich_trinh(kq, self.b)
        if kq.get("loi"):                                # yeu cau khong lap duoc (phan tich hanh vi: ty le / sua nhanh)
            ph.nk.ghi("lich_loi", vung=getattr(yc, "vung", None), tuyen=list(tuyen or []),
                      ly_do="ngan_sach" if "Ngân sách" in str(kq["loi"]) else "khac",
                      ngan_sach=float(getattr(yc, "ngan_sach", 0) or 0), so_goi_y_sua=len(kq.get("goi_y_sua") or []))

    # ------------------------------------------------------------------ LAP LICH BANG MOT CAU (nhu tab_ai app_vn.py)
    def mot_cau(self, ph, cau, ngay_bd, moi_nguoi=None, sua=None):
        """sua: phan NGUOI DUNG DA SUA tren cac chip "Ung dung hieu la" (tuyen, so_ngay, so_nguoi, ngan_sach_tong,
        so_thich, khong_thich, nhip) -> ghi de ket qua hieu cau; ghi su kien 'sua_hieu_cau' (cau + ban may hieu + ban
        nguoi sua) = nhan dung de cai thien bo hieu cau (chi khi dong y)."""
        b, doc = self.b, self.doc_them
        yc_cau = self.hieu_cau.hieu(cau, bo_qua=doc.ten_trong_cau(cau))
        if not getattr(yc_cau, "khach_san", None):          # bo hieu cau hoc may khong tach hang phong -> tu khoa luat
            yc_cau.khach_san = _hang_tu_cau(cau)
        # HIEU SO THICH V2: ket hop theo loai cau (TEST3 doc lap: dung hoan toan 50,0 % -> 66,7 %; o cau co so thich 38,5 % ->
        # 94,9 %) + DIEM TIN CAY + BANG CHUNG tung nhom -> hien tren chip de nguoi dung thay AI hieu nhu the nao
        st_v2 = self.so_thich_v2.hieu_ket_hop(cau, yc_cau) if self.so_thich_v2 is not None else None
        if st_v2 is not None:
            yc_cau.so_thich, yc_cau.khong_thich = list(st_v2["so_thich"]), list(st_v2["khong_thich"])
        if moi_nguoi is not None:
            yc_cau.ngan_sach_moi_nguoi = bool(moi_nguoi)
        # THANG / NGAY trong cau (them 11/2026; truoc bo qua -> "di bien thang 11" lap theo ngay chon tren giao dien)
        ghi_chu = list(getattr(yc_cau, "ghi_chu", []))
        thang_cau = getattr(yc_cau, "thang", None)
        hom_nay = dt.date.today()
        m_ = re.search(r"(?<![\d/])(\d{1,2})\s*/\s*(\d{1,2})(?:\s*/\s*(\d{4}))?(?![\d/])", cau)
        ngay_cau = None
        if m_:
            try:
                nam_ = int(m_.group(3)) if m_.group(3) else hom_nay.year
                ngay_cau = dt.date(nam_, int(m_.group(2)), int(m_.group(1)))
                if ngay_cau < hom_nay and not m_.group(3):
                    ngay_cau = ngay_cau.replace(year=nam_ + 1)
            except ValueError:
                ngay_cau = None
        if ngay_cau and ngay_cau >= hom_nay and ngay_cau.isoformat() != ngay_bd:
            ngay_bd = ngay_cau.isoformat()
            ghi_chu.append(f"Câu nói ngày {ngay_cau:%d/%m/%Y} → lịch bắt đầu từ ngày đó.")
        elif thang_cau and dt.date.fromisoformat(ngay_bd).month != thang_cau:
            ngay_bd = ngay_cua_thang(thang_cau).isoformat()
            ghi_chu.append(f"Câu nói tháng {thang_cau} → lịch tính từ {dt.date.fromisoformat(ngay_bd):%d/%m/%Y} "
                           "(đổi ngày bắt đầu nếu cần).")
        ph.nk.lich_moi()
        ph.nk.ghi("nhap_cau", cau=cau, so_ngay=yc_cau.so_ngay, so_nguoi=yc_cau.so_nguoi, ngan_sach=yc_cau.ngan_sach)
        tuyen = []
        for d in getattr(yc_cau, "diem_den", []):
            v = MA_UNG_DUNG.get(d, d)
            if v in b.cp.index and v not in tuyen:
                tuyen.append(v)
        khong_ho_tro = [d for d in getattr(yc_cau, "diem_den", []) if MA_UNG_DUNG.get(d, d) not in b.cp.index]
        vung_cau = [v for v in doc.thu_tu_vung(cau) if v in b.cp.index]
        if len(vung_cau) >= len(tuyen) and set(tuyen) <= set(vung_cau):
            tuyen = vung_cau
        xuat_phat = self.noi_xuat_phat(cau, tuyen)       # "di dau gan Sai Gon", "tu Ha Noi di Sa Pa": noi do la DIEM DI
        tinh_di = dc_di = None
        if not xuat_phat:                                # tinh khong phai vung du lich ("tu Bac Ninh", ten cu "tu Binh Duong")
            x_ = self.tinh_xuat_phat(cau)
            if x_ and x_[0]["vung_gan"] in b.cp.index:
                tinh_di = x_[0]
                xuat_phat = [tinh_di["vung_gan"]]
                ghi_chu.append(f"Hiểu nơi xuất phát là {tinh_di['ten_ngan']}"
                               + (f" (tên cũ {x_[1]}, nay thuộc {tinh_di['ten_ngan']})" if x_[1] else "")
                               + f"; chặng đi / về ước lượng qua {self.vung.get(tinh_di['vung_gan'])} "
                                 f"(~{tinh_di['km_vung']} km từ trung tâm tỉnh, chưa tính đoạn nối này).")
        if xuat_phat:
            tuyen = [v for v in tuyen if v not in xuat_phat]
            if not tinh_di:
                ghi_chu.append(f"Hiểu {', '.join(self.vung.get(v, v) for v in xuat_phat)} là nơi xuất phát, không phải "
                               f"điểm đến" + (" – gợi ý nơi gần đó." if not tuyen else "."))
        if sua:
            may = dict(tuyen=list(tuyen), so_ngay=yc_cau.so_ngay, so_nguoi=yc_cau.so_nguoi,
                       ngan_sach_tong=yc_cau.ngan_sach_tong, so_thich=list(yc_cau.so_thich),
                       khong_thich=list(yc_cau.khong_thich), nhip=yc_cau.nhip,
                       it_di_chuyen=bool(getattr(yc_cau, "it_di_chuyen", False)),
                       hang_ks=HANG_TU_CAU.get(getattr(yc_cau, "khach_san", None) or ""))
            if sua.get("tuyen") is not None:
                tuyen = [v for v in dict.fromkeys(sua["tuyen"]) if v in b.cp.index]
                khong_ho_tro = []
            if sua.get("so_ngay"):
                yc_cau.so_ngay, yc_cau.so_dem = int(sua["so_ngay"]), max(0, int(sua["so_ngay"]) - 1)
            if sua.get("so_nguoi"):
                yc_cau.so_nguoi = int(sua["so_nguoi"])
            if sua.get("ngan_sach_tong"):
                yc_cau.ngan_sach, yc_cau.ngan_sach_moi_nguoi = int(float(sua["ngan_sach_tong"])), False
            for k in ("so_thich", "khong_thich"):
                if sua.get(k) is not None:
                    setattr(yc_cau, k, [t for t in sua[k] if t in NHOM_TU_SO_THICH])
            if sua.get("nhip") in ("Thong thả", "Vừa phải", "Dày đặc"):
                yc_cau.nhip = sua["nhip"]
            if sua.get("it_di_chuyen") is not None:
                yc_cau.it_di_chuyen = bool(sua["it_di_chuyen"])
            if sua.get("noi_di") is not None:                  # "" = nguoi dung bo noi di; "tinh:<ma>" = 1 trong 34 tinh
                nd_ = str(sua["noi_di"])                       # "toa_do:lat,lon|nhan" = dia chi chon tu Photon
                tinh_di = self.tinh_theo_ma(nd_) if nd_.startswith("tinh:") else None
                m_ = re.fullmatch(r"toa_do:(-?\d{1,2}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)\|(.{1,160})", nd_, re.S)
                if m_:
                    from tim_dia_chi import vung_gan_nhat
                    g_ = vung_gan_nhat(b.cp, float(m_.group(1)), float(m_.group(2)))
                    if g_:
                        dc_di = dict(ma=nd_, nhan=m_.group(3).strip(), vung=g_[0], km=round(g_[1]))
                        ghi_chu.append(f"Đi từ {dc_di['nhan']}: chặng đi / về ước lượng qua {self.vung.get(g_[0], g_[0])} "
                                       f"(~{dc_di['km']} km từ địa chỉ của bạn, chưa tính đoạn nối này).")
                xuat_phat = ([dc_di["vung"]] if dc_di else
                             [tinh_di["vung_gan"]] if tinh_di and tinh_di["vung_gan"] in b.cp.index else
                             [nd_] if nd_ in b.cp.index else [])
            if sua.get("hang_ks") in HANG_KS:                  # chip "Khach san"
                yc_cau.khach_san = next(k for k, v in HANG_TU_CAU.items() if v == sua["hang_ks"])
            # nguoi dung da dien qua chip -> chi con hoi nhung gi van thieu
            yc_cau.hoi_lai = ([] if yc_cau.so_ngay else ["Bạn đi mấy ngày?"]) + \
                             ([] if yc_cau.ngan_sach else ["Ngân sách khoảng bao nhiêu?"])
            if sua.get("sua_nhanh") in ("ngan_sach", "hang", "so_ngay"):     # nut sua nhanh khi ngan sach khong du
                ph.nk.ghi("sua_nhanh", kieu=sua["sua_nhanh"], nguon="mot_cau")
            elif sua.get("muc") in MUC_CHI_TIEU:                             # bam muc chi tieu goi y (cau chua neu tien)
                ph.nk.ghi("chon_muc", muc=sua["muc"], nguon="mot_cau")
            else:
                ph.nk.ghi("sua_hieu_cau", cau=cau, may_hieu=may,
                          nguoi_sua={k: v for k, v in sua.items() if v is not None})
        bb, tr = doc.dia_diem(cau)
        for k in bb:
            if b.dd[k]["vung"] not in tuyen and tuyen:
                tuyen.append(b.dd[k]["vung"])
        pt = doc.phuong_tien(cau)
        # (03/12/2026) "phuot / tu chay / di xe may tu X" -> xe may cua minh chay lien tinh (tien xang, khong thue xe)
        from sua_bang_cau import bo_dau as _bd
        cau_bd = " " + _bd(cau) + " "
        xm_tu_chay = pt == "xe_may" and bool(re.search(
            r"\b(phuot|tu chay|chay xe may|xe may (cua minh|cua nha|nha|rieng)|(bang|di) xe may tu|tu .{2,25} bang xe may)\b",
            cau_bd))
        if xm_tu_chay:
            ghi_chu.append("Hiểu là tự chạy xe máy của mình: chặng giữa các tỉnh tính tiền xăng, không tính thuê xe.")
        xe_lan_ = " xe lan " in cau_bd                   # (04/12/2026) di xe lan -> uu tien diem de tiep can
        if xe_lan_:
            ghi_chu.append("Hiểu là có người đi xe lăn: ưu tiên điểm dễ tiếp cận, tránh điểm nhiều bậc thang "
                           "(dữ liệu xe lăn còn ít – xem cảnh báo trong lịch).")
        from doc_cau_them import tre_em
        te, tn = tre_em(cau)
        the_cau = {}
        for t_, ls_ in getattr(yc_cau, "the", {}).items():
            if t_ != "chung":
                the_cau[t_] = 0 if "KTHICH" in ls_ and "THICH" not in ls_ else 2 if "THICH" in ls_ else 1
        # NOI DI (21/11/2026): "tu Ha Noi di Da Nang" -> tinh chang di + ve vao ngan sach (chi khi con diem den khac)
        noi_di_ = next((v for v in xuat_phat if v not in tuyen), "") if tuyen else ""
        hang_ = HANG_TU_CAU.get(getattr(yc_cau, "khach_san", None) or "", "3sao")
        dia_danh_la = self.dia_danh_la(cau) if not tuyen else []    # NER: noi den app chua co -> noi ro + goi y gan nhat
        for ten_la, gy in dia_danh_la:
            ghi_chu.append(f"Ứng dụng chưa có lịch cho {ten_la}" + (
                f" ({'tên cũ, nay thuộc ' if gy['ten_cu'] else 'tỉnh '}{gy['tinh']}) – vùng du lịch gần nhất là {gy['ten']} "
                f"(~{gy['km']} km), bạn có thể chọn vùng này." if gy else "."))
        thieu = list(yc_cau.hoi_lai) if tuyen else ["Bạn muốn đi đâu?"] + [h for h in yc_cau.hoi_lai
                                                                            if "thành phố" not in h]
        hieu = dict(diem_den=[self.vung.get(v, v) for v in tuyen], tuyen=list(tuyen), so_ngay=yc_cau.so_ngay, so_dem=yc_cau.so_dem,
                    so_nguoi=yc_cau.so_nguoi, ngan_sach=yc_cau.ngan_sach, ngan_sach_tong=yc_cau.ngan_sach_tong,
                    moi_nguoi=bool(yc_cau.ngan_sach_moi_nguoi), so_thich=list(yc_cau.so_thich),
                    khong_thich=list(yc_cau.khong_thich), nhip=yc_cau.nhip,
                    it_di_chuyen=bool(getattr(yc_cau, "it_di_chuyen", False)),
                    phuong_tien=TEN_PHUONG_TIEN.get(pt) if pt else None, tre_em=te, tre_nho=tn,
                    phai_ghe=[b.dd[k]["ten"] for k in bb], tranh=[b.dd[k]["ten"] for k in tr],
                    noi_di=(dict(ma=dc_di["ma"], ten=f"{dc_di['nhan']} (qua {self.vung.get(noi_di_, noi_di_)})",
                                 vung=noi_di_, dia_chi=dc_di["nhan"]) if dc_di and noi_di_ == dc_di["vung"] else
                            dict(ma=tinh_di["ma_chon"], ten=f"{tinh_di['ten_ngan']} (qua {self.vung.get(noi_di_, noi_di_)})",
                                 vung=noi_di_, tinh=tinh_di["ten_ngan"])
                            if tinh_di and noi_di_ == tinh_di["vung_gan"] else
                            dict(ma=noi_di_, ten=self.vung.get(noi_di_, noi_di_)) if noi_di_ else None),
                    hang_ks=dict(ma=hang_, ten=HANG_KS[hang_], tu_cau=bool(getattr(yc_cau, "khach_san", None))),
                    khong_ho_tro=khong_ho_tro, thieu=thieu,
                    so_thich_ai=None if st_v2 is None else dict(
                        loai_cau={"chuyen_di": "câu mô tả chuyến đi", "tu_do": "câu hỏi tự do"}[st_v2["loai_cau"]],
                        # nhom chi den tu mo hinh hoc may (cau chuyen di) -> khong co diem v2: hien "theo mo hinh" thay vi 0 %
                        tin_cay={g: (st_v2["tin_cay"][g] if st_v2["tin_cay"][g] > 0 else None) for g in st_v2["so_thich"]},
                        bang_chung={g: b_[:3] for g, b_ in st_v2["bang_chung"].items()
                                    if g in st_v2["so_thich"] or g in st_v2["khong_thich"]},
                        thu_tuc=bool(st_v2["thu_tuc"])))
        thang_lich = dt.date.fromisoformat(ngay_bd).month
        if tuyen and (the_cau.get("bien") == 2 or ("bien" in self.y_bien_nui(cau, yc_cau) and the_cau.get("bien") != 0)):       # thich bien nhung noi da chon thang nay mua bao / nuoc lanh
            xau_ = [(v, self.b.danh_gia_thang(v, thang_lich)) for v in tuyen]
            xau_ = [(v, d_) for v, d_ in xau_ if d_["bien"] in ("dong", "lanh")]
            if xau_:
                try:
                    thay_ = [x["ten"] for x in self.goi_y_noi_cau(thang_lich, {"bien": 2}, n=6)
                             if x["ma"] not in tuyen and self.tang_thang(x["ma"], thang_lich, True)[0] == 0][:3]
                except Exception:                    # noqa: BLE001
                    thay_ = []
                for v, d_ in xau_:
                    ghi_chu.append(f"{self.vung.get(v, v)}: {d_['ly_do'][0].lstrip('⚠🌊 ')}"
                                   + ("; lịch đã giảm ưu tiên bãi biển, đảo" if d_["bien"] == "dong" else "")
                                   + (f". Nơi hợp tắm biển tháng {thang_lich}: {', '.join(thay_)}." if thay_ else "."))
        hieu.update(thang=thang_cau, ngay_bd=ngay_bd, ghi_chu=ghi_chu)
        if tuyen and yc_cau.so_ngay and not yc_cau.ngan_sach:
            # CAU CHUA NEU TIEN (01/12/2026): goi y san 3 muc chi tieu (nhu buoc 3 Kham pha) -> bam la lap lich ngay
            try:
                hieu["muc_goi_y"] = self.uoc_tinh(tuyen, int(yc_cau.so_ngay), int(yc_cau.so_nguoi or 2), 0,
                                                  noi_di=noi_di_ or "")["muc"]
            except (KeyError, ValueError):
                pass
        if thieu:
            if not tuyen and xuat_phat:              # "di dau gan X" -> noi gan X, hop thang
                hieu["goi_y_noi"] = self.goi_y_noi_gan(xuat_phat[0], thang_lich)
            elif not tuyen:                          # chua noi di dau -> goi y noi hop thang + y thich (bam de chon)
                try:
                    hieu["goi_y_noi"] = self.goi_y_noi_cau(thang_lich, {**{t_: 2 for t_ in self.y_bien_nui(cau, yc_cau)},
                                                                        **the_cau})
                except Exception:                    # noqa: BLE001
                    hieu["goi_y_noi"] = []
            return dict(hieu=sach(hieu), lich=None)
        st_c = {n: 1 for n in NHOM}
        chi_the = lambda l_: (bool(the_cau) and all(t_ != "chung" for t_, ls_ in getattr(yc_cau, "the", {}).items()  # noqa
                                                     if l_ in ls_))
        for g in yc_cau.so_thich:
            if g == "Thiên nhiên & cảnh quan" and chi_the("THICH"):
                continue
            for n in NHOM_TU_SO_THICH.get(g, []):
                st_c[n] = 2
        for g in yc_cau.khong_thich:
            if g == "Thiên nhiên & cảnh quan" and chi_the("KTHICH"):
                continue
            for n in NHOM_TU_SO_THICH.get(g, []):
                st_c[n] = 0
        so_ngay = max(int(yc_cau.so_ngay), len(tuyen))
        dc, cach = self.diem_cosine(cau, tuyen)
        ngay = dt.date.fromisoformat(ngay_bd)
        yc = YeuCauVN(vung=tuyen[0], so_ngay=so_ngay, so_dem=int(yc_cau.so_dem or so_ngay - 1),
                      so_nguoi=int(yc_cau.so_nguoi), ngan_sach=float(yc_cau.ngan_sach_tong), so_thich=st_c,
                      thu_bat_dau=ngay.weekday(), thang=ngay.month, ngay_bat_dau=ngay.isoformat(),
                      toi_da_diem={"Thong thả": 3, "Vừa phải": 4, "Dày đặc": 6}.get(yc_cau.nhip, 4), diem_cau=dc,
                      phuong_tien=pt or "taxi", bat_buoc=list(bb), tranh=list(tr), the=the_cau,
                      am_thuc="Ẩm thực" in yc_cau.so_thich, thong_tha=yc_cau.nhip == "Thong thả",
                      it_di_chuyen=bool(getattr(yc_cau, "it_di_chuyen", False)),
                      so_tre_em=te, so_tre_nho=tn, noi_di=noi_di_, hang_ks=hang_, xe_may_tu_chay=xm_tu_chay, xe_lan=xe_lan_,
                      **ph.ca_nhan_yc(),
                      **({"muc_an": sua["muc_an"]} if sua and sua.get("muc_an") in MUC_AN else {}))
        kq = self._lap(b, yc, tuyen)
        self._luu_lich(ph, kq, yc, tuyen, None)
        hieu["khop_nhat"] = [dict(ten=b.dd[k]["ten"], diem=round(s, 2))
                             for k, s in sorted(dc.items(), key=lambda x: -x[1])[:5]]
        hieu["cach"] = cach
        ph.lich_su, ph.hieu, ph.cau, ph.nguon_lich = [], sach(hieu), cau, "mot_cau"
        return dict(hieu=sach(hieu), lich=self.ket_qua(ph, []))

    # ------------------------------------------------------------------ THICH / DOI / BO / THEM (nhu app_vn.py)
    @staticmethod
    def ly_do_khong_xep(kq, ten):
        """gom LY DO tung ngay (bat_buoc_bi_bo cua bo lap lich) cua 1 diem khong xep duoc -> 'ngày 1: ...; ngày 2: ...'
        (cung ly do o nhieu ngay -> gop 'ngày 1, 2: ...')."""
        gom = {}
        for i, n_ in enumerate((kq or {}).get("ngay") or []):
            l_ = (n_.get("bat_buoc_bi_bo") or {}).get(ten)
            if l_:
                gom.setdefault(l_, []).append(str(i + 1))
        return "; ".join(f"ngày {', '.join(d)}: {l_}" for l_, d in gom.items())

    def _chon_them(self, ph, ma, chon, thich, luu=True):
        """Ap dung phuong an nguoi dung chon trong hop "Them diem nay se vuot ngan sach" (07/12/2026):
        chon = 'xep_lai' (giu diem moi + diem nguoi dung chon, bo lap lich bo / thay diem khac cho vua ngan sach),
        'ha_muc' (giu cac diem, ha khach san + an uong 1 bac cho vua ngan sach)
        hoac 'vuot' (giu nguyen cac diem, chap nhan vuot). Phuong an da tinh san o hanh_dong(hoi_vuot=True)."""
        b = self.b
        cx = getattr(ph, "cho_them", None)
        if not cx or cx["ma"] != ma or cx["kq_cu"] is not ph.kq or not cx.get(chon):
            raise ValueError("Phương án này đã hết hạn vì lịch vừa thay đổi – hãy bấm thêm điểm lại")
        kq_moi, yc_moi, vuot = cx[chon]
        ph.cho_them = None
        ten = b.dd[ma]["ten"]
        if luu:
            self._ghi_lich_su(ph, "thêm " + ten)
        self._luu_lich(ph, kq_moi, yc_moi, *cx["tuyen"])
        moi = {x["ma"]: i for i, n_ in enumerate(kq_moi["ngay"]) for x in n_["lich"] if x.get("loai_nut") == "dia_danh"}
        mat = [b.dd[k]["ten"] for k in cx["cu"] if k not in moi]
        vao = [b.dd[k]["ten"] for k in moi if k not in cx["cu"] and k != ma]
        tb = (f"Đã thêm {ten} vào ngày {moi[ma] + 1}" + (f"; bỏ bớt: {', '.join(mat)}" if mat else "")
              + (f"; thay bằng: {', '.join(vao)}" if vao else ""))
        if chon == "xep_lai":
            tb += " – lịch vẫn trong ngân sách."
        elif chon == "ha_muc":
            ha = cx.get("ha") or {}
            doi = (([f"khách sạn {HANG_KS[ha['hang_ks']]}"] if "hang_ks" in ha else [])
                   + ([f"ăn {MUC_AN[ha['muc_an']].lower()}"] if "muc_an" in ha else []))
            tb += f" – đổi sang {', '.join(doi)} nên lịch vẫn trong ngân sách."
        else:
            tb += (f" – bạn chọn vượt ngân sách khoảng {_so_tien(vuot)}." if vuot and vuot > 0
                   else " – dùng thêm phần tiền dự phòng của chuyến.")
        return dict(thong_bao=tb, lich=self.ket_qua(ph, thich))

    def _de_xuat_them(self, ph, ma, yc_moi, y_v, kq_v, nd, cu_ds, tuyen, luu, dat):
        """Diem nguoi dung bam them KHONG xep duoc ma van giu du cac diem dang co -> tinh san cac phuong an, CHUA doi lich:
          xep_lai: chi bat buoc diem nguoi dung da chon + diem moi -> bo lap lich tu bo / thay diem khac (trong ngan sach);
          ha_muc:  (chi khi thieu TIEN) giu cac diem, ha khach san + an uong 1 bac cho vua ngan sach;
          vuot:    (chi khi thieu TIEN) cho diem moi vuot ngan sach (kq_v - cach cu cua cau "thêm X").
        van_de = 'tien' (thieu tien) | 'gio' (du tien, chi thieu gio trong ngay -> chi hoi bo bot diem khac).
        Tra 'xac_nhan' de giao dien hoi; phuong an luu o ph.cho_them, ap dung bang hanh_dong(chon=...)."""
        b = self.b
        ten = b.dd[ma]["ten"]
        ns = float(yc_moi.ngan_sach)
        # (07/12/2026) phuong an hop le = giu DU diem nguoi dung chon dang co trong lich + diem moi (bo lap lich coi
        # "bat buoc" la mem khi thieu tien -> truoc day "Hạ mức" co the lang le bo diem nguoi dung chon)
        giu = [k for k in dict.fromkeys(nd) if k in cu_ds or k == ma]
        ok = lambda kq_: not kq_.get("loi") and all(k in dat(kq_) for k in giu)  # noqa: E731
        vns = [k for k in (getattr(yc_moi, "vuot_ngan_sach", None) or []) if k in nd and k != ma]
        y_a = dataclasses.replace(yc_moi, bat_buoc=list(dict.fromkeys(nd)), vuot_ngan_sach=vns)
        kq_a = self._lap(b, y_a, *tuyen)
        ok_a, ok_v = ok(kq_a), ok(kq_v)
        vuot = float(kq_v.get("tong", 0)) - ns if ok_v else None
        if ok_v and vuot <= 0:                           # du tien, chi thieu gio: phuong an "vuot" thuc ra nam trong
            if not ok_a:                                 # ngan sach -> dung lam phuong an xep lai, khong hoi vuot
                y_a, kq_a, ok_a = y_v, kq_v, True
            ok_v = False
        tien = ok_v                                      # thieu tien = chi xep duoc khi vuot ngan sach
        # ha_muc: chi phi co dinh (khach san + an) chiem phan lon ngan sach -> bo diem thuong khong du tien cho diem xa /
        # dat; ha 1 bac moi du. Thu giu du diem truoc, khong duoc thi chi giu diem nguoi dung chon.
        ha, ok_h, kq_h, y_h = {}, False, None, None
        hk, ma_ = list(HANG_KS), list(MUC_AN)
        if tien and yc_moi.hang_ks in hk and hk.index(yc_moi.hang_ks) > 0:
            ha["hang_ks"] = hk[hk.index(yc_moi.hang_ks) - 1]
        if tien and yc_moi.muc_an in ma_ and ma_.index(yc_moi.muc_an) > 0:
            ha["muc_an"] = ma_[ma_.index(yc_moi.muc_an) - 1]
        if ha:
            for y0 in (yc_moi, y_a):
                y_h = dataclasses.replace(y0, **ha)
                kq_h = self._lap(b, y_h, *tuyen)
                if ok(kq_h) and float(kq_h.get("tong", 0)) <= ns + 1:
                    ok_h = True
                    break
        if luu and ph.lich_su:
            ph.lich_su.pop()                             # lich chua doi -> bo buoc hoan tac vua ghi
        if not ok_a and not ok_v and not ok_h:
            ly = self.ly_do_khong_xep(kq_v if not kq_v.get("loi") else kq_a, ten)
            return dict(thong_bao=f"Không xếp được {ten} vào lịch – giữ lịch cũ. Lý do: "
                        + (ly or "không còn khung giờ phù hợp trong các ngày của chuyến") + ".", lich=None)
        cu = set(cu_ds)
        ph.cho_them = dict(ma=ma, kq_cu=ph.kq, cu=cu, tuyen=tuyen, ha=ha,
                           xep_lai=(kq_a, y_a, None) if ok_a else None, vuot=(kq_v, y_v, vuot) if ok_v else None,
                           ha_muc=(kq_h, y_h, None) if ok_h else None)
        bo_ = lambda kq_: [b.dd[k]["ten"] for k in dict.fromkeys(cu_ds) if k not in dat(kq_)]  # noqa: E731
        them_ = lambda kq_: [b.dd[k]["ten"] for k in dat(kq_) if k not in cu and k != ma]  # noqa: E731
        doi_muc = (([f"khách sạn {HANG_KS[yc_moi.hang_ks]} → {HANG_KS[ha['hang_ks']]}"] if "hang_ks" in ha else [])
                   + ([f"ăn {MUC_AN[yc_moi.muc_an].lower()} → {MUC_AN[ha['muc_an']].lower()}"] if "muc_an" in ha else []))
        xn = dict(ma=ma, ten=ten, ngan_sach=ns, tong_cu=float(ph.kq.get("tong", 0)), van_de="tien" if tien else "gio",
                  tien_toi=float(b.tien_toi_diem(ma, y_v)),
                  xep_lai=dict(tong=float(kq_a.get("tong", 0)), ngay=dat(kq_a)[ma] + 1, bo=bo_(kq_a),
                               them=them_(kq_a)) if ok_a else None,
                  ly_do_xep_lai=None if ok_a else (
                      self.ly_do_khong_xep(kq_a, ten) or "kể cả bỏ bớt các điểm khác, tiền đi lại và vé tới điểm này "
                                                         "vẫn vượt mức chi của chuyến"),
                  vuot=dict(tong=float(kq_v.get("tong", 0)), vuot=vuot, ngay=dat(kq_v)[ma] + 1, bo=bo_(kq_v),
                            them=them_(kq_v)) if ok_v else None,
                  ha_muc=dict(tong=float(kq_h.get("tong", 0)), ngay=dat(kq_h)[ma] + 1, doi=doi_muc, bo=bo_(kq_h),
                              them=them_(kq_h)) if ok_h else None)
        return dict(thong_bao=None, lich=None, xac_nhan=xn)

    def hanh_dong(self, ph, loai, ma, i_ngay=0, thich=(), luu=True, hoi_vuot=False, chon=None, bo_bot=True):
        """luu = False khi goi tu sua_bang_cau (cau sua da ghi 1 buoc hoan tac cho ca cau).
        hoi_vuot = True (nut "Thêm vào lịch" tren giao dien): diem them KHONG vua ngan sach -> KHONG tu cho vuot ma tra
        'xac_nhan' gom 2 phuong an (xep lai trong ngan sach / chap nhan vuot) de nguoi dung chon; chon = ten phuong an.
        Cau "thêm X" (sua_bang_cau, tro ly AI) giu cach cu: cho vuot + bao ly do."""
        b = self.b
        if ph.kq is None:
            raise ValueError("Chưa có lịch trình")
        if loai == "them" and chon in ("xep_lai", "ha_muc", "vuot"):
            return self._chon_them(ph, ma, chon, thich, luu)
        if loai == "giu":
            ph.nk.ghi("giu", ten=b.dd[ma]["ten"], vung=b.dd[ma]["vung"], ngay=i_ngay)
            ph.hs.cap_nhat("giu", ma)
            return dict(thong_bao=f"Đã ghi nhận bạn thích {b.dd[ma]['ten']} – lần lập lịch sau sẽ ưu tiên điểm giống vậy",
                        lich=None)
        if luu:
            self._ghi_lich_su(ph, {"doi": "đổi", "bo": "bỏ", "them": "thêm"}.get(loai, loai) + " " + b.dd[ma]["ten"])
        kq_cu, yc_cu = ph.kq, ph.yc
        nd = [k for k in ph.bat_buoc_nguoi_dung if k != ma] + ([ma] if loai == "them" else [])   # diem nguoi dung chon
        ph.nk.ghi(loai, ten=b.dd[ma]["ten"], vung=b.dd[ma]["vung"], ngay=i_ngay)
        ph.hs.cap_nhat("giu" if loai == "them" else loai, ma)
        thay = b.goi_y_thay_the(kq_cu, i_ngay, ma, yc_cu) if loai == "doi" else []
        cu_ds = [x["ma"] for n_ in kq_cu["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
        if loai == "them":
            he = ph.hs.he_so()
            ung = [k for k in cu_ds if b.dd[k]["vung"] == b.dd[ma]["vung"] and ph.hs.w.get(k, 0) <= 0
                   and k not in ph.bat_buoc_nguoi_dung]
            khu = b.khu_o(b.dd[ma]["vung"])
            if khu and any(b.khu_cua(khu, k) == b.khu_cua(khu, ma) for k in ung):
                ung = [k for k in ung if b.khu_cua(khu, k) == b.khu_cua(khu, ma)]
            bo = min(ung, key=lambda k: (he.get(k, 1.0), b.so_tour[k])) if ung else None
            # (07/12/2026) diem tung bi "Bỏ" nam trong tranh -> them lai phai go khoi tranh (truoc: khong bao gio xep lai duoc)
            yc_moi = dataclasses.replace(yc_cu, bat_buoc=[k for k in dict.fromkeys(list(yc_cu.bat_buoc) + cu_ds)
                                                          if k != bo] + [ma], nguoi_chon=nd,
                                         tranh=[k for k in yc_cu.tranh if k != ma], **ph.ca_nhan_yc())
        else:
            giu = [k for k in dict.fromkeys(list(yc_cu.bat_buoc) + cu_ds) if k != ma]
            yc_moi = dataclasses.replace(yc_cu, tranh=list(yc_cu.tranh) + [ma], bat_buoc=giu, nguoi_chon=nd,
                                         **ph.ca_nhan_yc())
        tuyen_l, nmv = ph.tuyen_lap or ([yc_cu.vung], None)
        dat = lambda kq_: {x["ma"]: i for i, n_ in enumerate(kq_["ngay"]) for x in n_["lich"]  # noqa: E731
                           if x.get("loai_nut") == "dia_danh"}
        kq_moi, thay_duoc = None, None
        for k_, _ in thay:
            y_ = dataclasses.replace(yc_moi, bat_buoc=list(yc_moi.bat_buoc) + [k_])
            kq_ = self._lap(b, y_, tuyen_l, nmv)
            if k_ in dat(kq_):
                kq_moi, yc_moi, thay_duoc = kq_, y_, k_
                break
        if kq_moi is None:
            kq_moi = self._lap(b, yc_moi, tuyen_l, nmv)
        vuot, kq_v = None, None
        giu = [k for k in dict.fromkeys(nd) if k in cu_ds or k == ma]     # diem nguoi dung chon dang co + diem moi
        du = lambda kq_: not kq_.get("loi") and all(k in dat(kq_) for k in giu)  # noqa: E731
        mat_nd = [k for k in giu if k != ma and k not in dat(kq_moi)]     # diem nguoi dung chon ma lan thu dau lam mat
        if loai == "them" and not du(kq_moi) and not hoi_vuot and bo_bot:
            # (07/12/2026) cau "thêm X" (tro ly): giu du diem cu lam mat diem nguoi dung chon -> thu xep lai TRONG ngan
            # sach, chi giu cung diem nguoi dung chon (app tu bo / thay diem khac) truoc khi cho vuot
            y_a = dataclasses.replace(yc_moi, bat_buoc=list(dict.fromkeys(nd)))
            kq_a = self._lap(b, y_a, tuyen_l, nmv)
            if du(kq_a):
                kq_moi, yc_moi = kq_a, y_a
        if loai == "them" and not du(kq_moi):
            # NGUOI DUNG CHU DONG THEM nhung khong vua tien ngay (vd Thac Ban Gioc cach TP Cao Bang 86 km: taxi khu hoi
            # ~2,5 trieu > tran ngay ~0,8 trieu) -> lap lai CHO VUOT ngan sach dung bang tien toi diem do, bao ro so vuot
            # (23/11/2026; truoc: "Không xếp được ..." va tro ly tu doan ly do sai)
            # them KHONG thay cho diem nao (da cho vuot tien thi giu ca diem yeu nhat vua bi bot ra o lan thu dau)
            y_v = dataclasses.replace(yc_moi, bat_buoc=list(dict.fromkeys(
                list(yc_moi.bat_buoc) + ([bo] if loai == "them" and bo is not None else []))), vuot_ngan_sach=list(
                dict.fromkeys([k for k in (getattr(yc_moi, "vuot_ngan_sach", None) or []) if k in nd] + [ma] + mat_nd)))
            kq_v = self._lap(b, y_v, tuyen_l, nmv)
            if bo_bot and not du(kq_v) and len(set(y_v.bat_buoc) - set(nd)):
                # (07/12/2026) giu DU diem cu thi khong du GIO -> cho bo bot diem KHONG do nguoi dung chon
                y_v2 = dataclasses.replace(y_v, bat_buoc=list(dict.fromkeys(nd)))
                kq_v2 = self._lap(b, y_v2, tuyen_l, nmv)
                if du(kq_v2) or (ma in dat(kq_v2) and not kq_v2.get("loi") and ma not in dat(kq_v)):
                    y_v, kq_v = y_v2, kq_v2
            if hoi_vuot:
                return self._de_xuat_them(ph, ma, yc_moi, y_v, kq_v, nd, cu_ds, (tuyen_l, nmv), luu, dat)
            if not kq_v.get("loi") and ma in dat(kq_v):
                kq_moi, yc_moi = kq_v, y_v
                vuot = max(0.0, float(kq_v.get("tong", 0)) - float(y_v.ngan_sach))
        cu, moi = set(cu_ds), dat(kq_moi)
        vao = [b.dd[k]["ten"] for k in moi if k not in cu and k != ma]
        if loai == "them" and ma not in moi:
            ly = self.ly_do_khong_xep(kq_v if kq_v and not kq_v.get("loi") else kq_moi, b.dd[ma]["ten"])
            tb = (f"Không xếp được {b.dd[ma]['ten']} vào lịch – giữ lịch cũ. Lý do: "
                  + (ly or "không còn khung giờ phù hợp trong các ngày của chuyến") + ".")
            if luu and ph.lich_su:
                ph.lich_su.pop()                         # lich khong doi -> bo buoc hoan tac vua ghi
            return dict(thong_bao=tb, lich=self.ket_qua(ph, thich))
        self._luu_lich(ph, kq_moi, yc_moi, tuyen_l, nmv)
        if loai == "them":
            mat = [b.dd[k]["ten"] for k in cu - set(moi)]
            tb = f"Đã thêm {b.dd[ma]['ten']} vào ngày {moi[ma] + 1}" + (f"; thay cho: {', '.join(mat)}" if mat else "")
            giu_lai = [b.dd[k]["ten"] for k in mat_nd if k in moi]
            if vuot is not None and vuot > 0 and giu_lai:
                # (07/12/2026) vuot de GIU diem ban da chon (vd vua them qua hop "Hạ mức") -> noi dung ly do
                tb += (f" – để giữ cả {', '.join(giu_lai)} bạn đã chọn, lịch VƯỢT ngân sách khoảng {_so_tien(vuot)}. "
                       "Muốn vừa ngân sách: bỏ bớt điểm khác, hạ mức khách sạn hoặc bấm Hoàn tác.")
            elif vuot is not None:
                tb += (f" – điểm xa / đắt hơn mức chi một ngày nên lịch VƯỢT ngân sách khoảng {_so_tien(vuot)}"
                       if vuot > 0 else " – dùng thêm phần tiền dự phòng của chuyến")
                tb += (f" (đi lại + vé tới điểm này ước tính {_so_tien(b.tien_toi_diem(ma, yc_moi))}). Muốn rẻ hơn: "
                       "đi xe máy / xe khách / tour ghép, hoặc bỏ bớt điểm khác.")
        elif thay_duoc is not None:
            tb = f"Đã đổi {b.dd[ma]['ten']} → {b.dd[thay_duoc]['ten']} (điểm du khách hay ghé tiếp)"
        else:
            tb = (("Đã đổi " if loai == "doi" else "Đã bỏ ") + b.dd[ma]["ten"] +
                  (f" → {', '.join(vao)}" if vao else " (không có điểm thay vừa khung giờ – ngày đó nhẹ hơn)"))
        return dict(thong_bao=tb, lich=self.ket_qua(ph, thich))

    # ------------------------------------------------------------------ CHINH LICH BANG CAU (sua_bang_cau.py, muc 4)
    def sua_bang_cau(self, ph, cau, ap_dung=False):
        """ap_dung = False: chi tra 'App hieu la...' (thao tac + ve khong hieu); True: thuc hien lan luot."""
        import re as _re
        import sua_bang_cau as sbc
        b = self.b
        if ph.kq is None:
            raise ValueError("Chưa có lịch trình")
        tuyen = list((ph.tuyen_lap or ([ph.yc.vung], None))[0])
        lich_diem = [(x["ma"], b.dd[x["ma"]]["ten"], i, b.dd[x["ma"]]["nhom"], x["ma"] in ph.bat_buoc_nguoi_dung)
                     for i, n in enumerate(ph.kq["ngay"]) for x in n["lich"] if x.get("loai_nut") == "dia_danh"]
        bo_tu = "|".join(m for m, _ in sbc.DONG_TU)

        def tim_vung(ve):
            q = sbc.bo_dau(ve)
            q = _re.sub(bo_tu, " ", q)
            q = _re.sub(r"\b(vao|o|ngay (thu )?\w+|nua|nhe|voi|giup|minh|toi|em|di|lich|diem|cho)\b", " ", q)
            q = " ".join(q.split())
            if len(q) < 3:
                return []
            ra = []
            for v in tuyen:
                ra += [(x["ma"], x["ten"], 1.0) for x in self.tim_diem(v, q, n=3) if not x.get("khong_xep")]
            return ra
        so_ngay = len(ph.kq["ngay"])
        # (03/12/2026) "thêm 2 ngày ở Huế" -> ghep vung moi vao tuyen (truoc: roi vao "khong hieu", tro ly hoi lai mai)
        import sua_vung as svg
        _tv_l, nmv_l = self.tuyen_nmv(ph)
        tv, cau_con = sbc.tach_them_vung(cau, tuyen, so_ngay, nmv=nmv_l)
        for x in tv:
            x["ten_vung"] = self.vung.get(x["vung"], x["vung"])
            x["mo_ta_vi_tri"] = (f" (trước {self.vung.get(tuyen[x['vi_tri']], '')})" if x["vi_tri"] < len(tuyen)
                                 else f" (sau {self.vung.get(tuyen[-1], '')}, cuối chuyến)")
        # (04/12/2026) them / bot ngay o vung dang co, bo vung, doi thu tu vung (sua_vung.py)
        sv, cau_con = svg.tach_sua_vung(cau_con, tuyen, nmv_l) if cau_con.strip() else ([], cau_con)
        tt, khong = sbc.hieu(cau_con, lich_diem, tim_vung, so_ngay) if cau_con.strip() else ([], [])
        tt = tv + sv + tt
        VUNG_TT = ("them_vung", "them_ngay_vung", "bo_vung", "doi_thu_tu")

        def mo_ta_(x):
            return svg.mo_ta(x, lambda v: self.vung.get(v, v)) if x["loai"] in VUNG_TT[1:] else sbc.mo_ta(x)
        if not ap_dung or not tt:
            return dict(thao_tac=[dict(x, mo_ta=mo_ta_(x)) for x in tt], khong_hieu=khong)
        ph.nk.ghi("sua_bang_cau", cau=cau, thao_tac=[mo_ta_(x) for x in tt])
        self._ghi_lich_su(ph, f"chỉnh lịch “{cau.strip()[:60]}”")
        kq_truoc, so_ls = ph.kq, len(ph.lich_su)
        ket, doi_yc, gioi_han = [], {}, {}
        for x in [y for y in tt if y["loai"] in VUNG_TT]:               # thao tac VUNG truoc, thao tac diem sau
            if x.get("loi"):
                ket.append(mo_ta_(x))
                continue
            if x.get("da_dung"):
                ket.append(mo_ta_(x) + " – giữ nguyên")
                continue
            try:
                ket.append(self.them_vung(ph, x["vung"], x["so_ngay"], x["vi_tri"]) if x["loai"] == "them_vung"
                           else self.doi_ngay_vung(ph, x["vung"], x["so_ngay"]) if x["loai"] == "them_ngay_vung"
                           else self.bo_vung(ph, x["vung"]) if x["loai"] == "bo_vung"
                           else self.doi_thu_tu_vung(ph, x["tuyen"]))
            except ValueError as e:
                ket.append(f"{mo_ta_(x)}: không làm được – {e}")
        if any(y["loai"] in VUNG_TT for y in tt):                       # lich da doi -> tinh lai diem cho thao tac sau
            lich_diem = [(y_["ma"], b.dd[y_["ma"]]["ten"], i, b.dd[y_["ma"]]["nhom"], y_["ma"] in ph.bat_buoc_nguoi_dung)
                         for i, n in enumerate(ph.kq["ngay"]) for y_ in n["lich"] if y_.get("loai_nut") == "dia_danh"]
        for x in tt:
            try:
                if x["loai"] in VUNG_TT:
                    continue
                if x["loai"] in ("bo", "doi", "giu", "them"):
                    if x["loai"] == "giu" and x.get("da_co"):
                        ket.append(f"{x['ten']} đã có trong lịch")
                        continue
                    r = self.hanh_dong(ph, x["loai"], x["ma"], x.get("i_ngay") or 0, luu=False)
                    ket.append(r["thong_bao"])
                elif x["loai"] == "nhe_ngay":
                    n_ = ph.kq["ngay"][x["i_ngay"]]
                    co = [y["ma"] for y in n_["lich"] if y.get("loai_nut") == "dia_danh"]
                    if len(co) <= 1:
                        ket.append(f"Ngày {x['i_ngay'] + 1} đã ít điểm – giữ nguyên")
                        continue
                    gioi_han[x["i_ngay"]] = len(co) - 1
                elif x["loai"] == "nhom":
                    doi_yc.setdefault("so_thich", dict(ph.yc.so_thich))[x["nhom"]] = x["muc"]
                elif x["loai"] == "nhip":
                    doi_yc.update(thong_tha=x["thong_tha"], toi_da_diem=3 if x["thong_tha"] else 6)
            except ValueError as e:
                ket.append(f"{sbc.mo_ta(x)}: {e}")
        if doi_yc or gioi_han:                           # loai diem / nhip / ngay nhe: lap lai 1 lan, giu diem nguoi dung chon
            tuyen_l, nmv = ph.tuyen_lap or ([ph.yc.vung], None)
            yc = dataclasses.replace(ph.yc, bat_buoc=list(ph.bat_buoc_nguoi_dung), nguoi_chon=list(ph.bat_buoc_nguoi_dung),
                                     **doi_yc, **ph.ca_nhan_yc())
            if "so_thich" in doi_yc:                     # loai bi tat: bo ca diem bat buoc cu thuoc loai do (tru nguoi dung chon)
                tat = {g for g, m in doi_yc["so_thich"].items() if m == 0}
                yc = dataclasses.replace(yc, tranh=list(yc.tranh) + [m_ for m_, _t, _i, g_, cua_nd in lich_diem
                                                                      if g_ in tat and not cua_nd])
            cu_ngay = {i: len([y for y in n["lich"] if y.get("loai_nut") == "dia_danh"]) for i, n in enumerate(ph.kq["ngay"])}
            b.gioi_han_ngay = gioi_han
            try:
                kq = self._lap(b, yc, tuyen_l, nmv)
            finally:
                b.gioi_han_ngay = None
            self._luu_lich(ph, kq, yc, tuyen_l, nmv)
            ket.append("Đã lập lại theo " + ", ".join(sbc.mo_ta(x).lower() for x in tt if x["loai"] in ("nhom", "nhip", "nhe_ngay")))
            for i in gioi_han:
                moi_ = len([y for y in kq["ngay"][i]["lich"] if y.get("loai_nut") == "dia_danh"])
                ket.append(f"Ngày {i + 1}: {cu_ngay[i]} → {moi_} điểm")
        if ph.kq is kq_truoc and len(ph.lich_su) == so_ls and so_ls:   # (04/12/2026) khong doi gi -> bo buoc hoan tac
            ph.lich_su.pop()
        return dict(thao_tac=[dict(x, mo_ta=mo_ta_(x)) for x in tt], khong_hieu=khong, ket_qua=ket,
                    lich=self.ket_qua(ph, []))

    def tuyen_nmv(self, ph):
        """(tuyen, so ngay tung vung) cua lich dang xem - nhat quan voi so ngay that (04/12/2026)."""
        tuyen_l, nmv = ph.tuyen_lap or ([ph.yc.vung], None)
        tuyen_l = list(tuyen_l)
        so_cu = len(ph.kq["ngay"])
        nmv = list(nmv or ph.kq.get("ngay_moi_vung") or [so_cu])
        if len(nmv) != len(tuyen_l) or sum(nmv) != so_cu:
            nmv = [sum(1 for n in ph.kq["ngay"] if (n.get("vung") or ph.yc.vung) == v) or 1 for v in tuyen_l]
        return tuyen_l, nmv

    def _lap_lai_tuyen(self, ph, tuyen_m, nmv_m):
        """lap lai lich voi TUYEN / SO NGAY TUNG VUNG moi; giu so nguoi, NGAN SACH TONG, phuong tien, noi di, so thich,
        diem nguoi dung chon (cua cac vung con trong tuyen). Loi (vd khong du ngan sach) -> ValueError, lich cu giu nguyen.
        -> (kq, phan duoi cau thong bao)."""
        b = self.b
        so = sum(nmv_m)
        if not tuyen_m or any(d < 1 for d in nmv_m):
            raise ValueError("mỗi vùng cần ít nhất 1 ngày")
        if so > 14:
            raise ValueError("chuyến tối đa 14 ngày")
        nd = [k for k in ph.bat_buoc_nguoi_dung if b.dd[k]["vung"] in tuyen_m]
        yc = dataclasses.replace(ph.yc, vung=tuyen_m[0], so_ngay=so, so_dem=so - 1, bat_buoc=nd,
                                 nguoi_chon=nd, phan_ngay=None, **ph.ca_nhan_yc())
        kq = self._lap(b, yc, tuyen_m, nmv_m if len(tuyen_m) > 1 else None)
        if kq.get("loi"):
            raise ValueError(str(kq["loi"]))
        self._luu_lich(ph, kq, yc, tuyen_m, nmv_m if len(tuyen_m) > 1 else None)
        if ph.hieu:                                      # chip "App hieu la" + tieu de the lich theo tuyen moi
            ph.hieu = dict(ph.hieu, tuyen=list(tuyen_m), diem_den=[self.vung.get(v, v) for v in tuyen_m],
                           so_ngay=so, so_dem=so - 1)
        return kq, ("chuyến giờ là " + " → ".join(f"{self.vung.get(v, v)} {d} ngày" for v, d in zip(tuyen_m, nmv_m))
                    + f", tổng {so} ngày, ước tính {_so_tien(float(kq.get('tong', 0)))} / ngân sách "
                    + f"{_so_tien(float(yc.ngan_sach))}")

    def them_vung(self, ph, vung, so_ngay_them, vi_tri=None):
        """(03/12/2026) GHEP THEM NGAY o 1 vung moi vao lich dang xem: chen `vung` o vi_tri (mac dinh cuoi), so ngay tung
        vung cu giu nguyen. -> cau thong bao."""
        if vung not in self.b.cp.index:
            raise ValueError("vùng này chưa có trong ứng dụng")
        tuyen_l, nmv = self.tuyen_nmv(ph)
        if vung in tuyen_l:
            raise ValueError(f"{self.vung.get(vung, vung)} đã có trong chuyến")
        vi_tri = len(tuyen_l) if vi_tri is None else max(0, min(int(vi_tri), len(tuyen_l)))
        n = int(so_ngay_them)
        if not 1 <= n <= 7:
            raise ValueError("mỗi lần thêm 1–7 ngày")
        tuyen_m, nmv_m = tuyen_l[:vi_tri] + [vung] + tuyen_l[vi_tri:], nmv[:vi_tri] + [n] + nmv[vi_tri:]
        _kq, duoi = self._lap_lai_tuyen(ph, tuyen_m, nmv_m)
        i0 = sum(nmv_m[:vi_tri])
        return f"Đã thêm {n} ngày ở {self.vung.get(vung, vung)} (ngày {i0 + 1}–{i0 + n}); {duoi}"

    def doi_ngay_vung(self, ph, vung, so_ngay):
        """(04/12/2026) them (so_ngay > 0) / bot (< 0) ngay o 1 vung DANG CO."""
        tuyen_l, nmv = self.tuyen_nmv(ph)
        if vung not in tuyen_l:
            raise ValueError(f"{self.vung.get(vung, vung)} không có trong chuyến")
        i = tuyen_l.index(vung)
        nmv_m = list(nmv)
        nmv_m[i] += int(so_ngay)
        if nmv_m[i] < 1:
            raise ValueError(f"{self.vung.get(vung, vung)} chỉ còn {nmv[i]} ngày – muốn bỏ hẳn thì nói “bỏ "
                             f"{self.vung.get(vung, vung)}”")
        _kq, duoi = self._lap_lai_tuyen(ph, tuyen_l, nmv_m)
        return (f"Đã {'thêm' if so_ngay > 0 else 'bớt'} {abs(int(so_ngay))} ngày ở {self.vung.get(vung, vung)} "
                f"({nmv[i]} → {nmv_m[i]} ngày); {duoi}")

    def bo_vung(self, ph, vung):
        """(04/12/2026) bo ca 1 vung (va cac ngay cua no) khoi chuyen nhieu vung."""
        tuyen_l, nmv = self.tuyen_nmv(ph)
        if vung not in tuyen_l:
            raise ValueError(f"{self.vung.get(vung, vung)} không có trong chuyến")
        if len(tuyen_l) < 2:
            raise ValueError("chuyến chỉ có một vùng – hãy lập lịch mới nếu muốn đổi nơi đến")
        i = tuyen_l.index(vung)
        _kq, duoi = self._lap_lai_tuyen(ph, tuyen_l[:i] + tuyen_l[i + 1:], nmv[:i] + nmv[i + 1:])
        return f"Đã bỏ {self.vung.get(vung, vung)} ({nmv[i]} ngày) khỏi chuyến; {duoi}"

    def doi_thu_tu_vung(self, ph, tuyen_moi):
        """(04/12/2026) doi thu tu cac vung (cung tap vung, so ngay moi vung giu nguyen)."""
        tuyen_l, nmv = self.tuyen_nmv(ph)
        if sorted(tuyen_moi) != sorted(tuyen_l):
            raise ValueError("chỉ đổi thứ tự các vùng đang có")
        so = dict(zip(tuyen_l, nmv))
        _kq, duoi = self._lap_lai_tuyen(ph, list(tuyen_moi), [so[v] for v in tuyen_moi])
        return f"Đã đổi thứ tự vùng; {duoi}"

    # ------------------------------------------------------------------ HOAN TAC / KHOI PHUC / KEO THA (22/11/2026)
    LICH_SU_TOI_DA = 10

    def _ghi_lich_su(self, ph, mo_ta):
        """chup trang thai lich TRUOC mot thao tac sua -> nut Hoan tac (chi trong bo nho phien, khong ghi CSDL)."""
        import copy
        if ph.kq is None or ph.kq.get("loi"):
            return
        ph.lich_su.append(dict(kq=copy.deepcopy(ph.kq), yc=copy.deepcopy(ph.yc), tuyen_lap=copy.deepcopy(ph.tuyen_lap),
                               bat_buoc=list(ph.bat_buoc_nguoi_dung), da_chot=ph.da_chot, sao=ph.sao,
                               w=dict(ph.hs.w), mo_ta=mo_ta))
        del ph.lich_su[:-self.LICH_SU_TOI_DA]

    def hoan_tac(self, ph, thich=()):
        if not getattr(ph, "lich_su", None):
            raise ValueError("Không còn thao tác nào để hoàn tác")
        x = ph.lich_su.pop()
        ph.kq, ph.yc, ph.tuyen_lap = x["kq"], x["yc"], x["tuyen_lap"]
        ph.bat_buoc_nguoi_dung, ph.da_chot, ph.sao = x["bat_buoc"], x["da_chot"], x["sao"]
        ph.hs.w = x["w"]
        ph.nk.ghi("hoan_tac", thao_tac=x["mo_ta"])
        return dict(thong_bao=f"Đã hoàn tác: {x['mo_ta']}", lich=self.ket_qua(ph, list(thich)))

    def lich_hien_tai(self, ph):
        """lich dang xem cua phien (tai lai trang / dong tab roi mo lai -> hien lai, giu ca cac chinh sua)."""
        if ph.kq is None or ph.kq.get("loi"):
            return dict(co=False)
        return dict(co=True, lich=self.ket_qua(ph, []), hieu=ph.hieu, cau=ph.cau, nguon=ph.nguon_lich,
                    ngay_bd=getattr(ph.yc, "ngay_bat_dau", None))

    def sap_xep_lich(self, ph, ngay_moi, thich=()):
        """KEO THA: ngay_moi = [[ma diem theo thu tu mong muon] cho tung ngay], CUNG tap diem voi lich hien tai (chi doi
        ngay / thu tu). Lap lai: moi ngay chi xep dung tap duoc giao, giu thu tu (rang buoc OR-Tools), gio / duong di /
        chi phi tinh lai. Co diem khong xep duoc (gio mo cua, thoi gian, ngan sach) -> giu lich cu va bao ly do."""
        b, kq = self.b, ph.kq
        if kq is None or kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        cu = [[x["ma"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"] for n in kq["ngay"]]
        try:
            moi_yc = [[int(k) for k in n] for n in ngay_moi]
        except (TypeError, ValueError):
            raise ValueError("Dữ liệu sắp xếp không hợp lệ")
        if len(moi_yc) != len(cu):
            raise ValueError("Số ngày không khớp với lịch hiện tại")
        if sorted(k for n in moi_yc for k in n) != sorted(k for n in cu for k in n):
            raise ValueError("Chỉ đổi được ngày / thứ tự của các điểm đang có trong lịch")
        for i, n in enumerate(moi_yc):
            v_ = kq["ngay"][i].get("vung") or ph.yc.vung
            sai = [b.dd[k]["ten"] for k in n if b.dd[k]["vung"] != v_]
            if sai:
                raise ValueError(f"{', '.join(sai)} không thuộc vùng của ngày {i + 1} – chỉ chuyển giữa các ngày cùng vùng")
        if moi_yc == cu:
            return dict(thong_bao="Lịch không thay đổi", lich=self.ket_qua(ph, list(thich)))
        tat = [k for n in moi_yc for k in n]
        yc_moi = dataclasses.replace(ph.yc, bat_buoc=tat, nguoi_chon=list(ph.bat_buoc_nguoi_dung), phan_ngay=moi_yc,
                                     toi_da_diem=max(ph.yc.toi_da_diem, max((len(n) for n in moi_yc), default=0)),
                                     **ph.ca_nhan_yc())
        tuyen_l, nmv = ph.tuyen_lap or ([ph.yc.vung], None)

        def lap_(yc_):
            kq_ = self._lap(b, yc_, tuyen_l, nmv)
            xep_ = [[x["ma"] for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"] for n in kq_.get("ngay", [])]
            return kq_, xep_, [k for i, n in enumerate(moi_yc) for k in n if i >= len(xep_) or k not in xep_[i]]
        kq_moi, xep, thieu = lap_(yc_moi)
        bo_thu_tu = False
        if kq_moi.get("loi") or thieu:                  # thu tu keo tha khong kip gio mo cua -> giu NGAY, tu sap thu tu
            kq2, xep2, thieu2 = lap_(dataclasses.replace(yc_moi, giu_thu_tu=False))
            if not kq2.get("loi") and not thieu2:
                kq_moi, xep, thieu, bo_thu_tu = kq2, xep2, thieu2, True
        if kq_moi.get("loi") or thieu:
            ly = []
            for n_ in kq_moi.get("ngay", []):
                ly += [f"{t}: {l}" for t, l in (n_.get("bat_buoc_bi_bo") or {}).items()]
            ten = ", ".join(b.dd[k]["ten"] for k in thieu[:3])
            raise ValueError(f"Không xếp được {ten or 'lịch'} theo cách sắp này"
                             + (f" ({'; '.join(ly[:3])})" if ly else " (giờ mở cửa / thời gian / ngân sách)")
                             + " – giữ lịch cũ. Ngày nhận thêm điểm có thể đã kín: chuyển bớt một điểm của ngày đó "
                               "sang ngày khác (hoặc bỏ bớt) rồi thử lại.")
        self._ghi_lich_su(ph, "sắp xếp lại điểm (kéo thả)")
        # luu yc KHONG kem phan_ngay: thao tac sau (Doi / Bo) duoc tu do sap lai
        self._luu_lich(ph, kq_moi, dataclasses.replace(yc_moi, phan_ngay=None, giu_thu_tu=True), tuyen_l, nmv)
        # cot `ngay` cua nhat ky la SO THU TU ngay (INTEGER) -> danh sach diem tung ngay ghi vao du_lieu (ds_ngay).
        # Sua 22/11/2026: truoc day truyen ngay=[[...]] -> sqlite3.ProgrammingError, keo tha loi 500 khi nguoi dung DA DONG Y
        ph.nk.ghi("sap_xep", ds_ngay=[[b.dd[k]["ten"] for k in n] for n in moi_yc], bo_thu_tu=bo_thu_tu)
        doi_thu_tu = [i + 1 for i, (a, c) in enumerate(zip(moi_yc, xep)) if a != c]
        tb = "Đã sắp xếp lại lịch" + (
            f" – thứ tự bạn kéo không kịp giờ mở cửa nên ngày {', '.join(map(str, doi_thu_tu))} được sắp lại thứ tự, "
            "vẫn giữ đúng ngày bạn chọn" if bo_thu_tu and doi_thu_tu else
            f" (ngày {', '.join(map(str, doi_thu_tu))}: thứ tự hơi khác để kịp giờ mở cửa)" if doi_thu_tu else "")
        return dict(thong_bao=tb, lich=self.ket_qua(ph, list(thich)))

    def _danh_ngay(self, ph, ma, i_ngay, thich=()):
        """ngay i_ngay chi gom `ma` (+ diem cu cua ngay do neu con vua gio), cac ngay khac giu nguyen (phan_ngay). Duoc
        phep vuot ngan sach vi diem nay (nhu `them`). -> dict(thong_bao, lich) | None (van khong xep duoc)."""
        b = self.b
        cu = [[x["ma"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"] for n in ph.kq["ngay"]]
        tuyen_l, nmv = ph.tuyen_lap or ([ph.yc.vung], None)
        nd = list(dict.fromkeys(list(ph.bat_buoc_nguoi_dung) + [ma]))
        v_i = ph.kq["ngay"][i_ngay].get("vung") or ph.yc.vung
        for ds_ngay in ([ma] + cu[i_ngay], [ma]):
            pn = [list(n) for n in cu]
            pn[i_ngay] = ds_ngay
            # diem cu cua ngay i_ngay co the bi day ra -> cho cac ngay CUNG VUNG khac nhan them (bo lap lich giu diem
            # gia tri hon, bo diem yeu hon); 1 diem nam o nhieu tap thi chi xep 1 lan (da_tham)
            day_ra = [k for k in cu[i_ngay] if k not in ds_ngay or ds_ngay == [ma]]
            for j, n in enumerate(ph.kq["ngay"]):
                if j != i_ngay and (n.get("vung") or ph.yc.vung) == v_i:
                    pn[j] = list(dict.fromkeys(pn[j] + day_ra))
            yc_ = dataclasses.replace(ph.yc, bat_buoc=[k for n in pn for k in n], nguoi_chon=nd, phan_ngay=pn,
                                      giu_thu_tu=False, tranh=[k for k in ph.yc.tranh if k != ma],
                                      vuot_ngan_sach=list(dict.fromkeys(list(getattr(ph.yc, "vuot_ngan_sach", None) or [])
                                                                        + [ma])),
                                      toi_da_diem=max(ph.yc.toi_da_diem, len(ds_ngay)), **ph.ca_nhan_yc())
            kq_ = self._lap(b, yc_, tuyen_l, nmv)
            if kq_.get("loi"):
                continue
            xep = [[x["ma"] for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"] for n in kq_.get("ngay", [])]
            if i_ngay >= len(xep) or ma not in xep[i_ngay]:
                continue
            mat = [b.dd[k]["ten"] for n0 in cu for k in n0 if not any(k in n for n in xep)]
            self._ghi_lich_su(ph, f"dành ngày {i_ngay + 1} cho {b.dd[ma]['ten']}")
            self._luu_lich(ph, kq_, dataclasses.replace(yc_, phan_ngay=None, giu_thu_tu=True), tuyen_l, nmv)
            vuot = max(0.0, float(kq_.get("tong", 0)) - float(yc_.ngan_sach))
            tb = (f"Đã dành ngày {i_ngay + 1} cho {b.dd[ma]['ten']}"
                  + (f"; bỏ khỏi lịch: {', '.join(mat)}" if mat else "")
                  + (f" – lịch vượt ngân sách khoảng {_so_tien(vuot)}" if vuot > 0 else "")
                  + ". Bấm Hoàn tác nếu muốn giữ lịch cũ.")
            return dict(thong_bao=tb, lich=self.ket_qua(ph, list(thich)))
        return None

    def them_vao_ngay(self, ph, ma, i_ngay, thich=()):
        """XEP VAO DUNG NGAY (03/12/2026, nut "Xếp ... vào ngày N" cua khoi le hoi): diem chua co -> `them` nhu thuong
        (bo lap lich tu chon ngay); diem dang o ngay khac -> chuyen sang ngay i_ngay bang keo tha (sap_xep_lich, rang
        buoc phan_ngay). Khong chuyen duoc (ngay da kin / gio mo cua) -> giu ket qua them va bao ro ly do."""
        b = self.b
        if ph.kq is None or ph.kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        if not 0 <= int(i_ngay) < len(ph.kq["ngay"]):
            raise ValueError("Ngày không hợp lệ")
        ten = b.dd[ma]["ten"]
        v_ = ph.kq["ngay"][i_ngay].get("vung") or ph.yc.vung
        if b.dd[ma]["vung"] != v_:
            raise ValueError(f"{ten} không thuộc vùng của ngày {i_ngay + 1}")

        def dat():
            return {x["ma"]: i for i, n in enumerate(ph.kq["ngay"]) for x in n["lich"] if x.get("loai_nut") == "dia_danh"}
        tb_them = ""
        if ma not in dat():
            r = self.hanh_dong(ph, "them", ma, i_ngay, thich, bo_bot=False)   # khong vua -> danh ngay (giu diem cu)
            if ma not in dat():
                # `them` chi doi 1 diem -> le hoi o xa (vd Chua Huong cach Ha Noi ~1 gio 45 phut) khong vao duoc ngay da
                # day -> DANH NGAY i_ngay cho diem le hoi: ngay do chi xep `ma` + cac diem cu con vua gio
                d2 = self._danh_ngay(ph, ma, i_ngay, thich)
                return d2 or r
            tb_them = r["thong_bao"]
        if dat()[ma] == i_ngay:
            return dict(thong_bao=tb_them or f"{ten} đã ở ngày {i_ngay + 1}", lich=self.ket_qua(ph, list(thich)))
        i_cu = dat()[ma]
        moi = [[x["ma"] for x in n["lich"] if x.get("loai_nut") == "dia_danh" and x["ma"] != ma] for n in ph.kq["ngay"]]
        moi[i_ngay].append(ma)
        # ngay dich da kin -> thu DOI CHO: 1 diem cua ngay dich (khong phai diem nguoi dung tu chon, cung vung voi ngay
        # cu) sang ngay cu cua `ma`; uu tien diem it noi tieng (so_tour thap); toi da 3 lan thu (moi lan 1 lan lap lich)
        thu = [moi]
        v_cu = ph.kq["ngay"][i_cu].get("vung") or ph.yc.vung
        ung = sorted((k for k in moi[i_ngay] if k != ma and k not in ph.bat_buoc_nguoi_dung and b.dd[k]["vung"] == v_cu),
                     key=lambda k: b.so_tour[k])[:3]
        for k in ung:
            m2 = [list(n) for n in moi]
            m2[i_ngay].remove(k)
            m2[i_cu].append(k)
            thu.append(m2)
        loi = None
        for j, m in enumerate(thu):
            try:
                r2 = self.sap_xep_lich(ph, m, thich)
            except ValueError as e:
                loi = loi or e
                continue
            doi = f"; {b.dd[ung[j - 1]]['ten']} chuyển sang ngày {i_cu + 1}" if j else ""
            return dict(thong_bao=f"Đã xếp {ten} vào ngày {i_ngay + 1}{doi}" + (f" ({tb_them})" if tb_them else ""),
                        lich=r2["lich"])
        return dict(thong_bao=(f"{tb_them}. " if tb_them else "") + f"Chưa chuyển được {ten} sang ngày {i_ngay + 1}: {loi}",
                    lich=self.ket_qua(ph, list(thich)))

    def hom_nay(self, ph, ngay, lich_da_luu=()):
        """MAN HINH HOM NAY: lich co ngay 'ngay' (YYYY-MM-DD, ngay cua trinh duyet) trong khoang di - uu tien lich dang
        xem cua phien, roi lich da luu cua tai khoan (lich_da_luu = [(thong tin, anh chup ket_qua)] do main.py doc)."""
        d = dt.date.fromisoformat(str(ngay)[:10])

        def muc_ngay(ds_ngay, bd):
            i = (d - dt.date.fromisoformat(str(bd)[:10])).days
            if not 0 <= i < len(ds_ngay):
                return None, i
            return ds_ngay[i], i
        ung = []
        if ph.kq is not None and not ph.kq.get("loi") and getattr(ph.yc, "ngay_bat_dau", None):
            kq_ = self.ket_qua(ph, [])
            n_, i = muc_ngay(kq_["ngay"], ph.yc.ngay_bat_dau)
            if n_ is not None:
                ung.append(("phien", None, " → ".join(t["ten"] for t in kq_["tuyen"]), n_, i, len(kq_["ngay"])))
        for info, anh in lich_da_luu:
            if ung:
                break
            if not anh or not anh.get("ngay") or not anh.get("ngay_bat_dau"):
                continue
            n_, i = muc_ngay(anh["ngay"], anh["ngay_bat_dau"])
            if n_ is not None:
                ung.append(("da_luu", info.get("id"), info.get("ten") or info.get("tuyen"), n_, i, len(anh["ngay"])))
        if not ung:
            return dict(co=False)
        nguon, id_lich, ten, n_, i, so_ngay = ung[0]
        giu = ("loai_nut", "ten", "gio", "roi", "lat", "lon", "ma", "nhom", "bieu_tuong", "gia_ve", "gio_mo", "anh")
        muc = []
        for x in n_.get("muc", []):
            if x.get("loai_nut") not in ("dia_danh", "an", "xuat_phat", "ket_thuc", "gui_do"):
                continue
            m = {k: x.get(k) for k in giu if x.get(k) is not None}
            q = (x.get("quan") or [None])[0] if x.get("loai_nut") == "an" else None
            if q:                                  # bua an: quan goi y dau tien (co toa do -> chi duong)
                m["quan"] = {k: q.get(k) for k in ("ten", "mon", "dia_chi", "lat", "lon", "km") if q.get(k) is not None}
            muc.append(m)
        return dict(co=True, nguon=nguon, id_lich=id_lich, ten=ten, ngay=d.isoformat(), ngay_thu=i + 1, so_ngay=so_ngay,
                    vung=n_.get("vung"), ten_vung=n_.get("ten_vung") or self.vung.get(n_.get("vung"), ""),
                    thoi_tiet=n_.get("thoi_tiet"), di_chuyen=n_.get("di_chuyen"), ve_nha=n_.get("ve_nha"), muc=muc)

    def lich_mau(self, thang, n=6):
        """LICH MAU bam la co: vung hop thang (mo hinh goi y vung theo thang + khi hau, nhu ke 'Thang X') -> cau mau
        '<vung> <2-3> ngay 2 nguoi <N> trieu'; ngan sach = (o + an uoc tinh) x 1,5 + 400.000 d/ngay (ve, di lai) lam
        tron len trieu. Bam -> lap bang bo hieu cau cua app (khong can tro ly AI ben ngoai)."""
        self.cho()
        import time as _time
        thang = int(thang) if thang else dt.date.today().month
        dem_ = self.__dict__.setdefault("_lich_mau_dem", {})      # chi phu thuoc thang -> luu dem 1 gio
        if (thang, n) in dem_ and _time.time() - dem_[(thang, n)][0] < 3600:
            return dem_[(thang, n)][1]
        try:
            gy = self.gyv.xep(thang, None, n=40, chi_vung=set(self.b.cp.index)) if self.gyv is not None else []
            gy = self.xep_theo_thang(gy, thang, False)
        except Exception:                                        # noqa: BLE001
            gy = []
        ra = []
        for (v, _, ld), ch_ in gy:
            if len(ra) >= n:
                break
            so_dd = len(self.b.dia_diem_vung(v))
            if so_dd < 4:
                continue
            so_ngay, so_nguoi = (3 if so_dd >= 12 else 2), 2
            uoc = self.uoc_tinh([v], so_ngay, so_nguoi, 0)["uoc_tinh"]
            trieu = int(math.ceil((uoc * 1.5 + 400_000 * so_ngay) / 1e6))
            ten = self.vung.get(v, v)
            the = self.the_vung(v, [], self.chip_khi_hau(ld, ch_)[:2])
            ra.append(dict(the, so_ngay=so_ngay, so_nguoi=so_nguoi, ngan_sach=trieu * 1_000_000,
                           cau=f"{ten} {so_ngay} ngày {so_nguoi} người {trieu} triệu"))
        out = dict(thang=thang, ds=ra)
        if ra:
            dem_[(thang, n)] = (_time.time(), out)
        return out

    def chot(self, ph, sao=None):
        if ph.kq is None:
            raise ValueError("Chưa có lịch trình")
        ds = [x["ma"] for n_ in ph.kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
        if not ph.da_chot:
            ph.da_chot = True
            ph.nk.ghi_lich_trinh(ph.kq, self.b, loai="chot")
            for k in ds:
                ph.hs.cap_nhat("chot", k)
        if sao is not None and ph.sao != sao:
            ph.sao = sao
            ph.nk.ghi("danh_gia", sao=sao)
            ph.hs.cham_sao(ds, sao)
        return dict(da_chot=True, sao=ph.sao)

    # ------------------------------------------------------------------ GOI Y CHO O CU THE (22/11/2026)
    def _bang_cho_o(self):
        """bang cho o Overture (nap 1 lan, khi can). Thieu file -> bang rong (giao dien chi hien gia phong uoc tinh)."""
        d = getattr(self, "_cho_o_df", None)
        if d is None:
            import pandas as pd
            try:
                d = pd.read_csv(F_CHO_O, dtype={"dia_chi": str, "website": str, "ten": str}, keep_default_na=False,
                                na_values={"lat": [""], "lon": [""], "tin_cay": [""]})
                d = d.dropna(subset=["lat", "lon"])
            except (OSError, ValueError):
                d = pd.DataFrame(columns=["vung", "ten", "loai", "hang", "lat", "lon", "dia_chi", "website", "tin_cay"])
            self._cho_o_df = d
        return d

    @staticmethod
    def _loai_cho_o(ten, loai):
        t = str(ten).lower()
        for mau, nhan in TU_LOAI_CHO_O:
            if re.search(mau, t):
                return nhan
        return LOAI_CHO_O.get(str(loai), "chỗ ở")

    def cho_o_gan(self, vung, lat, lon, hang_ks="3sao", n=4, ten_vung="", chi_dung_hang=False):
        """<= n cho o gan (lat, lon) cua vung: DUNG HANG nguoi dung chon truoc (ban kinh 2 km, it qua thi 4 / 8 km),
        thieu thi bu cho o hang khac trong 2 km; trong moi nhom: tin cay Overture (lam tron 0,1) roi co dia chi / web
        roi gan hon. Tra ve dict hien thi duoc ngay (khong co gia - Overture khong co gia)."""
        from urllib.parse import quote
        d = self._bang_cho_o()
        x = d[d.vung == vung] if len(d) else d
        if not len(x) or lat is None or lon is None:
            return []
        la, lo = np.radians(float(lat)), np.radians(float(lon))
        la2, lo2 = np.radians(x.lat.to_numpy(float)), np.radians(x.lon.to_numpy(float))
        km = 2 * 6371 * np.arcsin(np.sqrt(np.sin((la2 - la) / 2) ** 2 + np.cos(la) * np.cos(la2) * np.sin((lo2 - lo) / 2) ** 2))
        muon = HANG_KS_SANG_CHO_O.get(hang_ks, "tam_trung")
        dung = x.hang.to_numpy() == muon
        r = BAN_KINH_CHO_O_KM[-1]
        for r_ in BAN_KINH_CHO_O_KM:
            if (dung & (km <= r_)).sum() >= n:
                r = r_
                break
        y = x.assign(km=km, khop=dung, tc=x.tin_cay.astype(float).round(1),
                     du=(x.dia_chi.str.len() > 0) | (x.website.str.len() > 0))
        y = y[(y.khop & (y.km <= r)) | (~y.khop & (y.km <= BAN_KINH_CHO_O_KM[0]) & (not chi_dung_hang))]
        y = y.sort_values(["khop", "tc", "du", "km"], ascending=[False, False, False, True]).head(n)
        out = []
        for z in y.itertuples():
            web = str(z.website or "").strip()
            dc = str(z.dia_chi or "").strip()
            tim = ", ".join(t for t in (str(z.ten), dc or ten_vung) if t)
            out.append(dict(ten=str(z.ten), loai=self._loai_cho_o(z.ten, z.loai), hang=HANG_CHO_O.get(z.hang, ""),
                            dung_hang=bool(z.khop), km=round(float(z.km), 1), dia_chi=dc,
                            lat=round(float(z.lat), 6), lon=round(float(z.lon), 6),       # lop cho o tren ban do
                            website=web if re.match(r"https?://[^\s\"'<>]+$", web) else "",
                            ban_do="https://www.google.com/maps/search/?api=1&query=" + quote(tim)))
        return out

    def _cho_o_lich(self, kq, yc, n=4):
        """cho o CU THE cho tung KHU nguoi dung ngu: dem thu i = diem ket_thuc cua ngay i (khu khach san cua vung, hoac
        khu Hoi An / Da Nang...). Cac dem cung khu gop lai. -> [dict(vung, khu, dem=[1, 2], ds=[...])]"""
        so_dem = int(getattr(yc, "so_dem", 0) or 0)
        tuyen = list(kq.get("tuyen") or [yc.vung])
        ung = []
        for vg in tuyen:
            if vg in self.b.cp.index:
                for k in (self.b.khu_o(vg) or [self.b.ks_mac_dinh(vg)]):
                    ung.append((vg, str(k[0]), float(k[1]), float(k[2])))
        if not ung or so_dem < 1:
            return []
        nhom = {}
        for i, nd in enumerate(kq["ngay"][:so_dem]):
            kt = next((x for x in reversed(nd.get("lich", [])) if x.get("loai_nut") == "ket_thuc"), None)
            if kt and kt.get("lat") is not None and kt.get("lon") is not None:
                c = min(ung, key=lambda u: (u[2] - float(kt["lat"])) ** 2 + (u[3] - float(kt["lon"])) ** 2)
            else:
                c = next((u for u in ung if u[0] == nd.get("vung")), ung[0])
            nhom.setdefault((c[0], c[1]), dict(vung=c[0], khu=c[1], lat=c[2], lon=c[3], dem=[]))["dem"].append(i + 1)
        out = []
        for g in nhom.values():
            g["ds"] = self.cho_o_gan(g["vung"], g["lat"], g["lon"], yc.hang_ks, n, self.vung.get(g["vung"], ""))
            out.append(g)
        return out

    # ------------------------------------------------------------------ dong goi lich trinh cho giao dien
    def ket_qua(self, ph, thich):
        from kham_pha import THE_CHU_DE
        b, kq, yc = self.b, ph.kq, ph.yc
        if kq is None:
            return None
        if kq.get("loi"):
            return dict(loi=kq["loi"], goi_y=kq.get("goi_y", []), goi_y_sua=kq.get("goi_y_sua", []))
        cd = kq["co_dinh"]
        nhieu = "tuyen" in kq
        dd_lich = [x for n_ in kq["ngay"] for x in n_.get("lich", []) if x.get("loai_nut") == "dia_danh"]
        an_toan = {}
        for n_ in kq["ngay"]:
            an_toan.update(n_.get("tranh_an_toan", {}))
        uoc = [x for x in dd_lich if x.get("gia_ve", 0) > 0 and (     # cung quy tac voi trang_thai_gia (21/11/2026)
            "Chưa có giá" in str(x.get("ghi_chu", "")) or "chưa xác minh" == str(x.get("tin_cay", "")) or
            self.trang_thai_gia({"muc_tin_cay": x.get("tin_cay", ""), "gia_ve": x.get("gia_ve", 0)})["uoc_luong"])]
        bua_bo = f"; trừ {cd['bua_bo']} bữa không ăn trong chuyến" if cd.get("bua_bo") else ""
        if nhieu:
            dong = [("Lưu trú", f"{yc.so_dem} đêm × {cd['so_phong']} phòng ({HANG_KS[yc.hang_ks]})", cd["luu_tru"]),
                    ("Ăn uống", f"{yc.so_ngay} ngày × {yc.so_nguoi} người ({MUC_AN[yc.muc_an]})" + bua_bo, cd["an_uong"]),
                    ("Di chuyển giữa các điểm đến", "; ".join(f"{c['phuong_tien']} ~{c['km']} km" for c in kq["chuyen"]),
                     cd["lien_tinh"])]
        else:
            dong = [("Lưu trú", f"{yc.so_dem} đêm × {cd['so_phong']} phòng × {_so_tien(cd['gia_phong'])} "
                                f"({HANG_KS[yc.hang_ks]})", cd["luu_tru"]),
                    ("Ăn uống", f"{yc.so_ngay} ngày × {yc.so_nguoi} người × {_so_tien(cd['an_nguoi_ngay'])} "
                                f"({MUC_AN[yc.muc_an]})" + bua_bo, cd["an_uong"])]
        dv_ = kq.get("den_ve")
        if dv_:                                                  # di tu nha / ve nha (lap_tuyen, 21/11/2026)
            phan_ = [f"{c['chieu'] == 'di' and 'đi' or 'về'}: {c['phuong_tien']} ~{c.get('km', '?')} km"
                     + (" (giá có nguồn)" if c.get("co_nguon") else " (ước lượng)") for c in (dv_["di"], dv_["ve"]) if c]
            dong.insert(0, (f"Đi lại khứ hồi từ {dv_['ten_tu']}", "; ".join(phan_), dv_["tong"]))
        dong += [("Vé tham quan", f"{yc.so_nguoi} người", sum(n["tien_ve"] for n in kq["ngay"])),
                 ("Di chuyển trong vùng", {"taxi": "taxi theo giá GrabCar 4 chỗ; ≤ 1 km đi bộ",
                                           "xe_may": "xăng xe máy theo km; ≤ 1 km đi bộ",
                                           "xe_rieng": "xe riêng có tài xế theo km"}.get(yc.phuong_tien, ""),
                  sum(n["tien_xe"] for n in kq["ngay"]))]
        if yc.phuong_tien != "taxi" and not getattr(yc, "xe_may_tu_chay", False):
            dong.append(("Thuê xe theo ngày", "", sum(n.get("thue_xe", 0.0) for n in kq["ngay"])))
        dong.append(("Dự phòng (giữ lại)", "5% ngân sách" + (" sau khi trừ đi lại" if dv_ else "") + ", không chi",
                     kq["du_phong"]))
        khach_san = []
        try:
            cho_o_ = self._cho_o_lich(kq, yc)
        except Exception as e:                         # du lieu phu - loi khong duoc lam hong lich
            print("[cho_o] loi:", e)
            cho_o_ = None
        for vg in (kq["tuyen"] if nhieu else [yc.vung]):
            gia_max = float(b.cp.loc[vg, f"ks_{yc.hang_ks}"])
            nhom_ = [g for g in (cho_o_ or []) if g["vung"] == vg]
            # khach san co danh gia CHUA CO GIA chi giu cai gan khu ngu (22/11/2026: truoc day lich Hue goi y resort Lang
            # Co ~60 km); vung khong ngu dem nao (di trong ngay / chi di qua) -> khong goi y khach san
            if cho_o_ is None:
                ds_ks = b.goi_y_khach_san(vg, yc.hang_ks, gia_max)
            elif nhom_:
                ds_ks = b.goi_y_khach_san(vg, yc.hang_ks, gia_max, gan=[(g["lat"], g["lon"]) for g in nhom_])
            else:
                ds_ks = []
            khach_san.append(dict(ten_vung=self.vung.get(vg, vg), gia_toi_da=gia_max, vung=vg,
                                  hang=HANG_KS[yc.hang_ks], nguon_cho_o=NGUON_CHO_O,
                                  cho_o=[dict(khu=g["khu"], dem=g["dem"], ds=g["ds"]) for g in nhom_],
                                  ds=[dict(ten=k["ten"], sao=k["sao"], khu=k["khu"], diem=k["diem"], gia=k["gia"],
                                           nguon=k["nguon"]) for k in ds_ks]))
        from xuat_lich import link_ban_do
        # DANH DAU "HOP SO THICH" cho lich LAP BANG MOT CAU / TRO LY (sua 20/11/2026): luong nay goi ket_qua(ph, []) (so
        # thich la 6 NHOM hieu tu cau, khong phai chu de Kham pha) -> truoc day lich KHONG co chip "✓ ..." va dong "⭐ x/y
        # diem hop so thich" du so thich van duoc dung khi xep lich. Nay: khong co chu de -> lay nhom diem duoc thich
        # (trong so 2 trong yc.so_thich, cung cach _so_lieu_lich tinh) va ghi nhan nhom so thich tuong ung.
        nhom_thich = {} if thich else {n: g for g, ds in NHOM_TU_SO_THICH.items() for n in ds
                                         if (getattr(yc, "so_thich", None) or {}).get(n, 1) == 2}

        def khop_(ma):
            if thich:
                return [f"{THE_CHU_DE.get(t, '')} {t}" for t in self.kp.khop(ma, thich)]
            g = nhom_thich.get(b.dd[ma]["nhom"]) if 0 <= ma < len(b.dd) else None
            return [g] if g else []
        # DIEM DUNG DOC DUONG (22/11/2026; Roadtrippers): chang DUONG BO giua 2 vung / di tu nha / ve nha -> <= 4 diem ghe
        # (gan_toi.diem_dung_doc_duong - uoc theo duong thang, giao dien ghi ro). Du lieu phu: loi khong lam hong lich.
        dung = {}
        try:
            import gan_toi as GT
            bo_qua_ = {x["ma"] for x in dd_lich} | set(getattr(yc, "tranh", None) or [])
            for i, n in enumerate(kq["ngay"]):
                if GT.la_duong_bo(n.get("di_chuyen")):
                    a_ = (dv_ or {}).get("tu") if i == 0 else kq["ngay"][i - 1].get("vung")
                    dung[(i, "di")] = GT.diem_dung_doc_duong(self, a_, n.get("vung"), bo_qua_)
                if dv_ and GT.la_duong_bo(n.get("ve_nha")):
                    dung[(i, "ve")] = GT.diem_dung_doc_duong(self, n.get("vung"), dv_.get("tu"), bo_qua_)
        except Exception as e:                                          # noqa: BLE001
            print("[dung_chan] loi:", repr(e))
        # 23/11/2026: KE HOACH B KHI MUA (diem trong nha gan lich ngay co diem ngoai troi) + BINH MINH / HOANG HON (NOAA,
        # tinh tai cho) moi ngay - du lieu phu, loi khong lam hong lich
        mua_, mt_ = {}, {}
        try:
            import gan_toi as GT
            import mat_troi as MT
            bo_qua_m = {x["ma"] for x in dd_lich} | set(getattr(yc, "tranh", None) or [])
            bd_ = dt.date.fromisoformat(yc.ngay_bat_dau) if getattr(yc, "ngay_bat_dau", None) else None
            for i, n in enumerate(kq["ngay"]):
                vg_ = n.get("vung") or yc.vung
                mua_[i] = GT.phuong_an_mua(self, n.get("lich"), vg_, n.get("thu"), bo_qua_m)
                if bd_ is not None and vg_ in b.cp.index:
                    mt_[i] = MT.mat_troi(float(b.cp.loc[vg_, "khach_san_lat"]), float(b.cp.loc[vg_, "khach_san_lon"]),
                                         bd_ + dt.timedelta(days=i))
        except Exception as e:                                          # noqa: BLE001
            print("[mua / mat troi] loi:", repr(e))
        ngay, thieu_anh = [], []
        for i, n in enumerate(kq["ngay"]):
            muc, so = [], 0
            for x in n.get("lich", []):
                m = {k: v for k, v in x.items() if k not in ("gom_ma",)}
                if x.get("loai_nut") == "dia_danh":
                    so += 1
                    gt_ = self.kp.gioi_thieu_cua(x["ma"]) if 0 <= x["ma"] < len(b.dd) else None
                    anh_, so_anh_ = self._anh_lich(x["ma"], thieu_anh)
                    try:                                          # (04/12/2026) gio doan tour hay den (gio_tour.py)
                        import gio_tour as GTO
                        gt_x = GTO.cua(b.dd[x["ma"]].get("ma_dd")) if 0 <= x["ma"] < len(b.dd) else None
                        dg_ = GTO.danh_gia_luc_den(gt_x, x.get("gio"), b.dd[x["ma"]].get("mo"), b.dd[x["ma"]].get("dong"))
                        if dg_:
                            m["gio_tour"] = dict(dg_, muc=gt_x["muc"], n=gt_x["n"])
                    except Exception:                             # noqa: BLE001 - thong tin phu
                        pass
                    try:                                          # (04/12/2026) tiep can xe lan (OSM / bang leo bac)
                        m["xe_lan"] = self.xe_lan_cua(x["ma"])
                    except Exception:                             # noqa: BLE001
                        pass
                    db_ = _doc_bac().get(x.get("ten"))            # (03/12/2026) diem phai leo bac / doc (co nguon)
                    if db_:
                        m["doc_bac"] = dict(muc=db_["muc"], ghi_chu=db_["ghi_chu"], ho_tro=db_["ho_tro"], nguon=db_["nguon"])
                    m.update(so=so, bieu_tuong=BIEU_TUONG.get(x.get("nhom"), "📍"), khop=khop_(x["ma"]),
                             bieu_dien=la_bieu_dien(x.get("ten")),
                             anh=anh_ or self.anh_minh_hoa(x["ma"]),
                             tom_tat=gt_["tom_tat"] if gt_ and gt_["ngon_ngu"] == "vi" else None,
                             so_anh=so_anh_, **(self.don_vi_gia(x["ma"]) if 0 <= x["ma"] < len(b.dd) else {}))
                muc.append(m)
            ngay.append(dict(so=i + 1, thu=TEN_THU[n["thu"]], vung=n.get("vung"), ten_vung=self.vung.get(n.get("vung"), ""),
                             loi=n.get("loi"), di_chuyen=n.get("di_chuyen"), ve_nha=n.get("ve_nha"),
                             dung_chan=dung.get((i, "di")), dung_chan_ve=dung.get((i, "ve")),
                             phuong_an_mua=mua_.get(i), mat_troi=mt_.get(i),
                             thoi_tiet=n.get("thoi_tiet"),
                             chi_phi=n.get("chi_phi", 0), so_diem=n.get("so_diem", 0),
                             bat_buoc_bi_bo=n.get("bat_buoc_bi_bo", {}), ban_do=link_ban_do(n) if n.get("lich") else None,
                             muc=muc, lap_lai=n.get("lap_lai")))
        # (03/12/2026) benh vien + nha thuoc gan nhat quanh TAM cac diem tham quan cua tung ngay (OSM, gan_toi)
        try:
            import gan_toi as GT
            for n_ in ngay:
                td = [(float(m["lat"]), float(m["lon"])) for m in n_["muc"]
                      if m.get("loai_nut") == "dia_danh" and m.get("lat") is not None and m.get("lon") is not None]
                if td:
                    n_["thiet_yeu"] = GT.thiet_yeu_quanh(sum(a for a, _ in td) / len(td), sum(c for _, c in td) / len(td))
        except Exception as e:                                          # noqa: BLE001 - thong tin phu
            print("[thiet yeu ngay] loi:", repr(e))
        trong = {x["ma"] for x in dd_lich}
        diem, vi = {}, {}
        for i_ in trong:
            for j_, s_, c_ in self.kp.lien_quan(i_, n=10, bo_qua=trong | set(yc.tranh)):
                if c_ > 0:
                    diem[j_] = diem.get(j_, 0.0) + s_
                    vi.setdefault(j_, []).append(i_)
        them = [self.the_dia_diem(j, thich, [(f"👥 người đến {b.dd[vi[j][0]]['ten']} cũng ghé", "nguoi")])
                for j in sorted(diem, key=lambda j: -diem[j])[:4]]
        rieng = []
        if not ph.hs.rong:
            from ca_nhan_hoa import goi_y_rieng
            rieng = [dict(ma=x["ma"], ten=x["ten"], ly_do=x["ly_do"], nhom=x["nhom"], phut=x["phut"], km=x["km"],
                          tien=x["tien"]) for x in goi_y_rieng(b, ph.hs, kq, yc, n=8)
                     if x["ma"] not in {t["ma"] for t in them}][:5]
        if thieu_anh:                                          # anh Commons cho diem chua co anh -> lan hien sau co
            import anh_them
            anh_them.tai_nen([(m_, (lambda k_=k_: self.anh_chi_tiet(k_))) for m_, k_ in thieu_anh[:10]])
        hop = [x for x in dd_lich if khop_(x["ma"])] if (thich or nhom_thich) else []
        ra_ = sach(dict(
            ngan_sach=kq["ngan_sach"], tong=kq["tong"], con_du=kq["con_du"], du_phong=kq["du_phong"],
            canh_bao=kq.get("canh_bao", []), so_nguoi=yc.so_nguoi, so_ngay=yc.so_ngay, so_dem=yc.so_dem,
            # DIEM BAN YEU CAU MA KHONG XEP DUOC (23/11/2026): 1 thong bao cho ca chuyen, ly do tung ngay
            # (07/12/2026) chi diem NGUOI DUNG chon: khi them diem, cac diem cu do app tu xep cung nam trong bat_buoc ->
            # bi bo bot de vua ngan sach thi KHONG bao "Không xếp được" (gay hieu nham la diem ban yeu cau)
            khong_xep=[dict(ten=t_, ly_do=self.ly_do_khong_xep(kq, t_))
                       for t_ in dict.fromkeys(t for n_ in kq.get("ngay", []) for t in (n_.get("bat_buoc_bi_bo") or {}))
                       if t_ in {b.dd[k_]["ten"] for k_ in ph.bat_buoc_nguoi_dung}],
            ngay_bat_dau=yc.ngay_bat_dau, vuot_ngan_sach=kq.get("vuot_ngan_sach"),
            # tuy chon "di thong tha, it di chuyen" (gom cum diem gan nhau theo ngay - lap_lich_vn.lap, chien_luoc "cum")
            it_di_chuyen=None if not getattr(yc, "it_di_chuyen", False) else dict(
                ap_dung=bool(kq.get("it_di_chuyen")),
                ly_do=((lambda x: f"Ít di chuyển: {x['km_ngay_truoc']:.0f} → {x['km_ngay_sau']:.0f} km/ngày "
                                  f"({'gom các điểm gần nhau vào cùng ngày' if x['cach'] == 'gom_cum' else 'ưu tiên điểm gần'}"
                                  f"), {x['diem_truoc']} → {x['diem_sau']} điểm cả chuyến.")(kq["it_di_chuyen"])
                       if kq.get("it_di_chuyen") else
                       "Lịch nhiều vùng đã chia ngày theo từng vùng." if nhieu else
                       "Không áp dụng: " + (kq.get("chien_luoc_ngay_bo_qua") or "không gom được") + ".")),
            tuyen=[dict(ma=v, ten=self.vung.get(v, v), ngay=d, dem=dm, anh=self.anh_vung(v)) for v, d, dm in
                   zip(kq["tuyen"], kq["ngay_moi_vung"], kq["dem_moi_vung"])] if nhieu
            else [dict(ma=yc.vung, ten=self.vung.get(yc.vung, yc.vung), ngay=yc.so_ngay, dem=yc.so_dem,
                       anh=self.anh_vung(yc.vung))],
            chi_phi=[dict(khoan=a, cach=c, tien=t) for a, c, t in dong], khach_san=khach_san, phuong_tien=yc.phuong_tien,
            noi_di=(kq.get("den_ve") or {}).get("tu") or "",       # (04/12/2026) nut "Tìm vé" chang di / ve
            hang_ks=yc.hang_ks,
            gia_uoc_luong=len(uoc), so_dia_danh=len(dd_lich), tranh_an_toan=an_toan,
            hop_so_thich=dict(so=len(hop), tong=len(dd_lich)) if (thich or nhom_thich) else None,
            le_hoi=self.le_hoi_chuyen(yc.ngay_bat_dau, [n_.get("vung") or yc.vung for n_ in ngay], ngay),
            qua_dac_san=self.qua_dac_san([n_.get("vung") or yc.vung for n_ in ngay] or [yc.vung]),
            ngay=ngay, goi_y_them=them, goi_y_rieng=rieng, gu=ph.hs.mo_ta_gu() if not ph.hs.rong else None,
            goi_y_ghep=self.goi_y_ghep(kq["tuyen"] if nhieu else [yc.vung], yc.so_ngay, yc.thang,
                                       sum(1 for n_ in kq["ngay"] if n_.get("so_diem", 0) <= 1 and not n_.get("di_chuyen"))),
            da_chot=ph.da_chot, sao=ph.sao,
            so_hoan_tac=len(getattr(ph, "lich_su", [])),
            hoan_tac=(ph.lich_su[-1]["mo_ta"] if getattr(ph, "lich_su", None) else None)))
        try:                                                    # DAU CHAN CARBON (23/11/2026, carbon.py) - du lieu phu
            import carbon
            from lap_lich_vn import DAO_VN
            ra_["carbon"] = carbon.dau_chan(ra_, {self.vung.get(v, v) for v in DAO_VN})
        except Exception as e:                                  # noqa: BLE001
            print("[carbon] loi:", repr(e))
        return ra_

    # ------------------------------------------------------------------ GIAI THICH AI: "AI DA GIUP GI?" / "VI SAO KHONG CO X?"
    @staticmethod
    def _so_lieu_lich(b, kq, yc):
        """so lieu de so sanh 2 lich cung yeu cau."""
        ngay = kq.get("ngay", [])
        dd = [x for n in ngay for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]
        km = [sum(float(x.get("km") or 0) for x in n.get("lich", [])) for n in ngay]
        hop = [x for x in dd if yc.so_thich.get(b.dd[x["ma"]]["nhom"], 1) == 2]
        return dict(so_diem=len(dd), diem_ngay=round(len(dd) / max(len(ngay), 1), 1),
                    km_ngay=round(sum(km) / max(len(ngay), 1), 1), hop_so_thich=len(hop),
                    co_so_thich=any(v == 2 for v in yc.so_thich.values()),
                    ngay_thua=sum(1 for n in ngay if n.get("so_diem", 0) <= 1 and not n.get("di_chuyen")),
                    tong=float(kq.get("tong", 0)), ma={x["ma"] for x in dd})

    def ai_giup_gi(self, ph):
        """LAP LAI cung chuyen KHONG dung AI (bo mo hinh hanh vi + ma tran cung ngay + khop cau + ca nhan hoa; chi con muc noi
        tieng + luat thuc te - giong ablation 'chi pho bien + luat' cua bao cao) va so sanh voi lich hien tai."""
        import dataclasses as _dc
        b, kq, yc = self.b, ph.kq, ph.yc
        if kq is None or kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        tuyen_l, nmv = ph.tuyen_lap or ([yc.vung], None)
        yc0 = _dc.replace(yc, diem_cau={}, ca_nhan={}, ca_nhan_ly_do={})
        goc = (b.w_hv, b.w_cung)
        b.w_hv, b.w_cung = 0.0, 0.0
        try:
            kq0 = lap_tuyen(b, yc0, tuyen_l, nmv)
        finally:
            b.w_hv, b.w_cung = goc
        if kq0.get("loi"):
            raise ValueError("Không lập được lịch so sánh: " + str(kq0["loi"]))
        a, c = self._so_lieu_lich(b, kq, yc), self._so_lieu_lich(b, kq0, yc)
        chi_ai = [b.dd[k]["ten"] for k in a["ma"] - c["ma"]]
        chi_kai = [b.dd[k]["ten"] for k in c["ma"] - a["ma"]]
        nhan_xet = []
        # chi neu KHAC BIET DO DUOC (khong suy dien ly do)
        if a["km_ngay"] < c["km_ngay"] - 0.5:
            nhan_xet.append(f"Lịch có AI gọn hơn: đi ít hơn {c['km_ngay'] - a['km_ngay']:.1f} km mỗi ngày.")
        elif a["km_ngay"] > c["km_ngay"] + 0.5:
            nhan_xet.append(f"Lịch có AI đi xa hơn {a['km_ngay'] - c['km_ngay']:.1f} km mỗi ngày.")
        if a["so_diem"] != c["so_diem"]:
            nhan_xet.append(f"Số điểm tham quan: {a['so_diem']} (có AI) so với {c['so_diem']} (không AI), cùng ngân sách và "
                            "thời gian.")
        if a["co_so_thich"] and a["hop_so_thich"] != c["hop_so_thich"]:
            nhan_xet.append(f"Số điểm đúng sở thích: {a['hop_so_thich']} (có AI) so với {c['hop_so_thich']} (không AI).")
        if a["ngay_thua"] < c["ngay_thua"]:
            nhan_xet.append(f"Ít ngày gần như trống hơn: {a['ngay_thua']} so với {c['ngay_thua']}.")
        if not chi_ai and not chi_kai:
            nhan_xet.append("Hai lịch chọn cùng các điểm – ở yêu cầu này, độ nổi tiếng và các ràng buộc đã quyết định gần hết; "
                            "AI chủ yếu ảnh hưởng thứ tự đi.")
        bo = lambda d: {k: v for k, v in d.items() if k != "ma"}  # noqa: E731
        ph.nk.ghi("ai_giup_gi", so_khac=len(chi_ai) + len(chi_kai))
        return sach(dict(co_ai=bo(a), khong_ai=bo(c), chi_co_ai=chi_ai, chi_khong_ai=chi_kai, nhan_xet=nhan_xet,
                         cach_khong_ai="chỉ độ nổi tiếng + luật thực tế (giờ mở cửa, ngân sách, km, an toàn); bỏ mô hình "
                                       "hành vi, ma trận cùng ngày, khớp câu, cá nhân hóa"))

    def vi_sao(self, ph, ma):
        """VI SAO DIEM ma KHONG CO TRONG LICH: kiem tra lan luot cac ly do THAT cua bo lap lich; khong co ly do cung -> hang
        diem thuong so voi diem thap nhat da duoc chon. Tra ve {ten, co_trong_lich, ly_do: [...], them_duoc}."""
        b, kq, yc = self.b, ph.kq, ph.yc
        if kq is None or kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        if not 0 <= ma < len(b.dd):
            raise ValueError("Không có địa điểm này")
        d = b.dd[ma]
        tuyen = kq.get("tuyen") or [yc.vung]
        o_ngay = [i for i, n in enumerate(kq["ngay"]) for x in n.get("lich", []) if x.get("ma") == ma]
        if o_ngay:
            return dict(ten=d["ten"], co_trong_lich=True, ly_do=[f"Đã có trong lịch ở ngày {o_ngay[0] + 1}."], them_duoc=False)
        ly, cung = [], False
        thu_di = [n.get("thu") for n in kq["ngay"] if n.get("vung", yc.vung) == d["vung"]]
        if d["vung"] not in tuyen:
            ly.append(f"Không thuộc nơi đến của chuyến đi ({self.vung.get(d['vung'], d['vung'])}).")
            cung = True
        if ma in b.loai_bo:
            ly.append("Đang tạm loại khỏi gợi ý: " + str(b.loai_bo[ma]))
            cung = True
        if ma in yc.tranh:
            ly.append("Bạn đã chọn không đi điểm này.")
            cung = True
        if yc.so_thich.get(d["nhom"], 1) == 0:
            ly.append(f"Bạn không thích nhóm “{d['nhom']}”.")
            cung = True
        if thu_di and all(t in d["nghi_so"] for t in thu_di):
            ly.append("Đóng cửa vào tất cả các ngày bạn ở đây (" + ", ".join(TEN_THU[t] for t in sorted(set(thu_di))) + ").")
            cung = True
        if ma in b.cha:
            ly.append(f"Đã được gộp trong lượt tham quan “{b.dd[b.cha[ma]]['ten']}”.")
            cung = True
        if d.get("chi_di_qua_app"):
            ly.append("Là đoạn đường / cây cầu chỉ đi qua, không xếp làm điểm dừng.")
            cung = True
        for n in kq["ngay"]:
            if d["ten"] in n.get("tranh_an_toan", {}):
                ly.append("An toàn: " + n["tranh_an_toan"][d["ten"]])
                cung = True
                break
        ve = b.ve_nhom(ma, yc)
        tran_ngay = max((float(n.get("tran", 0) or 0) for n in kq["ngay"]), default=0)
        if tran_ngay and ve > tran_ngay:
            ly.append(f"Vé cả nhóm {_so_tien(ve)} vượt mức chi tối đa một ngày ({_so_tien(tran_ngay)}).")
            cung = True
        if d.get("an"):
            ly.append("Điểm từ dữ liệu mở chưa đủ tin cậy để tự xếp (độ nổi tiếng ước lượng thấp hoặc chưa có 2 nguồn xác "
                      "nhận) – bạn vẫn có thể thêm.")
        if not cung:
            # DIEM THUONG: dung dung ham cua bo lap lich, ngu canh dau ngay cua vung diem nay
            ds = b.dia_diem_vung(d["vung"], yc.gom_tu_dong)
            if ma not in ds:
                ds = ds + [ma]
            th, mh, pb = b.phan_thuong(_rep(yc, vung=d["vung"]), ds, None, yc.gio_bat_dau / 60,
                                       thu_di[0] if thu_di else yc.thu_bat_dau)
            vt = {k: i for i, k in enumerate(ds)}
            chon = [x["ma"] for n in kq["ngay"] for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"
                    and x["ma"] in vt]
            hang = 1 + int((th > th[vt[ma]]).sum())
            if chon:
                thap = min(chon, key=lambda k: th[vt[k]])
                ly.append(f"Xếp hạng {hang}/{len(ds)} theo điểm thưởng của bộ lập lịch (độ nổi tiếng, mô hình hành vi, sở "
                          f"thích); điểm thấp nhất đã được chọn là “{b.dd[thap]['ten']}” (hạng "
                          f"{1 + int((th > th[vt[thap]]).sum())}). Lịch đã đủ thời gian / ngân sách cho các điểm cao hơn.")
            if pb[vt[ma]] == 0 and not d.get("mo_rong"):
                ly.append("Chưa có lịch trình tour hay ảnh du khách nào ghé điểm này.")
            gan = min((float(np.ravel(km_duong(d["lat"], d["lon"], np.array([x["lat"]]), np.array([x["lon"]])))[0])
                       for n in kq["ngay"] for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"), default=None)
            if gan is not None and gan > 15:
                ly.append(f"Cách các điểm trong lịch ít nhất {gan:.0f} km – thêm vào sẽ tốn nhiều thời gian di chuyển.")
        return dict(ten=d["ten"], co_trong_lich=False, ly_do=ly or ["Không tìm thấy lý do cụ thể."],
                    them_duoc=not cung, ma=int(ma))

    # ------------------------------------------------------------------ CHE DO TRONG CHUYEN: LAP LAI PHAN CON LAI HOM NAY
    def lap_lai_hom_nay(self, ph, i_ngay, gio, da_xong, ly_do, thich=()):
        """Dang di: tu VI TRI HIEN TAI (diem vua xong, hoac noi xuat phat) va GIO HIEN TAI, lap lai phan con lai cua ngay
        i_ngay - giu moi rang buoc (gio mo cua, ngan sach CON LAI cua ngay, ve khach san). ly_do: 'tre' (giu cac diem con
        lai neu kip), 'mua' (tranh MOI diem ngoai troi cua vung), 'met' (toi da 3 diem con lai, di thong tha). Diem da di giu nguyen o dau
        lich; tong chi phi ca chuyen khong tang (ngay moi chi tieu toi da phan con lai cua ngay cu)."""
        import copy
        from lap_lich_vn import NHOM_NGOAI_TROI, _phut, replace as _rep
        b, kq, yc = self.b, ph.kq, ph.yc
        if kq is None or kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        if not 0 <= i_ngay < len(kq["ngay"]):
            raise ValueError("Ngày không hợp lệ")
        self._ghi_lich_su(ph, f"lập lại phần còn lại ngày {i_ngay + 1}")
        ng = kq["ngay"][i_ngay]
        lich = ng.get("lich", [])
        dd = [x for x in lich if x.get("loai_nut") == "dia_danh"]
        da = set(int(k) for k in da_xong)
        vt_cuoi = max((i for i, x in enumerate(lich) if x.get("loai_nut") == "dia_danh" and x["ma"] in da), default=-1)
        xong = [x for x in lich[:vt_cuoi + 1] if x.get("loai_nut") == "dia_danh"]
        con = [x for x in dd if x not in xong]
        vung = ng.get("vung") or yc.vung
        khu = b.khu_o(vung)
        khu_gan = lambda la, lo: (int(np.argmin([(la - k[1]) ** 2 + (lo - k[2]) ** 2 for k in khu])) if khu else 0)  # noqa: E731
        # vi tri hien tai: diem vua xong; chua xong diem nao -> noi xuat phat (nut DAU TIEN co toa do - nut dau co the la
        # bua sang, khong co toa do); khong co nut nao -> khach san mac dinh cua vung
        o = xong[-1] if xong else next((x for x in lich if "lat" in x), None)
        if o is None:
            k_ = b.ks_mac_dinh(vung)
            o = dict(ten=k_[0], lat=k_[1], lon=k_[2])
        goc = (("Vị trí hiện tại – " + o["ten"]) if xong else o["ten"], float(o["lat"]), float(o["lon"]),
               khu_gan(float(o["lat"]), float(o["lon"])), "vi_tri")
        kt = next((x for x in reversed(lich) if x.get("loai_nut") == "ket_thuc"), None)
        dich = ((kt["ten"], float(kt["lat"]), float(kt["lon"]), khu_gan(float(kt["lat"]), float(kt["lon"])), "ks")
                if kt else b.ks_mac_dinh(vung))
        tranh = list(yc.tranh)
        if ly_do == "mua":                              # tranh MOI diem ngoai troi cua vung (khong chi diem dang co trong
            tranh += [k for k in b.dia_diem_vung(vung)     # lich - bo lap lich se lay diem ngoai troi khac thay vao)
                      if b.dd[k]["nhom"] in NHOM_NGOAI_TROI]
        yc_ngay = _rep(yc, vung=vung, gio_bat_dau=max(_phut(gio), yc.gio_bat_dau), tranh=tranh)
        if ly_do == "met":
            yc_ngay = _rep(yc_ngay, toi_da_diem=max(1, min(3, len(con) - 1)), thong_tha=True)   # toi da 3 diem con lai
        bat_buoc = [] if ly_do == "met" else [x["ma"] for x in con if x["ma"] not in tranh]
        chi_xong = sum(float(x.get("tien_ve", 0) or 0) + float(x.get("tien_xe", 0) or 0) for x in xong)
        tran = max(0.0, float(ng.get("chi_phi", 0)) - chi_xong)
        da_tham = {x["ma"] for j, n_ in enumerate(kq["ngay"]) if j != i_ngay for x in n_.get("lich", [])
                   if x.get("loai_nut") == "dia_danh"} | {x["ma"] for x in xong}
        b.truoc_chuyen = [x["ma"] for n_ in kq["ngay"][:i_ngay] for x in n_.get("lich", []) if x.get("loai_nut") == "dia_danh"]
        b.dat_thoi_tiet(yc, getattr(b, "ngay_lech", 0) + i_ngay, vung)
        b.khong_gui_do = True
        try:
            ng2 = b.lap_ngay(yc_ngay, ng["thu"], tran, da_tham, [x["ma"] for x in xong][-3:], bat_buoc, goc, dich)
        finally:
            b.khong_gui_do = False
        if ng2.get("loi") and not ng2.get("lich"):
            raise ValueError("Không lập lại được phần còn lại: " + str(ng2["loi"]))
        b.gan_quan_an(yc_ngay, ng2, set(), an_sang=False)
        moi = copy.deepcopy(ng)
        dau = [dict(x, da_xong=True) if x.get("loai_nut") == "dia_danh" else x for x in lich[:vt_cuoi + 1]] if xong else []
        than = [x for x in ng2.get("lich", []) if not (xong and x.get("loai_nut") == "xuat_phat")]
        moi.update(lich=dau + than, chi_phi=chi_xong + float(ng2.get("chi_phi", 0)), so_diem=len(xong) + ng2.get("so_diem", 0),
                   tien_ve=sum(float(x.get("tien_ve", 0) or 0) for x in xong) + float(ng2.get("tien_ve", 0)),
                   tien_xe=sum(float(x.get("tien_xe", 0) or 0) for x in xong) + float(ng2.get("tien_xe", 0)),
                   loi=ng2.get("loi"), thoi_tiet=b.tt_hom_nay if b.thuc_te else ng.get("thoi_tiet"),
                   lap_lai=dict(gio=gio, ly_do=ly_do))
        chenh = moi["chi_phi"] - float(ng.get("chi_phi", 0))
        kq = dict(kq, ngay=[moi if j == i_ngay else n_ for j, n_ in enumerate(kq["ngay"])])
        kq["bien_doi"] += chenh
        kq["tong"] += chenh
        kq["con_du"] = kq["ngan_sach"] - kq["tong"]
        assert kq["tong"] <= kq["ngan_sach"] + 1, "vuot ngan sach"
        ph.kq = kq
        ph.nk.ghi("lap_lai_hom_nay", ngay=i_ngay, gio=gio, ly_do=ly_do, so_xong=len(xong),
                  bo=[b.dd[x["ma"]]["ten"] for x in con if x["ma"] not in {y.get("ma") for y in than}])
        return self.ket_qua(ph, list(thich))

    # ------------------------------------------------------------------ TIM VA THEM DIEM BAT KY (A3)
    def tim_nhanh(self, q, n=8):
        """🔎 TIM NHANH TOAN APP (25/11/2026; o tim "Ctrl+K" cua Wanderlog / Google Maps): vung (ten / ma) + dia diem moi vung
        (bo dau; chua cum -> uu tien bat dau bang cum, roi noi tieng; khong co thi khop mo difflib tren ten). Bo diem bi loai."""
        import difflib
        from tim_kiem_cau import bo_dau
        q = " ".join(bo_dau(q).split())
        if len(q) < 2:
            return dict(vung=[], dia_diem=[])
        b = self.b
        dem = getattr(self, "_ten_tim_nhanh", None)
        if dem is None or dem[0] != len(b.dd):
            if not hasattr(self, "_ten_hien"):
                from ten_hien_thi import nap_ban_do
                self._ten_hien = nap_ban_do()
            ten = [" ".join(bo_dau(self._ten_hien.get(d["ten"], d["ten"])).split()) for d in b.dd]
            goc = [" ".join(bo_dau(d["ten"]).split()) for d in b.dd]
            dem = (len(b.dd), ten, goc)
            self._ten_tim_nhanh = dem
        _, ten, goc = dem
        vung = [dict(ma=v, ten=t) for v, t in self.vung.items()
                if q in " ".join(bo_dau(t).split()) or q in v.replace("_", " ")][:4]
        trung = [k for k in range(len(ten)) if (q in ten[k] or q in goc[k]) and k not in b.loai_bo]
        if not trung and len(q) >= 4:
            mo = set(difflib.get_close_matches(q, set(ten) | set(goc), n=n * 2, cutoff=0.72))
            trung = [k for k in range(len(ten)) if (ten[k] in mo or goc[k] in mo) and k not in b.loai_bo]
        trung.sort(key=lambda k: (not (ten[k].startswith(q) or goc[k].startswith(q) or f" {q}" in f" {ten[k]}"),
                                  bool(b.dd[k].get("an")), -float(b.so_tour[k])))
        out = [dict(ma=int(k), ten=b.dd[k]["ten"], nhom=b.dd[k]["nhom"], bieu_tuong=BIEU_TUONG.get(b.dd[k]["nhom"], "📍"),
                    vung=b.dd[k]["vung"], ten_vung=self.vung.get(b.dd[k]["vung"], b.dd[k]["vung"])) for k in trung[:n]]
        return dict(vung=vung, dia_diem=out)

    def tim_diem(self, v, q, n=12):
        """tim theo TEN (bo dau, khop mo) trong MOI diem cua vung, KE CA diem an cua danh muc mo rong -> the dia diem;
        diem chon se thanh diem bat buoc (bo lap lich xep duoc ca diem an khi bat buoc)."""
        import difflib
        from tim_kiem_cau import bo_dau
        q = " ".join(bo_dau(q).split())
        if len(q) < 2:
            return []
        b, ra = self.b, []
        if not hasattr(self, "_ten_hien"):                   # ten hien thi tieng Viet (ten_hien_thi.py) -> tim duoc ca ten do
            from ten_hien_thi import nap_ban_do
            self._ten_hien = nap_ban_do()
        for k, d in enumerate(b.dd):
            if d["vung"] != v:
                continue
            # chua nguyen cum -> chac; khop mo chi khi du giong (ten ngan de trung nham: 'ba na' ~ 'cua ngan' 0,6)
            s_ = 0.0
            for ten_ in filter(None, (d["ten"], self._ten_hien.get(d["ten"]))):
                t = " ".join(bo_dau(ten_).split())
                s_ = max(s_, 1.0 if q in t else difflib.SequenceMatcher(None, q, t).ratio())
            if s_ >= (0.85 if len(q) <= 6 else 0.72):
                ra.append((s_, -float(b.so_tour[k]), k))
        out, ly_do_da_neu = [], set()
        for s_, _, k in sorted(ra, reverse=True)[:n]:
            d = b.dd[k]
            if k in b.loai_bo:                       # diem bi loai (ra soat du lieu / xac minh): neu LY DO thay vi im lang
                if str(b.loai_bo[k]).startswith("Không phải điểm tham quan") or b.loai_bo[k] in ly_do_da_neu:
                    continue
                ly_do_da_neu.add(b.loai_bo[k])
                out.append(dict(ma=int(k), ten=d["ten"], khong_xep=str(b.loai_bo[k])))
                continue
            chips = [("🆕 từ dữ liệu mở – giá, giờ ước lượng", "xu")] if d.get("mo_rong") else []
            out.append(dict(self.the_dia_diem(k, [], chips), an=bool(d.get("an"))))
        return out

    # ------------------------------------------------------------------ GHEP TUYEN CHO VUNG IT DIEM (A4)
    def so_diem_vung(self, v):
        b = self.b
        return sum(1 for k in b.dia_diem_vung(v) if k not in b.cha and not b.dd[k].get("chi_di_qua_app"))

    def goi_y_ghep(self, tuyen, so_ngay, thang, ngay_thua=0, n=2):
        """tuyen it diem so voi so ngay, HOAC lich da lap co ngay chi 0-1 diem (ngay_thua; bo lap lich khong dung het
        diem vi gio mo cua / quang duong / ngan sach) -> [vung lan can nen ghep]: xep bang mo hinh goi y vung (biet vung
        da chon), loc khoang cach + so diem; kem bang chung so du khach den ca 2 noi."""
        co = sum(self.so_diem_vung(v) for v in tuyen)
        # 23/11/2026: CHI goi y ghep khi vung THIEU diem. Vung du diem ma co ngay 0-1 diem la do tien / quang duong (vd
        # Da Nang 10 trieu: ngay 3 chi My Son vi taxi + ve da het muc chi ngay) -> ghep them vung xa chi ton them, khong giup
        if not tuyen or co >= DIEM_MOI_NGAY * int(so_ngay):
            return None
        cp, cuoi = self.b.cp, tuyen[-1]
        la, lo = float(cp.loc[cuoi, "khach_san_lat"]), float(cp.loc[cuoi, "khach_san_lon"])
        km = lambda w: float(6371 * 2 * np.arcsin(np.sqrt(np.sin(np.radians(float(cp.loc[w, "khach_san_lat"]) - la) / 2) ** 2  # noqa: E731
                             + np.cos(np.radians(la)) * np.cos(np.radians(float(cp.loc[w, "khach_san_lat"])))
                             * np.sin(np.radians(float(cp.loc[w, "khach_san_lon"]) - lo) / 2) ** 2)))
        ung = [w for w in cp.index if w not in tuyen and km(w) <= KM_GHEP_TOI_DA and self.so_diem_vung(w) >= SO_DIEM_VUNG_GHEP]
        if not ung:
            return dict(so_diem=co, can=DIEM_MOI_NGAY * int(so_ngay), ngay_thua=int(ngay_thua), vung=[])
        thu_tu = []
        if self.gyv is not None:
            try:
                thu_tu = [w for w, _, _ in self.gyv.xep(int(thang), None, n=len(cp.index), chi_vung=set(ung), truoc=list(tuyen))]
            except Exception:                                    # noqa: BLE001
                thu_tu = []
        thu_tu += sorted((w for w in ung if w not in thu_tu), key=km)
        ra = []
        for w in thu_tu[:n]:
            cd = self.gyv.cung_den(cuoi, w) if self.gyv is not None else 0
            ra.append(dict(ma=w, ten=self.vung.get(w, w), km=round(km(w)), so_diem=self.so_diem_vung(w), cung_den=int(cd)))
        return dict(so_diem=co, can=DIEM_MOI_NGAY * int(so_ngay), ngay_thua=int(ngay_thua), vung=ra)

    # ------------------------------------------------------------------ THU NGHIEM SO SANH MU 2 LICH
    def goi_lich_gon(self, kq):
        """lich gon cho so sanh: chi diem tham quan, gio, ve, km - KHONG kem ly do / goi y (tranh lo cau hinh)."""
        if kq.get("loi"):
            return dict(loi=kq["loi"])
        ngay = []
        for i, n in enumerate(kq["ngay"]):
            dd = [x for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]
            ngay.append(dict(so=i + 1, thu=TEN_THU[n["thu"]], loi=n.get("loi"),
                             km=round(sum(float(x.get("km") or 0) for x in n.get("lich", [])), 1),
                             muc=[dict(gio=x.get("gio"), roi=x.get("roi"), ten=x["ten"], nhom=x.get("nhom"),
                                       bieu_tuong=BIEU_TUONG.get(x.get("nhom"), "📍"),
                                       anh=self.kp.anh_cua(x["ma"]) or self.anh_minh_hoa(x["ma"]),
                                       gia_ve=x.get("gia_ve", 0), tham_quan=x.get("tham_quan")) for x in dd]))
        return sach(dict(tong=kq["tong"], ngan_sach=kq["ngan_sach"], ngay=ngay))

    def the_cham(self, v):
        """~10 dia diem DA DANG NHOM cua vung de nguoi dung danh dau thich / khong thich (thu nghiem ca nhan hoa):
        lan luot lay diem pho bien nhat cua tung nhom (thu tu nhom ngau nhien) -> khong chi toan diem cung loai."""
        ung = [k for k in self.kp.pho_bien(v, n=60) if not self.b.dd[k].get("chi_di_qua_app")]
        theo_nhom = {}
        for k in ung:
            theo_nhom.setdefault(self.b.dd[k]["nhom"], []).append(k)
        nhom = list(theo_nhom)
        self.rng.shuffle(nhom)
        chon = []
        while len(chon) < SO_THE_CHAM and any(theo_nhom.values()):
            for g in nhom:
                if theo_nhom[g] and len(chon) < SO_THE_CHAM:
                    chon.append(theo_nhom[g].pop(0))
        return [self.the_dia_diem(k, []) for k in chon]

    def so_sanh_tao(self, ph, vung, so_ngay, so_nguoi, ngan_sach, ngay_bd, thich, hang="3sao", an="trung_binh",
                    phuong_tien="taxi", kieu="mo_hinh", thich_ma=(), che_ma=()):
        """lap 2 lich cho CUNG yeu cau bang 2 cau hinh, xao thu tu ngau nhien. Goi khi DA giu ph.khoa va self.khoa_lap.
        kieu='mo_hinh': day_du / chi_pho_bien; kieu='ca_nhan': co / khong ho so dung tu thich_ma, che_ma (ma dia diem)."""
        import time
        import uuid
        from ca_nhan_hoa import HoSo
        ngay = dt.date.fromisoformat(ngay_bd)
        st_, the = self.yc_so_thich(thich)
        yc = YeuCauVN(vung=vung, so_ngay=int(so_ngay), so_dem=int(so_ngay) - 1, so_nguoi=int(so_nguoi),
                      ngan_sach=float(ngan_sach), hang_ks=hang, muc_an=an, so_thich=st_, the=the,
                      thu_bat_dau=ngay.weekday(), thang=ngay.month, ngay_bat_dau=ngay.isoformat(), phuong_tien=phuong_tien)
        b = self.b
        thich_ma = [int(k) for k in thich_ma if 0 <= int(k) < len(b.dd) and b.dd[int(k)]["vung"] == vung]
        che_ma = [int(k) for k in che_ma if 0 <= int(k) < len(b.dd) and b.dd[int(k)]["vung"] == vung]
        if kieu == "ca_nhan":
            if not thich_ma and not che_ma:
                raise ValueError("Hãy đánh dấu ít nhất một địa điểm bạn thích hoặc không thích")
            hs = HoSo(b)
            for k in thich_ma:
                hs.cap_nhat("giu", k)
            for k in che_ma:
                hs.cap_nhat("bo", k)
            cau_hinh = {"ca_nhan": dataclasses.replace(yc, ca_nhan=hs.he_so()), "khong_ca_nhan": yc}
        else:
            cau_hinh = {ch: yc for ch in CAU_HINH_SO_SANH}
        thu_tu = list(cau_hinh)
        self.rng.shuffle(thu_tu)
        kq = {}
        for ch in thu_tu:
            goc = (b.w_hv, b.w_cung)
            b.w_hv = CAU_HINH_SO_SANH.get(ch, {}).get("w_hv", goc[0])
            b.w_cung = CAU_HINH_SO_SANH.get(ch, {}).get("w_cung", goc[1])
            try:
                kq[ch] = lap_tuyen(b, cau_hinh[ch], [vung])
            finally:
                b.w_hv, b.w_cung = goc
        ma_lich = {ch: [x["ma"] for n in k.get("ngay", []) for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]
                   for ch, k in kq.items()}
        ds = {ch: [b.dd[k]["ten"] for k in m] for ch, m in ma_lich.items()}
        s1, s2 = (set(ds[c]) for c in thu_tu)
        jac = len(s1 & s2) / len(s1 | s2) if s1 | s2 else 1.0
        yeu_cau = dict(kieu=kieu, vung=vung, so_ngay=int(so_ngay), so_nguoi=int(so_nguoi), ngan_sach=float(ngan_sach),
                       ngay_bd=ngay_bd, so_thich=list(thich), hang=hang, an=an, phuong_tien=phuong_tien)
        if kieu == "ca_nhan":
            yeu_cau.update(thich=[b.dd[k]["ten"] for k in thich_ma], che=[b.dd[k]["ten"] for k in che_ma],
                           dem={ch: dict(thich=len(set(m) & set(thich_ma)), che=len(set(m) & set(che_ma)), so_diem=len(m))
                                for ch, m in ma_lich.items()})
        ph.so_sanh = dict(ma=uuid.uuid4().hex[:12], thu_tu=thu_tu, ds=[ds[c] for c in thu_tu], jaccard=round(jac, 4),
                          t=time.time(), yeu_cau=yeu_cau)
        ph.nk.ghi("so_sanh_hien", vung=vung, ma_ss=ph.so_sanh["ma"], kieu=kieu)
        return dict(ma=ph.so_sanh["ma"], ten_vung=self.vung.get(vung, vung), giong_het=jac >= 1.0,
                    lich=[self.goi_lich_gon(kq[c]) for c in thu_tu], so_da_lam=ph.so_lan_so_sanh)

    def so_sanh_chon(self, ph, ma, chon, diem_1, diem_2, ly_do=""):
        import time
        ss = ph.so_sanh
        if ss is None or ss["ma"] != ma:
            raise ValueError("Lần so sánh đã hết hạn – hãy lập lại hai lịch")
        da_ghi = ph.nk.ghi_so_sanh(ma, ss["yeu_cau"], ss["thu_tu"], ss["ds"], ss["jaccard"], int(chon), (diem_1, diem_2),
                                   (ly_do or "").strip()[:1000], round(time.time() - ss["t"], 1))
        ph.so_sanh = None
        ph.so_lan_so_sanh += 1
        return dict(ok=True, da_ghi=da_ghi, so_da_lam=ph.so_lan_so_sanh)

    def _lap(self, b, yc, *a):
        """lap_tuyen voi cau hinh lich NHIEU NGAY da chon (NHIEU_NGAY + mo hinh bao gom); lich 1 ngay giu nguyen."""
        if yc.so_ngay < 2 or getattr(self, "_bg", None) is None:
            return lap_tuyen(b, yc, *a)
        goc = (b.w_hv, b.w_cung, b.bao_gom)
        b.w_hv, b.w_cung, b.bao_gom = NHIEU_NGAY["w_hv"], NHIEU_NGAY["w_cung"], self._bg
        try:
            return lap_tuyen(b, yc, *a)
        finally:
            b.w_hv, b.w_cung, b.bao_gom = goc

    # ------------------------------------------------------------------ TAI KHOAN: luu / mo lai lich, ho so so thich
    @staticmethod
    def trang_thai_lich(ph):
        if ph.kq is None or ph.kq.get("loi"):
            raise ValueError("Chưa có lịch trình để lưu")
        return dict(kq=ph.kq, yc=ph.yc, tuyen_lap=ph.tuyen_lap, bat_buoc=list(ph.bat_buoc_nguoi_dung),
                    da_chot=ph.da_chot, sao=ph.sao)

    def mo_lai_lich(self, ph, tt, thich=()):
        """dua lich da luu vao phien -> sua tiep (Thich / Doi / Bo), xuat .ics, che do dang di nhu lich vua lap."""
        ph.kq, ph.yc, ph.tuyen_lap = tt["kq"], tt["yc"], tt.get("tuyen_lap")
        ph.bat_buoc_nguoi_dung = list(tt.get("bat_buoc", []))
        ph.da_chot, ph.sao = bool(tt.get("da_chot")), tt.get("sao")
        ph.lich_su, ph.hieu, ph.cau, ph.nguon_lich = [], None, None, "da_luu"
        ph.nk.lich_moi()
        return self.ket_qua(ph, list(thich))

    # ------------------------------------------------------------------ DU BAO DOI SAU KHI LAP (lich da luu, muc 7)
    # Moi ngay cua lich luu du bao LUC LAP (n["thoi_tiet"]; None / muc_mua None = ngoai han -> lap theo khi hau). Truoc /
    # trong chuyen (ngay con trong HAN_MUA): so voi du bao moi (thoi_tiet.thay_doi) hoac, neu luc lap chua co du bao,
    # bao khi du bao moi co mua to / bien dong / nang nong. Chi la NHAC - nguoi dung tu chon lap lai.
    MUA_TO_NHAC = 0.5

    def kiem_du_bao(self, kq, ngay_bd):
        from lap_lich_vn import NHOM_NGOAI_TROI
        from thoi_tiet import HAN_MUA, ngay_du_bao, thay_doi
        if not ngay_bd or not kq or not kq.get("ngay"):
            return []
        bd, hn = dt.date.fromisoformat(str(ngay_bd)[:10]), dt.date.today()
        ra = []
        for i, n in enumerate(kq["ngay"]):
            d = bd + dt.timedelta(days=i)
            if not 0 <= (d - hn).days <= HAN_MUA:
                continue
            vung = n.get("vung") or (kq.get("tuyen") or [None])[0]
            moi = ngay_du_bao(vung, d) if vung else None
            if not moi or moi.get("muc_mua") is None:
                continue
            cu = n.get("thoi_tiet")
            ngoai = [x["ten"] for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh" and x.get("nhom") in NHOM_NGOAI_TROI]
            if cu and cu.get("muc_mua") is not None:
                ly = thay_doi(cu, moi)
                xau = (moi["muc_mua"] or 0) >= self.MUA_TO_NHAC or moi.get("bien_dong") or moi.get("nang_nong")
                if ly and not xau and (cu.get("muc_mua") or 0) < self.MUA_TO_NHAC:
                    ly = []                                    # doi nhung van tot -> khong lam phien
            else:
                ly = []
                if (moi["muc_mua"] or 0) >= self.MUA_TO_NHAC:
                    ly.append(f"dự báo mưa to ban ngày (mức {moi['muc_mua']:.2f})")
                if moi.get("bien_dong"):
                    ly.append("biển động")
                if moi.get("nang_nong"):
                    ly.append("nắng nóng ≥ 35 °C")
                if ly:
                    ly.append("lúc lập lịch ngày này còn xa nên xếp theo khí hậu trung bình")
            if ly:
                ra.append(dict(i_ngay=i, ngay=d.isoformat(), vung=vung, ten_vung=self.vung.get(vung, vung), ly_do=ly,
                               mo_ta=moi.get("mo_ta"), muc_mua=moi.get("muc_mua"), tmax=moi.get("tmax"),
                               diem_ngoai_troi=ngoai[:6], nen_lap_lai=bool(ngoai) or bool(moi.get("bien_dong"))))
        return sach(ra)

    def lap_lai_theo_du_bao(self, ph, tt):
        """mo lai lich da luu vao phien roi LAP LAI voi du bao hien tai (giu tuyen, so ngay, ngan sach, diem nguoi dung da
        chon) -> lich moi trong phien (nguoi dung bam 'Cap nhat lich da luu' de ghi)."""
        self.mo_lai_lich(ph, tt)
        self._ghi_lich_su(ph, "lập lại theo dự báo mới")
        tuyen, nmv = ph.tuyen_lap or ([ph.yc.vung], None)
        cu = {i: [x.get("ten") for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"] for i, n in enumerate(ph.kq["ngay"])}
        yc = _rep(ph.yc, bat_buoc=list(ph.bat_buoc_nguoi_dung), nguoi_chon=list(ph.bat_buoc_nguoi_dung))
        ph.nk.ghi("lap_lai_du_bao", tuyen=list(tuyen))
        kq = self._lap(self.b, yc, list(tuyen), nmv)
        self._luu_lich(ph, kq, yc, list(tuyen), nmv)
        doi = [i + 1 for i, n in enumerate(kq.get("ngay", []))
               if [x.get("ten") for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"] != cu.get(i)]
        return self.ket_qua(ph, []), doi

    @staticmethod
    def nap_ho_so_dict(ph, d, gop=True):
        """gop ho so cua tai khoan voi ho so cua phien (giu trong so co do lon lon hon) -> khong mat cac lan chon truoc
        khi dang nhap."""
        cu = dict(ph.hs.w) if gop else {}
        ph.hs.tu_dict(d)
        for k, v in cu.items():
            if abs(v) > abs(ph.hs.w.get(k, 0.0)):
                ph.hs.w[k] = v

    # ------------------------------------------------------------------ QUAN TRI: sua du lieu dia diem (ap ngay)
    @staticmethod
    def _va_tu_sua(truong, gia_tri, ly_do=""):
        """chinh sua cua quan tri -> cac truong cua b.dd[k] can dat ('loai_bo' = ly do / None; '_nhan' = nhan tin cay)."""
        from lap_lich_vn import _phut
        nhan = "quản trị viên sửa" + (f": {ly_do}" if ly_do else "")
        if truong == "gia_ve":
            try:
                g = float(gia_tri)
            except (TypeError, ValueError):
                raise ValueError("Giá vé phải là số") from None
            if not 0 <= g <= 50_000_000:
                raise ValueError("Giá vé phải từ 0 đến 50 triệu")
            va = {"gia_ve": g, "_nhan": nhan}
            # 02/12/2026: ly do co duong link (trang nguon cua gia moi) -> thay nguon cua diem: trang chi tiet / tro ly
            # ghi dung ten trang nguon moi thay vi nguon cu (huy chinh sua -> _chup tra lai nguon cu)
            url = re.search(r"https?://[^\s;,)]+", ly_do or "")
            if url:
                va["nguon"] = url.group(0).rstrip(".")
            return va
        if truong == "mo_dong":
            m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*-\s*(\d{1,2}):(\d{2})\s*", str(gia_tri))
            if not m or int(m[1]) > 23 or int(m[3]) > 24 or int(m[2]) > 59 or int(m[4]) > 59:
                raise ValueError("Giờ mở cửa dạng 07:30-17:00")
            mo, dong = f"{int(m[1]):02d}:{m[2]}", f"{int(m[3]):02d}:{m[4]}"
            if _phut(dong) <= _phut(mo):
                raise ValueError("Giờ đóng cửa phải sau giờ mở cửa")
            return {"mo": mo, "dong": dong, "mo_phut": _phut(mo), "dong_phut": _phut(dong), "_nhan": nhan}
        if truong == "phut":
            try:
                p = float(gia_tri)
            except (TypeError, ValueError):
                raise ValueError("Thời lượng phải là số phút") from None
            if not 10 <= p <= 600:
                raise ValueError("Thời lượng tham quan từ 10 đến 600 phút")
            return {"phut": p}
        if truong == "an":
            return {"an": True}
        if truong == "loai_bo":
            return {"loai_bo": "quản trị viên loại khỏi gợi ý" + (f": {ly_do}" if ly_do else "")}
        if truong == "hien_lai":
            return {"an": False, "loai_bo": None}
        raise ValueError("Trường không sửa được")

    VUNG_CP = "__chi_phi_vung__"                     # ten gia: chinh sua bang chi phi vung (b.cp) thay vi 1 dia diem
    VUNG_LV = "__lien_vung__"                        # ten gia: thay toan bo bang chuyen lien vung (b.lien_vung)

    @staticmethod
    def _nhom_lien_vung(rows):
        ra = {}
        for r in rows:
            ra.setdefault((r["tu_vung"], r["den_vung"]), []).append(r)
        return ra

    def dat_lien_vung(self, rows):
        """rows = moi chuyen con hieu luc (doc lai CSDL sau khi them / go) -> ap ngay cho lich lap sau."""
        self.cho()
        self.phat_va("", self.VUNG_LV, {"ds": self._nhom_lien_vung(rows)})

    @staticmethod
    def _ap_va(b, vung, ten, va):
        if ten == DichVu.VUNG_LV:
            b.lien_vung = va["ds"]
            return
        if ten == DichVu.VUNG_CP:                     # chi phi vung: khach san / an uong / taxi
            for f_, v_ in va.items():
                if vung in b.cp.index and f_ in b.cp.columns:
                    b.cp.loc[vung, f_] = float(v_)
            return
        for k, r in enumerate(b.dd):
            if r["vung"] != vung or r["ten"] != ten:
                continue
            for f_, v_ in va.items():
                if f_ == "_nhan":
                    tc = str(r.get("muc_tin_cay", ""))
                    r["muc_tin_cay"] = (tc.split("; quản trị viên sửa")[0] + "; " + v_).strip("; ")
                elif f_ == "loai_bo":
                    if v_:
                        b.loai_bo[k] = v_
                    else:
                        b.loai_bo.pop(k, None)
                else:
                    r[f_] = v_

    @staticmethod
    def _chup(b, vung, ten, va):
        """gia tri hien tai cua cac truong ma 'va' se doi (de huy chinh sua); nhan tin cay luu o 'muc_tin_cay'."""
        for k, r in enumerate(b.dd):
            if r["vung"] == vung and r["ten"] == ten:
                cu = {}
                for f_ in va:
                    if f_ == "loai_bo":
                        cu[f_] = b.loai_bo.get(k)
                    elif f_ == "_nhan":
                        cu["muc_tin_cay"] = r.get("muc_tin_cay", "")
                    else:
                        cu[f_] = r.get(f_)
                return cu
        raise ValueError("Không có địa điểm này")

    def phat_va(self, vung, ten, va):
        """ap ngay vao ban goc; cac ban sao trong kho nhan khi duoc muon lan sau (khoa_lap)."""
        with self._khoa_va:
            self._ap_va(self._b0, vung, ten, va)
            self._ds_va.append((vung, ten, va))

    def sua_dia_diem(self, vung, ten, truong, gia_tri, ly_do):
        """-> gia tri cu (de huy). Kiem tra hop le TRUOC khi ghi CSDL."""
        self.cho()
        va = self._va_tu_sua(truong, gia_tri, ly_do)
        cu = self._chup(self._b0, vung, ten, va)
        self.phat_va(vung, ten, va)
        return cu

    def huy_sua_dia_diem(self, vung, ten, cu):
        if cu:
            self.phat_va(vung, ten, dict(cu))

    # ------------------------------------------------------------------ QUAN TRI: them dia diem moi
    # Diem moi luu tai_khoan.db (dia_diem_them) va vao bo lap lich khi NAP (khoi dong / nap_lai): no la them 1 dong vao
    # moi ma tran theo chi so (cung ngay, hanh vi, vector, kham pha...) nen khong chen nong vao cac ban dang chay. Diem
    # noi vao CUOI -> chi so diem cu khong doi -> phien nguoi dung giu nguyen sau khi nap lai. Go diem: an ngay (loai_bo)
    # + khong nap lan sau.
    @staticmethod
    def _tai_lieu_dd(x):
        """tai lieu mo ta nhu diem mo rong (tao_vector_ung_dung.mo_rong) + mo ta cua quan tri neu co."""
        return f"{x['ten']}. Loại: {x['nhom']}." + (f" {x['mo_ta']}" if x.get("mo_ta") else "")

    def ma_hoa_tai_lieu(self, tl):
        """vector tai lieu bang CUNG mo hinh cua tep vector (may chu nhung, 'cac_cau') -> list; may chu khong chay -> None."""
        try:
            req = urllib.request.Request(MAY_CHU_NHUNG, data=json.dumps({"cac_cau": [tl], "la_cau_hoi": False}).encode(
                "utf-8"), headers={"Content-Type": "application/json"})
            v = json.loads(urllib.request.urlopen(req, timeout=20).read())["vecs"][0]
            return [round(float(a), 6) for a in v]
        except Exception:                                        # noqa: BLE001
            return None

    def _nap_diem_tinh(self):
        """DIEM THEM TINH (data_vn/toan_quoc/dia_diem_them_tinh.csv, co nguon + ly do; vd 21/11/2026 tach 'Song Huong' thanh
        dao bo song (mien phi, diem cu) + 'Di thuyen rong tren song Huong' (diem moi)). Noi vao CUOI danh muc TRUOC diem
        quan tri them, cung co che (_noi_diem_them) -> chi so diem cu khong doi, mo hinh hanh vi khong anh huong. id am.
        Vector mo ta luu dem o dia_diem_them_tinh_vec.json (theo tai lieu) de khong phai ma hoa lai moi lan khoi dong."""
        import csv as _csv
        if not os.path.exists(F_DIEM_TINH):
            return []
        try:
            vec = json.load(open(F_DIEM_TINH_VEC, encoding="utf-8"))
        except (OSError, ValueError):
            vec = {}
        ds, moi = [], False
        for i, r in enumerate(_csv.DictReader(open(F_DIEM_TINH, encoding="utf-8")), 1):
            x = dict(id=-i, vung=r["vung"], ten=r["ten"], nhom=r["nhom"], lat=float(r["lat"]), lon=float(r["lon"]),
                     phut=float(r["phut"]), mo=r["mo"], dong=r["dong"], nghi=r.get("nghi") or "",
                     gia_ve=float(r["gia_ve"] or 0), nguon=r["nguon"], mo_ta=r.get("mo_ta") or "",
                     muc_noi_tieng=r.get("muc_noi_tieng") or "vua", t="",
                     # cot tin_cay (tuy chon, 02/12/2026): nhan tin cay rieng cua diem -> gia_ve_mua.loai_nguon phan biet
                     # gia co nguon / "không bán vé" / 0 d chua ro phi (uoc luong); trong -> nhan cu "da doi chieu web"
                     muc_tin_cay=(r.get("tin_cay") or "").strip() or
                     "đã đối chiếu web (10/2026); " + (r.get("ly_do") or "điểm thêm có nguồn")[:120],
                     don_vi=r.get("don_vi") or "", suc_chua=r.get("suc_chua") or "", an=r.get("an") or "0",
                     thay_cho=r.get("thay_cho") or "")
            x["tai_lieu"] = self._tai_lieu_dd(x)
            x["vec"] = vec.get(x["tai_lieu"])
            if x["vec"] is None:
                x["vec"] = self.ma_hoa_tai_lieu(x["tai_lieu"])    # may chu nhung chua chay -> None (trung binh cung loai)
                if x["vec"] is not None:
                    vec[x["tai_lieu"]], moi = x["vec"], True
            ds.append(x)
        if moi:
            try:
                json.dump(vec, open(F_DIEM_TINH_VEC, "w", encoding="utf-8"))
            except OSError:
                pass
        return ds

    def _ap_gia_thuyen_tinh(self, b):
        """diem them tinh tinh gia THEO THUYEN (don_vi = thuyen) -> b.gia_thuyen (so thuyen = ceil(nguoi / suc chua))."""
        for x in getattr(self, "_diem_tinh", []):
            if x.get("don_vi") == "thuyen":
                k = next((i for i, d in enumerate(b.dd) if d["vung"] == x["vung"] and d["ten"] == x["ten"]), None)
                if k is not None:
                    b.gia_thuyen[k] = float(x["suc_chua"]) if x.get("suc_chua") else 0.0

    def _nap_diem_them(self):
        """dong dia_diem_them con hieu luc -> danh sach cho BoLapLichVN(diem_them=...); ma hoa bu vector con thieu."""
        self._diem_tinh = self._nap_diem_tinh()
        try:
            import tai_khoan as _tk
            ds = _tk.ds_dia_diem_them(kem_vec=True)
        except Exception as e:                                   # noqa: BLE001 - loi CSDL khong chan app
            print("Bo qua dia diem quan tri them:", repr(e))
            ds = []
        for x in ds:
            x["tai_lieu"] = self._tai_lieu_dd(x)
            if x.get("vec") is None:
                v = self.ma_hoa_tai_lieu(x["tai_lieu"])
                if v is not None:
                    x["vec"] = v
                    _tk.dat_vec_dia_diem(x["id"], v)
        self.id_them_da_nap = {int(x["id"]) for x in ds}
        return self._diem_tinh + ds

    def _km_tam_vung(self, vung, lat, lon):
        c = self._b0.cp.loc[vung]
        return float(np.ravel(km_duong(float(c["khach_san_lat"]), float(c["khach_san_lon"]), np.array([lat]),
                                       np.array([lon])))[0])

    def goi_y_dia_diem_moi(self, vung, nhom, lat=None, lon=None):
        """gia tri mac dinh cho bieu mau (trung vi cac diem CUNG LOAI dang hien trong vung, du lieu tin cay) + diem da co
        gan toa do (tranh them trung)."""
        from lap_lich_vn import _dong_ho
        self.cho()
        b = self._b0
        if vung not in b.cp.index:
            raise ValueError("Không có vùng này")
        cung = [k for k in b.dia_diem_vung(vung) if b.dd[k]["nhom"] == nhom] or b.dia_diem_vung(vung)
        tin = [k for k in cung if k in b.phut_tin_cay] or cung
        g = {}
        if tin:
            g = dict(phut=float(np.median([b.dd[k]["phut"] for k in tin])),
                     mo=_dong_ho(int(np.median([b.dd[k]["mo_phut"] for k in tin]))),
                     dong=_dong_ho(int(np.median([b.dd[k]["dong_phut"] for k in tin]))),
                     gia_ve=float(np.median([b.dd[k]["gia_ve"] for k in tin])), so_diem=len(tin))
        c = b.cp.loc[vung]
        out = dict(goi_y=g, tam=dict(lat=float(c["khach_san_lat"]), lon=float(c["khach_san_lon"])), gan=[])
        if lat is not None and lon is not None:
            ds = [k for k, r in enumerate(b.dd) if r["vung"] == vung]
            if ds:
                kms = np.atleast_1d(km_duong(lat, lon, np.array([b.dd[k]["lat"] for k in ds]),
                                             np.array([b.dd[k]["lon"] for k in ds])))
                out["gan"] = [dict(ten=b.dd[k]["ten"], nhom=b.dd[k]["nhom"], m=round(float(x) * 1000))
                              for x, k in sorted(zip(kms, ds))[:5] if x <= 0.5]
            out["km_tam"] = round(self._km_tam_vung(vung, lat, lon), 1)
        return sach(out)

    def kiem_dia_diem_moi(self, x):
        """kiem tra phan can bo lap lich: vung co that, khong trung ten trong vung, toa do khong qua xa vung."""
        self.cho()
        b = self._b0
        if x["vung"] not in b.cp.index:
            raise ValueError("Không có vùng này")
        ten_n = dv_bo_dau(x["ten"]).strip()
        for r in b.dd:
            if r["vung"] == x["vung"] and dv_bo_dau(r["ten"]).strip() == ten_n:
                raise ValueError(f"Vùng đã có địa điểm \"{r['ten']}\" – sửa điểm đó trong tab Địa điểm thay vì thêm mới")
        km = self._km_tam_vung(x["vung"], x["lat"], x["lon"])
        cu = [self._km_tam_vung(x["vung"], r["lat"], r["lon"]) for r in b.dd if r["vung"] == x["vung"]]
        tran = max(60.0, 1.3 * max(cu, default=0.0))
        if km > tran:
            raise ValueError(f"Tọa độ cách trung tâm vùng {km:.0f} km (điểm xa nhất hiện có {max(cu, default=0):.0f} km) – "
                             "kiểm tra lại vùng hoặc tọa độ")

    def go_dia_diem_moi(self, r):
        """go 1 diem quan tri them: neu dang trong bo lap lich -> loai khoi goi y NGAY (lan nap sau khong con)."""
        if int(r["id"]) in getattr(self, "id_them_da_nap", set()) and self.co_dia_diem(r["vung"], r["ten"]):
            self.phat_va(r["vung"], r["ten"], {"loai_bo": "quản trị viên gỡ địa điểm đã thêm"})

    def trang_thai_nap_lai(self):
        return dict(getattr(self, "_nap_lai", None) or {"dang_nap": False})

    def nap_lai(self):
        """NAP LAI DU LIEU khong tat may chu (chay o luong rieng, ~1 phut, tam them ~1 bo nho bo lap lich): dung DichVu
        moi -> ap chinh sua quan tri phat sinh trong luc nap -> doi trang thai sang; phien nguoi dung giu nguyen (chi so
        diem cu khong doi), ho so ca nhan dung lai voi vector moi."""
        import time
        bd = time.time()
        self._nap_lai = dict(dang_nap=True, bat_dau=dt.datetime.now().isoformat(timespec="seconds"))
        try:
            self.cho()
            with self._khoa_va:
                n_va = len(self._ds_va)
            moi = DichVu()
            moi.nap()
            with self._khoa_va:                                 # chinh sua quan tri trong luc nap -> ap cho ban moi
                for vung_, ten_, va_ in self._ds_va[n_va:]:
                    moi.phat_va(vung_, ten_, va_)
                from ca_nhan_hoa import HoSo
                with self._khoa_phien:
                    for ph in self.phien.values():
                        w = dict(ph.hs.w)
                        ph.hs = HoSo(moi._b0)
                        ph.hs.w = {k: v for k, v in w.items() if k < len(moi._b0.dd)}
                    giu = {"phien", "_khoa_phien", "_luong", "san_sang", "rng", "tien_trinh_nhung", "_nap_lai", "_khoa_va"}
                    if getattr(moi, "tien_trinh_nhung", None) is not None:
                        self.tien_trinh_nhung = moi.tien_trinh_nhung
                    for k_ in [k_ for k_ in vars(self) if k_ not in giu and k_ not in vars(moi)]:
                        delattr(self, k_)                           # bo nho dem tinh tu du lieu cu (_dem_the ...)
                    for k_, v_ in vars(moi).items():
                        if k_ not in giu:
                            setattr(self, k_, v_)
                    self._ds_va = moi._ds_va                     # (giu khoa cu: cac luong dang cho van dung no)
            self._nap_lai = dict(dang_nap=False, xong=dt.datetime.now().isoformat(timespec="seconds"),
                                 giay=round(time.time() - bd), so_diem=len(self._b0.dd))
        except Exception as e:                                   # noqa: BLE001
            self._nap_lai = dict(dang_nap=False, loi=repr(e)[:300])

    # ------------------------------------------------------------------ QUAN TRI: chat luong goi y theo vung
    # Tu nhat ky an danh (chi phien DONG Y): moi diem hien trong lich (hien_lich_trinh) va thao tac nguoi dung (giu / bo /
    # doi / them). Ty le bi bo = (bo + doi) / so lan hien. CHI SO MO TA (khong co nhom doi chung, phien tu chon) - dung de
    # tim vung / diem can xem lai, khong phai danh gia mo hinh.
    TOI_THIEU_HIEN = 5

    def chat_luong(self, bao_loi_vung=None, gia_dem=None):
        from ghi_hanh_vi import _ket_noi
        self.cho()
        with _ket_noi() as c:
            rows = c.execute("SELECT loai, vung, ten, COUNT(*) FROM su_kien WHERE loai IN ('hien_lich_trinh', 'giu', 'bo', "
                             "'doi', 'them') AND vung IS NOT NULL GROUP BY loai, vung, ten").fetchall()
            so_lich = dict(c.execute("SELECT vung, COUNT(DISTINCT ma_phien || '-' || ma_lich) FROM su_kien "
                                     "WHERE loai = 'hien_lich_trinh' GROUP BY vung").fetchall())
        vung, diem = {}, {}
        for loai, v, ten, n in rows:
            for d_ in (vung.setdefault(v, {}), diem.setdefault((v, ten), {})):
                d_[loai] = d_.get(loai, 0) + n
        nv = {}
        try:
            import tai_khoan as _tk
            for x in self.nghi_van(_tk.ds_bo_qua_nghi_van()):
                if not x["an"]:
                    nv[x["vung"]] = nv.get(x["vung"], 0) + 1
        except Exception:                                        # noqa: BLE001
            pass
        tl = lambda d_: (d_.get("bo", 0) + d_.get("doi", 0)) / d_["hien_lich_trinh"] if d_.get("hien_lich_trinh") else None  # noqa: E731
        ds_vung = []
        for v in sorted(self.vung, key=lambda x: self.vung[x]):
            d_ = vung.get(v, {})
            ds_vung.append(dict(ma=v, ten=self.vung[v], so_lich=so_lich.get(v, 0), hien=d_.get("hien_lich_trinh", 0),
                                giu=d_.get("giu", 0), bo=d_.get("bo", 0), doi=d_.get("doi", 0), them=d_.get("them", 0),
                                ty_le_bo=tl(d_) if d_.get("hien_lich_trinh", 0) >= self.TOI_THIEU_HIEN else None,
                                bao_loi=(bao_loi_vung or {}).get(v, 0), nghi_van=nv.get(v, 0),
                                gia_can_kiem=(gia_dem or {}).get(v, 0)))
        bi_bo = sorted(([dict(vung=v, ten_vung=self.vung.get(v, v), ten=t, hien=d_["hien_lich_trinh"],
                              bo=d_.get("bo", 0), doi=d_.get("doi", 0), ty_le_bo=tl(d_))
                         for (v, t), d_ in diem.items() if d_.get("hien_lich_trinh", 0) >= self.TOI_THIEU_HIEN
                         and (d_.get("bo", 0) + d_.get("doi", 0)) > 0]), key=lambda x: -x["ty_le_bo"])[:20]
        tong = {k: sum(x[k] for x in ds_vung) for k in ("so_lich", "hien", "bo", "doi", "giu", "them")}
        return sach(dict(vung=ds_vung, diem_bi_bo=bi_bo, tong=tong, toi_thieu_hien=self.TOI_THIEU_HIEN))

    # ------------------------------------------------------------------ QUAN TRI: nghi van du lieu (kiem_du_lieu.py)
    def nghi_van(self, bo_qua=()):
        from kiem_du_lieu import quet
        self.cho()
        return sach(quet(self._b0, self._km_tam_vung, bo_qua))

    # ------------------------------------------------------------------ QUAN TRI: chi phi theo vung
    def chi_phi_vung(self, vung):
        from tai_khoan import TRUONG_CHI_PHI
        self.cho()
        if vung not in self._b0.cp.index:
            raise ValueError("Không có vùng này")
        r = self._b0.cp.loc[vung]
        g = getattr(self, "_cp_goc", self._b0.cp).loc[vung]
        return dict(vung=vung, ten=self.vung.get(vung, vung),
                    gia=[dict(truong=f, hien=float(r[f]), goc=float(g[f])) for f in TRUONG_CHI_PHI if f in r.index],
                    nguon=str(r.get("nguon", "") or ""), ghi_chu=str(r.get("ghi_chu", "") or ""))

    def dat_chi_phi(self, vung, truong, gia_tri):
        """-> gia tri dang dung truoc khi sua (de huy). Ap ngay cho lich lap sau."""
        self.cho()
        if vung not in self._b0.cp.index or truong not in self._b0.cp.columns:
            raise ValueError("Không có vùng / trường này")
        cu = float(self._b0.cp.loc[vung, truong])
        self.phat_va(vung, self.VUNG_CP, {truong: float(gia_tri)})
        return cu

    # ------------------------------------------------------------------ QUAN TRI: gia ve theo ngay / mua
    @staticmethod
    def _nhom_gia_mua(rows):
        """dong bang gia_mua (tai_khoan.db) -> {(vung, ten): [dong cho lap_lich_vn.gia_theo_ngay]}."""
        ra = {}
        for r in rows:
            ra.setdefault((r["vung"], r["ten"]), []).append(dict(
                id=r["id"], tu=r["tu_ngay"], den=r["den_ngay"], loai=r["loai_ngay"], gia=float(r["gia"]),
                gia_tre=r["gia_tre"], gia_qt=r["gia_qt"], nguon=r["nguon"], ngay_kiem_tra=r["ngay_kiem_tra"]))
        return ra

    def co_dia_diem(self, vung, ten):
        self.cho()
        return any(r["vung"] == vung and r["ten"] == ten for r in self._b0.dd)

    def dat_gia_mua(self, vung, ten, rows):
        """rows = moi dong gia mua CON HIEU LUC cua diem (doc lai tu CSDL sau khi them / huy) -> ap ngay cho lich sau."""
        self.cho()
        self.phat_va(vung, ten, {"gia_mua": self._nhom_gia_mua(rows).get((vung, ten), [])})

    def don_vi_gia(self, k):
        """21/11/2026: gia TINH THEO THUYEN (Song Huong, Song Thu Bon, Rung Dua Bay Mau - xac_minh_gia_gio.csv don_vi=thuyen):
        bo lap lich da tinh dung (so thuyen = ceil(so nguoi / suc chua), trong = 1 thuyen ca nhom) nhung giao dien ghi
        "/nguoi" -> Song Huong hien "700.000 d/nguoi". Tra {} cho gia theo nguoi."""
        if k not in self.b.gia_thuyen:
            return {}
        suc = self.b.gia_thuyen[k]
        return dict(gia_don_vi="thuyền", suc_chua=int(suc) if suc else None)

    def _anh_lich(self, k, thieu_anh):
        """(anh dai dien, so anh) cho 1 diem trong lich: anh thu san, khong co thi anh Commons da luu dem; van khong co ->
        ghi vao thieu_anh de tai ngam (anh_them.tai_nen)."""
        if not 0 <= k < len(self.b.dd):
            return None, 0
        import anh_them
        anh = self.kp.anh_cua(k)
        try:
            ma_dd = int(float(self.b.dd[k]["ma_dd"]))
        except (TypeError, ValueError):
            return anh, (1 if anh else 0)
        if anh:
            return anh, len(self.kp.ds_anh_tho(k))
        if ma_dd < 0:                                          # diem khong co trong danh muc goc -> khong tim anh them
            return None, 0
        anh = anh_them.anh_luu_dem(ma_dd)
        if anh is None:
            thieu_anh.append((ma_dd, k))
        return anh, (1 if anh else 0)

    def anh_chi_tiet(self, k):
        """bo suu tap anh cho trang chi tiet: anh thu san + (neu < 3) anh tim them tren Commons (anh_them.py)."""
        import anh_them
        from kham_pha import TU_LOAI_DD
        d = self.b.dd[k]
        co_san = self.kp.anh_ds(k)
        try:
            ma_dd = int(float(d.get("ma_dd")))
        except (TypeError, ValueError):                         # diem quan tri them chua co ma_dd
            return co_san
        if ma_dd < 0:
            return co_san
        w = self.kp.wiki_ma.get(ma_dd) or self.kp.wiki_ten.get(d["ten"]) or {}
        cac_ten = [d["ten"], getattr(self, "_ten_hien", {}).get(d["ten"], d["ten"])] + [x[0] for x in w.values()]
        ban_kinh = 2000 if d.get("nhom") in ("Thiên nhiên", "Công viên, hồ & cảnh quan") else 800
        return anh_them.bo_sung(ma_dd, sach(d.get("lat")), sach(d.get("lon")), cac_ten, TU_LOAI_DD, co_san, ban_kinh)

    @staticmethod
    def trang_thai_gia(d):
        """Trang thai GIA VE cua 1 diem cho nguoi dung / tro ly AI (21/11/2026). Truoc day 'uoc_luong' = co chu 'ước lượng'
        BAT KY dau trong nhan tin cay -> Van Mieu (gia co nguon chinh thuc 07/12/2023, chi THOI LUONG uoc luong) bi ghi
        'giá ước lượng'. Dung cung quy tac voi trang quan tri gia (gia_ve_mua.loai_nguon)."""
        from gia_ve_mua import _ngay_tu_nhan, loai_nguon
        tc = str(d.get("muc_tin_cay", ""))
        loai = loai_nguon(d)
        ngay = [x for x in _ngay_tu_nhan(tc)]
        ngay += [dt.date.fromisoformat(g["ngay_kiem_tra"]) for g in (d.get("gia_mua") or []) if g.get("ngay_kiem_tra")]
        if d.get("gia_mua"):
            loai = "co_nguon"
        moi = max(ngay) if ngay and loai == "co_nguon" else None
        uoc_loai = re.search(r"theo loại \(([^)]*)\)", tc)
        uoc_ds = [x.strip() for x in uoc_loai.group(1).split(",")] if uoc_loai else []
        nguon = str(d.get("nguon") or "")
        mien = re.match(r"https?://(?:www\.)?([^/\s]+)", nguon)
        if loai == "co_nguon" and not float(d.get("gia_ve") or 0):
            mo_ta = "miễn phí" + (f" (đã đối chiếu {moi.strftime('%m/%Y')})" if moi else "")
        elif loai == "co_nguon":
            mo_ta = ("giá có nguồn" + (f" ({mien.group(1)})" if mien else "")
                     + (f", kiểm tra lần cuối {moi.strftime('%d/%m/%Y')}" if moi else ""))
        elif loai == "khong_ban_ve":
            gom = re.search(r"đã gồm trong ([^;–]+)", tc)        # 02/12/2026: diem nam trong ve chung cua diem khac
            mo_ta = f"không bán vé riêng – đã gồm trong {gom.group(1).strip()}" if gom else "không bán vé"
        elif not float(d.get("gia_ve") or 0):
            mo_ta = "chưa có giá vé (có thể miễn phí) – chưa có nguồn"
        else:
            mo_ta = "giá ước lượng theo loại điểm, chưa có nguồn – có thể khác giá thực tế"
        return dict(uoc_luong=loai == "uoc_luong" and bool(float(d.get("gia_ve") or 0)), mo_ta=mo_ta,
                    ngay=moi.isoformat() if moi else None, gio_uoc_luong="giờ" in uoc_ds)

    def gia_can_kiem_tra(self, sua_gia, rows_gia_mua, han_ngay=180, vung=None, trang_thai=None):
        from gia_ve_mua import ds_can_kiem_tra
        self.cho()
        ds = ds_can_kiem_tra(self._b0, han_ngay, sua_gia=sua_gia, gia_mua=self._nhom_gia_mua(rows_gia_mua))
        dem = {}
        for x in ds:
            dem[x["trang_thai"]] = dem.get(x["trang_thai"], 0) + 1
        dem["gia_mua_het_han"] = sum(x["gia_mua_het_han"] for x in ds)
        dem["uoc_luong_co_gia"] = sum(x["trang_thai"] == "chua_co_nguon" and x["gia_ve"] > 0 for x in ds)
        if vung:
            ds = [x for x in ds if x["vung"] == vung]
        if trang_thai == "gia_mua_het_han":
            ds = [x for x in ds if x["gia_mua_het_han"]]
        elif trang_thai == "uoc_luong_co_gia":
            ds = [x for x in ds if x["trang_thai"] == "chua_co_nguon" and x["gia_ve"] > 0]
        elif trang_thai:
            ds = [x for x in ds if x["trang_thai"] == trang_thai]
        return dict(dem=dem, ds=ds)

    def dia_diem_qt(self, vung, q="", chi="", trang=1, moi_trang=30):
        """danh sach dia diem cua vung cho trang quan tri (loc theo ten / trang thai)."""
        self.cho()
        b = self._b0
        qn = dv_bo_dau(q).strip() if q.strip() else ""          # bo_dau them dau cach 2 dau -> strip de tim chuoi con
        ds = []
        for k, r in enumerate(b.dd):
            if r["vung"] != vung:
                continue
            if qn and qn not in dv_bo_dau(r["ten"]):
                continue
            tt = "loai_bo" if k in b.loai_bo else "an" if r.get("an") else "hien"
            tc = str(r.get("muc_tin_cay", ""))
            if chi == "uoc_luong" and "ước lượng" not in tc:
                continue
            if chi in ("hien", "an", "loai_bo") and chi != tt:
                continue
            ds.append(dict(ma=k, ten=r["ten"], nhom=r.get("nhom"), gia_ve=r.get("gia_ve"), mo=r.get("mo"),
                           dong=r.get("dong"), phut=r.get("phut"), trang_thai=tt, ly_do_loai=b.loai_bo.get(k),
                           tin_cay=tc, nguon=r.get("nguon") or "", lat=r.get("lat"), lon=r.get("lon")))
        ds.sort(key=lambda x: ({"hien": 0, "an": 1, "loai_bo": 2}[x["trang_thai"]], x["ten"]))
        bd = (max(1, trang) - 1) * moi_trang
        return sach(dict(tong=len(ds), trang=trang, moi_trang=moi_trang, ds=ds[bd: bd + moi_trang]))

    def ds_vung(self):
        self.cho()
        dem = {}
        for r in self._b0.dd:
            dem[r["vung"]] = dem.get(r["vung"], 0) + 1
        return [dict(ma=v, ten=t, so_diem=dem.get(v, 0)) for v, t in sorted(self.vung.items(), key=lambda x: x[1])]

    @staticmethod
    def thong_ke_hanh_vi():
        """so lieu thu nghiem an danh (hanh_vi.db) cho trang quan tri: chi dem / trung binh, khong co du lieu tung phien."""
        from ghi_hanh_vi import _ket_noi, thong_ke_so_sanh
        with _ket_noi() as c:
            m = lambda q: c.execute(q).fetchone()[0]          # noqa: E731
            loai = c.execute("SELECT loai, COUNT(*) FROM su_kien GROUP BY loai ORDER BY 2 DESC").fetchall()
            sus = c.execute("SELECT * FROM khao_sat").fetchall()
            out = dict(phien=m("SELECT COUNT(*) FROM phien"), phien_dong_y=m("SELECT COUNT(*) FROM phien WHERE dong_y = 1"),
                       su_kien=m("SELECT COUNT(*) FROM su_kien"),
                       lich_tao=m("SELECT COUNT(*) FROM su_kien WHERE loai = 'tao_lich'"),
                       khao_sat=len(sus), su_kien_theo_loai=[dict(loai=a, so=n) for a, n in loai[:12]])
        if sus:
            out["sus_tb"] = round(float(np.mean([diem_sus(list(r[2:12])) for r in sus])), 1)
            out["hai_long_tb"] = round(float(np.mean([r[12] for r in sus])), 2)
        out["so_sanh"] = dict(mo_hinh=thong_ke_so_sanh("day_du", "chi_pho_bien"),
                              ca_nhan=thong_ke_so_sanh("ca_nhan", "khong_ca_nhan"))
        return sach(out)

    # ------------------------------------------------------------------ CHI TIET DIA DIEM (kieu trang dia diem TripAdvisor)
    def chi_tiet_dia_diem(self, k, thich=()):
        """thong tin day du 1 dia diem + 'nguoi den day cung di' + diem gan (<= 3 km) - phan danh gia ghep o main.py."""
        self.cho()
        b = self._b0
        if not 0 <= k < len(b.dd):
            raise ValueError("Không có địa điểm này")
        d = b.dd[k]
        thu = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
        lien = [self.the_dia_diem(j, list(thich)) for j, _, c_ in self.kp.lien_quan(k, n=8, bo_qua=set(b.loai_bo)) if c_ > 0][:4]
        ung = [j for j, r in enumerate(b.dd) if j != k and r["vung"] == d["vung"] and j not in b.loai_bo and not r.get("an")]
        gan = []
        if ung:
            kms = np.atleast_1d(km_duong(d["lat"], d["lon"], np.array([b.dd[j]["lat"] for j in ung]),
                                         np.array([b.dd[j]["lon"] for j in ung])))
            gan = sorted((float(x), j) for x, j in zip(kms, ung) if x <= 3)
        gan = [dict(self.the_dia_diem(j, list(thich)), km=round(km, 1)) for km, j in gan[:4]]
        tc = str(d.get("muc_tin_cay", ""))
        gia_tt = self.trang_thai_gia(d)
        return sach(dict(bieu_dien=la_bieu_dien(d.get("ten")),
            ma=int(k), ten=d["ten"], nhom=d["nhom"], bieu_tuong=BIEU_TUONG.get(d["nhom"], "📍"), vung=d["vung"],
            ten_vung=self.vung.get(d["vung"], d["vung"]), anh=self.kp.anh_cua(k) or self.anh_minh_hoa(k),
            lat=d["lat"], lon=d["lon"],
            anh_ds=self.anh_chi_tiet(k) or [a for a in [self.anh_minh_hoa(k)] if a], gioi_thieu=self.kp.gioi_thieu_cua(k),
            gia=b.gia_1(k, "viet") or 0, gia_qt=d.get("gia_ve_qt"), gia_tre=d.get("gia_tre"), **self.don_vi_gia(k),
            mo=d.get("mo"), dong=d.get("dong"), nghi=[thu[i] for i in d.get("nghi_so", []) if 0 <= i < 7],
            nghi_trua=d.get("nghi_trua"), phut=d.get("phut"), tin_cay=tc, uoc_luong="ước lượng" in tc,
            gia_uoc_luong=gia_tt["uoc_luong"], gia_trang_thai=gia_tt["mo_ta"], gia_ngay_kiem_tra=gia_tt["ngay"],
            gio_uoc_luong=gia_tt["gio_uoc_luong"],
            chua_xac_minh="chưa xác minh vị trí" in tc.lower(), nguon=d.get("nguon") or "", ghi_chu=d.get("ghi_chu") or "",
            trang_thai="loai_bo" if k in b.loai_bo else "an" if d.get("an") else "hien",
            ban_do=f"https://www.google.com/maps/search/?api=1&query={d['lat']},{d['lon']}",
            lien_quan=lien, gan_day=gan,
            # 02/12/2026: quan an / ca phe NOI TIENG (Michelin, bao, cong du lich - co nguon) trong 1,5 km
            quan_gan=b.quan_gan(getattr(b, "qa", None), d["vung"], d["lat"], d["lon"], n=3, km_max=1.5),
            ca_phe_gan=b.ca_phe_gan(d["vung"], d["lat"], d["lon"], n=3, km_max=1.5),
            # 04/12/2026: gio doan tour hay den (8 khung 2 gio, chuan hoa max = 1) + leo bac
            gio_tour=self._gio_tour_ct(d), doc_bac=_doc_bac().get(d["ten"]), xe_lan=self.xe_lan_cua(k, ve_sinh=True)))

    def xe_lan_cua(self, k, ve_sinh=False):
        """(04/12/2026) tiep can xe lan cua diem k -> dict(muc, nguon, osm, ve_sinh?) | None (chua co du lieu).
        muc: yes | limited | no (the wheelchair OSM) hoac kho / vua_kho (suy tu bang leo bac)."""
        from lap_lich_vn import muc_xe_lan, xe_lan_bang
        d = self.b.dd[k]
        muc, nguon = muc_xe_lan(d["ten"], d["vung"])
        ra = None
        if muc:
            x = xe_lan_bang().get((d["ten"], d["vung"])) or {}
            ra = dict(muc={"doc_nhieu": "kho", "doc_vua": "vua_kho"}.get(muc, muc), nguon=nguon,
                      osm=f"https://www.openstreetmap.org/{x['osm']}" if x.get("osm") else None)
        if ve_sinh:
            vs = self._ve_sinh_xe_lan(float(d["lat"]), float(d["lon"]))
            if vs:
                ra = dict(ra or dict(muc=None, nguon=None, osm=None), ve_sinh=vs)
        return ra

    def _ve_sinh_xe_lan(self, lat, lon, km_max=1.0):
        """nha ve sinh cho xe lan gan nhat (OSM, ung_dung/ve_sinh_xe_lan.csv) trong km_max -> dict | None."""
        if not hasattr(self, "_vs_xl"):
            import pandas as pd
            f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung",
                             "ve_sinh_xe_lan.csv")
            self._vs_xl = pd.read_csv(f, encoding="utf-8") if os.path.exists(f) else None
        d = self._vs_xl
        if d is None or not len(d):
            return None
        r = math.pi / 180
        x = (np.sin((d.lat.to_numpy(float) - lat) * r / 2) ** 2 + np.cos(lat * r) * np.cos(d.lat.to_numpy(float) * r)
             * np.sin((d.lon.to_numpy(float) - lon) * r / 2) ** 2)
        km = 2 * 6371 * np.arcsin(np.sqrt(x))
        j = int(np.argmin(km))
        if km[j] > km_max:
            return None
        z = d.iloc[j]
        return dict(ten=str(z.get("ten") or "") if str(z.get("ten") or "") != "nan" else "", km=round(float(km[j]), 2),
                    chi_duong=f"https://www.google.com/maps/dir/?api=1&destination={z.lat:.6f},{z.lon:.6f}&travelmode=walking")

    @staticmethod
    def _gio_tour_ct(d):
        try:
            import gio_tour as GTO
            return GTO.cua(d.get("ma_dd"))
        except Exception:                                    # noqa: BLE001
            return None

    def le_hoi_chuyen(self, ngay_bd, vung_ngay, ngay=None):
        """LE HOI & SU KIEN roi vao chuyen (03/12/2026, le_hoi.py): ngay_bd "YYYY-MM-DD", vung_ngay = ma vung tung ngay.
        Le hoi gan 1 diem app (cot diem_app) -> them `ma` + `xep` = [{i_ngay, ngay, da_co}] de giao dien co nut
        "Xep vao ngay ..." (dung hanh dong `them` san co); da_co = diem da nam trong lich ngay do."""
        try:
            import le_hoi
            bd = dt.date.fromisoformat(str(ngay_bd)[:10])
            ds = le_hoi.trong_chuyen([(bd + dt.timedelta(days=i), v) for i, v in enumerate(vung_ngay)])
        except Exception:                                    # noqa: BLE001 - thong tin phu, khong chan lap lich
            return []
        co = [{y.get("ma") for y in (n_.get("muc") or n_.get("lich") or []) if y.get("loai_nut") == "dia_danh"}
              for n_ in (ngay or [])]
        ngay_le = {}                                     # ma diem -> cac ngay (chi so) co le hoi tai diem do
        for x in ds:
            ten = x.pop("diem_app", "")
            i_ngay = x.pop("i_ngay", [])
            if not ten:
                continue
            k = next((k for k, d in enumerate(self.b.dd) if d["ten"] == ten and d["vung"] == x["vung"]), None)
            if k is None or k in (getattr(self.b, "loai_bo", {}) or {}):
                continue
            x.update(ma=int(k), ten_diem=ten, _ngay=list(zip(i_ngay, x["ngay"])))
            ngay_le.setdefault(k, set()).update(i_ngay)
        for x in ds:
            if "_ngay" not in x:
                continue
            k, cap = x["ma"], x.pop("_ngay")
            dang = [i for i, s in enumerate(co) if k in s]
            if any(i in ngay_le[k] for i in dang):
                # diem DA o 1 ngay le hoi (cua le nay hoac le khac cung diem) -> chi bao "da co", khong de nghi chuyen
                # (vd Pho co Hoi An dang o ngay Trung Thu: khong keo sang "Dem pho co" ngay khac)
                x["xep"] = [dict(i_ngay=i, ngay=nh, da_co=True) for i, nh in cap if i in dang]
            else:
                x["xep"] = [dict(i_ngay=i, ngay=nh, da_co=False) for i, nh in cap]
        return ds

    def qua_dac_san(self, vung_ngay):
        """QUA DAC SAN MANG VE (03/12/2026, dac_san_qua.py): theo cac vung cua chuyen, kem ten vung."""
        try:
            import dac_san_qua
            kq = dac_san_qua.theo_vung(vung_ngay)
            for x in kq:
                x["ten_vung"] = self.vung.get(x["vung"], x["vung"])
            return kq
        except Exception:                                    # noqa: BLE001 - thong tin phu
            return []

    # ------------------------------------------------------------------ HANH LY GOI Y (kieu PackPoint)
    def goi_y_hanh_ly(self, tt, anh):
        """[(nhom, mon)] theo chuyen da luu: so ngay, vung bien / nui cao, khi hau thang, du bao trong lich, tre em,
        phuong tien, loai diem trong lich. Quy tac co dinh (khong hoc) - ghi ro la goi y."""
        self.cho()
        b = self._b0
        yc = tt["yc"] if tt else None
        so_ngay = int(anh.get("so_ngay") or 1)
        vung = [t["ma"] for t in anh.get("tuyen", [])]
        thang = int((anh.get("ngay_bat_dau") or "2026-01-01")[5:7])
        dd = [x for n in anh.get("ngay", []) for x in n.get("muc", []) if x.get("loai_nut") == "dia_danh"]
        the = {b.the_cua(x["ma"]) for x in dd if isinstance(x.get("ma"), int) and x["ma"] < len(b.dd)}
        nhom = {x.get("nhom") for x in dd}
        kh = [self.b.khi_hau(v, thang) for v in vung]
        mua = any(x and x["mua_tb_mm"] >= 150 for x in kh) or any(
            "mưa" in json.dumps(n.get("thoi_tiet"), ensure_ascii=False).lower() for n in anh.get("ngay", []))
        nong = any(x and x["tmax"] >= 32 for x in kh)
        lanh = any(self.vung_nui(v) for v in vung) or any(x and x["tmax"] <= 20 for x in kh)
        bien = "bien" in the or any(self.dem_the(v)["bien"] >= 2 for v in vung)
        nui = "nui" in the or any(self.vung_nui(v) for v in vung)
        tre = int(getattr(yc, "so_tre_em", 0) or 0) + int(getattr(yc, "so_tre_nho", 0) or 0)
        tre_nho = int(getattr(yc, "so_tre_nho", 0) or 0)
        pt = getattr(yc, "phuong_tien", "taxi") if yc else "taxi"
        bo = min(so_ngay, 5)
        g = [("Giấy tờ", "CCCD / hộ chiếu"), ("Giấy tờ", "Vé máy bay / tàu / xe (bản điện tử)"),
             ("Giấy tờ", "Xác nhận đặt phòng khách sạn"), ("Giấy tờ", "Thẻ bảo hiểm y tế"),
             ("Tiền & thanh toán", "Tiền mặt (chợ, quán nhỏ, gửi xe)"), ("Tiền & thanh toán", "Thẻ ngân hàng / ví điện tử"),
             ("Quần áo", f"{bo} bộ quần áo đi chơi" + (" (giặt giữa chuyến)" if so_ngay > 5 else "")),
             ("Quần áo", "Đồ ngủ"), ("Quần áo", "Đồ lót, tất"), ("Quần áo", "Giày đi bộ êm chân"),
             ("Vệ sinh cá nhân", "Bàn chải, kem đánh răng"), ("Vệ sinh cá nhân", "Khăn mặt, dầu gội, sữa tắm du lịch"),
             ("Thuốc & y tế", "Thuốc cá nhân đang dùng"), ("Thuốc & y tế", "Thuốc hạ sốt, đau bụng, say xe"),
             ("Thuốc & y tế", "Băng cá nhân, dầu gió"),
             ("Điện tử", "Điện thoại, sạc"), ("Điện tử", "Pin dự phòng"), ("Điện tử", "Tải bản đồ ngoại tuyến vùng đến")]
        if nhom & {"Đền, chùa & nhà thờ", "Di tích lịch sử"}:
            g += [("Quần áo", "Trang phục kín đáo (vai, gối) khi vào chùa, đền, lăng")]
        if bien:
            g += [("Biển", "Đồ bơi"), ("Biển", "Kem chống nắng"), ("Biển", "Kính râm, mũ rộng vành"),
                  ("Biển", "Dép đi biển"), ("Biển", "Túi chống nước cho điện thoại")]
        if nui:
            g += [("Núi & trekking", "Giày leo núi đế bám"), ("Núi & trekking", "Thuốc chống côn trùng"),
                  ("Núi & trekking", "Bình nước cá nhân")]
        if lanh:
            g += [("Quần áo", "Áo khoác ấm"), ("Quần áo", "Khăn quàng, mũ len (sáng / tối trên núi lạnh)")]
        if nong:
            g += [("Thời tiết", "Áo chống nắng, mũ"), ("Thời tiết", "Kem chống nắng"), ("Thời tiết", "Nước điện giải")]
        if mua:
            g += [("Thời tiết", "Áo mưa / ô gấp"), ("Thời tiết", "Túi nilon bọc đồ điện tử"), ("Thời tiết", "Dép chống trơn")]
        if pt == "xe_may":
            g += [("Xe máy", "Giấy phép lái xe"), ("Xe máy", "Mũ bảo hiểm đạt chuẩn (nếu nơi thuê không có)"),
                  ("Xe máy", "Áo chống nắng / áo mưa bộ, găng tay")]
        if tre:
            g += [("Trẻ em", "Giấy khai sinh / CCCD của trẻ (bản sao)"), ("Trẻ em", "Thuốc hạ sốt cho trẻ"),
                  ("Trẻ em", "Đồ ăn vặt, bình nước"), ("Trẻ em", "Quần áo dự phòng cho trẻ")]
        if tre_nho:
            g += [("Trẻ em", "Bỉm, khăn ướt"), ("Trẻ em", "Xe đẩy gấp gọn / địu")]
        return g

    def xuat(self, ph, kieu):
        from xuat_lich import tao_ics, tao_van_ban
        if ph.kq is None or ph.kq.get("loi"):
            raise ValueError("Chưa có lịch trình")
        if kieu == "ics":
            return tao_ics(ph.kq, ph.yc, set(self.b.gia_thuyen)), "text/calendar", "lich_trinh.ics"
        if kieu in ("gpx", "kml"):                                # 24/11/2026: ban do ngoai tuyen / Google My Maps
            import tep_ban_do as TBD
            l = self.ket_qua(ph, [])
            if kieu == "gpx":
                return TBD.tao_gpx(l), "application/gpx+xml", "lich_trinh.gpx"
            return TBD.tao_kml(l), "application/vnd.google-earth.kml+xml", "lich_trinh.kml"
        return (tao_van_ban(ph.kq, ph.yc, self.b.ten_vung, set(self.b.gia_thuyen)), "text/markdown",
                "lich_trinh.md")

    def thoi_tiet_hien_tai(self, v):
        try:
            from thoi_tiet import hien_tai
            x = hien_tai(v)
            return sach(dict(mo_ta=x["mo_ta"], nhiet=x["temperature_2m"], cam_giac=x["apparent_temperature"],
                             mua_mm=x.get("precipitation"), gio=x.get("wind_speed_10m"), luc=x.get("time"), cu=x.get("cu"),
                             dang_mua=x.get("dang_mua"), sap_mua=x.get("sap_mua"),
                             vung=self.vung.get(v, v))) if x else None
        except Exception:                                        # noqa: BLE001
            return None


SUS_CAU = SUS
diem_sus_ = diem_sus

# -*- coding: utf-8 -*-
"""
GHI HANH VI NGUOI DUNG TRONG UNG DUNG (an danh, chi khi nguoi dung DONG Y) -> SQLite ung_dung/du_lieu_app/hanh_vi.db

Bang:
  phien     (ma_phien, t_bat_dau, dong_y)                      ma_phien = chuoi ngau nhien, KHONG luu ten / email / SDT
  su_kien   (id, ma_phien, t, loai, ma_lich, ten, vung, hang, ngay, thu_tu, du_lieu)
            loai: nhap_cau | hien_goi_y | tao_lich | hien_lich_trinh | giu | bo | doi | chot | danh_gia
            ma_lich = so thu tu lich trinh trong phien (moi lan lap / lap lai +1); hang = thu hang khi hien thi;
            ngay / thu_tu = vi tri trong lich trinh; du_lieu = JSON (cau, ngan sach, so thich, ...)
  khao_sat  (ma_phien, t, sus_1..sus_10, hai_long, hop_so_thich, hop_ngan_sach, se_dung, cau_mong_muon, gop_y)
  so_sanh   (id, ma_phien, t, ma_ss, yeu_cau, cau_hinh_1, cau_hinh_2, ds_1, ds_2, jaccard, chon, diem_1, diem_2, ly_do,
            giay_xem)  THU NGHIEM SO SANH MU (web: tab "So sanh hai lich"): 2 lich cung yeu cau, 2 cau hinh bo lap lich,
            thu tu ngau nhien; chon = 1 | 2 | 0 (nhu nhau); diem_1 / diem_2 = sao 1-5 cua lich hien o vi tri 1 / 2
Dia diem duoc luu bang (ten, vung) -> khi xuat du lieu doi sang ma clus cua du_lieu_train/ba_vung (train/huong1_hanh_vi/
tao_du_lieu_tu_app.py).
"""
import datetime as dt
import json
import os
import sqlite3
import uuid

DB = os.environ.get("HANH_VI_DB") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "du_lieu_app",
                                                   "hanh_vi.db")        # bien moi truong: chay thu khong lan du lieu that
THU_MUC = os.path.dirname(DB)
SUS = ["Tôi nghĩ tôi sẽ muốn dùng ứng dụng này thường xuyên.",
       "Tôi thấy ứng dụng phức tạp không cần thiết.",
       "Tôi thấy ứng dụng dễ sử dụng.",
       "Tôi nghĩ tôi cần người hỗ trợ kỹ thuật mới dùng được ứng dụng này.",
       "Tôi thấy các chức năng của ứng dụng được kết hợp tốt với nhau.",
       "Tôi thấy ứng dụng có quá nhiều điểm không nhất quán.",
       "Tôi nghĩ hầu hết mọi người sẽ học cách dùng ứng dụng này rất nhanh.",
       "Tôi thấy ứng dụng rất rườm rà, khó dùng.",
       "Tôi cảm thấy rất tự tin khi dùng ứng dụng.",
       "Tôi cần học nhiều thứ trước khi có thể dùng ứng dụng này."]


def _ket_noi():
    os.makedirs(THU_MUC, exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS phien (ma_phien TEXT PRIMARY KEY, t_bat_dau TEXT, dong_y INTEGER);
    CREATE TABLE IF NOT EXISTS su_kien (id INTEGER PRIMARY KEY AUTOINCREMENT, ma_phien TEXT, t TEXT, loai TEXT,
        ma_lich INTEGER, ten TEXT, vung TEXT, hang INTEGER, ngay INTEGER, thu_tu INTEGER, du_lieu TEXT);
    CREATE TABLE IF NOT EXISTS khao_sat (ma_phien TEXT, t TEXT, sus_1 INTEGER, sus_2 INTEGER, sus_3 INTEGER,
        sus_4 INTEGER, sus_5 INTEGER, sus_6 INTEGER, sus_7 INTEGER, sus_8 INTEGER, sus_9 INTEGER, sus_10 INTEGER,
        hai_long INTEGER, hop_so_thich INTEGER, hop_ngan_sach INTEGER, se_dung INTEGER, cau_mong_muon TEXT, gop_y TEXT);
    CREATE TABLE IF NOT EXISTS so_sanh (id INTEGER PRIMARY KEY AUTOINCREMENT, ma_phien TEXT, t TEXT, ma_ss TEXT UNIQUE,
        yeu_cau TEXT, cau_hinh_1 TEXT, cau_hinh_2 TEXT, ds_1 TEXT, ds_2 TEXT, jaccard REAL, chon INTEGER,
        diem_1 INTEGER, diem_2 INTEGER, ly_do TEXT, giay_xem REAL);
    """)
    return c


def _bay_gio():
    return dt.datetime.now().isoformat(timespec="seconds")


class NhatKy:
    """Gan vao st.session_state; moi ham ghi chi chay khi nguoi dung DA DONG Y."""

    def __init__(self, ss):
        self.ss = ss
        ss.setdefault("ma_phien", uuid.uuid4().hex[:16])
        ss.setdefault("dong_y", False)
        ss.setdefault("ma_lich", 0)

    @property
    def bat(self):
        return bool(self.ss.get("dong_y"))

    def dat_dong_y(self, co):
        if co == self.ss.get("dong_y_da_ghi"):
            return
        self.ss["dong_y"] = co
        self.ss["dong_y_da_ghi"] = co
        with _ket_noi() as c:
            c.execute("INSERT OR REPLACE INTO phien VALUES (?, ?, ?)", (self.ss["ma_phien"], _bay_gio(), int(co)))

    def ghi(self, loai, ten=None, vung=None, hang=None, ngay=None, thu_tu=None, **du_lieu):
        if not self.bat:
            return
        if isinstance(vung, (list, tuple)):         # danh sach vung (tim kham pha): cot vung = vung dau, ca danh sach -> du_lieu
            du_lieu["ds_vung"] = list(vung)
            vung = vung[0] if vung else None
        # cot kieu DON (TEXT / INTEGER): so numpy -> so Python; danh sach / dict... -> chuyen vao du_lieu thay vi lam loi
        # ca thao tac (22/11/2026: keo tha tung truyen ngay=[[...]] -> sqlite3.ProgrammingError, /api/sap_xep loi 500)
        cot = dict(ten=ten, vung=vung, hang=hang, ngay=ngay, thu_tu=thu_tu)
        for k, v in list(cot.items()):
            if getattr(v, "ndim", None) == 0 and hasattr(v, "item"):
                v = cot[k] = v.item()
            if v is not None and not isinstance(v, (str, int, float)):
                du_lieu[k] = v
                cot[k] = None
        try:
            with _ket_noi() as c:
                c.execute("INSERT INTO su_kien (ma_phien, t, loai, ma_lich, ten, vung, hang, ngay, thu_tu, du_lieu) "
                          "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                          (self.ss["ma_phien"], _bay_gio(), loai, self.ss["ma_lich"], cot["ten"], cot["vung"], cot["hang"],
                           cot["ngay"], cot["thu_tu"], json.dumps(du_lieu, ensure_ascii=False, default=str) if du_lieu else None))
        except (sqlite3.Error, OSError) as e:       # nhat ky la PHU: loi ghi (CSDL bi khoa...) khong lam hong thao tac chinh
            print(f"[hanh_vi] khong ghi duoc su kien '{loai}': {e}")

    def lich_moi(self):
        self.ss["ma_lich"] += 1

    def ghi_lich_trinh(self, kq, b, loai="hien_lich_trinh"):
        """ghi tung diem tham quan cua lich trinh (thu tu theo ngay). Kem PHIEN BAN mo hinh goi y dang dung (01/12/2026,
        b.hv.phien_ban) -> quan tri so sanh ty le bo / doi / chot giua cac phien ban mo hinh."""
        if not self.bat or kq.get("loi"):
            return
        pb = getattr(getattr(b, "hv", None), "phien_ban", None)
        them = {"mo_hinh": pb} if pb else {}
        for i, n in enumerate(kq["ngay"]):
            dd = [x for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]
            for j, x in enumerate(dd):
                self.ghi(loai, ten=b.dd[x["ma"]]["ten"], vung=b.dd[x["ma"]]["vung"], ngay=i, thu_tu=j,
                         gio=x.get("gio"), roi=x.get("roi"), **them)

    def ghi_khao_sat(self, sus, hai_long, hop_so_thich, hop_ngan_sach, se_dung, cau_mong_muon, gop_y):
        if not self.bat:
            return
        with _ket_noi() as c:
            c.execute("INSERT INTO khao_sat VALUES (" + ",".join("?" * 18) + ")",
                      (self.ss["ma_phien"], _bay_gio(), *sus, hai_long, hop_so_thich, hop_ngan_sach, se_dung,
                       cau_mong_muon, gop_y))


    def ghi_so_sanh(self, ma_ss, yeu_cau, cau_hinh, ds, jaccard, chon, diem, ly_do, giay_xem):
        """1 lan so sanh mu (cau_hinh / ds / diem theo VI TRI hien thi 1, 2). Chi ghi khi DA DONG Y."""
        if not self.bat:
            return False
        with _ket_noi() as c:
            c.execute("INSERT OR REPLACE INTO so_sanh (ma_phien, t, ma_ss, yeu_cau, cau_hinh_1, cau_hinh_2, ds_1, ds_2, "
                      "jaccard, chon, diem_1, diem_2, ly_do, giay_xem) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (self.ss["ma_phien"], _bay_gio(), ma_ss, json.dumps(yeu_cau, ensure_ascii=False, default=str),
                       cau_hinh[0], cau_hinh[1], json.dumps(ds[0], ensure_ascii=False),
                       json.dumps(ds[1], ensure_ascii=False), jaccard, chon, diem[0], diem[1], ly_do or None, giay_xem))
        return True


def doc_so_sanh(chi_dong_y=True):
    """bang so_sanh (pandas) + cot theo CAU HINH: chon_cau_hinh, diem_<cau hinh>. Chi phien con dong y (rut lai -> bo)."""
    import pandas as pd
    with _ket_noi() as c:
        d = pd.read_sql("SELECT s.*, p.dong_y FROM so_sanh s LEFT JOIN phien p USING (ma_phien)", c)
    if chi_dong_y:
        d = d[d.dong_y == 1]
    if d.empty:
        return d
    d["chon_cau_hinh"] = [r.cau_hinh_1 if r.chon == 1 else r.cau_hinh_2 if r.chon == 2 else "nhu_nhau"
                          for r in d.itertuples()]
    for ch in sorted(set(d.cau_hinh_1) | set(d.cau_hinh_2)):
        d[f"diem_{ch}"] = [r.diem_1 if r.cau_hinh_1 == ch else r.diem_2 if r.cau_hinh_2 == ch else None
                           for r in d.itertuples()]
    return d


def kiem_dinh_dau(thang, thua):
    """kiem dinh dau chinh xac 2 phia (bo cac lan 'nhu nhau'): p = P(|X - n/2| >= |thang - n/2|), X ~ Bin(n, 0,5)."""
    from math import comb
    n = thang + thua
    if n == 0:
        return 1.0
    k = min(thang, thua)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def thong_ke_so_sanh(a="day_du", b="chi_pho_bien"):
    """tom tat thu nghiem so sanh mu: so lan, thang / thua / hoa cua cau hinh a so voi b, p kiem dinh dau, sao TB."""
    d = doc_so_sanh()
    if d.empty:
        return dict(so_lan=0)
    d = d[d.cau_hinh_1.isin([a, b]) & d.cau_hinh_2.isin([a, b])]
    if d.empty:                                     # chua co luot nao cua thu nghiem nay (tranh NaN -> loi JSON)
        return dict(so_lan=0)
    khac = d[d.jaccard < 1.0]                       # 2 lich giong het -> khong mang thong tin so sanh
    thang, thua = int((khac.chon_cau_hinh == a).sum()), int((khac.chon_cau_hinh == b).sum())
    return dict(so_lan=len(d), so_phien=int(d.ma_phien.nunique()), giong_het=int((d.jaccard >= 1.0).sum()),
                thang=thang, thua=thua, hoa=int((khac.chon_cau_hinh == "nhu_nhau").sum()),
                p_kiem_dinh_dau=round(kiem_dinh_dau(thang, thua), 4),
                sao_tb={ch: (round(float(d[f"diem_{ch}"].mean()), 3) if f"diem_{ch}" in d and d[f"diem_{ch}"].notna().any()
                             else None) for ch in (a, b)},
                jaccard_tb=round(float(d.jaccard.mean()), 3))


def diem_sus(tra_loi):
    """SUS 0-100: cau le (1,3,5,7,9) = diem - 1; cau chan = 5 - diem; tong x 2,5."""
    return 2.5 * sum((d - 1) if i % 2 == 0 else (5 - d) for i, d in enumerate(tra_loi))

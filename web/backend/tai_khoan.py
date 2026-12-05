# -*- coding: utf-8 -*-
"""
TAI KHOAN NGUOI DUNG + QUAN TRI (11/2026) -> SQLite ung_dung/du_lieu_app/tai_khoan.db (bien moi truong TAI_KHOAN_DB de
chay thu, khong lan du lieu that). TACH RIENG khoi hanh_vi.db: du lieu thu nghiem an danh khong gan voi email.

Bang:
  nguoi_dung   (id, email UNIQUE, ten, mat_khau = pbkdf2_sha256$vong$muoi$bam, vai_tro user|admin, khoa 0|1,
                phai_doi_mk 0|1 (sau khi quan tri dat lai), t_tao, t_dang_nhap)
  phien_dn     (bam_token PRIMARY KEY, id_nd, t_tao, t_het_han, dia_chi)    token goc chi nam trong cookie HttpOnly
  lich_luu     (id, id_nd, ten, t_tao, t_sua, tuyen, so_ngay, so_nguoi, tong, ngan_sach, ngay_bd, trang_thai (pickle kq/yc
                de mo lai va sua tiep), anh_chup (JSON ket_qua de xem nhanh))
  bao_loi      (id, id_nd, t, vung, ten, ma, loai gia|gio|vi_tri|khong_ton_tai|khac, noi_dung, trang_thai
                cho|da_sua|bo_qua, phan_hoi, t_xu_ly, id_qt)
  sua_dia_diem (id, t, id_qt, vung, ten, truong gia_ve|mo_dong|phut|an|loai_bo, gia_tri, gia_tri_cu, ly_do, con_hieu_luc)
  nhat_ky_qt   (id, t, id_qt, hanh_dong, doi_tuong, chi_tiet)
  gia_mua      (id, t, id_qt, vung, ten, tu_ngay, den_ngay, loai_ngay tat_ca|ngay_thuong|cuoi_tuan|le, gia, gia_tre,
                gia_qt, nguon, ghi_chu, ngay_kiem_tra, con_hieu_luc)  gia ve theo ngay / mua (lap_lich_vn.gia_theo_ngay)
  ho_so_tk     (id_nd, t, du_lieu)  ho so so thich (ca_nhan_hoa.HoSo) cua tai khoan -> mang sang thiet bi khac
Mat khau: PBKDF2-HMAC-SHA256 200.000 vong, muoi 16 byte (thu vien chuan, khong them phu thuoc).
"""
import datetime as dt
import hashlib
import hmac
import json
import os
import pickle
import re
import secrets
import sqlite3
import threading
import time

UNG_DUNG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung")
DB = os.environ.get("TAI_KHOAN_DB") or os.path.join(UNG_DUNG, "du_lieu_app", "tai_khoan.db")
VONG = 200_000
HAN_PHIEN = dt.timedelta(days=30)
LOAI_BAO = {"gia": "Giá vé sai", "gio": "Giờ mở cửa sai", "vi_tri": "Vị trí trên bản đồ sai",
            "khong_ton_tai": "Địa điểm không còn / không tồn tại", "khac": "Khác"}
TRUONG_SUA = ("gia_ve", "mo_dong", "phut", "an", "loai_bo", "hien_lai")
_RE_EMAIL = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,}$")
_khoa = threading.Lock()


class LoiTaiKhoan(ValueError):
    def __init__(self, thong_bao, ma=400):
        super().__init__(thong_bao)
        self.ma = ma


def bay_gio():
    return dt.datetime.now().isoformat(timespec="seconds")


def ket_noi():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    c.executescript("""
    CREATE TABLE IF NOT EXISTS nguoi_dung (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, ten TEXT,
        mat_khau TEXT NOT NULL, vai_tro TEXT NOT NULL DEFAULT 'user', khoa INTEGER NOT NULL DEFAULT 0,
        phai_doi_mk INTEGER NOT NULL DEFAULT 0, t_tao TEXT, t_dang_nhap TEXT);
    CREATE TABLE IF NOT EXISTS phien_dn (bam_token TEXT PRIMARY KEY, id_nd INTEGER NOT NULL REFERENCES nguoi_dung(id)
        ON DELETE CASCADE, t_tao TEXT, t_het_han TEXT, dia_chi TEXT);
    CREATE TABLE IF NOT EXISTS lich_luu (id INTEGER PRIMARY KEY AUTOINCREMENT, id_nd INTEGER NOT NULL
        REFERENCES nguoi_dung(id) ON DELETE CASCADE, ten TEXT, t_tao TEXT, t_sua TEXT, tuyen TEXT, so_ngay INTEGER,
        so_nguoi INTEGER, tong REAL, ngan_sach REAL, ngay_bd TEXT, trang_thai BLOB, anh_chup TEXT);
    CREATE TABLE IF NOT EXISTS bao_loi (id INTEGER PRIMARY KEY AUTOINCREMENT, id_nd INTEGER REFERENCES nguoi_dung(id)
        ON DELETE SET NULL, t TEXT, vung TEXT, ten TEXT, ma INTEGER, loai TEXT, noi_dung TEXT,
        trang_thai TEXT NOT NULL DEFAULT 'cho', phan_hoi TEXT, t_xu_ly TEXT, id_qt INTEGER);
    CREATE TABLE IF NOT EXISTS sua_dia_diem (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, vung TEXT,
        ten TEXT, truong TEXT, gia_tri TEXT, gia_tri_cu TEXT, ly_do TEXT, con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS nhat_ky_qt (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, hanh_dong TEXT,
        doi_tuong TEXT, chi_tiet TEXT);
    CREATE TABLE IF NOT EXISTS gia_mua (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, vung TEXT, ten TEXT,
        tu_ngay TEXT NOT NULL, den_ngay TEXT NOT NULL, loai_ngay TEXT NOT NULL DEFAULT 'tat_ca', gia REAL NOT NULL,
        gia_tre REAL, gia_qt REAL, nguon TEXT, ghi_chu TEXT, ngay_kiem_tra TEXT, con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE INDEX IF NOT EXISTS ix_gia_mua ON gia_mua(vung, ten);
    CREATE TABLE IF NOT EXISTS thong_bao (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, muc TEXT NOT NULL
        DEFAULT 'thong_tin', vung TEXT, noi_dung TEXT NOT NULL, tu_ngay TEXT NOT NULL, den_ngay TEXT NOT NULL,
        con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS sua_chi_phi (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, vung TEXT,
        truong TEXT, gia_tri REAL, gia_tri_cu REAL, ly_do TEXT, con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS dia_diem_them (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER, vung TEXT NOT NULL,
        ten TEXT NOT NULL, nhom TEXT NOT NULL, lat REAL NOT NULL, lon REAL NOT NULL, phut REAL NOT NULL, mo TEXT NOT NULL,
        dong TEXT NOT NULL, nghi TEXT, gia_ve REAL NOT NULL, mo_ta TEXT, nguon TEXT NOT NULL, muc_noi_tieng TEXT NOT NULL
        DEFAULT 'vua', vec TEXT, con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS chuyen_lien_vung (id INTEGER PRIMARY KEY AUTOINCREMENT, t TEXT, id_qt INTEGER,
        tu_vung TEXT NOT NULL, den_vung TEXT NOT NULL, phuong_tien TEXT NOT NULL, hang TEXT, gio_di TEXT,
        thoi_luong REAL NOT NULL, gia REAL NOT NULL, ngay_chay TEXT, nguon TEXT NOT NULL, ngay_kiem_tra TEXT,
        con_hieu_luc INTEGER NOT NULL DEFAULT 1);
    CREATE TABLE IF NOT EXISTS nghi_van_bo_qua (vung TEXT, ten TEXT, luat TEXT, t TEXT, id_qt INTEGER, ghi_chu TEXT,
        PRIMARY KEY (vung, ten, luat));
    CREATE TABLE IF NOT EXISTS ho_so_tk (id_nd INTEGER PRIMARY KEY REFERENCES nguoi_dung(id) ON DELETE CASCADE,
        t TEXT, du_lieu TEXT);
    CREATE INDEX IF NOT EXISTS ix_lich_nd ON lich_luu(id_nd);
    -- CUNG SUA LICH (03/12/2026): thanh vien duoc moi sua, ma moi, lich su phien ban (ai luu, luc nao, doi gi)
    CREATE TABLE IF NOT EXISTS lich_thanh_vien (id_lich INTEGER NOT NULL REFERENCES lich_luu(id) ON DELETE CASCADE,
        id_nd INTEGER NOT NULL REFERENCES nguoi_dung(id) ON DELETE CASCADE, t_them TEXT, PRIMARY KEY (id_lich, id_nd));
    CREATE TABLE IF NOT EXISTS lich_moi_sua (id_lich INTEGER PRIMARY KEY REFERENCES lich_luu(id) ON DELETE CASCADE,
        ma TEXT UNIQUE NOT NULL, t_tao TEXT);
    CREATE TABLE IF NOT EXISTS lich_phien_ban (id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_lich INTEGER NOT NULL REFERENCES lich_luu(id) ON DELETE CASCADE, phien_ban INTEGER NOT NULL,
        id_nd INTEGER REFERENCES nguoi_dung(id) ON DELETE SET NULL, ten_nd TEXT, t TEXT, tom_tat TEXT);
    CREATE INDEX IF NOT EXISTS ix_tv_nd ON lich_thanh_vien(id_nd);
    CREATE INDEX IF NOT EXISTS ix_pb_lich ON lich_phien_ban(id_lich, phien_ban);
    CREATE INDEX IF NOT EXISTS ix_bao_tt ON bao_loi(trang_thai);
    """)
    return c


# ============================================================================ mat khau
def bam_mat_khau(mk, muoi=None, vong=VONG):
    muoi = muoi or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", mk.encode("utf-8"), muoi.encode(), vong).hex()
    return f"pbkdf2_sha256${vong}${muoi}${h}"


def dung_mat_khau(mk, luu):
    try:
        _, vong, muoi, h = luu.split("$")
        return hmac.compare_digest(bam_mat_khau(mk, muoi, int(vong)).split("$")[3], h)
    except (ValueError, AttributeError):
        return False


def kiem_mat_khau(mk):
    if len(mk) < 8:
        raise LoiTaiKhoan("Mật khẩu cần ít nhất 8 ký tự")
    if len(mk) > 128:
        raise LoiTaiKhoan("Mật khẩu quá dài (tối đa 128 ký tự)")
    if not (re.search(r"[A-Za-zÀ-ỹ]", mk) and re.search(r"\d", mk)):
        raise LoiTaiKhoan("Mật khẩu cần có cả chữ và số")


def chuan_email(email):
    e = (email or "").strip().lower()
    if not _RE_EMAIL.match(e):
        raise LoiTaiKhoan("Email không hợp lệ")
    return e


def _bam_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


# ============================================================================ chong do mat khau (bo nho)
_that_bai = {}                    # khoa -> [so lan, thoi diem mo lai]
TOI_DA_SAI, PHUT_KHOA = 5, 5


def _kiem_do(khoa):
    with _khoa:
        x = _that_bai.get(khoa)
        if x and x[0] >= TOI_DA_SAI and time.time() < x[1]:
            raise LoiTaiKhoan(f"Đăng nhập sai quá {TOI_DA_SAI} lần – thử lại sau {PHUT_KHOA} phút", 429)


def _ghi_sai(khoa):
    with _khoa:
        x = _that_bai.setdefault(khoa, [0, 0])
        if time.time() > x[1] and x[0] >= TOI_DA_SAI:
            x[0] = 0
        x[0] += 1
        x[1] = time.time() + PHUT_KHOA * 60


def _xoa_sai(khoa):
    with _khoa:
        _that_bai.pop(khoa, None)


# ============================================================================ nguoi dung
def cong_khai(r):
    """thong tin nguoi dung tra ve giao dien (khong co mat khau)."""
    return None if r is None else dict(id=r["id"], email=r["email"], ten=r["ten"], vai_tro=r["vai_tro"],
                                       khoa=bool(r["khoa"]), phai_doi_mk=bool(r["phai_doi_mk"]), t_tao=r["t_tao"],
                                       t_dang_nhap=r["t_dang_nhap"])


def dang_ky(email, ten, mk):
    email = chuan_email(email)
    ten = (ten or "").strip()[:60] or email.split("@")[0]
    kiem_mat_khau(mk)
    with ket_noi() as c:
        if c.execute("SELECT 1 FROM nguoi_dung WHERE email = ?", (email,)).fetchone():
            raise LoiTaiKhoan("Email này đã được đăng ký", 409)
        cur = c.execute("INSERT INTO nguoi_dung (email, ten, mat_khau, t_tao) VALUES (?, ?, ?, ?)",
                        (email, ten, bam_mat_khau(mk), bay_gio()))
        return cong_khai(c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (cur.lastrowid,)).fetchone())


def dang_nhap(email, mk, dia_chi=""):
    """-> (token, nguoi_dung). Sai mat khau / khong co email: CUNG mot thong bao (khong lo email nao da dang ky)."""
    email = (email or "").strip().lower()
    khoa_do = f"{email}|{dia_chi}"
    _kiem_do(khoa_do)
    with ket_noi() as c:
        r = c.execute("SELECT * FROM nguoi_dung WHERE email = ?", (email,)).fetchone()
        if r is None or not dung_mat_khau(mk, r["mat_khau"]):
            _ghi_sai(khoa_do)
            raise LoiTaiKhoan("Email hoặc mật khẩu không đúng", 401)
        if r["khoa"]:
            raise LoiTaiKhoan("Tài khoản đã bị khóa – liên hệ quản trị viên", 403)
        _xoa_sai(khoa_do)
        return _tao_phien(c, r["id"], dia_chi)


def _tao_phien(c, id_nd, dia_chi=""):
    token = secrets.token_urlsafe(32)
    bd = dt.datetime.now()
    c.execute("DELETE FROM phien_dn WHERE t_het_han < ?", (bd.isoformat(timespec="seconds"),))
    c.execute("INSERT INTO phien_dn VALUES (?, ?, ?, ?, ?)", (_bam_token(token), id_nd, bd.isoformat(
        timespec="seconds"), (bd + HAN_PHIEN).isoformat(timespec="seconds"), (dia_chi or "")[:64]))
    c.execute("UPDATE nguoi_dung SET t_dang_nhap = ? WHERE id = ?", (bay_gio(), id_nd))
    return token, cong_khai(c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone())


def dang_nhap_ngoai(email, ten="", dia_chi=""):
    """DANG NHAP BANG TAI KHOAN GOOGLE (OpenID Connect qua Authlib, 22/11/2026): CHI goi khi nha cung cap xac nhan email
    da xac minh (email_verified). Chua co tai khoan -> tao moi voi mat khau NGAU NHIEN (muon dang nhap bang mat khau thi
    dung "Quen mat khau"). -> (token, nguoi_dung)."""
    email = chuan_email(email)
    with ket_noi() as c:
        r = c.execute("SELECT * FROM nguoi_dung WHERE email = ?", (email,)).fetchone()
        if r is None:
            cur = c.execute("INSERT INTO nguoi_dung (email, ten, mat_khau, t_tao) VALUES (?, ?, ?, ?)",
                            (email, (ten or "").strip()[:60] or email.split("@")[0],
                             bam_mat_khau(secrets.token_urlsafe(24)), bay_gio()))
            r = c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (cur.lastrowid,)).fetchone()
        if r["khoa"]:
            raise LoiTaiKhoan("Tài khoản đã bị khóa – liên hệ quản trị viên", 403)
        return _tao_phien(c, r["id"], dia_chi)


def tu_token(token):
    """nguoi dung cua cookie (None neu khong co / het han / bi khoa)."""
    if not token:
        return None
    with ket_noi() as c:
        r = c.execute("SELECT n.* FROM phien_dn p JOIN nguoi_dung n ON n.id = p.id_nd WHERE p.bam_token = ? "
                      "AND p.t_het_han > ?", (_bam_token(token), bay_gio())).fetchone()
    return None if r is None or r["khoa"] else cong_khai(r)


def dang_xuat(token, tat_ca=False):
    if not token:
        return
    with ket_noi() as c:
        if tat_ca:
            r = c.execute("SELECT id_nd FROM phien_dn WHERE bam_token = ?", (_bam_token(token),)).fetchone()
            if r:
                c.execute("DELETE FROM phien_dn WHERE id_nd = ?", (r[0],))
        c.execute("DELETE FROM phien_dn WHERE bam_token = ?", (_bam_token(token),))


def sua_ho_so(id_nd, ten):
    ten = (ten or "").strip()[:60]
    if not ten:
        raise LoiTaiKhoan("Tên không được để trống")
    with ket_noi() as c:
        c.execute("UPDATE nguoi_dung SET ten = ? WHERE id = ?", (ten, id_nd))
        return cong_khai(c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone())


def doi_mat_khau(id_nd, mk_cu, mk_moi, token_giu=None):
    kiem_mat_khau(mk_moi)
    with ket_noi() as c:
        r = c.execute("SELECT mat_khau FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if r is None or not dung_mat_khau(mk_cu, r[0]):
            raise LoiTaiKhoan("Mật khẩu hiện tại không đúng", 401)
        if mk_cu == mk_moi:
            raise LoiTaiKhoan("Mật khẩu mới phải khác mật khẩu cũ")
        c.execute("UPDATE nguoi_dung SET mat_khau = ?, phai_doi_mk = 0 WHERE id = ?", (bam_mat_khau(mk_moi), id_nd))
        # dang xuat moi thiet bi khac (giu phien hien tai)
        c.execute("DELETE FROM phien_dn WHERE id_nd = ? AND bam_token != ?", (id_nd, _bam_token(token_giu or "")))


def xoa_tai_khoan(id_nd, mk):
    with ket_noi() as c:
        r = c.execute("SELECT mat_khau, vai_tro FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if r is None or not dung_mat_khau(mk, r[0]):
            raise LoiTaiKhoan("Mật khẩu không đúng", 401)
        if r[1] == "admin" and c.execute("SELECT COUNT(*) FROM nguoi_dung WHERE vai_tro = 'admin' AND khoa = 0"
                                         ).fetchone()[0] <= 1:
            raise LoiTaiKhoan("Bạn là quản trị viên cuối cùng – hãy cấp quyền cho người khác trước khi xóa tài khoản")
        c.execute("DELETE FROM nguoi_dung WHERE id = ?", (id_nd,))


# ============================================================================ ho so so thich cua tai khoan
def luu_ho_so_tk(id_nd, du_lieu):
    with ket_noi() as c:
        c.execute("INSERT OR REPLACE INTO ho_so_tk VALUES (?, ?, ?)", (id_nd, bay_gio(), json.dumps(du_lieu, ensure_ascii=False)))


def nap_ho_so_tk(id_nd):
    with ket_noi() as c:
        r = c.execute("SELECT du_lieu FROM ho_so_tk WHERE id_nd = ?", (id_nd,)).fetchone()
    return json.loads(r[0]) if r else None


def xoa_ho_so_tk(id_nd):
    with ket_noi() as c:
        c.execute("DELETE FROM ho_so_tk WHERE id_nd = ?", (id_nd,))


# ============================================================================ lich da luu
def _tom_tat_lich(anh):
    tuyen = " → ".join(t["ten"] for t in anh.get("tuyen", []))
    return tuyen, anh.get("so_ngay"), anh.get("so_nguoi"), anh.get("tong"), anh.get("ngan_sach"), anh.get("ngay_bat_dau")


QUYEN_SQL = "(l.id_nd = ? OR EXISTS (SELECT 1 FROM lich_thanh_vien t WHERE t.id_lich = l.id AND t.id_nd = ?))"
TOI_DA_THANH_VIEN = 10


def _phien_ban(c, id_lich):
    """-> (so phien ban hien tai, dong lich su cuoi | None); lich chua luu lan nao qua co che phien ban -> 0."""
    r = c.execute("SELECT * FROM lich_phien_ban WHERE id_lich = ? ORDER BY phien_ban DESC LIMIT 1", (id_lich,)).fetchone()
    return (int(r["phien_ban"]), r) if r else (0, None)


def _diem_anh(anh):
    return [x.get("ten") for n in (anh or {}).get("ngay", []) for x in n.get("muc", []) if x.get("loai_nut") == "dia_danh"]


def tom_tat_thay_doi(anh_cu, anh_moi):
    """so sanh 2 ban chup -> 'thêm A, B; bỏ C' | 'đổi ngày / thứ tự điểm' | 'cập nhật chi tiết'."""
    cu, moi = _diem_anh(anh_cu), _diem_anh(anh_moi)
    them = [t for t in moi if t not in cu]
    bo = [t for t in cu if t not in moi]
    ph = ([f"thêm {', '.join(them[:4])}" + (f" và {len(them) - 4} điểm khác" if len(them) > 4 else "")] if them else []) + \
         ([f"bỏ {', '.join(bo[:4])}" + (f" và {len(bo) - 4} điểm khác" if len(bo) > 4 else "")] if bo else [])
    if ph:
        return "; ".join(ph)
    ng = lambda a: [[x.get("ten") for x in n.get("muc", []) if x.get("loai_nut") == "dia_danh"]  # noqa: E731
                    for n in (a or {}).get("ngay", [])]
    return "đổi ngày / thứ tự điểm" if ng(anh_cu) != ng(anh_moi) else "cập nhật chi tiết"


def luu_lich(id_nd, ten, trang_thai, anh_chup, id_lich=None, phien_ban=None, ten_nd=""):
    """trang_thai: dict (kq, yc, tuyen_lap, bat_buoc) -> pickle (chi do may chu tao, khong nhan tu nguoi dung).
    CUNG SUA (03/12/2026): id_lich cua NGUOI KHAC ma id_nd la thanh vien -> duoc cap nhat. phien_ban = so phien ban luc
    nguoi dung mo lich; khac phien ban hien tai (nguoi khac da luu xen vao) -> LoiTaiKhoan 409, KHONG ghi de.
    Moi lan cap nhat ghi 1 dong lich_phien_ban (ai, luc nao, tom tat thay doi). -> (id, phien_ban moi)."""
    tuyen, so_ngay, so_nguoi, tong, ns, ngay_bd = _tom_tat_lich(anh_chup)
    ten = (ten or "").strip()[:80]
    blob = pickle.dumps(trang_thai, protocol=pickle.HIGHEST_PROTOCOL)
    anh = json.dumps(anh_chup, ensure_ascii=False)
    with ket_noi() as c:
        if id_lich is not None:
            c.execute("BEGIN IMMEDIATE")                 # kiem phien ban + ghi trong 1 giao tac (2 nguoi luu cung luc)
            r = c.execute(f"SELECT l.ten, l.anh_chup FROM lich_luu l WHERE l.id = ? AND {QUYEN_SQL}",
                          (id_lich, id_nd, id_nd)).fetchone()
            if r is None:
                raise LoiTaiKhoan("Không tìm thấy lịch", 404)
            pb, cuoi = _phien_ban(c, id_lich)
            if phien_ban is not None and int(phien_ban) != pb and cuoi is not None:
                raise LoiTaiKhoan(f"{cuoi['ten_nd'] or 'Người khác'} đã lưu lịch này lúc {str(cuoi['t'])[11:16]} "
                                  f"{str(cuoi['t'])[8:10]}/{str(cuoi['t'])[5:7]} ({cuoi['tom_tat']}) sau khi bạn mở. "
                                  "Mở lại bản mới nhất rồi sửa tiếp, hoặc lưu thay đổi của bạn thành lịch mới.", 409)
            try:
                tt_ = tom_tat_thay_doi(json.loads(r["anh_chup"]), anh_chup)
            except Exception:                                # noqa: BLE001
                tt_ = "cập nhật"
            c.execute("UPDATE lich_luu SET ten = ?, t_sua = ?, tuyen = ?, so_ngay = ?, so_nguoi = ?, tong = ?, "
                      "ngan_sach = ?, ngay_bd = ?, trang_thai = ?, anh_chup = ? WHERE id = ?",
                      (ten or r["ten"], bay_gio(), tuyen, so_ngay, so_nguoi, tong, ns, ngay_bd, blob, anh, id_lich))
            c.execute("INSERT INTO lich_phien_ban (id_lich, phien_ban, id_nd, ten_nd, t, tom_tat) VALUES (?, ?, ?, ?, ?, ?)",
                      (id_lich, pb + 1, id_nd, (ten_nd or "")[:60], bay_gio(), tt_))
            return id_lich, pb + 1
        ten = ten or f"{tuyen} – {so_ngay} ngày"
        if c.execute("SELECT COUNT(*) FROM lich_luu WHERE id_nd = ?", (id_nd,)).fetchone()[0] >= 100:
            raise LoiTaiKhoan("Đã lưu tối đa 100 lịch – hãy xóa bớt lịch cũ")
        return c.execute("INSERT INTO lich_luu (id_nd, ten, t_tao, t_sua, tuyen, so_ngay, so_nguoi, tong, ngan_sach, "
                         "ngay_bd, trang_thai, anh_chup) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (id_nd, ten, bay_gio(), bay_gio(), tuyen, so_ngay, so_nguoi, tong, ns, ngay_bd, blob, anh)
                         ).lastrowid, 0


def ds_lich(id_nd):
    """lich cua minh + lich duoc moi cung sua (chung = 1, ten_chu)."""
    with ket_noi() as c:
        return [dict(r) for r in c.execute(
            "SELECT l.id, l.ten, l.t_tao, l.t_sua, l.tuyen, l.so_ngay, l.so_nguoi, l.tong, l.ngan_sach, l.ngay_bd, "
            "CASE WHEN l.id_nd = ? THEN 0 ELSE 1 END AS chung, n.ten AS ten_chu, "
            "(SELECT COUNT(*) FROM lich_thanh_vien t WHERE t.id_lich = l.id) AS so_thanh_vien "
            f"FROM lich_luu l JOIN nguoi_dung n ON n.id = l.id_nd WHERE {QUYEN_SQL} ORDER BY l.t_sua DESC",
            (id_nd, id_nd, id_nd))]


def lay_lich(id_nd, id_lich):
    """-> (dong thong tin, trang_thai (dict), anh_chup (dict)). Chu lich HOAC thanh vien cung sua (03/12/2026)."""
    with ket_noi() as c:
        r = c.execute(f"SELECT l.*, n.ten AS ten_chu FROM lich_luu l JOIN nguoi_dung n ON n.id = l.id_nd "
                      f"WHERE l.id = ? AND {QUYEN_SQL}", (id_lich, id_nd, id_nd)).fetchone()
        pb = _phien_ban(c, id_lich)[0] if r is not None else 0
    if r is None:
        raise LoiTaiKhoan("Không tìm thấy lịch", 404)
    tt = None
    try:
        tt = pickle.loads(r["trang_thai"])
    except Exception:                                    # noqa: BLE001 - lich luu tu phien ban cu cua bo lap lich
        tt = None
    info = {k: r[k] for k in ("id", "ten", "t_tao", "t_sua", "tuyen", "so_ngay", "so_nguoi", "tong", "ngan_sach", "ngay_bd")}
    info.update(phien_ban=pb, vai_tro="chu" if r["id_nd"] == id_nd else "thanh_vien", ten_chu=r["ten_chu"])
    return info, tt, json.loads(r["anh_chup"])


# ============================================================================ CUNG SUA LICH (03/12/2026)
# Chu lich tao LINK MOI (ma ngau nhien) -> nguoi da dang nhap mo link = thanh vien: mo lich, sua bang moi cong cu cua
# app, luu de vao cung lich (kiem phien ban, khong ghi de im lang), dung chung so chi tieu / hanh ly / dat cho / nhat ky.
# Chi CHU: tat / doi link, xoa thanh vien, doi ten / xoa lich, bat link chia se chi xem. Thanh vien tu roi duoc.
def _chu_lich(c, id_nd, id_lich):
    r = c.execute("SELECT * FROM lich_luu WHERE id = ? AND id_nd = ?", (id_lich, id_nd)).fetchone()
    if r is None:                                     # nguoi la -> 404 (khong lo lich ton tai); nguoi cung sua -> 403
        tv = c.execute("SELECT 1 FROM lich_thanh_vien WHERE id_lich = ? AND id_nd = ?", (id_lich, id_nd)).fetchone()
        raise LoiTaiKhoan("Chỉ chủ lịch làm được việc này", 403) if tv else LoiTaiKhoan("Không tìm thấy lịch", 404)
    return r


def bat_moi_sua(id_nd, id_lich, doi=False):
    """tao (hoac doi = thu hoi link cu, tao link moi) ma moi cung sua -> ma."""
    import secrets
    with ket_noi() as c:
        _chu_lich(c, id_nd, id_lich)
        r = c.execute("SELECT ma FROM lich_moi_sua WHERE id_lich = ?", (id_lich,)).fetchone()
        if r and not doi:
            return r["ma"]
        ma = secrets.token_urlsafe(12)
        c.execute("INSERT OR REPLACE INTO lich_moi_sua (id_lich, ma, t_tao) VALUES (?, ?, ?)", (id_lich, ma, bay_gio()))
        return ma


def tat_moi_sua(id_nd, id_lich):
    """tat link moi (thanh vien da tham gia van giu quyen - xoa rieng tung nguoi)."""
    with ket_noi() as c:
        _chu_lich(c, id_nd, id_lich)
        c.execute("DELETE FROM lich_moi_sua WHERE id_lich = ?", (id_lich,))


def tham_gia_sua(id_nd, ma):
    """nguoi da dang nhap mo link moi -> thanh vien; -> id_lich. Chu lich mo link cua chinh minh -> tra id_lich."""
    if not ma or len(ma) > 40:
        raise LoiTaiKhoan("Link mời không hợp lệ", 404)
    with ket_noi() as c:
        r = c.execute("SELECT m.id_lich, l.id_nd FROM lich_moi_sua m JOIN lich_luu l ON l.id = m.id_lich WHERE m.ma = ?",
                      (ma,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Link mời đã bị tắt hoặc không tồn tại – hãy xin chủ lịch link mới", 404)
        if r["id_nd"] == id_nd:
            return r["id_lich"]
        co = c.execute("SELECT 1 FROM lich_thanh_vien WHERE id_lich = ? AND id_nd = ?", (r["id_lich"], id_nd)).fetchone()
        if not co:
            if c.execute("SELECT COUNT(*) FROM lich_thanh_vien WHERE id_lich = ?", (r["id_lich"],)).fetchone()[0] \
                    >= TOI_DA_THANH_VIEN:
                raise LoiTaiKhoan(f"Lịch này đã đủ {TOI_DA_THANH_VIEN} người cùng sửa")
            c.execute("INSERT INTO lich_thanh_vien (id_lich, id_nd, t_them) VALUES (?, ?, ?)",
                      (r["id_lich"], id_nd, bay_gio()))
        return r["id_lich"]


def xoa_thanh_vien(id_nd, id_lich, id_tv):
    """chu xoa 1 thanh vien, hoac thanh vien tu roi (id_tv == id_nd)."""
    with ket_noi() as c:
        if id_tv != id_nd:
            _chu_lich(c, id_nd, id_lich)
        if not c.execute("DELETE FROM lich_thanh_vien WHERE id_lich = ? AND id_nd = ?", (id_lich, id_tv)).rowcount:
            raise LoiTaiKhoan("Không tìm thấy thành viên", 404)


def thong_tin_cung_sua(id_nd, id_lich, n_lich_su=30):
    """-> dict(vai_tro, chu, thanh_vien=[{id, ten}], ma_moi (chi chu), phien_ban, lich_su=[{phien_ban, ten_nd, t, tom_tat}])."""
    with ket_noi() as c:
        r = c.execute(f"SELECT l.id_nd, n.ten AS ten_chu FROM lich_luu l JOIN nguoi_dung n ON n.id = l.id_nd "
                      f"WHERE l.id = ? AND {QUYEN_SQL}", (id_lich, id_nd, id_nd)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không tìm thấy lịch", 404)
        chu = r["id_nd"] == id_nd
        tv = [dict(id=x["id"], ten=x["ten"] or "Thành viên", t_them=x["t_them"]) for x in c.execute(
            "SELECT n.id, n.ten, t.t_them FROM lich_thanh_vien t JOIN nguoi_dung n ON n.id = t.id_nd "
            "WHERE t.id_lich = ? ORDER BY t.t_them", (id_lich,))]
        m = c.execute("SELECT ma FROM lich_moi_sua WHERE id_lich = ?", (id_lich,)).fetchone() if chu else None
        ls = [dict(phien_ban=x["phien_ban"], ten_nd=x["ten_nd"] or "", t=x["t"], tom_tat=x["tom_tat"]) for x in c.execute(
            "SELECT * FROM lich_phien_ban WHERE id_lich = ? ORDER BY phien_ban DESC LIMIT ?", (id_lich, n_lich_su))]
        pb = _phien_ban(c, id_lich)[0]
    return dict(vai_tro="chu" if chu else "thanh_vien", ten_chu=r["ten_chu"] or "", thanh_vien=tv,
                ma_moi=m["ma"] if m else None, phien_ban=pb, lich_su=ls)


def doi_ten_lich(id_nd, id_lich, ten):
    ten = (ten or "").strip()[:80]
    if not ten:
        raise LoiTaiKhoan("Tên lịch không được để trống")
    with ket_noi() as c:
        if not c.execute("UPDATE lich_luu SET ten = ? WHERE id = ? AND id_nd = ?", (ten, id_lich, id_nd)).rowcount:
            raise LoiTaiKhoan("Không tìm thấy lịch", 404)


def xoa_lich(id_nd, id_lich):
    with ket_noi() as c:
        if not c.execute("DELETE FROM lich_luu WHERE id = ? AND id_nd = ?", (id_lich, id_nd)).rowcount:
            raise LoiTaiKhoan("Không tìm thấy lịch", 404)


# ============================================================================ bao loi dia diem
def gui_bao_loi(id_nd, vung, ten, ma, loai, noi_dung):
    if loai not in LOAI_BAO:
        raise LoiTaiKhoan("Loại báo lỗi không hợp lệ")
    noi_dung = (noi_dung or "").strip()[:1000]
    if loai in ("gia", "gio", "khac") and len(noi_dung) < 3:
        raise LoiTaiKhoan("Hãy ghi thông tin đúng (vd giá vé / giờ mở cửa bạn biết)")
    with ket_noi() as c:
        mot_gio = (dt.datetime.now() - dt.timedelta(hours=1)).isoformat(timespec="seconds")
        if c.execute("SELECT COUNT(*) FROM bao_loi WHERE id_nd = ? AND t > ?", (id_nd, mot_gio)).fetchone()[0] >= 20:
            raise LoiTaiKhoan("Bạn đã gửi nhiều báo lỗi trong 1 giờ – hãy thử lại sau", 429)
        return c.execute("INSERT INTO bao_loi (id_nd, t, vung, ten, ma, loai, noi_dung) VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (id_nd, bay_gio(), vung, ten, ma, loai, noi_dung)).lastrowid


def ds_bao_loi_cua(id_nd):
    with ket_noi() as c:
        return [dict(r) for r in c.execute("SELECT id, t, vung, ten, loai, noi_dung, trang_thai, phan_hoi, t_xu_ly "
                                           "FROM bao_loi WHERE id_nd = ? ORDER BY t DESC LIMIT 200", (id_nd,))]


# ============================================================================ QUAN TRI
def ghi_nhat_ky(c, id_qt, hanh_dong, doi_tuong, **chi_tiet):
    c.execute("INSERT INTO nhat_ky_qt (t, id_qt, hanh_dong, doi_tuong, chi_tiet) VALUES (?, ?, ?, ?, ?)",
              (bay_gio(), id_qt, hanh_dong, str(doi_tuong), json.dumps(chi_tiet, ensure_ascii=False) if chi_tiet else None))


def qt_ds_nguoi_dung(q="", vai_tro="", trang=1, moi_trang=20):
    dk, ts = ["1 = 1"], []
    if q:
        dk.append("(email LIKE ? OR ten LIKE ?)")
        ts += [f"%{q}%", f"%{q}%"]
    if vai_tro in ("user", "admin"):
        dk.append("vai_tro = ?")
        ts.append(vai_tro)
    if vai_tro == "khoa":
        dk.append("khoa = 1")
    w = " AND ".join(dk)
    with ket_noi() as c:
        tong = c.execute(f"SELECT COUNT(*) FROM nguoi_dung WHERE {w}", ts).fetchone()[0]
        rows = c.execute(f"SELECT n.*, (SELECT COUNT(*) FROM lich_luu l WHERE l.id_nd = n.id) AS so_lich, "
                         f"(SELECT COUNT(*) FROM bao_loi b WHERE b.id_nd = n.id) AS so_bao FROM nguoi_dung n WHERE {w} "
                         f"ORDER BY n.id DESC LIMIT ? OFFSET ?", ts + [moi_trang, (max(1, trang) - 1) * moi_trang]).fetchall()
    return dict(tong=tong, trang=trang, moi_trang=moi_trang,
                ds=[dict(cong_khai(r), so_lich=r["so_lich"], so_bao=r["so_bao"]) for r in rows])


def _so_admin_con(c, tru_id=None):
    return c.execute("SELECT COUNT(*) FROM nguoi_dung WHERE vai_tro = 'admin' AND khoa = 0 AND id != ?",
                     (tru_id or -1,)).fetchone()[0]


def qt_sua_nguoi_dung(id_qt, id_nd, vai_tro=None, khoa=None, ten=None):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có người dùng này", 404)
        if id_nd == id_qt and (vai_tro == "user" or khoa):
            raise LoiTaiKhoan("Không thể tự hạ quyền hoặc tự khóa tài khoản đang dùng")
        if r["vai_tro"] == "admin" and (vai_tro == "user" or khoa) and _so_admin_con(c, id_nd) == 0:
            raise LoiTaiKhoan("Phải còn ít nhất một quản trị viên đang hoạt động")
        doi = {}
        if vai_tro in ("user", "admin") and vai_tro != r["vai_tro"]:
            doi["vai_tro"] = vai_tro
        if khoa is not None and int(bool(khoa)) != r["khoa"]:
            doi["khoa"] = int(bool(khoa))
        if ten is not None and ten.strip() and ten.strip() != r["ten"]:
            doi["ten"] = ten.strip()[:60]
        if doi:
            c.execute(f"UPDATE nguoi_dung SET {', '.join(k + ' = ?' for k in doi)} WHERE id = ?", [*doi.values(), id_nd])
            if doi.get("khoa"):
                c.execute("DELETE FROM phien_dn WHERE id_nd = ?", (id_nd,))      # khoa -> dang xuat ngay
            ghi_nhat_ky(c, id_qt, "sua_nguoi_dung", r["email"], **doi)
        return cong_khai(c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone())


def qt_dat_lai_mat_khau(id_qt, id_nd):
    """tao mat khau tam (hien MOT lan cho quan tri vien); nguoi dung phai doi khi dang nhap lai."""
    tam = secrets.token_urlsafe(9)[:10] + str(secrets.randbelow(10))
    with ket_noi() as c:
        r = c.execute("SELECT email FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có người dùng này", 404)
        c.execute("UPDATE nguoi_dung SET mat_khau = ?, phai_doi_mk = 1 WHERE id = ?", (bam_mat_khau(tam), id_nd))
        c.execute("DELETE FROM phien_dn WHERE id_nd = ?", (id_nd,))
        ghi_nhat_ky(c, id_qt, "dat_lai_mat_khau", r["email"])
    return tam


def qt_xoa_nguoi_dung(id_qt, id_nd):
    if id_nd == id_qt:
        raise LoiTaiKhoan("Hãy xóa tài khoản của chính mình ở trang Tài khoản")
    with ket_noi() as c:
        r = c.execute("SELECT * FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có người dùng này", 404)
        if r["vai_tro"] == "admin" and _so_admin_con(c, id_nd) == 0:
            raise LoiTaiKhoan("Phải còn ít nhất một quản trị viên đang hoạt động")
        c.execute("DELETE FROM nguoi_dung WHERE id = ?", (id_nd,))
        ghi_nhat_ky(c, id_qt, "xoa_nguoi_dung", r["email"])


def qt_ds_bao_loi(trang_thai="cho", vung="", trang=1, moi_trang=30):
    dk, ts = ["1 = 1"], []
    if trang_thai in ("cho", "da_sua", "bo_qua"):
        dk.append("b.trang_thai = ?")
        ts.append(trang_thai)
    if vung:
        dk.append("b.vung = ?")
        ts.append(vung)
    w = " AND ".join(dk)
    with ket_noi() as c:
        tong = c.execute(f"SELECT COUNT(*) FROM bao_loi b WHERE {w}", ts).fetchone()[0]
        # Bao loi chua xu ly duoc dua len truoc va sap tu cu den moi de tranh
        # cac muc cu bi day xuong sau khi co bao cao moi. Cac muc da xu ly van
        # sap moi nhat truoc; o "Tat ca", hang cho luon xuat hien truoc.
        rows = c.execute(f"SELECT b.*, n.email, "
                         "(SELECT COUNT(*) FROM bao_loi b2 WHERE b2.trang_thai = 'cho' "
                         "AND b2.vung = b.vung AND b2.loai = b.loai "
                         "AND (b2.ma = b.ma OR b2.ten = b.ten)) AS so_trung "
                         f"FROM bao_loi b LEFT JOIN nguoi_dung n ON n.id = b.id_nd WHERE {w} "
                         "ORDER BY CASE WHEN b.trang_thai = 'cho' THEN 0 ELSE 1 END, "
                         "CASE WHEN b.trang_thai = 'cho' THEN b.t END ASC, b.t DESC "
                         "LIMIT ? OFFSET ?", ts + [moi_trang, (max(1, trang) - 1) * moi_trang]).fetchall()
    return dict(tong=tong, trang=trang, moi_trang=moi_trang, ds=[dict(r) for r in rows])


def qt_xu_ly_bao_loi(id_qt, id_bao, trang_thai, phan_hoi=""):
    if trang_thai not in ("cho", "da_sua", "bo_qua"):
        raise LoiTaiKhoan("Trạng thái không hợp lệ")
    with ket_noi() as c:
        r = c.execute("SELECT ten, vung FROM bao_loi WHERE id = ?", (id_bao,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có báo lỗi này", 404)
        c.execute("UPDATE bao_loi SET trang_thai = ?, phan_hoi = ?, t_xu_ly = ?, id_qt = ? WHERE id = ?",
                  (trang_thai, (phan_hoi or "").strip()[:1000] or None, bay_gio(), id_qt, id_bao))
        ghi_nhat_ky(c, id_qt, "xu_ly_bao_loi", f"#{id_bao} {r['ten']} ({r['vung']})", trang_thai=trang_thai)


def qt_them_sua(id_qt, vung, ten, truong, gia_tri, gia_tri_cu, ly_do):
    if truong not in TRUONG_SUA:
        raise LoiTaiKhoan("Trường không sửa được")
    with ket_noi() as c:
        # moi (diem, truong) chi 1 dong con hieu luc
        c.execute("UPDATE sua_dia_diem SET con_hieu_luc = 0 WHERE vung = ? AND ten = ? AND truong = ? AND con_hieu_luc = 1",
                  (vung, ten, truong))
        if truong == "hien_lai":                 # hien lai = huy an / loai bo do quan tri dat truoc do
            c.execute("UPDATE sua_dia_diem SET con_hieu_luc = 0 WHERE vung = ? AND ten = ? AND truong IN ('an', 'loai_bo')"
                      " AND con_hieu_luc = 1", (vung, ten))
        i = c.execute("INSERT INTO sua_dia_diem (t, id_qt, vung, ten, truong, gia_tri, gia_tri_cu, ly_do) VALUES "
                      "(?, ?, ?, ?, ?, ?, ?, ?)", (bay_gio(), id_qt, vung, ten, truong, str(gia_tri),
                                                   json.dumps(gia_tri_cu, ensure_ascii=False), ly_do)).lastrowid
        ghi_nhat_ky(c, id_qt, "sua_dia_diem", f"{ten} ({vung})", truong=truong, gia_tri=gia_tri, ly_do=ly_do)
        return i


def qt_huy_sua(id_qt, id_sua):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM sua_dia_diem WHERE id = ? AND con_hieu_luc = 1", (id_sua,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có chỉnh sửa này (hoặc đã hủy)", 404)
        c.execute("UPDATE sua_dia_diem SET con_hieu_luc = 0 WHERE id = ?", (id_sua,))
        ghi_nhat_ky(c, id_qt, "huy_sua_dia_diem", f"{r['ten']} ({r['vung']})", truong=r["truong"])
        d = dict(r)
        d["gia_tri_cu"] = json.loads(r["gia_tri_cu"]) if r["gia_tri_cu"] else None
        return d


def ds_sua_hieu_luc(vung=None, ten=None):
    dk, ts = ["s.con_hieu_luc = 1"], []
    if vung:
        dk.append("s.vung = ?")
        ts.append(vung)
    if ten:
        dk.append("s.ten = ?")
        ts.append(ten)
    with ket_noi() as c:
        return [dict(r) for r in c.execute(f"SELECT s.*, n.email AS email_qt FROM sua_dia_diem s LEFT JOIN nguoi_dung n "
                                           f"ON n.id = s.id_qt WHERE {' AND '.join(dk)} ORDER BY s.id", ts)]


# ---------------------------------------------------------------- GIA VE THEO NGAY / MUA
LOAI_NGAY = ("tat_ca", "ngay_thuong", "cuoi_tuan", "le")


def _so_tien(x, ten, bat_buoc=False):
    if x is None or str(x).strip() == "":
        if bat_buoc:
            raise LoiTaiKhoan(f"Thiếu {ten}")
        return None
    try:
        g = float(x)
    except (TypeError, ValueError):
        raise LoiTaiKhoan(f"{ten.capitalize()} phải là số") from None
    if not 0 <= g <= 50_000_000:
        raise LoiTaiKhoan(f"{ten.capitalize()} phải từ 0 đến 50 triệu")
    return g


def kiem_gia_mua(d):
    """chuan hoa + kiem tra 1 dong gia mua (dict) -> dict; loi -> LoiTaiKhoan. Bat buoc co nguon (khong nhap gia doan)."""
    try:
        tu, den = dt.date.fromisoformat(str(d.get("tu_ngay", ""))), dt.date.fromisoformat(str(d.get("den_ngay", "")))
    except ValueError:
        raise LoiTaiKhoan("Ngày dạng YYYY-MM-DD") from None
    if den < tu:
        raise LoiTaiKhoan("Ngày kết thúc phải sau ngày bắt đầu")
    if (den - tu).days > 3 * 366:
        raise LoiTaiKhoan("Khoảng hiệu lực tối đa 3 năm – giá cần được kiểm tra lại")
    loai = d.get("loai_ngay") or "tat_ca"
    if loai not in LOAI_NGAY:
        raise LoiTaiKhoan("Loại ngày không hợp lệ")
    nguon = (d.get("nguon") or "").strip()
    if len(nguon) < 4:
        raise LoiTaiKhoan("Cần ghi nguồn giá (trang web, bảng giá tại cổng …)")
    kt = (d.get("ngay_kiem_tra") or dt.date.today().isoformat()).strip()
    try:
        dt.date.fromisoformat(kt)
    except ValueError:
        raise LoiTaiKhoan("Ngày kiểm tra dạng YYYY-MM-DD") from None
    return dict(vung=str(d["vung"]), ten=str(d["ten"]), tu_ngay=tu.isoformat(), den_ngay=den.isoformat(), loai_ngay=loai,
                gia=_so_tien(d.get("gia"), "giá người lớn", True), gia_tre=_so_tien(d.get("gia_tre"), "giá trẻ em"),
                gia_qt=_so_tien(d.get("gia_qt"), "giá khách quốc tế"), nguon=nguon[:500],
                ghi_chu=(d.get("ghi_chu") or "").strip()[:300] or None, ngay_kiem_tra=kt)


def qt_them_gia_mua(id_qt, d):
    x = kiem_gia_mua(d)
    with ket_noi() as c:
        i = c.execute("INSERT INTO gia_mua (t, id_qt, vung, ten, tu_ngay, den_ngay, loai_ngay, gia, gia_tre, gia_qt, nguon, "
                      "ghi_chu, ngay_kiem_tra) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (bay_gio(), id_qt, x["vung"], x["ten"], x["tu_ngay"], x["den_ngay"], x["loai_ngay"], x["gia"],
                       x["gia_tre"], x["gia_qt"], x["nguon"], x["ghi_chu"], x["ngay_kiem_tra"])).lastrowid
        ghi_nhat_ky(c, id_qt, "them_gia_mua", f"{x['ten']} ({x['vung']})", gia=x["gia"], tu=x["tu_ngay"], den=x["den_ngay"],
                    loai=x["loai_ngay"])
        return i


def qt_huy_gia_mua(id_qt, id_gia):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM gia_mua WHERE id = ? AND con_hieu_luc = 1", (id_gia,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có dòng giá này (hoặc đã hủy)", 404)
        c.execute("UPDATE gia_mua SET con_hieu_luc = 0 WHERE id = ?", (id_gia,))
        ghi_nhat_ky(c, id_qt, "huy_gia_mua", f"{r['ten']} ({r['vung']})", tu=r["tu_ngay"], den=r["den_ngay"])
        return dict(r)


def ds_gia_mua(vung=None, ten=None):
    dk, ts = ["g.con_hieu_luc = 1"], []
    if vung:
        dk.append("g.vung = ?")
        ts.append(vung)
    if ten:
        dk.append("g.ten = ?")
        ts.append(ten)
    with ket_noi() as c:
        return [dict(r) for r in c.execute(f"SELECT g.*, n.email AS email_qt FROM gia_mua g LEFT JOIN nguoi_dung n "
                                           f"ON n.id = g.id_qt WHERE {' AND '.join(dk)} ORDER BY g.tu_ngay, g.id", ts)]


# ---------------------------------------------------------------- TAI DU LIEU CUA TOI (quyen truy cap du lieu ca nhan)
BO_KHI_XUAT = {"mat_khau", "bam_token", "trang_thai"}      # bam mat khau, phien, pickle trang thai noi bo -> khong xuat


def xuat_du_lieu(id_nd):
    """moi dong du lieu gan voi tai khoan: bang co cot id_nd, va bang co cot id_lich thuoc lich cua nguoi nay. Tu do tim
    bang (PRAGMA) -> bang moi them sau nay cung duoc xuat. Khong xuat bam mat khau / phien / bang nhat ky quan tri."""
    ra = {}
    with ket_noi() as c:
        nd = c.execute("SELECT id, email, ten, vai_tro, t_tao, t_dang_nhap FROM nguoi_dung WHERE id = ?", (id_nd,)).fetchone()
        if nd is None:
            raise LoiTaiKhoan("Không có tài khoản", 404)
        ra["tai_khoan"] = dict(nd)
        lich = [r[0] for r in c.execute("SELECT id FROM lich_luu WHERE id_nd = ?", (id_nd,))]
        for (bang,) in c.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'").fetchall():
            if bang in ("nguoi_dung", "phien_dn", "nhat_ky_qt", "dat_lai_mk"):
                continue
            cot = [r[1] for r in c.execute(f"PRAGMA table_info({bang})")]
            giu = [x for x in cot if x not in BO_KHI_XUAT]
            if "id_nd" in cot:
                rows = c.execute(f"SELECT {', '.join(giu)} FROM {bang} WHERE id_nd = ?", (id_nd,)).fetchall()
            elif "id_lich" in cot and lich:
                rows = c.execute(f"SELECT {', '.join(giu)} FROM {bang} WHERE id_lich IN ({','.join('?' * len(lich))})",
                                 lich).fetchall()
            else:
                continue
            ra[bang] = [dict(r) for r in rows]
    ra["xuat_luc"] = bay_gio()
    ra["ghi_chu"] = ("Dữ liệu ẩn danh (nếu bạn đồng ý ghi) lưu riêng theo mã ngẫu nhiên, không gắn với tài khoản nên "
                     "không có trong tệp này.")
    return ra


# ---------------------------------------------------------------- THONG BAO cho nguoi dung (bao, dong cua, su kien...)
MUC_THONG_BAO = ("thong_tin", "canh_bao")


def qt_them_thong_bao(id_qt, noi_dung, muc="thong_tin", vung=None, tu_ngay=None, den_ngay=None):
    nd = (noi_dung or "").strip()
    if not 5 <= len(nd) <= 500:
        raise LoiTaiKhoan("Nội dung thông báo 5–500 ký tự")
    if muc not in MUC_THONG_BAO:
        raise LoiTaiKhoan("Mức thông báo không hợp lệ")
    try:
        tu = dt.date.fromisoformat(tu_ngay) if tu_ngay else dt.date.today()
        den = dt.date.fromisoformat(den_ngay) if den_ngay else tu + dt.timedelta(days=7)
    except ValueError:
        raise LoiTaiKhoan("Ngày dạng YYYY-MM-DD") from None
    if den < tu or (den - tu).days > 366:
        raise LoiTaiKhoan("Khoảng hiển thị phải từ 0 đến 366 ngày")
    with ket_noi() as c:
        i = c.execute("INSERT INTO thong_bao (t, id_qt, muc, vung, noi_dung, tu_ngay, den_ngay) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (bay_gio(), id_qt, muc, vung or None, nd, tu.isoformat(), den.isoformat())).lastrowid
        ghi_nhat_ky(c, id_qt, "them_thong_bao", f"#{i}", muc=muc, vung=vung, den=den.isoformat())
        return i


def qt_an_thong_bao(id_qt, id_tb):
    with ket_noi() as c:
        if c.execute("UPDATE thong_bao SET con_hieu_luc = 0 WHERE id = ? AND con_hieu_luc = 1", (id_tb,)).rowcount == 0:
            raise LoiTaiKhoan("Không có thông báo này (hoặc đã gỡ)", 404)
        ghi_nhat_ky(c, id_qt, "go_thong_bao", f"#{id_tb}")


def ds_thong_bao(chi_dang_hien=True):
    """chi_dang_hien: con hieu luc va hom nay trong [tu_ngay, den_ngay] (trang nguoi dung); False: moi thong bao (quan tri)."""
    hn = dt.date.today().isoformat()
    with ket_noi() as c:
        if chi_dang_hien:
            rows = c.execute("SELECT id, muc, vung, noi_dung, tu_ngay, den_ngay FROM thong_bao WHERE con_hieu_luc = 1 "
                             "AND tu_ngay <= ? AND den_ngay >= ? ORDER BY muc = 'canh_bao' DESC, id DESC", (hn, hn))
        else:
            rows = c.execute("SELECT b.*, n.email AS email_qt FROM thong_bao b LEFT JOIN nguoi_dung n ON n.id = b.id_qt "
                             "ORDER BY b.id DESC LIMIT 200")
        return [dict(r) for r in rows]


# ---------------------------------------------------------------- SUA CHI PHI THEO VUNG (khach san / an uong / taxi)
TRUONG_CHI_PHI = ("ks_tiet_kiem", "ks_3sao", "ks_4_5sao", "an_tiet_kiem", "an_trung_binh", "an_cao", "taxi_mo_cua",
                  "taxi_moi_km")


def qt_sua_chi_phi(id_qt, vung, truong, gia_tri, gia_tri_cu, ly_do):
    if truong not in TRUONG_CHI_PHI:
        raise LoiTaiKhoan("Trường chi phí không sửa được")
    g = _so_tien(gia_tri, "giá trị", True)
    if g <= 0:
        raise LoiTaiKhoan("Giá trị phải lớn hơn 0")
    if len((ly_do or "").strip()) < 4:
        raise LoiTaiKhoan("Cần ghi lý do / nguồn giá")
    with ket_noi() as c:
        c.execute("UPDATE sua_chi_phi SET con_hieu_luc = 0 WHERE vung = ? AND truong = ? AND con_hieu_luc = 1", (vung, truong))
        i = c.execute("INSERT INTO sua_chi_phi (t, id_qt, vung, truong, gia_tri, gia_tri_cu, ly_do) VALUES (?, ?, ?, ?, ?, ?, ?)",
                      (bay_gio(), id_qt, vung, truong, g, gia_tri_cu, ly_do.strip()[:300])).lastrowid
        ghi_nhat_ky(c, id_qt, "sua_chi_phi", vung, truong=truong, gia_tri=g, ly_do=ly_do)
        return i


def qt_huy_chi_phi(id_qt, id_sua):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM sua_chi_phi WHERE id = ? AND con_hieu_luc = 1", (id_sua,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có chỉnh sửa này (hoặc đã hủy)", 404)
        c.execute("UPDATE sua_chi_phi SET con_hieu_luc = 0 WHERE id = ?", (id_sua,))
        ghi_nhat_ky(c, id_qt, "huy_sua_chi_phi", r["vung"], truong=r["truong"])
        return dict(r)


def ds_sua_chi_phi(vung=None):
    with ket_noi() as c:
        q = ("SELECT s.*, n.email AS email_qt FROM sua_chi_phi s LEFT JOIN nguoi_dung n ON n.id = s.id_qt "
             "WHERE s.con_hieu_luc = 1" + (" AND s.vung = ?" if vung else "") + " ORDER BY s.id")
        return [dict(r) for r in c.execute(q, (vung,) if vung else ())]


# ---------------------------------------------------------------- DIA DIEM MOI DO QUAN TRI THEM
MUC_NOI_TIENG = ("it", "vua", "noi_tieng")
THU_NGHI = ("T2", "T3", "T4", "T5", "T6", "T7", "CN")


def _gio(s, ten):
    m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*", str(s or ""))
    if not m or int(m[1]) > 24 or int(m[2]) > 59 or (int(m[1]) == 24 and int(m[2]) > 0):
        raise LoiTaiKhoan(f"{ten} dạng HH:MM, vd 07:30")
    return f"{int(m[1]):02d}:{m[2]}"


def kiem_dia_diem_moi(d, nhom_hop_le=()):
    """chuan hoa + kiem tra dia diem moi (dict) -> dict; loi -> LoiTaiKhoan. Vung / trung ten kiem o dich_vu (can bo
    lap lich). Bat buoc nguon (khong nhap dia diem / gia doan)."""
    ten = re.sub(r"\s+", " ", str(d.get("ten") or "")).strip()
    if not 3 <= len(ten) <= 120:
        raise LoiTaiKhoan("Tên địa điểm 3–120 ký tự")
    nhom = str(d.get("nhom") or "")
    if nhom_hop_le and nhom not in nhom_hop_le:
        raise LoiTaiKhoan("Loại địa điểm không hợp lệ")
    try:
        lat, lon = float(d.get("lat")), float(d.get("lon"))
    except (TypeError, ValueError):
        raise LoiTaiKhoan("Tọa độ phải là số (vĩ độ, kinh độ)") from None
    if not (6.0 <= lat <= 24.0 and 102.0 <= lon <= 117.5):
        raise LoiTaiKhoan("Tọa độ nằm ngoài Việt Nam – kiểm tra lại thứ tự vĩ độ, kinh độ")
    try:
        phut = float(d.get("phut"))
    except (TypeError, ValueError):
        raise LoiTaiKhoan("Thời lượng tham quan phải là số phút") from None
    if not 10 <= phut <= 600:
        raise LoiTaiKhoan("Thời lượng tham quan từ 10 đến 600 phút")
    mo, dong = _gio(d.get("mo"), "Giờ mở cửa"), _gio(d.get("dong"), "Giờ đóng cửa")
    pm, pd_ = int(mo[:2]) * 60 + int(mo[3:]), int(dong[:2]) * 60 + int(dong[3:])
    if pd_ <= pm:
        raise LoiTaiKhoan("Giờ đóng cửa phải sau giờ mở cửa (điểm mở qua nửa đêm: nhập đóng 24:00)")
    if pd_ - pm < min(phut, 600):
        raise LoiTaiKhoan("Khung giờ mở cửa ngắn hơn thời lượng tham quan")
    nghi = d.get("nghi") or []
    if isinstance(nghi, str):
        nghi = [x.strip() for x in nghi.split(";") if x.strip()]
    if any(x not in THU_NGHI for x in nghi) or len(set(nghi)) >= 7:
        raise LoiTaiKhoan("Ngày nghỉ không hợp lệ (T2…CN, không nghỉ cả tuần)")
    muc = d.get("muc_noi_tieng") or "vua"
    if muc not in MUC_NOI_TIENG:
        raise LoiTaiKhoan("Mức nổi tiếng không hợp lệ")
    nguon = (d.get("nguon") or "").strip()
    if len(nguon) < 4:
        raise LoiTaiKhoan("Cần ghi nguồn (trang chính thức, bản đồ, bảng giá tại cổng …)")
    return dict(vung=str(d.get("vung") or ""), ten=ten, nhom=nhom, lat=round(lat, 6), lon=round(lon, 6), phut=phut,
                mo=mo, dong=dong, nghi=";".join(x for x in THU_NGHI if x in nghi),
                gia_ve=_so_tien(d.get("gia_ve"), "giá vé", True), mo_ta=(d.get("mo_ta") or "").strip()[:500] or None,
                nguon=nguon[:500], muc_noi_tieng=muc)


def qt_them_dia_diem(id_qt, x, vec=None):
    """x da qua kiem_dia_diem_moi + kiem tra vung / trung ten o dich_vu; vec = vector mo ta (list) hoac None."""
    with ket_noi() as c:
        if c.execute("SELECT 1 FROM dia_diem_them WHERE vung = ? AND lower(ten) = lower(?) AND con_hieu_luc = 1",
                     (x["vung"], x["ten"])).fetchone():
            raise LoiTaiKhoan("Vùng này đã có địa điểm cùng tên (đang chờ nạp)", 409)
        i = c.execute("INSERT INTO dia_diem_them (t, id_qt, vung, ten, nhom, lat, lon, phut, mo, dong, nghi, gia_ve, mo_ta, "
                      "nguon, muc_noi_tieng, vec) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                      (bay_gio(), id_qt, x["vung"], x["ten"], x["nhom"], x["lat"], x["lon"], x["phut"], x["mo"], x["dong"],
                       x["nghi"], x["gia_ve"], x["mo_ta"], x["nguon"], x["muc_noi_tieng"],
                       json.dumps(vec) if vec is not None else None)).lastrowid
        ghi_nhat_ky(c, id_qt, "them_dia_diem", f"{x['ten']} ({x['vung']})", nhom=x["nhom"], gia_ve=x["gia_ve"],
                    nguon=x["nguon"])
        return i


def qt_go_dia_diem(id_qt, id_dd, ly_do=""):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM dia_diem_them WHERE id = ? AND con_hieu_luc = 1", (id_dd,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có địa điểm này (hoặc đã gỡ)", 404)
        c.execute("UPDATE dia_diem_them SET con_hieu_luc = 0 WHERE id = ?", (id_dd,))
        ghi_nhat_ky(c, id_qt, "go_dia_diem", f"{r['ten']} ({r['vung']})", ly_do=ly_do)
        return dict(r)


def dat_vec_dia_diem(id_dd, vec):
    with ket_noi() as c:
        c.execute("UPDATE dia_diem_them SET vec = ? WHERE id = ?", (json.dumps(vec), id_dd))


def ds_dia_diem_them(chi_hieu_luc=True, kem_vec=False):
    """dia diem quan tri them; kem_vec: tra ca vector (nap bo lap lich), khong thi chi co_vec."""
    with ket_noi() as c:
        rows = c.execute("SELECT d.*, n.email AS email_qt FROM dia_diem_them d LEFT JOIN nguoi_dung n ON n.id = d.id_qt"
                         + (" WHERE d.con_hieu_luc = 1" if chi_hieu_luc else "") + " ORDER BY d.id").fetchall()
    out = []
    for r in rows:
        x = dict(r)
        v = x.pop("vec")
        x["co_vec"] = v is not None
        if kem_vec:
            x["vec"] = json.loads(v) if v else None
        out.append(x)
    return out


# ---------------------------------------------------------------- CHUYEN LIEN VUNG CO NGUON (may bay / tau / xe khach)
PHUONG_TIEN_LV = ("may_bay", "tau_hoa", "xe_khach", "tau_thuy")


def kiem_chuyen_lien_vung(d):
    if d.get("tu_vung") == d.get("den_vung") or not d.get("tu_vung") or not d.get("den_vung"):
        raise LoiTaiKhoan("Chọn hai vùng khác nhau")
    if d.get("phuong_tien") not in PHUONG_TIEN_LV:
        raise LoiTaiKhoan("Phương tiện không hợp lệ")
    try:
        tl = float(d.get("thoi_luong"))
    except (TypeError, ValueError):
        raise LoiTaiKhoan("Thời gian di chuyển phải là số phút") from None
    if not 10 <= tl <= 48 * 60:
        raise LoiTaiKhoan("Thời gian di chuyển từ 10 phút đến 48 giờ")
    gio = (d.get("gio_di") or "").strip()
    gio = _gio(gio, "Giờ khởi hành") if gio else None
    ngay = d.get("ngay_chay") or []
    if isinstance(ngay, str):
        ngay = [x.strip() for x in ngay.split(";") if x.strip()]
    if any(x not in THU_NGHI for x in ngay):
        raise LoiTaiKhoan("Ngày chạy không hợp lệ (T2…CN; để trống = hằng ngày)")
    nguon = (d.get("nguon") or "").strip()
    if len(nguon) < 4:
        raise LoiTaiKhoan("Cần ghi nguồn (trang hãng / nhà xe, ngày xem)")
    kt = (d.get("ngay_kiem_tra") or dt.date.today().isoformat()).strip()
    try:
        dt.date.fromisoformat(kt)
    except ValueError:
        raise LoiTaiKhoan("Ngày kiểm tra dạng YYYY-MM-DD") from None
    g = _so_tien(d.get("gia"), "giá vé", True)
    if g <= 0:
        raise LoiTaiKhoan("Giá vé phải lớn hơn 0")
    return dict(tu_vung=d["tu_vung"], den_vung=d["den_vung"], phuong_tien=d["phuong_tien"],
                hang=(d.get("hang") or "").strip()[:80] or None, gio_di=gio, thoi_luong=tl, gia=g,
                ngay_chay=";".join(x for x in THU_NGHI if x in ngay) or None, nguon=nguon[:500], ngay_kiem_tra=kt)


def qt_them_chuyen_lien_vung(id_qt, x, hai_chieu=False):
    """hai_chieu: them ca chieu nguoc (cung gia / thoi luong, KHONG chep gio khoi hanh)."""
    ids = []
    with ket_noi() as c:
        for tu, den in [(x["tu_vung"], x["den_vung"])] + ([(x["den_vung"], x["tu_vung"])] if hai_chieu else []):
            ids.append(c.execute("INSERT INTO chuyen_lien_vung (t, id_qt, tu_vung, den_vung, phuong_tien, hang, gio_di, "
                                 "thoi_luong, gia, ngay_chay, nguon, ngay_kiem_tra) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                 (bay_gio(), id_qt, tu, den, x["phuong_tien"], x["hang"],
                                  x["gio_di"] if tu == x["tu_vung"] else None, x["thoi_luong"], x["gia"], x["ngay_chay"],
                                  x["nguon"], x["ngay_kiem_tra"])).lastrowid)
        ghi_nhat_ky(c, id_qt, "them_chuyen_lien_vung", f"{x['tu_vung']} → {x['den_vung']}", phuong_tien=x["phuong_tien"],
                    gia=x["gia"], hai_chieu=hai_chieu)
    return ids


def qt_go_chuyen_lien_vung(id_qt, id_c):
    with ket_noi() as c:
        r = c.execute("SELECT * FROM chuyen_lien_vung WHERE id = ? AND con_hieu_luc = 1", (id_c,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có chuyến này (hoặc đã gỡ)", 404)
        c.execute("UPDATE chuyen_lien_vung SET con_hieu_luc = 0 WHERE id = ?", (id_c,))
        ghi_nhat_ky(c, id_qt, "go_chuyen_lien_vung", f"{r['tu_vung']} → {r['den_vung']}")


def ds_chuyen_lien_vung():
    with ket_noi() as c:
        return [dict(r) for r in c.execute("SELECT l.*, n.email AS email_qt FROM chuyen_lien_vung l LEFT JOIN nguoi_dung n "
                                           "ON n.id = l.id_qt WHERE l.con_hieu_luc = 1 ORDER BY l.tu_vung, l.den_vung, l.gia")]


# ---------------------------------------------------------------- NGHI VAN DU LIEU (kiem_du_lieu.py)
def qt_bo_qua_nghi_van(id_qt, vung, ten, luat, ghi_chu=""):
    with ket_noi() as c:
        c.execute("INSERT OR REPLACE INTO nghi_van_bo_qua VALUES (?, ?, ?, ?, ?, ?)",
                  (vung, ten, luat, bay_gio(), id_qt, (ghi_chu or "").strip()[:300] or None))
        ghi_nhat_ky(c, id_qt, "bo_qua_nghi_van", f"{ten} ({vung})", luat=luat)


def ds_bo_qua_nghi_van():
    with ket_noi() as c:
        return {(r["vung"], r["ten"], r["luat"]) for r in c.execute("SELECT vung, ten, luat FROM nghi_van_bo_qua")}


# ---------------------------------------------------------------- SAO LUU / KHOI PHUC tai_khoan.db
# sqlite3 backup API (an toan khi may chu dang ghi). Thu muc sao_luu/ canh tep CSDL; giu SO_BAN_GIU ban moi nhat.
# Khoi phuc: kiem tra toan ven + co quan tri vien TRUOC, tu sao luu ban hien tai ("truoc_khoi_phuc"), roi chep de.
SO_BAN_GIU = 30
TEN_BAN = re.compile(r"^tai_khoan_\d{8}_\d{6}(_[a-z_]{1,30})?\.db$")


def thu_muc_sao_luu():
    d = os.path.join(os.path.dirname(DB), "sao_luu")
    os.makedirs(d, exist_ok=True)
    return d


def sao_luu(id_qt=None, nhan=""):
    nhan = re.sub(r"[^a-z_]", "", (nhan or "").lower())[:30]
    ten = f"tai_khoan_{dt.datetime.now():%Y%m%d_%H%M%S}" + (f"_{nhan}" if nhan else "") + ".db"
    f = os.path.join(thu_muc_sao_luu(), ten)
    with ket_noi() as c:
        if id_qt is not None:
            ghi_nhat_ky(c, id_qt, "sao_luu", ten)
        c.commit()
        dich = sqlite3.connect(f)
        try:
            c.backup(dich)
        finally:
            dich.close()
    for x in ds_sao_luu()[SO_BAN_GIU:]:
        try:
            os.remove(os.path.join(thu_muc_sao_luu(), x["ten"]))
        except OSError:
            pass
    return ten


def ds_sao_luu():
    d = thu_muc_sao_luu()
    ra = []
    for ten in os.listdir(d):
        if TEN_BAN.match(ten):
            st = os.stat(os.path.join(d, ten))
            ra.append(dict(ten=ten, kich_thuoc=st.st_size,
                           t=dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")))
    return sorted(ra, key=lambda x: x["ten"], reverse=True)


def tep_sao_luu(ten):
    if not TEN_BAN.match(ten or ""):
        raise LoiTaiKhoan("Tên bản sao lưu không hợp lệ")
    f = os.path.join(thu_muc_sao_luu(), ten)
    if not os.path.isfile(f):
        raise LoiTaiKhoan("Không có bản sao lưu này", 404)
    return f


def kiem_ban(f):
    """-> so lieu ban sao luu; loi -> LoiTaiKhoan (hong / thieu bang / khong co quan tri vien)."""
    try:
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
        try:
            if c.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise LoiTaiKhoan("Bản sao lưu bị hỏng (integrity_check)")
            bang = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
            if not {"nguoi_dung", "lich_luu"} <= bang:
                raise LoiTaiKhoan("Tệp không phải CSDL tài khoản")
            so_qt = c.execute("SELECT COUNT(*) FROM nguoi_dung WHERE vai_tro = 'admin' AND khoa = 0").fetchone()[0]
            if so_qt == 0:
                raise LoiTaiKhoan("Bản sao lưu không có quản trị viên nào – khôi phục sẽ khóa trang quản trị")
            return dict(nguoi_dung=c.execute("SELECT COUNT(*) FROM nguoi_dung").fetchone()[0],
                        lich=c.execute("SELECT COUNT(*) FROM lich_luu").fetchone()[0], quan_tri=so_qt)
        finally:
            c.close()
    except sqlite3.DatabaseError as e:
        raise LoiTaiKhoan(f"Không đọc được bản sao lưu: {e}") from None


def khoi_phuc(id_qt, ten):
    f = tep_sao_luu(ten)
    so = kiem_ban(f)
    truoc = sao_luu(id_qt, "truoc_khoi_phuc")
    nguon = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    try:
        with ket_noi() as c:
            nguon.backup(c)
    finally:
        nguon.close()
    with ket_noi() as c:                                  # (nhat ky cua ban cu bi ghi de -> ghi lai sau khoi phuc)
        ghi_nhat_ky(c, id_qt, "khoi_phuc", ten, truoc=truoc, **so)
    return dict(truoc=truoc, **so)


def dem_bao_loi_cho_theo_vung():
    with ket_noi() as c:
        return dict(c.execute("SELECT vung, COUNT(*) FROM bao_loi WHERE trang_thai = 'cho' GROUP BY vung").fetchall())


def qt_nhat_ky(trang=1, moi_trang=50):
    with ket_noi() as c:
        tong = c.execute("SELECT COUNT(*) FROM nhat_ky_qt").fetchone()[0]
        rows = c.execute("SELECT k.*, n.email FROM nhat_ky_qt k LEFT JOIN nguoi_dung n ON n.id = k.id_qt "
                         "ORDER BY k.id DESC LIMIT ? OFFSET ?", (moi_trang, (max(1, trang) - 1) * moi_trang)).fetchall()
    return dict(tong=tong, trang=trang, moi_trang=moi_trang, ds=[dict(r) for r in rows])


def qt_thong_ke_tai_khoan():
    tuan = (dt.datetime.now() - dt.timedelta(days=7)).isoformat(timespec="seconds")
    with ket_noi() as c:
        m = lambda q, *a: c.execute(q, a).fetchone()[0]          # noqa: E731
        vung = c.execute("SELECT tuyen, COUNT(*) AS so FROM lich_luu GROUP BY tuyen ORDER BY so DESC LIMIT 8").fetchall()
        theo_ngay = c.execute("SELECT substr(t_tao, 1, 10) AS ngay, COUNT(*) FROM nguoi_dung WHERE t_tao > ? "
                              "GROUP BY ngay ORDER BY ngay", ((dt.datetime.now() - dt.timedelta(days=30)).isoformat(),)
                              ).fetchall()
        return dict(
            nguoi_dung=m("SELECT COUNT(*) FROM nguoi_dung"), quan_tri=m("SELECT COUNT(*) FROM nguoi_dung WHERE vai_tro = 'admin'"),
            bi_khoa=m("SELECT COUNT(*) FROM nguoi_dung WHERE khoa = 1"),
            moi_7_ngay=m("SELECT COUNT(*) FROM nguoi_dung WHERE t_tao > ?", tuan),
            dang_nhap_7_ngay=m("SELECT COUNT(*) FROM nguoi_dung WHERE t_dang_nhap > ?", tuan),
            lich_luu=m("SELECT COUNT(*) FROM lich_luu"),
            bao_loi_cho=m("SELECT COUNT(*) FROM bao_loi WHERE trang_thai = 'cho'"),
            bao_loi_tong=m("SELECT COUNT(*) FROM bao_loi"),
            sua_dia_diem=m("SELECT COUNT(*) FROM sua_dia_diem WHERE con_hieu_luc = 1"),
            gia_mua=m("SELECT COUNT(*) FROM gia_mua WHERE con_hieu_luc = 1"),
            dia_diem_them=m("SELECT COUNT(*) FROM dia_diem_them WHERE con_hieu_luc = 1"),
            tuyen_luu_nhieu=[dict(tuyen=r[0], so=r[1]) for r in vung],
            dang_ky_theo_ngay=[dict(ngay=r[0], so=r[1]) for r in theo_ngay])


# ============================================================================ QUEN MAT KHAU QUA EMAIL
# Cau hinh SMTP: bien moi truong (SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, SMTP_FROM, APP_URL) hoac tep JSON
# ung_dung/du_lieu_app/cau_hinh_email.json cung cac khoa (chu thuong: smtp_host, ...). Chua cau hinh -> chuc nang tat,
# giao dien huong dan lien he quan tri vien (dat lai mat khau tam nhu truoc).
F_EMAIL = os.environ.get("CAU_HINH_EMAIL") or os.path.join(UNG_DUNG, "du_lieu_app", "cau_hinh_email.json")
HAN_DAT_LAI = dt.timedelta(minutes=30)
_gui_gan_day = {}                                 # khoa (email | dia chi) -> [thoi diem gui]


def cau_hinh_email():
    ch = {}
    if os.path.exists(F_EMAIL):
        try:
            ch = {k.lower(): v for k, v in json.load(open(F_EMAIL, encoding="utf-8")).items()}
        except (OSError, ValueError):
            ch = {}
    for k in ("smtp_host", "smtp_port", "smtp_user", "smtp_pass", "smtp_from", "app_url"):
        if os.environ.get(k.upper()):
            ch[k] = os.environ[k.upper()]
    return ch if ch.get("smtp_host") else None


def gui_email(den, tieu_de, noi_dung):
    """gui thu van ban qua SMTP (STARTTLS cong 587, SSL cong 465). Tach rieng de kiem thu thay the."""
    import smtplib
    from email.message import EmailMessage
    ch = cau_hinh_email()
    if not ch:
        raise LoiTaiKhoan("Ứng dụng chưa cấu hình gửi email – hãy liên hệ quản trị viên để được cấp mật khẩu tạm", 503)
    m = EmailMessage()
    m["From"] = ch.get("smtp_from") or ch.get("smtp_user")
    m["To"] = den
    m["Subject"] = tieu_de
    m.set_content(noi_dung)
    cong = int(ch.get("smtp_port") or 587)
    if cong == 465:
        with smtplib.SMTP_SSL(ch["smtp_host"], cong, timeout=20) as s:
            if ch.get("smtp_user"):
                s.login(ch["smtp_user"], ch.get("smtp_pass", ""))
            s.send_message(m)
    else:
        with smtplib.SMTP(ch["smtp_host"], cong, timeout=20) as s:
            s.starttls()
            if ch.get("smtp_user"):
                s.login(ch["smtp_user"], ch.get("smtp_pass", ""))
            s.send_message(m)


def _bang_dat_lai(c):
    c.execute("CREATE TABLE IF NOT EXISTS dat_lai_mk (bam_token TEXT PRIMARY KEY, id_nd INTEGER NOT NULL "
              "REFERENCES nguoi_dung(id) ON DELETE CASCADE, t_tao TEXT, t_het_han TEXT, da_dung INTEGER NOT NULL DEFAULT 0)")


def quen_mat_khau(email, dia_chi="", url_goc=""):
    """tao link dat lai (30 phut, dung 1 lan) va gui email. KHONG lo email co dang ky hay khong: luon tra ve binh thuong
    (tru khi chua cau hinh email). Gioi han 3 lan / gio cho moi email va moi dia chi."""
    if not cau_hinh_email():
        raise LoiTaiKhoan("Ứng dụng chưa cấu hình gửi email – hãy liên hệ quản trị viên để được cấp mật khẩu tạm", 503)
    email = (email or "").strip().lower()
    bay = time.time()
    with _khoa:
        for k in (f"e|{email}", f"d|{dia_chi}"):
            ds = [t for t in _gui_gan_day.get(k, []) if bay - t < 3600]
            if len(ds) >= 3:
                raise LoiTaiKhoan("Đã gửi quá nhiều yêu cầu – hãy thử lại sau 1 giờ", 429)
            _gui_gan_day[k] = ds
        for k in (f"e|{email}", f"d|{dia_chi}"):
            _gui_gan_day[k].append(bay)
    with ket_noi() as c:
        _bang_dat_lai(c)
        r = c.execute("SELECT id, ten, khoa FROM nguoi_dung WHERE email = ?", (email,)).fetchone()
        if r is None or r["khoa"]:
            return False
        token = secrets.token_urlsafe(32)
        bd = dt.datetime.now()
        c.execute("UPDATE dat_lai_mk SET da_dung = 1 WHERE id_nd = ? AND da_dung = 0", (r["id"],))   # link cu het hieu luc
        c.execute("INSERT INTO dat_lai_mk VALUES (?, ?, ?, ?, 0)", (_bam_token(token), r["id"],
                  bd.isoformat(timespec="seconds"), (bd + HAN_DAT_LAI).isoformat(timespec="seconds")))
        ten = r["ten"]
    goc = ((cau_hinh_email() or {}).get("app_url") or url_goc or "http://localhost:8000").rstrip("/")
    gui_email(email, "Đặt lại mật khẩu – Đi đâu đây",
              f"Chào {ten},\n\nBạn (hoặc ai đó) vừa yêu cầu đặt lại mật khẩu cho tài khoản {email}.\n"
              f"Mở liên kết sau trong 30 phút để đặt mật khẩu mới (chỉ dùng được một lần):\n\n"
              f"{goc}/dat-lai-mat-khau/{token}\n\n"
              f"Nếu bạn không yêu cầu, hãy bỏ qua email này – mật khẩu hiện tại vẫn giữ nguyên.\n")
    return True


def dat_lai_mat_khau(token, mk_moi):
    kiem_mat_khau(mk_moi)
    with ket_noi() as c:
        _bang_dat_lai(c)
        r = c.execute("SELECT * FROM dat_lai_mk WHERE bam_token = ?", (_bam_token(token or ""),)).fetchone()
        if r is None or r["da_dung"] or r["t_het_han"] < bay_gio():
            raise LoiTaiKhoan("Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn – hãy yêu cầu liên kết mới", 400)
        c.execute("UPDATE dat_lai_mk SET da_dung = 1 WHERE bam_token = ?", (r["bam_token"],))
        c.execute("UPDATE nguoi_dung SET mat_khau = ?, phai_doi_mk = 0 WHERE id = ?", (bam_mat_khau(mk_moi), r["id_nd"]))
        c.execute("DELETE FROM phien_dn WHERE id_nd = ?", (r["id_nd"],))              # dang xuat moi thiet bi
        return c.execute("SELECT email FROM nguoi_dung WHERE id = ?", (r["id_nd"],)).fetchone()[0]


def tao_quan_tri(email, ten, mk):
    """dung o dong lenh (tao_quan_tri.py): tao moi hoac nang quyen tai khoan da co."""
    email = chuan_email(email)
    kiem_mat_khau(mk)
    with ket_noi() as c:
        r = c.execute("SELECT id FROM nguoi_dung WHERE email = ?", (email,)).fetchone()
        if r:
            c.execute("UPDATE nguoi_dung SET vai_tro = 'admin', khoa = 0, mat_khau = ? WHERE id = ?", (bam_mat_khau(mk), r[0]))
            return "nâng quyền tài khoản đã có"
        c.execute("INSERT INTO nguoi_dung (email, ten, mat_khau, vai_tro, t_tao) VALUES (?, ?, ?, 'admin', ?)",
                  (email, (ten or email.split("@")[0])[:60], bam_mat_khau(mk), bay_gio()))
        return "tạo mới"

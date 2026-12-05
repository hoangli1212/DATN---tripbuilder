# -*- coding: utf-8 -*-
"""
ANH TRONG NHAT KY CHUYEN DI (25/11/2026; Polarsteps: anh + chuyen cho tung "buoc" cua hanh trinh).

- Nhan anh JPEG / PNG / WebP <= TOI_DA_BYTE; mo bang Pillow voi gioi han so diem anh (chan "decompression bomb"); kiem dinh
  dang THAT (khong tin duoi tep / Content-Type).
- MA HOA LAI thanh JPEG (canh dai <= CANH_TOI_DA px), xoay theo EXIF roi BO TOAN BO METADATA (EXIF, GPS, ten may) -> anh
  luu tren may chu khong lo vi tri chup / thiet bi.
- Luu: thu muc DIR (bien ANH_NHAT_KY_DIR; kiem thu dung thu muc tam), ten tep = ma ngau nhien (uuid4.hex) - khong dung ten
  goc. Bang anh_ghi_chu (id, id_gc -> ghi_chu_lich ON DELETE CASCADE, id_lich, rong, cao, t): xoa ghi chu / lich / tai khoan
  -> dong anh tu xoa; tep mo coi duoc don boi don_anh_mo_coi() (sau khi xoa + moi ngay).
- Chi CHU LICH (va thanh vien cung sua, 03/12/2026) xem / them / xoa anh (kiem quyen qua lich_luu.id_nd). Toi da TOI_DA_MOI_GHI_CHU anh / ghi chu, TOI_DA_MOI_LICH
  anh / chuyen.
"""
import io
import os
import re
import uuid

from tai_khoan import LoiTaiKhoan, bay_gio

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOI_DA_BYTE = 8 * 1024 * 1024
TOI_DA_DIEM_ANH = 40_000_000                 # ~ 8000 x 5000
CANH_TOI_DA = 1600
CHAT_LUONG = 82
TOI_DA_MOI_GHI_CHU = 6
TOI_DA_MOI_LICH = 300
DINH_DANG = {"JPEG", "PNG", "WEBP", "MPO"}   # MPO = JPEG nhieu khung cua mot so dien thoai
MA_ANH = re.compile(r"[0-9a-f]{32}")


def thu_muc():
    d = os.environ.get("ANH_NHAT_KY_DIR") or os.path.join(GOC, "ung_dung", "du_lieu_app", "anh_nhat_ky")
    os.makedirs(d, exist_ok=True)
    return d


def ket_noi():
    import tien_ich_chuyen_di as ti
    c = ti.ket_noi()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS anh_ghi_chu (id TEXT PRIMARY KEY, id_gc INTEGER NOT NULL REFERENCES ghi_chu_lich(id)
        ON DELETE CASCADE, id_lich INTEGER NOT NULL, rong INTEGER, cao INTEGER, t TEXT);
    CREATE INDEX IF NOT EXISTS ix_anh_gc ON anh_ghi_chu(id_gc);
    """)
    return c


def _ghi_chu_cua(c, id_nd, id_lich, id_gc):
    r = c.execute("SELECT g.id FROM ghi_chu_lich g JOIN lich_luu l ON l.id = g.id_lich WHERE g.id = ? AND g.id_lich = ? "
                  "AND (l.id_nd = ? OR EXISTS (SELECT 1 FROM lich_thanh_vien t WHERE t.id_lich = l.id AND t.id_nd = ?))", (id_gc, id_lich, id_nd, id_nd)).fetchone()
    if r is None:
        raise LoiTaiKhoan("Không tìm thấy ghi chú", 404)


def ma_hoa_lai(du_lieu):
    """bytes anh nguoi dung -> (bytes JPEG sach metadata, rong, cao). Loi -> LoiTaiKhoan."""
    from PIL import Image, ImageOps, UnidentifiedImageError
    if not du_lieu:
        raise LoiTaiKhoan("Ảnh trống")
    if len(du_lieu) > TOI_DA_BYTE:
        raise LoiTaiKhoan("Ảnh quá lớn (tối đa 8 MB)", 413)
    Image.MAX_IMAGE_PIXELS = TOI_DA_DIEM_ANH
    try:
        with Image.open(io.BytesIO(du_lieu)) as im:
            if im.format not in DINH_DANG:
                raise LoiTaiKhoan("Chỉ nhận ảnh JPEG, PNG hoặc WebP")
            if im.width * im.height > TOI_DA_DIEM_ANH:
                raise LoiTaiKhoan("Ảnh có độ phân giải quá lớn")
            im.load()
            im = ImageOps.exif_transpose(im)                      # xoay dung chieu truoc khi bo EXIF
            if im.mode not in ("RGB", "L"):
                nen = Image.new("RGB", im.size, (255, 255, 255))
                nen.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[-1])
                im = nen
            im = im.convert("RGB")
            im.thumbnail((CANH_TOI_DA, CANH_TOI_DA))
            ra = io.BytesIO()
            im.save(ra, "JPEG", quality=CHAT_LUONG, optimize=True)  # khong truyen exif= -> khong con metadata
            return ra.getvalue(), im.width, im.height
    except LoiTaiKhoan:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError):
        raise LoiTaiKhoan("Không đọc được ảnh (tệp hỏng hoặc không phải ảnh)")


def them_anh(id_nd, id_lich, id_gc, du_lieu):
    with ket_noi() as c:
        _ghi_chu_cua(c, id_nd, id_lich, id_gc)
        if c.execute("SELECT COUNT(*) FROM anh_ghi_chu WHERE id_gc = ?", (id_gc,)).fetchone()[0] >= TOI_DA_MOI_GHI_CHU:
            raise LoiTaiKhoan(f"Tối đa {TOI_DA_MOI_GHI_CHU} ảnh mỗi ghi chú")
        if c.execute("SELECT COUNT(*) FROM anh_ghi_chu WHERE id_lich = ?", (id_lich,)).fetchone()[0] >= TOI_DA_MOI_LICH:
            raise LoiTaiKhoan(f"Tối đa {TOI_DA_MOI_LICH} ảnh mỗi chuyến đi")
    jpg, rong, cao = ma_hoa_lai(du_lieu)
    ma = uuid.uuid4().hex
    with open(os.path.join(thu_muc(), ma + ".jpg"), "wb") as f:
        f.write(jpg)
    with ket_noi() as c:
        c.execute("INSERT INTO anh_ghi_chu VALUES (?, ?, ?, ?, ?, ?)", (ma, id_gc, id_lich, rong, cao, bay_gio()))
    return dict(id=ma, rong=rong, cao=cao)


def duong_dan(id_nd, ma):
    """tep anh neu nguoi dung la chu lich chua anh; khong -> LoiTaiKhoan 404 (khong lo anh co ton tai hay khong)."""
    if not MA_ANH.fullmatch(str(ma or "")):
        raise LoiTaiKhoan("Không tìm thấy ảnh", 404)
    with ket_noi() as c:
        r = c.execute("SELECT a.id FROM anh_ghi_chu a JOIN lich_luu l ON l.id = a.id_lich WHERE a.id = ? AND "
                      "(l.id_nd = ? OR EXISTS (SELECT 1 FROM lich_thanh_vien t WHERE t.id_lich = l.id AND t.id_nd = ?))", (ma, id_nd, id_nd)).fetchone()
    p = os.path.join(thu_muc(), ma + ".jpg")
    if r is None or not os.path.exists(p):
        raise LoiTaiKhoan("Không tìm thấy ảnh", 404)
    return p


def xoa_anh(id_nd, ma):
    duong_dan(id_nd, ma)
    with ket_noi() as c:
        c.execute("DELETE FROM anh_ghi_chu WHERE id = ?", (ma,))
    don_anh_mo_coi()


def anh_theo_ghi_chu(id_lich):
    with ket_noi() as c:
        ra = {}
        for r in c.execute("SELECT id, id_gc, rong, cao FROM anh_ghi_chu WHERE id_lich = ? ORDER BY t, rowid", (id_lich,)):
            ra.setdefault(r["id_gc"], []).append(dict(id=r["id"], rong=r["rong"], cao=r["cao"]))
    return ra


def don_anh_mo_coi():
    """xoa tep anh khong con dong trong CSDL (ghi chu / lich / tai khoan da xoa). -> so tep da xoa."""
    d = thu_muc()
    with ket_noi() as c:
        con = {r[0] for r in c.execute("SELECT id FROM anh_ghi_chu")}
    n = 0
    for ten in os.listdir(d):
        ma = ten[:-4] if ten.endswith(".jpg") else None
        if ma and MA_ANH.fullmatch(ma) and ma not in con:
            try:
                os.remove(os.path.join(d, ten))
                n += 1
            except OSError:
                pass
    return n

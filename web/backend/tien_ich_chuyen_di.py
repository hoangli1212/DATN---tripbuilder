# -*- coding: utf-8 -*-
"""
TIEN ICH CHUYEN DI (11/2026) - cac chuc nang tham khao tu ung dung du lich pho bien, luu trong tai_khoan.db:
  danh_gia    (id, id_nd, vung, ten, sao 1-5, noi_dung, t, an)        TripAdvisor: danh gia + nhan xet dia diem
  yeu_thich   (id_nd, vung, ten, t)                                    Google Maps "Da luu": danh sach dia diem yeu thich
  lich_luu.ma_chia_se / thanh_vien                                     Wanderlog: link chia se chi xem; thanh vien nhom
  chi_tieu    (id, id_lich, t, ngay, hang_muc, mo_ta, so_tien, nguoi_tra, chia_cho JSON)   Splitwise: so chi tieu, chia tien
  hanh_ly     (id, id_lich, nhom, ten, xong, tu_dong, thu_tu)          PackPoint: danh sach hanh ly goi y theo chuyen
  dat_cho     (id, id_lich, loai, ten, ma_dat_cho, bat_dau, ket_thuc, dia_chi, ghi_chu, so_tien)   TripIt: dat cho, ghi chu
  ghi_chu_lich (id, id_lich, ngay, ten_dd, noi_dung, cam_xuc, t, t_sua)  Polarsteps / Day One: nhat ky chuyen di (22/11/2026)
Moi ham kiem tra QUYEN SO HUU lich (id_lich thuoc id_nd) truoc khi doc / ghi.
"""
import json
import secrets

from tai_khoan import LoiTaiKhoan, bay_gio, ghi_nhat_ky, ket_noi as _ket_noi_goc

HANG_MUC = {"luu_tru": "Lưu trú", "an_uong": "Ăn uống", "ve": "Vé tham quan", "di_chuyen": "Di chuyển",
            "mua_sam": "Mua sắm", "khac": "Khác"}
LOAI_DAT = {"bay": "✈️ Chuyến bay", "tau": "🚆 Tàu hỏa", "xe": "🚌 Xe khách", "khach_san": "🏨 Khách sạn",
            "tour": "🎟️ Tour / vé", "thue_xe": "🛵 Thuê xe", "ghi_chu": "📝 Ghi chú"}
# so khan cap toan quoc (Bo Cong an / Bo Y te) - dung chung cho moi vung, khong bia so dia phuong
KHAN_CAP = [dict(so="113", ten="Công an"), dict(so="114", ten="Cứu hỏa, cứu nạn"), dict(so="115", ten="Cấp cứu y tế"),
            dict(so="112", ten="Tìm kiếm cứu nạn")]


def ket_noi():
    c = _ket_noi_goc()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS danh_gia (id INTEGER PRIMARY KEY AUTOINCREMENT, id_nd INTEGER REFERENCES nguoi_dung(id)
        ON DELETE CASCADE, vung TEXT, ten TEXT, sao INTEGER, noi_dung TEXT, t TEXT, an INTEGER NOT NULL DEFAULT 0,
        UNIQUE (id_nd, vung, ten));
    CREATE INDEX IF NOT EXISTS ix_dg_dd ON danh_gia(vung, ten);
    CREATE TABLE IF NOT EXISTS yeu_thich (id_nd INTEGER REFERENCES nguoi_dung(id) ON DELETE CASCADE, vung TEXT, ten TEXT,
        t TEXT, PRIMARY KEY (id_nd, vung, ten));
    CREATE TABLE IF NOT EXISTS chi_tieu (id INTEGER PRIMARY KEY AUTOINCREMENT, id_lich INTEGER REFERENCES lich_luu(id)
        ON DELETE CASCADE, t TEXT, ngay TEXT, hang_muc TEXT, mo_ta TEXT, so_tien REAL, nguoi_tra TEXT, chia_cho TEXT);
    CREATE TABLE IF NOT EXISTS hanh_ly (id INTEGER PRIMARY KEY AUTOINCREMENT, id_lich INTEGER REFERENCES lich_luu(id)
        ON DELETE CASCADE, nhom TEXT, ten TEXT, xong INTEGER NOT NULL DEFAULT 0, tu_dong INTEGER NOT NULL DEFAULT 0,
        thu_tu INTEGER);
    CREATE TABLE IF NOT EXISTS dat_cho (id INTEGER PRIMARY KEY AUTOINCREMENT, id_lich INTEGER REFERENCES lich_luu(id)
        ON DELETE CASCADE, loai TEXT, ten TEXT, ma_dat_cho TEXT, bat_dau TEXT, ket_thuc TEXT, dia_chi TEXT, ghi_chu TEXT,
        so_tien REAL);
    CREATE TABLE IF NOT EXISTS binh_chon (id_lich INTEGER REFERENCES lich_luu(id) ON DELETE CASCADE, ma_khach TEXT,
        ten_khach TEXT, ten_dd TEXT, phieu INTEGER, t TEXT, PRIMARY KEY (id_lich, ma_khach, ten_dd));
    CREATE TABLE IF NOT EXISTS ghi_chu_lich (id INTEGER PRIMARY KEY AUTOINCREMENT, id_lich INTEGER REFERENCES lich_luu(id)
        ON DELETE CASCADE, ngay INTEGER NOT NULL DEFAULT 0, ten_dd TEXT, noi_dung TEXT NOT NULL, cam_xuc TEXT, t TEXT,
        t_sua TEXT);
    CREATE INDEX IF NOT EXISTS ix_gc_lich ON ghi_chu_lich(id_lich, ngay);
    CREATE TABLE IF NOT EXISTS ngay_de_xuat (id_lich INTEGER REFERENCES lich_luu(id) ON DELETE CASCADE, ngay TEXT,
        PRIMARY KEY (id_lich, ngay));
    CREATE TABLE IF NOT EXISTS phieu_ngay (id_lich INTEGER REFERENCES lich_luu(id) ON DELETE CASCADE, ngay TEXT, ma_khach TEXT,
        ten_khach TEXT, co INTEGER, t TEXT, PRIMARY KEY (id_lich, ngay, ma_khach));
    """)
    cot = {r[1] for r in c.execute("PRAGMA table_info(lich_luu)")}
    if "ma_chia_se" not in cot:
        c.execute("ALTER TABLE lich_luu ADD COLUMN ma_chia_se TEXT")
        c.execute("CREATE UNIQUE INDEX IF NOT EXISTS ix_chia_se ON lich_luu(ma_chia_se)")
    if "thanh_vien" not in cot:
        c.execute("ALTER TABLE lich_luu ADD COLUMN thanh_vien TEXT")
    return c


def _lich_cua(c, id_nd, id_lich, chi_chu=False):
    """CUNG SUA (03/12/2026): thanh vien duoc moi sua dung chung chi tieu / hanh ly / dat cho / nhat ky cua chuyen;
    chi_chu=True cho thao tac rieng cua chu (bat / doi link chia se, ten thanh vien nhom)."""
    if chi_chu:
        r = c.execute("SELECT * FROM lich_luu WHERE id = ? AND id_nd = ?", (id_lich, id_nd)).fetchone()
    else:
        r = c.execute("SELECT * FROM lich_luu l WHERE l.id = ? AND (l.id_nd = ? OR EXISTS (SELECT 1 FROM lich_thanh_vien t "
                      "WHERE t.id_lich = l.id AND t.id_nd = ?))", (id_lich, id_nd, id_nd)).fetchone()
    if r is None:
        # nguoi la -> 404 (khong lo lich co ton tai); nguoi cung sua (khong phai chu) -> 403
        tv = chi_chu and c.execute("SELECT 1 FROM lich_thanh_vien WHERE id_lich = ? AND id_nd = ?", (id_lich, id_nd)).fetchone()
        raise LoiTaiKhoan("Chỉ chủ lịch làm được việc này", 403) if tv else LoiTaiKhoan("Không tìm thấy chuyến đi", 404)
    return r


# ============================================================================ danh gia + yeu thich
def tom_tat_danh_gia(vung, ten, id_nd=None, n=20):
    with ket_noi() as c:
        tk = c.execute("SELECT COUNT(*), AVG(sao) FROM danh_gia WHERE vung = ? AND ten = ? AND an = 0", (vung, ten)).fetchone()
        phan_bo = {r[0]: r[1] for r in c.execute("SELECT sao, COUNT(*) FROM danh_gia WHERE vung = ? AND ten = ? AND an = 0 "
                                                 "GROUP BY sao", (vung, ten))}
        ds = c.execute("SELECT d.id, d.sao, d.noi_dung, d.t, n.ten AS ten_nd, d.id_nd FROM danh_gia d JOIN nguoi_dung n "
                       "ON n.id = d.id_nd WHERE d.vung = ? AND d.ten = ? AND d.an = 0 ORDER BY d.t DESC LIMIT ?",
                       (vung, ten, n)).fetchall()
        cua_toi = yt = None
        if id_nd:
            r = c.execute("SELECT sao, noi_dung, an FROM danh_gia WHERE id_nd = ? AND vung = ? AND ten = ?",
                          (id_nd, vung, ten)).fetchone()
            cua_toi = dict(r) if r else None
            yt = bool(c.execute("SELECT 1 FROM yeu_thich WHERE id_nd = ? AND vung = ? AND ten = ?", (id_nd, vung, ten)).fetchone())
    return dict(so=tk[0], tb=round(tk[1], 2) if tk[1] is not None else None,
                phan_bo={s: phan_bo.get(s, 0) for s in range(5, 0, -1)},
                ds=[dict(id=r["id"], sao=r["sao"], noi_dung=r["noi_dung"], t=r["t"], ten_nd=r["ten_nd"],
                         cua_toi=r["id_nd"] == id_nd) for r in ds],
                cua_toi=cua_toi, yeu_thich=yt)


def tom_tat_nhieu(khoa):
    """{(vung, ten): (so, tb)} cho nhieu dia diem (the goi y)."""
    if not khoa:
        return {}
    out = {}
    with ket_noi() as c:
        for v, t in khoa:
            r = c.execute("SELECT COUNT(*), AVG(sao) FROM danh_gia WHERE vung = ? AND ten = ? AND an = 0", (v, t)).fetchone()
            if r[0]:
                out[(v, t)] = (r[0], round(r[1], 1))
    return out


def viet_danh_gia(id_nd, vung, ten, sao, noi_dung):
    if not 1 <= int(sao) <= 5:
        raise LoiTaiKhoan("Chấm từ 1 đến 5 sao")
    noi_dung = (noi_dung or "").strip()[:2000]
    with ket_noi() as c:
        c.execute("INSERT INTO danh_gia (id_nd, vung, ten, sao, noi_dung, t) VALUES (?, ?, ?, ?, ?, ?) "
                  "ON CONFLICT (id_nd, vung, ten) DO UPDATE SET sao = excluded.sao, noi_dung = excluded.noi_dung, "
                  "t = excluded.t", (id_nd, vung, ten, int(sao), noi_dung or None, bay_gio()))


def xoa_danh_gia_cua(id_nd, vung, ten):
    with ket_noi() as c:
        c.execute("DELETE FROM danh_gia WHERE id_nd = ? AND vung = ? AND ten = ?", (id_nd, vung, ten))


def dat_yeu_thich(id_nd, vung, ten, co):
    with ket_noi() as c:
        if co:
            if c.execute("SELECT COUNT(*) FROM yeu_thich WHERE id_nd = ?", (id_nd,)).fetchone()[0] >= 500:
                raise LoiTaiKhoan("Danh sách yêu thích tối đa 500 địa điểm")
            c.execute("INSERT OR IGNORE INTO yeu_thich VALUES (?, ?, ?, ?)", (id_nd, vung, ten, bay_gio()))
        else:
            c.execute("DELETE FROM yeu_thich WHERE id_nd = ? AND vung = ? AND ten = ?", (id_nd, vung, ten))


def ds_yeu_thich(id_nd):
    with ket_noi() as c:
        return [dict(r) for r in c.execute("SELECT vung, ten, t FROM yeu_thich WHERE id_nd = ? ORDER BY t DESC", (id_nd,))]


def qt_ds_danh_gia(an="", q="", trang=1, moi_trang=30):
    dk, ts = ["1 = 1"], []
    if an in ("0", "1"):
        dk.append("d.an = ?")
        ts.append(int(an))
    if q:
        dk.append("(d.ten LIKE ? OR d.noi_dung LIKE ?)")
        ts += [f"%{q}%", f"%{q}%"]
    w = " AND ".join(dk)
    with ket_noi() as c:
        tong = c.execute(f"SELECT COUNT(*) FROM danh_gia d WHERE {w}", ts).fetchone()[0]
        rows = c.execute(f"SELECT d.*, n.email, n.ten AS ten_nd FROM danh_gia d LEFT JOIN nguoi_dung n ON n.id = d.id_nd "
                         f"WHERE {w} ORDER BY d.t DESC LIMIT ? OFFSET ?", ts + [moi_trang, (max(1, trang) - 1) * moi_trang]
                         ).fetchall()
    return dict(tong=tong, trang=trang, moi_trang=moi_trang, ds=[dict(r) for r in rows])


def qt_an_danh_gia(id_qt, id_dg, an):
    with ket_noi() as c:
        r = c.execute("SELECT ten, vung FROM danh_gia WHERE id = ?", (id_dg,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có đánh giá này", 404)
        c.execute("UPDATE danh_gia SET an = ? WHERE id = ?", (int(bool(an)), id_dg))
        ghi_nhat_ky(c, id_qt, "an_danh_gia" if an else "hien_danh_gia", f"#{id_dg} {r['ten']} ({r['vung']})")


def qt_xoa_danh_gia(id_qt, id_dg):
    with ket_noi() as c:
        r = c.execute("SELECT ten, vung FROM danh_gia WHERE id = ?", (id_dg,)).fetchone()
        if r is None:
            raise LoiTaiKhoan("Không có đánh giá này", 404)
        c.execute("DELETE FROM danh_gia WHERE id = ?", (id_dg,))
        ghi_nhat_ky(c, id_qt, "xoa_danh_gia", f"#{id_dg} {r['ten']} ({r['vung']})")


def thong_ke_tien_ich():
    with ket_noi() as c:
        m = lambda q: c.execute(q).fetchone()[0]          # noqa: E731
        return dict(danh_gia=m("SELECT COUNT(*) FROM danh_gia"), danh_gia_an=m("SELECT COUNT(*) FROM danh_gia WHERE an = 1"),
                    yeu_thich=m("SELECT COUNT(*) FROM yeu_thich"),
                    lich_chia_se=m("SELECT COUNT(*) FROM lich_luu WHERE ma_chia_se IS NOT NULL"),
                    chi_tieu=m("SELECT COUNT(*) FROM chi_tieu"), dat_cho=m("SELECT COUNT(*) FROM dat_cho"),
                    dia_diem_danh_gia_cao=[dict(r) for r in c.execute(
                        "SELECT vung, ten, COUNT(*) AS so, ROUND(AVG(sao), 2) AS tb FROM danh_gia WHERE an = 0 "
                        "GROUP BY vung, ten ORDER BY so DESC, tb DESC LIMIT 5")])


# ============================================================================ chia se
def bat_chia_se(id_nd, id_lich, bat):
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich, chi_chu=True)
        ma = (r["ma_chia_se"] or secrets.token_urlsafe(12)) if bat else None
        c.execute("UPDATE lich_luu SET ma_chia_se = ? WHERE id = ?", (ma, id_lich))
        return ma


def doi_ma_chia_se(id_nd, id_lich):
    """thu hoi link cu, tao link moi."""
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich, chi_chu=True)
        ma = secrets.token_urlsafe(12)
        c.execute("UPDATE lich_luu SET ma_chia_se = ? WHERE id = ?", (ma, id_lich))
        return ma


def lay_chia_se(ma):
    if not ma or len(ma) > 40:
        raise LoiTaiKhoan("Link chia sẻ không hợp lệ", 404)
    with ket_noi() as c:
        r = c.execute("SELECT l.*, n.ten AS ten_nd FROM lich_luu l JOIN nguoi_dung n ON n.id = l.id_nd "
                      "WHERE l.ma_chia_se = ?", (ma,)).fetchone()
    if r is None:
        raise LoiTaiKhoan("Link chia sẻ đã bị tắt hoặc không tồn tại", 404)
    return r


def sao_chep_chia_se(id_nd, ma):
    r = lay_chia_se(ma)
    with ket_noi() as c:
        if c.execute("SELECT COUNT(*) FROM lich_luu WHERE id_nd = ?", (id_nd,)).fetchone()[0] >= 100:
            raise LoiTaiKhoan("Đã lưu tối đa 100 lịch – hãy xóa bớt lịch cũ")
        return c.execute("INSERT INTO lich_luu (id_nd, ten, t_tao, t_sua, tuyen, so_ngay, so_nguoi, tong, ngan_sach, "
                         "ngay_bd, trang_thai, anh_chup) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (id_nd, (r["ten"] + " (bản sao)")[:80], bay_gio(), bay_gio(), r["tuyen"], r["so_ngay"],
                          r["so_nguoi"], r["tong"], r["ngan_sach"], r["ngay_bd"], r["trang_thai"], r["anh_chup"])).lastrowid


# ============================================================================ binh chon nhom (link chia se)
# Ban dong hanh mo link chia se (khong can tai khoan), nhap ten, bam 👍 / 👎 tung diem; ma_khach = ma ngau nhien luu o
# trinh duyet (1 phieu / nguoi / diem, doi duoc). Chu lich xem tong hop de quyet dinh giu / bo. Gioi han so nguoi / lich.
TOI_DA_NGUOI_BINH_CHON = 50


def _diem_trong_anh(anh):
    return {x.get("ten") for n in anh.get("ngay", []) for x in n.get("muc", []) if x.get("loai_nut") == "dia_danh"}


def binh_chon(ma, ma_khach, ten_khach, ten_dd, phieu):
    import re as _re
    r = lay_chia_se(ma)
    if not _re.fullmatch(r"[A-Za-z0-9_-]{16,40}", ma_khach or ""):
        raise LoiTaiKhoan("Mã trình duyệt không hợp lệ")
    ten_khach = " ".join(str(ten_khach or "").split())[:40]
    if not ten_khach:
        raise LoiTaiKhoan("Nhập tên của bạn để bình chọn")
    if phieu not in (-1, 0, 1):
        raise LoiTaiKhoan("Phiếu không hợp lệ")
    if ten_dd not in _diem_trong_anh(json.loads(r["anh_chup"])):
        raise LoiTaiKhoan("Địa điểm không có trong lịch này")
    with ket_noi() as c:
        co = c.execute("SELECT 1 FROM binh_chon WHERE id_lich = ? AND ma_khach = ? LIMIT 1", (r["id"], ma_khach)).fetchone()
        if not co and c.execute("SELECT COUNT(DISTINCT ma_khach) FROM binh_chon WHERE id_lich = ?",
                                (r["id"],)).fetchone()[0] >= TOI_DA_NGUOI_BINH_CHON:
            raise LoiTaiKhoan("Lịch này đã đủ số người bình chọn")
        if phieu == 0:
            c.execute("DELETE FROM binh_chon WHERE id_lich = ? AND ma_khach = ? AND ten_dd = ?", (r["id"], ma_khach, ten_dd))
        else:
            c.execute("INSERT OR REPLACE INTO binh_chon VALUES (?, ?, ?, ?, ?, ?)",
                      (r["id"], ma_khach, ten_khach, ten_dd, phieu, bay_gio()))
        c.execute("UPDATE binh_chon SET ten_khach = ? WHERE id_lich = ? AND ma_khach = ?", (ten_khach, r["id"], ma_khach))
    return tong_binh_chon(r["id"], ma_khach)


def tong_binh_chon(id_lich, ma_khach=None):
    """{ten_dd: {len, xuong, thich: [ten], khong: [ten], cua_toi}} + so nguoi da binh chon."""
    with ket_noi() as c:
        rows = c.execute("SELECT ma_khach, ten_khach, ten_dd, phieu FROM binh_chon WHERE id_lich = ? ORDER BY t",
                         (id_lich,)).fetchall()
    ra = {}
    for mk, ten, dd, p in rows:
        x = ra.setdefault(dd, dict(len=0, xuong=0, thich=[], khong=[], cua_toi=0))
        x["len" if p > 0 else "xuong"] += 1
        x["thich" if p > 0 else "khong"].append(ten)
        if ma_khach and mk == ma_khach:
            x["cua_toi"] = p
    return dict(diem=ra, so_nguoi=len({r[0] for r in rows}))


def binh_chon_cua_lich(id_nd, id_lich):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
    return tong_binh_chon(id_lich)


# ============================================================================ thanh vien + chi tieu
def thanh_vien(id_nd, id_lich):
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich)
    if r["thanh_vien"]:
        return json.loads(r["thanh_vien"])
    return ["Tôi"] + [f"Bạn {i}" for i in range(2, int(r["so_nguoi"] or 1) + 1)]


def dat_thanh_vien(id_nd, id_lich, ds):
    ds = [x.strip()[:30] for x in ds if x and x.strip()]
    if not ds or len(ds) > 20:
        raise LoiTaiKhoan("Nhóm cần 1–20 thành viên")
    if len(set(ds)) != len(ds):
        raise LoiTaiKhoan("Tên thành viên bị trùng")
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich, chi_chu=True)
        c.execute("UPDATE lich_luu SET thanh_vien = ? WHERE id = ?", (json.dumps(ds, ensure_ascii=False), id_lich))
    return ds


def them_chi_tieu(id_nd, id_lich, ngay, hang_muc, mo_ta, so_tien, nguoi_tra, chia_cho, id_ct=None):
    tv = thanh_vien(id_nd, id_lich)
    if hang_muc not in HANG_MUC:
        raise LoiTaiKhoan("Hạng mục không hợp lệ")
    if not 0 < float(so_tien) <= 1_000_000_000:
        raise LoiTaiKhoan("Số tiền phải lớn hơn 0")
    if nguoi_tra not in tv:
        raise LoiTaiKhoan("Người trả không có trong nhóm")
    chia_cho = [x for x in (chia_cho or tv) if x in tv]
    if not chia_cho:
        raise LoiTaiKhoan("Chọn ít nhất một người cùng chia khoản này")
    gt = (bay_gio(), (ngay or "")[:10], hang_muc, (mo_ta or "").strip()[:200], float(so_tien), nguoi_tra,
          json.dumps(chia_cho, ensure_ascii=False))
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if id_ct:
            if not c.execute("UPDATE chi_tieu SET t = ?, ngay = ?, hang_muc = ?, mo_ta = ?, so_tien = ?, nguoi_tra = ?, "
                             "chia_cho = ? WHERE id = ? AND id_lich = ?", gt + (id_ct, id_lich)).rowcount:
                raise LoiTaiKhoan("Không có khoản chi này", 404)
            return id_ct
        if c.execute("SELECT COUNT(*) FROM chi_tieu WHERE id_lich = ?", (id_lich,)).fetchone()[0] >= 500:
            raise LoiTaiKhoan("Tối đa 500 khoản chi mỗi chuyến")
        return c.execute("INSERT INTO chi_tieu (t, ngay, hang_muc, mo_ta, so_tien, nguoi_tra, chia_cho, id_lich) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?)", gt + (id_lich,)).lastrowid


def xoa_chi_tieu(id_nd, id_lich, id_ct):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if not c.execute("DELETE FROM chi_tieu WHERE id = ? AND id_lich = ?", (id_ct, id_lich)).rowcount:
            raise LoiTaiKhoan("Không có khoản chi này", 404)


def thanh_toan(so_du):
    """so_du {ten: da tra - phai tra} -> danh sach chuyen tien toi thieu (tham lam: no nhieu nhat tra cho
    duoc nhieu nhat); lam tron den 1.000 d."""
    no = sorted([[t, -v] for t, v in so_du.items() if v < -500], key=lambda x: -x[1])
    co = sorted([[t, v] for t, v in so_du.items() if v > 500], key=lambda x: -x[1])
    out, i, j = [], 0, 0
    while i < len(no) and j < len(co):
        x = min(no[i][1], co[j][1])
        out.append(dict(tu=no[i][0], den=co[j][0], so_tien=round(x / 1000) * 1000))
        no[i][1] -= x
        co[j][1] -= x
        if no[i][1] <= 500:
            i += 1
        if co[j][1] <= 500:
            j += 1
    return [x for x in out if x["so_tien"] > 0]


def so_chi_tieu(id_nd, id_lich):
    tv = thanh_vien(id_nd, id_lich)
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich)
        ds = [dict(x) for x in c.execute("SELECT * FROM chi_tieu WHERE id_lich = ? ORDER BY ngay, id", (id_lich,))]
    for x in ds:
        x["chia_cho"] = json.loads(x["chia_cho"])
    tong = sum(x["so_tien"] for x in ds)
    theo_hm = {k: 0.0 for k in HANG_MUC}
    da_tra = {t: 0.0 for t in tv}
    phai_tra = {t: 0.0 for t in tv}
    for x in ds:
        theo_hm[x["hang_muc"]] += x["so_tien"]
        if x["nguoi_tra"] in da_tra:
            da_tra[x["nguoi_tra"]] += x["so_tien"]
        ng = [t for t in x["chia_cho"] if t in phai_tra] or tv
        for t in ng:
            phai_tra[t] += x["so_tien"] / len(ng)
    # du kien tu ban chup lich: chi phi theo khoan -> hang muc
    anh = json.loads(r["anh_chup"])
    du_kien = {k: 0.0 for k in HANG_MUC}
    for k in anh.get("chi_phi", []):
        ten = k["khoan"]
        hm = ("luu_tru" if ten.startswith("Lưu trú") else "an_uong" if ten.startswith("Ăn") else
              "ve" if ten.startswith("Vé") else None if ten.startswith("Dự phòng") else "di_chuyen")
        if hm:
            du_kien[hm] += float(k["tien"] or 0)
    # CHI THEO NGAY (24/11/2026; TravelSpend "daily metrics"): du kien ngay i = chi phi rieng cua ngay (ve + di lai trong
    # ngay, ban chup lich) + phan chia DEU cac khoan chung (o, an, di lai xa) ; thuc te = tong khoan chi ghi ngay do
    theo_ngay = []
    ngay_l = anh.get("ngay") or []
    bd_ = anh.get("ngay_bat_dau")
    if bd_ and ngay_l:
        import datetime as _dt
        rieng = [float(n.get("chi_phi") or 0) for n in ngay_l]
        chung = max(0.0, float(r["tong"] or 0) - sum(rieng)) / len(ngay_l)
        theo = {}
        for x in ds:
            theo[str(x["ngay"] or "")[:10]] = theo.get(str(x["ngay"] or "")[:10], 0.0) + float(x["so_tien"] or 0)
        for i, n in enumerate(ngay_l):
            d_ = (_dt.date.fromisoformat(str(bd_)[:10]) + _dt.timedelta(days=i)).isoformat()
            dk = round(chung + rieng[i])
            th = round(theo.get(d_, 0.0))
            theo_ngay.append(dict(so=i + 1, ngay=d_, du_kien=dk, thuc_te=th, con=dk - th))
    co_chi = [x for x in theo_ngay if x["thuc_te"] > 0]
    tb_ngay = round(sum(x["thuc_te"] for x in co_chi) / len(co_chi)) if co_chi else 0
    # ngay bat dau + so ngay cua lich -> bieu do "da chi theo ngay" hien du moi ngay cua chuyen (ca ngay chua chi)
    return dict(thanh_vien=tv, ds=ds, tong=tong, ngan_sach=r["ngan_sach"], du_kien_tong=r["tong"],
                theo_ngay=theo_ngay, tb_ngay=tb_ngay, tb_nguoi_ngay=round(tb_ngay / max(1, len(tv))),
                ngay_bat_dau=anh.get("ngay_bat_dau"), so_ngay=len(anh.get("ngay") or []) or None,
                theo_hang_muc=[dict(ma=k, ten=HANG_MUC[k], thuc_te=theo_hm[k], du_kien=du_kien[k]) for k in HANG_MUC],
                moi_nguoi=[dict(ten=t, da_tra=da_tra[t], phai_tra=round(phai_tra[t]), con=round(da_tra[t] - phai_tra[t]))
                           for t in tv],
                thanh_toan=thanh_toan({t: da_tra[t] - phai_tra[t] for t in tv}), hang_muc=HANG_MUC)


# ============================================================================ hanh ly
def ds_hanh_ly(id_nd, id_lich):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        return [dict(r) for r in c.execute("SELECT id, nhom, ten, xong, tu_dong FROM hanh_ly WHERE id_lich = ? "
                                           "ORDER BY thu_tu, id", (id_lich,))]


def them_hanh_ly_goi_y(id_nd, id_lich, goi_y):
    """goi_y [(nhom, ten)] -> chi them muc CHUA co (khong trung ten), giu dau tick cua nguoi dung."""
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        co = {r[0].lower() for r in c.execute("SELECT ten FROM hanh_ly WHERE id_lich = ?", (id_lich,))}
        n = 0
        for i, (nhom, ten) in enumerate(goi_y):
            if ten.lower() not in co:
                c.execute("INSERT INTO hanh_ly (id_lich, nhom, ten, tu_dong, thu_tu) VALUES (?, ?, ?, 1, ?)",
                          (id_lich, nhom, ten, i))
                co.add(ten.lower())
                n += 1
    return n


def them_hanh_ly(id_nd, id_lich, nhom, ten):
    ten = (ten or "").strip()[:100]
    if not ten:
        raise LoiTaiKhoan("Tên món đồ trống")
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if c.execute("SELECT COUNT(*) FROM hanh_ly WHERE id_lich = ?", (id_lich,)).fetchone()[0] >= 300:
            raise LoiTaiKhoan("Tối đa 300 món")
        return c.execute("INSERT INTO hanh_ly (id_lich, nhom, ten, tu_dong, thu_tu) VALUES (?, ?, ?, 0, 999)",
                         (id_lich, (nhom or "Khác").strip()[:40], ten)).lastrowid


def sua_hanh_ly(id_nd, id_lich, id_hl, xong=None, xoa=False):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if xoa:
            n = c.execute("DELETE FROM hanh_ly WHERE id = ? AND id_lich = ?", (id_hl, id_lich)).rowcount
        else:
            n = c.execute("UPDATE hanh_ly SET xong = ? WHERE id = ? AND id_lich = ?", (int(bool(xong)), id_hl, id_lich)).rowcount
        if not n:
            raise LoiTaiKhoan("Không có món này", 404)


# ============================================================================ dat cho + ghi chu
def ds_dat_cho(id_nd, id_lich):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        return [dict(r) for r in c.execute("SELECT * FROM dat_cho WHERE id_lich = ? ORDER BY COALESCE(NULLIF(bat_dau, ''), "
                                           "'9999'), id", (id_lich,))]


def luu_dat_cho(id_nd, id_lich, d, id_dc=None):
    if d.get("loai") not in LOAI_DAT:
        raise LoiTaiKhoan("Loại đặt chỗ không hợp lệ")
    if not (d.get("ten") or "").strip():
        raise LoiTaiKhoan("Hãy nhập tên (vd VN123 Hà Nội → Huế, khách sạn ABC)")
    bd, kt = (d.get("bat_dau") or "")[:16], (d.get("ket_thuc") or "")[:16]
    if bd and kt and kt < bd:
        raise LoiTaiKhoan("Thời gian kết thúc phải sau thời gian bắt đầu")
    gt = (d["loai"], d["ten"].strip()[:120], (d.get("ma_dat_cho") or "").strip()[:40], bd, kt,
          (d.get("dia_chi") or "").strip()[:200], (d.get("ghi_chu") or "").strip()[:2000],
          float(d["so_tien"]) if d.get("so_tien") not in (None, "") else None)
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if id_dc:
            if not c.execute("UPDATE dat_cho SET loai = ?, ten = ?, ma_dat_cho = ?, bat_dau = ?, ket_thuc = ?, dia_chi = ?, "
                             "ghi_chu = ?, so_tien = ? WHERE id = ? AND id_lich = ?", gt + (id_dc, id_lich)).rowcount:
                raise LoiTaiKhoan("Không có mục này", 404)
            return id_dc
        if c.execute("SELECT COUNT(*) FROM dat_cho WHERE id_lich = ?", (id_lich,)).fetchone()[0] >= 100:
            raise LoiTaiKhoan("Tối đa 100 mục mỗi chuyến")
        return c.execute("INSERT INTO dat_cho (loai, ten, ma_dat_cho, bat_dau, ket_thuc, dia_chi, ghi_chu, so_tien, id_lich) "
                         "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", gt + (id_lich,)).lastrowid


def xoa_dat_cho(id_nd, id_lich, id_dc):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if not c.execute("DELETE FROM dat_cho WHERE id = ? AND id_lich = ?", (id_dc, id_lich)).rowcount:
            raise LoiTaiKhoan("Không có mục này", 404)


def thong_tin_chuyen(id_nd, id_lich):
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich)
        dem = {b: c.execute(f"SELECT COUNT(*) FROM {b} WHERE id_lich = ?", (id_lich,)).fetchone()[0]
               for b in ("chi_tieu", "hanh_ly", "dat_cho", "ghi_chu_lich")}
        xong = c.execute("SELECT COUNT(*) FROM hanh_ly WHERE id_lich = ? AND xong = 1", (id_lich,)).fetchone()[0]
    return dict(ma_chia_se=r["ma_chia_se"] if r["id_nd"] == id_nd else None, vai_tro="chu" if r["id_nd"] == id_nd else "thanh_vien",
                so_chi_tieu=dem["chi_tieu"], so_hanh_ly=dem["hanh_ly"], hanh_ly_xong=xong,
                so_dat_cho=dem["dat_cho"], so_ghi_chu=dem["ghi_chu_lich"])


# ============================================================================ nhat ky chuyen di (22/11/2026)
# Polarsteps / Day One: ghi chu theo NGAY cua chuyen (0 = ghi chu chung) va (tuy chon) theo DIEM trong ngay, kem cam xuc.
# Chi chu lich doc / ghi (cung quy tac _lich_cua); xoa lich -> xoa nhat ky (ON DELETE CASCADE); co trong tep "Tai du lieu
# cua toi" (xuat_du_lieu tu tim bang co cot id_lich).
CAM_XUC = ("", "😍", "😊", "😐", "😕", "😫")
TOI_DA_GHI_CHU = 500


def ds_ghi_chu(id_nd, id_lich):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        return [dict(r) for r in c.execute("SELECT id, ngay, ten_dd, noi_dung, cam_xuc, t, t_sua FROM ghi_chu_lich "
                                           "WHERE id_lich = ? ORDER BY ngay, t, id", (id_lich,))]


def luu_ghi_chu(id_nd, id_lich, ngay, ten_dd, noi_dung, cam_xuc="", id_gc=None):
    noi_dung = (noi_dung or "").strip()[:4000]
    if not noi_dung:
        raise LoiTaiKhoan("Ghi chú đang trống")
    cam_xuc = cam_xuc or ""
    if cam_xuc not in CAM_XUC:
        raise LoiTaiKhoan("Cảm xúc không hợp lệ")
    try:
        ngay = int(ngay or 0)
    except (TypeError, ValueError):
        raise LoiTaiKhoan("Ngày không hợp lệ")
    ten_dd = (ten_dd or "").strip()[:200] or None
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich)
        if not 0 <= ngay <= max(int(r["so_ngay"] or 0), 1):
            raise LoiTaiKhoan("Ngày nằm ngoài chuyến đi")
        if id_gc:
            if not c.execute("UPDATE ghi_chu_lich SET ngay = ?, ten_dd = ?, noi_dung = ?, cam_xuc = ?, t_sua = ? "
                             "WHERE id = ? AND id_lich = ?", (ngay, ten_dd, noi_dung, cam_xuc, bay_gio(), id_gc,
                                                              id_lich)).rowcount:
                raise LoiTaiKhoan("Không có ghi chú này", 404)
            return id_gc
        if c.execute("SELECT COUNT(*) FROM ghi_chu_lich WHERE id_lich = ?", (id_lich,)).fetchone()[0] >= TOI_DA_GHI_CHU:
            raise LoiTaiKhoan(f"Tối đa {TOI_DA_GHI_CHU} ghi chú mỗi chuyến")
        return c.execute("INSERT INTO ghi_chu_lich (id_lich, ngay, ten_dd, noi_dung, cam_xuc, t) VALUES (?, ?, ?, ?, ?, ?)",
                         (id_lich, ngay, ten_dd, noi_dung, cam_xuc, bay_gio())).lastrowid


def xoa_ghi_chu(id_nd, id_lich, id_gc):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        if not c.execute("DELETE FROM ghi_chu_lich WHERE id = ? AND id_lich = ?", (id_gc, id_lich)).rowcount:
            raise LoiTaiKhoan("Không có ghi chú này", 404)


# ============================================================================ san sang cho chuyen di (22/11/2026)
# TripIt / PackPoint: dem nguoc + VIEC CAN LAM truoc khi di, tinh tu du lieu nguoi dung da nhap (khong doan): dat cho o
# (chuyen co dem), dat ve chang xa (lich co di tu nha / chuyen vung), soan hanh ly, chia se cho ban dong hanh (tuy chon).
DAT_DI_LAI = {"bay", "tau", "xe", "thue_xe"}


def san_sang(id_nd, id_lich, hom_nay=None):
    import datetime as _dt
    hn = hom_nay or _dt.date.today()
    with ket_noi() as c:
        r = _lich_cua(c, id_nd, id_lich)
        hl = c.execute("SELECT COUNT(*), COALESCE(SUM(xong), 0) FROM hanh_ly WHERE id_lich = ?", (id_lich,)).fetchone()
        dc = [dict(x) for x in c.execute("SELECT id, loai, ten, bat_dau FROM dat_cho WHERE id_lich = ? ORDER BY "
                                         "COALESCE(NULLIF(bat_dau, ''), '9999'), id", (id_lich,))]
        so_gc = c.execute("SELECT COUNT(*) FROM ghi_chu_lich WHERE id_lich = ?", (id_lich,)).fetchone()[0]
    anh = json.loads(r["anh_chup"] or "{}")
    so_ngay = int(r["so_ngay"] or len(anh.get("ngay") or []) or 1)
    bd = None
    try:
        bd = _dt.date.fromisoformat(str(r["ngay_bd"])[:10]) if r["ngay_bd"] else None
    except ValueError:
        bd = None
    con = (bd - hn).days if bd else None
    trang_thai = ("chua_dat_ngay" if bd is None else "da_xong" if bd + _dt.timedelta(days=so_ngay) <= hn
                  else "dang_di" if bd <= hn else "sap_di")
    loai = {x["loai"] for x in dc}
    co_dem = so_ngay > 1 or int(anh.get("so_dem") or 0) > 0
    chang_xa = [n for n in anh.get("ngay", []) for k in ("di_chuyen", "ve_nha") if n.get(k)]
    tong_hl, xong_hl = int(hl[0] or 0), int(hl[1] or 0)
    viec = [dict(ma="ngay", ten="Chọn ngày đi", xong=bd is not None, muc="lich")]
    if co_dem:
        viec.append(dict(ma="cho_o", ten="Đặt chỗ ở", xong="khach_san" in loai, muc="dat_cho"))
    if chang_xa:
        viec.append(dict(ma="di_lai", ten=f"Đặt vé đi lại ({len(chang_xa)} chặng xa)", xong=bool(loai & DAT_DI_LAI),
                         muc="dat_cho", so_chang=len(chang_xa)))
    viec.append(dict(ma="hanh_ly", ten=f"Soạn hành lý ({xong_hl}/{tong_hl})" if tong_hl else "Soạn hành lý",
                     xong=tong_hl > 0 and xong_hl >= tong_hl, muc="hanh_ly", so=xong_hl, tong=tong_hl))
    viec.append(dict(ma="chia_se", ten="Chia sẻ lịch cho bạn đồng hành", xong=bool(r["ma_chia_se"]), muc="chia_se",
                     tuy_chon=True))
    can = [v for v in viec if not v.get("tuy_chon")]
    return dict(id=id_lich, ten=r["ten"], ngay_bd=bd.isoformat() if bd else None, so_ngay=so_ngay, con_ngay=con,
                trang_thai=trang_thai, viec=viec, xong=sum(1 for v in can if v["xong"]), tong=len(can),
                hanh_ly=dict(xong=xong_hl, tong=tong_hl), dat_cho=dc[:5], so_dat_cho=len(dc), so_ghi_chu=so_gc,
                tuyen=r["tuyen"])


# ============================================================================ binh chon ngay di (24/11/2026)
# WhenAvailable / Wanderlog polls: chu lich de xuat <= 6 ngay di; ban dong hanh mo link chia se, nhap ten, chon "di duoc" /
# "khong di duoc" tung ngay (khong can tai khoan; ma_khach = ma ngau nhien cua trinh duyet nhu binh chon diem). Bo ngay ->
# xoa phieu cua ngay do. Xoa lich -> xoa het (ON DELETE CASCADE).
TOI_DA_NGAY_DE_XUAT = 6


def _ngay_hop_le(ds, hom_nay=None):
    import datetime as _dt
    hn = hom_nay or _dt.date.today()
    ra = []
    for x in ds or []:
        try:
            d = _dt.date.fromisoformat(str(x)[:10])
        except ValueError:
            raise LoiTaiKhoan(f"Ngày không hợp lệ: {x}")
        if d < hn:
            raise LoiTaiKhoan("Chỉ đề xuất ngày từ hôm nay trở đi")
        if d.isoformat() not in ra:
            ra.append(d.isoformat())
    if len(ra) > TOI_DA_NGAY_DE_XUAT:
        raise LoiTaiKhoan(f"Tối đa {TOI_DA_NGAY_DE_XUAT} ngày đề xuất")
    return sorted(ra)


def tong_ngay(id_lich, ma_khach=None):
    with ket_noi() as c:
        ngay = [r[0] for r in c.execute("SELECT ngay FROM ngay_de_xuat WHERE id_lich = ? ORDER BY ngay", (id_lich,))]
        phieu = [dict(r) for r in c.execute("SELECT ngay, ma_khach, ten_khach, co FROM phieu_ngay WHERE id_lich = ?",
                                            (id_lich,))]
    ra = []
    for d in ngay:
        p = [x for x in phieu if x["ngay"] == d]
        cua_toi = next((x["co"] for x in p if ma_khach and x["ma_khach"] == ma_khach), None)
        ra.append(dict(ngay=d, co=[x["ten_khach"] for x in p if x["co"] == 1], khong=[x["ten_khach"] for x in p if x["co"] == 0],
                       so_co=sum(1 for x in p if x["co"] == 1), cua_toi=cua_toi))
    tot = max((x["so_co"] for x in ra), default=0)
    for x in ra:
        x["nhieu_nhat"] = tot > 0 and x["so_co"] == tot
    return ra


def dat_ngay_de_xuat(id_nd, id_lich, ds):
    ngay = _ngay_hop_le(ds)
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
        c.execute("DELETE FROM ngay_de_xuat WHERE id_lich = ?", (id_lich,))
        c.executemany("INSERT INTO ngay_de_xuat VALUES (?, ?)", [(id_lich, d) for d in ngay])
        if ngay:
            c.execute(f"DELETE FROM phieu_ngay WHERE id_lich = ? AND ngay NOT IN ({','.join('?' * len(ngay))})",
                      [id_lich] + ngay)
        else:
            c.execute("DELETE FROM phieu_ngay WHERE id_lich = ?", (id_lich,))
    return tong_ngay(id_lich)


def ngay_cua_lich(id_nd, id_lich):
    with ket_noi() as c:
        _lich_cua(c, id_nd, id_lich)
    return tong_ngay(id_lich)


def binh_chon_ngay(ma, ma_khach, ten_khach, ngay, co):
    import re as _re
    r = lay_chia_se(ma)
    if not _re.fullmatch(r"[A-Za-z0-9_-]{16,40}", ma_khach or ""):
        raise LoiTaiKhoan("Mã trình duyệt không hợp lệ")
    ten_khach = " ".join(str(ten_khach or "").split())[:40]
    if not ten_khach:
        raise LoiTaiKhoan("Nhập tên của bạn để bình chọn")
    if co not in (-1, 0, 1):
        raise LoiTaiKhoan("Phiếu không hợp lệ")
    with ket_noi() as c:
        if not c.execute("SELECT 1 FROM ngay_de_xuat WHERE id_lich = ? AND ngay = ?", (r["id"], ngay)).fetchone():
            raise LoiTaiKhoan("Ngày này không có trong danh sách đề xuất")
        moi = not c.execute("SELECT 1 FROM phieu_ngay WHERE id_lich = ? AND ma_khach = ? LIMIT 1", (r["id"], ma_khach)).fetchone()
        if moi and c.execute("SELECT COUNT(DISTINCT ma_khach) FROM phieu_ngay WHERE id_lich = ?",
                             (r["id"],)).fetchone()[0] >= TOI_DA_NGUOI_BINH_CHON:
            raise LoiTaiKhoan("Lịch này đã đủ số người bình chọn")
        if co == -1:
            c.execute("DELETE FROM phieu_ngay WHERE id_lich = ? AND ngay = ? AND ma_khach = ?", (r["id"], ngay, ma_khach))
        else:
            c.execute("INSERT OR REPLACE INTO phieu_ngay VALUES (?, ?, ?, ?, ?, ?)",
                      (r["id"], ngay, ma_khach, ten_khach, co, bay_gio()))
        c.execute("UPDATE phieu_ngay SET ten_khach = ? WHERE id_lich = ? AND ma_khach = ?", (ten_khach, r["id"], ma_khach))
    return tong_ngay(r["id"], ma_khach)

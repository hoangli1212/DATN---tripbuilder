# -*- coding: utf-8 -*-
"""
THONG BAO DAY - Web Push (22/11/2026): nhac chuyen di toi dien thoai / may tinh ca khi KHONG mo app.

- pywebpush (github.com/web-push-libs/pywebpush, MPL-2.0): ky VAPID + ma hoa (aes128gcm) roi gui toi dich vu day cua trinh
  duyet (FCM / Mozilla / Apple). APScheduler (github.com/agronholm/apscheduler, MIT): tac vu dinh ky ngay trong may chu.
- Nhac (moi loai TOI DA 1 lan / lich / ngay - bang da_bao_day):
    mai_di : 19:00 hom truoc ngay di  "🧳 Mai bắt đầu chuyến ..."
    du_bao : moi 3 gio, chuyen dang / sap di (<= 3 ngay toi) co du bao mua to / bien dong / nang nong khac luc lap
    dat_cho: (them 24/11/2026, kieu nhac check-in 24 gio cua TripIt) moi 30 phut: dat cho CO GIO bat dau (tab Dat cho) ->
             may bay: 24 gio truoc (mo check-in truc tuyen) va 3 gio truoc; tau / xe / tour / thue xe: 2 gio truoc; khach
             san: trong 6 gio truoc gio nhan phong. Moi moc 1 lan (da_bao_day)
    sang   : 06:30 moi ngay CUA CHUYEN DANG DIEN RA (them 22/11/2026, kieu "ban tin buoi sang" cua TripIt / Wanderlog):
             "🌅 Ngày 2/3 – Huế": cac diem + gio dau tien, chang xe / ve nha hom nay, du bao (neu co)
- Rieng tu: thong bao chi co TIEU DE + noi dung ngan + duong dan trong app; dich vu day chi chuyen du lieu da MA HOA. Dang
  ky gan voi tai khoan (bang dang_ky_day trong tai_khoan.db, xoa khi xoa tai khoan / tat nhac); dich vu bao dang ky het
  han (404 / 410) -> tu xoa. Khoa VAPID sinh 1 lan: ung_dung/du_lieu_app/vapid_private.pem (hoac VAPID_FILE).
Cau hinh: VAPID_LIEN_HE = mailto: / https: cua NGUOI VAN HANH app (dich vu day dung de lien he khi loi) - KHONG dung email
nguoi dung; TAT_THONG_BAO_DAY=1 -> khong chay tac vu dinh ky.
"""
import base64
import datetime as dt
import json
import os
import re
import threading

import tai_khoan as tk

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F_KHOA = os.environ.get("VAPID_FILE") or os.path.join(GOC, "ung_dung", "du_lieu_app", "vapid_private.pem")
LIEN_HE = os.environ.get("VAPID_LIEN_HE", "https://tripbuilder.invalid/lien-he")
_khoa = threading.Lock()
_vapid = [None]


class LoiDay(Exception):
    pass


def _ket_noi():
    c = tk.ket_noi()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS dang_ky_day (id INTEGER PRIMARY KEY AUTOINCREMENT, id_nd INTEGER NOT NULL
        REFERENCES nguoi_dung(id) ON DELETE CASCADE, endpoint TEXT UNIQUE NOT NULL, p256dh TEXT NOT NULL,
        auth TEXT NOT NULL, t TEXT);
    CREATE TABLE IF NOT EXISTS da_bao_day (id_nd INTEGER NOT NULL, id_lich INTEGER NOT NULL, loai TEXT NOT NULL,
        ngay TEXT NOT NULL, PRIMARY KEY (id_nd, id_lich, loai, ngay));
    """)
    return c


def vapid():
    """khoa VAPID (sinh + luu 1 lan; tep chi may chu doc)."""
    with _khoa:
        if _vapid[0] is None:
            from py_vapid import Vapid01
            if os.path.exists(F_KHOA):
                v = Vapid01.from_file(F_KHOA)
            else:
                v = Vapid01()
                v.generate_keys()
                os.makedirs(os.path.dirname(F_KHOA), exist_ok=True)
                v.save_key(F_KHOA)
            _vapid[0] = v
        return _vapid[0]


def khoa_cong_khai():
    """applicationServerKey cho trinh duyet: diem cong khai khong nen (65 byte), base64url khong '='."""
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    b = vapid().public_key.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def dang_ky(id_nd, sub):
    """sub = PushSubscription.toJSON() cua trinh duyet: {endpoint, keys: {p256dh, auth}}."""
    ep = str((sub or {}).get("endpoint") or "")
    k = (sub or {}).get("keys") or {}
    p, a = str(k.get("p256dh") or ""), str(k.get("auth") or "")
    if not re.fullmatch(r"https://[^\s\"'<>]{10,900}", ep):
        raise LoiDay("Địa chỉ đăng ký thông báo không hợp lệ")
    if not (re.fullmatch(r"[A-Za-z0-9_-]{40,200}", p) and re.fullmatch(r"[A-Za-z0-9_-]{10,60}", a)):
        raise LoiDay("Khóa đăng ký thông báo không hợp lệ")
    with _ket_noi() as c:
        if c.execute("SELECT COUNT(*) FROM dang_ky_day WHERE id_nd = ?", (id_nd,)).fetchone()[0] >= 10:
            c.execute("DELETE FROM dang_ky_day WHERE id = (SELECT MIN(id) FROM dang_ky_day WHERE id_nd = ?)", (id_nd,))
        c.execute("INSERT OR REPLACE INTO dang_ky_day (id_nd, endpoint, p256dh, auth, t) VALUES (?, ?, ?, ?, ?)",
                  (id_nd, ep, p, a, tk.bay_gio()))


def huy(id_nd, endpoint=None):
    with _ket_noi() as c:
        if endpoint:
            return c.execute("DELETE FROM dang_ky_day WHERE id_nd = ? AND endpoint = ?", (id_nd, endpoint)).rowcount
        return c.execute("DELETE FROM dang_ky_day WHERE id_nd = ?", (id_nd,)).rowcount


def so_dang_ky(id_nd):
    with _ket_noi() as c:
        return c.execute("SELECT COUNT(*) FROM dang_ky_day WHERE id_nd = ?", (id_nd,)).fetchone()[0]


def _webpush(**k):                                   # tach ra de kiem thu thay bang ham gia (khong goi dich vu day that)
    from pywebpush import webpush
    return webpush(**k)


def gui_nguoi_dung(id_nd, tieu_de, noi_dung, url="/tai-khoan/lich", the="tripbuilder"):
    """gui toi moi thiet bi da dang ky cua nguoi dung -> so lan gui thanh cong. Dang ky het han -> xoa."""
    with _ket_noi() as c:
        ds = [dict(r) for r in c.execute("SELECT id, endpoint, p256dh, auth FROM dang_ky_day WHERE id_nd = ?", (id_nd,))]
    du = json.dumps(dict(tieu_de=tieu_de[:80], noi_dung=noi_dung[:240], url=url, the=the), ensure_ascii=False)
    ok = 0
    for r in ds:
        try:
            _webpush(subscription_info={"endpoint": r["endpoint"], "keys": {"p256dh": r["p256dh"], "auth": r["auth"]}},
                     data=du, vapid_private_key=vapid(), vapid_claims={"sub": LIEN_HE}, ttl=6 * 3600, timeout=10)
            ok += 1
        except Exception as e:                                     # noqa: BLE001
            ma = getattr(getattr(e, "response", None), "status_code", None)
            if ma in (404, 410):                                   # dang ky het han / da huy tren trinh duyet
                with _ket_noi() as c:
                    c.execute("DELETE FROM dang_ky_day WHERE id = ?", (r["id"],))
            else:
                print(f"[day] gui loi ({type(e).__name__}, {ma})")
    return ok


def _lan_dau(c, id_nd, id_lich, loai, ngay):
    """True neu HOM NAY chua bao loai nay cho lich nay (va ghi lai)."""
    try:
        c.execute("INSERT INTO da_bao_day VALUES (?, ?, ?, ?)", (id_nd, id_lich, loai, ngay))
        return True
    except Exception:                                              # noqa: BLE001 - da co (khoa chinh)
        return False


def _anh_chup(id_nd, id_lich):
    """ban chup lich (JSON) - doc rieng cot anh_chup, KHONG mo lai trang thai bo lap lich."""
    with tk.ket_noi() as c:
        r = c.execute("SELECT anh_chup FROM lich_luu WHERE id = ? AND id_nd = ?", (id_lich, id_nd)).fetchone()
    try:
        return json.loads(r[0]) if r and r[0] else {}
    except ValueError:
        return {}


def _du_bao_ngay(vung, ngay):                          # tach ra de kiem thu thay bang ham gia (khong goi WeatherAPI)
    import thoi_tiet
    return thoi_tiet.ngay_du_bao(vung, ngay)


def ban_tin_sang(id_nd, x, hn):
    """-> (tieu_de, noi_dung) cho chuyen x DANG DIEN RA hom nay hn; None neu khong dien ra / ban chup khong co ngay nay."""
    try:
        bd = dt.date.fromisoformat(str(x.get("ngay_bd") or "")[:10])
    except ValueError:
        return None
    i = (hn - bd).days
    so_ngay = int(x.get("so_ngay") or 1)
    ngay = _anh_chup(id_nd, x["id"]).get("ngay") or []
    if not 0 <= i < min(so_ngay, len(ngay)):
        return None
    n = ngay[i]
    phan = []
    di = n.get("di_chuyen")
    if di:
        phan.append(f"🚌 {di.get('tu', '')} → {di.get('den', '')} lúc {di.get('gio_di', '?')}")
    dd = [m for m in n.get("muc") or [] if m.get("loai_nut") == "dia_danh"]
    if dd:
        phan.append(f"{len(dd)} điểm: " + ", ".join(f"{m.get('gio', '')} {m.get('ten', '')}".strip() for m in dd[:3])
                    + ("…" if len(dd) > 3 else ""))
    elif not di:
        phan.append("ngày tự do")
    ve = n.get("ve_nha")
    if ve:
        phan.append(f"🏠 về {ve.get('den', '')} lúc {ve.get('gio_di', '?')}")
    try:
        tt = _du_bao_ngay(n.get("vung"), hn.isoformat()) if n.get("vung") else None
    except Exception:                                              # noqa: BLE001 - mat mang / thieu khoa
        tt = None
    if tt and tt.get("tmax") is not None:
        mua = f", mưa {round(float(tt.get('p_mua') or 0) * 100)}%" if tt.get("p_mua") is not None else ""
        phan.append(f"{tt.get('mo_ta') or 'thời tiết'} {round(float(tt.get('tmin') or tt['tmax']))}–"
                    f"{round(float(tt['tmax']))}°C{mua}")
    return f"🌅 Ngày {i + 1}/{so_ngay} – {n.get('ten_vung') or x.get('ten') or 'chuyến đi'}", " · ".join(phan)


def quet_nhac(dv, hom_nay=None, mai_di=True, du_bao=True, sang=False):
    """tac vu dinh ky: duyet nguoi dung CO dang ky nhan thong bao -> nhac. -> so thong bao da gui."""
    hn = hom_nay or dt.date.today()
    with _ket_noi() as c:
        # don bang chong gui trung: dong > 30 ngay (chi can de chong trung trong ngay) va dong cua tai khoan da xoa
        c.execute("DELETE FROM da_bao_day WHERE ngay < ? OR id_nd NOT IN (SELECT id FROM nguoi_dung)",
                  ((hn - dt.timedelta(days=30)).isoformat(),))
        nguoi = [r[0] for r in c.execute("SELECT DISTINCT id_nd FROM dang_ky_day")]
    gui = 0
    for id_nd in nguoi:
        for x in tk.ds_lich(id_nd):
            if not x.get("ngay_bd"):
                continue
            try:
                bd = dt.date.fromisoformat(str(x["ngay_bd"])[:10])
            except ValueError:
                continue
            ten = x.get("ten") or "chuyến đi của bạn"
            if sang and bd <= hn < bd + dt.timedelta(days=int(x.get("so_ngay") or 1)):
                bt = ban_tin_sang(id_nd, x, hn)
                if bt:
                    with _ket_noi() as c:
                        moi = _lan_dau(c, id_nd, x["id"], "sang", hn.isoformat())
                    if moi:
                        gui += gui_nguoi_dung(id_nd, bt[0], bt[1], url="/tai-khoan/lich", the=f"sang-{x['id']}")
            if mai_di and bd == hn + dt.timedelta(days=1):
                with _ket_noi() as c:
                    moi = _lan_dau(c, id_nd, x["id"], "mai_di", hn.isoformat())
                if moi:
                    gui += gui_nguoi_dung(id_nd, "🧳 Mai bắt đầu chuyến đi", f"{ten} – {x.get('so_ngay') or ''} ngày. Mở lịch "
                                          "để xem giờ đi, danh sách đồ mang theo và dự báo mới nhất.",
                                          url="/tai-khoan/lich", the=f"mai-{x['id']}")
            kt_ = bd + dt.timedelta(days=int(x.get("so_ngay") or 1))
            if du_bao and bd <= hn + dt.timedelta(days=3) and kt_ > hn:
                try:
                    info, tt, anh = tk.lay_lich(id_nd, x["id"])
                    doi = dv.kiem_du_bao(tt["kq"] if tt else anh, x["ngay_bd"])
                except Exception:                                  # noqa: BLE001 - thieu du lieu / may chu dang nap
                    doi = []
                if doi:
                    with _ket_noi() as c:
                        moi = _lan_dau(c, id_nd, x["id"], "du_bao", hn.isoformat())
                    if moi:
                        d0 = doi[0]
                        gui += gui_nguoi_dung(id_nd, "🌦️ Dự báo cho chuyến đi đã đổi",
                                              f"{ten} – {d0.get('ten_vung', '')} ngày {d0['ngay'][8:10]}/{d0['ngay'][5:7]}: "
                                              f"{'; '.join(d0.get('ly_do', [])[:2])}. Mở để lập lại lịch theo dự báo.",
                                              url="/tai-khoan/lich", the=f"du-bao-{x['id']}")
    return gui


# moc nhac dat cho: loai -> [(ma moc, so gio truoc, tieu de, noi dung)]  ({ten}, {gio}, {ngay} thay khi gui)
MOC_DAT_CHO = {
    "bay": [("24h", 24, "✈️ Mở check-in trực tuyến", "{ten} – bay lúc {gio} ngày {ngay}. Nhiều hãng mở check-in online "
             "khoảng 24 giờ trước giờ bay."),
            ("3h", 3, "✈️ Sắp tới giờ bay", "{ten} – bay lúc {gio}. Nên ra sân bay sớm để làm thủ tục.")],
    "tau": [("2h", 2, "🚆 Còn khoảng 2 giờ", "{ten} – khởi hành lúc {gio} ngày {ngay}.")],
    "xe": [("2h", 2, "🚌 Còn khoảng 2 giờ", "{ten} – xe chạy lúc {gio} ngày {ngay}.")],
    "tour": [("2h", 2, "🎟️ Còn khoảng 2 giờ", "{ten} – bắt đầu lúc {gio} ngày {ngay}.")],
    "thue_xe": [("2h", 2, "🛵 Còn khoảng 2 giờ", "{ten} – nhận xe lúc {gio} ngày {ngay}.")],
    "khach_san": [("6h", 6, "🏨 Hôm nay nhận phòng", "{ten} – nhận phòng từ {gio}. Mang giấy tờ tùy thân và mã đặt chỗ.")],
}


def quet_dat_cho(bay_gio=None):
    """tac vu moi 30 phut: moc nhac dat cho da toi (0 < con <= so gio truoc) va chua gui -> gui. Moc gan hon toi luon thi
    danh dau ca moc xa hon (khong gui 2 thong bao cung luc). -> so thong bao da gui."""
    bg = bay_gio or dt.datetime.now()
    with _ket_noi() as c:
        nguoi = {r[0] for r in c.execute("SELECT DISTINCT id_nd FROM dang_ky_day")}
        if not nguoi:
            return 0
        ds = [dict(r) for r in c.execute(
            "SELECT d.id, d.loai, d.ten, d.bat_dau, d.ma_dat_cho, l.id AS id_lich, l.id_nd FROM dat_cho d JOIN lich_luu l "
            "ON l.id = d.id_lich WHERE l.id_nd IN (%s) AND d.bat_dau LIKE '____-__-__T__:__%%'" % ",".join("?" * len(nguoi)),
            list(nguoi))]
    gui = 0
    for x in ds:
        try:
            t = dt.datetime.strptime(x["bat_dau"][:16], "%Y-%m-%dT%H:%M")
        except ValueError:
            continue
        con = (t - bg).total_seconds() / 3600
        moc = MOC_DAT_CHO.get(x["loai"]) or []
        toi = [m for m in moc if 0 < con <= m[1]]
        if not toi:
            continue
        gan = min(toi, key=lambda m: m[1])                        # moc gan nhat da toi
        with _ket_noi() as c:
            moi = _lan_dau(c, x["id_nd"], x["id_lich"], f"dat_cho:{x['id']}:{gan[0]}", t.date().isoformat())
            for m in toi:                                         # moc xa hon da qua -> khong gui bu
                if m is not gan:
                    _lan_dau(c, x["id_nd"], x["id_lich"], f"dat_cho:{x['id']}:{m[0]}", t.date().isoformat())
        if moi:
            noi_dung = gan[3].format(ten=x["ten"], gio=t.strftime("%H:%M"), ngay=t.strftime("%d/%m"))
            if x.get("ma_dat_cho"):
                noi_dung += f" Mã: {x['ma_dat_cho']}."
            gui += gui_nguoi_dung(x["id_nd"], gan[2], noi_dung, url="/tai-khoan/lich", the=f"dat-cho-{x['id']}")
    return gui


def bat_lich(dv):
    """chay tac vu dinh ky (APScheduler) - goi 1 lan khi may chu khoi dong."""
    if os.environ.get("TAT_THONG_BAO_DAY", "0") == "1":
        return None
    from apscheduler.schedulers.background import BackgroundScheduler
    s = BackgroundScheduler(timezone="Asia/Ho_Chi_Minh", job_defaults=dict(coalesce=True, max_instances=1,
                                                                             misfire_grace_time=3600))

    def an_toan(**k):
        try:
            if dv.san_sang.is_set() and not dv.loi_khoi_dong:
                quet_nhac(dv, **k)
        except Exception as e:                                     # noqa: BLE001 - loi tac vu khong lam dung may chu
            print("[day] tac vu loi:", repr(e))
    s.add_job(an_toan, "cron", hour=19, minute=0, kwargs=dict(mai_di=True, du_bao=False), id="nhac_mai_di")
    s.add_job(an_toan, "cron", hour=6, minute=30, kwargs=dict(mai_di=False, du_bao=False, sang=True), id="ban_tin_sang")

    def nhac_dat_cho():
        try:
            quet_dat_cho()
        except Exception as e:                                     # noqa: BLE001
            print("[day] nhac dat cho loi:", repr(e))
    s.add_job(nhac_dat_cho, "interval", minutes=30, id="nhac_dat_cho")
    s.add_job(an_toan, "interval", hours=3, kwargs=dict(mai_di=False, du_bao=True), id="nhac_du_bao")
    s.start()
    return s

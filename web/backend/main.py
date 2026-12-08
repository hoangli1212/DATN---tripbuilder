# -*- coding: utf-8 -*-
"""
BACKEND FASTAPI cho giao dien ViteJS cua ung dung goi y & lap lich trinh du lich Viet Nam.
Dung lai mo hinh / bo lap lich cua ung_dung/ qua dich_vu.py. Mo hinh nap o luong nen khi khoi dong (~30 s);
/api/trang_thai cho biet da san sang chua.

CHAY (tu thu muc tripbuilder\\web\\backend):
    ..\\..\\.venv\\Scripts\\python.exe -m uvicorn main:app --port 8000
May chu hieu nghia cau (e5, cong 8765) chay rieng nhu truoc: ung_dung/nhung_cau_server.py (khong bat buoc).
"""
import os
import threading
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import Cookie, Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import tai_khoan as tk
import tien_ich_chuyen_di as ti
from dich_vu import DichVu

dv = DichVu()
# BAO LOI TU DONG (Sentry, giam_sat_loi.py): chi bat khi co SENTRY_DSN; da loc du lieu ca nhan truoc khi gui
from giam_sat_loi import bat as _bat_bao_loi  # noqa: E402
_bat_bao_loi()


def _sao_luu_dinh_ky():
    """sao luu tai_khoan.db tu dong: khi khoi dong va moi 6 gio kiem tra, ban moi nhat cu hon 24 gio -> tao ban moi."""
    import datetime as _dt
    import time as _time
    while True:
        try:
            ds = tk.ds_sao_luu()
            if not ds or _dt.datetime.now() - _dt.datetime.fromisoformat(ds[0]["t"]) > _dt.timedelta(hours=24):
                tk.sao_luu(None, "tu_dong")
        except Exception as e:                                   # noqa: BLE001 - loi sao luu khong lam dung may chu
            print("Sao lưu tự động lỗi:", repr(e))
        _time.sleep(6 * 3600)


@asynccontextmanager
async def vong_doi(app_):
    threading.Thread(target=dv.nap, daemon=True).start()
    threading.Thread(target=_sao_luu_dinh_ky, daemon=True).start()
    lich_day = None
    try:                                       # nhac chuyen di qua thong bao day (APScheduler, thong_bao_day.py)
        import thong_bao_day as _tbd
        lich_day = _tbd.bat_lich(dv)
    except Exception as e:                     # noqa: BLE001 - thieu thu vien -> app van chay, chi khong co nhac
        print("Không bật được nhắc chuyến đi:", repr(e))
    try:                                       # anh nhat ky cua lich / tai khoan vua xoa
        import anh_nhat_ky as _ank
        _ank.don_anh_mo_coi()
    except Exception as e:                     # noqa: BLE001
        print("[anh nhat ky] don loi:", repr(e))
    yield
    if lich_day:
        lich_day.shutdown(wait=False)
    dv.tat_may_chu_nhung()                     # chi tat may chu e5 neu chinh backend da bat


app = FastAPI(title="Du lịch Việt Nam – API gợi ý & lập lịch", lifespan=vong_doi)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"], allow_credentials=True)
# ten hien thi tieng Viet cho diem co ten goc tieng Anh (data_vn/toan_quoc/ten_hien_thi.csv); ten goc van la khoa noi bo
from ten_hien_thi import LopTenHien  # noqa: E402
app.add_middleware(LopTenHien)
# GIOI HAN TAN SUAT (slowapi, gioi_han.py): tro ly AI theo phien + tran chung / ngay, lap lich theo phien, dang nhap /
# dang ky / quen mat khau theo IP. Vuot -> 429 + loi tieng Viet.
from slowapi.errors import RateLimitExceeded  # noqa: E402
from starlette.middleware.sessions import SessionMiddleware  # noqa: E402

from gioi_han import MUC, khoa_ip, khoa_toan_app, limiter, xu_ly_qua_han  # noqa: E402
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, xu_ly_qua_han)


def _bi_mat_phien():
    """khoa ky cookie phien (chi giu 'state' OAuth): SESSION_SECRET hoac sinh 1 lan, luu canh du lieu app."""
    import secrets as _sc
    x = os.environ.get("SESSION_SECRET")
    if x:
        return x
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "ung_dung",
                     "du_lieu_app", "session_secret.txt")
    try:
        return open(f, encoding="utf-8").read().strip()
    except OSError:
        x = _sc.token_urlsafe(48)
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "w", encoding="utf-8").write(x)
        return x


app.add_middleware(SessionMiddleware, secret_key=_bi_mat_phien(), session_cookie="tb_oauth", max_age=900, same_site="lax",
                   https_only=os.environ.get("COOKIE_SECURE", "0") == "1")


def ph(x_phien):
    try:
        return dv.lay_phien(x_phien)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


# ============================================================================ TAI KHOAN (dang ky / dang nhap / ho so / lich da luu)
COOKIE = "tb_tk"
COOKIE_AN_TOAN = os.environ.get("COOKIE_SECURE", "0") == "1"      # bat khi chay sau HTTPS


def _loi_tk(e):
    return HTTPException(getattr(e, "ma", 400), str(e))


def nguoi(tb_tk: Optional[str] = Cookie(None)):
    return tk.tu_token(tb_tk)


def can_dn(u=Depends(nguoi)):
    if u is None:
        raise HTTPException(401, "Hãy đăng nhập để dùng chức năng này")
    if u["phai_doi_mk"]:
        raise HTTPException(403, "Hãy đổi mật khẩu tạm trước khi tiếp tục")
    return u


def can_qt(u=Depends(can_dn)):
    if u["vai_tro"] != "admin":
        raise HTTPException(403, "Chỉ quản trị viên được dùng chức năng này")
    return u


def _dia_chi(req: Request):
    return (req.client.host if req.client else "") or ""


def _luu_ho_so(p, u):
    """nguoi da dang nhap: ho so so thich cua phien -> tai khoan (mang sang thiet bi khac)."""
    if u and not u["phai_doi_mk"]:
        try:
            tk.luu_ho_so_tk(u["id"], p.hs.sang_dict())
        except Exception:                                       # noqa: BLE001 - khong chan thao tac chinh
            pass


class DangKy(BaseModel):
    email: str = Field(max_length=254)
    ten: str = Field(default="", max_length=60)
    mat_khau: str = Field(max_length=128)


class DangNhap(BaseModel):
    email: str = Field(max_length=254)
    mat_khau: str = Field(max_length=128)


class SuaHoSo(BaseModel):
    ten: str = Field(max_length=60)


class DoiMatKhau(BaseModel):
    mat_khau_cu: str = Field(max_length=128)
    mat_khau_moi: str = Field(max_length=128)


class XoaTaiKhoan(BaseModel):
    mat_khau: str = Field(max_length=128)


class LuuLich(BaseModel):
    ten: str = Field(default="", max_length=80)
    id: Optional[int] = None                     # co id -> ghi de lich da luu (sau khi sua tiep)
    so_thich: List[str] = []
    phien_ban: Optional[int] = Field(default=None, ge=0)   # CUNG SUA: phien ban luc mo lich -> phat hien nguoi khac luu xen


class DoiTenLich(BaseModel):
    ten: str = Field(max_length=80)


class BaoLoi(BaseModel):
    vung: str = Field(max_length=60)
    ten: str = Field(max_length=200)
    ma: Optional[int] = None
    loai: str = Field(pattern="^(gia|gio|vi_tri|khong_ton_tai|khac)$")
    noi_dung: str = Field(default="", max_length=1000)


def _dat_cookie(res: Response, token):
    res.set_cookie(COOKIE, token, max_age=int(tk.HAN_PHIEN.total_seconds()), httponly=True, samesite="lax",
                   secure=COOKIE_AN_TOAN, path="/")


@app.post("/api/tk/dang_ky")
@limiter.limit(MUC["dang_ky"], key_func=khoa_ip)
def tk_dang_ky(d: DangKy, request: Request, res: Response, x_phien: str = Header("")):
    try:
        tk.dang_ky(d.email, d.ten, d.mat_khau)
        token, u = tk.dang_nhap(d.email, d.mat_khau, _dia_chi(request))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    _dat_cookie(res, token)
    if dv.san_sang.is_set() and not dv.loi_khoi_dong:          # giu cac lan chon truoc khi dang ky
        _luu_ho_so(dv.lay_phien(x_phien), u)
    return dict(nguoi_dung=u)


@app.post("/api/tk/dang_nhap")
@limiter.limit(MUC["dang_nhap"], key_func=khoa_ip)
def tk_dang_nhap(d: DangNhap, request: Request, res: Response, x_phien: str = Header("")):
    try:
        token, u = tk.dang_nhap(d.email, d.mat_khau, _dia_chi(request))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    _dat_cookie(res, token)
    if dv.san_sang.is_set() and not dv.loi_khoi_dong:           # ho so tai khoan + ho so phien hien tai
        p = dv.lay_phien(x_phien)
        with p.khoa:
            hs = tk.nap_ho_so_tk(u["id"])
            if hs:
                dv.nap_ho_so_dict(p, hs)
            _luu_ho_so(p, u)
    return dict(nguoi_dung=u)


# ============================================================================ DANG NHAP BANG GOOGLE (Authlib, 22/11/2026)
# Authlib (github.com/authlib/authlib, BSD-3) - OpenID Connect: CHI bat khi co GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET (tao o
# Google Cloud Console, them URI chuyen huong <dia chi app>/api/tk/google/goi_lai). Chi nhan email DA XAC MINH; cookie phien
# (SessionMiddleware) chi giu 'state' chong gia mao trong luc chuyen huong.
def _google_bat():
    return bool(os.environ.get("GOOGLE_CLIENT_ID") and os.environ.get("GOOGLE_CLIENT_SECRET"))


_OAUTH = []


def _oauth():
    if not _OAUTH:
        from authlib.integrations.starlette_client import OAuth
        o = OAuth()
        o.register(name="google", server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
                   client_id=os.environ["GOOGLE_CLIENT_ID"], client_secret=os.environ["GOOGLE_CLIENT_SECRET"],
                   client_kwargs={"scope": "openid email profile"})
        _OAUTH.append(o)
    return _OAUTH[0]


@app.get("/api/tk/google/bat")
def tk_google_bat():
    return dict(bat=_google_bat())


@app.get("/api/tk/google")
@limiter.limit("30/hour", key_func=khoa_ip)
async def tk_google(request: Request):
    if not _google_bat():
        raise HTTPException(404, "Chưa cấu hình đăng nhập bằng Google")
    return await _oauth().google.authorize_redirect(request, str(request.url_for("tk_google_goi_lai")))


@app.get("/api/tk/google/goi_lai")
async def tk_google_goi_lai(request: Request):
    if not _google_bat():
        raise HTTPException(404, "Chưa cấu hình đăng nhập bằng Google")
    try:
        token = await _oauth().google.authorize_access_token(request)
    except Exception:                                          # noqa: BLE001 - state sai / nguoi dung huy / mang loi
        return RedirectResponse("/?dang_nhap=loi", status_code=303)
    info = token.get("userinfo") or {}
    if not info.get("email") or not info.get("email_verified"):
        return RedirectResponse("/?dang_nhap=chua_xac_minh", status_code=303)
    try:
        t, _u = tk.dang_nhap_ngoai(info["email"], info.get("name") or "", _dia_chi(request))
    except tk.LoiTaiKhoan:
        return RedirectResponse("/?dang_nhap=bi_khoa", status_code=303)
    res = RedirectResponse("/tai-khoan/lich", status_code=303)
    _dat_cookie(res, t)
    return res


@app.post("/api/tk/dang_xuat")
def tk_dang_xuat(res: Response, tat_ca: bool = False, tb_tk: Optional[str] = Cookie(None)):
    tk.dang_xuat(tb_tk, tat_ca)
    res.delete_cookie(COOKIE, path="/")
    return dict(ok=True)


class QuenMatKhau(BaseModel):
    email: str = Field(max_length=254)


class DatLaiMatKhau(BaseModel):
    token: str = Field(max_length=100)
    mat_khau_moi: str = Field(max_length=128)


@app.get("/api/tk/email_bat")
def tk_email_bat():
    """giao dien hien 'Quen mat khau? Gui email' chi khi da cau hinh SMTP."""
    return dict(bat=tk.cau_hinh_email() is not None)


@app.post("/api/tk/quen_mat_khau")
@limiter.limit(MUC["quen_mk"], key_func=khoa_ip)
def tk_quen_mat_khau(d: QuenMatKhau, request: Request):
    try:
        tk.quen_mat_khau(d.email, _dia_chi(request), str(request.base_url))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    except Exception:                                           # noqa: BLE001 - loi SMTP: khong lo chi tiet
        raise HTTPException(502, "Không gửi được email lúc này – hãy thử lại sau hoặc liên hệ quản trị viên")
    return dict(thong_bao="Nếu email này đã đăng ký, bạn sẽ nhận được liên kết đặt lại mật khẩu trong vài phút "
                          "(kiểm tra cả thư rác).")


@app.post("/api/tk/dat_lai_mat_khau")
def tk_dat_lai_mat_khau(d: DatLaiMatKhau, req: Request, res: Response):
    """dat mat khau moi bang link trong email -> dang nhap luon."""
    try:
        email = tk.dat_lai_mat_khau(d.token, d.mat_khau_moi)
        token, u = tk.dang_nhap(email, d.mat_khau_moi, _dia_chi(req))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    _dat_cookie(res, token)
    return dict(nguoi_dung=u)


@app.get("/api/tk/toi")
def tk_toi(u=Depends(nguoi)):
    return dict(nguoi_dung=u)


@app.put("/api/tk/toi")
def tk_sua(d: SuaHoSo, u=Depends(can_dn)):
    try:
        return dict(nguoi_dung=tk.sua_ho_so(u["id"], d.ten))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.post("/api/tk/doi_mat_khau")
def tk_doi_mk(d: DoiMatKhau, u=Depends(nguoi), tb_tk: Optional[str] = Cookie(None)):
    if u is None:
        raise HTTPException(401, "Hãy đăng nhập")
    try:
        tk.doi_mat_khau(u["id"], d.mat_khau_cu, d.mat_khau_moi, tb_tk)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(nguoi_dung=tk.tu_token(tb_tk))


@app.get("/api/tk/xuat_du_lieu")
def tk_xuat_du_lieu(u=Depends(can_dn)):
    """tai toan bo du lieu ca nhan (JSON) - quyen truy cap / mang du lieu di cua nguoi dung."""
    import json as _j
    from fastapi.responses import Response
    try:
        d = tk.xuat_du_lieu(u["id"])
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return Response(_j.dumps(d, ensure_ascii=False, indent=1, default=str), media_type="application/json",
                    headers={"Content-Disposition": 'attachment; filename="du_lieu_cua_toi.json"'})


@app.post("/api/tk/xoa")
def tk_xoa(d: XoaTaiKhoan, res: Response, u=Depends(nguoi)):
    """xoa tai khoan + lich da luu + ho so so thich (bao loi da gui giu lai, khong con gan nguoi gui)."""
    if u is None:
        raise HTTPException(401, "Hãy đăng nhập")
    try:
        tk.xoa_tai_khoan(u["id"], d.mat_khau)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    try:                                       # anh nhat ky cua lich / tai khoan vua xoa
        import anh_nhat_ky as _ank
        _ank.don_anh_mo_coi()
    except Exception as e:                     # noqa: BLE001
        print("[anh nhat ky] don loi:", repr(e))
    res.delete_cookie(COOKIE, path="/")
    return dict(ok=True)


@app.delete("/api/tk/ho_so_so_thich")
def tk_xoa_ho_so(x_phien: str = Header(""), u=Depends(can_dn)):
    tk.xoa_ho_so_tk(u["id"])
    if dv.san_sang.is_set() and not dv.loi_khoi_dong:
        p = dv.lay_phien(x_phien)
        with p.khoa:
            p.hs.w = {}
    return dict(ok=True)


# ANH VUNG cho lich da luu / chia se (01/12/2026, web/DESIGN.md): ban chup cu chua co tuyen[].anh -> bo sung khi tra ve
# (cung anh the vung o Kham pha, dv.anh_vung luu dem); may chu chua nap xong / loi -> bo qua (anh la phu).
def _anh_vung_an_toan(ma):
    try:
        return dv.anh_vung(ma) if ma and getattr(dv, "_b0", None) is not None else None
    except Exception:                                                   # noqa: BLE001
        return None


def _them_anh_tuyen(lich):
    for t in (lich or {}).get("tuyen") or []:
        if isinstance(t, dict) and not t.get("anh"):
            t["anh"] = _anh_vung_an_toan(t.get("ma"))
    return lich


@app.get("/api/tk/lich")
def tk_ds_lich(u=Depends(can_dn)):
    ds = tk.ds_lich(u["id"])
    ma_theo_ten = {t: m for m, t in (getattr(dv, "vung", None) or {}).items()}
    for x in ds:                                            # tuyen = "Đà Lạt → Nha Trang" -> anh vung dau tien
        x["anh"] = _anh_vung_an_toan(ma_theo_ten.get(str(x.get("tuyen") or "").split("→")[0].strip()))
    return dict(ds=ds)


@app.post("/api/tk/lich")
def tk_luu_lich(d: LuuLich, x_phien: str = Header(""), u=Depends(can_dn)):
    """luu lich dang xem cua phien vao tai khoan (id -> cap nhat lich da luu)."""
    p = ph(x_phien)
    with p.khoa:
        try:
            tt = dv.trang_thai_lich(p)
            anh = dv.ket_qua(p, d.so_thich)
            i, pb = tk.luu_lich(u["id"], d.ten, tt, anh, d.id, phien_ban=d.phien_ban, ten_nd=u.get("ten") or "")
        except ValueError as e:
            raise HTTPException(getattr(e, "ma", 400), str(e))
    return dict(id=i, phien_ban=pb)


@app.get("/api/tk/lich/{id_lich}")
def tk_xem_lich(id_lich: int, u=Depends(can_dn)):
    """ban chup (chi xem) cua lich da luu."""
    try:
        info, _, anh = tk.lay_lich(u["id"], id_lich)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(thong_tin=info, lich=_them_anh_tuyen(anh))


@app.post("/api/tk/lich/{id_lich}/mo")
def tk_mo_lich(id_lich: int, x_phien: str = Header(""), u=Depends(can_dn)):
    """mo lai lich da luu vao phien -> sua tiep / xuat / che do dang di."""
    try:
        info, tt, anh = tk.lay_lich(u["id"], id_lich)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    if tt is None:
        raise HTTPException(409, "Lịch này lưu từ phiên bản cũ của bộ lập lịch – chỉ xem được, không sửa tiếp được")
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        return dict(thong_tin=info, lich=dv.mo_lai_lich(p, tt))


# ---------------------------------------------------------------- CUNG SUA LICH (03/12/2026, tai_khoan.py)
@app.get("/api/tk/lich/{id_lich}/cung_sua")
def tk_cung_sua(id_lich: int, gon: bool = False, u=Depends(can_dn)):
    """thanh vien, link moi (chi chu), phien ban, lich su luu. gon=true (04/12/2026): chi phien ban + lan luu cuoi - giao
    dien hoi dinh ky (20 giay, chi khi tab dang hien) de bao "nguoi khac vua luu" ngay luc dang sua."""
    try:
        return tk.thong_tin_cung_sua(u["id"], id_lich, n_lich_su=1 if gon else 30)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.post("/api/tk/lich/{id_lich}/cung_sua")
def tk_bat_cung_sua(id_lich: int, doi: bool = False, u=Depends(can_dn)):
    """chu lich tao link moi cung sua (doi=true: thu hoi link cu, tao link moi)."""
    try:
        return dict(ma=tk.bat_moi_sua(u["id"], id_lich, doi=doi))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.delete("/api/tk/lich/{id_lich}/cung_sua")
def tk_tat_cung_sua(id_lich: int, u=Depends(can_dn)):
    try:
        tk.tat_moi_sua(u["id"], id_lich)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(ok=True)


@app.delete("/api/tk/lich/{id_lich}/cung_sua/{id_tv}")
def tk_xoa_thanh_vien(id_lich: int, id_tv: int, u=Depends(can_dn)):
    """chu xoa thanh vien; thanh vien tu roi (id_tv = chinh minh)."""
    try:
        tk.xoa_thanh_vien(u["id"], id_lich, id_tv)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(ok=True)


@app.post("/api/cung_sua/{ma}")
@limiter.limit("20/minute")
def tham_gia_cung_sua(ma: str, request: Request, u=Depends(can_dn)):
    """nguoi da dang nhap mo link moi -> thanh vien cung sua -> id lich."""
    try:
        return dict(id=tk.tham_gia_sua(u["id"], ma))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.get("/api/tk/lich/{id_lich}/du_bao")
def tk_du_bao_lich(id_lich: int, u=Depends(can_dn)):
    """du bao moi khac luc lap lich (ngay trong 7 ngay toi) -> nhac lap lai."""
    try:
        info, tt, anh = tk.lay_lich(u["id"], id_lich)
        dv.cho()
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    kq = tt["kq"] if tt else anh
    return dict(ngay_bd=info.get("ngay_bd"), doi=dv.kiem_du_bao(kq, info.get("ngay_bd")), co_the_lap_lai=tt is not None)


@app.get("/api/tk/canh_bao_du_bao")
def tk_canh_bao_du_bao(u=Depends(can_dn)):
    """moi lich da luu dang / sap dien ra (bat dau tu 30 ngay truoc den 7 ngay toi) co du bao xau / doi."""
    import datetime as _dt
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    hn, ra = _dt.date.today(), []
    for x in tk.ds_lich(u["id"]):
        if not x.get("ngay_bd"):
            continue
        bd = _dt.date.fromisoformat(x["ngay_bd"][:10])
        if not (bd - _dt.timedelta(days=0) <= hn + _dt.timedelta(days=7) and bd + _dt.timedelta(days=int(x.get("so_ngay") or 1)) > hn):
            continue
        try:
            info, tt, anh = tk.lay_lich(u["id"], x["id"])
        except tk.LoiTaiKhoan:
            continue
        doi = dv.kiem_du_bao(tt["kq"] if tt else anh, x["ngay_bd"])
        if doi:
            ra.append(dict(id=x["id"], ten=x.get("ten"), ngay_bd=x["ngay_bd"], doi=doi))
    return dict(ds=ra)


@app.post("/api/tk/lich/{id_lich}/lap_lai_du_bao")
def tk_lap_lai_du_bao(id_lich: int, x_phien: str = Header(""), u=Depends(can_dn)):
    try:
        info, tt, anh = tk.lay_lich(u["id"], id_lich)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    if tt is None:
        raise HTTPException(409, "Lịch này lưu từ phiên bản cũ của bộ lập lịch – không lập lại được")
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        lich, doi = dv.lap_lai_theo_du_bao(p, tt)
    return dict(thong_tin=info, lich=lich, ngay_doi=doi)


@app.patch("/api/tk/lich/{id_lich}")
def tk_doi_ten_lich(id_lich: int, d: DoiTenLich, u=Depends(can_dn)):
    try:
        tk.doi_ten_lich(u["id"], id_lich, d.ten)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(ok=True)


@app.delete("/api/tk/lich/{id_lich}")
def tk_xoa_lich(id_lich: int, u=Depends(can_dn)):
    try:
        tk.xoa_lich(u["id"], id_lich)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    try:                                       # anh nhat ky cua lich / tai khoan vua xoa
        import anh_nhat_ky as _ank
        _ank.don_anh_mo_coi()
    except Exception as e:                     # noqa: BLE001
        print("[anh nhat ky] don loi:", repr(e))
    return dict(ok=True)


@app.post("/api/tk/bao_loi")
def tk_bao_loi(d: BaoLoi, u=Depends(can_dn)):
    """nguoi dung bao gia / gio / vi tri sai cua mot dia diem -> hang doi cua quan tri vien."""
    try:
        i = tk.gui_bao_loi(u["id"], d.vung, d.ten, d.ma, d.loai, d.noi_dung)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(id=i)


@app.get("/api/tk/bao_loi")
def tk_ds_bao_loi(u=Depends(can_dn)):
    return dict(ds=tk.ds_bao_loi_cua(u["id"]))


# ============================================================================ QUAN TRI
class QtSuaNguoiDung(BaseModel):
    vai_tro: Optional[str] = Field(default=None, pattern="^(user|admin)$")
    khoa: Optional[bool] = None
    ten: Optional[str] = Field(default=None, max_length=60)


class QtXuLyBao(BaseModel):
    trang_thai: str = Field(pattern="^(cho|da_sua|bo_qua)$")
    phan_hoi: str = Field(default="", max_length=1000)


class QtSuaDiaDiem(BaseModel):
    vung: str = Field(max_length=60)
    ten: str = Field(max_length=200)
    truong: str = Field(pattern="^(gia_ve|mo_dong|phut|an|loai_bo|hien_lai)$")
    gia_tri: str = Field(default="", max_length=40)
    ly_do: str = Field(default="", max_length=300)
    id_bao: Optional[int] = None                 # sua tu mot bao loi -> danh dau bao loi da sua


@app.get("/api/qt/tong_quan")
def qt_tong_quan(u=Depends(can_qt)):
    out = dict(tai_khoan=tk.qt_thong_ke_tai_khoan(), tien_ich=ti.thong_ke_tien_ich())
    try:
        out["hanh_vi"] = dv.thong_ke_hanh_vi()
    except Exception as e:                                      # noqa: BLE001
        out["hanh_vi"] = dict(loi=str(e))
    out["may_chu"] = dict(san_sang=dv.san_sang.is_set() and not dv.loi_khoi_dong, so_phien=len(dv.phien),
                          so_dia_diem=len(dv._b0.dd) if dv._b0 is not None else None,
                          so_vung=len(dv.vung) if getattr(dv, "vung", None) else None)
    try:                                                        # 02/12/2026: token Groq, bo nho cau tra loi, danh gia
        import tro_ly_so_lieu as SL
        out["tro_ly"] = SL.thong_ke()
        import tro_ly_ai as TLA
        ds_ = TLA.nha_cung_cap()
        out["tro_ly"]["co_khoa"] = bool(ds_[0]["khoa"])
        out["tro_ly"]["nha_cung_cap"] = [dict(ten=x["ten"], mo_hinh=x["mo_hinh"], vai=x["vai"]) for x in ds_]
        import tro_ly_phan_hoi as PH
        out["tro_ly"]["phan_hoi"] = PH.thong_ke()
    except Exception as e:                                      # noqa: BLE001
        out["tro_ly"] = dict(loi=str(e))
    return out


@app.get("/api/qt/hanh_vi")
def qt_hanh_vi(ngay: int = 30, vung: str = "", u=Depends(can_qt)):
    """PHAN TICH HANH VI KHACH HANG (phan_tich_hanh_vi.py): so lieu gop tu nhat ky an danh cua phien da dong y ghi -
    pheu su dung, xu huong theo ngay, gio cao diem, vung, ho so chuyen di, hieu qua tim kiem, hieu cau, tro ly AI.
    ngay: so ngay gan nhat (0 = toan bo); vung: chi xet phien quan tam vung nay ("" = tat ca). Kem chi so ky truoc va
    nhan dinh tu dong."""
    return _phan_tich_hanh_vi(ngay, vung)


def _thong_tin_mo_hinh():
    """mo hinh goi y app: thong tin tep cau hinh + phien ban may chu DANG CHAY (khac nhau -> can khoi dong lai)."""
    try:
        from mo_hinh_hanh_vi_toan_quoc import thong_tin_ban_app
        out = thong_tin_ban_app()
    except Exception:                                                   # noqa: BLE001 - thong tin phu cho quan tri
        out = {}
    out["dang_chay"] = getattr(getattr(getattr(dv, "_b0", None), "hv", None), "phien_ban", None) or ""
    return out


def _phan_tich_hanh_vi(ngay, vung):
    from ghi_hanh_vi import _ket_noi
    import phan_tich_hanh_vi as ptv
    with _ket_noi() as c:
        return ptv.phan_tich(c, ngay=max(0, min(int(ngay), 3650)), ten_vung=dict(getattr(dv, "vung", None) or {}),
                             vung=vung.strip()[:60] or None, mo_hinh=_thong_tin_mo_hinh())


@app.get("/api/qt/nguoi_dung")
def qt_nguoi_dung(q: str = "", vai_tro: str = "", trang: int = 1, u=Depends(can_qt)):
    return tk.qt_ds_nguoi_dung(q.strip()[:100], vai_tro, max(1, trang))


@app.patch("/api/qt/nguoi_dung/{id_nd}")
def qt_sua_nguoi_dung(id_nd: int, d: QtSuaNguoiDung, u=Depends(can_qt)):
    try:
        return dict(nguoi_dung=tk.qt_sua_nguoi_dung(u["id"], id_nd, d.vai_tro, d.khoa, d.ten))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.post("/api/qt/nguoi_dung/{id_nd}/dat_lai_mat_khau")
def qt_dat_lai_mk(id_nd: int, u=Depends(can_qt)):
    try:
        return dict(mat_khau_tam=tk.qt_dat_lai_mat_khau(u["id"], id_nd))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.delete("/api/qt/nguoi_dung/{id_nd}")
def qt_xoa_nguoi_dung(id_nd: int, u=Depends(can_qt)):
    try:
        tk.qt_xoa_nguoi_dung(u["id"], id_nd)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    try:                                       # anh nhat ky cua lich / tai khoan vua xoa
        import anh_nhat_ky as _ank
        _ank.don_anh_mo_coi()
    except Exception as e:                     # noqa: BLE001
        print("[anh nhat ky] don loi:", repr(e))
    return dict(ok=True)


@app.get("/api/qt/bao_loi")
def qt_bao_loi(trang_thai: str = "cho", vung: str = "", trang: int = 1, u=Depends(can_qt)):
    return tk.qt_ds_bao_loi(trang_thai, vung, max(1, trang))


@app.patch("/api/qt/bao_loi/{id_bao}")
def qt_xu_ly_bao(id_bao: int, d: QtXuLyBao, u=Depends(can_qt)):
    try:
        tk.qt_xu_ly_bao_loi(u["id"], id_bao, d.trang_thai, d.phan_hoi)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(ok=True)


@app.get("/api/qt/vung")
def qt_vung(u=Depends(can_qt)):
    try:
        return dict(ds=dv.ds_vung())
    except RuntimeError as e:
        raise HTTPException(503, str(e))


@app.get("/api/qt/dia_diem")
def qt_dia_diem(vung: str, q: str = "", chi: str = "", trang: int = 1, u=Depends(can_qt)):
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    if vung not in dv.vung:
        raise HTTPException(404, "Không có vùng này")
    out = dv.dia_diem_qt(vung, q[:80], chi, max(1, trang))
    sua = {}
    for s in tk.ds_sua_hieu_luc(vung):
        sua.setdefault(s["ten"], []).append(dict(id=s["id"], truong=s["truong"], gia_tri=s["gia_tri"], ly_do=s["ly_do"],
                                                 t=s["t"], email_qt=s["email_qt"]))
    for x in out["ds"]:
        x["sua"] = sua.get(x["ten"], [])
    return out


@app.post("/api/qt/dia_diem")
def qt_sua_dia_diem(d: QtSuaDiaDiem, u=Depends(can_qt)):
    """sua gia ve / gio mo cua / thoi luong, an khoi lich tu xep, loai khoi goi y, hien lai. Ap NGAY cho lich lap sau
    do; luu tai_khoan.db -> ap lai moi lan khoi dong (de len du lieu goc, khong sua tep CSV cua quy trinh du lieu)."""
    try:
        cu = dv.sua_dia_diem(d.vung, d.ten, d.truong, d.gia_tri.strip(), d.ly_do.strip())
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    i = tk.qt_them_sua(u["id"], d.vung, d.ten, d.truong, d.gia_tri.strip(), cu, d.ly_do.strip())
    if d.id_bao:
        try:
            tk.qt_xu_ly_bao_loi(u["id"], d.id_bao, "da_sua", f"Đã sửa: {d.truong} = {d.gia_tri}".strip(" ="))
        except tk.LoiTaiKhoan:
            pass
    return dict(id=i)


@app.delete("/api/qt/dia_diem/sua/{id_sua}")
def qt_huy_sua(id_sua: int, u=Depends(can_qt)):
    try:
        r = tk.qt_huy_sua(u["id"], id_sua)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.huy_sua_dia_diem(r["vung"], r["ten"], r["gia_tri_cu"])
    return dict(ok=True)


class QtGiaMua(BaseModel):
    vung: str = Field(max_length=60)
    ten: str = Field(max_length=200)
    tu_ngay: str = Field(max_length=10)
    den_ngay: str = Field(max_length=10)
    loai_ngay: str = Field(default="tat_ca", pattern="^(tat_ca|ngay_thuong|cuoi_tuan|le)$")
    gia: float
    gia_tre: Optional[float] = None
    gia_qt: Optional[float] = None
    nguon: str = Field(max_length=500)
    ghi_chu: str = Field(default="", max_length=300)
    ngay_kiem_tra: str = Field(default="", max_length=10)


@app.get("/api/qt/gia_mua")
def qt_ds_gia_mua(vung: str, ten: str, u=Depends(can_qt)):
    return dict(ds=tk.ds_gia_mua(vung, ten))


@app.post("/api/qt/gia_mua")
def qt_them_gia_mua(d: QtGiaMua, u=Depends(can_qt)):
    """them 1 khoang gia ve (theo mua / cuoi tuan / ngay le) co nguon -> ap ngay cho lich lap sau (theo ngay di)."""
    try:
        if not dv.co_dia_diem(d.vung, d.ten):
            raise HTTPException(404, "Không có địa điểm này")
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        i = tk.qt_them_gia_mua(u["id"], d.model_dump())
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.dat_gia_mua(d.vung, d.ten, tk.ds_gia_mua(d.vung, d.ten))
    return dict(id=i)


@app.delete("/api/qt/gia_mua/{id_gia}")
def qt_huy_gia_mua(id_gia: int, u=Depends(can_qt)):
    try:
        r = tk.qt_huy_gia_mua(u["id"], id_gia)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.dat_gia_mua(r["vung"], r["ten"], tk.ds_gia_mua(r["vung"], r["ten"]))
    return dict(ok=True)


@app.get("/api/qt/gia_can_kiem_tra")
def qt_gia_can_kiem_tra(vung: str = "", trang_thai: str = "", han_ngay: int = 180, trang: int = 1,
                        u=Depends(can_qt)):
    """diem co gia uoc luong / qua han kiem tra / bang gia mua da het han (gia_ve_mua.ds_can_kiem_tra). Chi danh dau."""
    import datetime as _dt
    sua_gia = {}
    for s_ in tk.ds_sua_hieu_luc():
        if s_["truong"] == "gia_ve":
            sua_gia[(s_["vung"], s_["ten"])] = _dt.date.fromisoformat(s_["t"][:10])
    try:
        kq = dv.gia_can_kiem_tra(sua_gia, tk.ds_gia_mua(), max(1, min(han_ngay, 3650)), vung or None, trang_thai or None)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    moi_trang, trang = 50, max(1, trang)
    return dict(dem=kq["dem"], tong=len(kq["ds"]), trang=trang, moi_trang=moi_trang,
                ds=kq["ds"][(trang - 1) * moi_trang:trang * moi_trang])


# ---------------------------------------------------------------- thong bao cho nguoi dung
class QtThongBao(BaseModel):
    noi_dung: str = Field(min_length=5, max_length=500)
    muc: str = Field(default="thong_tin", pattern="^(thong_tin|canh_bao)$")
    vung: Optional[str] = Field(default=None, max_length=60)
    tu_ngay: Optional[str] = Field(default=None, max_length=10)
    den_ngay: Optional[str] = Field(default=None, max_length=10)


@app.get("/api/thong_bao")
def thong_bao():
    """thong bao dang hien (moi nguoi, khong can dang nhap) - kem ten vung de giao dien hien."""
    ds = tk.ds_thong_bao(True)
    for x in ds:
        x["ten_vung"] = dv.vung.get(x["vung"], x["vung"]) if x["vung"] and hasattr(dv, "vung") else None
    return dict(ds=ds)


@app.get("/api/qt/thong_bao")
def qt_ds_thong_bao(u=Depends(can_qt)):
    return dict(ds=tk.ds_thong_bao(False))


@app.post("/api/qt/thong_bao")
def qt_them_thong_bao(d: QtThongBao, u=Depends(can_qt)):
    if d.vung and hasattr(dv, "vung") and d.vung not in dv.vung:
        raise HTTPException(404, "Không có vùng này")
    try:
        return dict(id=tk.qt_them_thong_bao(u["id"], d.noi_dung, d.muc, d.vung, d.tu_ngay, d.den_ngay))
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)


@app.delete("/api/qt/thong_bao/{id_tb}")
def qt_go_thong_bao(id_tb: int, u=Depends(can_qt)):
    try:
        tk.qt_an_thong_bao(u["id"], id_tb)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(ok=True)


# ---------------------------------------------------------------- dia diem moi do quan tri them
class QtDiaDiemMoi(BaseModel):
    vung: str = Field(max_length=60)
    ten: str = Field(max_length=120)
    nhom: str = Field(max_length=60)
    lat: float
    lon: float
    phut: float
    mo: str = Field(max_length=5)
    dong: str = Field(max_length=5)
    nghi: List[str] = Field(default_factory=list, max_length=7)
    gia_ve: float
    mo_ta: str = Field(default="", max_length=500)
    nguon: str = Field(max_length=500)
    muc_noi_tieng: str = Field(default="vua", pattern="^(it|vua|noi_tieng)$")


@app.get("/api/qt/dia_diem_moi")
def qt_ds_dia_diem_moi(u=Depends(can_qt)):
    from lap_lich_vn import NHOM
    da_nap = getattr(dv, "id_them_da_nap", set())
    ds = tk.ds_dia_diem_them(chi_hieu_luc=False)
    for x in ds:
        x["trang_thai"] = ("da_go" if not x["con_hieu_luc"] else "dang_dung" if x["id"] in da_nap else "cho_nap")
    b = dv._b0
    if b is not None:                                   # vector dang dung: ma hoa bang mo hinh / trung binh cung loai
        nguon = {(r["vung"], r["ten"]): r.get("vec_nguon") for r in b.dd if r.get("qt_them")}
        for x in ds:
            x["vec_nguon"] = nguon.get((x["vung"], x["ten"]))
    return dict(ds=ds, nhom=NHOM, nap_lai=dv.trang_thai_nap_lai(),
                cho_nap=sum(x["trang_thai"] == "cho_nap" for x in ds),
                cho_go=sum(not x["con_hieu_luc"] and x["id"] in da_nap for x in ds))


@app.get("/api/qt/dia_diem_moi/goi_y")
def qt_goi_y_dia_diem_moi(vung: str, nhom: str = "", lat: Optional[float] = None, lon: Optional[float] = None,
                          u=Depends(can_qt)):
    try:
        return dv.goi_y_dia_diem_moi(vung, nhom, lat, lon)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(404, str(e))


@app.post("/api/qt/dia_diem_moi")
def qt_them_dia_diem_moi(d: QtDiaDiemMoi, u=Depends(can_qt)):
    """luu dia diem moi (bat buoc nguon) -> vao lich sau khi bam 'Nap lai du lieu' hoac khoi dong lai may chu."""
    from lap_lich_vn import NHOM
    try:
        x = tk.kiem_dia_diem_moi(d.model_dump(), NHOM)
        dv.kiem_dia_diem_moi(x)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(400, str(e))
    vec = dv.ma_hoa_tai_lieu(dv._tai_lieu_dd(x))
    try:
        i = tk.qt_them_dia_diem(u["id"], x, vec)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    return dict(id=i, co_vec=vec is not None)


@app.delete("/api/qt/dia_diem_moi/{id_dd}")
def qt_go_dia_diem_moi(id_dd: int, u=Depends(can_qt)):
    try:
        r = tk.qt_go_dia_diem(u["id"], id_dd)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.go_dia_diem_moi(r)
    return dict(ok=True)


@app.post("/api/qt/nap_lai")
def qt_nap_lai(u=Depends(can_qt)):
    """nap lai du lieu (dia diem moi / da go) o luong nen, khong tat may chu; trang thai: GET /api/qt/dia_diem_moi."""
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    with _khoa_nap_lai:
        if dv.trang_thai_nap_lai().get("dang_nap"):
            raise HTTPException(409, "Đang nạp lại dữ liệu – chờ xong")
        dv._nap_lai = dict(dang_nap=True)
    threading.Thread(target=dv.nap_lai, daemon=True).start()
    with tk.ket_noi() as c:
        tk.ghi_nhat_ky(c, u["id"], "nap_lai_du_lieu", "bộ lập lịch")
    return dict(ok=True)


_khoa_nap_lai = threading.Lock()


# ---------------------------------------------------------------- chuyen lien vung co nguon
class QtChuyenLienVung(BaseModel):
    tu_vung: str = Field(max_length=60)
    den_vung: str = Field(max_length=60)
    phuong_tien: str = Field(pattern="^(may_bay|tau_hoa|xe_khach|tau_thuy)$")
    hang: str = Field(default="", max_length=80)
    gio_di: str = Field(default="", max_length=5)
    thoi_luong: float
    gia: float
    ngay_chay: List[str] = Field(default_factory=list, max_length=7)
    nguon: str = Field(max_length=500)
    ngay_kiem_tra: str = Field(default="", max_length=10)
    hai_chieu: bool = False


@app.get("/api/qt/lien_vung")
def qt_ds_lien_vung(u=Depends(can_qt)):
    return dict(ds=tk.ds_chuyen_lien_vung())


@app.post("/api/qt/lien_vung")
def qt_them_lien_vung(d: QtChuyenLienVung, u=Depends(can_qt)):
    try:
        x = tk.kiem_chuyen_lien_vung(d.model_dump())
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    if x["tu_vung"] not in dv.vung or x["den_vung"] not in dv.vung:
        raise HTTPException(400, "Không có vùng này")
    ids = tk.qt_them_chuyen_lien_vung(u["id"], x, d.hai_chieu)
    dv.dat_lien_vung(tk.ds_chuyen_lien_vung())
    return dict(ids=ids)


@app.delete("/api/qt/lien_vung/{id_c}")
def qt_go_lien_vung(id_c: int, u=Depends(can_qt)):
    try:
        tk.qt_go_chuyen_lien_vung(u["id"], id_c)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.dat_lien_vung(tk.ds_chuyen_lien_vung())
    return dict(ok=True)


# ---------------------------------------------------------------- sao luu / khoi phuc tai_khoan.db
class QtKhoiPhuc(BaseModel):
    xac_nhan: str = Field(max_length=80)                 # phai go lai dung ten ban sao luu


@app.get("/api/qt/sao_luu")
def qt_ds_sao_luu(u=Depends(can_qt)):
    return dict(ds=tk.ds_sao_luu(), giu=tk.SO_BAN_GIU)


@app.post("/api/qt/sao_luu")
def qt_sao_luu(u=Depends(can_qt)):
    return dict(ten=tk.sao_luu(u["id"], "thu_cong"))


@app.get("/api/qt/sao_luu/{ten}")
def qt_tai_sao_luu(ten: str, u=Depends(can_qt)):
    try:
        f = tk.tep_sao_luu(ten)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    with tk.ket_noi() as c:
        tk.ghi_nhat_ky(c, u["id"], "tai_sao_luu", ten)
    return FileResponse(f, media_type="application/vnd.sqlite3", filename=ten)


@app.post("/api/qt/sao_luu/{ten}/khoi_phuc")
def qt_khoi_phuc(ten: str, d: QtKhoiPhuc, u=Depends(can_qt)):
    """GHI DE toan bo CSDL tai khoan bang ban sao luu (tu sao luu ban hien tai truoc) -> nap lai bo lap lich de ap chinh
    sua dia diem / gia / chi phi / dia diem them cua ban duoc khoi phuc."""
    if d.xac_nhan != ten:
        raise HTTPException(400, "Gõ lại đúng tên bản sao lưu để xác nhận")
    try:
        kq = tk.khoi_phuc(u["id"], ten)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    if dv.san_sang.is_set() and not dv.loi_khoi_dong:
        with _khoa_nap_lai:
            if not dv.trang_thai_nap_lai().get("dang_nap"):
                dv._nap_lai = dict(dang_nap=True)
                threading.Thread(target=dv.nap_lai, daemon=True).start()
    return kq


# ---------------------------------------------------------------- chat luong goi y + du lieu theo vung
@app.get("/api/qt/chat_luong")
def qt_chat_luong(u=Depends(can_qt)):
    try:
        import datetime as _dt
        sua_gia = {(s_["vung"], s_["ten"]): _dt.date.fromisoformat(s_["t"][:10])
                   for s_ in tk.ds_sua_hieu_luc() if s_["truong"] == "gia_ve"}
        gia = dv.gia_can_kiem_tra(sua_gia, tk.ds_gia_mua())
        gia_dem = {}
        for x in gia["ds"]:
            if x["trang_thai"] == "qua_han" or x.get("gia_mua_het_han") or                     (x["trang_thai"] == "chua_co_nguon" and x.get("gia_ve", 0) > 0):
                gia_dem[x["vung"]] = gia_dem.get(x["vung"], 0) + 1
        return dv.chat_luong(tk.dem_bao_loi_cho_theo_vung(), gia_dem)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


# ---------------------------------------------------------------- nghi van du lieu (tu kiem tra)
class QtBoQuaNghiVan(BaseModel):
    vung: str = Field(max_length=60)
    ten: str = Field(max_length=200)
    luat: str = Field(pattern="^(luu_tru|kinh_doanh|xa_vung|trung|gio)$")
    ghi_chu: str = Field(default="", max_length=300)


@app.get("/api/qt/nghi_van")
def qt_nghi_van(vung: str = "", luat: str = "", gom_an: bool = False, u=Depends(can_qt)):
    try:
        ds = dv.nghi_van(tk.ds_bo_qua_nghi_van())
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    dem = {}
    for x in ds:
        if gom_an or not x["an"]:
            dem[x["luat"]] = dem.get(x["luat"], 0) + 1
    ds = [x for x in ds if (gom_an or not x["an"]) and (not vung or x["vung"] == vung) and (not luat or x["luat"] == luat)]
    return dict(ds=ds[:300], tong=len(ds), dem=dem)


@app.post("/api/qt/nghi_van/bo_qua")
def qt_bo_qua_nghi_van(d: QtBoQuaNghiVan, u=Depends(can_qt)):
    tk.qt_bo_qua_nghi_van(u["id"], d.vung, d.ten, d.luat, d.ghi_chu)
    return dict(ok=True)


# ---------------------------------------------------------------- chi phi theo vung (khach san / an uong / taxi)
class QtChiPhi(BaseModel):
    vung: str = Field(max_length=60)
    truong: str = Field(max_length=20)
    gia_tri: float
    ly_do: str = Field(max_length=300)


@app.get("/api/qt/chi_phi")
def qt_chi_phi(vung: str, u=Depends(can_qt)):
    try:
        kq = dv.chi_phi_vung(vung)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(404, str(e))
    kq["sua"] = tk.ds_sua_chi_phi(vung)
    return kq


@app.post("/api/qt/chi_phi")
def qt_sua_chi_phi(d: QtChiPhi, u=Depends(can_qt)):
    try:
        cu = dv.chi_phi_vung(d.vung)
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    except ValueError as e:
        raise HTTPException(404, str(e))
    hien = {x["truong"]: x["hien"] for x in cu["gia"]}
    try:
        i = tk.qt_sua_chi_phi(u["id"], d.vung, d.truong, d.gia_tri, hien.get(d.truong), d.ly_do)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    dv.dat_chi_phi(d.vung, d.truong, d.gia_tri)
    return dict(id=i)


@app.delete("/api/qt/chi_phi/{id_sua}")
def qt_huy_chi_phi(id_sua: int, u=Depends(can_qt)):
    try:
        r = tk.qt_huy_chi_phi(u["id"], id_sua)
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    goc = {x["truong"]: x["goc"] for x in dv.chi_phi_vung(r["vung"])["gia"]}
    dv.dat_chi_phi(r["vung"], r["truong"], goc[r["truong"]])        # ve gia goc cua du lieu
    return dict(ok=True)


@app.get("/api/qt/nhat_ky")
def qt_nhat_ky(trang: int = 1, u=Depends(can_qt)):
    return tk.qt_nhat_ky(max(1, trang))


@app.get("/api/qt/xuat/{bang}")
def qt_xuat(bang: str, ngay: int = 30, vung: str = "", u=Depends(can_qt)):
    """tai CSV: nguoi_dung (khong co mat khau) | bao_loi | khao_sat (an danh) | hanh_vi (bao cao phan tich hanh vi gop
    theo ngay / vung - cung so lieu the "Hanh vi khach hang")."""
    import csv
    import io
    if bang == "nguoi_dung":
        rows = tk.qt_ds_nguoi_dung(moi_trang=100000)["ds"]
    elif bang == "bao_loi":
        rows = tk.qt_ds_bao_loi("", moi_trang=100000)["ds"]
    elif bang == "hanh_vi":
        import phan_tich_hanh_vi as ptv
        rows = ptv.bang_phang(_phan_tich_hanh_vi(ngay, vung))
    elif bang == "khao_sat":
        from ghi_hanh_vi import _ket_noi
        with _ket_noi() as c:
            cur = c.execute("SELECT k.* FROM khao_sat k JOIN phien p USING (ma_phien) WHERE p.dong_y = 1")
            ten_cot = [x[0] for x in cur.description]
            rows = [dict(zip(ten_cot, r)) for r in cur.fetchall()]
    else:
        raise HTTPException(404, "Không có bảng này")
    f = io.StringIO()
    if rows:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with tk.ket_noi() as c:
        tk.ghi_nhat_ky(c, u["id"], "xuat_du_lieu", bang, so_dong=len(rows))
    return Response(("﻿" + f.getvalue()).encode("utf-8"), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{bang}.csv"'})


# ============================================================================ TIEN ICH CHUYEN DI (tham khao TripAdvisor,
# Wanderlog, Splitwise, PackPoint, TripIt): chi tiet + danh gia dia diem, yeu thich, chia se, chi tieu, hanh ly, dat cho
class VietDanhGia(BaseModel):
    sao: int = Field(ge=1, le=5)
    noi_dung: str = Field(default="", max_length=2000)


class YeuThich(BaseModel):
    co: bool


class ChiaSe(BaseModel):
    bat: bool


class ThanhVien(BaseModel):
    ds: List[str] = Field(min_length=1, max_length=20)


class ChiTieu(BaseModel):
    ngay: str = Field(default="", max_length=10)
    hang_muc: str = Field(pattern="^(luu_tru|an_uong|ve|di_chuyen|mua_sam|khac)$")
    mo_ta: str = Field(default="", max_length=200)
    so_tien: float = Field(gt=0, le=1_000_000_000)
    nguoi_tra: str = Field(max_length=30)
    chia_cho: List[str] = Field(default=[], max_length=20)


class HanhLy(BaseModel):
    nhom: str = Field(default="Khác", max_length=40)
    ten: str = Field(max_length=100)


class SuaHanhLy(BaseModel):
    xong: bool


class DatCho(BaseModel):
    loai: str = Field(pattern="^(bay|tau|xe|khach_san|tour|thue_xe|ghi_chu)$")
    ten: str = Field(max_length=120)
    ma_dat_cho: str = Field(default="", max_length=40)
    bat_dau: str = Field(default="", max_length=16)
    ket_thuc: str = Field(default="", max_length=16)
    dia_chi: str = Field(default="", max_length=200)
    ghi_chu: str = Field(default="", max_length=2000)
    so_tien: Optional[float] = Field(default=None, ge=0, le=1_000_000_000)


def _goi_ti(viec):
    try:
        return viec()
    except tk.LoiTaiKhoan as e:
        raise _loi_tk(e)
    except ValueError as e:
        raise HTTPException(400, str(e))


def _ma_dia_diem(ma):
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    if not 0 <= ma < len(dv._b0.dd):
        raise HTTPException(404, "Không có địa điểm này")
    d = dv._b0.dd[ma]
    return d["vung"], d["ten"]


@app.get("/api/dia_diem/{ma}")
def dia_diem_chi_tiet(ma: int, so_thich: str = "", u=Depends(nguoi)):
    """trang chi tiet dia diem: thong tin, gio, gia, nguon, danh gia cua nguoi dung, nguoi den day cung di, gan day."""
    vung, ten = _ma_dia_diem(ma)
    out = _goi_ti(lambda: dv.chi_tiet_dia_diem(ma, [t for t in so_thich.split("|") if t]))
    out["danh_gia"] = ti.tom_tat_danh_gia(vung, ten, u["id"] if u else None)
    return out


@app.post("/api/dia_diem/{ma}/danh_gia")
def dia_diem_danh_gia(ma: int, d: VietDanhGia, u=Depends(can_dn)):
    vung, ten = _ma_dia_diem(ma)
    _goi_ti(lambda: ti.viet_danh_gia(u["id"], vung, ten, d.sao, d.noi_dung))
    return ti.tom_tat_danh_gia(vung, ten, u["id"])


@app.delete("/api/dia_diem/{ma}/danh_gia")
def dia_diem_xoa_danh_gia(ma: int, u=Depends(can_dn)):
    vung, ten = _ma_dia_diem(ma)
    ti.xoa_danh_gia_cua(u["id"], vung, ten)
    return ti.tom_tat_danh_gia(vung, ten, u["id"])


@app.post("/api/dia_diem/{ma}/yeu_thich")
def dia_diem_yeu_thich(ma: int, d: YeuThich, u=Depends(can_dn)):
    vung, ten = _ma_dia_diem(ma)
    _goi_ti(lambda: ti.dat_yeu_thich(u["id"], vung, ten, d.co))
    return dict(yeu_thich=d.co)


@app.get("/api/tk/yeu_thich")
def tk_yeu_thich(u=Depends(can_dn)):
    """danh sach yeu thich -> the dia diem (bo qua diem khong con trong danh muc)."""
    ds = ti.ds_yeu_thich(u["id"])
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    vt = {(r["vung"], r["ten"]): k for k, r in enumerate(dv._b0.dd)}
    dg = ti.tom_tat_nhieu([(x["vung"], x["ten"]) for x in ds])
    out = []
    for x in ds:
        k = vt.get((x["vung"], x["ten"]))
        if k is None:
            out.append(dict(ten=x["ten"], vung=x["vung"], ten_vung=dv.vung.get(x["vung"], x["vung"]), con=False))
            continue
        the = dv.the_dia_diem(k, [])
        the.update(con=True, t=x["t"], danh_gia=dg.get((x["vung"], x["ten"])))
        out.append(the)
    return dict(ds=out)


@app.get("/api/tk/lich/{id_lich}/tien_ich")
def tk_tien_ich(id_lich: int, u=Depends(can_dn)):
    return dict(_goi_ti(lambda: ti.thong_tin_chuyen(u["id"], id_lich)), khan_cap=ti.KHAN_CAP, loai_dat=ti.LOAI_DAT)


@app.post("/api/tk/lich/{id_lich}/chia_se")
def tk_chia_se(id_lich: int, d: ChiaSe, u=Depends(can_dn)):
    return dict(ma_chia_se=_goi_ti(lambda: ti.bat_chia_se(u["id"], id_lich, d.bat)))


@app.post("/api/tk/lich/{id_lich}/chia_se/doi")
def tk_doi_chia_se(id_lich: int, u=Depends(can_dn)):
    return dict(ma_chia_se=_goi_ti(lambda: ti.doi_ma_chia_se(u["id"], id_lich)))


@app.get("/api/chia_se/{ma}")
def chia_se_xem(ma: str, k: str = ""):
    """trang chi xem cua lich duoc chia se (KHONG can dang nhap; khong lo email, chi tieu, dat cho cua chu lich).
    k = ma trinh duyet cua nguoi xem -> phieu binh chon cua ho."""
    r = _goi_ti(lambda: ti.lay_chia_se(ma))
    import json as _json
    return dict(ten=r["ten"], nguoi_chia_se=(r["ten_nd"] or "").split(" ")[-1], t_sua=r["t_sua"],
                lich=_them_anh_tuyen(_json.loads(r["anh_chup"])), binh_chon=ti.tong_binh_chon(r["id"], k[:40] or None),
                ngay_de_xuat=ti.tong_ngay(r["id"], k[:40] or None))


class BinhChon(BaseModel):
    ma_khach: str = Field(max_length=40)
    ten: str = Field(max_length=60)
    ten_dd: str = Field(max_length=200)
    phieu: int = Field(ge=-1, le=1)


@app.post("/api/chia_se/{ma}/binh_chon")
def chia_se_binh_chon(ma: str, d: BinhChon):
    return _goi_ti(lambda: ti.binh_chon(ma, d.ma_khach, d.ten, d.ten_dd, d.phieu))


@app.get("/api/tk/lich/{id_lich}/binh_chon")
def tk_binh_chon(id_lich: int, u=Depends(can_dn)):
    return _goi_ti(lambda: ti.binh_chon_cua_lich(u["id"], id_lich))


@app.post("/api/chia_se/{ma}/sao_chep")
def chia_se_sao_chep(ma: str, u=Depends(can_dn)):
    return dict(id=_goi_ti(lambda: ti.sao_chep_chia_se(u["id"], ma)))


@app.get("/api/tk/lich/{id_lich}/chi_tieu")
def tk_chi_tieu(id_lich: int, u=Depends(can_dn)):
    return _goi_ti(lambda: ti.so_chi_tieu(u["id"], id_lich))


@app.put("/api/tk/lich/{id_lich}/thanh_vien")
def tk_thanh_vien(id_lich: int, d: ThanhVien, u=Depends(can_dn)):
    _goi_ti(lambda: ti.dat_thanh_vien(u["id"], id_lich, d.ds))
    return ti.so_chi_tieu(u["id"], id_lich)


@app.post("/api/tk/lich/{id_lich}/chi_tieu")
def tk_them_chi_tieu(id_lich: int, d: ChiTieu, id: Optional[int] = None, u=Depends(can_dn)):
    _goi_ti(lambda: ti.them_chi_tieu(u["id"], id_lich, d.ngay, d.hang_muc, d.mo_ta, d.so_tien, d.nguoi_tra, d.chia_cho, id))
    return ti.so_chi_tieu(u["id"], id_lich)


@app.delete("/api/tk/lich/{id_lich}/chi_tieu/{id_ct}")
def tk_xoa_chi_tieu(id_lich: int, id_ct: int, u=Depends(can_dn)):
    _goi_ti(lambda: ti.xoa_chi_tieu(u["id"], id_lich, id_ct))
    return ti.so_chi_tieu(u["id"], id_lich)


@app.get("/api/tk/lich/{id_lich}/hanh_ly")
def tk_hanh_ly(id_lich: int, u=Depends(can_dn)):
    """lan dau mo -> tu tao danh sach goi y theo chuyen."""
    ds = _goi_ti(lambda: ti.ds_hanh_ly(u["id"], id_lich))
    if not ds:
        _, tt, anh = tk.lay_lich(u["id"], id_lich)
        ti.them_hanh_ly_goi_y(u["id"], id_lich, _goi_ti(lambda: dv.goi_y_hanh_ly(tt, anh)))
        ds = ti.ds_hanh_ly(u["id"], id_lich)
    return dict(ds=ds)


@app.post("/api/tk/lich/{id_lich}/hanh_ly/goi_y")
def tk_hanh_ly_goi_y(id_lich: int, u=Depends(can_dn)):
    _, tt, anh = _goi_ti(lambda: tk.lay_lich(u["id"], id_lich))
    n = ti.them_hanh_ly_goi_y(u["id"], id_lich, _goi_ti(lambda: dv.goi_y_hanh_ly(tt, anh)))
    return dict(them=n, ds=ti.ds_hanh_ly(u["id"], id_lich))


@app.post("/api/tk/lich/{id_lich}/hanh_ly")
def tk_them_hanh_ly(id_lich: int, d: HanhLy, u=Depends(can_dn)):
    _goi_ti(lambda: ti.them_hanh_ly(u["id"], id_lich, d.nhom, d.ten))
    return dict(ds=ti.ds_hanh_ly(u["id"], id_lich))


@app.patch("/api/tk/lich/{id_lich}/hanh_ly/{id_hl}")
def tk_sua_hanh_ly(id_lich: int, id_hl: int, d: SuaHanhLy, u=Depends(can_dn)):
    _goi_ti(lambda: ti.sua_hanh_ly(u["id"], id_lich, id_hl, xong=d.xong))
    return dict(ok=True)


@app.delete("/api/tk/lich/{id_lich}/hanh_ly/{id_hl}")
def tk_xoa_hanh_ly(id_lich: int, id_hl: int, u=Depends(can_dn)):
    _goi_ti(lambda: ti.sua_hanh_ly(u["id"], id_lich, id_hl, xoa=True))
    return dict(ds=ti.ds_hanh_ly(u["id"], id_lich))


@app.get("/api/tk/lich/{id_lich}/dat_cho")
def tk_dat_cho(id_lich: int, u=Depends(can_dn)):
    return dict(ds=_goi_ti(lambda: ti.ds_dat_cho(u["id"], id_lich)))


@app.post("/api/tk/lich/{id_lich}/dat_cho")
def tk_luu_dat_cho(id_lich: int, d: DatCho, id: Optional[int] = None, u=Depends(can_dn)):
    _goi_ti(lambda: ti.luu_dat_cho(u["id"], id_lich, d.model_dump(), id))
    return dict(ds=ti.ds_dat_cho(u["id"], id_lich))


@app.delete("/api/tk/lich/{id_lich}/dat_cho/{id_dc}")
def tk_xoa_dat_cho(id_lich: int, id_dc: int, u=Depends(can_dn)):
    _goi_ti(lambda: ti.xoa_dat_cho(u["id"], id_lich, id_dc))
    return dict(ds=ti.ds_dat_cho(u["id"], id_lich))


# ================================================================== TINH NANG MOI 22/11/2026 (Wanderlog / Polarsteps / TripIt)
class GhiChu(BaseModel):
    ngay: int = Field(default=0, ge=0, le=60)                  # 0 = ghi chu chung cua chuyen
    ten_dd: str = Field(default="", max_length=200)
    noi_dung: str = Field(max_length=4000)
    cam_xuc: str = Field(default="", max_length=8)


def _ghi_chu_kem_anh(id_nd, id_lich):
    """danh sach ghi chu + anh cua tung ghi chu (25/11/2026, anh_nhat_ky.py)."""
    import anh_nhat_ky as ANK
    ds = _goi_ti(lambda: ti.ds_ghi_chu(id_nd, id_lich))
    anh = ANK.anh_theo_ghi_chu(id_lich)
    for x in ds:
        x["anh"] = anh.get(x["id"], [])
    return dict(ds=ds, cam_xuc=list(ti.CAM_XUC), toi_da_anh=ANK.TOI_DA_MOI_GHI_CHU)


@app.get("/api/tk/lich/{id_lich}/ghi_chu")
def tk_ghi_chu(id_lich: int, u=Depends(can_dn)):
    """📝 nhat ky chuyen di (ghi chu theo ngay / diem + cam xuc + anh)."""
    return _ghi_chu_kem_anh(u["id"], id_lich)


@app.post("/api/tk/lich/{id_lich}/ghi_chu")
def tk_luu_ghi_chu(id_lich: int, d: GhiChu, id: Optional[int] = None, u=Depends(can_dn)):
    _goi_ti(lambda: ti.luu_ghi_chu(u["id"], id_lich, d.ngay, d.ten_dd, d.noi_dung, d.cam_xuc, id))
    return _ghi_chu_kem_anh(u["id"], id_lich)


@app.delete("/api/tk/lich/{id_lich}/ghi_chu/{id_gc}")
def tk_xoa_ghi_chu(id_lich: int, id_gc: int, u=Depends(can_dn)):
    import anh_nhat_ky as ANK
    with ANK.ket_noi():                                        # tao bang anh_ghi_chu truoc khi xoa (cascade dung)
        pass
    _goi_ti(lambda: ti.xoa_ghi_chu(u["id"], id_lich, id_gc))
    ANK.don_anh_mo_coi()
    return _ghi_chu_kem_anh(u["id"], id_lich)


@app.post("/api/tk/lich/{id_lich}/ghi_chu/{id_gc}/anh")
@limiter.limit("30/minute")
async def tk_them_anh(id_lich: int, id_gc: int, request: Request, u=Depends(can_dn)):
    """📸 them anh vao ghi chu nhat ky: ma hoa lai JPEG, BO METADATA (GPS / thiet bi), chi chu lich xem."""
    import anh_nhat_ky as ANK
    from starlette.concurrency import run_in_threadpool
    du = await _doc_than(request, ANK.TOI_DA_BYTE)
    await run_in_threadpool(lambda: _goi_ti(lambda: ANK.them_anh(u["id"], id_lich, id_gc, du)))
    return _ghi_chu_kem_anh(u["id"], id_lich)


@app.get("/api/tk/anh_nhat_ky/{ma}")
def tk_xem_anh(ma: str, u=Depends(can_dn)):
    import anh_nhat_ky as ANK
    p = _goi_ti(lambda: ANK.duong_dan(u["id"], ma))
    return FileResponse(p, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400",
                                                             "X-Content-Type-Options": "nosniff"})


@app.delete("/api/tk/anh_nhat_ky/{ma}")
def tk_xoa_anh(ma: str, u=Depends(can_dn)):
    import anh_nhat_ky as ANK
    _goi_ti(lambda: ANK.xoa_anh(u["id"], ma))
    return dict(ok=True)


@app.get("/api/tk/lich/{id_lich}/san_sang")
def tk_san_sang(id_lich: int, u=Depends(can_dn)):
    """✅ san sang cho chuyen di: dem nguoc + viec can lam + du bao cac ngay dau (neu trong tam du bao)."""
    import datetime as _dt
    r = _goi_ti(lambda: ti.san_sang(u["id"], id_lich))
    r["du_bao"] = []
    if r["ngay_bd"] and r["con_ngay"] is not None and -r["so_ngay"] < r["con_ngay"] <= 14:
        try:
            import thoi_tiet
            _, _, anh = tk.lay_lich(u["id"], id_lich)
            bd = _dt.date.fromisoformat(r["ngay_bd"])
            for i, n in enumerate((anh.get("ngay") or [])[:5]):
                ng = bd + _dt.timedelta(days=i)
                if ng < _dt.date.today() or not n.get("vung"):
                    continue
                x = thoi_tiet.ngay_du_bao(n["vung"], ng.isoformat())
                if x:
                    r["du_bao"].append(dict(ngay=ng.isoformat(), ten_vung=n.get("ten_vung"), mo_ta=x.get("mo_ta"),
                                            tmin=x.get("tmin"), tmax=x.get("tmax"), p_mua=x.get("p_mua"),
                                            nang_nong=x.get("nang_nong"), bien_dong=x.get("bien_dong")))
        except Exception as e:                                     # noqa: BLE001 - du bao la thong tin phu
            print("[san_sang] du bao loi:", repr(e))
    return r


@app.get("/api/tk/hanh_trinh")
def tk_hanh_trinh(tat_ca: bool = False, u=Depends(can_dn)):
    """📊 hanh trinh cua toi: thong ke + huy hieu + ban do tu cac lich da luu (hanh_trinh.py)."""
    import hanh_trinh as HT
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    return HT.hanh_trinh(dv, u["id"], tat_ca=tat_ca)


class LapTuYeuThich(BaseModel):
    vung: str = Field(max_length=60)
    so_ngay: Optional[int] = Field(default=None, ge=1, le=10)
    so_nguoi: int = Field(default=2, ge=1, le=10)
    ngay_bd: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    ngan_sach: Optional[float] = Field(default=None, ge=100_000, le=2_000_000_000)


@app.post("/api/tk/yeu_thich/lap_lich")
@limiter.limit(MUC["lap"])
def tk_lap_tu_yeu_thich(d: LapTuYeuThich, request: Request, x_phien: str = Header(""), u=Depends(can_dn)):
    """⭐ lap lich tu cac diem yeu thich cua 1 vung (diem bat buoc) -> hien o trang chinh nhu lich lap bang mot cau."""
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    vt = {(r["vung"], r["ten"]): k for k, r in enumerate(dv._b0.dd)}
    ks = [vt[(x["vung"], x["ten"])] for x in ti.ds_yeu_thich(u["id"]) if x["vung"] == d.vung and (x["vung"], x["ten"]) in vt]
    if not ks:
        raise HTTPException(400, "Chưa có điểm yêu thích nào còn trong danh mục của vùng này")
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            return dv.lap_tu_yeu_thich(p, d.vung, ks, d.so_ngay, d.so_nguoi, d.ngay_bd, d.ngan_sach)
        except ValueError as e:
            raise HTTPException(400, str(e))


class GanToi(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    loai: str = Field(default="tat_ca", pattern="^(tat_ca|tham_quan|an_uong|cho_o|thiet_yeu)$")
    bk: float = Field(default=2.0, ge=0.3, le=30)


@app.post("/api/gan_toi")
@limiter.limit("30/minute")
def api_gan_toi(d: GanToi, request: Request):
    """📍 GAN TOI: dia diem / quan an / cho o quanh vi tri hien tai (du lieu co san tren may). Vi tri gui bang POST (khong
    nam trong URL -> khong vao nhat ky truy cap), KHONG luu, KHONG ghi nhat ky hanh vi."""
    import gan_toi as GT
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        return GT.gan_toi(dv, d.lat, d.lon, d.loai, d.bk)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/ty_gia")
@limiter.limit("60/minute")
def api_ty_gia(request: Request):
    """💱 ty gia tham khao VND -> ngoai te (ExchangeRate-API ban mo, luu dem 12 gio; ty_gia.py)."""
    import ty_gia as TG
    return TG.ty_gia()


# ================================================================== DOT 3 (23/11/2026): thoi diem di, di dau gan nha
@app.get("/api/thang_nen_di")
@limiter.limit("60/minute")
def api_thang_nen_di(request: Request, vung: str):
    """🗓️ 12 thang cua 1 vung: khi hau that (ERA5 2015-2024) + ngay le chinh thuc -> hop / luu y / khong hop (thoi_diem_di.py)."""
    import thoi_diem_di as TD
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        return TD.thang_nen_di(dv, vung)
    except ValueError as e:
        raise HTTPException(404, str(e))


class DiDauGan(BaseModel):
    tu: str = Field(min_length=1, max_length=60)              # ma vung | "tinh:<ma>" | ten tinh / vung
    so_ngay: int = Field(default=2, ge=1, le=7)
    so_nguoi: int = Field(default=2, ge=1, le=10)
    ngan_sach: Optional[float] = Field(default=None, ge=100_000, le=2_000_000_000)
    ngay_bd: Optional[str] = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    gio_toi_da: Optional[float] = Field(default=None, ge=1, le=24)


@app.post("/api/di_dau_gan")
@limiter.limit("20/minute")
def api_di_dau_gan(d: DiDauGan, request: Request):
    """🚗 di dau gan nha / cuoi tuan: vung trong X gio di duong tu noi o, uoc chi phi, hop thoi tiet thang di."""
    import thoi_diem_di as TD
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        return TD.di_dau_gan(dv, d.tu, d.so_ngay, d.so_nguoi, d.ngan_sach, d.ngay_bd, d.gio_toi_da)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ================================================================== DOT 4 (24/11/2026): GPX/KML, .ics, nhac dat cho, binh chon
# ngay, di ngay - tham khao AdventureLog / TREK / wanderer (GitHub), TripIt, TravelSpend, WhenAvailable, Google Maps
async def _doc_than(request, toi_da):
    try:
        if int(request.headers.get("content-length") or 0) > toi_da:
            raise HTTPException(413, f"Tệp quá lớn (tối đa {toi_da // 1024} KB)")
    except ValueError:
        raise HTTPException(400, "Độ dài dữ liệu không hợp lệ")
    du = await request.body()
    if len(du) > toi_da:
        raise HTTPException(413, f"Tệp quá lớn (tối đa {toi_da // 1024} KB)")
    return du


@app.post("/api/nhap_diem")
@limiter.limit("10/minute")
async def api_nhap_diem(request: Request, ten: str = ""):
    """📥 tep GPX / KML / KMZ (vd danh sach Google My Maps) -> diem khop voi danh muc app. Tep KHONG luu."""
    import tep_ban_do as TBD
    from starlette.concurrency import run_in_threadpool
    du = await _doc_than(request, TBD.TOI_DA_BYTE)
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        ds = TBD.doc_diem(du, ten[:200])
    except TBD.LoiTep as e:
        raise HTTPException(400, str(e))
    return await run_in_threadpool(TBD.khop, dv, ds)


class YeuThichNhieu(BaseModel):
    ma: List[int] = Field(max_length=200)


@app.post("/api/tk/yeu_thich/nhieu")
def tk_yeu_thich_nhieu(d: YeuThichNhieu, u=Depends(can_dn)):
    """luu nhieu diem vao Yeu thich mot lan (sau khi nhap tep GPX / KML)."""
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    n = 0
    for k in dict.fromkeys(d.ma):
        if 0 <= k < len(dv._b0.dd):
            r = dv._b0.dd[k]
            _goi_ti(lambda: ti.dat_yeu_thich(u["id"], r["vung"], r["ten"], True))
            n += 1
    return dict(da_luu=n)


@app.post("/api/tk/lich/{id_lich}/dat_cho/nhap_ics")
@limiter.limit("20/minute")
async def tk_nhap_ics(id_lich: int, request: Request, u=Depends(can_dn)):
    """📥 tep .ics (xac nhan ve may bay / khach san...) -> BAN NHAP dat cho de nguoi dung chon luu. Tep KHONG luu."""
    import nhap_ics as NI
    _goi_ti(lambda: ti.ds_dat_cho(u["id"], id_lich))              # kiem quyen so huu lich
    du = await _doc_than(request, NI.TOI_DA_BYTE)
    try:
        return dict(ds=NI.doc_ics(du))
    except NI.LoiIcs as e:
        raise HTTPException(400, str(e))


class NgayDeXuat(BaseModel):
    ds: List[str] = Field(max_length=6)


@app.get("/api/tk/lich/{id_lich}/ngay_de_xuat")
def tk_ngay_de_xuat(id_lich: int, u=Depends(can_dn)):
    return dict(ds=_goi_ti(lambda: ti.ngay_cua_lich(u["id"], id_lich)))


@app.put("/api/tk/lich/{id_lich}/ngay_de_xuat")
def tk_dat_ngay_de_xuat(id_lich: int, d: NgayDeXuat, u=Depends(can_dn)):
    return dict(ds=_goi_ti(lambda: ti.dat_ngay_de_xuat(u["id"], id_lich, d.ds)))


class BinhChonNgay(BaseModel):
    ma_khach: str = Field(max_length=40)
    ten: str = Field(max_length=60)
    ngay: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    co: int = Field(ge=-1, le=1)


@app.post("/api/chia_se/{ma}/binh_chon_ngay")
@limiter.limit("60/minute")
def chia_se_binh_chon_ngay(ma: str, d: BinhChonNgay, request: Request):
    return dict(ds=_goi_ti(lambda: ti.binh_chon_ngay(ma, d.ma_khach, d.ten, d.ngay, d.co)))


# ================================================================== DOT 5 (25/11/2026): tim nhanh, so sanh vung, chi tieu nhanh
@app.get("/api/tim_nhanh")
@limiter.limit("120/minute")
def api_tim_nhanh(request: Request, q: str = ""):
    """🔎 tim nhanh toan app (vung + dia diem moi vung), cho o tim Ctrl+K / "/"."""
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    return dv.tim_nhanh(q[:80])


@app.get("/api/so_sanh_vung")
@limiter.limit("30/minute")
def api_so_sanh_vung(request: Request, vung: str, thang: Optional[int] = None, tu: str = ""):
    """⚖️ so sanh 2-3 vung canh nhau: chi phi, thoi tiet thang, mua hop, diem theo nhom, (tu noi di) thoi gian di."""
    import thoi_diem_di as TD
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    if thang is not None and not 1 <= thang <= 12:
        raise HTTPException(422, "Tháng 1–12")
    try:
        return TD.so_sanh_vung(dv, [v.strip() for v in vung.split(",")][:3], thang, tu[:60] or None)
    except ValueError as e:
        raise HTTPException(400, str(e))


# ============================================================================ TIM VE XE / TAU / MAY BAY (04/12/2026)
def _ve(f):
    import tim_ve as TV
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        return f(TV)
    except TV.LoiTimVe as e:
        raise HTTPException(e.ma, str(e))


@app.get("/api/tim_ve")
@limiter.limit("30/minute")
def api_tim_ve(request: Request, tu: str, den: str, ngay: str, so_nguoi: int = 1, ngay_ve: str = ""):
    """🎫 tim ve giua 2 vung: dau moi (san bay / ga), gia co nguon + uoc luong cua app, duong dan sang trang dat ve.
    App KHONG ban ve."""
    return _ve(lambda TV: TV.tim(dv, tu[:40], den[:40], ngay[:10], so_nguoi, ngay_ve[:10] or None))


@app.get("/api/tim_ve/web")
@limiter.limit("10/minute")
def api_tim_ve_web(request: Request, tu: str, den: str, loai: str):
    """gia ve tren web (Tavily, luu dem) - trich doan chua kiem chung."""
    return _ve(lambda TV: TV.tra_web(dv, tu[:40], den[:40], loai[:12]))


@app.get("/api/tim_ve/may_bay")
@limiter.limit("6/minute")
def api_tim_ve_may_bay(request: Request, di: str, den: str, ngay: str):
    """gia may bay HIEN TAI (Google Flights qua SerpApi) - chi khi may chu dat SERPAPI_KEY; 1 nguoi, mot chieu."""
    return _ve(lambda TV: TV.gia_may_bay(di[:3], den[:3], ngay[:10]))


@app.get("/api/tim_ve/trang_thai")
def api_tim_ve_trang_thai():
    """co bat gia may bay hien tai khong + so luot con trong thang (khong tra khoa)."""
    import tim_ve as TV
    return TV.trang_thai()


class ChiTieuNhanh(BaseModel):
    cau: str = Field(min_length=1, max_length=200)
    luu: bool = False


@app.post("/api/tk/lich/{id_lich}/chi_tieu/nhanh")
def tk_chi_tieu_nhanh(id_lich: int, d: ChiTieuNhanh, u=Depends(can_dn)):
    """✍️ ghi chi tieu bang 1 cau ("bún bò 90k Lan trả") -> ban nhap; luu=True -> luu luon va tra so chi tieu."""
    import json as _json
    import chi_tieu_nhanh as CTN
    tv = _goi_ti(lambda: ti.thanh_vien(u["id"], id_lich))
    _, _, anh = _goi_ti(lambda: tk.lay_lich(u["id"], id_lich))
    try:
        x = CTN.hieu_chi_tieu(d.cau, tv, anh.get("ngay_bat_dau"), len(anh.get("ngay") or []) or None)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not d.luu:
        return dict(ban_nhap=x)
    _goi_ti(lambda: ti.them_chi_tieu(u["id"], id_lich, x["ngay"], x["hang_muc"], x["mo_ta"], x["so_tien"], x["nguoi_tra"],
                                     x["chia_cho"]))
    return dict(ban_nhap=x, so=ti.so_chi_tieu(u["id"], id_lich))


class DiNgay(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    gio: float = Field(default=3, ge=1, le=8)
    che_do: str = Field(default="di_bo", pattern="^(di_bo|xe)$")


@app.post("/api/di_ngay")
@limiter.limit("20/minute")
def api_di_ngay(d: DiNgay, request: Request):
    """⚡ ke hoach vai gio toi tu vi tri hien tai (vi tri gui bang POST, khong luu, khong ghi nhat ky)."""
    import gan_toi as GT
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        return GT.ke_hoach_ngay(dv, d.lat, d.lon, d.gio, d.che_do)
    except ValueError as e:
        raise HTTPException(400, str(e))


class DiTiep(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    da_di: list[int] = Field(default_factory=list, max_length=30)
    che_do: str = Field(default="di_bo", pattern="^(di_bo|xe)$")


@app.post("/api/nhan_dien_anh")
@limiter.limit("20/minute")
async def api_nhan_dien_anh(request: Request):
    """📷 DAY LA DAU? (03/12/2026, nhan_dien_anh.py): anh nguoi dung chon / chup -> diem app khop nhat (EXIF GPS + CLIP so
    voi anh Commons cua diem). Anh CHI xu ly trong bo nho, KHONG luu, khong ghi nhat ky. Gioi han 8 MB."""
    import nhan_dien_anh as ND
    form = await request.form()
    f = form.get("anh")
    if f is None or not hasattr(f, "read"):
        raise HTTPException(400, "Thiếu ảnh")
    du_lieu = await f.read(8 * 1024 * 1024 + 1)
    if len(du_lieu) > 8 * 1024 * 1024:
        raise HTTPException(413, "Ảnh lớn hơn 8 MB")
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        from PIL import Image
        Image.open(__import__("io").BytesIO(du_lieu)).verify()
    except Exception:                                                   # noqa: BLE001
        raise HTTPException(400, "Tệp không phải ảnh") from None
    import asyncio
    return await asyncio.to_thread(ND.nhan_dien, dv, du_lieu)


@app.post("/api/di_tiep")
@limiter.limit("30/minute")
def api_di_tiep(d: DiTiep, request: Request, x_phien: str = Header("")):
    """🧭 DI TIEP DAU? (01/12/2026): goi y diem ke tiep tu cho dang dung bang mo hinh goi y diem tiep theo (gan_toi.di_tiep).
    Vi tri gui bang POST, KHONG luu. da_di = diem nguoi dung danh dau "da den" hom nay (luu tren trinh duyet).
    Nhat ky (chi khi DONG Y): so goi y, cach xep, phien ban mo hinh - KHONG toa do, KHONG ten diem."""
    import uuid
    import gan_toi as GT
    try:
        dv.cho()
    except RuntimeError as e:
        raise HTTPException(503, str(e))
    try:
        kq = GT.di_tiep(dv, d.lat, d.lon, d.da_di, d.che_do)
    except ValueError as e:
        raise HTTPException(400, str(e))
    if x_phien:
        p = ph(x_phien)
        kq["ma_goi_y"] = uuid.uuid4().hex[:12]
        p.ss["di_tiep"] = dict(ma=kq["ma_goi_y"], ds=[x["ma"] for x in kq["ds"]], nguon_xep=kq["nguon_xep"],
                               mo_hinh=kq["mo_hinh"])
        p.nk.ghi("hien_di_tiep", so=len(kq["ds"]), nguon_xep=kq["nguon_xep"], mo_hinh=kq["mo_hinh"],
                 ma_goi_y=kq["ma_goi_y"], co_dang_o=kq["dang_o"] is not None, so_da_di=len(kq["da_di"]), che_do=d.che_do)
    return kq


class ChonDiTiep(BaseModel):
    ma_goi_y: str = Field(max_length=20)
    ma: int = Field(ge=0)
    kieu: str = Field(default="chi_duong", pattern="^(chi_duong|da_den|chi_tiet)$")


@app.post("/api/ghi/chon_di_tiep")
def ghi_chon_di_tiep(d: ChonDiTiep, x_phien: str = Header("")):
    """nguoi dung chon mot goi y "Di tiep dau?" (chi duong / da den / xem chi tiet) -> ghi HANG cua goi y (chi khi DONG Y)
    de do hieu qua mo hinh tren nguoi dung that (MRR thuc te theo phien ban). Chi nhan dung lan goi y gan nhat cua
    phien + diem co trong danh sach do; khong ghi ten diem, khong ghi vi tri."""
    p = ph(x_phien)
    g = p.ss.get("di_tiep") or {}
    if g.get("ma") != d.ma_goi_y or d.ma not in g.get("ds", []):
        return dict(ok=False)
    hang = g["ds"].index(d.ma) + 1
    p.nk.ghi("chon_di_tiep", hang=hang, so=len(g["ds"]), nguon_xep=g["nguon_xep"], mo_hinh=g["mo_hinh"],
             ma_goi_y=g["ma"], kieu=d.kieu)
    return dict(ok=True, hang=hang)


class QtAnDanhGia(BaseModel):
    an: bool


@app.get("/api/qt/danh_gia")
def qt_danh_gia(an: str = "", q: str = "", trang: int = 1, u=Depends(can_qt)):
    return ti.qt_ds_danh_gia(an, q.strip()[:100], max(1, trang))


@app.patch("/api/qt/danh_gia/{id_dg}")
def qt_an_danh_gia(id_dg: int, d: QtAnDanhGia, u=Depends(can_qt)):
    _goi_ti(lambda: ti.qt_an_danh_gia(u["id"], id_dg, d.an))
    return dict(ok=True)


@app.delete("/api/qt/danh_gia/{id_dg}")
def qt_xoa_danh_gia(id_dg: int, u=Depends(can_qt)):
    _goi_ti(lambda: ti.qt_xoa_danh_gia(u["id"], id_dg))
    return dict(ok=True)


# ============================================================================ mo hinh du lieu vao
class Tim(BaseModel):
    cau: str
    thang: Optional[int] = None


class GoiYVung(BaseModel):
    thang: int
    kieu: Optional[str] = None
    so_thich: List[str] = []
    da_xem: List[str] = []


class DiemVung(BaseModel):
    vung: str
    so_thich: List[str] = []
    da_chon: List[int] = []
    them_vung: List[str] = []
    thang: int
    kieu: Optional[str] = None


class ChonDiem(BaseModel):
    ma: int
    chon: bool


class UocTinh(BaseModel):
    tuyen: List[str]
    so_ngay: int
    so_nguoi: int
    ngan_sach: float
    hang: str = "3sao"
    an: str = "trung_binh"
    noi_di: str = Field(default="", max_length=40)


class LapLich(BaseModel):
    tuyen: List[str]
    so_ngay: int = Field(ge=1, le=14)
    so_nguoi: int = Field(ge=1, le=10)
    ngan_sach: float = Field(gt=0)
    ngay_bd: str
    so_thich: List[str] = []
    bat_buoc: List[int] = []
    hang: str = "3sao"
    an: str = "trung_binh"
    phuong_tien: str = "taxi"
    it_di_chuyen: bool = False                   # "di thong tha, it di chuyen" -> gom cum diem gan nhau theo ngay
    noi_di: str = Field(default="", max_length=40)   # ma vung NOI DI (tinh chang di + ve vao ngan sach); "" = khong tinh
    muc: str = Field(default="", pattern="^(|tiet_kiem|vua|thoai_mai)$")        # muc chi tieu chon nhanh (chi ghi nhat ky)
    sua_nhanh: str = Field(default="", pattern="^(|ngan_sach|hang|so_ngay)$")   # nut sua nhanh vua bam (chi ghi nhat ky)


class SuaHieuCau(BaseModel):                     # chip "Ung dung hieu la" da duoc nguoi dung sua
    tuyen: Optional[List[str]] = Field(default=None, max_length=6)
    so_ngay: Optional[int] = Field(default=None, ge=1, le=14)
    so_nguoi: Optional[int] = Field(default=None, ge=1, le=10)
    ngan_sach_tong: Optional[float] = Field(default=None, gt=0)
    so_thich: Optional[List[str]] = None
    khong_thich: Optional[List[str]] = None
    nhip: Optional[str] = None
    it_di_chuyen: Optional[bool] = None
    noi_di: Optional[str] = Field(default=None, max_length=40)   # "" = bo noi di; None = giu cach app hieu
    hang_ks: Optional[str] = Field(default=None, max_length=10)  # tiet_kiem / 3sao / 4_5sao
    muc_an: Optional[str] = Field(default=None, pattern="^(tiet_kiem|trung_binh|cao)$")   # nut sua nhanh "an binh dan"
    sua_nhanh: Optional[str] = Field(default=None, pattern="^(ngan_sach|hang|so_ngay)$")  # lan lap nay do nut sua nhanh
    muc: Optional[str] = Field(default=None, pattern="^(tiet_kiem|vua|thoai_mai)$")       # bam muc chi tieu goi y


class MotCau(BaseModel):
    cau: str
    ngay_bd: str
    moi_nguoi: Optional[bool] = None
    sua: Optional[SuaHieuCau] = None


class HanhDong(BaseModel):
    loai: str                                  # giu | doi | bo | them
    ma: int
    i_ngay: int = 0
    so_thich: List[str] = []
    # them vuot ngan sach (07/12/2026): lan dau khong gui -> may chu tra 'xac_nhan' 2 phuong an; nguoi dung chon -> gui lai
    chon: Optional[str] = Field(None, pattern="^(xep_lai|ha_muc|vuot)$")


class HoanTac(BaseModel):
    so_thich: List[str] = []


class SapXep(BaseModel):                         # keo tha: [[ma diem theo thu tu] cho tung ngay]
    ngay: List[List[int]] = Field(max_length=30)
    so_thich: List[str] = []


class Chot(BaseModel):
    sao: Optional[int] = Field(default=None, ge=1, le=5)


class DongY(BaseModel):
    dong_y: bool


class SoSanhTao(BaseModel):
    vung: str
    so_ngay: int = Field(ge=1, le=7)
    so_nguoi: int = Field(ge=1, le=10)
    ngan_sach: float = Field(gt=0)
    ngay_bd: str
    so_thich: List[str] = []
    hang: str = "3sao"
    an: str = "trung_binh"
    phuong_tien: str = "taxi"
    kieu: str = Field(default="mo_hinh", pattern="^(mo_hinh|ca_nhan)$")
    thich_ma: List[int] = Field(default=[], max_length=30)      # thu nghiem ca nhan hoa: dia diem danh dau thich
    che_ma: List[int] = Field(default=[], max_length=30)        # ... va khong thich


class KhaoSat(BaseModel):
    sus: List[int] = Field(min_length=10, max_length=10)        # 10 cau SUS, moi cau 1-5
    hai_long: int = Field(ge=1, le=5)
    hop_so_thich: int = Field(ge=1, le=5)
    hop_ngan_sach: int = Field(ge=1, le=5)
    se_dung: int = Field(ge=1, le=5)
    cau_mong_muon: str = Field(default="", max_length=2000)
    gop_y: str = Field(default="", max_length=2000)


class LapLaiHomNay(BaseModel):                   # che do trong chuyen
    i_ngay: int = Field(ge=0, le=20)
    gio: str = Field(pattern=r"^\d{1,2}:\d{2}$")
    da_xong: List[int] = Field(default=[], max_length=20)
    ly_do: str = Field(default="tre", pattern="^(tre|mua|met)$")
    so_thich: List[str] = []


class SoSanhChon(BaseModel):
    ma: str
    chon: int = Field(ge=0, le=2)                 # 1 | 2 = lich o vi tri do; 0 = nhu nhau
    diem_1: int = Field(ge=1, le=5)
    diem_2: int = Field(ge=1, le=5)
    ly_do: str = Field(default="", max_length=1000)


# ============================================================================ API
@app.get("/api/tro_ly/nha_cung_cap")
def tro_ly_nha_cung_cap():
    """(04/12/2026) ten nha cung cap / mo hinh cua tro ly AI (de giao dien + trang quyen rieng tu ghi dung noi nhan du
    lieu chat). KHONG tra khoa API."""
    import tro_ly_ai as TLA
    ds_ = TLA.nha_cung_cap()
    return dict(co_khoa=bool(ds_[0]["khoa"]), chinh=dict(ten=ds_[0]["ten"], mo_hinh=ds_[0]["mo_hinh"]),
                du_phong=dict(ten=ds_[1]["ten"], mo_hinh=ds_[1]["mo_hinh"]) if len(ds_) > 1 else None)


@app.get("/api/trang_thai")
def trang_thai():
    san = dv.san_sang.is_set() and not dv.loi_khoi_dong
    return dict(san_sang=san, loi=dv.loi_khoi_dong, hieu_nghia=dv._may_chu_chay() if san else False)


@app.get("/api/khoi_tao")
def khoi_tao():
    try:
        return dv.khoi_tao()
    except RuntimeError as e:
        raise HTTPException(503, str(e))


@app.post("/api/dong_y")
def dong_y(d: DongY, x_phien: str = Header("")):
    p = ph(x_phien)
    p.nk.dat_dong_y(d.dong_y)
    return dict(dong_y=p.nk.bat)


class ChonVungTim(BaseModel):
    cau: str = Field(max_length=300)
    vung: str = Field(max_length=60)
    hang: int = Field(ge=1, le=20)
    nguon: str = Field(default="tim", pattern="^(tim|mua_bao)$")


@app.post("/api/ghi/chon_vung_tim")
def ghi_chon_vung_tim(d: ChonVungTim, x_phien: str = Header("")):
    """NHAN cau tim -> vung nguoi dung chon (chi ghi khi DONG Y): de chon lai cau hinh tim vung tren cau nguoi dung that
    (train/huong2_cosine/nhan_cau_nguoi_dung.py). Chi nhan cau KHOP lan tim gan nhat cua phien (khong ghi cau tu do)."""
    p = ph(x_phien)
    kq = p.ss.get("kp_kq") or {}
    if d.vung not in dv.vung or kq.get("cau") != d.cau:
        return dict(ok=False)
    p.nk.ghi("chon_vung_tim", cau=d.cau, vung=d.vung, hang=d.hang, nguon=d.nguon, ds_vung=kq.get("ds_vung", []))
    return dict(ok=True)


class SuaBangCau(BaseModel):
    cau: str = Field(max_length=300)
    ap_dung: bool = False


@app.post("/api/sua_bang_cau")
@limiter.limit(MUC["lap"])
def sua_bang_cau(d: SuaBangCau, request: Request, x_phien: str = Header("")):
    """chinh lich dang xem bang cau noi: ap_dung=false -> 'App hieu la...'; true -> thuc hien."""
    if not d.cau.strip():
        raise HTTPException(400, "Câu trống")
    p = ph(x_phien)
    try:
        with p.khoa, dv.khoa_lap:
            return dv.sua_bang_cau(p, d.cau.strip(), d.ap_dung)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/tim")
@limiter.limit(MUC["lap"])
def tim(d: Tim, request: Request, x_phien: str = Header("")):
    if not d.cau.strip():
        raise HTTPException(400, "Câu tìm kiếm trống")
    return dv.tim(ph(x_phien), d.cau.strip(), d.thang)


@app.post("/api/goi_y_vung")
def goi_y_vung(d: GoiYVung, x_phien: str = Header("")):
    return dv.goi_y_vung(ph(x_phien), d.thang, d.kieu, d.so_thich, d.da_xem)


@app.post("/api/dia_diem_vung")
def dia_diem_vung(d: DiemVung, x_phien: str = Header("")):
    p = ph(x_phien)
    if d.vung not in dv.b.cp.index:
        raise HTTPException(404, "Không có vùng này")
    return dv.dia_diem_vung(p, d.vung, d.so_thich, d.da_chon, d.them_vung, d.thang, d.kieu)


@app.post("/api/chon_diem")
def chon_diem(d: ChonDiem, x_phien: str = Header(""), u=Depends(nguoi)):
    p = ph(x_phien)
    with p.khoa:
        dv.chon_diem(p, d.ma, d.chon)
        _luu_ho_so(p, u)
    return dict(ok=True)


@app.post("/api/uoc_tinh")
def uoc_tinh(d: UocTinh):
    dv.cho()
    return dv.uoc_tinh(d.tuyen, d.so_ngay, d.so_nguoi, d.ngan_sach, d.hang, d.an, d.noi_di)


@app.post("/api/lap_lich")
@limiter.limit(MUC["lap"])
def lap_lich(d: LapLich, request: Request, x_phien: str = Header("")):
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        return dv.lap_lich(p, d.tuyen, d.so_ngay, d.so_nguoi, d.ngan_sach, d.ngay_bd, d.so_thich, d.bat_buoc, d.hang,
                           d.an, d.phuong_tien, d.it_di_chuyen, d.noi_di, muc=d.muc, sua_nhanh=d.sua_nhanh)


@app.post("/api/mot_cau")
@limiter.limit(MUC["lap"])
def mot_cau(d: MotCau, request: Request, x_phien: str = Header("")):
    if not d.cau.strip():
        raise HTTPException(400, "Câu trống")
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        return dv.mot_cau(p, d.cau.strip(), d.ngay_bd, d.moi_nguoi, d.sua.model_dump() if d.sua else None)


class TinNhanChat(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(max_length=4000)


class Chat(BaseModel):
    tin_nhan: str = Field(min_length=1, max_length=1000)
    lich_su: List[TinNhanChat] = Field(default=[], max_length=30)


@app.post("/api/chat")
@limiter.shared_limit(MUC["chat"], scope="tro_ly")
@limiter.shared_limit(MUC["chat_toan_app"], scope="tro_ly_toan_app", key_func=khoa_toan_app)
def chat(d: Chat, request: Request, x_phien: str = Header(""), u=Depends(nguoi)):
    """TRO LY AI (tro_ly_ai.py): mo hinh ngon ngu goi cac chuc nang san co cua app lam cong cu. Chi gui noi dung chat
    + du lieu dia diem cong khai cho nha cung cap mo hinh, khong gui thong tin tai khoan."""
    from contextlib import ExitStack
    from tro_ly_ai import TroLy
    dv.cho()
    p = ph(x_phien)

    def khoa():
        st = ExitStack()
        st.enter_context(p.khoa)
        st.enter_context(dv.khoa_lap)
        return st
    # nguoi_dung chi dung cho cong cu luu_lich (KHONG gui thong tin tai khoan cho nha cung cap mo hinh)
    return TroLy(dv, khoa_lap=khoa, nguoi_dung=u).tra_loi(p, d.tin_nhan.strip(), [m.model_dump() for m in d.lich_su])


@app.post("/api/chat_dong")
@limiter.shared_limit(MUC["chat"], scope="tro_ly")
@limiter.shared_limit(MUC["chat_toan_app"], scope="tro_ly_toan_app", key_func=khoa_toan_app)
def chat_dong(d: Chat, request: Request, x_phien: str = Header(""), u=Depends(nguoi)):
    """TRO LY TRA LOI DAN TUNG CHU (Server-Sent Events, sse-starlette - github.com/sysid/sse-starlette, BSD-3): cung
    vong lap / cong cu / gioi han voi /api/chat; su kien: chu (dang viet), cong_cu (dang tra), lam_lai, xong (ket qua da
    loc nhu /api/chat - giao dien thay chu tam bang ban nay)."""
    import json as _json
    from contextlib import ExitStack
    from sse_starlette import EventSourceResponse
    from tro_ly_ai import TroLy, ten_viet
    dv.cho()
    p = ph(x_phien)

    def khoa():
        st = ExitStack()
        st.enter_context(p.khoa)
        st.enter_context(dv.khoa_lap)
        return st
    tl = TroLy(dv, khoa_lap=khoa, nguoi_dung=u)
    lich_su = [m.model_dump() for m in d.lich_su]

    def su_kien():
        try:
            for x in tl.tra_loi_dong(p, d.tin_nhan.strip(), lich_su):
                # SSE khong qua lop ten hien thi (LopTenHien chuyen thang) -> doi ten goc sang ten tieng Viet tai day
                yield {"data": ten_viet(_json.dumps(x, ensure_ascii=False, default=str))}
        except Exception as e:                             # noqa: BLE001 - loi giua chung: bao 1 su kien xong co loi
            yield {"data": _json.dumps({"loai": "xong", "tra_loi": f"Trợ lý gặp lỗi: {type(e).__name__}", "loi": True,
                                        "cong_cu": [], "the": []}, ensure_ascii=False)}
    return EventSourceResponse(su_kien(), ping=15, headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class DanhGiaChat(BaseModel):
    tot: bool
    ly_do: Optional[str] = Field(default=None, pattern="^(sai_thong_tin|khong_dung_y|thieu|khac)$")
    cong_cu: List[str] = Field(default=[], max_length=20)
    tu_bo_nho: bool = False
    # (04/12/2026) nguoi dung TU CHON gui kem cau hoi + cau tra loi cho quan tri (chi khi bam 👎 va danh dau hop dong y)
    gui_mau: bool = False
    cau: str = Field(default="", max_length=500)
    tra_loi: str = Field(default="", max_length=6000)


@app.post("/api/chat_danh_gia")
@limiter.limit("30/minute")
def chat_danh_gia(d: DanhGiaChat, request: Request):
    """DANH GIA CAU TRA LOI (02/12/2026): nut Huu ich / Chua dung duoi cau tra loi. Chi cong DEM theo ngay (tro_ly_so_lieu)
    - khong luu cau hoi, cau tra loi, ma phien hay tai khoan."""
    import tro_ly_so_lieu as SL
    from tro_ly_ai import TEN_CONG_CU
    cc = [c for c in d.cong_cu if c in TEN_CONG_CU]
    SL.ghi_danh_gia(d.tot, d.ly_do, cc, d.tu_bo_nho)
    if d.tot or not d.gui_mau:
        return {"ok": True}
    import tro_ly_phan_hoi as PH                               # mau gui quan tri: bo neu co thong tin ca nhan
    id_ = PH.ghi_mau(d.cau, d.tra_loi, d.ly_do, cc)
    return {"ok": True, "da_gui": id_ is not None}


class QtPhanHoiTroLy(BaseModel):
    hanh_dong: str = Field(pattern="^(quy|bo_qua)$")
    cong_cu_can: List[str] = Field(default=[], max_length=6)
    khong_duoc_chua: List[str] = Field(default=[], max_length=10)
    ghi_chu: str = Field(default="", max_length=300)


@app.get("/api/qt/tro_ly_phan_hoi")
def qt_tro_ly_phan_hoi(trang_thai: str = "cho", u=Depends(can_qt)):
    """MAU 👎 NGUOI DUNG DONG Y GUI (04/12/2026) + bo cau hoi quy (danh_gia_tro_ly.py nap)."""
    import tro_ly_phan_hoi as PH
    from tro_ly_ai import TEN_CONG_CU
    if trang_thai not in ("cho", "quy", "bo_qua", ""):
        raise HTTPException(400, "Trạng thái không hợp lệ")
    return dict(mau=PH.ds_mau(trang_thai)[:200], bo_quy=PH.doc_bo_quy(), thong_ke=PH.thong_ke(),
                cong_cu=sorted(TEN_CONG_CU))


@app.post("/api/qt/tro_ly_phan_hoi/{id_mau}")
def qt_xu_ly_phan_hoi(id_mau: int, d: QtPhanHoiTroLy, u=Depends(can_qt)):
    """quy: dua mau vao bo cau hoi quy (cong cu bat buoc: moi muc "a|b" = can a HOAC b); bo_qua: danh dau bo qua."""
    import tro_ly_phan_hoi as PH
    from tro_ly_ai import TEN_CONG_CU
    can = [[c for c in x.split("|") if c] for x in d.cong_cu_can]
    if any(c not in TEN_CONG_CU for nhom in can for c in nhom):
        raise HTTPException(400, "Tên công cụ không hợp lệ")
    if d.hanh_dong == "quy" and not (can or [x for x in d.khong_duoc_chua if x.strip()]):
        raise HTTPException(400, "Cần ít nhất 1 công cụ bắt buộc hoặc 1 cụm không được xuất hiện")
    kq = PH.xu_ly(id_mau, d.hanh_dong, can, d.khong_duoc_chua, d.ghi_chu)
    if kq is None:
        raise HTTPException(404, "Không tìm thấy phản hồi")
    return kq


@app.delete("/api/qt/bo_cau_hoi_quy/{ma}")
def qt_bo_cau_quy(ma: str, u=Depends(can_qt)):
    import tro_ly_phan_hoi as PH
    if not PH.bo_cau_quy(ma):
        raise HTTPException(404, "Không tìm thấy câu hỏi")
    return {"ok": True}


@app.post("/api/hanh_dong")
@limiter.limit(MUC["lap"])
def hanh_dong(d: HanhDong, request: Request, x_phien: str = Header(""), u=Depends(nguoi)):
    if d.loai not in ("giu", "doi", "bo", "them", "them_ngay"):
        raise HTTPException(400, "Thao tác không hợp lệ")
    if getattr(dv, "b", None) is not None and not 0 <= d.ma < len(dv.b.dd):
        raise HTTPException(400, "Mã điểm không hợp lệ")
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            # them_ngay (03/12/2026): xep diem vao DUNG ngay i_ngay (nut "Xếp ... vào ngày N" cua le hoi)
            out = (dv.them_vao_ngay(p, d.ma, d.i_ngay, d.so_thich) if d.loai == "them_ngay"
                   else dv.hanh_dong(p, d.loai, d.ma, d.i_ngay, d.so_thich, hoi_vuot=d.loai == "them", chon=d.chon))
        except ValueError as e:
            raise HTTPException(400, str(e))
        _luu_ho_so(p, u)
        return out


@app.post("/api/hoan_tac")
def hoan_tac(d: HoanTac, x_phien: str = Header(""), u=Depends(nguoi)):
    """hoan tac thao tac sua lich gan nhat (Doi / Bo / Them / chinh bang cau / keo tha / lap lai hom nay)."""
    p = ph(x_phien)
    with p.khoa:
        try:
            out = dv.hoan_tac(p, d.so_thich)
        except ValueError as e:
            raise HTTPException(400, str(e))
        _luu_ho_so(p, u)
        return out


@app.post("/api/sap_xep")
@limiter.limit(MUC["lap"])
def sap_xep(d: SapXep, request: Request, x_phien: str = Header("")):
    """keo tha: doi ngay / thu tu cac diem dang co trong lich -> lap lai gio, duong di, chi phi."""
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            return dv.sap_xep_lich(p, d.ngay, d.so_thich)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.get("/api/lich_hien_tai")
def lich_hien_tai(x_phien: str = Header("")):
    """lich dang xem cua phien - giao dien goi khi tai lai trang de hien lai (ca cac chinh sua)."""
    p = ph(x_phien)
    with p.khoa:
        return dv.lich_hien_tai(p)


@app.get("/api/hom_nay")
def hom_nay(ngay: str = "", x_phien: str = Header(""), u=Depends(nguoi)):
    """MAN HINH HOM NAY: lich (dang xem, hoac da luu neu dang nhap) co ngay 'ngay' (ngay cua trinh duyet) trong khoang di."""
    import datetime as _dt
    try:
        d = _dt.date.fromisoformat(ngay[:10]) if ngay else _dt.date.today()
    except ValueError:
        raise HTTPException(400, "Ngày không hợp lệ")
    da_luu = []
    if u and not u["phai_doi_mk"]:
        for x in tk.ds_lich(u["id"]):
            try:
                bd = _dt.date.fromisoformat(str(x.get("ngay_bd") or "")[:10])
            except ValueError:
                continue
            if bd <= d < bd + _dt.timedelta(days=int(x.get("so_ngay") or 0)):
                try:
                    info, _tt, anh = tk.lay_lich(u["id"], x["id"])
                except tk.LoiTaiKhoan:
                    continue
                da_luu.append((dict(info, id=x["id"]), anh))
    p = ph(x_phien)
    with p.khoa:
        return dv.hom_nay(p, d.isoformat(), da_luu)


@app.get("/api/lich_mau")
def lich_mau(thang: int = 0):
    """lich mau bam la co: vung hop thang + cau mau '<vung> <n> ngay 2 nguoi <N> trieu'."""
    dv.cho()
    return dv.lich_mau(thang or None)


@app.get("/api/lich")
def lich(so_thich: str = "", x_phien: str = Header("")):
    p = ph(x_phien)
    return dv.ket_qua(p, [t for t in so_thich.split("|") if t])


@app.post("/api/chot")
def chot(d: Chot, x_phien: str = Header(""), u=Depends(nguoi)):
    p = ph(x_phien)
    with p.khoa:
        try:
            out = dv.chot(p, d.sao)
        except ValueError as e:
            raise HTTPException(400, str(e))
        _luu_ho_so(p, u)
        return out


@app.get("/api/xuat/{kieu}")
def xuat(kieu: str, phien: str = ""):
    p = ph(phien)
    try:
        noi_dung, mime, ten = dv.xuat(p, kieu if kieu in ("ics", "gpx", "kml") else "md")
    except ValueError as e:
        raise HTTPException(400, str(e))
    return Response(noi_dung.encode("utf-8"), media_type=mime + "; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{ten}"'})


@app.post("/api/so_sanh/tao")
def so_sanh_tao(d: SoSanhTao, x_phien: str = Header("")):
    p = ph(x_phien)
    if d.vung not in dv.b.cp.index:
        raise HTTPException(404, "Không có vùng này")
    with p.khoa, dv.khoa_lap:
        try:
            return dv.so_sanh_tao(p, d.vung, d.so_ngay, d.so_nguoi, d.ngan_sach, d.ngay_bd, d.so_thich, d.hang, d.an,
                                  d.phuong_tien, d.kieu, d.thich_ma, d.che_ma)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.post("/api/lap_lai_hom_nay")
@limiter.limit(MUC["lap"])
def lap_lai_hom_nay(d: LapLaiHomNay, request: Request, x_phien: str = Header("")):
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            return dv.lap_lai_hom_nay(p, d.i_ngay, d.gio, d.da_xong, d.ly_do, d.so_thich)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.get("/api/ai_tong_quan")
def ai_tong_quan():
    """the tong quan cac thanh phan AI (models/ai_tong_quan.json, train/danh_gia_app/tao_ai_tong_quan.py) + so lieu thu
    nghiem nguoi dung truc tiep."""
    import json as _json
    from ghi_hanh_vi import thong_ke_so_sanh
    f = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models",
                     "ai_tong_quan.json")
    d = _json.load(open(f, encoding="utf-8")) if os.path.exists(f) else dict(the=[])
    d["thu_nghiem"] = dict(mo_hinh=thong_ke_so_sanh("day_du", "chi_pho_bien"),
                           ca_nhan=thong_ke_so_sanh("ca_nhan", "khong_ca_nhan"))
    return d


@app.get("/api/ai_giup_gi")
def ai_giup_gi(x_phien: str = Header("")):
    """lap lai cung chuyen KHONG dung AI va so sanh voi lich hien tai."""
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            return dv.ai_giup_gi(p)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.get("/api/vi_sao/{ma}")
def vi_sao(ma: int, x_phien: str = Header("")):
    """vi sao dia diem ma khong co trong lich."""
    p = ph(x_phien)
    with p.khoa, dv.khoa_lap:
        try:
            return dv.vi_sao(p, ma)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.get("/api/tim_diem")
def tim_diem(vung: str, q: str):
    """tim dia diem theo ten trong vung (ke ca diem chua co trong goi y) de chon them vao lich."""
    dv.cho()
    if vung not in dv.b.cp.index:
        raise HTTPException(404, "Không có vùng này")
    return dv.tim_diem(vung, q[:80])


@app.get("/api/so_sanh/the_cham")
def so_sanh_the_cham(vung: str):
    dv.cho()
    if vung not in dv.b.cp.index:
        raise HTTPException(404, "Không có vùng này")
    return dv.the_cham(vung)


@app.post("/api/so_sanh/chon")
def so_sanh_chon(d: SoSanhChon, x_phien: str = Header("")):
    p = ph(x_phien)
    with p.khoa:
        try:
            return dv.so_sanh_chon(p, d.ma, d.chon, d.diem_1, d.diem_2, d.ly_do)
        except ValueError as e:
            raise HTTPException(400, str(e))


@app.get("/api/khao_sat")
def khao_sat_cau():
    from ghi_hanh_vi import SUS
    return dict(sus=SUS)


@app.post("/api/khao_sat")
def khao_sat(d: KhaoSat, x_phien: str = Header("")):
    """phieu khao sat (SUS + 4 cau + cau mong muon) - giong app_vn.py; chi luu khi DA DONG Y, 1 lan / phien."""
    from ghi_hanh_vi import diem_sus
    if any(not 1 <= x <= 5 for x in d.sus):
        raise HTTPException(422, "Mỗi câu SUS chấm từ 1 đến 5")
    p = ph(x_phien)
    with p.khoa:
        if p.ss.get("da_khao_sat") is None:
            p.nk.ghi_khao_sat(d.sus, d.hai_long, d.hop_so_thich, d.hop_ngan_sach, d.se_dung, d.cau_mong_muon.strip(),
                              d.gop_y.strip())
            if p.nk.bat:
                p.ss["da_khao_sat"] = diem_sus(d.sus)
        return dict(da_ghi=p.ss.get("da_khao_sat") is not None, diem_sus=diem_sus(d.sus))


@app.get("/api/so_sanh/thong_ke")
def so_sanh_thong_ke():
    """tom tat cho nguoi thuc hien thu nghiem (chi so dem / trung binh, khong co du lieu tung phien)."""
    from ghi_hanh_vi import thong_ke_so_sanh
    return dict(mo_hinh=thong_ke_so_sanh("day_du", "chi_pho_bien"), ca_nhan=thong_ke_so_sanh("ca_nhan", "khong_ca_nhan"))


# ============================================================================ DUONG DI THAT / VUNG DI DUOC (duong_di.py)
class DuongDi(BaseModel):
    toa_do: List[List[float]] = Field(min_length=2, max_length=25)
    phuong_tien: str = Field(default="taxi", max_length=12)


@app.post("/api/duong_di")
@limiter.limit("40/minute")
def api_duong_di(d: DuongDi, request: Request):
    """hinh dang duong bo noi cac diem cua mot ngay (OSRM; xe may + VALHALLA_URL -> Valhalla motor_scooter). Loi / chua
    bat -> co=False (giao dien giu duong thang, ghi ro khong phai duong that)."""
    import duong_di as DD
    try:
        return DD.duong_di(d.toa_do, d.phuong_tien)
    except DD.LoiDuongDi as e:
        return dict(co=False, loi=str(e))


@app.get("/api/vung_di_duoc")
@limiter.limit("20/minute")
def api_vung_di_duoc(request: Request, lat: float, lon: float, phut: int = 15, che_do: str = "pedestrian"):
    """vung di duoc trong X phut quanh mot diem (Valhalla isochrone) - chi khi da cau hinh VALHALLA_URL."""
    import duong_di as DD
    try:
        return DD.vung_di_duoc(lat, lon, phut, che_do)
    except DD.LoiDuongDi as e:
        return dict(co=False, loi=str(e))


@app.get("/api/cho_o_quanh")
@limiter.limit("30/minute")
def api_cho_o_quanh(request: Request, vung: str, lat: float, lon: float, hang_ks: str = "3sao", n: int = 60):
    """lop "Cho o quanh khu ngu" tren ban do ngay: toi da n cho o (Overture) quanh diem ngu, dung hang truoc (gom nhom
    tren giao dien bang Leaflet.markercluster). Du lieu co san tren may, khong goi dich vu ngoai."""
    dv.cho()
    if vung not in dv.b.cp.index:
        raise HTTPException(404, "Không có vùng này")
    return dict(ds=dv.cho_o_gan(vung, lat, lon, hang_ks if hang_ks in ("tiet_kiem", "3sao", "4_5sao") else "3sao",
                                max(1, min(80, n)), dv.vung.get(vung, "")))


@app.get("/api/dia_chi")
@limiter.limit("60/minute")
def api_dia_chi(request: Request, q: str = ""):
    """goi y dia chi noi xuat phat khi dang go (Photon TU CHAY - tim_dia_chi.py); chua cau hinh -> bat=False."""
    import tim_dia_chi as TDC
    if not TDC.photon_url():
        return dict(bat=False, ds=[])
    try:
        return dict(bat=True, ds=TDC.goi_y(q))
    except TDC.LoiDiaChi as e:
        return dict(bat=True, ds=[], loi=str(e))


# ============================================================================ NHAN DANG GIONG NOI (nhan_giong_noi.py, PhoWhisper)
@app.get("/api/giong_noi/bat")
def api_giong_noi_bat():
    import nhan_giong_noi as NGN
    return dict(bat=NGN.bat())


@app.post("/api/giong_noi")
@limiter.limit("20/minute")
async def api_giong_noi(request: Request):
    """doan ghi am (webm/opus, wav...) -> chu tieng Viet bang PhoWhisper CHAY TREN MAY CHU (ASR_BAT=1). Am thanh khong luu."""
    import nhan_giong_noi as NGN
    from starlette.concurrency import run_in_threadpool
    if not NGN.bat():
        raise HTTPException(404, "Máy chủ chưa bật nhận dạng giọng nói")
    try:
        if int(request.headers.get("content-length") or 0) > NGN.TOI_DA_BYTE:
            raise HTTPException(413, "Đoạn ghi âm quá dài (tối đa khoảng 1 phút)")
    except ValueError:
        raise HTTPException(400, "Độ dài dữ liệu không hợp lệ")
    du = await request.body()
    try:
        chu = await run_in_threadpool(NGN.nhan_dang, du)
    except NGN.LoiGiongNoi as e:
        raise HTTPException(400, str(e))
    return dict(chu=chu)


@app.get("/api/dich_vu_ban_do")
def api_dich_vu_ban_do():
    import duong_di as DD
    return dict(duong_di=bool(DD.osrm_url() or DD.valhalla_url()), xe_may=bool(DD.valhalla_url()),
                vung_di_duoc=bool(DD.valhalla_url()))


@app.get("/api/thoi_tiet/{vung}")
def thoi_tiet(vung: str):
    dv.cho()
    return dv.thoi_tiet_hien_tai(vung)


# ============================================================================ THONG BAO DAY (thong_bao_day.py, Web Push)
class DangKyDay(BaseModel):
    endpoint: str = Field(max_length=1000)
    keys: dict = Field(default_factory=dict)


class HuyDay(BaseModel):
    endpoint: Optional[str] = Field(default=None, max_length=1000)


@app.get("/api/day/khoa")
def api_day_khoa():
    """khoa cong khai VAPID cho trinh duyet dang ky (pushManager.subscribe)."""
    try:
        import thong_bao_day as TBD
        return dict(bat=True, khoa=TBD.khoa_cong_khai())
    except Exception:                                          # noqa: BLE001 - thieu thu vien
        return dict(bat=False, khoa=None)


@app.get("/api/day/trang_thai")
def api_day_trang_thai(u=Depends(can_dn)):
    import thong_bao_day as TBD
    return dict(so=TBD.so_dang_ky(u["id"]))


@app.post("/api/day/dang_ky")
@limiter.limit("20/hour", key_func=khoa_ip)
def api_day_dang_ky(d: DangKyDay, request: Request, u=Depends(can_dn)):
    import thong_bao_day as TBD
    try:
        TBD.dang_ky(u["id"], d.model_dump())
    except TBD.LoiDay as e:
        raise HTTPException(400, str(e))
    return dict(ok=True, so=TBD.so_dang_ky(u["id"]))


@app.post("/api/day/huy")
def api_day_huy(d: HuyDay, u=Depends(can_dn)):
    import thong_bao_day as TBD
    return dict(da_huy=TBD.huy(u["id"], d.endpoint), so=TBD.so_dang_ky(u["id"]))


@app.post("/api/day/thu")
@limiter.limit("6/hour", key_func=khoa_ip)
def api_day_thu(request: Request, u=Depends(can_dn)):
    import thong_bao_day as TBD
    return dict(da_gui=TBD.gui_nguoi_dung(u["id"], "🔔 Thông báo thử", "Từ giờ ứng dụng sẽ nhắc chuyến đi trên thiết bị này.",
                                          the="thu"))


# ============================================================================ BAN DO NGOAI TUYEN (xu_ly/tao_ban_do_ngoai_tuyen.py)
# tep PMTiles theo vung (ban do vector OpenStreetMap cat tu ban dung Protomaps) - giao dien tai ca tep vao trinh duyet
# de xem ban do khi mat song; FileResponse tu ho tro Range (protomaps-leaflet doc tung doan)
DIR_BD = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data_vn",
                      "ban_do_ngoai_tuyen")


@app.get("/api/ban_do_ngoai_tuyen")
def api_ban_do_ngoai_tuyen():
    import json as _json
    f = os.path.join(DIR_BD, "danh_muc.json")
    try:
        dm = _json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else {}
    except (OSError, ValueError):
        dm = {}
    return dict(ds=[dict(x, url=f"/ban_do_ngoai_tuyen/{x['vung']}.pmtiles") for x in dm.values()
                    if os.path.isfile(os.path.join(DIR_BD, f"{x['vung']}.pmtiles"))])


@app.get("/ban_do_ngoai_tuyen/{ten}")
def tep_ban_do_ngoai_tuyen(ten: str):
    import re as _re
    if not _re.fullmatch(r"[a-z0-9_]{1,60}\.pmtiles", ten):
        raise HTTPException(404, "Không có tệp này")
    f = os.path.join(DIR_BD, ten)
    if not os.path.isfile(f):
        raise HTTPException(404, "Chưa tạo bản đồ ngoại tuyến cho vùng này")
    return FileResponse(f, media_type="application/octet-stream", headers={"Cache-Control": "public, max-age=86400"})


# ============================================================================ phuc vu ban build cua giao dien (npm run build)
DIST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "dist")
if os.path.isdir(DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(DIST, "assets")), name="assets")

    KIEU_TEP = {".js": "text/javascript", ".webmanifest": "application/manifest+json", ".png": "image/png",
                ".html": "text/html"}               # khong dua vao registry Windows (co may tra .js = text/plain)

    @app.get("/{duong_dan:path}")
    def giao_dien(duong_dan: str):
        f = os.path.realpath(os.path.join(DIST, duong_dan))
        if not (duong_dan and os.path.isfile(f) and f.startswith(os.path.realpath(DIST) + os.sep)):
            f = os.path.join(DIST, "index.html")             # duong dan trang (SPA) hoac ngoai dist -> index.html
        duoi = os.path.splitext(f)[1].lower()
        dau = {"Cache-Control": "no-cache"} if os.path.basename(f) in ("sw.js", "index.html") else None
        return FileResponse(f, media_type=KIEU_TEP.get(duoi), headers=dau)

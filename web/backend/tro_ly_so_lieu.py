# -*- coding: utf-8 -*-
"""
SO LIEU TRO LY AI (02/12/2026): dem token THAT, bo nho cau tra loi, dem danh gia huu ich / chua dung.

1. TOKEN: moi lan goi mo hinh THAT (goi_groq / goi_groq_dong) cong "usage" Groq tra ve (prompt / completion / total) vao o
   THEO GIO (gio may chu). "24 gio qua" = tong 24 o gan nhat - gan voi cua so truot 24 gio cua han muc ngay (TPD) cua Groq.
   Chi dem luot goi tu MAY CHU NAY: cung khoa dung o noi khac thi khong thay. Groq khong tra usage (hiem) -> uoc luong theo
   do dai (ghi so lan uoc luong de quan tri biet).
2. BO NHO CAU TRA LOI: cau hoi DAU cuoc tro chuyen giong het (sau khi chuan hoa) trong CUNG NGAY -> tra lai cau tra loi da
   co, khong goi Groq. Chi trong bo nho may chu (khoi dong lai la mat); khoa = SHA-256 cua (ngay + cau da chuan hoa), khong
   luu nguyen van cau hoi. Dieu kien nho (khong lap / sua lich, khong loi, khong co so chua doi chieu...) do tro_ly_ai quyet.
3. DANH GIA: chi cong DEM theo ngay (huu ich / chua dung, ly do, cong cu cua cau tra loi do) - KHONG luu cau hoi, cau tra
   loi, ma phien hay tai khoan.

Tep: TRO_LY_THONG_KE (mac dinh ung_dung/du_lieu_app/tro_ly_thong_ke.json; "" = chi trong bo nho), giu 35 ngay.
Han muc hien thi: TRO_LY_HAN_MUC_NGAY (mac dinh 200000 token - goi mien phi cua openai/gpt-oss-120b tren Groq).
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import threading
import time
from collections import OrderedDict

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GIU_NGAY = 35
LY_DO = {"sai_thong_tin": "Sai thông tin / con số", "khong_dung_y": "Không đúng ý câu hỏi", "thieu": "Thiếu thông tin",
         "khac": "Lý do khác"}

_khoa = threading.Lock()
_sl = {"gio": {}, "ngay": {}, "danh_gia": {}}
_da_nap = [False]


def f_luu():
    v = os.environ.get("TRO_LY_THONG_KE")
    if v is not None:
        return v.strip()
    return os.path.join(GOC, "ung_dung", "du_lieu_app", "tro_ly_thong_ke.json")


def han_muc_ngay():
    try:
        return max(1, int(os.environ.get("TRO_LY_HAN_MUC_NGAY", "200000")))
    except ValueError:
        return 200000


def _nap():
    if _da_nap[0]:
        return
    _da_nap[0] = True
    p = f_luu()
    if not p:
        return
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for k in _sl:
            if isinstance(d.get(k), dict):
                _sl[k].update(d[k])
    except (OSError, ValueError):
        pass


def _ghi():
    """goi khi DANG giu _khoa. Bo o cu hon GIU_NGAY ngay roi ghi nguyen tu (tep tam + doi ten)."""
    han = (dt.date.today() - dt.timedelta(days=GIU_NGAY)).isoformat()
    for k in _sl:
        for o in [o for o in _sl[k] if o[:10] < han]:
            _sl[k].pop(o, None)
    p = f_luu()
    if not p:
        return
    try:
        os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
        tam = p + ".tam"
        with open(tam, "w", encoding="utf-8") as f:
            json.dump(_sl, f, ensure_ascii=False)
        os.replace(tam, p)
    except OSError:
        pass


def _cong(o, **so):
    for k, v in so.items():
        o[k] = o.get(k, 0) + v


# ================================================================================ token
def uoc_token(chu):
    """uoc luong khi Groq khong tra usage: ~3,5 ky tu / token (tieng Viet co dau + JSON)."""
    return max(1, round(len(chu or "") / 3.5))


def ghi_token(usage=None, so_cong_cu=0, uoc=None):
    """1 lan goi mo hinh that. usage: dict OpenAI (prompt_tokens, completion_tokens, total_tokens) hoac None + uoc =
    (token_vao, token_ra) uoc luong. -> tong token cua lan goi."""
    if usage:
        vao, ra = int(usage.get("prompt_tokens") or 0), int(usage.get("completion_tokens") or 0)
        tong, la_uoc = int(usage.get("total_tokens") or (vao + ra)), 0
    else:
        vao, ra = uoc or (0, 0)
        tong, la_uoc = vao + ra, 1
    gio = dt.datetime.now().strftime("%Y-%m-%dT%H")
    with _khoa:
        _nap()
        _cong(_sl["gio"].setdefault(gio, {}), goi=1, vao=vao, ra=ra, tong=tong, uoc=la_uoc, cong_cu=int(so_cong_cu or 0))
        _ghi()
    return tong


def ghi_cau(token=0, tu_bo_nho=False, tiet_kiem=0):
    """1 cau hoi da tra loi bang mo hinh that (token = tong token cua cau) hoac tu bo nho (tiet_kiem = token cau goc)."""
    ngay = dt.date.today().isoformat()
    with _khoa:
        _nap()
        o = _sl["ngay"].setdefault(ngay, {})
        if tu_bo_nho:
            _cong(o, bo_nho=1, tiet_kiem=int(tiet_kiem or 0))
        else:
            _cong(o, cau=1, token_cau=int(token or 0))
        _ghi()


# ================================================================================ danh gia
def ghi_danh_gia(tot, ly_do=None, cong_cu=(), tu_bo_nho=False):
    ngay = dt.date.today().isoformat()
    with _khoa:
        _nap()
        o = _sl["danh_gia"].setdefault(ngay, {})
        _cong(o, tot=int(bool(tot)), chua_tot=int(not tot), bo_nho=int(bool(tu_bo_nho)))
        if not tot and ly_do in LY_DO:
            _cong(o.setdefault("ly_do", {}), **{ly_do: 1})
        cc = o.setdefault("cong_cu", {})
        for c in sorted(set(cong_cu or ())) or ["khong_cong_cu"]:
            x = cc.setdefault(c, [0, 0])
            x[0 if tot else 1] += 1
        _ghi()


# ================================================================================ bo nho cau tra loi
BO_NHO_TOI_DA = 300
_bn = OrderedDict()                                            # khoa -> (het_han, ket_qua, token, luc)


def chuan_hoa_cau(cau):
    s = " ".join(str(cau or "").lower().split())
    return re.sub(r"[\s?!.…,;:]+$", "", s)


def khoa_cau(cau, ngay=None):
    ngay = ngay or dt.date.today().isoformat()
    return hashlib.sha256(f"{ngay}|{chuan_hoa_cau(cau)}".encode("utf-8")).hexdigest()


def lay_bo_nho(khoa):
    """-> (ket qua (ban sao), token cau goc, "HH:MM" luc luu) | None."""
    with _khoa:
        x = _bn.get(khoa)
        if not x:
            return None
        if x[0] < time.time():
            _bn.pop(khoa, None)
            return None
        _bn.move_to_end(khoa)
        return copy.deepcopy(x[1]), x[2], x[3]


def luu_bo_nho(khoa, ket_qua, token, giay):
    with _khoa:
        _bn[khoa] = (time.time() + giay, copy.deepcopy(ket_qua), int(token or 0), dt.datetime.now().strftime("%H:%M"))
        _bn.move_to_end(khoa)
        while len(_bn) > BO_NHO_TOI_DA:
            _bn.popitem(last=False)


def xoa_bo_nho():
    with _khoa:
        _bn.clear()


# ================================================================================ tong hop cho quan tri
def thong_ke(so_ngay=7):
    bay_gio = dt.datetime.now()
    hom_nay = bay_gio.date()
    with _khoa:
        _nap()
        gio = {k: dict(v) for k, v in _sl["gio"].items()}
        ngay = {k: dict(v) for k, v in _sl["ngay"].items()}
        dg = copy.deepcopy(_sl["danh_gia"])
        so_muc = len(_bn)
    moc = (bay_gio - dt.timedelta(hours=23)).strftime("%Y-%m-%dT%H")
    o24 = {}
    for k, v in gio.items():
        if k >= moc:
            _cong(o24, **{x: v.get(x, 0) for x in ("goi", "vao", "ra", "tong", "uoc", "cong_cu")})
    han = han_muc_ngay()
    theo_ngay = []
    for i in range(so_ngay - 1, -1, -1):
        d = (hom_nay - dt.timedelta(days=i)).isoformat()
        t = {}
        for k, v in gio.items():
            if k.startswith(d):
                _cong(t, **{x: v.get(x, 0) for x in ("goi", "vao", "ra", "tong")})
        n = ngay.get(d, {})
        theo_ngay.append(dict(ngay=d, token=t.get("tong", 0), vao=t.get("vao", 0), ra=t.get("ra", 0), goi=t.get("goi", 0),
                              cau=n.get("cau", 0), bo_nho=n.get("bo_nho", 0), tiet_kiem=n.get("tiet_kiem", 0)))
    cau_7 = sum(x["cau"] for x in theo_ngay)
    token_cau_7 = sum(ngay.get(x["ngay"], {}).get("token_cau", 0) for x in theo_ngay)
    goi_7 = sum(x["goi"] for x in theo_ngay)
    cc_7 = sum(v.get("cong_cu", 0) for k, v in gio.items() if k[:10] >= theo_ngay[0]["ngay"])
    tong_dg, ly_do, cc = {}, {}, {}
    moc_dg = (hom_nay - dt.timedelta(days=29)).isoformat()
    for d, v in dg.items():
        if d < moc_dg:
            continue
        _cong(tong_dg, tot=v.get("tot", 0), chua_tot=v.get("chua_tot", 0), bo_nho=v.get("bo_nho", 0))
        _cong(ly_do, **v.get("ly_do", {}))
        for c, (a, b) in v.get("cong_cu", {}).items():
            x = cc.setdefault(c, [0, 0])
            x[0] += a
            x[1] += b
    so_dg = tong_dg.get("tot", 0) + tong_dg.get("chua_tot", 0)
    return dict(
        han_muc_ngay=han, dung_24h=o24.get("tong", 0), goi_24h=o24.get("goi", 0), uoc_24h=o24.get("uoc", 0),
        con_lai_24h=max(0, han - o24.get("tong", 0)), ty_le_24h=round(o24.get("tong", 0) / han, 4),
        theo_ngay=theo_ngay, hom_nay=theo_ngay[-1],
        tb_token_moi_cau=round(token_cau_7 / cau_7) if cau_7 else None,
        tb_cong_cu_moi_luot=round(cc_7 / goi_7, 1) if goi_7 else None,
        bo_nho=dict(so_muc=so_muc, tra_7_ngay=sum(x["bo_nho"] for x in theo_ngay),
                    tiet_kiem_7_ngay=sum(x["tiet_kiem"] for x in theo_ngay)),
        danh_gia=dict(so=so_dg, tot=tong_dg.get("tot", 0), chua_tot=tong_dg.get("chua_tot", 0),
                      ty_le_tot=round(tong_dg.get("tot", 0) / so_dg, 3) if so_dg else None,
                      ly_do=sorted(({"ma": k, "nhan": LY_DO.get(k, k), "so": v} for k, v in ly_do.items() if v),
                                   key=lambda x: -x["so"]),
                      cong_cu=sorted(({"ten": k, "tot": a, "chua_tot": b} for k, (a, b) in cc.items()),
                                     key=lambda x: -(x["tot"] + x["chua_tot"]))),
        dem_tu=min([k[:10] for k in gio] or [None], key=lambda x: x or "9"))

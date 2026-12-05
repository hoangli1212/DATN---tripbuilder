# -*- coding: utf-8 -*-
"""
GIOI HAN TAN SUAT GOI API (slowapi - https://github.com/laurentS/slowapi, MIT; 22/11/2026).

- Tro ly AI (/api/chat): theo PHIEN trinh duyet + tran CHUNG ca ung dung moi ngay -> giu han muc Groq (goi mien phi
  ~200k token / ngay) khong bi mot trinh duyet / vong lap loi dung het. Tra gia web (Tavily) da co tran rieng trong
  tra_web.py (TRA_WEB_TOI_DA_NGAY).
- Lap lich / sua lich (OR-Tools ton CPU): theo phien.
- Dang nhap / dang ky / quen mat khau: theo IP (chong do mat khau hang loat, spam tai khoan / email). Khoa TAI KHOAN sau
  nhieu lan sai mat khau van nam trong tai_khoan.py - lop nay bo sung, khong thay the.

Muc gioi han doi duoc bang bien moi truong (cu phap cua thu vien limits, vd "10/minute;100/day"):
  GIOI_HAN_CHAT, GIOI_HAN_CHAT_TOAN_APP, GIOI_HAN_LAP, GIOI_HAN_DANG_NHAP, GIOI_HAN_DANG_KY, GIOI_HAN_QUEN_MK,
  GIOI_HAN_TAT=1 -> tat het (chi dung khi do tai / kiem thu rieng).
Bo dem nam trong BO NHO tien trinh (khoi dong lai may chu -> dem lai tu dau), khong ghi gi xuong dia.
"""
import os
import re

from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

MUC = {
    "chat": os.environ.get("GIOI_HAN_CHAT", "10/minute;100/day"),
    "chat_toan_app": os.environ.get("GIOI_HAN_CHAT_TOAN_APP", "300/day"),
    "lap": os.environ.get("GIOI_HAN_LAP", "60/minute"),
    "dang_nhap": os.environ.get("GIOI_HAN_DANG_NHAP", "20/minute;100/hour"),
    "dang_ky": os.environ.get("GIOI_HAN_DANG_KY", "10/hour"),
    "quen_mk": os.environ.get("GIOI_HAN_QUEN_MK", "6/hour"),
}
_PHIEN_HOP_LE = re.compile(r"^[A-Za-z0-9_-]{8,40}$")          # giong dich_vu.lay_phien (cat 40 ky tu)


def khoa_ip(request):
    return "ip:" + (get_remote_address(request) or "?")


def khoa_phien(request):
    """phien trinh duyet (header X-Phien); thieu / sai dang -> theo IP (khong cho ne gioi han bang header rac)."""
    p = request.headers.get("x-phien") or ""
    return "phien:" + p if _PHIEN_HOP_LE.match(p) else khoa_ip(request)


def khoa_toan_app(request):  # noqa: ARG001 - mot bo dem chung cho moi nguoi dung
    return "toan_app"


limiter = Limiter(key_func=khoa_phien, storage_uri="memory://", headers_enabled=False,
                  enabled=os.environ.get("GIOI_HAN_TAT", "0") != "1")

_DON_VI = {"second": "giây", "minute": "phút", "hour": "giờ", "day": "ngày", "month": "tháng", "year": "năm"}


def mo_ta(chi_tiet):
    """'10 per 1 minute' -> '10 lần mỗi phút'; '300 per 1 day' -> '300 lần mỗi ngày'."""
    m = re.search(r"(\d+)\s+per\s+(\d+)\s+(second|minute|hour|day|month|year)", str(chi_tiet or ""))
    if not m:
        return "quá số lần cho phép"
    so, k, dv = m.groups()
    return f"tối đa {so} lần " + (f"mỗi {_DON_VI[dv]}" if k == "1" else f"trong {k} {_DON_VI[dv]}")


LOI_TOAN_APP = ("Trợ lý AI đã đạt giới hạn số câu hỏi hôm nay của ứng dụng – hãy thử lại vào ngày mai. Bạn vẫn lập "
                "lịch, sửa lịch và xem giá bằng các nút của ứng dụng như bình thường.")


def xu_ly_qua_han(request, exc: RateLimitExceeded):  # noqa: ARG001
    # exc.limit = slowapi Limit (key_func cua gioi han bi vuot); exc.detail = "10 per 1 minute"
    if getattr(getattr(exc, "limit", None), "key_func", None) is khoa_toan_app:
        noi_dung = LOI_TOAN_APP
    else:
        noi_dung = f"Bạn thao tác quá nhanh ({mo_ta(exc.detail)}) – vui lòng chờ một lát rồi thử lại."
    return JSONResponse({"detail": noi_dung}, status_code=429)

# -*- coding: utf-8 -*-
"""
BAO LOI TU DONG (Sentry - github.com/getsentry/sentry-python, MIT; 22/11/2026): loi 500 / ngoai le chua bat o may chu ->
gui ve Sentry (sentry.io hoac GlitchTip / Sentry tu chay) KEM traceback - khong can cho nguoi dung dan log (vd loi keo
tha 22/11/2026 chi lo ra khi nguoi dung bat ghi nhat ky).

CHI bat khi dat SENTRY_DSN. Rieng tu: send_default_pii=False, khong gui than yeu cau; loc_su_kien con bo cookie, header
(X-Phien, Authorization...), chuoi truy van, thong tin nguoi dung, bien cuc bo trong traceback truoc khi gui.
Cau hinh: SENTRY_DSN, SENTRY_MOI_TRUONG (vd may-ca-nhan / demo), SENTRY_TRACES (ty le do hieu nang, mac dinh 0).
"""
import os

AN = "[đã ẩn]"
GIU_HEADER = {"content-type", "user-agent", "accept", "content-length"}


def loc_su_kien(su_kien, hint=None):  # noqa: ARG001
    """before_send: bo du lieu ca nhan / noi dung nguoi dung nhap khoi su kien loi."""
    req = su_kien.get("request")
    if isinstance(req, dict):
        for k in ("data", "cookies", "query_string", "env"):
            if k in req:
                req[k] = AN
        if isinstance(req.get("headers"), dict):
            req["headers"] = {k: (v if str(k).lower() in GIU_HEADER else AN) for k, v in req["headers"].items()}
    su_kien.pop("user", None)
    for ex in (su_kien.get("exception") or {}).get("values") or []:
        for fr in (ex.get("stacktrace") or {}).get("frames") or []:
            fr.pop("vars", None)
    for bc in (su_kien.get("breadcrumbs") or {}).get("values") or []:
        if isinstance(bc.get("data"), dict):
            bc["data"] = {k: AN for k in bc["data"]}
    return su_kien


def bat():
    """khoi tao Sentry neu co SENTRY_DSN -> True / False. Goi TRUOC khi tao ung dung FastAPI."""
    dsn = os.environ.get("SENTRY_DSN", "").strip()
    if not dsn:
        return False
    import sentry_sdk
    sentry_sdk.init(dsn=dsn, send_default_pii=False, include_local_variables=False, max_request_body_size="never",
                    traces_sample_rate=float(os.environ.get("SENTRY_TRACES", "0") or 0),
                    environment=os.environ.get("SENTRY_MOI_TRUONG", "may-ca-nhan"), before_send=loc_su_kien)
    return True

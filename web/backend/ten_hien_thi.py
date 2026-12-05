# -*- coding: utf-8 -*-
"""
LOP TEN HIEN THI (17/11/2026): mot so diem trong danh muc co ten tieng Anh (nguon "tim them" Wikivoyage / OSM / Overture:
"Phuc Kien Assembly Hall", "Bao Quoc Pagoda"...). Ten diem la KHOA noi du lieu o nhieu tep (vector, thong ke hanh vi,
gio mo cua, lich da luu trong tai_khoan.db...) nen KHONG doi ten goc. Lop nay chi doi khi hien thi:
  - phan hoi /api/* (tru /api/qt/* - quan tri thay ten goc): JSON va van ban (lich .ics / .md) -> ten goc thay bang ten Viet;
  - yeu cau gui len (JSON) -> ten Viet doi NGUOC ve ten goc (ten trong lich da luu, cau nguoi dung go co ten Viet...).
Ban do doc tu data_vn/toan_quoc/ten_hien_thi.csv (vung, ten, ten_hien_thi, nguon) - moi dong DA DUYET: 2 dong co nguon
co cau truc (Wikidata / vi.wikipedia); 67 dong (20/11/2026, nguoi dung yeu cau sua ten tieng Anh) la ten tieng Viet quen dung /
them dau / bo phan tieng Anh, ghi ro trong cot nguon. Ten thuong hieu (VinWonders, Helio Center...) giu nguyen; ban tieng
Anh TRUNG voi diem tieng Viet da co (Son Doong Cave / Hang Sơn Đoòng...) khong doi (se thanh 2 diem cung ten).
An toan khi thay chuoi: chi nhan dong ma ten goc va ten hien thi deu KHONG la chuoi con cua ten diem khac, khong trung ten
diem khac, khong chua dau nhay / gach cheo (thay tren van ban JSON tho khong lam hong cu phap).
"""
import csv
import json
import os
import re

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F_TEN = os.path.join(GOC, "data_vn", "toan_quoc", "ten_hien_thi.csv")
F_DD = os.path.join(GOC, "ung_dung", "dia_diem_app_mo_rong.csv")


def nap_ban_do(f_ten=F_TEN, f_dd=F_DD):
    """-> {ten goc: ten hien thi} da loc an toan."""
    if not os.path.exists(f_ten):
        return {}
    with open(f_dd, encoding="utf-8") as fh:
        moi_ten = {r["ten"] for r in csv.DictReader(fh)}
    with open(f_ten, encoding="utf-8") as fh:
        ds = [(r["ten"].strip(), r["ten_hien_thi"].strip()) for r in csv.DictReader(fh) if r.get("ten_hien_thi", "").strip()]
    # ten goc nam TRONG ten diem khac CUNG duoc doi (vd "Long Beach" trong "Long Beach - Bãi Sao") van an toan: regex
    # thay chuoi DAI NHAT truoc. Lap den khi on dinh (bo 1 dong co the lam dong khac het an toan).
    nhan = {cu for cu, _ in ds}
    while True:
        out = {}
        for cu, moi in ds:
            khac = moi_ten - {cu}
            if (cu not in moi_ten or moi in moi_ten or any(c in s for s in (cu, moi) for c in '"\\')
                    or any(moi in t for t in khac) or any(cu in t for t in khac - nhan)):
                continue
            out[cu] = moi
        if set(out) == nhan:
            break
        nhan = set(out)
    for cu, moi in ds:
        if cu not in out:
            print("Bo qua ten hien thi khong an toan:", cu, "->", moi)
    return out


class LopTenHien:
    """middleware ASGI: doi ten goc <-> ten hien thi tren /api/* (tru /api/qt/*)."""

    def __init__(self, app, ban_do=None):
        self.app = app
        self.xuoi = nap_ban_do() if ban_do is None else ban_do
        self.nguoc = {v: k for k, v in self.xuoi.items()}
        mau = lambda ds: re.compile("|".join(re.escape(x) for x in sorted(ds, key=len, reverse=True))) if ds else None
        self.re_xuoi, self.re_nguoc = mau(self.xuoi), mau(self.nguoc)

    def _doi(self, b, re_, bd):
        if re_ is None or not b:
            return b
        try:
            s = b.decode("utf-8")
        except UnicodeDecodeError:
            return b
        return re_.sub(lambda m: bd[m.group(0)], s).encode("utf-8")

    def _doi_json(self, b, re_, bd):
        """JSON gui len co the thoat Unicode (\\u0110...) -> doc thanh cau truc, doi tung chuoi, ghi lai."""
        if re_ is None or not b:
            return b
        try:
            x = json.loads(b)
        except ValueError:
            return self._doi(b, re_, bd)

        def di(v):
            if isinstance(v, str):
                return re_.sub(lambda m: bd[m.group(0)], v)
            if isinstance(v, list):
                return [di(t) for t in v]
            if isinstance(v, dict):
                return {k: di(t) for k, t in v.items()}
            return v
        return json.dumps(di(x), ensure_ascii=False).encode("utf-8")

    async def __call__(self, scope, receive, send):
        duong = scope.get("path", "")
        if scope["type"] != "http" or not self.xuoi or not duong.startswith("/api/") or duong.startswith("/api/qt/"):
            return await self.app(scope, receive, send)
        # yeu cau: gom than (JSON) -> doi nguoc ten hien thi ve ten goc
        than, con = b"", True
        while con:
            m = await receive()
            if m["type"] != "http.request":
                return await self.app(scope, lambda: m, send)
            than += m.get("body", b"")
            con = m.get("more_body", False)
        loai_yc = dict(scope.get("headers", [])).get(b"content-type", b"").decode("latin-1")
        if "json" in loai_yc:
            than = self._doi_json(than, self.re_nguoc, self.nguoc)
            scope = dict(scope, headers=[(k, v) for k, v in scope.get("headers", []) if k.lower() != b"content-length"]
                         + [(b"content-length", str(len(than)).encode())])
        da_gui = False

        async def nhan():
            nonlocal da_gui
            if not da_gui:
                da_gui = True
                return {"type": "http.request", "body": than, "more_body": False}
            return await receive()

        # phan hoi: JSON / van ban -> doi xuoi ten goc sang ten hien thi
        dau, khuc = None, []

        dong_su_kien = False

        async def gui(m):
            nonlocal dau, dong_su_kien
            if m["type"] == "http.response.start":
                if "text/event-stream" in dict(m.get("headers", [])).get(b"content-type", b"").decode("latin-1"):
                    dong_su_kien = True                # SSE (tro ly tra loi dan): chuyen thang, ten da doi trong su kien
                    return await send(m)
                dau = m
                return
            if dong_su_kien:
                return await send(m)
            if m["type"] != "http.response.body":
                return await send(m)
            khuc.append(m.get("body", b""))
            if m.get("more_body", False):
                return
            noi_dung = b"".join(khuc)
            hd = [(k, v) for k, v in dau.get("headers", []) if k.lower() != b"content-length"]
            loai = dict(hd).get(b"content-type", b"").decode("latin-1")
            if "json" in loai or loai.startswith("text/"):
                noi_dung = self._doi(noi_dung, self.re_xuoi, self.xuoi)
            await send({**dau, "headers": hd + [(b"content-length", str(len(noi_dung)).encode())]})
            await send({"type": "http.response.body", "body": noi_dung, "more_body": False})

        await self.app(scope, nhan, gui)

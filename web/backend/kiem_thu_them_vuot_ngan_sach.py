# -*- coding: utf-8 -*-
"""
KIEM THU THEM DIEM VUOT NGAN SACH (07/12/2026): nut "Thêm vào lịch" khi diem moi khong vua ngan sach -> KHONG tu vuot
ma tra 'xac_nhan' 2 phuong an (xep lai trong ngan sach / chap nhan vuot); nguoi dung chon -> ap dung dung phuong an.
Cau "thêm X" (sua_bang_cau / tro ly AI) giu cach cu (tu cho vuot + bao ly do).
CSDL TAM, khong Groq / Tavily / WeatherAPI, ANH_THEM=0.
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_them_vuot_ngan_sach.py
"""
import datetime as dt
import os
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_vns_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1", TY_GIA_FILE=os.path.join(tmp, "tg.json"),
                  OSRM_URL="", GIOI_HAN_TAT="1")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "VALHALLA_URL",
          "THOI_TIET_DU_PHONG"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""
os.environ.setdefault("TRO_LY_THONG_KE", "")
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


def diem(lich):
    return {m["ma"] for n in lich["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"}


with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    import ghi_hanh_vi as GHV
    assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB
    tim = lambda ten: next(k for k, d in enumerate(b.dd) if d["ten"] == ten)  # noqa: E731
    ma_ht, ma_lc, ma_dc = tim("Hòn Thơm"), tim("Làng Chài Hàm Ninh"), tim("Dinh Cậu")
    vung = b.dd[ma_ht]["vung"]
    ngay_di = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    lap = dict(tuyen=[vung], so_ngay=3, so_nguoi=2, ngan_sach=8e6, ngay_bd=ngay_di, so_thich=["Biển, đảo"],
               bat_buoc=[ma_lc, ma_dc])

    def lap_moi(ns, phien):
        H_ = {"x-phien": phien}
        r_ = c.post("/api/lap_lich", json=dict(lap, ngan_sach=ns), headers=H_)
        l_ = r_.json()
        if ma_ht in diem(l_):                               # Hon Thom da trong lich -> bo ra truoc
            l_ = c.post("/api/hanh_dong", json={"loai": "bo", "ma": ma_ht}, headers=H_).json()["lich"]
        return H_, main.ph(phien), l_

    NS = 8e6
    H, p, l0 = lap_moi(NS, "ktVns00000000001")
    kt("lap lich Phu Quoc 3 ngay 8 trieu (co 2 diem nguoi dung chon), chua co Hon Thom", not l0.get("loi")
       and {ma_lc, ma_dc} <= diem(l0) and ma_ht not in diem(l0), str(l0)[:200])
    kq_truoc, ls_truoc = p.kq, len(p.lich_su)

    # ---- 1) bam them -> chua doi lich, tra cac phuong an
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht}, headers=H)
    j = r.json()
    xn = j.get("xac_nhan") or {}
    kt("them Hon Thom vuot ngan sach -> tra xac_nhan, KHONG tra lich", r.status_code == 200 and xn and j.get("lich") is None,
       r.text[:300])
    kt("lich CHUA doi + khong ghi buoc hoan tac", p.kq is kq_truoc and len(p.lich_su) == ls_truoc)
    kt("xac_nhan co ten, ngan sach, tien toi diem, van_de = 'tien'", xn.get("ten") == "Hòn Thơm"
       and xn.get("ngan_sach") == NS and (xn.get("tien_toi") or 0) > 0 and xn.get("van_de") == "tien", str(xn)[:300])
    v = xn.get("vuot") or {}
    kt("phuong an 'vuot': tong > ngan sach, so vuot = tong - ngan sach, co danh sach diem bo", v and v["tong"] > NS
       and abs(v["vuot"] - (v["tong"] - NS)) < 1 and isinstance(v.get("bo"), list), str(v)[:300])
    h = xn.get("ha_muc") or {}
    kt("phuong an 'ha_muc': trong ngan sach, ghi ro ha khach san / an uong", h and h["tong"] <= NS + 1
       and any("Tiết kiệm" in x for x in h["doi"]) and h["ngay"] >= 1, str(h)[:300])
    xl = xn.get("xep_lai")
    kt("phuong an 'xep_lai': trong ngan sach, HOAC ly do khong xep lai duoc",
       (xl and xl["tong"] <= NS + 1) or (xl is None and xn.get("ly_do_xep_lai")), str(xn)[:400])
    ten_nd = {b.dd[ma_lc]["ten"], b.dd[ma_dc]["ten"]}
    kt("moi phuong an KHONG bo diem nguoi dung chon (bo lap lich coi bat buoc la mem khi thieu tien)",
       all(not (ten_nd & set(xn[k]["bo"])) for k in ("xep_lai", "ha_muc", "vuot") if xn.get(k)), str(xn)[:400])

    # ---- 2) chon 'vuot'
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht, "chon": "vuot"}, headers=H)
    j = r.json()
    kt("chon vuot -> Hon Thom vao lich, tong > ngan sach, thong bao noi vuot",
       r.status_code == 200 and ma_ht in diem(j["lich"]) and float(j["lich"]["tong"]) > NS
       and "vượt ngân sách" in j["thong_bao"], r.text[:300])
    kt("chon vuot -> giu 2 diem nguoi dung chon + ghi 1 buoc hoan tac", {ma_lc, ma_dc} <= diem(j["lich"])
       and len(p.lich_su) == ls_truoc + 1)
    kt("chon vuot -> tong dung nhu da bao truoc", abs(float(j["lich"]["tong"]) - v["tong"]) <= 1,
       f'{j["lich"]["tong"]} vs {v["tong"]}')
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht, "chon": "vuot"}, headers=H)
    kt("chon lai lan 2 (phuong an da dung) -> 400 het han", r.status_code == 400 and "hết hạn" in r.text, r.text[:200])

    # ---- 3) hoan tac -> them lai -> chon 'ha_muc'
    r = c.post("/api/hoan_tac", json={"so_thich": []}, headers=H)
    kt("hoan tac -> Hon Thom ra khoi lich", r.status_code == 200 and ma_ht not in diem(r.json()["lich"]), r.text[:200])
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht}, headers=H)
    h = (r.json().get("xac_nhan") or {}).get("ha_muc") or {}
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht, "chon": "ha_muc"}, headers=H)
    j = r.json()
    kt("chon ha_muc -> Hon Thom vao lich, tong <= ngan sach, khach san ha xuong tiet kiem",
       r.status_code == 200 and ma_ht in diem(j["lich"]) and float(j["lich"]["tong"]) <= NS + 1
       and p.yc.hang_ks == "tiet_kiem" and p.yc.muc_an == "tiet_kiem", r.text[:300])
    kt("chon ha_muc -> giu 2 diem nguoi dung chon; thong bao noi doi muc + trong ngan sach",
       {ma_lc, ma_dc} <= diem(j["lich"]) and "Tiết kiệm" in j["thong_bao"] and "trong ngân sách" in j["thong_bao"],
       j.get("thong_bao", ""))
    kt("chon ha_muc -> tong + diem bo dung nhu da bao truoc", h and abs(float(j["lich"]["tong"]) - h["tong"]) <= 1
       and all(t in j["thong_bao"] for t in h["bo"]), str(h)[:300])
    # 3b) (07/12/2026, loi trong video v5) sau khi them Hon Thom, cau "thêm Y" (tro ly) KHONG duoc thay mat Hon Thom
    ma_y = next((g["ma"] for g in (j["lich"].get("goi_y_them") or []) if g["ma"] not in diem(j["lich"])), None)
    if ma_y is not None:
        o = dv.hanh_dong(p, "them", ma_y, 0, [], luu=False)
        kt("cau 'thêm Y' sau khi them Hon Thom -> giu Hon Thom + 2 diem nguoi dung chon",
           {ma_ht, ma_lc, ma_dc} <= diem(o["lich"]) and ma_y in diem(o["lich"]), o.get("thong_bao", "")[:300])

    # ---- 4) ngan sach 12 trieu: phuong an 'xep_lai' (chi bo / thay diem, giu muc chi)
    H4, p4, l4 = lap_moi(12e6, "ktVns00000000004")
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht}, headers=H4)
    xn = r.json().get("xac_nhan") or {}
    if r.json().get("lich") and not xn:
        kt("(12 trieu: Hon Thom vua ngan sach -> them thang, khong can xep lai)", ma_ht in diem(r.json()["lich"]))
    elif xn.get("xep_lai"):
        xl = xn["xep_lai"]
        r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht, "chon": "xep_lai"}, headers=H4)
        j = r.json()
        kt("chon xep_lai -> Hon Thom vao dung ngay, tong <= ngan sach, giu muc chi",
           r.status_code == 200 and ma_ht in diem(j["lich"]) and float(j["lich"]["tong"]) <= 12e6 + 1
           and p4.yc.hang_ks == "3sao"
           and any(m.get("ma") == ma_ht for m in j["lich"]["ngay"][xl["ngay"] - 1]["muc"]), r.text[:300])
        kt("chon xep_lai -> giu 2 diem nguoi dung chon; thong bao 'trong ngân sách' + diem bo",
           {ma_lc, ma_dc} <= diem(j["lich"]) and "trong ngân sách" in j["thong_bao"]
           and all(t in j["thong_bao"] for t in xl["bo"]), j.get("thong_bao", ""))
    else:
        kt("(12 trieu: khong co phuong an xep lai -> phai co ly do)", bool(xn.get("ly_do_xep_lai"))
           or "Không xếp được" in (r.json().get("thong_bao") or ""), r.text[:300])

    # ---- 4b) diem vua "Bỏ" (nam trong tranh) -> them lai van xep duoc (go khoi tranh)
    H8, p8, l8 = lap_moi(40e6, "ktVns00000000008")
    k8 = next(k for k in diem(l8) if k not in (ma_lc, ma_dc))
    c.post("/api/hanh_dong", json={"loai": "bo", "ma": k8}, headers=H8)
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": k8}, headers=H8)
    j = r.json()
    xn = j.get("xac_nhan")
    if xn:                                   # ngay da kin gio (khong phai thieu tien) -> chi hoi bo bot diem khac
        kt("ngan sach rong nhung ngay kin gio -> van_de 'gio', chi co phuong an xep_lai (khong hoi vuot / ha muc)",
           xn["van_de"] == "gio" and xn.get("xep_lai") and not xn.get("vuot") and not xn.get("ha_muc"), str(xn)[:300])
        j = c.post("/api/hanh_dong", json={"loai": "them", "ma": k8, "chon": "xep_lai"}, headers=H8).json()
    kt("bo 1 diem roi them lai -> diem quay lai lich (khong con bi tranh)",
       k8 in diem(j.get("lich") or {"ngay": []}) and k8 not in p8.yc.tranh, str(j)[:300])

    # ---- 5) lich doi sau khi de xuat -> phuong an cu het han
    H5, p5, l5 = lap_moi(NS, "ktVns00000000005")
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht}, headers=H5)
    kt("them -> hoi xac nhan", bool(r.json().get("xac_nhan")))
    k_bo = next(k for k in diem(l5) if k not in (ma_lc, ma_dc))
    c.post("/api/hanh_dong", json={"loai": "bo", "ma": k_bo}, headers=H5)
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht, "chon": "vuot"}, headers=H5)
    kt("lich vua doi (bo 1 diem) -> phuong an cu het han (400)", r.status_code == 400, r.text[:200])

    # ---- 6) diem vua ngan sach -> them ngay, khong hoi
    H6, p6, l6 = lap_moi(40e6, "ktVns00000000006")
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_ht}, headers=H6)
    j = r.json()
    kt("ngan sach rong (40 trieu) -> them thang, khong hoi", r.status_code == 200 and not j.get("xac_nhan")
       and ma_ht in diem(j["lich"]), r.text[:300])

    # ---- 7) cau "thêm X" (sua_bang_cau / tro ly) giu cach cu: tu vuot + bao ly do
    H7, p7, l7 = lap_moi(NS, "ktVns00000000007")
    out = dv.hanh_dong(p7, "them", ma_ht, 0, [], luu=False)
    kt("goi khong hoi_vuot (duong cau / tro ly) -> khong tra xac_nhan, Hon Thom vao lich, bao VƯỢT",
       not out.get("xac_nhan") and ma_ht in diem(out["lich"]) and "VƯỢT ngân sách" in out["thong_bao"], str(out)[:300])

print(f"\n{dem[1]}/{dem[0]} phep thu dat")
sys.exit(0 if dem[0] == dem[1] else 1)

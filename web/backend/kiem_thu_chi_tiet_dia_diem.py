"""KIEM THU CHI TIET DIA DIEM (21/11/2026): bo suu tap anh, gioi thieu Wikipedia, anh + tom tat trong lich, bo sung anh
Commons (anh_them.py - Commons GIA, khong goi mang). CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_chi_tiet_dia_diem.py"""
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_ct_")
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["CAU_HINH_EMAIL"] = os.path.join(tmp, "email.json")
os.environ["ANH_THEM_CACHE"] = os.path.join(tmp, "anh_them.json")
os.environ["ANH_THEM"] = "0"
os.environ["KHAM_PHA_BO_SUNG"] = "0"          # 05/12/2026: kiem co che CU tren du lieu goc (anh / mo ta bo sung
#                                              kiem rieng o kiem_thu_anh_mo_ta_bo_sung.py)
os.environ.setdefault("TU_BAT_NHUNG", "0")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import anh_them  # noqa: E402
import main  # noqa: E402

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


class _Rp:
    def __init__(self, j):
        self._j = j

    def raise_for_status(self):
        pass

    def json(self):
        return self._j


def trang(tieu_de, mime="image/jpeg", i=1):
    return {"title": tieu_de, "index": i, "imageinfo": [{"mime": mime, "extmetadata": {
        "Artist": {"value": "<a href='x'>Tác giả A</a>"}, "LicenseShortName": {"value": "CC BY-SA 4.0"}}}]}


with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktChiTiet000001"}
    ma = lambda vung, ten: next(k for k, d in enumerate(dv.b.dd) if d["vung"] == vung and d["ten"] == ten)  # noqa: E731
    vm, cc, dn = ma("ha_noi", "Văn Miếu Quốc Tử Giám"), ma("da_nang_hoi_an", "Chùa Cầu (Cầu Nhật Bản)"), \
        ma("hue", "Đại Nội – Kinh thành Huế")

    # 1) Van Mieu: bo suu tap + gioi thieu tieng Viet
    r = c.get(f"/api/dia_diem/{vm}", headers=H).json()
    ds = r.get("anh_ds") or []
    kt("Van Mieu: >= 3 anh Commons (url 1024 + anh nho 240 + tac gia + giay phep)", len(ds) >= 3 and all(
        a["url"].startswith("https://commons.wikimedia.org/") and "width=1024" in a["url"] and "width=240" in a["nho"]
        and a["giay_phep"] for a in ds), [len(ds), ds[:1]])
    kt("Van Mieu: anh dai dien = anh dau bo suu tap", r.get("anh") and ds and
       r["anh"]["trang"] == ds[0]["trang"], (r.get("anh"), ds[:1]))
    gt = r.get("gioi_thieu") or {}
    kt("Van Mieu: gioi thieu Wikipedia tieng Viet, <= 900 ky tu, co url + giay phep",
       gt.get("ngon_ngu") == "vi" and gt.get("url", "").startswith("https://vi.wikipedia.org/")
       and 50 < len(gt.get("noi_dung", "")) <= 902 and gt.get("giay_phep") == "CC BY-SA 4.0", gt)
    kt("tom tat = cau dau, <= 220 ky tu", gt.get("tom_tat") and len(gt["tom_tat"]) <= 222
       and gt["noi_dung"].startswith(gt["tom_tat"].rstrip(".…").rstrip()[:40]), gt.get("tom_tat"))
    # 2) cap da biet SAI (Chua Cau -> bai Bao tang Sa Huynh) bi bo; Dai Noi -> 'Hoang thanh Hue'
    r = c.get(f"/api/dia_diem/{cc}", headers=H).json()
    kt("Chua Cau: KHONG gan bai Wikipedia sai (Bao tang Sa Huynh)", not r.get("gioi_thieu"), r.get("gioi_thieu"))
    r = c.get(f"/api/dia_diem/{dn}", headers=H).json()
    kt("Dai Noi: gioi thieu 'Hoang thanh Hue'", (r.get("gioi_thieu") or {}).get("tieu_de") == "Hoàng thành Huế",
       r.get("gioi_thieu"))
    # (07/12/2026) diem khong co anh that -> 1 ANH MINH HOA (anh diem cung loai, cung vung, minh_hoa=True) -> chi dem anh that
    so_anh_dn = len([a for a in r.get("anh_ds") or [] if not a.get("minh_hoa")])
    kt("ANH_THEM=0: khong tim them (Dai Noi giu anh thu san)", so_anh_dn == len(dv.kp.anh_ds(dn)), so_anh_dn)
    mh = [a for a in r.get("anh_ds") or [] if a.get("minh_hoa")]
    kt("anh minh hoa: chi khi khong co anh that, ghi ten diem trong anh (khac diem nay)",
       (not mh) if dv.kp.anh_ds(dn) else (len(mh) == 1 and mh[0].get("chup") and mh[0]["chup"] != r.get("ten")), mh)

    # 2b) TACH SONG HUONG (21/11/2026): "Song Huong" = dao bo song MIEN PHI (diem cu, chi so khong doi); "Di thuyen rong
    # tren song Huong" = diem them tinh (dia_diem_them_tinh.csv), gia CA THUYEN 700.000 d, an (chi xep khi nguoi dung chon)
    sh = ma("hue", "Sông Hương")
    tr = ma("hue", "Đi thuyền rồng trên sông Hương")
    r = c.get(f"/api/dia_diem/{sh}", headers=H).json()
    kt("Song Huong (dao bo song): mien phi, khong phai gia thuyen", r.get("gia") == 0 and not r.get("gia_don_vi")
       and r.get("gia_trang_thai", "").startswith("miễn phí") and dv.b.tien_ve(sh, 4) == 0, r.get("gia_trang_thai"))
    kt("Song Huong giu nguyen chi so cu (< so diem ra soat)", sh < dv.b.n_ra_soat, sh)
    r = c.get(f"/api/dia_diem/{tr}", headers=H).json()
    kt("Thuyen rong: diem moi cuoi danh muc, 700.000 d/thuyen, co nguon", tr >= len(dv.b.dd) - 50 and r.get("gia") == 700000
       and r.get("gia_don_vi") == "thuyền" and "webdulichmientrung" in r.get("nguon", ""), {k: r.get(k) for k in (
           "gia", "gia_don_vi", "gia_trang_thai")})
    kt("Thuyen rong: 4 nguoi = 1 thuyen 700.000 d", dv.b.tien_ve(tr, 4) == 700000, dv.b.tien_ve(tr, 4))
    tdd = dv.the_dia_diem(tr, [])
    kt("the dia diem thuyen rong (Kham pha): co gia_don_vi", tdd.get("gia_don_vi") == "thuyền", tdd)
    import tro_ly_ai as T_
    ct_ = T_.TroLy(dv, lambda *a_: {"role": "assistant", "content": "x"}).cc_chi_tiet_dia_diem(tr)
    kt("tro ly: ghi ro 'giá thuê CẢ THUYỀN ... không phải vé mỗi người'", "CẢ THUYỀN" in ct_.get("don_vi_gia", ""), ct_)
    lich_ = lambda bb: [m["ten"] for n in c.post("/api/lap_lich", json={  # noqa: E731
        "tuyen": ["hue"], "so_ngay": 3, "so_nguoi": 2, "ngan_sach": 8000000, "ngay_bd": "2026-12-10", "bat_buoc": bb},
        headers=H).json()["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"]
    l0 = lich_([])
    kt("lich mac dinh: KHONG tu xep thuyen rong (diem an)", "Đi thuyền rồng trên sông Hương" not in l0, l0)
    l1 = lich_([tr])
    kt("chon thuyen rong -> co thuyen, KHONG xep them dao bo Song Huong (trung trai nghiem)",
       "Đi thuyền rồng trên sông Hương" in l1 and "Sông Hương" not in l1, [t for t in l1 if "Hương" in t])
    l2 = lich_([tr, sh])
    kt("chon CA HAI -> xep ca hai", "Đi thuyền rồng trên sông Hương" in l2 and "Sông Hương" in l2,
       [t for t in l2 if "Hương" in t])
    r = c.get("/api/tim_diem", params={"vung": "hue", "q": "thuyền rồng"}, headers=H).json()
    kt("tim 'thuyen rong' o Kham pha -> thay diem moi", "Đi thuyền rồng trên sông Hương" in str(r)[:3000])
    rd = ma("da_nang_hoi_an", "Rừng Dừa Bảy Mẫu") if any(d["ten"] == "Rừng Dừa Bảy Mẫu" and d["vung"] == "da_nang_hoi_an"
                                                         for d in dv.b.dd) else None
    if rd is not None:
        kt("Rung Dua Bay Mau: thung 2 khach -> 5 nguoi = 3 thung", dv.b.tien_ve(rd, 5) == 3 * dv.b.gia_1(rd)
           and c.get(f"/api/dia_diem/{rd}", headers=H).json().get("suc_chua") == 2)

    # 3) lich: moi diem co anh (neu co), tom_tat (gioi thieu tieng Viet) + so_anh
    r = c.post("/api/mot_cau", json={"cau": "Hà Nội 2 ngày 2 người 5 triệu thích văn hóa lịch sử",
                                     "ngay_bd": "2026-12-10"}, headers=H).json()
    dd_lich = [m for n in r.get("lich", {}).get("ngay", []) for m in n.get("muc", []) if m.get("loai_nut") == "dia_danh"]
    kt("lich: moi dia danh co truong so_anh (int) + tom_tat (chuoi / null)", dd_lich and all(
        isinstance(m.get("so_anh"), int) and "tom_tat" in m for m in dd_lich), [list(m) for m in dd_lich[:1]])
    kt("lich: >= 1 diem co tom_tat + anh", any(m.get("tom_tat") and m.get("anh") for m in dd_lich),
       [(m["ten"], bool(m.get("anh")), m.get("tom_tat")) for m in dd_lich])

    # 4) bo sung anh Commons (requests GIA): loc theo ten, bo svg, luu dem, loi mang -> giu anh thu san
    goi = []
    tra = {"query": {"pages": {
        "1": trang("File:Hue Imperial City gate.jpg", i=1),
        "2": trang("File:Hué, Citadel, Imperial Enclosure, Thai Hoa Palace.jpg", i=2),
        "3": trang("File:Pho bo Hue ngon.jpg", i=3),                 # chi trung 'hue' -> loai
        "4": trang("File:Imperial City map.svg", "image/svg+xml", 4),
        "5": trang("File:Hoang thanh Hue 2020.jpg", i=5)}}}
    get_cu = anh_them.requests.get
    anh_them.requests.get = lambda url, params=None, headers=None, timeout=None: (goi.append((url, params, headers)),
                                                                                  _Rp(tra))[1]
    os.environ["ANH_THEM"] = "1"
    try:
        anh_them._bo_nho = None
        r = c.get(f"/api/dia_diem/{dn}", headers=H).json()
        ten = [a["trang"].rsplit("File:", 1)[-1] for a in r.get("anh_ds", []) if a.get("bo_sung")]
        kt("Commons: chi nhan anh trung ten (bo 'Pho bo Hue', bo .svg)",
           len(ten) == 3 and not any("Pho" in t or ".svg" in t for t in ten), ten)
        p_ = goi[-1][1] if goi else {}
        kt("Commons: chi gui toa do + ban kinh (geosearch tep anh), User-Agent chung khong email",
           p_.get("generator") == "geosearch" and "|" in p_.get("ggscoord", "") and p_.get("ggsnamespace") == 6
           and "@" not in goi[-1][2]["User-Agent"], p_)
        kt("Commons: tac gia bo the HTML, co giay phep", all("<" not in a["tac_gia"] and a["giay_phep"]
                                                             for a in r.get("anh_ds", []) if a.get("bo_sung")))
        n0 = len(goi)
        c.get(f"/api/dia_diem/{dn}", headers=H)
        kt("Commons: lan 2 dung luu dem (khong goi lai)", len(goi) == n0)
        anh_them._bo_nho = None
        kt("Commons: luu dem ghi ra tep (doc lai sau khoi dong)", str(int(float(dv.b.dd[dn]["ma_dd"])))
           in anh_them._doc())
        r = c.get(f"/api/dia_diem/{vm}", headers=H).json()
        kt("Commons: diem da du anh (Van Mieu) -> khong goi", len(goi) == n0, len(goi))
        # lich: diem chua co anh -> tai ngam Commons; lap lai -> anh nho lay tu luu dem
        anh_them._bo_nho = {}
        tra["query"]["pages"] = {"1": trang("File:Hue Imperial City gate.jpg", i=1)}
        cau_ = {"cau": "Huế 2 ngày 2 người 4 triệu thích văn hóa lịch sử", "ngay_bd": "2026-12-10"}
        r1 = c.post("/api/mot_cau", json=cau_, headers=H).json()
        for _ in range(40):
            if not anh_them._dang_tai:
                break
            time.sleep(0.25)
        thieu = [m for n in r1["lich"]["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"
                 and (not m.get("anh") or m["anh"].get("minh_hoa")) and int(float(dv.b.dd[m["ma"]]["ma_dd"])) >= 0]
        kt("lich: diem thieu anh -> da tai ngam vao luu dem", thieu and all(
            str(int(float(dv.b.dd[m["ma"]]["ma_dd"]))) in anh_them._doc() for m in thieu), [m["ten"] for m in thieu])
        r2 = c.post("/api/mot_cau", json=cau_, headers=H).json()
        co = [m for n in r2["lich"]["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh" and m.get("anh")]
        kt("lich lan 2: anh nho lay tu luu dem Commons (khong goi them)", any((m["anh"] or {}).get("bo_sung") for m in co),
           [(m["ten"], m.get("anh")) for m in co][:4])
        anh_them.requests.get = lambda *a, **k: (_ for _ in ()).throw(anh_them.requests.ConnectionError("x"))
        anh_them._bo_nho = {}
        r = c.get(f"/api/dia_diem/{dn}", headers=H)
        kt("Commons: loi mang -> trang chi tiet van 200, giu anh thu san", r.status_code == 200 and
           len([a for a in r.json().get("anh_ds", []) if not a.get("minh_hoa")]) == len(dv.kp.anh_ds(dn)), r.status_code)
    finally:
        anh_them.requests.get = get_cu
        os.environ["ANH_THEM"] = "0"
print(f"\n{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

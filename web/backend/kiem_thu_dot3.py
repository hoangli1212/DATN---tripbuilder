# -*- coding: utf-8 -*-
"""
KIEM THU DOT 3 (23/11/2026): thang nen di, di dau gan nha, ke hoach B khi mua, binh minh / hoang hon, dau chan carbon,
2 cong cu moi cua tro ly AI. (Ban do ca chuyen + cau tieng Viet thong dung chi o trinh duyet -> kiem_thu_giao_dien.py.)
CSDL TAM, khong goi WeatherAPI (bo WEATHERAPI_KEY, luu dem thoi tiet tam), khong Groq / Tavily, ANH_THEM=0.
Gio mat troi doi chieu sunrise-sunset.org (tra 23/11/2026, gio Viet Nam).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_dot3.py
"""
import datetime as dt
import os
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_d3_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1", TY_GIA_FILE=os.path.join(tmp, "tg.json"),
                  OSRM_URL="", SO_LOI_GIAI="150")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "VALHALLA_URL", "THOI_TIET_DU_PHONG", "GIOI_HAN_TAT"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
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


def phut(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


hn = dt.date.today()
with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    import ghi_hanh_vi as GHV
    assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB

    # ------------------------------------------------------------------ 1) BINH MINH / HOANG HON (NOAA)
    import mat_troi as MT
    # doi chieu sunrise-sunset.org (UTC -> +7): (lat, lon, ngay, moc phut, lan phut)
    THAM_CHIEU = [(21.0285, 105.8542, "2026-06-21", 5 * 60 + 15.95, 18 * 60 + 40.72),     # Ha Noi ha chi
                  (16.467, 107.596, "2026-12-21", 6 * 60 + 13.05, 17 * 60 + 22.0),         # Hue dong chi
                  (10.7769, 106.7009, "2026-03-20", 5 * 60 + 57.38, 18 * 60 + 4.08)]       # TP HCM xuan phan
    lech = [max(abs(MT.mat_troi(la, lo, d)["phut_moc"] - m), abs(MT.mat_troi(la, lo, d)["phut_lan"] - l))
            for la, lo, d, m, l in THAM_CHIEU]
    kt("gio mat troi lech sunrise-sunset.org <= 2 phut (Ha Noi ha chi, Hue dong chi, TP HCM xuan phan)", max(lech) <= 2,
       str([round(x, 2) for x in lech]))
    he, dong = MT.mat_troi(21.0285, 105.8542, "2026-06-21"), MT.mat_troi(21.0285, 105.8542, "2026-12-21")
    kt("ngay he dai hon ngay dong; gio vang = 1 gio truoc hoang hon",
       phut(he["lan"]) - phut(he["moc"]) > phut(dong["lan"]) - phut(dong["moc"])
       and he["gio_vang_chieu"].endswith(he["lan"]) and phut(he["gio_vang_chieu"][:5]) == phut(he["lan"]) - 60)

    # ------------------------------------------------------------------ 2) THANG NEN DI
    import thoi_diem_di as TD
    r = c.get("/api/thang_nen_di", params={"vung": "hue"})
    t = r.json()
    hue = {x["thang"]: x for x in t["thang"]}
    kt("Hue: 12 thang, co mua / nhiet do that (ERA5), co nguon", r.status_code == 200 and len(t["thang"]) == 12
       and all(x["mua_mm"] is not None and x["tmax"] is not None for x in t["thang"]) and "ERA5" in t["nguon"])
    kt("Hue thang 10 mua bao -> khong hop; thang hop khong roi vao thang mua bao (theo ERA5)",
       hue[10]["muc"] == "khong_hop" and "bao" in hue[10]["ma_ly_do"] and t["thang_hop"]
       and not set(t["thang_hop"]) & {m for m in range(1, 13) if b.danh_gia_thang("hue", m)["bao"]}
       and t["thang_hop"] == [x["thang"] for x in t["thang"] if x["muc"] == "hop"],
       str({m: hue[m]["muc"] for m in (9, 10, 11, 12)}) + str(t["thang_hop"]))
    ok_ = True
    for v in ("hue", "nha_trang", "phu_quoc", "ha_long", "sa_pa"):
        for m in range(1, 13):
            dg = b.danh_gia_thang(v, m)
            mm = TD.muc_thang(dv, v, m)["muc"]
            ok_ &= (mm == "khong_hop") == bool(dg["bao"] or dg["bien"] == "dong")
    kt("'khong hop' dung khi va chi khi bo lap lich coi la mua bao / bien dong (5 vung x 12 thang)", ok_)
    sp = {x["thang"]: x for x in TD.thang_nen_di(dv, "sa_pa")["thang"]}
    kt("Sa Pa thang 1: lanh (trua < 18 do) ghi ro", "lanh" in sp[1]["ma_ly_do"] and sp[1]["tmax"] < 18, str(sp[1]))
    pq = TD.thang_nen_di(dv, "phu_quoc")["thang"]
    kt("Phu Quoc: co thang hop tam bien", any("bien_tot" in x["ma_ly_do"] for x in pq))
    nam_tet, le_tet, _ = TD.le_thang(2, dt.date(2026, 11, 23))
    nam9, le9, _ = TD.le_thang(9, dt.date(2026, 11, 23))
    nam4, le4, _ = TD.le_thang(4, dt.date(2026, 11, 23))
    kt("ngay le lan toi: T2/2027 co Tet (gop 'Mung hai...'), T9/2027 Quoc khanh, T4/2027 Gio To + 30/4 (bo 'nghi bu')",
       nam_tet == 2027 and le_tet == ["Tết Nguyên Đán"] and nam9 == 2027 and "Quốc khánh" in le9
       and nam4 == 2027 and "Ngày Giỗ Tổ Hùng Vương" in le4 and "Ngày Chiến thắng" in le4
       and not any("nghỉ bù" in x or x.startswith("Ngày nghỉ") for x in le4 + le9), f"{le_tet} {le9} {le4}")
    kt("thang co le dai / he -> dong khach", all(x["dong_khach"] for x in t["thang"] if x["thang"] in (6, 7, 8, 9)))
    kt("vung khong co -> 404", c.get("/api/thang_nen_di", params={"vung": "khong_co"}).status_code == 404)

    # ------------------------------------------------------------------ 3) DI DAU GAN NHA
    r = c.post("/api/di_dau_gan", json={"tu": "ha_noi", "so_ngay": 2, "so_nguoi": 2})
    g = r.json()
    ma_ = [x["ma"] for x in g.get("ds", [])]
    kt("tu Ha Noi 2 ngay: <= 5 gio di, khong goi y chinh Ha Noi, co Ninh Binh", r.status_code == 200 and g["gio_toi_da"] == 5
       and all(x["gio"] <= 5 for x in g["ds"]) and "ha_noi" not in ma_ and "ninh_binh" in ma_, str(ma_))
    kt("tong = di lai khu hoi + o an + ve; cau lap lich co 'tu Ha Noi'",
       all(abs(x["tong"] - (x["di_lai"] + x["o_an"] + x["ve"])) <= 2 for x in g["ds"])
       and all(x["cau"].endswith("từ Hà Nội") and f"{g['so_ngay']} ngày" in x["cau"] for x in g["ds"]), g["ds"][0]["cau"])
    kt("xep: hop thoi tiet truoc, roi gan hon", [TD.MUC_THU_TU[x["muc"]] for x in g["ds"]]
       == sorted(TD.MUC_THU_TU[x["muc"]] for x in g["ds"]))
    kt("mac dinh di thu Bay toi", dt.date.fromisoformat(g["ngay_bd"]).weekday() == 5 and dt.date.fromisoformat(g["ngay_bd"]) > hn)
    g2 = TD.di_dau_gan(dv, "ha_noi", 2, 2, ngan_sach=1_000_000, du_bao=False)
    kt("ngan sach 1 trieu -> danh dau vuot ngan sach", g2["ds"] and all(x["vuot_ngan_sach"] for x in g2["ds"]))
    g3 = TD.di_dau_gan(dv, "tinh:24", 2, 2, du_bao=False)
    kt("tu tinh Bac Ninh -> tinh tu khu Ha Noi (ghi ro), cau co 'tu Bac Ninh'", g3["tu"] == "ha_noi" and "gần Bắc Ninh" in
       g3["ghi_chu"] and g3["ds"][0]["cau"].endswith("từ Bắc Ninh"), str(g3.get("ghi_chu")))
    kt("go ten 'Hà Nội' / 'ha noi' -> nhan ra", TD.di_dau_gan(dv, "Hà Nội", 2, 2, du_bao=False)["tu"] == "ha_noi"
       and TD.di_dau_gan(dv, "ha noi", 2, 2, du_bao=False)["tu"] == "ha_noi")
    kt("noi di la / so ngay qua lon -> 400 / 422", c.post("/api/di_dau_gan", json={"tu": "sao hỏa"}).status_code == 400
       and c.post("/api/di_dau_gan", json={"tu": "ha_noi", "so_ngay": 9}).status_code == 422)
    goc_nd = thoi_tiet.ngay_du_bao
    thoi_tiet.ngay_du_bao = lambda v, ng: dict(mo_ta="Nắng", tmin=20.0, tmax=28.0, p_mua=0.1)
    g4 = TD.di_dau_gan(dv, "ha_noi", 2, 2, ngay_bd=(hn + dt.timedelta(days=3)).isoformat())
    thoi_tiet.ngay_du_bao = goc_nd
    kt("ngay di trong 10 ngay -> kem du bao (gia) cho cac vung dau", g4["ds"] and g4["ds"][0].get("du_bao", {}).get("tmax") == 28.0)
    H = {"x-phien": "ktDot3000000001"}
    c.post("/api/dong_y", json={"dong_y": True}, headers=H)
    r = c.post("/api/mot_cau", json={"cau": g["ds"][0]["cau"], "ngay_bd": g["ngay_bd"]}, headers=H)
    l = r.json().get("lich") or {}
    kt("bam 'Lap lich' (cau goi y) -> lich dung vung + chang di tu Ha Noi", r.status_code == 200 and l
       and l["tuyen"][0]["ma"] == g["ds"][0]["ma"] and (l["ngay"][0].get("di_chuyen") or {}).get("tu") == "Hà Nội",
       r.text[:200])
    main.limiter.reset()

    # ------------------------------------------------------------------ 4) KE HOACH B KHI MUA
    from lap_lich_vn import NHOM_NGOAI_TROI, NHOM_TRONG_NHA
    H2 = {"x-phien": "ktDot3000000002"}
    ngay_di = (hn + dt.timedelta(days=30)).isoformat()
    l = c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 7 triệu", "ngay_bd": ngay_di}, headers=H2).json()["lich"]
    trong = {m["ma"] for n in l["ngay"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"}
    co_pa = [n for n in l["ngay"] if n.get("phuong_an_mua")]
    kt("ngay co diem ngoai troi -> phuong an mua (diem trong nha)", co_pa and all(
        x["nhom"] in NHOM_TRONG_NHA for n in co_pa for x in n["phuong_an_mua"]["ds"]), str([n.get("phuong_an_mua") for n in l["ngay"]])[:300])
    kt("diem thay: khong trung lich, <= 10 km, mo cua hom do, liet ke dung diem ngoai troi", all(
        x["ma"] not in trong and x["km"] <= 10 and b.dd[0] is not None for n in co_pa for x in n["phuong_an_mua"]["ds"])
       and all(set(n["phuong_an_mua"]["ngoai_troi"]) == {m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"
                                                         and m.get("nhom") in NHOM_NGOAI_TROI} for n in co_pa))
    kt("ngay khong co diem ngoai troi -> khong co phuong an mua", all(not n.get("phuong_an_mua") for n in l["ngay"]
                                                                     if not any(m.get("nhom") in NHOM_NGOAI_TROI for m in n["muc"]
                                                                                if m.get("loai_nut") == "dia_danh")))
    import gan_toi as GT
    k_bt = next(k for k in b.dia_diem_vung("hue") if b.dd[k]["nhom"] in NHOM_TRONG_NHA)
    chi_trong = [dict(loai_nut="dia_danh", ma=k_bt, ten=b.dd[k_bt]["ten"], nhom=b.dd[k_bt]["nhom"], lat=b.dd[k_bt]["lat"],
                      lon=b.dd[k_bt]["lon"])]
    kt("ham phuong_an_mua: chi diem trong nha -> None", GT.phuong_an_mua(dv, chi_trong, "hue", 0) is None)
    ma_them = co_pa[0]["phuong_an_mua"]["ds"][0]["ma"] if co_pa else None
    r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_them, "i_ngay": co_pa[0]["so"] - 1 if co_pa else 0}, headers=H2)
    xn = r.json().get("xac_nhan")
    if xn:                                   # (07/12/2026) diem them vuot ngan sach -> hop xac nhan; chon 1 phuong an
        r = c.post("/api/hanh_dong", json={"loai": "them", "ma": ma_them, "chon": "xep_lai" if xn.get("xep_lai") else "vuot"},
                   headers=H2)
    kt("➕ them diem trong nha vao lich", r.status_code == 200 and ma_them in {m["ma"] for n in r.json()["lich"]["ngay"]
                                                                            for m in n["muc"] if m.get("loai_nut") == "dia_danh"},
       r.text[:200])
    mt0 = l["ngay"][0].get("mat_troi") or {}
    tinh = MT.mat_troi(float(b.cp.loc["hue", "khach_san_lat"]), float(b.cp.loc["hue", "khach_san_lon"]), ngay_di)
    kt("moi ngay cua lich co binh minh / hoang hon dung ngay + toa do vung", all(n.get("mat_troi") for n in l["ngay"])
       and mt0.get("moc") == tinh["moc"] and mt0.get("lan") == tinh["lan"], str(mt0))
    main.limiter.reset()

    # ------------------------------------------------------------------ 5) DAU CHAN CARBON
    import carbon as CB
    gia = dict(so_nguoi=2, phuong_tien="taxi", ngay=[
        dict(di_chuyen=dict(tu="Hà Nội", den="Huế", phuong_tien="máy bay", km=1000),
             muc=[dict(loai_nut="dia_danh", km=10, phuong_tien="taxi"), dict(loai_nut="an", km=0.5, phuong_tien="đi bộ")])])
    x = CB.dau_chan(gia)
    kt("may bay 1.000 km x 2 nguoi x 245,87 g + taxi 10 km x 1 xe x 170,48 g (bo doan di bo)",
       abs(x["tong_kg"] - (491.74 + 1.7048)) < 0.1 and x["moi_nguoi_kg"] == round(x["tong_kg"] / 2, 1), str(x)[:200])
    kt("goi y xe khach thay may bay: giam ~89 %, them gio", x["goi_y"] and x["goi_y"][0]["giam_phan_tram"] == 89
       and x["goi_y"][0]["them_gio"] > 0, str(x["goi_y"]))
    kt("chang ra dao (Phu Quoc) -> khong goi y xe khach", not CB.dau_chan(
        dict(so_nguoi=2, phuong_tien="taxi", ngay=[dict(di_chuyen=dict(tu="Hà Nội", den="Phú Quốc", phuong_tien="máy bay",
                                                                       km=1500), muc=[])]), {"Phú Quốc"})["goi_y"])
    xm = CB.dau_chan(dict(so_nguoi=3, phuong_tien="xe_may", ngay=[dict(muc=[dict(km=10, phuong_tien="taxi")])]))
    kt("xe may 3 nguoi -> 2 xe x 113,55 g/km", xm["phan"][1]["so_xe"] == 2 and abs(xm["tong_kg"] - 2.271) < 0.05, str(xm["phan"]))
    r = c.post("/api/lap_lich", json=dict(tuyen=["hue"], so_ngay=3, so_nguoi=2, ngan_sach=15e6, ngay_bd=ngay_di,
                                          noi_di="ha_noi"), headers=H2).json()
    cb = r.get("carbon") or {}
    kt("lich that (Ha Noi -> Hue) co dau chan carbon: chang xa > 0, trong vung > 0, nguon OWID / DESNZ",
       cb.get("phan", [{}])[0].get("kg", 0) > 0 and cb["phan"][1]["kg"] > 0 and "ourworldindata" in cb["nguon"]["url"],
       str(cb)[:200])
    main.limiter.reset()

    # ------------------------------------------------------------------ 6) TRO LY AI: 2 CONG CU MOI (khong goi Groq)
    import tro_ly_ai as T
    tl = T.TroLy(dv, goi_mo_hinh=lambda *a: None)
    p = main.ph("ktDot3TroLy001")
    kt("du cong cu (TEN_CONG_CU), co thang_nen_di / di_dau_gan / tim_web", {x["function"]["name"] for x in T.dinh_nghia_cong_cu()}
       >= {"thang_nen_di", "di_dau_gan", "tim_web"} and len(T.dinh_nghia_cong_cu()) == len(T.TEN_CONG_CU) >= 15)
    r = tl.chay_cong_cu(p, "thang_nen_di", {"vung": "Huế"})
    kt("thang_nen_di('Huế') -> 12 thang + danh gia chu tieng Viet", len(r.get("tung_thang", [])) == 12
       and r["tung_thang"][9]["danh_gia"] == "không hợp", str(r)[:200])
    kt("tham so sai (thieu vung) -> bao loi luoc do de mo hinh tu sua", "loi" in tl.chay_cong_cu(p, "thang_nen_di", {}))
    tl.the = []
    r = tl.chay_cong_cu(p, "di_dau_gan", {"tu": "Hà Nội", "so_ngay": 2, "ngan_sach": 5})
    kt("di_dau_gan: ngan sach '5' hieu la 5 trieu, co goi y + the vung", r.get("goi_y") and r["di_tu"] == "Hà Nội"
       and any(not x["vuot_ngan_sach"] for x in r["goi_y"]) and any(t_["loai"] == "vung" for t_ in tl.the), str(r)[:300])
    kt("so ngay ngoai pham vi -> loi luoc do", "loi" in tl.chay_cong_cu(p, "di_dau_gan", {"tu": "Hà Nội", "so_ngay": 30}))

print(f"{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

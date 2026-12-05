# -*- coding: utf-8 -*-
"""
KIEM THU 9 TINH NANG TIEN LOI MOI (22/11/2026; tham khao Wanderlog, Polarsteps, Roadtrippers, TripIt, AdventureLog):
  1 Gan toi (/api/gan_toi)            2 (Gui vi tri: chi o trinh duyet - kiem trong kiem_thu_giao_dien.py)
  3 Diem dung doc duong (dung_chan)   4 Lap lich tu yeu thich        5 Nhat ky chuyen di (ghi_chu_lich)
  6 Hanh trinh cua toi                7 Ban tin buoi sang (Web Push)  8 San sang cho chuyen di    9 Ty gia (/api/ty_gia)
CSDL TAM + dich vu GIA (khong goi WeatherAPI / ExchangeRate-API / dich vu day that; ANH_THEM=0, khong Groq / Tavily).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tinh_nang_moi.py
"""
import datetime as dt
import json
import os
import sqlite3
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_tnm_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), DUONG_DI_DB=os.path.join(tmp, "dd.db"),
                  VAPID_FILE=os.path.join(tmp, "vapid.pem"), TAT_THONG_BAO_DAY="1",
                  TY_GIA_FILE=os.path.join(tmp, "ty_gia.json"), GIOI_HAN_TAT="0")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "OSRM_URL", "VALHALLA_URL", "TY_GIA_URL"):
    os.environ.pop(k, None)
os.environ["OSRM_URL"] = ""                               # khong goi OSRM that
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")   # khong doc / ghi luu dem thoi tiet THAT
thoi_tiet._ht.clear()

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


def ten_ngay(l):
    return [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in l["ngay"]]


def db():
    c_ = sqlite3.connect(os.environ["TAI_KHOAN_DB"])
    c_.row_factory = sqlite3.Row
    return c_


hn = dt.date.today()
with TestClient(main.app) as c:
    main.dv.cho()
    dv, b = main.dv, main.dv._b0
    import ghi_hanh_vi as GHV
    import tai_khoan as tk
    assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB          # khong ghi vao CSDL that
    assert os.path.abspath(tk.DB).startswith(os.path.abspath(tmp)), tk.DB

    # ------------------------------------------------------------------ 1) GAN TOI
    import gan_toi as GT
    hue = [k for k, r in enumerate(b.dd) if r["vung"] == "hue" and k not in b.loai_bo and not r.get("an")]
    k0 = max(hue, key=lambda k: b.so_tour[k])                   # diem noi tieng nhat Hue lam "vi tri cua toi"
    la0, lo0 = b.dd[k0]["lat"] + 0.0011, b.dd[k0]["lon"] - 0.0013
    H = {"x-phien": "ktTinhNangMoi01"}
    c.post("/api/dong_y", json={"dong_y": True}, headers=H)
    n_hv = sqlite3.connect(GHV.DB).execute("SELECT COUNT(*) FROM su_kien").fetchone()[0] \
        if os.path.exists(GHV.DB) else 0
    r = c.post("/api/gan_toi", json={"lat": la0, "lon": lo0, "bk": 2}, headers=H)
    g = r.json()
    kt("gan toi: 200, du 3 nhom, vung gan nhat = Hue", r.status_code == 200 and g["vung_gan"]["ma"] == "hue"
       and g["tham_quan"] and g["an_uong"] is not None and g["cho_o"] is not None, r.text[:300])
    import gan_toi as _gt
    km0 = float(_gt.km_mang(la0, lo0, [b.dd[k0]["lat"]], [b.dd[k0]["lon"]])[0])
    x0 = next((x for x in g["tham_quan"] if x["ma"] == k0), None)
    kt("tham quan: trong ban kinh 2 km, xep gan -> xa, co diem noi tieng canh vi tri voi dung khoang cach",
       all(x["km"] <= 2 for x in g["tham_quan"]) and [x["km"] for x in g["tham_quan"]] == sorted(x["km"] for x in g["tham_quan"])
       and x0 is not None and abs(x0["km"] - km0) < 0.01, str([(x["ten"], x["km"]) for x in g["tham_quan"][:3]]) + f" km0={km0:.3f}")
    kt("diem tham quan / quan an co trang thai mo cua; moi muc co link chi duong CHI co diem den (khong lo vi tri nguoi dung)",
       all(x["trang_thai"]["ma"] in ("mo", "sap_dong", "chua_mo", "da_dong", "nghi", "nghi_trua", "chua_ro")
           for x in g["tham_quan"] + g["an_uong"])
       and all(f"destination={float(x['lat']):.6f},{float(x['lon']):.6f}&" in x["chi_duong"] and "origin=" not in x["chi_duong"]
               for x in g["tham_quan"] + g["an_uong"] + g["cho_o"]),
       str([(x["ten"], x.get("trang_thai"), x["chi_duong"]) for x in g["tham_quan"] + g["an_uong"] if
            x.get("trang_thai", {}).get("ma") not in ("mo", "sap_dong", "chua_mo", "da_dong", "nghi", "nghi_trua", "chua_ro")
            or f"destination={float(x['lat']):.6f}" not in x["chi_duong"]][:3]))
    kt("<= 2 km co uoc phut di bo; quan / cho o deu trong ban kinh", all(x["di_bo_phut"] for x in g["tham_quan"])
       and all(x["km"] <= 2 for x in g["an_uong"] + g["cho_o"]))
    kt("toa do tra ve da lam tron 3 chu so (~100 m)", g["lat"] == round(la0, 3) and g["lon"] == round(lo0, 3))
    n_hv2 = sqlite3.connect(GHV.DB).execute("SELECT COUNT(*) FROM su_kien").fetchone()[0] \
        if os.path.exists(GHV.DB) else 0
    kt("KHONG ghi nhat ky hanh vi (ca khi phien da dong y)", n_hv2 == n_hv, f"{n_hv} -> {n_hv2}")
    r = c.post("/api/gan_toi", json={"lat": la0, "lon": lo0, "bk": 2, "loai": "an_uong"})
    kt("chi 1 loai -> chi tra nhom do", r.status_code == 200 and not r.json()["tham_quan"] and not r.json()["cho_o"])
    kt("toa do sai / loai sai / ban kinh qua lon -> 422", [c.post("/api/gan_toi", json=j).status_code for j in (
        {"lat": 200, "lon": 0}, {"lat": 16, "lon": 107, "loai": "xyz"}, {"lat": 16, "lon": 107, "bk": 500})] == [422] * 3)
    r = c.post("/api/gan_toi", json={"lat": 0.5, "lon": 0.5, "bk": 5}).json()
    kt("vi tri xa moi vung -> danh sach rong + van bao vung gan nhat (km lon)", not r["tham_quan"] and not r["an_uong"]
       and not r["cho_o"] and r["vung_gan"]["km"] > 1000, str(r["vung_gan"]))
    r_get = c.get(f"/api/gan_toi?lat={la0}&lon={lo0}")
    kt("API gan toi chi nhan POST (toa do khong nam trong URL / nhat ky truy cap): GET khong tra ket qua",
       r_get.status_code in (404, 405) or "tham_quan" not in r_get.text, f"{r_get.status_code} {r_get.text[:80]}")
    T = GT.trang_thai_mo
    kt("trang thai mo cua: dang mo / sap dong / chua mo / da dong",
       T(480, 1020, 600, 0)["ma"] == "mo" and T(480, 1020, 990, 0)["ma"] == "sap_dong" and T(480, 1020, 400, 0)["ma"] ==
       "chua_mo" and T(480, 1020, 1100, 0)["ma"] == "da_dong" and "07:00" not in T(480, 1020, 1100, 0)["chu"])
    kt("trang thai: nghi theo thu / nghi trua / qua dem (cho dem) / chua ro gio",
       T(480, 1020, 600, 0, nghi_so=[0])["ma"] == "nghi" and T(480, 1020, 720, 1, nghi_trua=(690, 810))["ma"] == "nghi_trua"
       and T(1020, 60, 1430, 2)["ma"] == "mo" and T(1020, 60, 30, 2)["ma"] == "sap_dong" and T(1020, 60, 300, 2)["ma"] ==
       "chua_mo" and T(-1, -1, 600, 0)["ma"] == "chua_ro" and T(None, None, 600, 0)["ma"] == "chua_ro")
    kt("da dong + mai nghi -> khong hua 'mai mo'", "mai" not in T(480, 1020, 1100, 0, nghi_so=[1])["chu"])
    main.limiter.reset()
    ma_ = [c.post("/api/gan_toi", json={"lat": la0, "lon": lo0, "bk": 0.3, "loai": "cho_o"}).status_code for _ in range(31)]
    kt("gioi han 30 lan / phut", ma_[:30] == [200] * 30 and ma_[30] == 429, str(ma_[-3:]))
    main.limiter.reset()

    # ------------------------------------------------------------------ 3) DIEM DUNG DOC DUONG
    kt("chang duong bo / may bay / tau", GT.la_duong_bo({"phuong_tien": "xe limousine / xe khách"})
       and not GT.la_duong_bo({"phuong_tien": "máy bay"}) and not GT.la_duong_bo({"phuong_tien": "xe khách + tàu"})
       and not GT.la_duong_bo(None))
    d = GT.diem_dung_doc_duong(dv, "hue", "phong_nha")
    kt("Hue -> Phong Nha: <= 4 diem ghe, lech <= 12 km, theo thu tu tren duong, ghi ro uoc theo duong thang",
       d and 1 <= len(d["ds"]) <= 4 and all(x["lech_km"] <= 12 for x in d["ds"])
       and [x["cach_km"] for x in d["ds"]] == sorted(x["cach_km"] for x in d["ds"]) and "đường thẳng" in d["ghi_chu"],
       str(d)[:300])
    kt("diem ghe nam GIUA duong (cach 2 dau >= 15 km) va khong thuoc vung dau / cuoi qua gan",
       all(15 <= x["cach_km"] <= d["km_thang"] - 15 for x in d["ds"]), str([(x["ten"], x["cach_km"]) for x in d["ds"]]))
    kt("cung vung / vung khong co -> None", GT.diem_dung_doc_duong(dv, "hue", "hue") is None
       and GT.diem_dung_doc_duong(dv, "hue", "khong_co") is None)
    bo = {d["ds"][0]["ma"]}
    d2 = GT.diem_dung_doc_duong(dv, "hue", "phong_nha", bo_qua=bo)
    kt("bo qua diem da co trong lich", d2 is None or d["ds"][0]["ma"] not in {x["ma"] for x in d2["ds"]})
    H2 = {"x-phien": "ktTinhNangMoi02"}
    ngay_di = (hn + dt.timedelta(days=20)).isoformat()
    r = c.post("/api/lap_lich", json=dict(tuyen=["hue", "phong_nha"], so_ngay=4, so_nguoi=2, ngan_sach=16e6,
                                          ngay_bd=ngay_di), headers=H2)
    l = r.json()
    ng_dc = [n for n in l.get("ngay", []) if n.get("di_chuyen")]
    kt("lich Hue -> Phong Nha: ngay chuyen vung (xe) co dung_chan, khong trung diem trong lich",
       r.status_code == 200 and ng_dc and ng_dc[0].get("dung_chan") and ng_dc[0]["dung_chan"]["ds"]
       and not ({x["ma"] for x in ng_dc[0]["dung_chan"]["ds"]} & {m["ma"] for n in l["ngay"] for m in n["muc"]
                                                                     if m.get("loai_nut") == "dia_danh"}),
       r.text[:200] if r.status_code != 200 else str(ng_dc[0].get("dung_chan") if ng_dc else None)[:200])
    kt("ngay khong chuyen vung -> khong co dung_chan", all(n.get("dung_chan") is None for n in l["ngay"] if not n.get("di_chuyen")))
    r = c.post("/api/lap_lich", json=dict(tuyen=["hue"], so_ngay=3, so_nguoi=2, ngan_sach=15e6, ngay_bd=ngay_di,
                                          noi_di="da_nang_hoi_an"), headers=H2)
    l = r.json()
    kt("di tu nha (Da Nang) -> Hue: ngay dau co dung_chan, ngay cuoi co dung_chan_ve (chieu ve)",
       r.status_code == 200 and l["ngay"][0].get("dung_chan") and l["ngay"][-1].get("dung_chan_ve")
       and l["ngay"][-1]["dung_chan_ve"]["tu"] == dv.vung["hue"], r.text[:200])
    r = c.post("/api/lap_lich", json=dict(tuyen=["phu_quoc"], so_ngay=3, so_nguoi=2, ngan_sach=30e6, ngay_bd=ngay_di,
                                          noi_di="ha_noi"), headers=H2)
    l = r.json()
    kt("di may bay (Ha Noi -> Phu Quoc) -> khong goi y diem ghe", r.status_code == 200 and not l["ngay"][0].get("dung_chan")
       and not l["ngay"][-1].get("dung_chan_ve"), r.text[:200])
    main.limiter.reset()

    # ------------------------------------------------------------------ dang nhap 2 nguoi dung
    tk.dang_ky("a@vidu.test", "Người A", "MatKhau#2026a")
    tk.dang_ky("b@vidu.test", "Người B", "MatKhau#2026b")
    cb_ = TestClient(main.app)
    kt("dang nhap A, B", c.post("/api/tk/dang_nhap", json=dict(email="a@vidu.test", mat_khau="MatKhau#2026a")).status_code
       == 200 and cb_.post("/api/tk/dang_nhap", json=dict(email="b@vidu.test", mat_khau="MatKhau#2026b")).status_code == 200)
    id_a = tk.tu_token(c.cookies.get("tb_tk"))["id"]

    # ------------------------------------------------------------------ 4) LAP LICH TU YEU THICH
    H4 = {"x-phien": "ktTinhNangMoi04"}
    yt = sorted(hue, key=lambda k: -b.so_tour[k])[:5]
    for k in yt:
        c.post(f"/api/dia_diem/{k}/yeu_thich", json={"co": True})
    r = c.post("/api/tk/yeu_thich/lap_lich", json={"vung": "hue"}, headers=H4)
    y = r.json()
    trong = set(sum(ten_ngay(y["lich"]), [])) if r.status_code == 200 else set()
    bi_bo = {t for n in y.get("lich", {}).get("ngay", []) for t in (n.get("bat_buoc_bi_bo") or {})} if r.status_code == 200 else set()
    kt("5 diem yeu thich Hue -> lich 2 ngay (~4 diem / ngay), moi diem yeu thich co trong lich (hoac bao ly do)",
       r.status_code == 200 and y["so_ngay"] == 2 and len(y["lich"]["ngay"]) == 2
       and all(b.dd[k]["ten"] in trong | bi_bo for k in yt), r.text[:300])
    kt("cau tom tat co ten diem + ngan sach tu tinh hop ly", "nhất định ghé" in y.get("cau", "")
       and b.dd[yt[0]]["ten"] in y["cau"] and y["ngan_sach"] >= y["lich"]["tong"] * 0.9, str(y.get("cau"))[:200])
    lh = c.get("/api/lich_hien_tai", headers=H4).json()
    kt("tai lai trang: lich nay hien o trang chinh (nguon mot_cau, cau tom tat)", lh["co"] and lh["nguon"] == "mot_cau"
       and lh["cau"] == y["cau"], str({k: lh.get(k) for k in ("co", "nguon")}))
    r = c.post("/api/tk/yeu_thich/lap_lich", json={"vung": "hue", "so_ngay": 3, "so_nguoi": 4, "ngay_bd": ngay_di},
               headers=H4)
    kt("tu chon so ngay / so nguoi / ngay di", r.status_code == 200 and r.json()["lich"]["so_ngay"] == 3
       and r.json()["lich"]["so_nguoi"] == 4 and r.json()["lich"]["ngay_bat_dau"] == ngay_di, r.text[:200])
    kt("vung chua co yeu thich -> 400", c.post("/api/tk/yeu_thich/lap_lich", json={"vung": "sa_pa"}, headers=H4).status_code
       == 400)
    kt("ngay sai dinh dang -> 422; chua dang nhap -> 401",
       c.post("/api/tk/yeu_thich/lap_lich", json={"vung": "hue", "ngay_bd": "22/11/2026"}, headers=H4).status_code == 422
       and TestClient(main.app).post("/api/tk/yeu_thich/lap_lich", json={"vung": "hue"}, headers=H4).status_code == 401)
    main.limiter.reset()

    # ------------------------------------------------------------------ 5) NHAT KY CHUYEN DI
    c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 6 triệu", "ngay_bd": ngay_di}, headers=H4)
    id_l = c.post("/api/tk/lich", json={"ten": "Huế thử nhật ký"}, headers=H4).json()["id"]
    G = f"/api/tk/lich/{id_l}/ghi_chu"
    r = c.post(G, json={"ngay": 1, "ten_dd": "Đại Nội", "noi_dung": "  Đi sớm, vắng người  ", "cam_xuc": "😍"})
    kt("them ghi chu ngay 1 + cam xuc", r.status_code == 200 and len(r.json()["ds"]) == 1
       and r.json()["ds"][0]["noi_dung"] == "Đi sớm, vắng người" and "😍" in r.json()["cam_xuc"], r.text[:200])
    id_gc = r.json()["ds"][0]["id"]
    c.post(G, json={"ngay": 0, "noi_dung": "Nhớ mang áo mưa"})
    r = c.post(G + f"?id={id_gc}", json={"ngay": 2, "noi_dung": "Sửa: đi chiều", "cam_xuc": "😊"})
    ds = r.json()["ds"]
    kt("sua ghi chu (doi ngay + noi dung) -> t_sua; xep theo ngay (ghi chu chung truoc)",
       r.status_code == 200 and [x["ngay"] for x in ds] == [0, 2] and ds[1]["noi_dung"] == "Sửa: đi chiều" and ds[1]["t_sua"],
       r.text[:300])
    kt("ghi chu trong / cam xuc la / ngay ngoai chuyen -> 400; ngay > 60 -> 422",
       [c.post(G, json=j).status_code for j in ({"noi_dung": "   "}, {"noi_dung": "x", "cam_xuc": "🤖"},
                                                 {"ngay": 9, "noi_dung": "x"}, {"ngay": 99, "noi_dung": "x"})]
       == [400, 400, 400, 422])
    kt("nguoi khac khong doc / sua / xoa duoc (404)", cb_.get(G).status_code == 404
       and cb_.post(G, json={"noi_dung": "x"}).status_code == 404 and cb_.delete(G + f"/{id_gc}").status_code == 404)
    kt("tom tat chuyen di dem so ghi chu", c.get(f"/api/tk/lich/{id_l}/tien_ich").json().get("so_ghi_chu") == 2)
    kt("co trong tep 'Tai du lieu cua toi'", len(tk.xuat_du_lieu(id_a).get("ghi_chu_lich", [])) == 2)
    kt("xoa ghi chu; xoa lan 2 -> 404", c.delete(G + f"/{id_gc}").status_code == 200
       and c.delete(G + f"/{id_gc}").status_code == 404)
    c.delete(f"/api/tk/lich/{id_l}")
    with db() as c_:
        con = c_.execute("SELECT COUNT(*) FROM ghi_chu_lich WHERE id_lich = ?", (id_l,)).fetchone()[0]
    kt("xoa chuyen di -> xoa luon nhat ky (ON DELETE CASCADE)", con == 0, str(con))

    # ------------------------------------------------------------------ 6) HANH TRINH CUA TOI
    r = cb_.get("/api/tk/hanh_trinh").json()
    kt("nguoi chua co lich: 0 chuyen, huy hieu deu chua dat (co tien do 0 / muc tieu)", r["so_chuyen"] == 0
       and r["huy_hieu"] and not any(x["dat"] for x in r["huy_hieu"]) and all(x["tien_do"] == 0 for x in r["huy_hieu"]))
    c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 6 triệu", "ngay_bd": ngay_di}, headers=H4)
    id_qua = c.post("/api/tk/lich", json={"ten": "Huế (đã đi)"}, headers=H4).json()["id"]
    c.post("/api/lap_lich", json=dict(tuyen=["hue", "phong_nha"], so_ngay=4, so_nguoi=2, ngan_sach=16e6, ngay_bd=ngay_di),
           headers=H4)
    id_toi = c.post("/api/tk/lich", json={"ten": "Huế – Phong Nha (sắp đi)"}, headers=H4).json()["id"]
    with db() as c_:
        c_.execute("UPDATE lich_luu SET ngay_bd = ? WHERE id = ?", ((hn - dt.timedelta(days=40)).isoformat(), id_qua))
    r = c.get("/api/tk/hanh_trinh").json()
    kt("chi tinh lich DA QUA: 1 chuyen, 3 ngay, vung Hue, co diem + km", r["so_chuyen"] == 1 and r["so_ngay"] == 3
       and r["so_vung"] == 1 and r["vung"][0]["ma"] == "hue" and r["so_diem"] >= 5 and r["km"] > 0 and r["tong_vung"] >= 30,
       str({k: r[k] for k in ("so_chuyen", "so_ngay", "so_vung", "so_diem", "km")}))
    kt("3 mien: mien Trung da den, Bac / Nam chua", [m["da_den"] for m in r["mien"]] == [False, True, False])
    kt("huy hieu 'Chuyen di dau tien' dat; 'Du ba mien' 1/3", next(x for x in r["huy_hieu"] if x["ma"] == "chuyen_dau")["dat"]
       and next(x for x in r["huy_hieu"] if x["ma"] == "ba_mien")["tien_do"] == 1)
    kt("danh sach chuyen co trang thai da_di / sap_di; ban do co toa do diem",
       {x["id"]: x["trang_thai"] for x in r["chuyen"]} == {id_qua: "da_di", id_toi: "sap_di"} and r["diem"]
       and all(x["lat"] and x["lon"] for x in r["diem"]))
    r2 = c.get("/api/tk/hanh_trinh?tat_ca=true").json()
    kt("tat_ca=true -> tinh ca lich sap di (2 chuyen, them Phong Nha)", r2["so_chuyen"] == 2 and r2["so_vung"] == 2
       and r2["so_ngay"] == 7, str({k: r2[k] for k in ("so_chuyen", "so_vung", "so_ngay")}))
    kt("moi vung cua app deu xep duoc vao 3 mien", all(GT.mien_cua(b.cp, v) in ("bac", "trung", "nam") for v in b.cp.index)
       and set(b.cp.index) <= set(GT.MIEN), str(set(b.cp.index) - set(GT.MIEN)))
    kt("chua dang nhap -> 401", TestClient(main.app).get("/api/tk/hanh_trinh").status_code == 401)

    # ------------------------------------------------------------------ 8) SAN SANG CHO CHUYEN DI
    with db() as c_:
        c_.execute("UPDATE lich_luu SET ngay_bd = ? WHERE id = ?", ((hn + dt.timedelta(days=2)).isoformat(), id_toi))
    goc_du_bao = thoi_tiet.ngay_du_bao
    thoi_tiet.ngay_du_bao = lambda v, ng: dict(mo_ta="Nắng nhẹ", tmin=22.0, tmax=30.4, p_mua=0.2, nang_nong=False,
                                               bien_dong=False)
    S = f"/api/tk/lich/{id_toi}/san_sang"
    s = c.get(S).json()
    thoi_tiet.ngay_du_bao = goc_du_bao
    vi = {v["ma"]: v for v in s["viec"]}
    kt("dem nguoc 2 ngay, sap di; viec: ngay (xong), cho o, ve chang xa, hanh ly (chua)",
       s["con_ngay"] == 2 and s["trang_thai"] == "sap_di" and vi["ngay"]["xong"] and not vi["cho_o"]["xong"]
       and not vi["di_lai"]["xong"] and not vi["hanh_ly"]["xong"] and s["xong"] == 1 and s["tong"] == 4, str(s)[:400])
    kt("du bao cac ngay dau (thoi tiet gia) kem ten vung", len(s["du_bao"]) >= 2 and s["du_bao"][0]["tmax"] == 30.4
       and s["du_bao"][0]["ten_vung"], str(s["du_bao"])[:200])
    c.post(f"/api/tk/lich/{id_toi}/dat_cho", json={"loai": "khach_san", "ten": "KS thử", "bat_dau": "2026-12-01T14:00"})
    c.post(f"/api/tk/lich/{id_toi}/dat_cho", json={"loai": "xe", "ten": "Xe Huế → Phong Nha"})
    for x in c.get(f"/api/tk/lich/{id_toi}/hanh_ly").json()["ds"]:
        c.patch(f"/api/tk/lich/{id_toi}/hanh_ly/{x['id']}", json={"xong": True})
    c.post(f"/api/tk/lich/{id_toi}/chia_se", json={"bat": True})
    thoi_tiet.ngay_du_bao = lambda v, ng: None
    s = c.get(S).json()
    thoi_tiet.ngay_du_bao = goc_du_bao
    kt("dat KS + xe, tick het hanh ly, bat chia se -> du 4/4 + chia se xong", s["xong"] == 4 and s["tong"] == 4
       and all(v["xong"] for v in s["viec"]) and s["so_dat_cho"] == 2 and s["hanh_ly"]["tong"] > 0, str(s["viec"]))
    kt("ngoai tam du bao -> du_bao rong (khong loi)", s["du_bao"] == [])
    kt("lich nguoi khac -> 404", cb_.get(S).status_code == 404)

    # ------------------------------------------------------------------ 7) BAN TIN BUOI SANG (Web Push gia)
    import thong_bao_day as TB
    da_gui = []
    TB._webpush = lambda **k: da_gui.append(json.loads(k["data"]))
    TB._du_bao_ngay = lambda v, ng: dict(mo_ta="Nắng", tmin=24.2, tmax=31.0, p_mua=0.2)
    TB.dang_ky(id_a, {"endpoint": "https://push.vidu.test/abcdefghijk", "keys": {"p256dh": "B" * 87, "auth": "A" * 22}})
    with db() as c_:
        c_.execute("UPDATE lich_luu SET ngay_bd = ? WHERE id = ?", ((hn - dt.timedelta(days=1)).isoformat(), id_toi))
        c_.execute("UPDATE lich_luu SET ngay_bd = ? WHERE id = ?", ((hn + dt.timedelta(days=9)).isoformat(), id_qua))
    n_ = TB.quet_nhac(dv, hom_nay=hn, mai_di=False, du_bao=False, sang=True)
    kt("chuyen dang di (hom nay ngay 2/4) -> 1 ban tin sang", n_ == 1 and da_gui and da_gui[0]["tieu_de"].startswith(
        "🌅 Ngày 2/4"), str(da_gui)[:300])
    kt("ban tin co diem + gio, thoi tiet (gia), duong dan trong app", da_gui and "điểm:" in da_gui[0]["noi_dung"]
       and "Nắng 24–31°C, mưa 20%" in da_gui[0]["noi_dung"] and da_gui[0]["url"] == "/tai-khoan/lich", str(da_gui)[:300])
    kt("chay lai cung ngay -> khong gui trung", TB.quet_nhac(dv, hom_nay=hn, mai_di=False, du_bao=False, sang=True) == 0)
    kt("ngay mai (ngay 3) -> gui ban tin moi", TB.quet_nhac(dv, hom_nay=hn + dt.timedelta(days=1), mai_di=False,
                                                           du_bao=False, sang=True) == 1 and "Ngày 3/4" in da_gui[-1]["tieu_de"])
    kt("sau chuyen di -> khong gui", TB.quet_nhac(dv, hom_nay=hn + dt.timedelta(days=5), mai_di=False, du_bao=False,
                                                 sang=True) == 0)
    with db() as c_:
        c_.execute("INSERT OR IGNORE INTO da_bao_day VALUES (?, ?, 'sang', ?)",
                   (id_a, id_toi, (hn - dt.timedelta(days=40)).isoformat()))
        c_.execute("INSERT OR IGNORE INTO da_bao_day VALUES (99999, 1, 'sang', ?)", (hn.isoformat(),))
    TB.quet_nhac(dv, hom_nay=hn, mai_di=False, du_bao=False, sang=False)
    with db() as c_:
        con_ = c_.execute("SELECT COUNT(*) FROM da_bao_day WHERE ngay < ? OR id_nd = 99999",
                          ((hn - dt.timedelta(days=30)).isoformat(),)).fetchone()[0]
        giu_ = c_.execute("SELECT COUNT(*) FROM da_bao_day WHERE id_nd = ? AND ngay = ?", (id_a, hn.isoformat())).fetchone()[0]
    kt("don bang chong gui trung: xoa dong > 30 ngay + dong cua tai khoan da xoa, giu dong hom nay", con_ == 0 and giu_ >= 1,
       f"{con_} {giu_}")
    TB._du_bao_ngay = lambda v, ng: (_ for _ in ()).throw(RuntimeError("mat mang"))
    bt = TB.ban_tin_sang(id_a, dict(id=id_toi, ten="x", ngay_bd=(hn - dt.timedelta(days=1)).isoformat(), so_ngay=4), hn)
    kt("du bao loi -> ban tin van gui (khong co thoi tiet)", bt and "điểm" in bt[1] and "°C" not in bt[1], str(bt))
    os.environ.pop("TAT_THONG_BAO_DAY", None)
    s_ = TB.bat_lich(dv)
    j = s_.get_job("ban_tin_sang") if s_ else None
    kt("tac vu dinh ky 06:30 (gio Viet Nam) da dang ky", j is not None and "hour='6'" in str(j.trigger)
       and "minute='30'" in str(j.trigger), str(j and j.trigger))
    if s_:
        s_.shutdown(wait=False)
    os.environ["TAT_THONG_BAO_DAY"] = "1"

    # ------------------------------------------------------------------ 9) TY GIA
    import ty_gia as TG
    goi = []

    def gia_tg(u):
        goi.append(u)
        return {"result": "success", "base_code": "VND", "time_last_update_utc": "Sun, 22 Nov 2026 00:02:31 +0000",
                "rates": {"VND": 1, "USD": 0.0000393, "EUR": 0.0000362, "JPY": 0.00589, "XXX": 5}}
    TG._goi = gia_tg
    r = c.get("/api/ty_gia").json()
    kt("ty gia: co USD / EUR / JPY, bo ma la, kem nguon ExchangeRate-API (dieu khoan ghi nguon)", r["co"]
       and r["ty_gia"]["USD"] == 0.0000393 and "XXX" not in r["ty_gia"] and "VND" not in r["ty_gia"]
       and r["nguon"]["url"] == "https://www.exchangerate-api.com" and r["tien"][0]["ky_hieu"] == "US$", str(r)[:300])
    kt("chi gui ma tien te (URL co dinh, khong co du lieu nguoi dung)", goi == ["https://open.er-api.com/v6/latest/VND"], str(goi))
    c.get("/api/ty_gia")
    kt("lan 2 trong 12 gio -> dung luu dem (khong goi lai)", len(goi) == 1, str(len(goi)))
    TG._goi = lambda u: (_ for _ in ()).throw(OSError("mat mang"))
    r = TG.ty_gia(bay_gio=dt.datetime.now() + dt.timedelta(hours=13))
    kt("luu dem cu + mat mang -> van tra ban cu (cu=True)", r["co"] and r["cu"] and r["ty_gia"]["USD"] == 0.0000393)
    os.remove(os.environ["TY_GIA_FILE"])
    kt("chua co luu dem + mat mang -> co=False", TG.ty_gia()["co"] is False)
    TG._goi = lambda u: {"result": "error", "error-type": "unsupported-code"}
    kt("nguon tra loi -> co=False (khong luu rac)", TG.ty_gia()["co"] is False and not os.path.exists(os.environ["TY_GIA_FILE"]))
    os.environ["TY_GIA_URL"] = ""
    kt("TY_GIA_URL rong -> tat", TG.ty_gia()["co"] is False)
    os.environ.pop("TY_GIA_URL", None)

print(f"{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

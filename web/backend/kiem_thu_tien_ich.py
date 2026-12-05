# -*- coding: utf-8 -*-
"""
KIEM THU TIEN ICH DUNG APP (22/11/2026): giu lich khi tai lai (/api/lich_hien_tai), hoan tac (/api/hoan_tac), keo tha
(/api/sap_xep), man hinh Hom nay (/api/hom_nay), lich mau bam la co (/api/lich_mau), goi y cho o cu the (khach_san[].cho_o)
va hang phong hieu tu cau ("khach san 4 sao", "o homestay"). CSDL tam, khong goi mang (ANH_THEM=0, khong Groq / Tavily).
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tien_ich.py
"""
import datetime as dt
import os
import sys
import tempfile

tmp = tempfile.mkdtemp(prefix="kt_ti_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"))
for _k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY"):  # khong goi mo hinh that
    os.environ.pop(_k, None)
os.environ.pop("TAVILY_API_KEY", None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["TRA_WEB_CACHE"] = ""                    # luu dem tra web CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402
import thoi_tiet  # noqa: E402

# 22/11/2026: KHONG doc luu dem thoi tiet THAT (app dang chay lam moi moi gio bang WeatherAPI) -> du bao moi doi cach xep
# ngay va lam phep "keo tha hop le" luc dat luc khong. Luu dem tam rong = khi hau trung binh -> ket qua on dinh.
thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


def ma_ngay(l):
    return [[m["ma"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in l["ngay"]]


def ten_ngay(l):
    return [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in l["ngay"]]


with TestClient(main.app) as c:
    main.dv.cho()
    H = {"x-phien": "ktTienIch000001"}
    hn = dt.date.today().isoformat()
    # MOI phien kiem thu DA DONG Y ghi nhat ky (vao CSDL TAM): loi ghi nhat ky chi lo ra khi nguoi dung dong y (22/11/2026:
    # keo tha truyen ngay=[[...]] -> /api/sap_xep loi 500 tren app that, kiem thu cu khong bat vi phien chua dong y)
    import ghi_hanh_vi as GHV
    assert os.path.abspath(GHV.DB).startswith(os.path.abspath(tmp)), GHV.DB      # khong bao gio ghi vao CSDL that
    for i_ in range(1, 9):
        c.post("/api/dong_y", json={"dong_y": True}, headers={"x-phien": f"ktTienIch{i_:06d}"})
    kt("phien kiem thu da dong y ghi nhat ky (CSDL tam)",
       c.post("/api/dong_y", json={"dong_y": True}, headers=H).json() == {"dong_y": True})

    # 1) GIU LICH KHI TAI LAI
    r = c.get("/api/lich_hien_tai", headers=H).json()
    kt("phien moi: lich_hien_tai co=False", r == {"co": False}, str(r))
    r = c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 6 triệu", "ngay_bd": hn}, headers=H).json()
    l0 = r["lich"]
    kt("lap lich 3 ngay, chua co gi de hoan tac", len(l0["ngay"]) == 3 and l0.get("so_hoan_tac") == 0, str(l0.get("so_hoan_tac")))
    lh = c.get("/api/lich_hien_tai", headers=H).json()
    kt("tai lai: tra lai dung lich + cau + hieu + nguon mot_cau", lh["co"] and lh["nguon"] == "mot_cau"
       and lh["cau"] == "Huế 3 ngày 2 người 6 triệu" and ten_ngay(lh["lich"]) == ten_ngay(l0) and lh["hieu"]["tuyen"] == ["hue"],
       str({k: lh.get(k) for k in ("co", "nguon", "cau")}))

    # 2) HOAN TAC
    ma0 = ma_ngay(l0)[0][0]
    r = c.post("/api/hanh_dong", json={"loai": "bo", "ma": ma0, "i_ngay": 0}, headers=H).json()
    kt("bo 1 diem -> so_hoan_tac 1 + mo ta thao tac", r["lich"]["so_hoan_tac"] == 1 and r["lich"]["hoan_tac"]
       and ma0 not in sum(ma_ngay(r["lich"]), []), str(r["lich"].get("hoan_tac")))
    kt("tai lai sau khi sua: giu ban DA SUA", ma0 not in sum(ma_ngay(c.get("/api/lich_hien_tai", headers=H).json()["lich"]), []))
    r = c.post("/api/hoan_tac", json={}, headers=H)
    kt("hoan tac -> lich ve dung nhu truoc, het buoc", r.status_code == 200 and ten_ngay(r.json()["lich"]) == ten_ngay(l0)
       and r.json()["lich"]["so_hoan_tac"] == 0, r.text[:200])
    r = c.post("/api/hoan_tac", json={}, headers=H)
    kt("hoan tac khi het -> 400 + thong bao", r.status_code == 400 and "hoàn tác" in r.json()["detail"], r.text[:200])
    for i in range(12):                                  # lich su toi da 10 buoc
        a = ma_ngay(c.get("/api/lich_hien_tai", headers=H).json()["lich"])
        c.post("/api/hanh_dong", json={"loai": "giu" if i % 2 else "doi", "ma": a[1][0], "i_ngay": 1}, headers=H)
    kt("lich su hoan tac toi da 10 buoc", c.get("/api/lich_hien_tai", headers=H).json()["lich"]["so_hoan_tac"] <= 10)
    while c.post("/api/hoan_tac", json={}, headers=H).status_code == 200:
        pass
    l0 = c.get("/api/lich_hien_tai", headers=H).json()["lich"]

    # 3) KEO THA
    a = ma_ngay(l0)
    moi = [list(x) for x in a]
    k = moi[0].pop(1)
    moi[2].append(k)
    moi[1][0], moi[1][1] = moi[1][1], moi[1][0]
    r = c.post("/api/sap_xep", json={"ngay": moi}, headers=H)
    ok_ = r.status_code == 200
    kt("keo tha hop le (chuyen ngay + dao thu tu) -> 200, diem o dung ngay moi", ok_ and all(
        set(x) == set(y) for x, y in zip(ma_ngay(r.json()["lich"]), moi)), r.text[:300])
    if ok_:
        kt("keo tha: thu tu dung nhu nguoi dung keo (khi kip gio)", ma_ngay(r.json()["lich"]) == moi
           or "thứ tự" in r.json()["thong_bao"], r.json()["thong_bao"])
        kt("keo tha -> hoan tac duoc", r.json()["lich"]["so_hoan_tac"] == 1 and "kéo thả" in r.json()["lich"]["hoan_tac"])
        r2 = c.post("/api/hoan_tac", json={}, headers=H).json()
        kt("hoan tac keo tha -> ve lich truoc", ma_ngay(r2["lich"]) == a)
    r = c.post("/api/sap_xep", json={"ngay": [[1, 2], [], []]}, headers=H)
    kt("keo tha them diem la -> 400", r.status_code == 400 and "đang có trong lịch" in r.json()["detail"], r.text[:200])
    r = c.post("/api/sap_xep", json={"ngay": a[:2]}, headers=H)
    kt("keo tha sai so ngay -> 400", r.status_code == 400, r.text[:200])
    r = c.post("/api/sap_xep", json={"ngay": a}, headers=H).json()
    kt("keo tha khong doi gi -> 'Lịch không thay đổi', khong ghi lich su", r["thong_bao"] == "Lịch không thay đổi"
       and r["lich"]["so_hoan_tac"] == 0, str(r.get("thong_bao")))
    r = c.post("/api/sap_xep", json={"ngay": [["x"], [], []]}, headers=H)
    kt("keo tha du lieu sai kieu -> 422 / 400", r.status_code in (400, 422))
    H2 = {"x-phien": "ktTienIch000002"}
    r = c.post("/api/mot_cau", json={"cau": "Đà Nẵng và Huế 4 ngày 2 người 12 triệu", "ngay_bd": "2026-12-10"}, headers=H2).json()
    a2 = ma_ngay(r["lich"])
    vung_ = [n["vung"] for n in r["lich"]["ngay"]]
    i_khac = next((j for j in range(1, len(vung_)) if vung_[j] != vung_[0]), None)
    if i_khac is not None and a2[0]:
        moi2 = [list(x) for x in a2]
        moi2[i_khac].append(moi2[0].pop(0))
        r = c.post("/api/sap_xep", json={"ngay": moi2}, headers=H2)
        kt("keo tha sang ngay KHAC VUNG -> 400 'cùng vùng'", r.status_code == 400 and "cùng vùng" in r.json()["detail"],
           r.text[:200])

    # 4) MAN HINH HOM NAY
    r = c.get("/api/hom_nay", params={"ngay": hn}, headers=H).json()
    kt("hom nay (ngay 1 cua lich phien): co diem + gio", r.get("co") and r["nguon"] == "phien" and r["ngay_thu"] == 1
       and r["so_ngay"] == 3 and any(m.get("loai_nut") == "dia_danh" and m.get("gio") and m.get("lat") for m in r["muc"]),
       str(r)[:300])
    mai = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    kt("ngay thu 2 cua chuyen -> ngay_thu 2", c.get("/api/hom_nay", params={"ngay": mai}, headers=H).json().get("ngay_thu") == 2)
    kt("ngay ngoai chuyen -> co False", c.get("/api/hom_nay", params={"ngay": "2030-01-01"}, headers=H).json() == {"co": False})
    kt("ngay sai dinh dang -> 400", c.get("/api/hom_nay", params={"ngay": "abc"}, headers=H).status_code == 400)
    # lich DA LUU cua tai khoan (phien moi, chua co lich) -> van hien Hom nay
    c.post("/api/tk/dang_ky", json={"email": "kt-ti@vd.vn", "ten": "KT", "mat_khau": "Kt@12345678"})
    r = c.post("/api/tk/lich", json={"ten": "Huế của tôi"}, headers=H)
    kt("luu lich vao tai khoan (CSDL tam)", r.status_code == 200, r.text[:200])
    H3 = {"x-phien": "ktTienIch000003"}
    r = c.get("/api/hom_nay", params={"ngay": hn}, headers=H3).json()
    kt("phien moi + dang nhap -> Hom nay lay tu lich da luu", r.get("co") and r["nguon"] == "da_luu" and r["ten"] == "Huế của tôi"
       and r.get("id_lich"), str(r)[:200])
    c.post("/api/tk/dang_xuat", json={})
    kt("dang xuat -> phien moi khong co Hom nay", c.get("/api/hom_nay", params={"ngay": hn}, headers=H3).json() == {"co": False})

    # 5) LICH MAU
    lm = c.get("/api/lich_mau", params={"thang": 12}).json()
    kt("lich mau thang 12: 6 noi, cau '<vung> N ngay 2 nguoi X trieu'", lm["thang"] == 12 and len(lm["ds"]) == 6 and all(
        x["cau"].endswith("triệu") and x["so_nguoi"] == 2 and x["ngan_sach"] >= 1e6 for x in lm["ds"]), str(lm)[:300])
    x = lm["ds"][0]
    r = c.post("/api/mot_cau", json={"cau": x["cau"], "ngay_bd": "2026-12-10"}, headers={"x-phien": "ktTienIch000004"}).json()
    kt("bam lich mau -> lap duoc lich du ngay, trong ngan sach", r.get("lich") and not r["lich"].get("loi")
       and len(r["lich"]["ngay"]) == x["so_ngay"] and r["lich"]["tong"] <= x["ngan_sach"], str(r.get("lich", {}).get("loi")))

    # 6) GOI Y CHO O CU THE (Overture) + hang phong tu cau
    ks = l0["khach_san"]
    co_ = ks[0].get("cho_o") or []
    kt("Hue 3 ngay: 1 khu ngu, dem 1-2, 4 cho o dung hang tam trung trong 2 km",
       len(co_) == 1 and co_[0]["dem"] == [1, 2] and len(co_[0]["ds"]) == 4
       and all(z["dung_hang"] and z["hang"] == "tầm trung" and z["km"] <= 2 for z in co_[0]["ds"]), str(co_)[:300])
    kt("cho o: link Google Maps + web chi http(s) + ghi nguon Overture", all(
        z["ban_do"].startswith("https://www.google.com/maps/search/?api=1&query=") and
        (not z["website"] or z["website"].startswith(("http://", "https://"))) for z in co_[0]["ds"])
       and "Overture" in ks[0]["nguon_cho_o"])
    r = c.post("/api/mot_cau", json={"cau": "Đà Nẵng Hội An 4 ngày 2 người 15 triệu khách sạn 4 sao", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktTienIch000005"}).json()
    luu_tru = next((d_["cach"] for d_ in r["lich"]["chi_phi"] if d_["khoan"] == "Lưu trú"), "")
    kt("'khách sạn 4 sao' -> hang 4_5sao (truoc day luon 3 sao), dong Luu tru tinh 4-5 sao",
       r["hieu"]["hang_ks"]["ma"] == "4_5sao" and r["hieu"]["hang_ks"]["tu_cau"] and "4–5 sao" in luu_tru,
       str(r["hieu"].get("hang_ks")) + " | " + luu_tru)
    khu = [(g["khu"], g["dem"]) for g in r["lich"]["khach_san"][0]["cho_o"]]
    kt("Da Nang - Hoi An: cho o theo tung khu ngu (Da Nang / Hoi An)", len(khu) >= 1 and all(g[1] for g in khu)
       and sorted(d for _, ds_ in khu for d in ds_) == [1, 2, 3], str(khu))
    kt("4 sao -> cho o cao cap uu tien", any(z["hang"] == "cao cấp" for g in r["lich"]["khach_san"][0]["cho_o"] for z in g["ds"]))
    k0 = r["lich"]["khach_san"][0]
    kt("Da Nang 4 sao: khach san CO GIA tham khao van giu (4-5 sao, <= gia phong app dung)", k0["ds"] and all(
        z["gia"] and z["gia"] <= k0["gia_toi_da"] and z["sao"] >= 4 for z in k0["ds"]), str(k0["ds"])[:300])
    r = c.post("/api/mot_cau", json={"cau": "Sa Pa 2 ngày 1 người 3 triệu ở homestay", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktTienIch000006"}).json()
    kt("'ở homestay' -> hang tiet_kiem + cho o binh dan", r["hieu"]["hang_ks"]["ma"] == "tiet_kiem" and any(
        z["hang"] == "bình dân" for g in r["lich"]["khach_san"][0]["cho_o"] for z in g["ds"]), str(r["hieu"].get("hang_ks")))
    r = c.post("/api/mot_cau", json={"cau": "Sa Pa 2 ngày 1 người 3 triệu ở homestay", "ngay_bd": "2026-12-10",
                                     "sua": {"hang_ks": "3sao"}}, headers={"x-phien": "ktTienIch000006"}).json()
    kt("sua chip 'Chỗ ở' -> 3 sao", r["hieu"]["hang_ks"]["ma"] == "3sao", str(r["hieu"].get("hang_ks")))
    r = c.post("/api/mot_cau", json={"cau": "Huế 3 ngày 2 người 6 triệu", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktTienIch000007"}).json()
    kt("cau khong noi hang -> 3 sao mac dinh, tu_cau False", r["hieu"]["hang_ks"] == {"ma": "3sao", "ten": "3 sao", "tu_cau": False},
       str(r["hieu"].get("hang_ks")))
    r = c.post("/api/mot_cau", json={"cau": "Phú Quốc 1 ngày 2 người 2 triệu", "ngay_bd": "2026-12-10"},
               headers={"x-phien": "ktTienIch000008"}).json()
    kt("di trong ngay -> khong goi y cho o / khach san", all(not k.get("cho_o") and not k.get("ds")
                                                            for k in r["lich"].get("khach_san", [])))
    import dich_vu as DV
    mau_ = {"Đà Nẵng 3 ngày khách sạn 4 sao": "4 sao", "Sa Pa ở homestay": "bình dân", "ở khách sạn bình dân": "bình dân",
            "phòng giá rẻ": "bình dân", "nghỉ resort Phú Quốc": "cao cấp", "Huế ăn uống bình dân": None,
            "ở Huế ăn bình dân 3 ngày": None, "chuyến đi tiết kiệm": None, "ăn uống sang trọng": None}
    sai_ = {c_: DV._hang_tu_cau(c_) for c_, k_ in mau_.items() if DV._hang_tu_cau(c_) != k_}
    kt("hang phong tu cau: tu chung (bình dân / tiết kiệm / sang trọng) chi tinh khi noi ve cho o", not sai_, str(sai_))
    d = main.dv.cho_o_gan("hue", 16.4637, 107.5909, "4_5sao", 3, chi_dung_hang=True)
    kt("cho_o_gan chi_dung_hang: chi cao cap", d and all(z["hang"] == "cao cấp" for z in d), str(d)[:200])
    kt("cho_o_gan vung khong co / toa do None -> []", main.dv.cho_o_gan("khong_co", 1, 1) == []
       and main.dv.cho_o_gan("hue", None, None) == [])

    # 7) KHACH SAN CHUA CO GIA (TripAdvisor) CHI GIU CAI GAN KHU NGU: truoc day lich Hue goi y resort Lang Co / Phu Loc
    # (~40-60 km) duoi tieu de "co gia tham khao" ma dong nao cung "chua co gia"
    import numpy as np

    def km_(a, b_, c_, d_):
        a, b_, c_, d_ = map(np.radians, (float(a), float(b_), float(c_), float(d_)))
        return 2 * 6371 * np.arcsin(np.sqrt(np.sin((c_ - a) / 2) ** 2 + np.cos(a) * np.cos(c_) * np.sin((d_ - b_) / 2) ** 2))
    kt("Hue 3 ngay (ngu ben song Huong): khong goi y khach san TripAdvisor xa > 8 km", ks[0]["ds"] == [],
       str([z["ten"] for z in ks[0]["ds"]]))
    bk = main.dv.b
    tv = bk.ks[(bk.ks.vung == "hue") & bk.ks.gia.isna()]
    x0 = tv.iloc[0]
    g_ = bk.goi_y_khach_san("hue", "3sao", 7e5, gan=[(x0.lat, x0.lon)])
    kt("goi_y_khach_san(gan=[khu ngu]): chi khach san trong 8 km quanh khu", g_ and x0.ten in [z["ten"] for z in g_]
       and all(km_(x0.lat, x0.lon, z["lat"], z["lon"]) <= 8 for z in g_), str([z["ten"] for z in g_]))
    kt("goi_y_khach_san(gan=None): khong loc, nhu truoc", len(bk.goi_y_khach_san("hue", "3sao", 7e5)) == min(5, len(tv)))
    kt("goi_y_khach_san(gan=trung tam Hue) -> [] (khach san TripAdvisor o Hue deu xa trung tam)",
       bk.goi_y_khach_san("hue", "3sao", 7e5, gan=[(16.4637, 107.5909)]) == [])
    kt("cau mau: nhan 'Cặp đôi miền Trung' (khong con '3 vùng')", "💑 Cặp đôi miền Trung" in DV.CAU_MAU
       and not any("3 vùng" in k_ for k_ in DV.CAU_MAU), str(list(DV.CAU_MAU)))

    # 8) NHAT KY HANH VI khi DA DONG Y: keo tha / hoan tac ghi duoc vao CSDL tam; gia tri sai kieu cot khong lam loi
    import json as _json
    import sqlite3
    with sqlite3.connect(GHV.DB) as cn:
        sk = cn.execute("SELECT loai, ngay, du_lieu FROM su_kien WHERE ma_phien = ? AND loai IN ('sap_xep', 'hoan_tac')",
                        (H["x-phien"],)).fetchall()
    sx = [(n_, _json.loads(d_ or "{}")) for l_, n_, d_ in sk if l_ == "sap_xep"]
    kt("nhat ky (da dong y): keo tha ghi ds_ngay (ten diem tung ngay) vao du_lieu, cot ngay de trong",
       sx and all(n_ is None and isinstance(x.get("ds_ngay"), list) and len(x["ds_ngay"]) == 3 for n_, x in sx), str(sk)[:300])
    kt("nhat ky (da dong y): hoan tac ghi duoc", any(l_ == "hoan_tac" for l_, _, _ in sk), str(sk)[:200])
    nk_ = GHV.NhatKy({"ma_phien": "ktTienIchGhiSai"})
    nk_.dat_dong_y(True)
    try:
        nk_.ghi("thu_kieu_sai", ngay=[["A", "B"], ["C"]], hang={"x": 1}, thu_tu=np.int64(2), vung="hue")
        loi_ = None
    except Exception as e:  # noqa: BLE001
        loi_ = repr(e)
    with sqlite3.connect(GHV.DB) as cn:
        row = cn.execute("SELECT ngay, hang, thu_tu, vung, du_lieu FROM su_kien WHERE loai = 'thu_kieu_sai'").fetchone()
    kt("ghi nhat ky: gia tri sai kieu cot (danh sach / dict / so numpy) -> khong loi, chuyen vao du_lieu",
       loi_ is None and row is not None and row[0] is None and row[1] is None and row[2] == 2 and row[3] == "hue"
       and _json.loads(row[4])["ngay"] == [["A", "B"], ["C"]], str((loi_, row)))

print(f"\n{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

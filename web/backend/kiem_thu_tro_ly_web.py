# -*- coding: utf-8 -*-
"""
KIEM THU TRO LY AI TRA WEB (23/11/2026): gia + thong tin moi lay tu WEB (khong dung gia tham khao cua app), cong cu tim_web
(loc thong tin ca nhan khoi cau tim), trich so tien, luu dem xuong dia (TTL, gioi han so muc), uu tien trang moi / chinh
thuc, chay song song cong cu chi doc. Tavily GIA + mo hinh GIA - KHONG goi Groq / Tavily / WeatherAPI that.
CHAY (tu web/backend):  ..\\..\\.venv\\Scripts\\python.exe kiem_thu_tro_ly_web.py
"""
import datetime as dt
import json
import os
import sys
import tempfile
import time

tmp = tempfile.mkdtemp(prefix="kt_tlw_")
os.environ.update(TAI_KHOAN_DB=os.path.join(tmp, "tk.db"), HANH_VI_DB=os.path.join(tmp, "hv.db"), TU_BAT_NHUNG="0",
                  ANH_THEM="0", CAU_HINH_EMAIL=os.path.join(tmp, "email.json"), VAPID_FILE=os.path.join(tmp, "v.pem"),
                  TAT_THONG_BAO_DAY="1", TRA_WEB_CACHE=os.path.join(tmp, "tra_web.json"), OSRM_URL="", SO_LOI_GIAI="150")
for k in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY", "TAVILY_API_KEY", "WEATHERAPI_KEY", "SEARXNG_URL", "TRANG_CHINH_THUC", "GIOI_HAN_TAT"):
    os.environ.pop(k, None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fastapi.testclient import TestClient  # noqa: E402

os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
import main  # noqa: E402
import thoi_tiet  # noqa: E402

thoi_tiet.F_CACHE = os.path.join(tmp, "thoi_tiet_cache.json")
thoi_tiet._ht.clear()
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


class Rp:
    def __init__(self, ma, j, text=""):
        self.status_code, self._j, self.text = ma, j, text or json.dumps(j)

    def json(self):
        return self._j


goi = []
KQ_MAC_DINH = [
    {"title": "Bảng giá vé 2026", "url": "https://blog.vd/gia", "content": "Vé người lớn 200.000 đồng, trẻ em 100k; combo 1,2 triệu.",
     "published_date": "2026-05-01"},
    {"title": "Trang chính thức", "url": "https://dichvu.gov.vn/ve", "content": "Giá vé 200.000 đ/người. Hotline 0912345678.",
     "published_date": "2025-12-01"},
    {"title": "Tin cũ", "url": "https://tin.vd/cu", "content": "Năm 2024 giá vé 150.000 đồng.", "published_date": "2024-01-01"}]
KQ = {"ds": KQ_MAC_DINH, "tre": 0.0, "lan_400": False}


def post_gia(url, json=None, headers=None, timeout=None):
    goi.append(dict(json=dict(json or {})))
    if KQ.get("rong_khi_loc") and ("time_range" in (json or {}) or "2026" in (json or {}).get("query", "")):
        return Rp(200, {"results": []})                     # Tavily rong voi bo loc 1 nam / cau co nam
    if KQ["lan_400"] and "time_range" in (json or {}):
        KQ["lan_400"] = False
        return Rp(400, {"detail": "Invalid parameter: time_range"}, "Invalid parameter: time_range")
    if KQ["tre"]:
        time.sleep(KQ["tre"])
    return Rp(200, {"results": KQ["ds"]})


hn = dt.date.today()
with TestClient(main.app) as c:
    main.dv.cho()
    dv = main.dv
    import tra_web as TW
    import tro_ly_ai as T
    assert os.path.abspath(TW.f_luu()).startswith(os.path.abspath(tmp)), TW.f_luu()
    TW.requests.post = post_gia
    os.environ["TAVILY_API_KEY"] = "khoa-gia"

    # ------------------------------------------------------------------ 1) loc cau tim + trich so tien
    s = TW.lam_sach_cau_tim("giá phòng khách sạn Huế, email a.b@vd.vn sđt 0912 345 678 +84 987654321 cccd 079123456789 "
                            "https://x.vd/a")
    kt("loc cau tim: bo email, so dien thoai, CCCD, duong dan; giu noi dung du lich",
       "@" not in s and "0912" not in s and "987654321" not in s and "079123456789" not in s and "http" not in s
       and s.startswith("giá phòng khách sạn Huế"), s)
    try:
        TW.lam_sach_cau_tim("0912345678 @@")
        ok_ = False
    except TW.LoiTraWeb:
        ok_ = True
    kt("cau tim chi con so / ky tu -> tu choi", ok_)
    g = TW.trich_gia("Vé người lớn 200.000 đồng, trẻ em 100k; combo 1,2 triệu. Năm 2026, gọi 0912345678. Gửi xe 5.000đ")
    kt("trich gia: 200.000 đồng / 100k / 1,2 triệu / 5.000đ; bo nam va so dien thoai", [x["so_tien"] for x in g]
       == [200000, 100000, 1200000, 5000] and "người lớn" in g[0]["ngu_canh"], str(g))

    # ------------------------------------------------------------------ 2) tim_web: than goi Tavily, uu tien, luu dem
    TW.xoa_luu_dem()
    r = TW.tim_web("giá vé xe limousine Hà Nội Sa Pa, sđt 0912345678", "di_lai")
    b = goi[-1]["json"]
    kt("tim_web: cau tim da loc + them nam, time_range=year, country=vietnam, basic", "0912345678" not in b["query"]
       and b["query"].endswith(str(hn.year)) and b.get("time_range") == "year" and b["country"] == "vietnam"
       and b["search_depth"] == "basic", str(b))
    kt("ket qua: trang .gov.vn len dau (chinh thuc), roi trang moi; moi trang co danh sach gia",
       [x["trang"] for x in r["ket_qua"]] == ["dichvu.gov.vn", "blog.vd", "tin.vd"] and r["ket_qua"][0]["chinh_thuc"]
       and r["ket_qua"][1]["gia"][0]["so_tien"] == 200000, str([(x["trang"], x["gia"]) for x in r["ket_qua"]]))
    r2 = TW.tim_web("lễ hội ở Huế tháng này", "chung")
    kt("loai 'chung': khong ep nam, khong time_range", "time_range" not in goi[-1]["json"] and r2["loai"] == "chung")
    os.environ["TRANG_CHINH_THUC"] = "blog.vd"
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    r3 = TW.tim_web("giá vé cáp treo Bà Nà", "gia")
    kt("TRANG_CHINH_THUC: trang khai bao duoc danh dau chinh thuc", next(x for x in r3["ket_qua"] if x["trang"] == "blog.vd")["chinh_thuc"])
    os.environ.pop("TRANG_CHINH_THUC")
    n0 = len(goi)
    TW.xoa_luu_dem()                                                  # = khoi dong lai may chu: bo nho trong
    r4 = TW.tim_web("giá vé cáp treo Bà Nà", "gia")
    kt("luu dem XUONG DIA: 'khoi dong lai' van dung ket qua cu, khong ton luot Tavily", len(goi) == n0 and r4["tu_luu_dem"]
       and os.path.exists(TW.f_luu()))
    d = json.load(open(TW.f_luu(), encoding="utf-8"))
    for k_ in d:
        d[k_][0] -= 80 * 3600                                         # cu hon 72 gio
    json.dump(d, open(TW.f_luu(), "w", encoding="utf-8"), ensure_ascii=False)
    TW.xoa_luu_dem()
    TW.tim_web("giá vé cáp treo Bà Nà", "gia")
    kt("qua han (gia 72 gio) -> tra lai", len(goi) == n0 + 1)
    goc_td = TW.LUU_TOI_DA
    TW.LUU_TOI_DA = 3
    for i in range(5):
        TW.tim_web(f"giá vé tham quan điểm số {chr(65 + i)} Huế", "gia")
    kt("gioi han so muc luu dem (bo muc cu nhat)", len(json.load(open(TW.f_luu(), encoding="utf-8"))) == 3)
    TW.LUU_TOI_DA = goc_td
    KQ["lan_400"] = True
    n1 = len(goi)
    TW.tim_web("giờ mở cửa Đại Nội hôm nay", "gio_mo_cua")
    kt("Tavily khong nhan time_range (400) -> goi lai khong co tham so do", len(goi) == n1 + 2
       and "time_range" not in goi[-1]["json"])
    TW._dem.update(ngay=hn.isoformat(), so=TW.toi_da_ngay())
    try:
        TW.tim_web("giá vé tàu SE1 Hà Nội Huế", "di_lai")
        ok_ = False
    except TW.LoiTraWeb as e:
        ok_ = "giới hạn" in str(e)
    kt("tran luot / ngay dung CHUNG cho tra_gia + tim_web", ok_)
    TW._dem.update(ngay=None, so=0)

    # ------------------------------------------------------------------ 3) tro ly: web la nguon chinh
    p = main.ph("ktTroLyWeb00001")

    def mo_hinh(kich_ban):
        nk = []

        def g_(msgs, tools):
            nk.append(msgs)
            buoc = kich_ban[min(len(nk) - 1, len(kich_ban) - 1)]
            if isinstance(buoc, str):
                return {"role": "assistant", "content": buoc}
            return {"role": "assistant", "content": "", "tool_calls": [
                {"id": f"g{len(nk)}_{i}", "type": "function", "function": {"name": t, "arguments": json.dumps(a, ensure_ascii=False)}}
                for i, (t, a) in enumerate(buoc)]}
        return g_, nk
    kt("chi dan: gia lay tu web, tim_web cho gia phong / ve xe, so cua app chi du phong", "LẤY TỪ WEB" in T.HE_THONG
       and "tim_web" in T.HE_THONG and "ước lượng của ứng dụng" in T.HE_THONG)
    TW.xoa_luu_dem()
    g_, nk = mo_hinh([[("tim_web", {"cau_tim": "giá phòng khách sạn 3 sao Huế, số tôi 0912345678", "loai": "luu_tru"})],
                      "Trên web: dichvu.gov.vn ghi 200.000 đ (2025)."])
    r = T.TroLy(dv, g_).tra_loi(p, "khách sạn 3 sao ở Huế giá bao nhiêu? số tôi 0912345678")
    b = goi[-1]["json"]
    tw = [t for t in r["the"] if t["loai"] == "web"]
    kt("tim_web qua tro ly: cau tim khong chua so dien thoai; the 'web' co gia; tra loi khong bi gan canh bao",
       "0912345678" not in b["query"] and tw and tw[0]["ket_qua"][0]["gia"] and not r.get("so_chua_doi_chieu"),
       str(b) + str(r.get("tra_loi")))
    kt("tim_web: tham so sai (loai la, cau qua ngan) -> loi luoc do", "loi" in T.TroLy(dv, g_).chay_cong_cu(p, "tim_web",
       {"cau_tim": "giá vé", "loai": "abc"}) and "loi" in T.TroLy(dv, g_).chay_cong_cu(p, "tim_web", {"cau_tim": "ab"}))
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    tl = T.TroLy(dv, g_)
    kq = tl.cc_tra_gia_web("Đại Nội Huế", "Huế")
    kt("tra_gia_web: web co so tien -> KHONG kem gia tham khao cua app", kq.get("ket_qua") and "uoc_luong_ung_dung" not in kq,
       str(kq)[:200])
    KQ["ds"] = [{"title": "Giới thiệu", "url": "https://gioithieu.vd/a", "content": "Di tích nổi tiếng của Huế.",
                 "published_date": "2026-01-01"}]
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    kq = tl.cc_tra_gia_web("Đại Nội Huế", "Huế")
    kt("web KHONG co con so -> moi kem uoc luong cua ung dung (du phong)", (kq.get("uoc_luong_ung_dung") or {}).get("gia"),
       str(kq)[:300])
    KQ["ds"] = KQ_MAC_DINH
    kt("chi tiet dia diem: gia app co ghi chu 'có thể cũ – hỏi giá thì tra web'",
       "tra_gia_web" in (tl.cc_thong_tin_dia_diem("Đại Nội", "Huế").get("dia_diem") or {}).get("ghi_chu_gia", ""))

    # ------------------------------------------------------------------ 4) chay song song cong cu chi doc
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    KQ["tre"] = 0.6
    g_, nk = mo_hinh([[("tra_gia_web", {"ten": "Đại Nội", "vung": "Huế"}), ("tim_web", {"cau_tim": "giá vé xe Huế Đà Nẵng",
                                                                                         "loai": "di_lai"}),
                       ("tim_web", {"cau_tim": "lễ hội Huế tháng 12", "loai": "su_kien"})], "Xong."])
    t0 = time.time()
    r = T.TroLy(dv, g_).tra_loi(p, "giá vé Đại Nội, vé xe đi Đà Nẵng và lễ hội tháng 12")
    tg = time.time() - t0
    tool_ids = [m_["tool_call_id"] for m_ in nk[-1] if m_.get("role") == "tool"]
    kt("3 lan tra web trong 1 luot chay SONG SONG (< 1,5 s thay vi >= 1,8 s); thu tu tin tool giu nguyen",
       tg < 1.5 and tool_ids == ["g1_0", "g1_1", "g1_2"] and [x["ten"] for x in r["cong_cu"]] == ["tra_gia_web", "tim_web", "tim_web"],
       f"{tg:.2f}s {tool_ids}")
    KQ["tre"] = 0.0
    H = {"x-phien": "ktTroLyWeb00001"}
    g_, nk = mo_hinh([[("lap_lich", {"cau": "Huế 2 ngày 2 người 5 triệu"}), ("tim_web", {"cau_tim": "giá vé xe Huế"})], "Đã lập."])
    r = T.TroLy(dv, g_).tra_loi(p, "lập lịch Huế 2 ngày và giá vé xe")
    kt("luot co lap_lich (doi trang thai) + tim_web: ca 2 chay, lap_lich tuan tu, thu tu giu nguyen",
       [x["ten"] for x in r["cong_cu"]] == ["lap_lich", "tim_web"] and any(t["loai"] == "lich" for t in r["the"]),
       str(r.get("cong_cu")))

    # ------------------------------------------------------------------ 5) diem bieu dien: lich dien tren web + khung gio
    import dich_vu as DV
    kt("la_bieu_dien: rap xiec / nha hat / mua roi / show -> co; den, bao tang, bai bien -> khong",
       all(DV.la_bieu_dien(x) for x in ("Rạp Xiếc Trung ương", "Nhà hát Lớn Hà Nội", "Nhà hát Múa rối Thăng Long",
                                        "À Ố Show", "Ký ức Hội An", "Ca Huế trên sông Hương"))
       and not any(DV.la_bieu_dien(x) for x in ("Đền Ngọc Sơn", "Bảo tàng Dân tộc học", "Bãi biển Mỹ Khê", "Chợ Đông Ba",
                                                 "Hoàng thành Thăng Long")))
    kt("trich_gio: 19h30 / 9h / 20:00; bo nam, gia tien, so dien thoai, '24h'",
       TW.trich_gio("Suất diễn 19h30 thứ 7, chủ nhật 9h và 20:00; năm 2026, vé 200.000đ, hotline 1900 1234, mở 24h")
       == ["19:30", "09:00", "20:00"])
    KQ["ds"] = [{"title": "Lịch diễn Rạp Xiếc Trung ương tháng 12/2026", "url": "https://xiec.vd/lich",
                 "content": "Chương trình Xiếc vui: suất diễn 19h30 ngày 5/12 và 9h00 sáng chủ nhật 6/12. Vé 150.000đ.",
                 "published_date": "2026-11-15"},
                {"title": "Giới thiệu rạp xiếc", "url": "https://gioithieu.vd/xiec", "content": "Rạp nằm trong công viên Thống Nhất.",
                 "published_date": "2025-01-01"}]
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    n_goi = len(goi)
    kq = tl.cc_lich_dien("Rạp Xiếc Trung ương", "Hà Nội", "2026-12-05", "19:00-21:00")
    q = goi[-1]["json"]["query"] if len(goi) > n_goi else ""
    kt("lich_dien: cau tim 'lịch diễn <ten> ... tháng 12/2026', goi web 1 lan", len(goi) == n_goi + 1
       and q.startswith("lịch diễn Rạp Xiếc Trung ương") and "12/2026" in q, q)
    kt("lich_dien: gio dien web ghi [09:00, 19:30]; khung 19:00-21:00 -> trung suat 19:30",
       kq.get("gio_dien_tim_thay") == ["09:00", "19:30"] and kq.get("suat_trong_khung") == ["19:30"]
       and "trong" in kq.get("ket_luan", ""), str(kq)[:400])
    kt("lich_dien: ket qua co trang nguon + ngay dang; trang co ngay 5/12 duoc danh dau co_ngay",
       kq["ket_qua"][0]["url"] == "https://xiec.vd/lich" and kq["ket_qua"][0].get("co_ngay"), str(kq["ket_qua"])[:300])
    kq2 = tl.cc_lich_dien("Rạp Xiếc Trung ương", "Hà Nội", "2026-12-05", "10:00-11:30")
    kt("lich_dien: khung 10:00-11:30 -> KHONG trung suat nao, noi ro; lan 2 dung luu dem (khong goi web them)",
       kq2.get("suat_trong_khung") == [] and kq2.get("ket_luan", "").startswith("chưa thấy") and len(goi) == n_goi + 1,
       str(kq2)[:300])
    kt("lich_dien: tham so sai (ngay / khung gio sai dinh dang) -> loi luoc do",
       "loi" in tl.chay_cong_cu(p, "lich_dien", {"ten": "Rạp xiếc", "ngay": "5/12/2026"})
       and "loi" in tl.chay_cong_cu(p, "lich_dien", {"ten": "Rạp xiếc", "khung_gio": "tối nay"}))
    g_, nk = mo_hinh([[("lich_dien", {"ten": "Rạp Xiếc Trung ương", "vung": "Hà Nội", "ngay": "2026-12-05",
                                      "khung_gio": "19:00-21:00"})], "Web ghi suất 19h30 ngày 5/12 (xiec.vd)."])
    r = T.TroLy(dv, g_).tra_loi(p, "Rạp Xiếc Trung ương có suất diễn ngày 05/12/2026 không? Lịch tôi xếp 19:00–21:00.")
    kt("tro ly: goi lich_dien -> the 'web' 🎭 co nguon", [x["ten"] for x in r["cong_cu"]] == ["lich_dien"]
       and any(t["loai"] == "web" and "🎭" in t.get("ten", "") for t in r["the"]), str(r.get("the"))[:300])
    KQ["ds"] = KQ_MAC_DINH
    ds_ = c.get("/api/tim_nhanh", params={"q": "xiếc"}).json().get("dia_diem") or []
    if ds_:
        ct = c.get(f"/api/dia_diem/{ds_[0]['ma']}").json()
        kt("chi tiet dia diem bieu dien (du lieu that: " + ds_[0]["ten"] + ") co co bieu_dien=True",
           ct.get("bieu_dien") is True, str(ct)[:200])

    # ------------------------------------------------------------------ 6) luong Groq: tieng Viet KHONG vo (loi 23/11/2026)
    import io
    import requests as RQ
    cau_vn = "Bạn muốn đi cùng bao nhiêu người? Ngân sách ổn – đường đèo Mã Pì Lèng đẹp nhất."
    khuc = [cau_vn[i:i + 7] for i in range(0, len(cau_vn), 7)]
    than_sse = "".join("data: " + json.dumps({"choices": [{"delta": {"content": k}}]}, ensure_ascii=False) + "\n\n"
                       for k in khuc) + "data: [DONE]\n\n"

    def post_luong(url, headers=None, json=None, timeout=None, stream=False):
        r_ = RQ.models.Response()
        r_.status_code = 200
        r_.headers["Content-Type"] = "text/event-stream"           # KHONG co charset -> requests doan ISO-8859-1
        r_.encoding = RQ.utils.get_encoding_from_headers(r_.headers)
        r_.raw = io.BytesIO(than_sse.encode("utf-8"))
        return r_

    goc_post = T.requests.post
    T.requests.post = post_luong
    os.environ["GROQ_API_KEY"] = "khoa-gia"
    try:
        ra = list(T.goi_groq_dong([{"role": "user", "content": "x"}], []))
    finally:
        T.requests.post = goc_post
        os.environ.pop("GROQ_API_KEY", None)
    kt("luong Groq 'text/event-stream' khong charset: tieng Viet giu nguyen (khong 'Báº¡n'), doan chu + tin cuoi dung",
       "".join(x for k_, x in ra if k_ == "chu") == cau_vn and ra[-1][0] == "xong"
       and {k_: v_ for k_, v_ in ra[-1][1].items() if k_ not in ("_usage", "_nha")} == {"role": "assistant", "content": cau_vn},
       str(ra[-1])[:160])

    # ------------------------------------------------------------------ 7) web RONG -> tim rong hon 1 lan, khong luu 72 gio
    TW.xoa_luu_dem()
    if os.path.exists(TW.f_luu()):
        os.remove(TW.f_luu())
    KQ["rong_khi_loc"] = True
    n0 = len(goi)
    kq = TW.tra_gia("Thác Bản Giốc", "Cao Bằng")
    kt("Tavily rong (loc 1 nam, cau co '2026') -> goi lai 1 lan KHONG time_range, KHONG so nam -> co ket qua + luu_y",
       len(goi) == n0 + 2 and "time_range" not in goi[-1]["json"] and "2026" not in goi[-1]["json"]["query"]
       and kq["ket_qua"] and kq.get("tim_rong_hon") and "rộng hơn" in kq["luu_y"], str([g["json"] for g in goi[n0:]])[:300])
    KQ["ds"] = []
    TW.xoa_luu_dem()
    n0 = len(goi)
    kq = TW.tra_gia("Điểm Không Ai Biết", "Cao Bằng")
    TW._luu[f"gia|{kq['cau_tim']}"] = (time.time() - 2 * 3600, TW._luu[f"gia|{kq['cau_tim']}"][1])   # luu 2 gio truoc
    kq2 = TW.tra_gia("Điểm Không Ai Biết", "Cao Bằng")
    kt("ket qua RONG chi luu dem 1 gio (2 gio sau tim lai, khong giu 72 gio)", kq["ket_qua"] == [] and not kq2.get("tu_luu_dem")
       and len(goi) == n0 + 4, f"{len(goi) - n0} lan goi")
    KQ["ds"], KQ["rong_khi_loc"] = KQ_MAC_DINH, False

    # ------------------------------------------------------------------ 8) THEM diem xa vuot tien ngay (Thac Ban Gioc)
    ph8 = main.ph("ktTroLyWeb00008")
    dv.mot_cau(ph8, "Tôi muốn đi Cao Bằng 3 ngày 2 đêm xuất phát từ Đà Nẵng ngân sách 6 triệu", "2026-12-07")
    cu8 = [x["ten"] for n_ in ph8.kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
    g_, nk = mo_hinh([[("sua_lich", {"cau": "thêm Thác Bản Giốc"})], "Đã thêm Thác Bản Giốc, vượt ngân sách."])
    r = T.TroLy(dv, g_).tra_loi(ph8, "tôi muốn thêm thác Bản Giốc vào lịch trình của tôi")
    moi8 = [x["ten"] for n_ in ph8.kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
    tin8 = next((json.loads(m_["content"]) for m_ in nk[-1] if m_.get("role") == "tool"), {})
    lich8 = dv.ket_qua(ph8, [])
    kt("them Thac Ban Gioc (86 km, taxi > tien 1 ngay): DA XEP, giu cac diem cu", "Thác Bản Giốc" in moi8
       and all(t in moi8 for t in cu8), f"{cu8} -> {moi8}")
    kt("vuot ngan sach noi ro: thong bao + canh bao dau tien + con_du < 0 + vuot_ngan_sach.diem",
       "VƯỢT ngân sách" in " ".join(tin8.get("da_lam", [])) and lich8["con_du"] < 0
       and lich8["canh_bao"][0].startswith("Vượt ngân sách") and "Thác Bản Giốc" in (lich8.get("vuot_ngan_sach") or {}).get("diem", []),
       str(tin8.get("da_lam"))[:300])
    r = dv.hoan_tac(ph8)
    kt("hoan tac -> ve lich cu trong ngan sach", r["lich"]["con_du"] >= 0 and "Thác Bản Giốc" not in
       [x["ten"] for n_ in ph8.kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"])
    kt("quy tac tro ly: them diem -> sua_lich ngay; khong noi ly do la thieu gia web",
       "sua_lich \"thêm X\"" in T.HE_THONG and "thiếu giá trên web" in T.HE_THONG)

    # ------------------------------------------------------------------ 9) KHONG XEP DUOC -> NOI LY DO CU THE
    import numpy as np
    import lap_lich_vn as LV
    bl = dv.b
    k9 = next(k for k, d_ in enumerate(bl.dd) if d_["ten"] == "Thác Bản Giốc")
    y9 = LV.YeuCauVN(vung="cao_bang", gio_bat_dau=8 * 60, gio_ket_thuc=22 * 60, so_nguoi=2)
    di9 = np.array([[0, 130, 0], [130, 0, 130], [0, 130, 0]], float)      # 2 gio 10 phut moi chieu
    tien0 = np.zeros((3, 3))
    l1 = bl._ly_do_khong_xep(k9, y9, [k9], {k9: (450, 600, 90)}, di9, tien0, [0.0, 0.0], 2, 1e6, "Khách sạn (TP Cao Bằng)")
    kt("ly do GIO DONG CUA: toi noi ~10:10, khong du 1 gio 30 phut truoc 10:00", "tới nơi khoảng 10:10" in l1
       and "1 giờ 30 phút" in l1 and "đóng cửa 10:00" in l1, l1)
    l2 = bl._ly_do_khong_xep(k9, LV.replace(y9, gio_ket_thuc=12 * 60), [k9], {k9: (450, 1020, 90)}, di9, tien0, [0.0, 0.0],
                             2, 1e6, "Khách sạn")
    kt("ly do KET THUC NGAY: di ve 4 gio 20 phut + 1 gio 30 phut, khong kip truoc 12:00", "4 giờ 20 phút" in l2
       and "trước 12:00" in l2, l2)
    tien9 = np.array([[0, 900_000, 0], [0, 0, 1_700_000], [0, 0, 0]], float)
    l3 = bl._ly_do_khong_xep(k9, y9, [k9], {k9: (450, 1020, 90)}, di9, tien9, [0.0, 80_000.0], 2, 800_000, "Khách sạn")
    kt("ly do TIEN NGAY: di lai + ve ~2.680.000 d vuot muc chi con lai 800.000 d", "2.680.000" in l3 and "800.000" in l3
       and "giờ" not in l3.split("đi lại")[0], l3)
    kq_g = {"ngay": [{"bat_buoc_bi_bo": {"X": "lý do A"}}, {"bat_buoc_bi_bo": {"X": "lý do A"}}, {"bat_buoc_bi_bo": {"X": "lý do B"}}]}
    kt("gom ly do theo ngay: 'ngày 1, 2: lý do A; ngày 3: lý do B'",
       dv.ly_do_khong_xep(kq_g, "X") == "ngày 1, 2: lý do A; ngày 3: lý do B")
    ph9 = main.ph("ktTroLyWeb00009")
    r9 = dv.mot_cau(ph9, "Cao Bằng 2 ngày 1 đêm từ Đà Nẵng 6 triệu, phải đi Thác Bản Giốc", "2026-12-07")
    kx = {x["ten"]: x["ly_do"] for x in (r9.get("lich") or {}).get("khong_xep") or []}
    xep9 = [m["ten"] for n_ in (r9.get("lich") or {}).get("ngay", []) for m in n_.get("muc", [])]
    kt("cau 'phải đi Thác Bản Giốc' khong xep duoc -> lich.khong_xep co ly do cu the theo ngay (khong con cau chung)",
       "Thác Bản Giốc" in xep9 or ("Thác Bản Giốc" in kx and kx["Thác Bản Giốc"].startswith("ngày 1")
                                    and "không đủ thời gian hoặc vượt ngân sách ngày" not in kx["Thác Bản Giốc"]), str(kx)[:300])
    g_, nk = mo_hinh([[("lap_lich", {"cau": "Hà Nội 3 ngày 2 người 300 nghìn"})], "Ngân sách không đủ."])
    T.TroLy(dv, g_).tra_loi(main.ph("ktTroLyWeb00010"), "Hà Nội 3 ngày 2 người 300 nghìn")
    tin10 = next((json.loads(m_["content"]) for m_ in nk[-1] if m_.get("role") == "tool"), {})
    kt("tro ly: ngan sach khong du -> cong cu tra khong_lap_duoc + ly_do (chi phi co dinh) + goi_y, khong tra lich rong",
       tin10.get("khong_lap_duoc") and "không đủ" in tin10.get("ly_do", "") and "tong_chi_phi_uoc_tinh" not in tin10,
       str(tin10)[:300])
    kt("quy tac tro ly: khong lap / xep duoc -> noi ro ly do cong cu tra", "luôn nói rõ lý do" in T.HE_THONG)

    # ------------------------------------------------------------------ 10) goi y GHEP VUNG chi khi vung thieu diem
    import dich_vu as DV2
    kt("vung du diem (Da Nang - Hoi An 3 ngay) co ngay 0-1 diem (do tien / quang duong) -> KHONG goi y ghep vung xa",
       dv.goi_y_ghep(["da_nang_hoi_an"], 3, 11, ngay_thua=1) is None)
    it = min((v for v in dv.vung if dv.so_diem_vung(v) > 0), key=dv.so_diem_vung)
    so_ngay = dv.so_diem_vung(it) // DV2.DIEM_MOI_NGAY + 3
    g = dv.goi_y_ghep([it], so_ngay, 11)
    kt(f"vung it diem ({it}, {dv.so_diem_vung(it)} diem, {so_ngay} ngay) -> van goi y ghep",
       g is not None and g["so_diem"] < g["can"], str(g)[:200])

print(f"{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

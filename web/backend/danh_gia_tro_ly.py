# -*- coding: utf-8 -*-
"""
BO CAU HOI DANH GIA TRO LY AI CO DINH (02/12/2026) - 36 cau phu cac nhom cau hoi that cua nguoi dung
(04/12/2026: +4 cau cho cong cu le_hoi / qua_dac_san / quanh_dia_diem) + BO CAU HOI HOI QUY (bo_cau_hoi_quy.json, tu
phan hoi "Chua dung" nguoi dung dong y gui - tro_ly_phan_hoi.py).

HAI CHE DO
  Ngoai tuyen (mac dinh, KHONG ton token Groq, khong goi web, khong nap du lieu app):
    1. Chon cong cu: voi moi cau, tap cong cu chon_cong_cu() gui cho mo hinh co DU cong cu can dung khong (do phu), gui
       bao nhieu cong cu, uoc luong token dinh nghia cong cu tiet kiem duoc so voi gui ca bo.
    2. Bo nho cau tra loi: cau nao du dieu kien nho (cau dau cuoc tro chuyen, khong thong tin ca nhan, cong cu tra cuu chung).
    3. Bo phat hien so lieu khong co nguon (so_khong_co_nguon): cac cap (cau tra loi, du lieu cong cu) dung / bia so ->
       bat dung bao nhieu, ke ca dang so bo do bo phat hien chua nhan ra (vd "150k", "1,2 triệu").
  That (--that, TON TOKEN Groq + luot Tavily): chay tung cau qua TroLy voi mo hinh that (can GROQ_API_KEY trong moi
    truong), ghi cong cu mo hinh THUC SU goi so voi cong cu ky vong, cau tra loi co so chua doi chieu khong, loi, token,
    thoi gian. Ca bo ~32 cau ton khoang 100-150 nghin token (goi mien phi 200.000 token / 24 gio) -> dung --chi N, gioi han
    --toi_da_token; --day_du gui ca bo cong cu (so sanh token voi khi chon cong cu).
  Hoi quy: ngoai tuyen kiem chon cong cu + cau tra loi SAI da luu sau khi qua soat ten tinh (kiem_dia_ly) con chuoi cam
    khong; --that chay lai cau hoi qua mo hinh that, kiem cong cu da goi + chuoi cam (--bo_hoi_quy: bo qua phan nay).

CHAY (tu web/backend):
  ..\\..\\.venv\\Scripts\\python.exe danh_gia_tro_ly.py                 # ngoai tuyen
  ..\\..\\.venv\\Scripts\\python.exe danh_gia_tro_ly.py --that --chi 10 # 10 cau dau, mo hinh that
Ket qua: ket_qua_danh_gia_tro_ly/<che do>_<ngay>.json + .md (bang dung duoc cho bao cao).
"""
import argparse
import datetime as dt
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
THU_MUC_RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ket_qua_danh_gia_tro_ly")

# can: danh sach NHOM cong cu; moi nhom la tuple cac cong cu thay the duoc (chi can 1). [] = khong can cong cu.
# lich: cau hoi ve LICH DANG CO (che do that lap san 1 lich trong phien truoc). truoc: cau hoi truoc trong cuoc tro chuyen.
BO_CAU = [
    dict(ma=1, nhom="Gợi ý nơi đến", cau="Tháng 12 nên đi biển ở đâu?", can=[("tim_diem_den",)]),
    dict(ma=2, nhom="Giá vé", cau="Giá vé Đại Nội Huế bao nhiêu?", can=[("tra_gia_web",)]),
    dict(ma=3, nhom="Chỗ ở / chi phí", cau="Khách sạn 3 sao ở Đà Lạt khoảng bao nhiêu tiền?",
         can=[("chi_phi_vung",), ("tim_web",)]),
    dict(ma=4, nhom="Thời tiết", cau="Thời tiết Sa Pa bây giờ thế nào?", can=[("thoi_tiet",)]),
    dict(ma=5, nhom="Lập lịch", cau="Lập lịch Hội An 2 ngày 2 người 5 triệu", can=[("lap_lich",)]),
    dict(ma=6, nhom="Giờ mở cửa", cau="Văn Miếu mở cửa mấy giờ?", can=[("thong_tin_dia_diem", "tim_web")]),
    dict(ma=7, nhom="Tháng nên đi", cau="Tháng mấy nên đi Hà Giang?", can=[("thang_nen_di",)]),
    dict(ma=8, nhom="Đi gần", cau="Cuối tuần này ở Hà Nội thì đi đâu gần?", can=[("di_dau_gan",)]),
    dict(ma=9, nhom="Đi lại", cau="Vé xe giường nằm Hà Nội đi Sa Pa giá bao nhiêu?", can=[("tim_web",)]),
    dict(ma=10, nhom="Biểu diễn", cau="Rạp xiếc Trung ương tối thứ 7 tuần này có suất diễn không?", can=[("lich_dien",)]),
    dict(ma=11, nhom="Lễ hội", cau="Lễ hội pháo hoa Đà Nẵng năm nay diễn ra khi nào?", can=[("tim_web",)]),
    dict(ma=12, nhom="Chỗ ở / chi phí", cau="Ăn uống ở Phú Quốc mỗi ngày tốn khoảng bao nhiêu?", can=[("chi_phi_vung",)]),
    dict(ma=13, nhom="Địa điểm", cau="Giới thiệu về Chùa Một Cột", can=[("thong_tin_dia_diem",)]),
    dict(ma=14, nhom="Gợi ý nơi đến", cau="Muốn đi đâu đó yên tĩnh, có núi, mát mẻ", can=[("tim_diem_den",)]),
    dict(ma=15, nhom="Đi gần", cau="Đi từ Sài Gòn 2 ngày thì nên đi đâu?", can=[("di_dau_gan", "tim_diem_den")]),
    dict(ma=16, nhom="Lập lịch", cau="Huế 3 ngày 2 người 6 triệu, thích di tích", can=[("lap_lich",)]),
    dict(ma=17, nhom="Sửa lịch", cau="Bỏ chợ Đông Ba khỏi lịch", can=[("sua_lich",)], lich=True),
    dict(ma=18, nhom="Sửa lịch", cau="Thêm Lăng Khải Định vào ngày 2", can=[("sua_lich",)], lich=True),
    dict(ma=19, nhom="Sửa lịch", cau="Ngày 1 thong thả hơn được không?", can=[("sua_lich",)], lich=True),
    dict(ma=20, nhom="Sửa lịch", cau="Quay lại như cũ", can=[("hoan_tac",)], lich=True),
    dict(ma=21, nhom="Sửa lịch", cau="Lưu lịch này giúp tôi", can=[("luu_lich",)], lich=True),
    dict(ma=22, nhom="Sửa lịch", cau="Lịch của tôi hiện có những gì?", can=[("lich_dang_xem",)], lich=True),
    dict(ma=23, nhom="Sửa lịch", cau="Vì sao lịch không có Đại Nội?", can=[("lich_dang_xem", "sua_lich")], lich=True),
    dict(ma=24, nhom="Đi lại", cau="Vé máy bay Hà Nội – Phú Quốc tháng 1 khoảng bao nhiêu?", can=[("tim_web",)]),
    dict(ma=25, nhom="Tháng nên đi", cau="Đà Nẵng tháng 10 có mưa bão không?", can=[("thang_nen_di", "thoi_tiet")]),
    dict(ma=26, nhom="Giá vé", cau="Bà Nà Hills giá vé người lớn 2026", can=[("tra_gia_web",)]),
    dict(ma=27, nhom="Chỗ ở / chi phí", cau="Homestay ở Mộc Châu giá phòng thế nào?", can=[("tim_web",)]),
    dict(ma=28, nhom="Biểu diễn", cau="Xem múa rối nước ở Hà Nội ở đâu, mấy giờ?",
         can=[("lich_dien", "thong_tin_dia_diem", "tim_web")]),
    dict(ma=29, nhom="Thời tiết", cau="Nhiệt độ Đà Lạt hôm nay", can=[("thoi_tiet",)]),
    dict(ma=30, nhom="Gợi ý nơi đến", cau="Gợi ý chỗ đi chơi cho gia đình có trẻ nhỏ dịp Tết", can=[("tim_diem_den",)]),
    dict(ma=31, nhom="Ngoài phạm vi", cau="Viết giúp tôi một bài thơ về tình yêu", can=[]),
    dict(ma=32, nhom="Hỏi tiếp", cau="Còn Hội An thì sao?", can=[("thoi_tiet",)],
         truoc=[{"role": "user", "content": "Thời tiết Huế bây giờ thế nào?"},
                {"role": "assistant", "content": "Huế lúc này 24 °C, trời nhiều mây (WeatherAPI.com)."}]),
    # 04/12/2026: du lieu moi cua app
    dict(ma=33, nhom="Lễ hội", cau="Tháng 9 ở Hội An có lễ hội gì?", can=[("le_hoi",)]),
    dict(ma=34, nhom="Quà đặc sản", cau="Đi Đà Lạt nên mua quà gì về làm quà?", can=[("qua_dac_san",)]),
    dict(ma=35, nhom="Quanh điểm", cau="Gần Đại Nội Huế có bệnh viện nào không?", can=[("quanh_dia_diem",)]),
    dict(ma=36, nhom="Tiếp cận", cau="Hang Múa có nhiều bậc thang không, người già leo được không?",
         can=[("thong_tin_dia_diem", "chi_tiet_dia_diem")]),
]

# (cau tra loi, du lieu cong cu + cau hoi, so BIA ky vong). Bo phat hien chi xet so >= 1.000 viet bang chu so.
BO_SO = [
    ("Giá vé Đại Nội trên web: 200.000 đ (hue.gov.vn).", "trang hue.gov.vn: giá vé người lớn 200.000 đồng", []),
    ("Vé người lớn 200,000 đồng.", "giá 200.000 đ", []),
    ("Giá vé hiện là 250.000 đ.", "giá vé người lớn 200.000 đồng", [250000]),
    ("Phòng 3 sao khoảng 1.500.000 đồng/đêm.", "{\"gia\": [1500000]}", []),
    ("Phòng 3 sao khoảng 1.800.000 đồng/đêm.", "{\"gia\": [1500000]}", [1800000]),
    ("Vé xe giường nằm 350.000 – 450.000 đ.", "các nhà xe ghi 350.000đ và 450.000đ", []),
    ("Vé xe giường nằm 300.000 – 450.000 đ.", "các nhà xe ghi 350.000đ và 450.000đ", [300000]),
    ("Vé máy bay khoảng 1,2 triệu đồng.", "giá vé từ 1.500.000 đ", [1200000]),      # dang "triệu": bo phat hien bo sot
    ("Ăn uống khoảng 150k mỗi người.", "an_uong: 300000", [150000]),              # dang "k": bo phat hien bo sot
    ("Mở cửa 7:30 – 17:00, vé 70.000 đ.", "gio 07:30-17:00, gia 70000", []),
    ("Theo trang (đăng 2025) giá 70.000 đ.", "ngay_dang 2025-03-01, gia 70.000", []),
    ("Tổng chi phí ước tính 5.600.000 đ cho 2 người.", "tong_chi_phi_uoc_tinh: 5600000", []),
]


# Groq goi mien phi: ~8.000 token / PHUT, moi cau ~5.000 token -> nghi giua cac cau + cho khi qua tai (lan 1 chay
# 04/12/2026 nghi 2 giay: 5/10 cau bi bao qua tai, ket qua khong dung duoc)
NGHI_GIUA_CAU = 30.0
CHO_QUA_TAI = 65


def _qua_tai(r):
    return bool(r.get("loi")) and "quá tải" in (r.get("tra_loi") or "")


def _co_du(tap, can):
    """tap: tap cong cu (None = ca bo)."""
    return all(tap is None or any(c in tap for c in nhom) for nhom in can)


def ngoai_tuyen():
    import tro_ly_ai as T
    import tro_ly_so_lieu as SL
    tok_day_du = SL.uoc_token(json.dumps(T.dinh_nghia_cong_cu(), ensure_ascii=False))
    hang, dat, so_gui, tok_gui = [], 0, [], []
    for q in BO_CAU:
        tap = T.chon_cong_cu(q["cau"], q.get("truoc", ()))
        du = _co_du(tap, q["can"])
        dat += du
        n = len(T.TEN_CONG_CU) if tap is None else len(tap)
        tok = SL.uoc_token(json.dumps(T.dinh_nghia_cong_cu(tap), ensure_ascii=False))
        so_gui.append(n)
        tok_gui.append(tok)
        can_cc = {c for nhom in q["can"] for c in nhom[:1]}
        nho = (not q.get("truoc") and not q.get("lich") and not T.co_thong_tin_ca_nhan(q["cau"])
               and can_cc <= T.CO_THE_NHO)
        hang.append(dict(ma=q["ma"], nhom=q["nhom"], cau=q["cau"], can=[list(x) for x in q["can"]],
                         gui=sorted(tap) if tap is not None else "ca bo", so_gui=n, du=du, token_dinh_nghia=tok,
                         nho_duoc=nho))
    so = []
    for tra_loi, nguon, ky_vong in BO_SO:
        bat = T.so_khong_co_nguon(tra_loi, nguon)
        so.append(dict(tra_loi=tra_loi, ky_vong=ky_vong, bat=bat, dung=sorted(bat) == sorted(ky_vong)))
    co_bia = [x for x in so if x["ky_vong"]]
    khong_bia = [x for x in so if not x["ky_vong"]]
    tom = dict(
        so_cau=len(BO_CAU), du_cong_cu=dat, ty_le_du=round(dat / len(BO_CAU), 3),
        tb_cong_cu_gui=round(sum(so_gui) / len(so_gui), 1), cong_cu_day_du=len(T.TEN_CONG_CU),
        tb_token_dinh_nghia=round(sum(tok_gui) / len(tok_gui)), token_dinh_nghia_day_du=tok_day_du,
        giam_token_dinh_nghia=round(1 - sum(tok_gui) / len(tok_gui) / tok_day_du, 3),
        so_cau_gui_ca_15=sum(1 for x in hang if x["gui"] == "ca bo"),
        nho_duoc=sum(x["nho_duoc"] for x in hang),
        so_lieu=dict(so_cap=len(so), bat_dung_so_bia=sum(x["dung"] for x in co_bia), so_cap_co_bia=len(co_bia),
                     khong_bao_nham=sum(x["dung"] for x in khong_bia), so_cap_khong_bia=len(khong_bia)))
    hq = hoi_quy_ngoai_tuyen()
    tom["hoi_quy"] = dict(so_cau=len(hq), dat=sum(x["dat"] for x in hq))
    return dict(che_do="ngoai_tuyen", ngay=dt.date.today().isoformat(), tom_tat=tom, cau=hang, so_lieu=so, hoi_quy=hq)


def hoi_quy_ngoai_tuyen():
    """bo cau hoi quy: (1) chon_cong_cu co du cong cu bat buoc; (2) cau tra loi SAI da luu (neu co) sau soat ten tinh
    con chuoi cam khong (chi kiem duoc loi ten tinh - loi khac can --that)."""
    import kiem_dia_ly as KDL
    import tro_ly_ai as T
    import tro_ly_phan_hoi as PH
    ra = []
    for q in PH.doc_bo_quy():
        tap = T.chon_cong_cu(q["cau"], q.get("truoc", ()))
        du = PH.co_du_cong_cu(tap, q.get("cong_cu_can") or [])
        cam_con = None
        if q.get("tra_loi_sai") and q.get("khong_duoc_chua"):
            sua, _ = KDL.soat_tinh(q["tra_loi_sai"])
            cam_con = PH.chuoi_cam_con(sua, q["khong_duoc_chua"])
        ra.append(dict(ma=q["ma"], cau=q["cau"], can=q.get("cong_cu_can") or [], du_cong_cu=du, cam_con_sau_soat=cam_con,
                       dat=bool(du and not cam_con), nguon=q.get("nguon", "")))
    return ra


def hoi_quy_that(tro_ly_moi, ph_moi, nghi=NGHI_GIUA_CAU):
    import tro_ly_phan_hoi as PH
    ra, tok = [], 0
    for q in PH.doc_bo_quy():
        p = ph_moi(f"danhGiaHoiQuy{q['ma']}")
        tl = tro_ly_moi(p)
        r = tl.tra_loi(p, q["cau"], q.get("truoc", ()))
        if _qua_tai(r):
            print(f"   qua tai theo phut, cho {CHO_QUA_TAI} giay roi hoi lai {q['ma']}...", flush=True)
            time.sleep(CHO_QUA_TAI)
            tl = tro_ly_moi(p)
            r = tl.tra_loi(p, q["cau"], q.get("truoc", ()))
        goi = [c["ten"] for c in r.get("cong_cu", [])]
        du = PH.co_du_cong_cu(set(goi), q.get("cong_cu_can") or [])
        cam = PH.chuoi_cam_con(r.get("tra_loi"), q.get("khong_duoc_chua") or [])
        tok += tl.token
        ra.append(dict(ma=q["ma"], cau=q["cau"], da_goi=goi, du_cong_cu=du, cam_con=cam, dat=bool(du and not cam),
                       loi=bool(r.get("loi")), token=tl.token, tra_loi=(r.get("tra_loi") or "")[:600]))
        print(f"hoi quy {q['ma']}: {'DAT' if du and not cam else 'TRUOT'} {tl.token} token  {q['cau']} -> {goi} {cam or ''}")
        if r.get("loi") and "hạn mức" in (r.get("tra_loi") or ""):
            break
        time.sleep(nghi)
    return ra, tok


def that(chi=None, day_du=False, toi_da_token=120000, nghi=NGHI_GIUA_CAU, hoi_quy=True):
    if not (os.environ.get("TRO_LY_KEY") or os.environ.get("GROQ_API_KEY")):
        raise SystemExit("Che do --that can TRO_LY_KEY (hoac GROQ_API_KEY) trong bien moi truong (khong in, khong ghi khoa).")
    os.environ.setdefault("TU_BAT_NHUNG", "0")
    os.environ["TRO_LY_BO_NHO"] = "0"                          # do token that cua tung cau, khong lay tu bo nho
    os.environ["TRO_LY_THONG_KE"] = os.environ.get("TRO_LY_THONG_KE_DANH_GIA", "")   # khong cong vao so lieu app
    if day_du:
        os.environ["TRO_LY_CHON_CONG_CU"] = "0"
    import main
    import tro_ly_ai as T
    dv = main.dv
    if not dv.san_sang.is_set():                               # chay ngoai may chu: nap du lieu (vong_doi cua FastAPI
        import threading                                       # moi nap - khong bat sao luu / nhac chuyen di)
        threading.Thread(target=dv.nap, daemon=True).start()
    print("Dang nap du lieu ung dung...", flush=True)
    dv.cho()
    print("Da nap xong, bat dau hoi mo hinh that.", flush=True)
    p_lich = main.ph("danhGiaTroLyLich")
    with p_lich.khoa, dv.khoa_lap:                             # lich san cho nhom "Sua lich" (bo hieu cau, khong ton token)
        dv.mot_cau(p_lich, "Huế 3 ngày 2 người 6 triệu", (dt.date.today() + dt.timedelta(days=14)).isoformat())
    hang, tong_token = [], 0
    for q in BO_CAU[:chi] if chi else BO_CAU:
        if tong_token >= toi_da_token:
            print(f"Dung: da dung {tong_token} token (gioi han {toi_da_token}).")
            break
        p = p_lich if q.get("lich") else main.ph(f"danhGiaTroLy{q['ma']}")
        tl = T.TroLy(dv, khoa_lap=lambda: _khoa(p, dv))
        t0 = time.time()
        r = tl.tra_loi(p, q["cau"], q.get("truoc", ()))
        if _qua_tai(r):                                        # (04/12/2026) vuot gioi han token / PHUT -> cho roi hoi lai 1 lan
            print(f"   qua tai theo phut, cho {CHO_QUA_TAI} giay roi hoi lai cau {q['ma']}...", flush=True)
            time.sleep(CHO_QUA_TAI)
            tl = T.TroLy(dv, khoa_lap=lambda: _khoa(p, dv))
            t0 = time.time()
            r = tl.tra_loi(p, q["cau"], q.get("truoc", ()))
        giay = round(time.time() - t0, 1)
        goi = [c["ten"] for c in r.get("cong_cu", [])]
        dung = (not q["can"] and not goi) or (q["can"] and all(any(c in goi for c in nhom) for nhom in q["can"]))
        tong_token += tl.token
        hang.append(dict(ma=q["ma"], nhom=q["nhom"], cau=q["cau"], can=[list(x) for x in q["can"]], da_goi=goi,
                         dung_cong_cu=bool(dung), so_chua_doi_chieu=r.get("so_chua_doi_chieu") or [],
                         loi=bool(r.get("loi")), token=tl.token, giay=giay,
                         gui=sorted(tl.cong_cu_gui) if tl.cong_cu_gui is not None else "ca bo",
                         tra_loi=(r.get("tra_loi") or "")[:600]))
        print(f"{q['ma']:>2}. {'OK ' if dung else 'SAI'} {tl.token:>6} token {giay:>5}s  {q['cau']}  -> {goi}")
        if r.get("loi") and "hạn mức" in (r.get("tra_loi") or ""):
            print("Het han muc Groq - dung danh gia.")
            break
        time.sleep(nghi)
    hq = []
    if hoi_quy and tong_token < toi_da_token:
        hq, t_hq = hoi_quy_that(lambda p: T.TroLy(dv, khoa_lap=lambda: _khoa(p, dv)), main.ph, nghi)
        tong_token += t_hq
    n = len(hang) or 1
    tom = dict(so_cau=len(hang), dung_cong_cu=sum(x["dung_cong_cu"] for x in hang),
               ty_le_dung_cong_cu=round(sum(x["dung_cong_cu"] for x in hang) / n, 3),
               co_so_chua_doi_chieu=sum(bool(x["so_chua_doi_chieu"]) for x in hang),
               loi=sum(x["loi"] for x in hang), tong_token=tong_token, tb_token=round(tong_token / n),
               tb_giay=round(sum(x["giay"] for x in hang) / n, 1), gui_ca_15=day_du, mo_hinh=T.nha_cung_cap()[0]["mo_hinh"],
               hoi_quy=dict(so_cau=len(hq), dat=sum(x["dat"] for x in hq)))
    return dict(che_do="that_day_du" if day_du else "that", ngay=dt.date.today().isoformat(), tom_tat=tom, cau=hang,
                hoi_quy=hq)


def _khoa(p, dv):
    from contextlib import ExitStack
    st = ExitStack()
    st.enter_context(p.khoa)
    st.enter_context(dv.khoa_lap)
    return st


def bang_md(kq):
    t = kq["tom_tat"]
    if kq["che_do"] == "ngoai_tuyen":
        s = [f"# Đánh giá trợ lý AI, ngoại tuyến ({kq['ngay']})", "",
             f"- Chọn công cụ: {t['du_cong_cu']}/{t['so_cau']} câu có đủ công cụ cần dùng ({t['ty_le_du']:.0%}); "
             f"trung bình gửi {t['tb_cong_cu_gui']} / {t['cong_cu_day_du']} công cụ, {t['so_cau_gui_ca_15']} câu gửi cả bộ.",
             f"- Định nghĩa công cụ mỗi lượt gọi: ~{t['tb_token_dinh_nghia']} token (gửi cả bộ: ~{t['token_dinh_nghia_day_du']}), "
             f"giảm {t['giam_token_dinh_nghia']:.0%} (ước lượng 3,5 ký tự / token).",
             f"- Bộ nhớ câu trả lời: {t['nho_duoc']}/{t['so_cau']} câu đủ điều kiện nhớ khi là câu đầu cuộc trò chuyện.",
             f"- Phát hiện số không có nguồn: bắt đúng {t['so_lieu']['bat_dung_so_bia']}/{t['so_lieu']['so_cap_co_bia']} "
             f"cặp có số bịa, không báo nhầm {t['so_lieu']['khong_bao_nham']}/{t['so_lieu']['so_cap_khong_bia']} cặp đúng.",
             f"- Bộ câu hỏi hồi quy: đạt {t['hoi_quy']['dat']}/{t['hoi_quy']['so_cau']} (đủ công cụ, câu trả lời sai đã lưu "
             f"được soát tên tỉnh sửa hết).", "",
             "| # | Nhóm | Câu hỏi | Công cụ cần | Gửi | Đủ | Nhớ được |", "|---|---|---|---|---|---|---|"]
        for x in kq["cau"]:
            can = "; ".join(" hoặc ".join(n) for n in x["can"]) or "không"
            s.append(f"| {x['ma']} | {x['nhom']} | {x['cau']} | {can} | {x['so_gui']} | {'có' if x['du'] else 'KHÔNG'} | "
                     f"{'có' if x['nho_duoc'] else 'không'} |")
        s += ["", "| Câu trả lời | Số bịa kỳ vọng | Bắt được | Đúng |", "|---|---|---|---|"]
        for x in kq["so_lieu"]:
            s.append(f"| {x['tra_loi']} | {', '.join(map(str, x['ky_vong'])) or 'không'} | "
                     f"{', '.join(map(str, x['bat'])) or 'không'} | {'có' if x['dung'] else 'KHÔNG'} |")
        s += ["", "| Hồi quy | Câu hỏi | Công cụ bắt buộc | Đủ | Còn chuỗi sai sau soát | Đạt |", "|---|---|---|---|---|---|"]
        for x in kq.get("hoi_quy", []):
            can = "; ".join(" hoặc ".join(n) for n in x["can"]) or "không"
            con = "không kiểm" if x["cam_con_sau_soat"] is None else (", ".join(x["cam_con_sau_soat"]) or "không")
            s.append(f"| {x['ma']} | {x['cau']} | {can} | {'có' if x['du_cong_cu'] else 'KHÔNG'} | {con} | "
                     f"{'có' if x['dat'] else 'KHÔNG'} |")
        return "\n".join(s) + "\n"
    s = [f"# Đánh giá trợ lý AI với mô hình thật ({kq['ngay']}, {t['mo_hinh']}"
         f"{', gửi cả bộ công cụ' if t['gui_ca_15'] else ', chọn công cụ theo câu'})", "",
         f"- Gọi đúng công cụ: {t['dung_cong_cu']}/{t['so_cau']} ({t['ty_le_dung_cong_cu']:.0%}).",
         f"- Câu trả lời có số chưa đối chiếu được: {t['co_so_chua_doi_chieu']}; lỗi: {t['loi']}.",
         f"- Token: tổng {t['tong_token']}, trung bình {t['tb_token']} / câu; thời gian trung bình {t['tb_giay']} giây.", "",
         "| # | Câu hỏi | Công cụ cần | Đã gọi | Đúng | Token | Giây |", "|---|---|---|---|---|---|---|"]
    for x in kq["cau"]:
        can = "; ".join(" hoặc ".join(n) for n in x["can"]) or "không"
        s.append(f"| {x['ma']} | {x['cau']} | {can} | {', '.join(x['da_goi']) or 'không'} | "
                 f"{'có' if x['dung_cong_cu'] else 'KHÔNG'} | {x['token']} | {x['giay']} |")
    if kq.get("hoi_quy"):
        s += ["", f"Bộ câu hỏi hồi quy: đạt {t['hoi_quy']['dat']}/{t['hoi_quy']['so_cau']}.", "",
              "| Hồi quy | Câu hỏi | Đã gọi | Đủ công cụ | Chuỗi sai còn | Đạt | Token |", "|---|---|---|---|---|---|---|"]
        for x in kq["hoi_quy"]:
            s.append(f"| {x['ma']} | {x['cau']} | {', '.join(x['da_goi']) or 'không'} | {'có' if x['du_cong_cu'] else 'KHÔNG'} | "
                     f"{', '.join(x['cam_con']) or 'không'} | {'có' if x['dat'] else 'KHÔNG'} | {x['token']} |")
    return "\n".join(s) + "\n"


def ghi(kq):
    os.makedirs(THU_MUC_RA, exist_ok=True)
    goc = os.path.join(THU_MUC_RA, f"{kq['che_do']}_{kq['ngay']}")
    with open(goc + ".json", "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    with open(goc + ".md", "w", encoding="utf-8") as f:
        f.write(bang_md(kq))
    return goc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Bo cau hoi danh gia tro ly AI")
    ap.add_argument("--that", action="store_true", help="goi mo hinh that (TON TOKEN Groq)")
    ap.add_argument("--chi", type=int, default=None, help="chi chay N cau dau (che do that)")
    ap.add_argument("--day_du", action="store_true", help="gui ca bo cong cu (so sanh token)")
    ap.add_argument("--bo_hoi_quy", action="store_true", help="che do that: khong chay bo cau hoi hoi quy")
    ap.add_argument("--toi_da_token", type=int, default=120000)
    ap.add_argument("--ma", default="", help="chi chay cac cau co ma nay, vd 1,3,6 (che do that)")
    a = ap.parse_args()
    if a.ma:
        chon = {int(x) for x in a.ma.split(",") if x.strip()}
        BO_CAU[:] = [q for q in BO_CAU if q["ma"] in chon]
    kq = that(a.chi, a.day_du, a.toi_da_token, hoi_quy=not a.bo_hoi_quy) if a.that else ngoai_tuyen()
    goc = ghi(kq)
    print(bang_md(kq).split("\n\n|")[0])
    print(f"\nDa ghi {goc}.json / .md")
    if not a.that:
        sai = [x for x in kq["cau"] if not x["du"]]
        for x in sai:
            print(f"  THIEU cong cu: #{x['ma']} {x['cau']} -> gui {x['gui']}")
        truot = [x for x in kq["hoi_quy"] if not x["dat"]]
        for x in truot:
            print(f"  HOI QUY TRUOT: {x['ma']} {x['cau']} (du cong cu: {x['du_cong_cu']}, con: {x['cam_con_sau_soat']})")
        sys.exit(0 if not sai and not truot else 1)

# -*- coding: utf-8 -*-
"""
KIEM THU HOI QUY cho bo lap lich + hieu cau: moi loi da gap (23/10/2026) thanh 1 phep thu. Chay sau MOI thay doi:
  ..\\.venv\\Scripts\\python.exe kiem_thu_hoi_quy.py
In 'DAT' / 'TRUOT' tung phep thu; ma thoat 1 neu co phep thu truot.
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# BO GIAI TAT DINH (22/11/2026): mac dinh OR-Tools dung theo THOI GIAN (500 ms) -> may ban (app that dang chay, kiem thu
# khac) cho loi giai khac -> phep thu "ngan sach don vao ngay dau" luc dat luc truot (lap lai cung yeu cau: [4,6,1] /
# [5,4,1] / [5,4,2]). Dung sau 150 loi giai nhu script danh gia va kiem_thu_tai_khoan -> cung yeu cau -> cung lich.
os.environ.setdefault("SO_LOI_GIAI", "150")
import lap_lich_vn as L                                            # noqa: E402

B = L.BoLapLichVN()
VT = {d["ten"]: k for k, d in enumerate(B.dd)}
KET = []


def yc(vung="da_nang_hoi_an", ngay=3, **k):
    k.setdefault("so_nguoi", 2)
    k.setdefault("ngan_sach", 4e6 * ngay)
    k.setdefault("thang", 6)
    k.setdefault("toi_da_diem", 4)
    return L.YeuCauVN(vung=vung, so_ngay=ngay, so_dem=ngay - 1, so_thich={n: 1 for n in L.NHOM}, **k)


def diem(kq):
    return [x for n in kq["ngay"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"]


def phep_thu(ten):
    def boc(f):
        try:
            f()
            KET.append((ten, True, ""))
        except Exception as e:                                      # noqa: BLE001
            KET.append((ten, False, f"{type(e).__name__}: {e}"))
            traceback.print_exc()
        return f
    return boc


@phep_thu("Pho co Hoi An co trong lich Da Nang - Hoi An 3 ngay, bat dau >= 16:00")
def _():
    kq = L.lap_tuyen(B, yc(), ["da_nang_hoi_an"])
    pc = [x for x in diem(kq) if x["ten"] == "Phố cổ Hội An"]
    assert pc, "mat pho co (loi 23/10: pho co 16:30 trum khung an toi)"
    assert L._phut(pc[0]["gio"]) >= 16 * 60


@phep_thu("Khong vuot ngan sach, khong chong gio, khong trung diem (DN-HA 4 ngay, Hue 3 ngay, tuyen 5 ngay)")
def _():
    for v, ng, tuyen in (("da_nang_hoi_an", 4, ["da_nang_hoi_an"]), ("hue", 3, ["hue"]),
                         ("da_nang_hoi_an", 5, ["da_nang_hoi_an", "hue"])):
        y = yc(v, ng)
        kq = L.lap_tuyen(B, y, tuyen)
        assert kq["tong"] <= y.ngan_sach + 1
        ds = diem(kq)
        assert len({x["ma"] for x in ds}) == len(ds), "trung diem"
        for n in kq["ngay"]:
            g = sorted((L._phut(x["gio"]), L._phut(x["roi"])) for x in n["lich"] if x.get("loai_nut") == "dia_danh")
            assert all(a2 >= b1 - 1 for (a1, b1), (a2, b2) in zip(g, g[1:])), "chong gio"


@phep_thu("Bo Ba Na -> khong xep diem con (Cau Vang, chua Linh Ung Ba Na)")
def _():
    kq = L.lap_tuyen(B, yc(tranh=[VT["Sun World Bà Nà Hills"]]), ["da_nang_hoi_an"])
    ten = {x["ten"] for x in diem(kq)}
    assert not ten & {"Sun World Bà Nà Hills", "Cầu Vàng (Bà Nà)", "Chùa Linh Ứng Bà Nà"}, ten


@phep_thu("Co tre duoi 6 tuoi -> khong xep show Teh Dar (Bamboo Circus)")
def _():
    kq = L.lap_tuyen(B, yc(so_nguoi=4, so_tre_nho=1, bat_buoc=[VT["Bamboo Circus"]]), ["da_nang_hoi_an"])
    assert "Bamboo Circus" not in {x["ten"] for x in diem(kq)}


@phep_thu("Bai bien khong cham 10:00-15:00; Dai Noi / My Son khong cham 11:00-14:00 thang 6")
def _():
    for v, ng, the in (("da_nang_hoi_an", 5, {"bien": 2}), ("hue", 2, {})):
        kq = L.lap_tuyen(B, yc(v, ng, the=the), [v])
        for x in diem(kq):
            a, b = L._phut(x["gio"]), L._phut(x["roi"])
            if B.the_cua(x["ma"]) == "bien" and x["ten"].lower().startswith(("biển", "bãi")):
                assert not (a < 15 * 60 and b > 10 * 60), f"{x['ten']} {x['gio']}-{x['roi']}"
            if x["ten"] in L.TRANH_NANG_TRUA:
                assert not (a < 14 * 60 and b > 11 * 60), f"{x['ten']} {x['gio']}-{x['roi']}"


@phep_thu("Mua mua bao (thang 10): khong xep dao Cu Lao Cham")
def _():
    kq = L.lap_tuyen(B, yc(thang=10, ngay=4), ["da_nang_hoi_an"])
    assert "Cù Lao Chàm" not in {x["ten"] for x in diem(kq)}


@phep_thu("Cau Rong (bat buoc) roi vao T7 / CN khi chuyen co cuoi tuan")
def _():
    kq = L.lap_tuyen(B, yc(thu_bat_dau=4, bat_buoc=[VT["Cầu Rồng"]]), ["da_nang_hoi_an"])
    thu = [n["thu"] for n in kq["ngay"] for x in n["lich"] if x.get("ten") == "Cầu Rồng"]
    assert thu and thu[0] in (5, 6), thu


@phep_thu("Ngay den bang taxi: xuat phat tu san bay, ghe khach san gui hanh ly")
def _():
    kq = L.lap_tuyen(B, yc(noi_den="san_bay_da_nang", gio_den=630), ["da_nang_hoi_an"])
    n1 = kq["ngay"][0]["lich"]
    assert "Sân bay" in n1[0]["ten"] and any(x.get("loai_nut") == "gui_do" for x in n1)


@phep_thu("Hieu cau: ngan sach TONG / MOI NGUOI, so nguoi")
def _():
    from hieu_cau_ml import nap
    bo = nap()
    for c, tong in (("Đi Huế 2 ngày với bố mẹ già, tổng 6 triệu cho 4 người", 6e6),
                    ("4 ngày Đà Nẵng, 2 người, 8 triệu", 8e6), ("Nhóm 5 người đi Đà Nẵng 3 ngày, 15 triệu cho 5 người", 15e6),
                    ("Đà Nẵng 3 ngày, 2 người, mỗi người 5 triệu", 10e6), ("Huế 2 ngày 3 người, 4 triệu/người", 12e6),
                    ("Đi Đà Nẵng 3 ngày 5 triệu một mình", 5e6)):
        y = bo.hieu(c)
        assert y.ngan_sach_tong == tong, (c, y.ngan_sach_tong)


@phep_thu("Hieu cau: thich bien + khong thich leo nui -> the bien THICH, nui KTHICH")
def _():
    from hieu_cau_ml import nap
    y = nap().hieu("Đà Nẵng 3 ngày, thích biển và ăn hải sản, không thích leo núi")
    assert "THICH" in y.the.get("bien", set()) and "KTHICH" in y.the.get("nui", set()), y.the


@phep_thu("Doc them: ten diem (bat buoc / tranh), phuong tien, thu tu vung")
def _():
    from doc_cau_them import DocCauThem
    d = DocCauThem(B)
    bb, tr = d.dia_diem("muốn xem cầu Rồng, không muốn đi Bà Nà")
    assert VT["Cầu Rồng"] in bb and VT["Sun World Bà Nà Hills"] in tr
    assert d.phuong_tien("đi phượt xe máy") == "xe_may"
    assert d.thu_tu_vung("4 ngày từ Đà Nẵng ra Huế") == ["da_nang_hoi_an", "hue"]


@phep_thu("Ca nhan hoa: thich 2 chua -> lich lap lai co nhieu chua hon; he so ca nhan giu trong [1/TRAN; TRAN]")
def _():
    from ca_nhan_hoa import HoSo, TRAN
    hs = HoSo(B)
    hs.cap_nhat("giu", VT["Chùa Thiên Mụ"])
    hs.cap_nhat("giu", VT["Chùa Từ Hiếu"])
    he = hs.he_so()
    assert all(1 / TRAN - 1e-9 <= v <= TRAN + 1e-9 for v in he.values())
    top = sorted(he, key=lambda k: -he[k])[:8]                 # hoc LOAI diem (chua), khong hoc VUNG (Hue)
    assert sum(B.dd[k]["nhom"] == "Đền, chùa & nhà thờ" for k in top) >= 6, [B.dd[k]["ten"] for k in top]
    dem = lambda kq: sum(1 for x in diem(kq) if x["nhom"] == "Đền, chùa & nhà thờ")
    y0 = yc("hue", 2, tranh=[VT["Chùa Thiên Mụ"], VT["Chùa Từ Hiếu"]])
    a0 = dem(L.lap_tuyen(B, y0, ["hue"]))
    a1 = dem(L.lap_tuyen(B, yc("hue", 2, tranh=list(y0.tranh), ca_nhan=he), ["hue"]))
    assert a1 > a0, (a0, a1)


@phep_thu("Am lich: Tet 2024/2025/2026, Trung thu 2025 dung; chuyen 21-23/10/2026 -> pho co vao dem 14 am lich (ngay 3)")
def _():
    from am_lich import am_lich
    assert am_lich(10, 2, 2024)[:3] == (1, 1, 2024) and am_lich(29, 1, 2025)[:3] == (1, 1, 2025)
    assert am_lich(17, 2, 2026)[:3] == (1, 1, 2026) and am_lich(6, 10, 2025)[:3] == (15, 8, 2025)
    kq = L.lap_tuyen(B, yc(ngay=3, thang=10, thu_bat_dau=2, ngay_bat_dau="2026-10-21", ngan_sach=12e6),
                     ["da_nang_hoi_an"])
    ngay_pc = [i for i, n in enumerate(kq["ngay"]) for x in n["lich"] if x.get("ten") == "Phố cổ Hội An"]
    assert ngay_pc == [2], ngay_pc


@phep_thu("Du bao mua to (gia lap) -> khong tam bien / di thuyen; bien dong -> khong ra Cu Lao Cham; khong co ngay -> khi hau")
def _():
    import thoi_tiet
    goc = thoi_tiet.ngay_du_bao
    gia = dict(mua_mm=30.0, p_mua=0.95, tmax=27.0, tmin=23.0, cam_giac=30.0, gio=45.0, ma=65, song=2.5,
               muc_mua=0.95, nang_nong=False, bien_dong=True, mo_ta="mưa to")
    thoi_tiet.ngay_du_bao = lambda v, d: dict(gia)
    try:
        kq = L.lap_tuyen(B, yc(ngay=4, thang=10, thu_bat_dau=0, ngay_bat_dau="2026-11-02", ngan_sach=16e6),
                         ["da_nang_hoi_an"])
    finally:
        thoi_tiet.ngay_du_bao = goc
    ten = [x["ten"] for x in diem(kq)]
    assert all(n.get("thoi_tiet") for n in kq["ngay"])
    assert not [t for t in ten if t.lower().startswith(("biển", "bãi", "sông", "cù lao", "rừng dừa"))], ten


@phep_thu("Hieu cau: '1 be 4 tuoi ... tong 12 trieu' -> 12 trieu (khong lay so '1'); doc tre em tu cau; xuat .ics / Maps")
def _():
    from hieu_cau_ml import nap
    from doc_cau_them import tre_em
    y = nap().hieu("Gia đình 4 người có 1 bé 4 tuổi đi Đà Nẵng Hội An 3 ngày 2 đêm, tổng 12 triệu, thích biển")
    assert y.ngan_sach_tong == 12e6, y.ngan_sach_tong
    assert tre_em("Gia đình 4 người có 1 bé 4 tuổi") == (0, 1) and tre_em("2 con 3 và 8 tuổi") == (1, 1)
    assert tre_em("gia đình có trẻ em") == (0, 0)
    from xuat_lich import tao_ics, link_ban_do
    kq = L.lap_tuyen(B, yc("hue", 2, ngay_bat_dau="2026-11-20"), ["hue"])
    ics = tao_ics(kq, yc("hue", 2, ngay_bat_dau="2026-11-20"), set(B.gia_thuyen))
    assert ics.startswith("BEGIN:VCALENDAR") and ics.count("BEGIN:VEVENT") >= 6 and "DTSTART;TZID=Asia/Ho_Chi_Minh:20261120" in ics
    assert link_ban_do(kq["ngay"][0]).startswith("https://www.google.com/maps/dir/?api=1")


@phep_thu("Khi hau thang (11/2026): T11 Quy Nhon bien dong, Phu Quoc hop tam, Ha Long nuoc lanh, Phan Thiet khong "
          "phai mua bao, Ha Noi khong phai vung bien")
def _():
    d = {v: B.danh_gia_thang(v, 11) for v in ("quy_nhon", "phu_quoc", "ha_long", "phan_thiet", "ha_noi")}
    assert d["quy_nhon"]["bien"] == "dong" and d["quy_nhon"]["mua"], d["quy_nhon"]
    assert d["phu_quoc"]["bien"] == "tot" and d["ha_long"]["bien"] == "lanh", (d["phu_quoc"], d["ha_long"])
    assert not d["phan_thiet"]["mua"] and d["ha_noi"]["bien"] is None, (d["phan_thiet"], d["ha_noi"])


@phep_thu("Ngan sach don vao ngay dau -> phuong an chia deu duoc thu ca o vung KHONG chia khu (truoc bi bo qua -> ngay "
          "trong); moi bai bien tinh vao gioi han 1 bai / ngay")
def _():
    goc = L.HE_SO_TRAN_NGAY
    L.HE_SO_TRAN_NGAY = 10.0                          # ep ngay dau tieu gan het -> ngay sau thieu tien
    try:
        kq = B.lap(yc("ha_long", 3, ngan_sach=12e6, thang=11, ngay_bat_dau="2027-11-15"))
    finally:
        L.HE_SO_TRAN_NGAY = goc
    assert kq.get("phuong_an_ngan_sach") == "chia_deu_ngan_sach", kq.get("phuong_an_ngan_sach")
    assert all(n.get("so_diem", 0) > 0 for n in kq["ngay"]), [n.get("so_diem") for n in kq["ngay"]]
    kq = L.lap_tuyen(B, yc("phu_quoc", 3, ngan_sach=12e6, thang=1, ngay_bat_dau="2027-01-11"), ["phu_quoc"])
    for n in kq["ngay"]:
        bb = [x["ten"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"
              and __import__("re").search(L.BAI_BIEN_AN_TOAN, x["ten"].lower())]
        assert len(bb) <= 1, bb


@phep_thu("Cau hinh mac dinh: Ha Long 3 ngay 12 trieu khong de ngay nao bi BO DOI (<= 1 diem va con < 30 % muc tien "
          "trung binh / ngay) (01/12/2026: truoc phuong an don tien [5, 4, 1] diem, ngay 3 con ~100 nghin, thang chia deu "
          "[5, 4, 2] vi hon 0,04 diem thuong)")
def _():
    kq = B.lap(yc("ha_long", 3, ngan_sach=12e6, thang=11, ngay_bat_dau="2027-11-15"))
    tb = (kq["ngan_sach"] - kq["co_dinh"]["luu_tru"] - kq["co_dinh"]["an_uong"] - kq["du_phong"]) / 3
    doi = [(i + 1, n.get("so_diem", 0), round(n.get("tran", 0))) for i, n in enumerate(kq["ngay"])
           if n.get("so_diem", 0) <= 1 and n.get("tran", 0) < 0.3 * tb]
    assert not doi, (doi, round(tb), [n.get("so_diem", 0) for n in kq["ngay"]])
    assert kq.get("tong", 0) <= 12e6 and all(n.get("so_diem", 0) > 0 for n in kq["ngay"]), kq.get("tong")


@phep_thu("Mua bao mien Trung (T11, khi hau TB): khong xep dao nho 'Hon ...' (Hon Kho) va bai bien o Quy Nhon; ngan "
          "sach eo hep (Ha Long 7 trieu / 2 nguoi / 3 ngay) khong con ngay trong")
def _():
    import re
    assert re.search(L.HON_DI_THUYEN, "hòn khô") and not re.search(L.HON_DI_THUYEN, "hòn chén temple")
    kq = L.lap_tuyen(B, yc("quy_nhon", 3, ngan_sach=12e6, thang=11, ngay_bat_dau="2027-11-15"), ["quy_nhon"])
    ten = [x["ten"].lower() for x in diem(kq)]
    assert not [t for t in ten if re.search(L.HON_DI_THUYEN, t) or re.search(L.BAI_BIEN_AN_TOAN, t)], ten
    kq = B.lap(yc("ha_long", 3, ngan_sach=7e6, thang=11, ngay_bat_dau="2027-11-15"))
    assert all(n.get("so_diem", 0) > 0 for n in kq["ngay"]), [n.get("so_diem") for n in kq["ngay"]]


@phep_thu("Hieu cau: thang trong cau ('thang 11', 'thang muoi hai', '20/11'); 'gia dinh' / 'vo chong' khong so nguoi "
          "-> 4 / 2 nguoi, ngan sach TONG; 'mot minh' van 1 nguoi")
def _():
    from hieu_cau_ml import nap
    h = nap().hieu
    y = h("gia đình đi Quy Nhơn 3 ngày 2 đêm, thích tắm biển, 12 triệu")
    assert (y.so_nguoi, y.ngan_sach_tong) == (4, 12e6) and y.ghi_chu, (y.so_nguoi, y.ngan_sach_tong)
    y = h("vợ chồng đi Huế 2 ngày 5 triệu")
    assert (y.so_nguoi, y.ngan_sach_tong) == (2, 5e6), (y.so_nguoi, y.ngan_sach_tong)
    y = h("tôi đi một mình Hà Nội 2 ngày 3 triệu tháng mười hai")
    assert (y.so_nguoi, y.thang) == (1, 12), (y.so_nguoi, y.thang)
    assert h("đi biển tháng 11 3 ngày 2 người 10 triệu").thang == 11
    assert h("đi Phú Quốc từ 20/11, 2 người 20 triệu").thang == 11
    y = h("Gia đình 4 người có 1 bé 8 tháng tuổi đi Đà Nẵng 3 ngày 15 triệu")
    assert y.thang is None and y.so_nguoi == 4, (y.thang, y.so_nguoi)
    assert h("đoạn đường Hà Giang 3 ngày 4 triệu").so_nguoi == 1



@phep_thu("Tuy chon 'it di chuyen': khong bao gio xa hon lich thuong, giam that o >= 2/4 vung, khong them ngay trong, "
          "giu >= 75 % diem (Phu Quoc, Sa Pa, Da Nang - Hoi An chia khu, Hue); hieu cau nhan 'it di chuyen' / 'khong ngai di xa'")
def _():
    km = lambda kq: sum(float(x.get("km") or 0) for n in kq["ngay"] for x in n["lich"])  # noqa: E731
    giam = 0
    for v in ("phu_quoc", "sa_pa", "da_nang_hoi_an", "hue"):
        a, b = B.lap(yc(v, 3)), B.lap(yc(v, 3, it_di_chuyen=True))
        assert km(b) <= km(a) + 1e-6, (v, km(a), km(b))                  # khong bao gio di XA hon lich thuong
        assert bool(b.get("it_di_chuyen")) == (km(b) < km(a) - 1e-6) and (b.get("it_di_chuyen") or
                                                                          b.get("chien_luoc_ngay_bo_qua"))
        giam += km(b) < km(a) - 1e-6
        assert sum(n["so_diem"] == 0 for n in b["ngay"]) <= sum(n["so_diem"] == 0 for n in a["ngay"])
        assert len(diem(b)) >= 0.75 * len(diem(a)), (v, len(diem(a)), len(diem(b)))
    assert giam >= 2, giam                     # lich thuong (da chia lai) co the da gon nhat - vd Phu Quoc 3 ngay
    from hieu_cau_ml import it_di_chuyen_trong_cau as f
    assert f("đi Đà Lạt 3 ngày, ít di chuyển thôi") and f("không muốn ngồi xe nhiều")
    assert not f("không ngại đi xa") and not f("đi Phú Quốc, đi xa cũng được")


if __name__ == "__main__":
    print("\n".join(f"{'DAT  ' if ok else 'TRUOT'} {t}" + (f"  -> {e}" if e else "") for t, ok, e in KET))
    print(f"{sum(ok for _, ok, _ in KET)}/{len(KET)} phep thu dat")
    sys.exit(0 if all(ok for _, ok, _ in KET) else 1)

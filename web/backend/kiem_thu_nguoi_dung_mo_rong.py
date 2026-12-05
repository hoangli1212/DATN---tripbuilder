"""KIEM THU CHUC NANG NGUOI DUNG MO RONG (11/2026) tren CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that:
chinh lich bang cau, binh chon nhom qua link chia se, nhac du bao doi + lap lai, chip am thuc, nhan cau tim kiem,
PWA (tep tinh). Nap bo lap lich that (~1 phut). Du bao thoi tiet: thay ham ngay_du_bao bang du bao GIA (khong goi mang).
CHAY (tu web/backend):  python kiem_thu_nguoi_dung_mo_rong.py   (moi truong co lightgbm, fastapi)"""
import datetime as dt
import os
import sys
import tempfile

tmp = tempfile.mkdtemp()
os.environ.setdefault("ANH_THEM", "0")          # khong goi Commons that khi kiem thu
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["SO_BO_LAP"] = "1"
os.environ["TU_BAT_NHUNG"] = "0"                 # khong tu bat may chu nhung cau e5 khi kiem thu
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
from fastapi.testclient import TestClient  # noqa: E402

os.environ.setdefault("TRO_LY_THONG_KE", "")             # so lieu tro ly CHI trong bo nho (khong ghi tep that)
os.environ.setdefault("TRO_LY_BO_NHO", "0")              # khong tra loi tu bo nho giua cac phep thu
import main  # noqa: E402
import tai_khoan as tk  # noqa: E402

assert tk.DB == os.environ["TAI_KHOAN_DB"]
dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""))


PH = {"X-Phien": "phien-kiem-thu-nd"}
with TestClient(main.app) as c:
    main.dv.cho()
    tk.dang_ky("nd@vidu.test", "Người Dùng", "MatKhau#2026x")
    kt("dang nhap", c.post("/api/tk/dang_nhap", json=dict(email="nd@vidu.test", mat_khau="MatKhau#2026x")).status_code == 200)
    c.post("/api/dong_y", json=dict(dong_y=True), headers=PH)
    mai = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    # (20/11/2026) lap lich voi du bao GIA "nang" co dinh: truoc day lich dung du bao THAT luc chay -> phep "du bao tot ->
    # khong lam phien" (muc 7) dat / sai tuy thoi tiet hom chay (lich lap luc mua to, du bao gia nang = doi that -> co nhac)
    # Giu du bao gia SUOT bo kiem thu (cac buoc chinh lich sau lap lai lich roi moi luu) - khong goi mang thoi tiet.
    import thoi_tiet as _tt
    _tt.ngay_du_bao = lambda vung, ngay: dict(muc_mua=0.05, mo_ta="Nắng", tmax=29.0, tmin=24.0, bien_dong=False,
                                              nang_nong=False, gio_mua=[], p_mua=0.1, mua_mm=0.5, truoc=1)
    r = c.post("/api/lap_lich", headers=PH, json=dict(tuyen=["da_nang_hoi_an"], so_ngay=3, so_nguoi=2, ngan_sach=12e6,
                                                       ngay_bd=mai))
    kt("lap lich", r.status_code == 200 and r.json().get("ngay"), r.text[:200])
    lich = r.json()
    diem = [x for n in lich["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"]

    # ------------------------------------------------ (4) chinh lich bang cau
    t0 = diem[0]["ten"]
    r = c.post("/api/sua_bang_cau", headers=PH, json=dict(cau=f"bỏ {t0}, thêm Bà Nà Hills, đổi ngày 3 sang buổi chiều"))
    d = r.json()
    kt("sua bang cau: hieu", r.status_code == 200 and [x["loai"] for x in d["thao_tac"]] == ["bo", "them"]
       and d["khong_hieu"] == ["đổi ngày 3 sang buổi chiều"], str(d)[:300])
    r = c.post("/api/sua_bang_cau", headers=PH, json=dict(cau=f"bỏ {t0}", ap_dung=True))
    d = r.json()
    moi = [x["ten"] for n in d["lich"]["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"]
    kt("sua bang cau: ap dung bo", r.status_code == 200 and t0 not in moi, str(d.get("ket_qua")))
    sai_ly_do = [x["ten"] for n in d["lich"]["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"
                 and "Bạn chọn bắt buộc ghé" in (x.get("ly_do") or [])]
    kt("sau Bo: diem app ghim lai KHONG hien 'Ban chon bat buoc ghe' (nguoi dung chua chon diem nao)", not sai_ly_do, sai_ly_do)
    r = c.post("/api/sua_bang_cau", headers=PH, json=dict(cau="không đi chùa nữa", ap_dung=True))
    moi = [x for n in r.json()["lich"]["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh"]
    kt("sua bang cau: bo loai chua", r.status_code == 200 and not any(x.get("nhom") == "Đền, chùa & nhà thờ" for x in moi),
       str([(x["ten"], x.get("nhom")) for x in moi]))
    kt("sua bang cau: cau trong -> 400", c.post("/api/sua_bang_cau", headers=PH, json=dict(cau="  ")).status_code == 400)
    kt("sua bang cau: phien chua co lich -> 400",
       c.post("/api/sua_bang_cau", headers={"X-Phien": "phien-trong"}, json=dict(cau="bỏ chùa")).status_code == 400)

    # ------------------------------------------------ luu lich + (5) binh chon qua link chia se
    r = c.post("/api/tk/lich", headers=PH, json=dict(ten="Chuyến thử"))
    id_l = r.json()["id"]
    ma = c.post(f"/api/tk/lich/{id_l}/chia_se", json=dict(bat=True)).json()["ma_chia_se"]
    xem = c.get(f"/api/chia_se/{ma}").json()
    ten_dd = next(x["ten"] for n in xem["lich"]["ngay"] for x in n["muc"] if x.get("loai_nut") == "dia_danh")
    k1, k2 = "a" * 20, "b" * 20
    c2 = TestClient(main.app)                                   # ban dong hanh: KHONG dang nhap
    r = c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(ma_khach=k1, ten="Lan", ten_dd=ten_dd, phieu=-1))
    kt("binh chon khong can dang nhap", r.status_code == 200 and r.json()["diem"][ten_dd]["xuong"] == 1, r.text[:200])
    c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(ma_khach=k2, ten="Minh", ten_dd=ten_dd, phieu=-1))
    r = c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(ma_khach=k1, ten="Lan", ten_dd=ten_dd, phieu=1))
    x = r.json()["diem"][ten_dd]
    kt("doi phieu (1 phieu / nguoi / diem)", x["len"] == 1 and x["xuong"] == 1 and x["cua_toi"] == 1, str(x))
    kt("diem khong co trong lich -> 400", c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(
        ma_khach=k1, ten="Lan", ten_dd="Tháp Eiffel", phieu=1)).status_code == 400)
    kt("thieu ten -> 400", c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(
        ma_khach=k1, ten=" ", ten_dd=ten_dd, phieu=1)).status_code == 400)
    kt("ma khach sai -> 400", c2.post(f"/api/chia_se/{ma}/binh_chon", json=dict(
        ma_khach="ngan", ten="Lan", ten_dd=ten_dd, phieu=1)).status_code == 400)
    r = c.get(f"/api/tk/lich/{id_l}/binh_chon")
    kt("chu lich xem tong hop", r.status_code == 200 and r.json()["so_nguoi"] == 2 and "Minh" in r.json()["diem"][ten_dd]["khong"])
    kt("xem chia se kem phieu cua toi", c2.get(f"/api/chia_se/{ma}", params=dict(k=k2)).json()["binh_chon"]["diem"][ten_dd]["cua_toi"] == -1)
    kt("nguoi khac khong xem duoc binh chon cua lich", c2.get(f"/api/tk/lich/{id_l}/binh_chon").status_code in (401, 403))

    # ------------------------------------------------ (7) du bao doi -> nhac + lap lai (du bao GIA, khong goi mang)
    import thoi_tiet
    goc = thoi_tiet.ngay_du_bao

    def gia(vung, ngay):
        return dict(muc_mua=0.85, mo_ta="Mưa to", tmax=27.0, bien_dong=False, nang_nong=False, gio_mua=[], p_mua=0.9,
                    mua_mm=40.0, truoc=1)
    thoi_tiet.ngay_du_bao = gia
    try:
        r = c.get(f"/api/tk/lich/{id_l}/du_bao")
        d = r.json()
        kt("du bao doi -> co nhac", r.status_code == 200 and len(d["doi"]) >= 1 and d["co_the_lap_lai"], str(d)[:300])
        r = c.get("/api/tk/canh_bao_du_bao")
        kt("canh bao chuyen sap toi", r.status_code == 200 and any(x["id"] == id_l for x in r.json()["ds"]))
        r = c.post(f"/api/tk/lich/{id_l}/lap_lai_du_bao", headers=PH)
        kt("lap lai theo du bao", r.status_code == 200 and r.json()["lich"]["ngay"] and isinstance(r.json()["ngay_doi"], list),
           r.text[:200])
    finally:
        thoi_tiet.ngay_du_bao = goc

    def tot(vung, ngay):
        return dict(muc_mua=0.05, mo_ta="Nắng", tmax=29.0, bien_dong=False, nang_nong=False, gio_mua=[], truoc=1)
    thoi_tiet.ngay_du_bao = tot
    try:
        _r = c.get(f"/api/tk/lich/{id_l}/du_bao").json(); kt("du bao tot -> khong lam phien", _r["doi"] == [], str(_r.get("doi"))[:400])
    finally:
        thoi_tiet.ngay_du_bao = goc

    # ------------------------------------------------ (2) am thuc + (1) nhan cau tim kiem
    r = c.post("/api/tim", headers=PH, json=dict(cau="khám phá ẩm thực và văn hóa di tích", thang=11))
    d = r.json()
    chip = [ch["chu"] for v in d["vung"] for ch in v.get("chips", []) if ch["chu"].startswith("🍜")]
    kt("am thuc -> chip so lieu", r.status_code == 200 and d.get("am_thuc") and len(chip) >= 1, str(chip[:2]))
    kt("co vung mua bao hien rieng", isinstance(d.get("mua_bao"), list))
    r = c.post("/api/tim", headers=PH, json=dict(cau="tôi muốn đi biển"))
    kt("khong nhac an uong -> khong chip am thuc",
       not any(ch["chu"].startswith("🍜") for v in r.json()["vung"] for ch in v.get("chips", [])))
    v0 = r.json()["vung"][0]["ma"]
    kt("ghi chon vung tu ket qua tim", c.post("/api/ghi/chon_vung_tim", headers=PH, json=dict(
        cau="tôi muốn đi biển", vung=v0, hang=1)).json()["ok"])
    kt("cau khong khop lan tim gan nhat -> khong ghi", not c.post("/api/ghi/chon_vung_tim", headers=PH, json=dict(
        cau="cau tu bia", vung=v0, hang=1)).json()["ok"])
    c.post("/api/lap_lich", headers=PH, json=dict(tuyen=[v0], so_ngay=2, so_nguoi=2, ngan_sach=8e6, ngay_bd=mai))
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "train", "huong2_cosine"))
    import nhan_cau_nguoi_dung as ncnd
    N = ncnd.trich_nhan(os.environ["HANH_VI_DB"])
    kt("trich duoc nhan manh", len(N[N.manh.astype(bool)]) == 1 and N.iloc[0].vung == v0, N.to_string())

    # ------------------------------------------------ PWA (tep tinh)
    for p_, kieu in (("/sw.js", "javascript"), ("/manifest.webmanifest", "manifest"), ("/icon-192.png", "image/png")):
        r = c.get(p_)
        kt(f"PWA {p_}", r.status_code == 200 and kieu in r.headers.get("content-type", ""), r.headers.get("content-type"))
print(f"\n{dem[1]}/{dem[0]} phep thu dat")

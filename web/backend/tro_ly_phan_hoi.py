# -*- coding: utf-8 -*-
"""
HOC TU PHAN HOI "CHUA DUNG" CUA TRO LY (04/12/2026).

Truoc day nut 👎 chi cong DEM (tro_ly_so_lieu.ghi_danh_gia). Nay nguoi dung co the TU CHON gui kem cau hoi + cau tra loi
(hop "Gửi câu hỏi và câu trả lời này cho quản trị") de quan tri xem va bien thanh cau KIEM THU HOI QUY:
  1) ghi_mau(): chi khi nguoi dung dong y; cau hoi co thong tin ca nhan (ten, so dien thoai, email, CCCD...) -> KHONG luu;
     cau tra loi bi xoa email / so dien thoai / duong dan; khong luu ma phien, tai khoan, dia chi IP. Giu toi da 500 mau.
     Tep: TRO_LY_PHAN_HOI (mac dinh ung_dung/du_lieu_app/tro_ly_phan_hoi.json).
  2) Quan tri: ds_mau() / xu_ly(id, "quy" | "bo_qua") - "quy" them vao BO CAU HOI QUY (TRO_LY_BO_QUY, mac dinh
     web/backend/bo_cau_hoi_quy.json) voi cong cu bat buoc + chuoi khong duoc xuat hien.
  3) danh_gia_tro_ly.py nap bo hoi quy: ngoai tuyen kiem chon cong cu + soat ten tinh tren cau tra loi sai da luu;
     --that kiem mo hinh that co goi dung cong cu va khong lap lai chuoi sai.
"""
import datetime as dt
import json
import os
import re
import threading

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOI_DA = 500
_khoa = threading.Lock()

# cau mau ban dau (loi da gap that 04/12/2026)
BO_MAU = [
    dict(ma="q1", cau="Gợi ý chỗ leo núi săn mây tháng 10", cong_cu_can=[["tim_diem_den"]],
         khong_duoc_chua=["Mộc Châu (Thanh Hóa)", "Mộc Châu, Thanh Hóa"],
         tra_loi_sai="| **Mộc Châu** (Thanh Hóa) | Đồi chè, săn mây sáng sớm |",
         nguon="mau", ghi_chu="mô hình tự điền sai tỉnh của Mộc Châu (đúng: Sơn La)"),
    dict(ma="q2", cau="Chùa Cầu Hội An gần đây có quán ăn nào ngon?", cong_cu_can=[["quanh_dia_diem", "thong_tin_dia_diem"]],
         khong_duoc_chua=["Chùa Dâu"], nguon="mau", ghi_chu="tìm tên điểm nhầm Chùa Cầu thành Chùa Dâu"),
    dict(ma="q3", cau="Phú Quốc thuộc tỉnh nào, tháng 3 đi được không?", cong_cu_can=[["tim_diem_den", "thang_nen_di"]],
         khong_duoc_chua=["Phú Quốc thuộc Khánh Hòa", "thuộc tỉnh Kiên Giang."],
         tra_loi_sai="Phú Quốc là đảo thuộc tỉnh **Kiên Giang**. Tháng 3 là mùa khô.",
         nguon="mau", ghi_chu="mô hình thật (04/12/2026) trả tên tỉnh cũ; từ 7/2025 Phú Quốc thuộc An Giang"),
    dict(ma="q4", cau="Tháng 12 nên đi biển ở đâu?", cong_cu_can=[["tim_diem_den"]], khong_duoc_chua=[],
         nguon="mau", ghi_chu="mô hình thật gọi thang_nen_di từng vùng (3 lần, ~8.600 token, quá tải theo phút)"),
    dict(ma="q5", cau="Khách sạn 3 sao ở Đà Lạt khoảng bao nhiêu tiền?", cong_cu_can=[["chi_phi_vung"]],
         khong_duoc_chua=["1.000 – 1.999 đồng", "1.999 đồng/đêm"],
         nguon="mau", ghi_chu="chỉ tra web, lấy con số vô nghĩa từ bài ghi '1.xxx' thay vì giá theo hạng của ứng dụng"),
]


def _tep(bien, mac_dinh):
    v = os.environ.get(bien)
    return v if v is not None else mac_dinh


def tep_mau():
    return _tep("TRO_LY_PHAN_HOI", os.path.join(GOC, "ung_dung", "du_lieu_app", "tro_ly_phan_hoi.json"))


def tep_quy():
    return _tep("TRO_LY_BO_QUY", os.path.join(os.path.dirname(os.path.abspath(__file__)), "bo_cau_hoi_quy.json"))


def _doc(p, mac_dinh):
    if not p or not os.path.exists(p):
        return mac_dinh
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return mac_dinh


def _ghi(p, x):
    if not p:
        return
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tam = p + ".tam"
    with open(tam, "w", encoding="utf-8") as f:
        json.dump(x, f, ensure_ascii=False, indent=1)
    os.replace(tam, p)


_XOA = [re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), re.compile(r"https?://\S+|www\.\S+"),
        re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){8,10}(?!\d)")]


def lam_sach(s, toi_da):
    s = str(s or "")
    for m in _XOA:
        s = m.sub("[đã ẩn]", s)
    return s.strip()[:toi_da]


def ghi_mau(cau, tra_loi, ly_do=None, cong_cu=()):
    """-> id mau | None (khong luu vi co thong tin ca nhan / rong)."""
    from tro_ly_ai import co_thong_tin_ca_nhan
    cau = " ".join(str(cau or "").split())[:500]
    if len(cau) < 3 or co_thong_tin_ca_nhan(cau):
        return None
    with _khoa:
        ds = _doc(tep_mau(), [])
        moi = max([x["id"] for x in ds] or [0]) + 1
        ds.append(dict(id=moi, ngay=dt.datetime.now().isoformat(timespec="seconds"), cau=cau,
                       tra_loi=lam_sach(tra_loi, 3000), ly_do=ly_do, cong_cu=sorted(set(cong_cu or ()))[:20],
                       trang_thai="cho"))
        if len(ds) > TOI_DA:                               # bo mau CU nhat (uu tien bo mau da xu ly)
            xu_ly_roi = [x for x in ds if x["trang_thai"] != "cho"]
            bo = (xu_ly_roi or ds)[0]
            ds.remove(bo)
        _ghi(tep_mau(), ds)
    return moi


def ds_mau(trang_thai="cho"):
    ds = _doc(tep_mau(), [])
    if trang_thai:
        ds = [x for x in ds if x["trang_thai"] == trang_thai]
    return sorted(ds, key=lambda x: -x["id"])


def doc_bo_quy():
    """bo cau hoi quy; tep chua co -> cau mau ban dau."""
    x = _doc(tep_quy(), None)
    return list(BO_MAU) if x is None else x


def xu_ly(id_mau, hanh_dong, cong_cu_can=(), khong_duoc_chua=(), ghi_chu=""):
    """hanh_dong "quy": them vao bo hoi quy (tra ve cau moi); "bo_qua": danh dau bo qua. -> dict | None (khong co mau)."""
    with _khoa:
        ds = _doc(tep_mau(), [])
        m = next((x for x in ds if x["id"] == id_mau), None)
        if m is None:
            return None
        m["trang_thai"] = "quy" if hanh_dong == "quy" else "bo_qua"
        cau_moi = None
        if hanh_dong == "quy":
            bq = doc_bo_quy()
            so = max([int(re.sub(r"\D", "", str(x.get("ma"))) or 0) for x in bq] or [0]) + 1
            cau_moi = dict(ma=f"q{so}", cau=m["cau"],
                           cong_cu_can=[[c] if isinstance(c, str) else list(c) for c in cong_cu_can if c],
                           khong_duoc_chua=[s.strip() for s in khong_duoc_chua if s and s.strip()],
                           tra_loi_sai=m.get("tra_loi", "")[:1500], nguon="phan_hoi", id_mau=id_mau,
                           ngay=dt.date.today().isoformat(), ghi_chu=str(ghi_chu or "")[:300])
            bq.append(cau_moi)
            _ghi(tep_quy(), bq)
            m["ma_quy"] = cau_moi["ma"]
        _ghi(tep_mau(), ds)
    return dict(mau=m, cau_quy=cau_moi)


def bo_cau_quy(ma):
    with _khoa:
        bq = doc_bo_quy()
        con = [x for x in bq if x.get("ma") != ma]
        if len(con) == len(bq):
            return False
        _ghi(tep_quy(), con)
    return True


def thong_ke():
    ds = _doc(tep_mau(), [])
    return dict(cho=sum(x["trang_thai"] == "cho" for x in ds), quy=sum(x["trang_thai"] == "quy" for x in ds),
                bo_qua=sum(x["trang_thai"] == "bo_qua" for x in ds), bo_quy=len(doc_bo_quy()))


# ---------------------------------------------------------------- kiem tra 1 cau hoi quy (dung chung danh_gia_tro_ly.py)
def co_du_cong_cu(da, can):
    """da: tap cong cu (None = ca bo); can: [[a, b], [c]] - moi nhom can it nhat 1."""
    return all(da is None or any(c in da for c in nhom) for nhom in can)


def chuoi_cam_con(tra_loi, khong_duoc_chua):
    """chuoi cam con trong cau tra loi (bo dau ** in dam cua markdown, gon khoang trang)."""
    t = " ".join(str(tra_loi or "").replace("*", "").lower().split())
    return [s for s in khong_duoc_chua if " ".join(s.lower().split()) in t]

# -*- coding: utf-8 -*-
"""KIEM TRA SAU KHI GHI (CHI DOC): nap bo lap lich + ap cac chinh sua dang hieu luc bang DUNG ham app dung khi khoi
dong (DichVu._va_tu_sua / _ap_va) -> gia, nguon, trang thai gia hien cho nguoi dung; dem lai trang thai nguon gia."""
import collections
import os
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
sys.path.insert(0, os.path.join(GOC, "web", "backend"))
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
os.chdir(os.path.join(GOC, "ung_dung"))
os.environ.setdefault("MO_RONG", "1")
import gia_ve_mua as G  # noqa: E402
import lap_lich_vn as L  # noqa: E402
import tai_khoan as tk  # noqa: E402
from dich_vu import DichVu  # noqa: E402
from kiem_tra_gia_cu import doc_quan_tri  # noqa: E402

b = L.BoLapLichVN()
truoc = collections.Counter(x["trang_thai"] for x in G.ds_can_kiem_tra(b))
for s in tk.ds_sua_hieu_luc():
    DichVu._ap_va(b, s["vung"], s["ten"], DichVu._va_tu_sua(s["truong"], s["gia_tri"], s["ly_do"]))
sua, gm = doc_quan_tri()
sau = collections.Counter(x["trang_thai"] for x in G.ds_can_kiem_tra(b, sua_gia=sua, gia_mua=gm))
print("trang thai nguon gia - truoc:", dict(truoc))
print("trang thai nguon gia - sau  :", dict(sau))
dd = {(r["vung"], r["ten"]): r for r in b.dd}
for v, t in [("tphcm", "Dinh Độc Lập"), ("cat_ba", "Vịnh Lan Hạ Hải Phòng"), ("hue", "Đại Nội – Kinh thành Huế"),
             ("hue", "Thế Miếu"), ("ha_noi", "Hồ Hoàn Kiếm"), ("da_nang_hoi_an", "Bảo tàng Hội An"),
             ("ha_noi", "Lăng Bác"), ("tphcm", "Suối Tiên")]:
    r = dd.get((v, t))
    if r is None:
        r = next((x for x in b.dd if x["vung"] == v and t.split(" (")[0] in x["ten"]), None)
    if r is None:
        print("KHONG THAY", v, t)
        continue
    tt = DichVu.trang_thai_gia(r)
    print(f"{t[:30]:30} gia={r['gia_ve']:>9,.0f}  nguon={str(r.get('nguon'))[:55]:55}  -> {tt['mo_ta']}")

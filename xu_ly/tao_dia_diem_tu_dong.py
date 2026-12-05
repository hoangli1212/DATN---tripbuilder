# -*- coding: utf-8 -*-
"""
BO SUNG DIA DIEM TU DU LIEU TOUR cho ung dung Viet Nam (15 vung; ngoai cac diem nhap tay trong dia_diem_vn.csv).

Lay dia diem trong du_lieu_train/tour_vn/tour_vn-dia-diem.csv: nam trong ban kinh vung (quanh khu khach san), duoc nhac
>= 2 ngay lich trinh, ten tieng Viet, khong cach diem nhap tay < 300 m, khong nam trong danh sach loai (ten chung
chung / trung / dia danh hanh chinh / toa do sai - soat tay). Cac diem tu dong cach nhau < 400 m -> giu diem duoc
nhac nhieu nhat. Thoi gian tham quan, gio mo cua, gia ve UOC LUONG THEO LOAI (muc_tin_cay = "ước lượng theo loại");
dao / vinh / cu lao tinh nhu tour tau (3 gio, ~350 nghin). Diem noi tieng co thu phi: GHI DE bang GIA_BO_SUNG
(tra cuu 10/2026, co nguon va muc tin cay).

Ket qua: ung_dung/dia_diem_vn_tu_dong.csv (cung cot voi dia_diem_vn.csv) - co the soat va sua tay.

CHAY:
    python tao_dia_diem_tu_dong.py
"""

import os
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
sys.path[:0] = [os.path.join(GOC, d) for d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]   # script chia theo thu muc
from ms_train_ranker import haversine_vec       # noqa: E402

BAN_KINH = {"ha_noi": 25, "da_nang_hoi_an": 40, "hue": 40, "nha_trang": 45, "phu_quoc": 40,
            "ha_long": 50, "ninh_binh": 30, "sa_pa": 25, "da_lat": 30, "quy_nhon": 35, "phu_yen": 60,
            "can_tho": 30, "phong_nha": 45, "con_dao": 20, "cao_bang": 100}
# soat tay: ten chung chung, trung voi diem da co, dia danh hanh chinh, ben pha, hoac toa do trong du lieu tour sai
LOAI = {"vườn cây", "vườn hoa", "chợ tình", "hoàng mai hà nội", "khu đô thị pháp vân tứ hiệp", "sông hồng",
        "vịnh đà nẵng", "nha trang xinh đẹp", "grand world phú quốc thành phố không ngủ", "an thới phú quốc",
        "cầu vàng đà nẵng", "ngũ hành sơn đà nẵng", "chàm islands", "vịnh nha trang", "cung đình huế",
        "khu du lịch xuân thiều", "bãi biển thanh bình", "đền đôi cô", "cây cô đơn", "thiền viện trúc lâm",
        "đền thượng", "đền hạ", "đền đô", "làng sen", "chợ tân hiệp", "thác bạc",
        "làng cổ đường lâm", "vườn quốc gia ba vì", "hồ suối chiếu", "tháp văn xương",
        "đông nam", "lào cai sapa", "quy nhơn phú yên", "vinh long can thơ", "sông ba", "miếu bà", "cù lao",
        "chánh điện", "phật thích ca", "chùa bánh xèo", "cát hải hải phòng", "cầu tân vũ lạch huyện", "an chấn",
        "trùng khánh cao bằng", "núi đại", "du thuyền ambassador", "chùa khmer", "chùa dơi", "chùa ông", "sông tiền",
        "wat pătum wôngsa som rông", "bãi xép", "núi đông", "đền độc cước", "nhà thờ đá phát diệm", "thiên trù",
        "fansipan nóc nhà đông dương", "phố đi bộ kim đồng", "hạ long bay", "đà lạt thành phố ngàn hoa",
        "bến ninh kiều chợ nổi", "tịnh xá ngọc hoà", "phong nha kẻ bàng", "côn sơn", "suối mây onsen spa",
        "vườn quốc gia hoàng liên sơn", "đỉnh fansipan", "mt fansipan"}
TU_NHIEN = ("hòn ", "đảo ", "cù lao ", "vịnh ", "bãi ", "núi ", "vườn quốc gia ", "đầm ", "suối ", "đồi ", "lăng cô",
            "thác ", "hang ", "động ", "đèo ", "thung lũng ", "ghềnh ", "gành ", "mũi ", "sông ", "hồ ", "cánh đồng ")
UOC = {  # nhom -> (phut, mo, dong, gia ve)
    "Di tích lịch sử": (45, "07:30", "17:00", 20000), "Bảo tàng & nghệ thuật": (60, "08:00", "17:00", 30000),
    "Đền, chùa & nhà thờ": (30, "06:00", "18:00", 0), "Chợ & mua sắm": (45, "06:00", "19:00", 0),
    "Công viên, hồ & cảnh quan": (30, "00:00", "23:59", 0), "Quảng trường, phố & công trình": (20, "00:00", "23:59", 0),
    "Thiên nhiên": (90, "06:00", "18:00", 0), "Vui chơi giải trí": (180, "08:00", "18:00", 300000)}
DAO = ("hòn ", "đảo ", "cù lao ", "vịnh ")
# diem noi tieng co thu phi: ten (chu thuong, khop chua) -> (ten hien thi, phut, mo, dong, gia, muc tin cay, ghi chu, nguon)
GIA_BO_SUNG = {
    "vịnh hạ long": ("Vịnh Hạ Long (tàu tham quan)", 300, "08:00", "17:00", 300000, "trang du lịch",
                     "Giá vé tuyến 1 (tàu + thắng cảnh) theo mia.vn, không rõ ngày cập nhật",
                     "https://mia.vn/cam-nang-du-lich/cap-nhat-gia-ve-tham-quan-vinh-ha-long-moi-nhat-tu-mia-vn-3445"),
    "hang sửng sốt": ("Hang Sửng Sốt", 60, "08:00", "16:30", 50000, "trang du lịch",
                      "Nằm trong vịnh, thường đi kèm tour tàu", "https://mia.vn/cam-nang-du-lich/cap-nhat-gia-ve-tham-quan-vinh-ha-long-moi-nhat-tu-mia-vn-3445"),
    "tràng an": ("Quần thể Tràng An (đi thuyền)", 180, "07:00", "16:00", 250000, "trang du lịch",
                 "Vé thuyền 250 nghìn/người, 2,5–3 giờ", "https://momo.vn/blog/kinh-nghiem-du-lich-ninh-binh-c101dt237"),
    "sông ngô đồng": ("Tam Cốc – Bích Động (sông Ngô Đồng)", 150, "07:00", "17:00", 120000, "báo chí (cũ)",
                      "Vé 120 nghìn/người + thuyền ~150 nghìn/thuyền 4 người (VnExpress, bài cũ)",
                      "https://vnexpress.net/7-diem-den-hap-dan-o-ninh-binh-dip-30-4-3735096.html"),
    "hang múa": ("Hang Múa", 120, "06:00", "19:00", 100000, "báo chí", "Một số nguồn ghi đã tăng lên 150 nghìn",
                 "https://vnexpress.net/7-diem-den-hap-dan-o-ninh-binh-dip-30-4-3735096.html"),
    "chùa bái đính": ("Chùa Bái Đính", 120, "06:00", "18:00", 0, "ước lượng", "Vào chùa miễn phí; xe điện tính riêng", ""),
    "đỉnh fansipan": ("Cáp treo Fansipan", 300, "07:30", "17:30", 800000, "trang du lịch",
                      "Khứ hồi người lớn ngày thường 800 nghìn, T7 & lễ 850 nghìn",
                      "https://www.vietnamtourism.com/vi/fansipan-cap-treo-hay-trekking-len-mai-nha-ong-duong"),
    "động phong nha": ("Động Phong Nha", 150, "07:00", "16:00", 150000, "trang du lịch", "Đi thuyền vào hang",
                       "https://www.vietnamtourism.com/vi/ve-vuon-quoc-gia-phong-nha-ke-bang-huong-dan-gia-2026-va-cac"),
    "động thiên đường": ("Động Thiên Đường", 150, "07:00", "16:30", 250000, "trang du lịch", "",
                         "https://www.vietnamtourism.com/vi/ve-vuon-quoc-gia-phong-nha-ke-bang-huong-dan-gia-2026-va-cac"),
    "thác datanla": ("Thác Datanla", 90, "07:00", "17:00", 30000, "trang du lịch (có thể cũ)", "Máng trượt / zipline tính riêng",
                     "https://mia.vn/cam-nang-du-lich/kham-pha-su-hap-dan-ben-trong-thac-datanla-giua-long-da-lat-mong-mo-1367"),
    "chợ nổi cái răng": ("Chợ nổi Cái Răng", 90, "05:00", "10:00", 150000, "chưa xác minh",
                         "Chợ họp sáng sớm; ước lượng giá thuyền/người", ""),
    "thác bản giốc": ("Thác Bản Giốc", 120, "07:00", "17:00", 45000, "chưa xác minh", "Cách TP Cao Bằng ~85 km", ""),
    "động ngườm ngao": ("Động Ngườm Ngao", 60, "07:00", "17:00", 45000, "chưa xác minh", "", ""),
    "chùa hoa yên": ("Yên Tử – chùa Hoa Yên (cáp treo)", 240, "06:00", "17:00", 400000, "chưa xác minh",
                     "Ước lượng vé cáp treo; cách Hạ Long ~45 km", ""),
    "bảo tàng côn đảo": ("Bảo tàng Côn Đảo", 60, "07:30", "17:00", 40000, "chưa xác minh", "", ""),
}


def main():
    dd = pd.read_csv(os.path.join(GOC, "du_lieu_train", "tour_vn", "tour_vn-dia-diem.csv"), encoding="utf-8-sig")
    cu = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_vn.csv"), dtype=str).fillna("")
    cp = pd.read_csv(os.path.join(GOC, "ung_dung", "chi_phi_vn.csv")).set_index("vung")
    rows = []
    for vung, rk in BAN_KINH.items():
        la, lo = cp.loc[vung, "khach_san_lat"], cp.loc[vung, "khach_san_lon"]
        c = cu[cu["vung"] == vung]
        clus_cu = {int(x) for s in c["clus"] for x in s.split(";") if x}
        x = dd[(haversine_vec(la, lo, dd["latitude"].values, dd["longitude"].values) <= rk) & ~dd["clus"].isin(clus_cu)
               & (dd["so_lan_nhac"] >= 2) & ~dd["ten"].map(str.isascii) & ~dd["ten"].isin(LOAI)
               & ~dd["ten"].str.startswith(("bến phà ", "khu đô thị "))].sort_values("so_lan_nhac", ascending=False)
        giu = []
        for r in x.itertuples():
            if len(c) and haversine_vec(r.latitude, r.longitude, c["lat"].astype(float).values,
                                        c["lon"].astype(float).values).min() < 0.3:
                continue
            if any(haversine_vec(r.latitude, r.longitude, np.array([g.latitude]), np.array([g.longitude]))[0] < 0.4
                   for g in giu):                     # trung voi diem tu dong da giu (duoc nhac nhieu hon)
                continue
            giu.append(r)
            nhom = "Thiên nhiên" if r.ten.startswith(TU_NHIEN) else r.nhom    # sua nhom gan sai theo tu dau ten
            phut, mo, dong, gia = UOC.get(nhom, (45, "07:00", "17:00", 0))
            ten = " ".join(w[:1].upper() + w[1:] for w in r.ten.split())
            tin, ghi, nguon = "ước lượng theo loại", "Thông tin ước lượng theo loại địa điểm — kiểm tra trước khi đi", \
                f"dữ liệu lịch trình tour (nhắc trong {r.so_lan_nhac} ngày)"
            if r.ten.startswith(DAO):
                phut, mo, dong, gia = 180, "08:00", "16:00", 350000
                ghi = "Cần đi tàu/tour biển; thời gian và chi phí ước lượng — kiểm tra trước khi đi"
            for khoa, (ten2, p2, mo2, dong2, gia2, tin2, ghi2, ng2) in GIA_BO_SUNG.items():
                if khoa in r.ten:
                    ten, phut, mo, dong, gia, tin, ghi = ten2, p2, mo2, dong2, gia2, tin2, ghi2 or ghi
                    nguon = ng2 or nguon
                    break
            rows.append(dict(vung=vung, ten=ten, clus=str(r.clus), nhom=nhom, lat=round(r.latitude, 4),
                             lon=round(r.longitude, 4), phut=phut, mo=mo, dong=dong, nghi="", gia_ve=gia,
                             muc_tin_cay=tin, ghi_chu=ghi, nguon=nguon))
    out = pd.DataFrame(rows).drop_duplicates(["vung", "ten"])
    out.to_csv(os.path.join(GOC, "ung_dung", "dia_diem_vn_tu_dong.csv"), index=False, encoding="utf-8")
    tong = out.groupby("vung").size().rename("tu_dong").to_frame().join(cu.groupby("vung").size().rename("nhap_tay"))
    print(tong.fillna(0).astype(int).assign(tong=lambda d: d.sum(1)).to_string())
    for v in BAN_KINH:
        if v in ("ha_noi", "da_nang_hoi_an", "hue", "nha_trang", "phu_quoc"):
            continue
        y = out[out.vung == v]
        print(f"  {v}: " + ", ".join(f"{t}({int(g / 1000)}k)" for t, g in zip(y.ten, y.gia_ve)))


if __name__ == "__main__":
    main()

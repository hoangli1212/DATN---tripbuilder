# -*- coding: utf-8 -*-
"""RA SOAT DU LIEU DIA DIEM TOAN QUOC (11/2026) -> ung_dung/sua_du_lieu_toan_quoc.csv + results/ra_soat_du_lieu.md

Phat hien tu ca Phong Nha (lich "khong AI" xep Hang Son Doong 90 phut / 250.000 d, cach khach san 1,8 km): du lieu
diem toan quoc / mo rong co LOI HE THONG, khong chi o mot vung:
  1. GIA VE UOC LUONG = P75 gia co nguon CUNG NHOM -> mot cho / quang truong / chua / bai bien mien phi bi gan 42.500 -
     250.000 d (trung vi gia CO NGUON cua chinh cac loai nay la 0 d).
  2. TOA DO SAI: doi chieu Wikidata (diem co QID) -> lech > 3 km o diem nho (hang, chua, cau, bai bien).
  3. DIEM KHONG THE DI TRONG NGAY (tour tham hiem / leo nui nhieu ngay) duoc xep nhu diem 90 phut.
  4. TEN CHUNG / DON VI HANH CHINH / TIEN ICH ("Cù Lao", "Hớn Quản", "Hồ Bơi", "Vườn Hoa") va diem toa do ngoai vung.
  5. NHOM SAI theo ten (vd "Phong Nha Kẻ Bàng" la "Di tích lịch sử").

Nguyen tac sua (khong dung du lieu goc):
  - Tep sua gom cac dong (vung, ten, truong, gia_tri, quy_tac, ly_do); bo lap lich ap khi nap (lap_lich_vn.ap_sua_du_lieu).
  - QUY TAC tu dong chi ap len truong dang la UOC LUONG THEO LOAI (muc_tin_cay "ước lượng theo loại (...)" co nhac truong
    do) -> khong de len gia / gio co nguon; 156 diem ra soat tay giu nguyen (xac_minh_gia_gio.csv uu tien).
  - Gia moi = TRUNG VI gia CO NGUON cua cung loai (theo tu khoa dau ten, n >= 3), khong co du nguon thi trung vi nhom.
  - Sua THU CONG (toa do, loai khoi goi y) chi khi co bang chung: toa do Wikidata, hoac thong tin cong khai ghi trong ly_do.
Chay: python xu_ly/ra_soat_du_lieu_toan_quoc.py
"""
import json
import os
import re
import unicodedata
from difflib import SequenceMatcher

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F_DD = os.path.join(GOC, "ung_dung", "dia_diem_app_mo_rong.csv")
F_DD_TQ = os.path.join(GOC, "ung_dung", "dia_diem_app_toan_quoc.csv")
F_RA = os.path.join(GOC, "ung_dung", "sua_du_lieu_toan_quoc.csv")
F_BC = os.path.join(GOC, "results", "ra_soat_du_lieu.md")
N_RA_SOAT_TAY = 156

# ---------------------------------------------------------------- LOAI THEO TU KHOA DAU TEN (thu tu = uu tien)
LOAI = [  # (ma, mau regex tren ten thuong, gia mac dinh neu khong du nguon, phut, gio mo, gio dong)
    ("tham_hiem", None, None, None, None, None),                       # chi thu cong
    ("vuon_quoc_gia", r"vườn quốc gia|khu bảo tồn|khu dự trữ sinh quyển", 60000, 180, "07:00", "17:00"),
    ("hang_dong", r"^(hang|động) ", None, None, None, None),
    ("thac", r"^thác ", None, None, None, None),
    ("thap_cham", r"^tháp ", None, None, None, None),
    ("bao_tang", r"^bảo tàng", None, None, None, None),
    ("lang_mo", r"^lăng ", None, None, None, None),
    ("dao", r"^(đảo|hòn|cù lao) ", 0, None, None, None),        # ve vao = 0; tien tau / cano tinh rieng (ghi chu)
    ("nui", r"^(núi|đỉnh) ", None, None, None, None),
    ("tuong_dai", r"tượng đài|đài tưởng niệm|^quảng trường|^tượng ", 0, 30, "05:00", "22:00"),
    ("cho_dem", r"^chợ đêm", 0, 60, "17:00", "23:00"),
    ("cho", r"^chợ ", 0, None, None, None),
    ("tam_linh", r"^(chùa|đền|đình|miếu|nhà thờ|thánh thất|tịnh xá|thiền viện|thiền tự|am|phủ) ", 0, None, None, None),
    ("bien", r"^(bãi|biển) ", 0, None, None, None),
    ("ho_song", r"^(hồ|sông|đầm|suối) ", 0, None, None, None),
    ("cau_pho", r"^(cầu|phố|đường) ", 0, None, "05:00", "22:00"),
    ("cong_vien", r"^công viên", 0, None, "05:00", "22:00"),
    ("nghia_trang", r"^nghĩa trang", 0, None, None, None),
]
CO_PHI = {"hang_dong", "thac", "thap_cham", "bao_tang", "lang_mo", "nui", "vuon_quoc_gia"}

# ---------------------------------------------------------------- KHONG PHAI DIEM THAM QUAN (loi phan loai nguon mo)
# nguon Overture / Wikidata gan nhom "Di tích lịch sử" / "Thiên nhiên" cho tin bat dong san, cua hang, quan, phong kham...
RAC = [
    ("bat_dong_san", r"căn hộ|apartment|\bvillas?\b|biệt thự|dự án|\bcđt\b|chủ đầu tư|cho thuê|mua bán|nhà đất|vinhomes|"
                     r"golden city|green city|grand city|golf view|golf villas|greenbay tower|\bhqc plaza|diamond city|"
                     r"grand center|staff village|green bay village|green coconut village|an vien village"),
    ("so_dien_thoai", r"hotline|\d{4}[ .]?\d{3}[ .]?\d{3}"),
    ("dich_vu", r"phòng khám|bệnh viện|nha khoa|\bcty\b|công ty|dẫn chương trình|center of care"),
    ("kinh_doanh", r"\bshop\b|seafood|& bar\b|beach club|^bảo hân quán$|vung tau plaza|saigon mia center"),
    ("giao_thong", r"^ngã (ba|tư) |bến xe"),
    ("vung_rong", r"^dãy núi|^(thị xã|huyện|tỉnh) "),
    ("luu_tru", r"wyndham|mandala|novotel|intercontinental|\bhotel\b|\bresort\b|beach village|lữ quán village|camping|\bcamp\b|farmstay|beach house|mountain house|\blodge\b|retreat\b"),
]
TEN_RAC = {"bat_dong_san": "tin bất động sản", "so_dien_thoai": "tên là quảng cáo kèm số điện thoại",
           "dich_vu": "cơ sở dịch vụ (phòng khám, công ty…)", "giao_thong": "nút giao thông / bến xe", "kinh_doanh": "cửa hàng / quán / trung tâm thương mại",
           "luu_tru": "cơ sở lưu trú / cắm trại / bãi biển riêng của khách sạn",
           "vung_rong": "tên cả dãy núi / đơn vị hành chính, không có nơi tham quan cụ thể"}


GIU = {"châu khuê biệt thự"}                                  # nha vuon / biet thu co (Hue): khong phai tin bat dong san


def rac(ten):
    t = ten.lower()
    if t.strip() in GIU:
        return ""
    for ma, mau in RAC:
        if re.search(mau, t):
            return ma
    return ""   # gia = trung vi co nguon


def loai_ten(ten):
    t = ten.lower().strip() + " "
    for ma, mau, *_ in LOAI:
        if mau and re.search(mau, t):
            return ma
    return ""


# ---------------------------------------------------------------- SUA THU CONG (co bang chung)
WD = "toạ độ theo Wikidata ({q}); dữ liệu cũ lệch {km:.1f} km"
# diem TU XEP co tour nhung tra truc tuyen khong thay (ten tieng Anh): kiem tay toa do Overture khop vi tri thuc (13/11/2026)
KIEM_TAY_VI_TRI = {("phu_quoc", "Thị trấn Địa Trung Hải (Sunset Town)"),   # An Thoi, mui nam dao (10,03; 104,01)
                   ("phu_quoc", "Long Beach"),                             # Bai Truong, bo tay nam dao (10,18; 103,97)
                   ("ha_long", "Bãi Biển Hùng Thắng")}                     # phuong Hung Thang, canh Bai Chay
THU_CONG = [
    # --- TRUNG LAP (xu_ly/loc_trung_ten_anh.py, 13/11/2026: 12 cap ung vien, doc tay -> 2 cap trung that)
    ("cao_bang", "Hang Pắc Bó", "an", "1|Trùng với “Pác Bó” (cùng khu di tích, cách 0,3 km) – không tự xếp, vẫn tìm được."),
    ("da_lat", "Vườn Hoa Đà Lạt", "an", "1|Trùng với “Vườn Hoa Thành Phố Đà Lạt” – không tự xếp, vẫn tìm được."),
    # --- GIA / GIO / DIEM KHONG PHAI THAM QUAN (13/11/2026): 162 diem tu xep co gia ve 'uoc luong theo loai' > 0 - tra web
    #     theo vung (WebSearch, nguon trang du lich) hoac kiem tay loai diem khong ban ve; ly do ghi nguon tung dong
    ('hue', 'Duyệt Thị Đường', 'gia_ve', '200000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-nhac-cung-dinh-hue (vé xem Nhã nhạc)'),
    ('hue', 'Lăng Kiến Phúc', 'gia_ve', '0|không bán vé riêng – nằm trong khu lăng Tự Đức (kiểm tay)'),
    ('da_nang_hoi_an', 'Nhà cổ Phùng Hưng', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Nhà cổ Quân Thắng', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Nhà cổ Đức An', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Phúc Kiên Assembly Hall', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Museum of Folk Culture', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Bảo tàng Gốm sứ Mậu dịch', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Bảo tàng Văn hóa Sa Huỳnh', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('da_nang_hoi_an', 'Hoi An Traditional Art Performance House', 'gia_ve', '24000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/ngan-sach-du-lich-hoi-an-mot-ngay-chi-phi-thuc-te-cho-chuyen (vé phố cổ 120.000 đ / 5 điểm → 1 phiếu)'),
    ('cat_ba', 'Vườn Quốc Gia Cát Bà', 'gia_ve', '160000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/cat-ba-national-park'),
    ('cat_ba', 'Động Trung Trang', 'gia_ve', '120000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/cat-ba-national-park; sunparadiseland.com (vé chung Ngự Lâm – Kim Giao – Trung Trang)'),
    ('cat_ba', 'Hang Quân Y', 'gia_ve', '80000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/huong-dan-di-hang-quan-y-cat-ba-lich-su-gia-ve-gio-mo-cua-3171'),
    ('cat_tien', 'Vườn Quốc Gia Nam Cát Tiên', 'gia_ve', '60000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/vuon-quoc-gia-cat-tien'),
    ('da_lat', 'Dinh Bảo Đại 1', 'gia_ve', '90000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): finhay.com.vn/dia-diem-du-lich-da-lat (2026; vietnambooking 2024 ghi 30.000 đ)'),
    ('da_lat', 'Thác Voi', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): foody.vn/lam-dong/khu-du-lich-thac-voi-da-lat (bình luận người dùng, cũ)'),
    ('da_lat', 'Thác Prenn', 'gia_ve', '250000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/bai-viet-du-lich/thac-prenn-da-lat (nguồn cũ ghi 30.000 đ)'),
    ('ha_noi', 'Điện Kính Thiên', 'gia_ve', '100000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/ve-hoang-thanh-thang-long (vé Hoàng thành, 04/2025)'),
    ('ha_noi', 'Bảo tàng Phụ nữ Việt Nam', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/bao-tang-phu-nu-viet-nam-diem-du-lich-hap-dan-o-ha-noi'),
    ('ha_noi', 'Động Hương Tích', 'gia_ve', '230000|giá theo báo chí (thoibaotaichinhvietnam.vn, giá dịch vụ Lễ hội Chùa Hương 2025): vé tích hợp tham quan + đò tuyến Hương Tích; cáp treo tính riêng'),
    ('ha_noi', 'Nhà Hát Lớn Hà Nội', 'gia_ve', '0|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl / vinwonders: tham quan bên ngoài miễn phí; vào trong theo tour / suất diễn'),
    ('tay_ninh', 'Núi Bà Đen', 'gia_ve', '10000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/ve-cap-nui-ba-den-2025 (vé cổng 10.000 đ; cáp treo Vân Sơn 400.000 đ tùy chọn)'),
    ('tphcm', 'Địa đạo Củ Chi', 'gia_ve', '35000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/gia-ve-dia-dao-cu-chi (04/2025; khách nước ngoài 70.000 đ)'),
    ('sa_pa', 'Thác Bạc', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/10-dia-diem-du-lich-sapa-ban-khong-the-bo-lo'),
    ('vung_tau', 'Bảo Tàng Vũ Khí', 'gia_ve', '70000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/bao-tang-vu-khi-co-robert-taylor-vung-tau (35.000–70.000 đ, lấy mức cao)'),
    ('tay_nguyen', 'Thác Dray Nur', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): fptshop.com.vn/tin-tuc/danh-gia/thac-dray-nur-182657; mia.vn (12/2023)'),
    ('tay_nguyen', 'Vườn Quốc Gia Yok Đôn', 'gia_ve', '60000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/vuon-quoc-gia-yok-don (12/2024)'),
    ('phu_quoc', 'Vinwonders Phú Quốc', 'gia_ve', '950000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/update-bang-niem-yet-gia-ve-vinwonders-phu-quoc (bảng niêm yết 2026, khách ≥ 1,4 m)'),
    ('ninh_thuan', 'Vườn Quốc Gia Núi Chúa', 'gia_ve', '50000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/vuon-quoc-gia-nui-chua-ninh-thuan-khanh-hoa (20/11/2025)'),
    ('ninh_binh', 'Tam Cốc -Bích Động', 'gia_ve', '120000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/tam-coc; mia.vn (vé thuyền 2025, chùa Bích Động miễn phí)'),
    ('ninh_binh', 'Động Tam Cốc', 'gia_ve', '0|không bán vé riêng – nằm trên tuyến thuyền Tam Cốc (vé tính ở “Tam Cốc - Bích Động”), kiểm tay'),
    ('ninh_binh', 'Động Am Tiên', 'gia_ve', '50000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/di-tich-dong-am-tien-hoa-lu-tuyet-tinh-coc-ninh-binh-15644'),
    ('da_nang_hoi_an', 'Cây Đa Đại Thụ Cay Da Dai Thu', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('da_nang_hoi_an', 'Tượng đài Dũng sĩ Điện Ngọc', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('da_nang_hoi_an', 'Hải đăng Cửa Đại', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('da_nang_hoi_an', 'Thành Điện Hải', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('hue', 'Hổ Quyền', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('hue', 'Trấn Hải Thành', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('hue', 'Khu Tưởng Niệm Chủ Tịch Hồ Chí Minh', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('chau_doc', 'Núi Sam', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('chau_doc', 'Núi Tà Pạ', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('chau_doc', 'Núi Cô Tô', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('chau_doc', 'Nhà Mồ Ba Chúc', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_giang', 'Km0 Hà Giang', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_noi', 'Cây Cô Đơn', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_noi', 'Lăng Ngô Quyền', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_noi', 'Ô Quan Chưởng', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_tien', 'Phù Dung Cổ Tự', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('mai_chau', 'Núi Sau', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('mai_chau', 'Cột Cờ Mai Châu', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('nha_trang', 'Khu Tưởng Niệm Chiến Sĩ Gạc Ma', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ninh_binh', 'Núi Đông', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ninh_binh', 'Núi Trường Lệ', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ninh_binh', 'Tháp Phổ Minh', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ninh_thuan', 'Ninh Chữ', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ninh_thuan', 'Cổ Thạch', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phan_thiet', 'Dinh Thầy Thím', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phong_nha', 'Vũng Chùa Đảo Yến', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phu_quoc', 'Thị trấn Địa Trung Hải (Sunset Town)', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phu_quoc', 'Núi Hàm Ninh', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phu_yen', 'Núi Nhạn', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phu_yen', 'Núi Đá Bia', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('phu_yen', 'Đập Tam Giang', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('quy_nhon', 'Núi Bà', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('quy_nhon', 'Núi Xuân Vân', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('quy_nhon', 'Núi Ông', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('tphcm', 'Bến Bạch Đằng', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('tphcm', 'Lăng Lê Văn Duyệt', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('tphcm', 'Văn Miếu Trấn Biên', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('tphcm', 'F5E Fighter Aircraft Monument', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('vung_tau', 'Nhà Lớn', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('vung_tau', 'Lăng Ông Thuỷ Tướng', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('vung_tau', 'Tháp Tam Thắng', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('vung_tau', 'Núi Minh Đạm', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('can_tho', 'Kiến An Cung', 'gia_ve', '0|không bán vé vào cửa – kiểm tay theo loại điểm (đền chùa / đài tưởng niệm / núi, đảo, công trình ngoài trời), chưa có nguồn web'),
    ('ha_noi', 'Cột Cờ Hà Nội', 'mo_dong', '08:00-17:00|giờ theo trang du lịch (vinpearl.com/vi/cot-co-ha-noi): mở từ 1/1/2025, 8:00–17:00'),
    ('da_lat', 'Bảo Tàng Lâm Đồng', 'mo_dong', '07:30-17:00|giờ theo trang du lịch (vinpearl.com/vi/bao-tang-lam-dong-da-lat): 7:30–11:30, 13:30–17:00'),
    ('vung_tau', 'Bảo Tàng Vũ Khí', 'mo_dong', '08:00-17:00|giờ theo trang du lịch (vinwonders.com …/bao-tang-vu-khi-co-robert-taylor-vung-tau)'),
    ('tay_nguyen', 'Thác Dray Nur', 'mo_dong', '06:00-18:00|giờ theo trang du lịch (fptshop.com.vn …/thac-dray-nur-182657)'),
    ('ninh_binh', 'Động Am Tiên', 'mo_dong', '07:00-18:00|giờ theo trang du lịch (sunparadiseland.com …/di-tich-dong-am-tien)'),
    ('phu_quoc', 'Vinwonders Phú Quốc', 'mo_dong', '09:00-19:00|giờ theo trang du lịch (vinpearl.com …/kinh-nghiem-vui-choi-vinwonders-phu-quoc)'),
    ('ha_noi', 'Bắc Bộ phủ', 'loai_bo', '1|Không mở cửa đón khách (nhà khách Chính phủ) – kiểm tay 11/2026.'),
    ('ha_noi', 'Nhà Đấu xảo Hà Nội', 'loai_bo', '1|Công trình không còn (nay là Cung Văn hóa Hữu nghị) – kiểm tay 11/2026.'),
    ('tphcm', 'Thành Sài Gòn', 'loai_bo', '1|Thành đã bị phá từ thế kỷ 19, không còn điểm tham quan – kiểm tay 11/2026.'),
    ('tphcm', 'Nguyễn Thiên Thuật', 'loai_bo', '1|Tên đường phố, không phải điểm tham quan – kiểm tay 11/2026.'),
    ('tphcm', 'Cảng Sài Gòn', 'an', '1|Cảng hàng hóa, không phải điểm tham quan cho khách lẻ – không tự xếp, vẫn tìm được.'),
    ('con_dao', 'Côn Sơn', 'an', '1|Tên cả đảo chính, không phải một điểm – không tự xếp, vẫn tìm được.'),
    ('moc_chau', 'Tà Xùa', 'an', '1|Tên cả xã / dãy núi, không phải một điểm – không tự xếp, vẫn tìm được.'),
    ('ninh_thuan', 'Núi Chúa', 'an', '1|Trùng với “Vườn Quốc Gia Núi Chúa” – không tự xếp, vẫn tìm được.'),
    # --- XAC MINH TOAN BO (12/11/2026, xu_ly/xac_minh_toan_bo.py + xac_minh_truc_tuyen.py): diem TU XEP chi co Overture,
    #     tra Wikidata / OSM khong thay -> khong tu xep (truong "an"); ten ca vung / ten chung / trung lap / khong phai diem
    #     tham quan -> loai_bo; diem an la rac (ten pho, ten huyen, cong ty, du an) -> loai_bo
    ("cat_ba", "Thung lũng hoa Cát Bà", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("cat_ba", "Bãi tắm Tùng Thu", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("cat_ba", "Bãi Xuân Đám", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("da_nang_hoi_an", "Biển Thống Nhất", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("da_nang_hoi_an", "Mân Thái Beach - Chợ Cá Gỗ", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("ha_giang", "Cây cô đơn Hà Giang", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("ha_giang", "ĐỀN MẪU CẤM SƠN Linh TỪ HÀ Giang", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("ha_tien", "Khu Du Lịch Mũi Nai - Hà Tiên", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("mai_chau", "Đảo Dừa Hòa Bình", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("mai_chau", "Đền Thác Bờ - Văn bia Lê Lợi", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("moc_chau", "Di Tích Lưu Niệm Trung Đoàn 52 Tây Tiến", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("moc_chau", "Thác Nàng Tiên", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("nha_trang", "Fun island Nha Trang - Green Oasis", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("phan_thiet", "Muine Beach - Vietnam", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("phan_thiet", "Wonderhill Phan Thiết", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("quy_nhon", "Hải Giang Merry Land Quy Nhơn", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("tay_ninh", "Thánh Thất Cao Đài Bàu Năng", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("tay_ninh", "Phật Nằm Núi Bà", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("vung_tau", "Biển Long Hải Bà Rịa Vũng Tàu", "an", "1|Chưa xác minh vị trí: chỉ có trong danh bạ Overture, không tìm thấy trên Wikidata / OpenStreetMap (xac_minh_truc_tuyen.csv) – không tự xếp vào lịch, vẫn tìm và thêm được."),
    ("ha_giang", "Dong van Karst Plateau Geopark", "loai_bo", "Tên cả công viên địa chất (~2.350 km²), không phải một điểm; trùng “Cao Nguyên Đá Đồng Văn”."),
    ("ninh_binh", "Di Sản Tràng An - Ninh Bình", "loai_bo", "Tên cả quần thể di sản; trùng “Trang An Scenic Landscap Complex” (cách 0,9 km)."),
    ("moc_chau", "Chợ đêm", "loai_bo", "Tên chung, không xác định được nơi cụ thể (OSM: “Chợ đêm” gần nhất cách > 2 km)."),
    ("ha_noi", "Dòng Mến Thánh Giá Hà Nội", "loai_bo", "Nhà dòng tu (nơi ở của nữ tu), không phải điểm tham quan."),
    ("mai_chau", "Sân Cột Cờ Đỉnh Đèo Thung Khe", "loai_bo", "Trùng “Cột Cờ Mai Châu” (cách 0,1 km)."),
    ("sa_pa", "Thác Bạc Sa Pa Lào Cai", "loai_bo", "Trùng “Thác Bạc” (cùng thác, tên kèm tỉnh)."),
    ("chau_doc", "Núi Sam Châu Đốc An Giang", "loai_bo", "Trùng “Núi Sam” (cùng núi, tên kèm tỉnh)."),
    ("ha_noi", "Biển Thịnh Long", "loai_bo", "Bãi biển Thịnh Long ở Nam Định nhưng toạ độ nằm giữa quận Hoàn Kiếm (Hà Nội); điểm đúng đã có ở vùng Ninh Bình."),
    ("hue", "Minh Linh Group", "loai_bo", "Tên công ty, không phải điểm tham quan."),
    ("mai_chau", "Ba Vì District", "loai_bo", "Tên huyện (đơn vị hành chính), không phải điểm tham quan."),
    ("tay_ninh", "Cu Chi District", "loai_bo", "Tên huyện (đơn vị hành chính), không phải điểm tham quan."),
    ("ninh_binh", "Hoang Long Compulex - Thanh Hóa", "loai_bo", "Khu phức hợp không xác định được, ở Thanh Hoá."),
    ("sa_pa", "Lào Chai Lookout Reststop 1", "loai_bo", "Trạm dừng chân ven đường, không phải điểm tham quan."),
    ("tphcm", "CitiGrand - Quận 2", "loai_bo", "Dự án căn hộ, không phải điểm tham quan."),
    ("vung_tau", "Phoenix A", "loai_bo", "Tên không xác định được nơi cụ thể."),
    ("phu_quoc", "Phú Quốc Marina Bãi Trường - BIM Group", "loai_bo", "Dự án bất động sản, không phải điểm tham quan."),
    ("sa_pa", "Đường Hoa Tử Đằng - Anya's Home", "loai_bo", "Lối đi trong một homestay, không phải điểm tham quan."),
    ("nha_trang", "Đường Hòn Chồng", "loai_bo", "Tên đường phố, không phải điểm tham quan."),
    ("phong_nha", "Đường Trương Pháp - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Quang Trung - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Lý Thường Kiệt - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Hữu Nghị - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Lê Lợi - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Nguyễn Hữu Cảnh - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    ("phong_nha", "Đường Trần Hưng Đạo - TP Đồng Hới - QB", "loai_bo", "Tên đường phố ở Đồng Hới, không phải điểm tham quan."),
    # --- diem chi di duoc bang tour tham hiem / leo nui NHIEU NGAY -> loai khoi goi y (van giai thich khi hoi "vi sao")
    ("phong_nha", "Hang Sơn Đoòng", "loai_bo",
     "Chỉ đi được theo tour thám hiểm 4 ngày 3 đêm (đơn vị được cấp phép duy nhất), giá khoảng 70 triệu đồng/người, "
     "phải đặt trước nhiều tháng – không xếp được vào lịch tham quan trong ngày."),
    ("phong_nha", "Hang sơn Đoòng Quảng Bình", "loai_bo", "Trùng với Hang Sơn Đoòng (tour thám hiểm nhiều ngày)."),
    ("phong_nha", "Hang Én", "loai_bo",
     "Chỉ đi được theo tour thám hiểm 2–3 ngày có hướng dẫn, phải đặt trước – không phải điểm tham quan trong ngày."),
    ("phong_nha", "Hang Pygmy", "loai_bo",
     "Chỉ đi được theo tour thám hiểm nhiều ngày có hướng dẫn – không phải điểm tham quan trong ngày."),
    ("sa_pa", "Ky Quan San", "loai_bo",
     "Leo núi Kỳ Quan San (Bạch Mộc Lương Tử) mất 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày."),
    ("sa_pa", "Kỳ Quan San - Bạch Mộc Lương Tử", "loai_bo",
     "Leo núi 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày."),
    ("sa_pa", "Pu Ta Leng", "loai_bo", "Leo núi 2–3 ngày, cần hướng dẫn / porter – không phải điểm tham quan trong ngày."),
    # --- ten ca VUNG / ten chung / don vi hanh chinh / tien ich
    ("phong_nha", "Phong Nha Kẻ Bàng", "loai_bo",
     "Là tên cả vườn quốc gia (toạ độ ở giữa rừng); các nơi tham quan thật – Động Phong Nha, Hang Thiên Đường, Hang Tối… "
     "– đã là điểm riêng."),
    ("my_tho_ben_tre", "Cù Lao", "loai_bo",
     "Tên chung (\"cù lao\" = cồn giữa sông), toạ độ nằm ngoài biển Vũng Tàu, cách vùng 69 km."),
    ("tay_ninh", "Hớn Quản", "loai_bo", "Tên huyện (đơn vị hành chính), không phải điểm tham quan."),
    ("phu_yen", "An Chấn", "loai_bo", "Tên xã (đơn vị hành chính), không phải điểm tham quan."),
    ("moc_chau", "Chiềng Khoa", "loai_bo", "Tên xã (đơn vị hành chính), không phải điểm tham quan."),
    ("tphcm", "Hồ Bơi", "loai_bo", "Tiện ích khách sạn / khu nghỉ (\"hồ bơi\" trong lịch tour), không phải điểm tham quan."),
    ("tphcm", "Vườn Hoa", "loai_bo", "Tên chung, không xác định được nơi cụ thể."),
    ("ha_noi", "Vườn Hoa", "loai_bo", "Tên chung, không xác định được nơi cụ thể."),
    ("ninh_binh", "Vườn Cây", "loai_bo", "Tên chung, không xác định được nơi cụ thể."),
    # --- diem ngoai vung (toa do / vung khong khop, khong du bang chung de doi)
    ("cat_tien", "Sông Đồng Nai", "loai_bo",
     "Sông chảy qua nhiều tỉnh, toạ độ cách khu Cát Tiên 67 km; qua sông đã gồm khi vào Vườn quốc gia Nam Cát Tiên."),
    ("cat_tien", "Vạn Thủy Tú", "loai_bo", "Thuộc Phan Thiết, cách khu Cát Tiên 74 km (gán nhầm vùng)."),
    ("my_tho_ben_tre", "Đình Nam Chơn - Quận 1 - TPHCM", "loai_bo", "Ở Quận 1 TP.HCM, gán nhầm vùng Mỹ Tho – Bến Tre."),
    ("phan_thiet", "Hòn Đỏ Mỹ Hiệp Phan Rang Ninh Thuận", "loai_bo",
     "Tên ghi Phan Rang – Ninh Thuận nhưng toạ độ ở Phan Thiết – không xác định được vị trí thật."),
    ("my_tho_ben_tre", "Đền Thờ Vua Hùng", "loai_bo",
     "Toạ độ trỏ tới đền thờ Vua Hùng trong Thảo Cầm Viên (TP.HCM), cách vùng Mỹ Tho – Bến Tre 61 km."),
    # --- TOA DO: doi chieu Wikidata / dia diem da biet
    ("phong_nha", "Hang Sơn Đoòng", "lat_lon", "17.456944;106.2875|Q44889"),
    ("phu_quoc", "Bãi Khem", "lat_lon", "10.033333;104.033333|Q16481254"),
    ("tphcm", "Chùa Hoằng Pháp", "lat_lon", "10.9003;106.5818|Q4356187"),
    ("my_tho_ben_tre", "Cầu Cổ Chiên", "lat_lon", "10.0287;106.3061|Q10752354"),
    ("ninh_binh", "Đền Vua Lê", "lat_lon",
     "20.2862;105.9061|toạ độ cũ trỏ tới Hà Nội (cách vùng 85 km); đền vua Lê Đại Hành ở khu cố đô Hoa Lư"),
    ("can_tho", "Sông Hậu", "lat_lon",
     "10.0341;105.7880|toạ độ cũ ở cửa sông (cách Cần Thơ 74 km); trải nghiệm sông Hậu bắt đầu ở bến Ninh Kiều"),
    ("da_nang_hoi_an", "Vinwonders Nam Hội An", "lat_lon",
     "15.7888;108.4108|toạ độ cũ nằm ở Đà Nẵng; OpenStreetMap (công viên ở Bình Minh, Thăng Bình – đường ven biển 129); "
     "trước bị tạm loại khỏi lịch vì sai toạ độ, nay xếp được"),
    # --- TOA DO SAI DO DO TU DONG (ra_soat_toa_do_app, kiem lai 05/12/2026)
    ("ha_noi", "Vườn Quốc Gia Ba Vì", "lat_lon",
     "21.078056;105.358333|Q1134517"),
    ("ninh_thuan", "Vườn Quốc Gia Núi Chúa", "lat_lon",
     "11.700278;109.152778|Q1320113"),
    ("my_tho_ben_tre", "Cồn Phụng", "lat_lon",
     "10.33363;106.35728|toạ độ cũ trỏ tới một cồn trùng tên ở Trà Vinh (cũ); OpenStreetMap: cù lao Cồn Phụng giữa sông Tiền, xã Tân Thạch (Bến Tre cũ)"),
    ("tay_nguyen", "Buôn Jun", "lat_lon",
     "12.416147;108.16787|dò toạ độ tự động khớp nhầm ranh giới một buôn Jun khác (Krông Năng); buôn Jun du lịch ở bên hồ Lắk – lấy lại toạ độ gốc của dữ liệu tour (Nominatim: Juin, Liên Sơn Lắk)"),
    ("ninh_binh", "Sông Ngô Đồng", "lat_lon",
     "20.218196;105.937317|dò toạ độ tự động khớp nhầm sông Ngô Đồng (sông Sò) ở Giao Thủy (Wikidata Q32247370); sông Ngô Đồng du lịch chảy qua Tam Cốc – lấy lại toạ độ gốc của dữ liệu tour (bến Văn Lâm)"),
    ("ha_noi", "Đền Trần", "loai_bo",
     "Dò toạ độ tự động khớp nhầm Đền Trấn Vũ (Long Biên) vì bỏ dấu; Đền Trần trong tour gốc (vùng Ninh Bình) là đền Trần Nam Định, ngoài vùng Hà Nội."),
    ("ha_noi", "Đền Hạ", "loai_bo",
     "Tên chung (đền dưới của một quần thể đền); dò toạ độ tự động khớp nhầm Đền Hai Bà Trưng (Đồng Nhân) – không xác định được nơi thật."),
    ("ha_noi", "Đền Thờ Mẫu", "loai_bo",
     "Tên chung; tour gốc thuộc Ninh Bình nhưng dò toạ độ tự động khớp một đền ở Gia Lâm – không xác định được nơi thật."),
    ("ha_noi", "Chợ Trung Tâm", "loai_bo",
     "Tên chung; toạ độ tour gốc ở Việt Trì, dò tự động khớp một chợ khác ở ngoại thành – không xác định được nơi thật."),
    ("ninh_binh", "Sông Hồng", "loai_bo",
     "Sông chảy qua nhiều tỉnh; toạ độ tự động ở một đoạn sông thuộc Hưng Yên, không phải nơi tham quan cụ thể của vùng Ninh Bình."),
    ("phu_quoc", "Chợ Đêm Phú Quốc", "loai_bo",
     "Trùng “Chợ Đêm Dinh Cậu” (chợ đêm Phú Quốc ở Dương Đông); dò toạ độ tự động khớp nhầm một cổng ở khu Grand World (đã có điểm riêng), lệch 16.5 km."),
    ("sa_pa", "Núi Hoàng Liên Sơn", "loai_bo",
     "Tên cả dãy núi (như “Dãy núi Hoàng Liên Sơn”); dò toạ độ tự động khớp một địa danh ở Lai Châu cách Sa Pa 50 km. Nơi tham quan cụ thể: Đỉnh Fansipan, Vườn Quốc Gia Hoàng Liên Sơn."),
    ("tphcm", "Phật Thích Ca", "loai_bo",
     "Tên chung (tượng trong khuôn viên chùa); dò toạ độ tự động khớp nhầm một tượng ở Bình Tân – không xác định được nơi thật."),
    ("tphcm", "Tượng Phật Thích Ca Mâu Ni", "loai_bo",
     "Tour gốc thuộc Mỹ Tho – Bến Tre; dò toạ độ tự động khớp nhầm một tượng ở Bình Tân (trùng chỗ “Phật Thích Ca”)."),
    ("tphcm", "Tượng Phật Di Lặc", "loai_bo",
     "Tour gốc thuộc Tây Ninh; dò toạ độ tự động khớp nhầm một tượng ở TP.HCM – không xác định được nơi thật."),
    ("da_lat", "Hòn Bà", "loai_bo",
     "Tên trùng nhiều nơi (Wikidata có ít nhất 7 núi / đảo “Hòn Bà”); toạ độ là một ngọn núi theo GeoNames ở Ninh Sơn, không xác định được nơi tour nhắc tới (1 lượt tour)."),
    # --- GIA VE TRA WEB DOT 2 (13/11/2026): 92 diem tu xep con 'uoc luong theo loai' > 0 -> tra WebSearch (chi gui ten dia
    #     diem cong khai); 48 diem co nguon, con lai van uoc luong (khong tim thay / chi co tour tron goi)
    ('can_tho', 'Nhà Cổ Bình Thủy', 'gia_ve', '15000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnambooking.com …/blog-du-lich/nha-co-binh-thuy-can-tho.html (vé do gia chủ thu)'),
    ('cat_tien', 'Núi Chứa Chan', 'gia_ve', '200000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/cap-treo-nui-chua-chan-dong-nai (cáp treo khứ hồi; đi bộ không mất vé cáp)'),
    ('chau_doc', 'Lâm Viên Núi Cấm', 'gia_ve', '340000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): xaluannews.com/article/3635127 (cáp treo khứ hồi 320.000 + cổng 20.000; nguồn khác 180.000 – lấy mức cao cho ngân sách)'),
    ('ca_mau', 'Vườn Quốc Gia U Minh Thượng', 'gia_ve', '10000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/vuon-quoc-gia-u-minh-thuong-19012 (chỉ vé cổng)'),
    ('con_dao', 'Vườn Quốc Gia Côn Đảo', 'gia_ve', '60000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vnexpress.net/cam-nang-du-lich-con-dao-4445727'),
    ('con_dao', 'Trại Phú Tường', 'gia_ve', '50000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-tu-con-dao (vé chung cụm di tích nhà tù, dùng cả ngày)'),
    ('da_lat', 'Bảo Tàng Lâm Đồng', 'gia_ve', '10000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/bao-tang-lam-dong-da-lat'),
    ('da_lat', 'Thác Cam Ly', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamdrive.com/ticket-prices-to-visit-attractions-in-da-lat'),
    ('da_lat', 'Vườn quốc gia Bidoup Núi Bà', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamdrive.com/ticket-prices-to-visit-attractions-in-da-lat; QĐ 35/2011/QĐ-UBND Lâm Đồng'),
    ('ha_giang', 'Hang Lùng Khúy', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): north-vietnam.com/lung-khuy-cave-ha-giang-quan-ba'),
    ('ha_long', 'Hang Luồn', 'gia_ve', '290000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/ve-tham-quan-vinh-ha-long (vé tuyến 2 vịnh Hạ Long gồm Sửng Sốt – Ti Tốp – hang Luồn; nguồn khác 310.000)'),
    ('ha_long', 'Núi Yên Tử', 'gia_ve', '350000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/huong-dan-va-kinh-nghiem-di-cap-treo-yen-tu-chi-tiet-17277 (khứ hồi cả 2 tuyến cáp treo; nguồn mâu thuẫn 230.000–390.000)'),
    ('ha_noi', 'Bảo tàng Cách mạng Việt Nam', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-cach-mang-viet-nam'),
    ('ha_noi', 'Vườn Quốc Gia Ba Vì', 'gia_ve', '60000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kinh-nghiem-bay-khinh-khi-cau-ngam-hoa-da-quy-ba-vi-2886 (vé cổng 10.000–60.000 theo tuổi)'),
    ('nha_trang', 'Viện Hải Dương Học', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): momo.vn/blog/vien-hai-duong-hoc-nha-trang-c101dt855'),
    ('nha_trang', 'Bảo Tàng Alexandre Yersin', 'gia_ve', '26000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/bao-tang-alexandre-yersin'),
    ('nha_trang', 'Vinwonders Nha Trang', 'gia_ve', '1050000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/gia-ve-vinwonders-nha-trang (người lớn, trang ngày 03/08/2026)'),
    ('nha_trang', "King's Garden", 'an', "1|King's Garden là 1 trong 6 phân khu của VinWonders Nha Trang, dùng chung vé – trùng điểm – không tự xếp, vẫn tìm được (nguồn: vinwonders.com …/bang-gia-ve-vinwonders-nha-trang)."),
    ('nha_trang', 'Thác Yang Bay', 'gia_ve', '200000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/du-lich-thac-yang-bay-nha-trang-choi-gi-an-gi-cach-di-chuyen (nguồn khác mia.vn 150.000 – lấy mức cao)'),
    ('nha_trang', 'Tháp Trầm Hương', 'gia_ve', '0|miễn phí theo trang du lịch (tra web 11/2026): vinwonders.com/vi/wonderpedia/news/thap-tram-huong-nha-trang (tham quan bên ngoài miễn phí)'),
    ('ninh_binh', 'Hoa Lư Ninh Bình', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-ninh-binh'),
    ('ninh_binh', 'Khu bảo tồn thiên nhiên đất ngập nước Vân Long', 'gia_ve', '80000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-ninh-binh (cổng 20.000 + thuyền 60.000–100.000)'),
    ('ninh_binh', 'Trang An Scenic Landscap Complex', 'gia_ve', '300000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): baovanhoa.vn/du-lich/gia-ve-tham-quan-ninh-binh-dieu-chinh-cao-nhat-toi-300000-dong-215805.html (từ 1/1/2026, gồm thuyền)'),
    ('phan_thiet', 'Lâu đài Rượu Vang', 'gia_ve', '100000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnambooking.com …/blog-du-lich/lau-dai-ruou-vang-phan-thiet.html; momo.vn …/lau-dai-ruou-vang-mui-ne-106 (kèm 1 ly vang)'),
    ('tphcm', 'Đại Nam Văn Hiến', 'gia_ve', '100000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/gia-ve-khu-du-lich-dai-nam-binh-duong-16999 (miễn phí vé cổng đến hết 2026; vườn thú ~100.000)'),
    ('phu_quoc', 'Khu Du Lịch Suối Tranh', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): sunparadiseland.com …/cap-nhat-nhanh-thong-tin-gia-ve-suoi-tranh-phu-quoc-2026-25912 (đã gồm gửi xe)'),
    ('nha_trang', 'Khu Du Lịch Con Sẻ Tre', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/review-tho-dia-cam-nang-du-lich-con-se-tre-nha-trang-chi-tiet-nhat (vé cổng kèm lều, tắm nước ngọt; chưa gồm thuyền ra đảo)'),
    ('ha_long', 'Vinwonders Vũ Yên', 'gia_ve', '650000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/gia-ve-vinwonders-vu-yen (250.000–650.000 theo loại vé – lấy mức cao)'),
    ('vung_tau', 'Bạch Dinh', 'gia_ve', '5000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/tong-hop-chi-phi-di-tu-tuc-cho-cac-ban-tham-quan-tai-vung-tau-1696'),
    ('vung_tau', 'Hải Đăng', 'gia_ve', '0|miễn phí theo trang du lịch (tra web 11/2026): mia.vn/cam-nang-du-lich/tong-hop-chi-phi-di-tu-tuc-cho-cac-ban-tham-quan-tai-vung-tau-1696 (miễn phí vào cổng)'),
    ('vung_tau', 'Bảo Tàng Bà Rịa Vũng Tàu', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-ba-ria-vung-tau'),
    ('tay_nguyen', 'Thác Dray Sap', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kham-pha-tron-ven-cum-3-thac-dray-sap-dray-nur-gia-long-5412 (vé cụm Dray Sap – Gia Long)'),
    ('tay_nguyen', 'Thác Gia Long', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/kham-pha-tron-ven-cum-3-thac-dray-sap-dray-nur-gia-long-5412 (vé cụm Dray Sap – Gia Long)'),
    ('tay_nguyen', 'Bảo Tàng Thế Giới Cà Phê', 'gia_ve', '70000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/bao-tang-the-gioi-ca-phe-voi-khong-gian-doc-dao-noi-tay-nguyen-gio-long-5620'),
    ('quy_nhon', 'Tháp Bánh Ít', 'gia_ve', '15000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/thap-banh-it-net-dep-in-dam-dau-an-champa-co-giua-long-binh-dinh-11791'),
    ('tphcm', 'Bảo tàng Lịch sử Thành phố Hồ Chí Minh', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): greensm.com/vn-vi/news/bao-tang-lich-su-thanh-pho-ho-chi-minh'),
    ('phu_quoc', 'Di Tích Lịch Sử Nhà Tù Phú Quốc', 'gia_ve', '0|miễn phí theo trang du lịch (tra web 11/2026): junglebosstours.com/vi/kham-pha/blog-du-lich/nha-tu-phu-quoc; momo.vn/blog/nha-tu-phu-quoc-c101dt860 (miễn phí)'),
    ('sa_pa', 'Thác Cát Cát', 'gia_ve', '150000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): nguoiquansat.vn …/phat-hien-ngoi-lang-co-hon-150-nam-…-306579.html (thác nằm trong bản Cát Cát – vé bản 150.000; nguồn cũ hơn momo.vn 90.000)'),
    ('sa_pa', 'Dinh Hoàng A Tưởng', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamtourism.com/vi/huong-dan-toan-dien-ve-bac-ha-viet-nam-cho-dan-toc-va-trai-n (nguồn khác vinwonders 20.000)'),
    ('sa_pa', 'Thác Tình Yêu', 'gia_ve', '70000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinwonders.com/vi/wonderpedia/news/thac-tinh-yeu-sa-pa-lao-cai'),
    ('tay_bac', 'Nhà Tù Sơn La', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/huong-dan-tham-quan-nha-tu-son-la-tu-a-den-z.html'),
    ('ha_noi', 'Bảo tàng Hà Nội', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vinpearl.com/vi/tham-quan-bao-tang-ha-noi; thoibaotaichinhvietnam.vn/muc-thu-phi-2-di-tich-pho-co-ha-noi-va-bao-tang-ha-noi-tu-112025-166138.html (có nguồn ghi miễn phí – lấy mức có thu phí)'),
    ('ha_noi', 'Nhà Sàn Bác Hồ', 'gia_ve', '40000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/phu-chu-tich-ha-noi-17728 (vé khu Phủ Chủ tịch, mức ghi cho khách quốc tế)'),
    ('tay_nguyen', 'Bảo Tàng Đắk Lắk', 'gia_ve', '30000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/kham-pha-van-hoa-va-lich-su-cua-cac-dan-toc-tai-bao-tang-daklak.html'),
    ('ha_long', 'Vườn quốc gia Cát Bà', 'gia_ve', '160000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/cat-ba-national-park (cùng nguồn với điểm Cát Bà vùng cat_ba; vinpearl.com ghi 80.000)'),
    ('chau_doc', 'Vườn quốc gia Tràm Chim', 'gia_ve', '20000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mia.vn/cam-nang-du-lich/vuon-quoc-gia-tram-chim-dong-thap-muoi-thu-nho-mua-nuoc-noi-12162 (vé cổng, bảng 7/2023; thuyền thuê riêng)'),
    ('tphcm', 'Thác Giang Điền', 'gia_ve', '80000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): mytour.vn/vi/blog/bai-viet/kham-pha-khu-du-lich-thac-giang-dien-blog-klook.html (ngày thường)'),
    ('phan_thiet', 'Tháp Po Sah Inư', 'gia_ve', '15000|giá theo trang du lịch (tra web 11/2026, chưa phải bảng giá chính thức): vietnamairlines.com …/travel-guide/du-lich-phan-thiet; mia.vn …/thap-po-sah-inu-…-7278 (7.000–15.000)'),
    # --- NHOM sai theo ten
    ("ninh_binh", "Lam Kinh", "nhom", "Di tích lịch sử|khu di tích nhà Hậu Lê (Thanh Hoá), không phải quảng trường"),
]


def hv(a1, o1, a2, o2):
    a1, o1, a2, o2 = map(np.radians, (a1, o1, a2, o2))
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((a2 - a1) / 2) ** 2 + np.cos(a1) * np.cos(a2) * np.sin((o2 - o1) / 2) ** 2))


def chuan(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"\s+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d")).strip()


def main():
    d = pd.read_csv(F_DD, encoding="utf-8", dtype=str).fillna("")
    d["lat_f"], d["lon_f"] = d.lat.astype(float), d.lon.astype(float)
    d["gia"], d["phut_f"] = d.gia_ve.replace("", "0").astype(float), d.phut.astype(float)
    tc = d.muc_tin_cay.str.extract(r"theo loại \(([^)]*)\)", expand=False).fillna("")
    d["uoc_gia"], d["uoc_gio"] = tc.str.contains("giá"), tc.str.contains("giờ")
    d["uoc_phut"] = tc.str.contains("thời lượng")
    d["tay"] = d.index < N_RA_SOAT_TAY
    d["loai"] = d.ten.map(loai_ten)
    cp = pd.concat([pd.read_csv(os.path.join(GOC, "ung_dung", f), encoding="utf-8")
                    for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")]).drop_duplicates("vung").set_index("vung")
    d["km_ks"] = hv(d.lat_f, d.lon_f, d.vung.map(cp.khach_san_lat).astype(float), d.vung.map(cp.khach_san_lon).astype(float))

    # ---- gia chuan theo loai / nhom tu cac diem CO NGUON
    co = d[~d.uoc_gia]
    gia_loai, bang_gia = {}, []
    for ma, mau, mac_dinh, *_ in LOAI:
        if not mau:
            continue
        s = co[co.loai == ma].gia
        if ma in CO_PHI and len(s) >= 3:
            gia_loai[ma], nguon = float(s.median()), f"trung vị {len(s)} điểm có nguồn"
        elif mac_dinh is not None:
            gia_loai[ma], nguon = float(mac_dinh), ("miễn phí vào cửa (trung vị điểm có nguồn = 0 đ)"
                                                    if mac_dinh == 0 else "mức vé phổ biến")
        else:
            gia_loai[ma], nguon = None, "không đủ nguồn → theo nhóm"
        bang_gia.append((ma, len(s), gia_loai[ma], nguon))
    gia_nhom = co.groupby("nhom").gia.median().to_dict()

    sua = []                                                  # (vung, ten, truong, gia_tri, quy_tac, ly_do)

    def them(r, truong, gt, qt, ly):
        sua.append(dict(vung=r.vung, ten=r.ten, truong=truong, gia_tri=gt, quy_tac=qt, ly_do=ly, cu=r.get(truong, "")))

    # ---- 1. GIA VE
    for _, r in d[d.uoc_gia & ~d.tay].iterrows():
        g = gia_loai.get(r.loai) if r.loai else None
        if g is None:
            g, ly = gia_nhom.get(r.nhom, r.gia), f"trung vị giá có nguồn của nhóm “{r.nhom}”"
        else:
            ly = next(f"loại “{ma}” – {ng}" for ma, _, _, ng in bang_gia if ma == r.loai)
        if abs(g - r.gia) >= 1:
            them(r, "gia_ve", f"{g:.0f}", "gia_theo_loai", ly)
    # ---- 2. THOI LUONG / GIO (chi loai co gia tri rieng)
    tl = {ma: (ph, mo, dg) for ma, _, _, ph, mo, dg in LOAI}
    for _, r in d[~d.tay & (d.loai != "")].iterrows():
        ph, mo, dg = tl[r.loai]
        if ph and r.uoc_phut and abs(ph - r.phut_f) >= 1:
            them(r, "phut", str(ph), "thoi_luong_theo_loai", f"loại “{r.loai}” thường tham quan khoảng {ph} phút")
        if mo and r.uoc_gio and (r.mo, r.dong) != (mo, dg):
            them(r, "mo_dong", f"{mo}-{dg}", "gio_theo_loai",
                 "không gian mở, vào tự do" if r.loai != "cho_dem" else "chợ đêm họp buổi tối")
    # ---- 3. NHOM sai theo ten (chi truong hop chac chan)
    DUNG_NHOM = {"vuon_quoc_gia": "Thiên nhiên", "hang_dong": "Thiên nhiên", "bao_tang": "Bảo tàng & nghệ thuật",
                 "cho": "Chợ & mua sắm", "cho_dem": "Chợ & mua sắm", "tam_linh": "Đền, chùa & nhà thờ"}
    for _, r in d[~d.tay].iterrows():
        n = DUNG_NHOM.get(r.loai)
        if not n or r.nhom == n:
            continue
        if r.loai == "hang_dong" and re.search(r"chùa|đền", r.ten.lower()):
            continue                                          # dong / hang co chua (vd Động Hương Tích) -> giu
        if r.loai == "tam_linh" and r.nhom == "Di tích lịch sử":
            continue                                          # den / dinh la di tich lich su: ca hai deu dung
        them(r, "nhom", n, "nhom_theo_ten", f"tên bắt đầu bằng từ chỉ loại “{r.loai}”")
    # ---- 4. KHONG PHAI DIEM THAM QUAN (ap ca diem an: van hien khi nguoi dung tim theo ten)
    for _, r in d[~d.tay].iterrows():
        m = rac(r.ten)
        if m:
            them(r, "loai_bo", "1", "khong_phai_diem_tham_quan",
                 f"Không phải điểm tham quan ({TEN_RAC[m]}) – nguồn dữ liệu mở phân loại nhầm.")
    # ---- 4b. KHONG XAC MINH DUOC VI TRI (13/11/2026; quy tac dat TRUOC khi xem ket qua tra): diem AN (khong tu xep) chi co
    #      trong danh ba Overture, tra truc tuyen Wikidata + Nominatim (xac_minh_truc_tuyen.py --con-lai) KHONG thay hoac khop
    #      ten nhung cach > 2 km, va KHONG co tour / anh nao -> bo khoi danh muc (khong hien ca khi tim). Diem co tour / anh
    #      giu, kem nhan "chua xac minh vi tri"; diem tu xep khong xac nhan -> khong tu xep (truong "an").
    f_cl = os.path.join(GOC, "data_vn", "toan_quoc", "xac_minh_truc_tuyen_con_lai.csv")
    if os.path.exists(f_cl):
        cl = pd.read_csv(f_cl, encoding="utf-8-sig", dtype=str).fillna("")
        tx = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "xac_minh_toan_bo.csv"), encoding="utf-8-sig",
                         usecols=["vung", "ten", "tu_xep"], dtype=str)
        tx = dict(zip(zip(tx.vung, tx.ten), tx.tu_xep))
        for x in cl[cl.ket_qua != "xac_nhan"].itertuples():
            m = d[(d.vung == x.vung) & (d.ten == x.ten)]
            if not len(m):
                continue
            bc = float(x.so_tour or 0) + float(x.so_anh or 0)
            kq = "không tìm thấy" if x.ket_qua == "khong_thay" else "chỉ khớp tên ở nơi cách > 2 km"
            if (x.vung, x.ten) in KIEM_TAY_VI_TRI:
                continue
            # tu xep = theo DANH MUC GOC (truoc sua) HOAC theo xac_minh_toan_bo.csv. Chi dung xac_minh_toan_bo.csv thi vong lap:
            # file nay sinh SAU khi da ap sua (diem da an -> tu_xep 0) nen chay lai lam mat co "an" (sua 13/11/2026)
            tu_xep_goc = (str(m.iloc[0].get("an", "")) not in ("1", "1.0")
                          and (x.vung, x.ten) not in {(v_, t_) for v_, t_, f_, _ in THU_CONG if f_ == "an"})
            if tx.get((x.vung, x.ten)) == "1" or tu_xep_goc:
                them(m.iloc[0], "an", "1", "xac_minh_vi_tri", f"Chưa xác minh vị trí: tra Wikidata / OpenStreetMap {kq} "
                     "(xac_minh_truc_tuyen_con_lai.csv) – không tự xếp vào lịch, vẫn tìm và thêm được.")
            elif bc == 0:
                them(m.iloc[0], "loai_bo", "1", "xac_minh_vi_tri", f"Không xác minh được vị trí: chỉ có trong danh bạ "
                     f"Overture, tra Wikidata / OpenStreetMap {kq}, không có tour / ảnh nào – bỏ khỏi danh mục.")
    # ---- 5. THU CONG
    for vung, ten, truong, gt in THU_CONG:
        m = d[(d.vung == vung) & (d.ten.map(lambda x: unicodedata.normalize('NFC', x)) == unicodedata.normalize('NFC', ten))]
        assert len(m), (vung, ten)
        r = m.iloc[0]
        if truong == "loai_bo":
            them(r, "loai_bo", "1", "thu_cong", gt)
        elif truong == "lat_lon":
            xy, bc = gt.split("|", 1)
            a, o = map(float, xy.split(";"))
            km = float(hv(r.lat_f, r.lon_f, a, o))
            ly = WD.format(q=bc, km=km) if bc.startswith("Q") else bc + f" (lệch {km:.1f} km)"
            them(r, "lat_lon", xy, "thu_cong", ly)
        else:
            gia_tri, ly = gt.split("|", 1)
            them(r, truong, gia_tri, "thu_cong", ly)
    s = pd.DataFrame(sua)
    # mot dong (vung, ten, truong) duy nhat: thu cong de len quy tac
    s["_uu"] = (s.quy_tac == "thu_cong").astype(int)
    s = s.sort_values("_uu").drop_duplicates(["vung", "ten", "truong"], keep="last").drop(columns="_uu")
    s = s.sort_values(["vung", "ten", "truong"])
    s[["vung", "ten", "truong", "gia_tri", "quy_tac", "ly_do"]].to_csv(F_RA, index=False, encoding="utf-8")

    # ---------------------------------------------------------------- KIEM TRA CON LAI (khong tu sua, dua vao bao cao)
    wd = json.load(open(os.path.join(GOC, "data_vn", "toan_quoc", "_wikidata_vn_cache.json"), encoding="utf-8"))
    sp = {q: (a, o) for q, a, o, _ in wd["sparql"]}
    dd = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "dia_diem_day_du.csv"), encoding="utf-8-sig",
                     usecols=["ma_dd", "ten", "wikidata", "latitude", "longitude"])
    dd = dd[dd.wikidata.isin(sp)].copy()
    dd["lech"] = hv(dd.latitude, dd.longitude, dd.wikidata.map(lambda q: sp[q][0]), dd.wikidata.map(lambda q: sp[q][1]))
    lech = dd[dd.lech > 3].sort_values("lech", ascending=False)
    da_sua = set(zip(s.ten, s.truong))
    xa = d[(d.km_ks > 60) & (d.an != "1")]
    # trung lap gan nhau (< 300 m, ten giong >= 0,8) trong cung vung, ca hai deu hien
    hien = d[d.an != "1"].reset_index()
    trung = []
    for v, g in hien.groupby("vung"):
        a = g.to_dict("records")
        for i in range(len(a)):
            for j in range(i + 1, len(a)):
                if hv(a[i]["lat_f"], a[i]["lon_f"], a[j]["lat_f"], a[j]["lon_f"]) < 0.3 and \
                        SequenceMatcher(None, chuan(a[i]["ten"]), chuan(a[j]["ten"])).ratio() >= 0.8:
                    trung.append((v, a[i]["ten"], a[j]["ten"]))

    # ---------------------------------------------------------------- BAO CAO
    bo = d[~d.tay]
    gia_moi = bo.gia.copy()
    for x in s[s.truong == "gia_ve"].itertuples():
        gia_moi[(bo.vung == x.vung) & (bo.ten == x.ten)] = float(x.gia_tri)
    L = ["# Rà soát dữ liệu địa điểm toàn quốc (11/2026)", "",
         f"Tạo bởi `xu_ly/ra_soat_du_lieu_toan_quoc.py`. Danh mục: {len(d)} điểm / {d.vung.nunique()} vùng "
         f"({(d.an != '1').sum()} điểm tự xếp, {(d.an == '1').sum()} điểm ẩn chỉ thêm khi người dùng tìm). "
         f"156 điểm rà soát tay (Đà Nẵng – Hội An – Huế) giữ nguyên. Sửa ghi ở `ung_dung/sua_du_lieu_toan_quoc.csv` "
         f"({len(s)} dòng), áp khi nạp bộ lập lịch – dữ liệu gốc không đổi.", "",
         "## Vì sao rà soát", "",
         "Ca thử ở Phong Nha: lịch *không AI* xếp **Hang Sơn Đoòng** như một điểm 90 phút, vé 250.000 đ, cách khách sạn "
         "1,8 km – thực tế là tour thám hiểm 4 ngày (~70 triệu đồng), toạ độ lệch 17 km. Kiểm tra toàn quốc cho thấy đây "
         "là lỗi hệ thống của bước ước lượng, không phải lỗi đơn lẻ.", "",
         "## Số lượng sửa theo quy tắc", "", "| Trường | Quy tắc | Số dòng |", "|---|---|---|"]
    for (t, q), n in s.groupby(["truong", "quy_tac"]).size().items():
        L.append(f"| {t} | {q} | {n} |")
    L += ["", "## 1. Giá vé ước lượng", "",
          f"{int(bo.uoc_gia.sum())}/{len(bo)} điểm toàn quốc có giá vé **ước lượng**. Cách cũ: P75 giá có nguồn cùng nhóm "
          "→ mọi cho / chùa / bãi biển bị gán vé. Cách mới: trung vị giá **có nguồn** cùng *loại* (từ khoá đầu tên, n ≥ 3), "
          "loại vào tự do = 0 đ, còn lại trung vị nhóm.", "",
          "| Loại (từ khoá đầu tên) | Điểm có nguồn | Giá dùng (đ) | Căn cứ |", "|---|---|---|---|"]
    for ma, n, g, ng in bang_gia:
        L.append(f"| {ma} | {n} | {'' if g is None else f'{g:,.0f}'.replace(',', '.')} | {ng} |")
    L += ["", "| Nhóm | Giá ước lượng TB cũ | Giá ước lượng TB mới | Trung vị giá có nguồn |", "|---|---|---|---|"]
    for n_, g in bo[bo.uoc_gia].groupby("nhom"):
        L.append(f"| {n_} | {g.gia.mean():,.0f} | {gia_moi[g.index].mean():,.0f} | {gia_nhom.get(n_, 0):,.0f} |"
                 .replace(",", "."))
    L += ["", "Giá mới là **vé vào cửa**; phí đò, cáp treo, xe điện, gửi xe (nếu có) ghi trong lưu ý của điểm.", "",
          "## 2. Sửa thủ công (có bằng chứng)", "", "| Vùng | Điểm | Sửa | Lý do / bằng chứng |", "|---|---|---|---|"]
    for x in s[s.quy_tac == "thu_cong"].itertuples():
        gt = "loại khỏi gợi ý" if x.truong == "loai_bo" else f"{x.truong} → {x.gia_tri}"
        L.append(f"| {x.vung} | {x.ten} | {gt} | {x.ly_do} |")
    kp = s[s.quy_tac == "khong_phai_diem_tham_quan"]
    L += ["", f"## 3. Không phải điểm tham quan ({len(kp)} điểm, loại khỏi gợi ý và tìm kiếm)", "",
          "Nguồn mở (Overture) gán nhóm “Di tích lịch sử” / “Thiên nhiên” cho tin bất động sản, quảng cáo kèm số điện "
          "thoại, cửa hàng, phòng khám, bến xe, khu nghỉ. Lọc theo mẫu tên (danh sách mẫu trong mã nguồn); "
          f"{int(d[(d.an != '1') & d.ten.map(lambda t: bool(rac(t)))].shape[0])} điểm trong số này đang được TỰ XẾP vào lịch.", ""]
    L += [f"- {x.vung}: {x.ten}" for x in kp.itertuples()]
    L += ["", "## 4. Đã kiểm tra, KHÔNG sửa (cần người xác minh thêm)", "",
          f"**Toạ độ lệch Wikidata > 3 km** ({len(lech)} điểm; đối chiếu {len(dd)} điểm có mã Wikidata). Phần lớn là "
          "vật thể lớn (vịnh, hồ, vườn quốc gia) – Wikidata ghi một điểm đại diện, lệch là bình thường:", ""]
    for x in lech.itertuples():
        L.append(f"- {x.ten} ({x.wikidata}): lệch {x.lech:.1f} km" + (" – **đã sửa**" if (x.ten, "lat_lon") in da_sua else ""))
    L += ["", f"**Điểm tự xếp cách khách sạn trung tâm vùng > 60 km** ({len(xa)}): giữ vì là nơi có thật, bộ lập lịch "
          "đã tính thời gian đi đường; " + ", ".join(f"{x.ten} ({x.vung}, {x.km_ks:.0f} km)" +
                                                     (" – đã xử lý" if any(x.ten == t for t, _ in da_sua) else "")
                                                     for x in xa.itertuples()) + ".", "",
          f"**Cặp điểm hiện gần nhau (< 300 m) và tên giống nhau** ({len(trung)}): "
          + ("; ".join(f"{v}: {a} / {b}" for v, a, b in trung) or "không có") + ".", "",
          "## Giới hạn", "",
          "- Giá theo loại vẫn là ước lượng (ghi rõ trong ứng dụng); chỉ 156 điểm được đối chiếu web từng điểm.",
          "- Kiểm tra toạ độ chỉ áp được cho điểm có mã Wikidata; điểm khác chỉ được kiểm tra khoảng cách tới vùng.",
          "- Danh sách tour nhiều ngày lập thủ công theo tên đã biết; có thể còn sót."]
    open(F_BC, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(s.groupby(["truong", "quy_tac"]).size())
    print("ghi", F_RA, len(s), "dong;", F_BC)
    print("lech wikidata:", len(lech), " xa >60km:", len(xa), " trung gan:", trung)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""Lap BAO_CAO.md cho dot kiem tra gia 12/2026 tu phan_loai (ket_qua/*.json) + thay_doi.csv + da_ghi.csv."""
import collections
import csv
import os
import sys

RA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RA)
import phan_loai as P  # noqa: E402

ds = P.phan_loai()
dem = collections.Counter(kl for _, kl, _ in ds)
td = list(csv.DictReader(open(os.path.join(RA, "thay_doi.csv"), encoding="utf-8-sig")))
doi = [x for x in td if x["gia_cu"] != x["gia_moi"]]
ghi = list(csv.DictReader(open(os.path.join(RA, "da_ghi.csv"), encoding="utf-8-sig"))) if os.path.exists(
    os.path.join(RA, "da_ghi.csv")) else []


def t(x):
    return f"{int(float(x)):,}".replace(",", ".") + " đ"


R = ["# Kiểm tra giá vé toàn bộ 840 điểm (02/12/2026)", "",
     "Phạm vi: mọi điểm tham quan app đang dùng (840 điểm, 32 vùng). Tra bằng công cụ tìm web của trợ lý lập trình "
     "(không dùng hạn mức Tavily của app); ghi vào app như quản trị viên sửa giá (bảng `sua_dia_diem` trong "
     "`tai_khoan.db`), không sửa CSV của quy trình dữ liệu.", "",
     "## Kết quả", "",
     "| Kết luận | Số điểm | Ghi vào app |", "|---|---|---|",
     f"| Giá đúng, có nguồn (giữ, thêm nguồn + ngày) | {dem['giu']} | có |",
     f"| Đổi giá theo nguồn | {dem['doi']} | có |",
     f"| Miễn phí, có nguồn | {dem['mien_phi']} | có |",
     f"| Không bán vé riêng – đã gồm trong vé điểm khác | {dem['trong_ve']} | có (0 đ) |",
     f"| Không bán vé – không gian công cộng / nơi thờ tự, **xác định theo loại điểm, không tra web** | {dem['cong_cong']} | có (0 đ) |",
     f"| Đã có nguồn kiểm tra 10–11/2026 hoặc đã kiểm tay “không bán vé” – không tra lại | {dem['giu_san']} | không |",
     f"| Chưa thấy thông tin thu phí – hạ giá ước lượng (không nguồn) về 0 đ theo duyệt của người dùng (6 điểm núi + 17 điểm khác), hoặc giữ 0 đ sẵn có (8 điểm tự nhiên) | {dem['chua_thay_phi']} | có (0 đ, vẫn ghi “chưa có nguồn”) |",
     f"| Chưa tìm được nguồn đáng tin – giữ nguyên giá cũ | {dem['khong_ro']} | không |",
     f"| **Tổng** | {sum(dem.values())} | {len(ghi) or len(td)} dòng |", "",
     "Trạng thái nguồn giá (trang Quản trị → Giá vé cần kiểm tra): chưa có nguồn 630 → 31, có nguồn quá hạn 52 → 0, "
     "có nguồn còn hạn 113 → 222, không bán vé 45 → 587 (sau các đợt bổ sung 02/12/2026; 31 điểm còn “chưa có nguồn” đều 0 đ: 30 điểm chưa thấy thông tin thu phí + vịnh Bái Tử Long). Không còn điểm nào có giá > 0 mà chưa có nguồn.", "",
     f"## {len(doi)} điểm đổi giá", "",
     "| Vùng | Điểm | Giá cũ | Giá mới | Lý do / nguồn |", "|---|---|---|---|---|"]
for x in sorted(doi, key=lambda x: (x["vung"], x["ten_hien_thi"])):
    R.append(f"| {x['vung']} | {x['ten_hien_thi']} | {t(x['gia_cu'])} | {t(x['gia_moi'])} | "
             f"{x['ly_do'].replace('Kiểm tra giá 2026-12-02: ', '').replace('|', '/')} |")
R += ["", f"## {dem['khong_ro']} điểm chưa rõ – cần kiểm tra tay", "",
      "Giữ nguyên giá đang có trong app. Phần lớn là điểm nhỏ không có bảng giá trên web, khu du lịch tư nhân, giá theo "
      "tour / thuyền, hoặc các nguồn ghi khác nhau.", "", "| Vùng | Điểm | Giá đang có | Ghi chú |", "|---|---|---|---|"]
for r, kl, x in ds:
    if kl == "khong_ro":
        R.append(f"| {r['vung']} | {r['ten_hien_thi']} | {t(r['gia_ve'])} | {(x or {}).get('ghi', '')} |")
R += ["", "## Lưu ý", "",
      "- Nguồn chính thức: Nghị quyết 55/2025/NQ-HĐND TP Huế (luatvietnam.vn), trang Dinh Độc Lập (dinhdoclap.gov.vn), "
      "cổng du lịch Đà Nẵng (danangfantasticity.com), báo Nhân Dân / SGGP / CafeF. Phần còn lại là trang du lịch "
      "(Vinpearl, MIA.vn, Sun Paradise Land, Vietnamtourism…) – có trang là đại lý bán vé, lý do sửa giá ghi rõ tên trang.",
      "- Điểm phố cổ Hội An tính 24.000 đ/điểm như các điểm phố cổ đã đối chiếu trước đó (120.000 đ khách quốc tế / 5 "
      "điểm); khách Việt trả 80.000 đ / 5 điểm.",
      f"- “Không bán vé” theo loại điểm ({dem['cong_cong']} điểm: chợ, phố, cầu, quảng trường, bãi biển, sông hồ, đảo tự nhiên, đền chùa "
      "nhà thờ…) không phải kết quả tra web; đã rà tay danh sách từng vùng và loại ra các nơi có bán vé (Thảo Cầm Viên, "
      "Đầm Sen, Bitexco, Sun World Hạ Long, Vườn hoa Đà Lạt, Cầu kính Rồng Mây, vịnh Lan Hạ…).",
      "", "## Hoàn tác", "",
      "- Sao lưu ngay trước khi ghi: `ung_dung/du_lieu_app/sao_luu/tai_khoan_20261202_105842_truoc_kiem_tra_gia.db` (đợt đầu) `tai_khoan_20261202_110806_truoc_kiem_tra_gia.db`, `tai_khoan_20261202_145329_...`, `tai_khoan_20261202_145559_...` và các bản `..._truoc_kiem_tra_gia.db` sau đó (mỗi đợt bổ sung một bản).",
      "- Núi Yên Tử: Nghị quyết 101/2026/NQ-HĐND Quảng Ninh miễn phí tham quan danh thắng Yên Tử 2026–2028; 350.000 đ trong app là cáp treo khứ hồi 2 tuyến nên giữ nguyên.",
      "- Huỷ toàn bộ: `python results/kiem_tra_gia_12_2026/hoan_tac.py --chac_chan` (id sửa trong `da_ghi.csv`; đợt đầu 1–577, các đợt bổ sung 578 trở đi); "
      "hoặc huỷ từng dòng ở Quản trị → Địa điểm.",
      "- Tệp: `danh_sach.csv` (840 điểm trước khi sửa), `ket_qua/*.json` (kết luận + nguồn từng vùng), `tong_hop.csv`, "
      "`thay_doi.csv`, `da_ghi.csv`."]
open(os.path.join(RA, "BAO_CAO.md"), "w", encoding="utf-8").write("\n".join(R) + "\n")
print("ok", len(R))

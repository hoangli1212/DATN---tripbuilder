# -*- coding: utf-8 -*-
"""
DANH DAU GIA VE CAN KIEM TRA LAI (chay dinh ky, vd moi thang - Task Scheduler / cron). KHONG tu sua gia.

  python xu_ly/kiem_tra_gia_cu.py                  -> results/gia_can_kiem_tra.md (gia uoc luong / qua han / gia mua het han)
  python xu_ly/kiem_tra_gia_cu.py --tai-lai [--toi-da 40]
        + tai lai TRANG NGUON (URL da ghi trong du lieu) cua cac diem co gia > 0, so tap so dang gia voi lan truoc
          (ung_dung/du_lieu_app/van_tay_trang_gia.json): trang doi / gia dang luu khong con tren trang -> danh dau.
          Chi gui URL cong khai, tuan tu, nghi 2 s giua cac lan tai.
  --han-ngay 180   so ngay toi da tu lan kiem tra gan nhat

Doc (chi doc) tai_khoan.db (bien TAI_KHOAN_DB) de lay chinh sua gia + bang gia mua cua quan tri vien.
"""
import argparse
import datetime as dt
import json
import os
import sqlite3
import sys
import time

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.chdir(os.path.join(GOC, "ung_dung"))
import gia_ve_mua as G  # noqa: E402

F_VAN_TAY = os.path.join(GOC, "ung_dung", "du_lieu_app", "van_tay_trang_gia.json")
F_RA = os.path.join(GOC, "results", "gia_can_kiem_tra.md")
DB = os.environ.get("TAI_KHOAN_DB") or os.path.join(GOC, "ung_dung", "du_lieu_app", "tai_khoan.db")


def doc_quan_tri():
    sua, gm = {}, {}
    if not os.path.exists(DB):
        return sua, gm
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    bang = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if "sua_dia_diem" in bang:
        for r in c.execute("SELECT vung, ten, t FROM sua_dia_diem WHERE con_hieu_luc = 1 AND truong = 'gia_ve'"):
            sua[(r["vung"], r["ten"])] = dt.date.fromisoformat(r["t"][:10])
    if "gia_mua" in bang:
        for r in c.execute("SELECT * FROM gia_mua WHERE con_hieu_luc = 1"):
            gm.setdefault((r["vung"], r["ten"]), []).append(dict(r))
    c.close()
    return sua, gm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tai-lai", action="store_true")
    ap.add_argument("--toi-da", type=int, default=40)
    ap.add_argument("--han-ngay", type=int, default=G.HAN_NGAY)
    a = ap.parse_args()
    os.environ.setdefault("MO_RONG", "1")
    import lap_lich_vn as L
    b = L.BoLapLichVN()
    sua, gm = doc_quan_tri()
    ds = G.ds_can_kiem_tra(b, a.han_ngay, sua_gia=sua, gia_mua=gm)
    dem = {}
    for x in ds:
        dem[x["trang_thai"]] = dem.get(x["trang_thai"], 0) + 1
    hn = dt.date.today()
    R = ["# Giá vé cần kiểm tra lại", "",
         f"Tạo bởi `xu_ly/kiem_tra_gia_cu.py` ngày {hn.isoformat()} (hạn {a.han_ngay} ngày). Chỉ đánh dấu – sửa giá ở trang "
         "Quản trị → 💰 Giá vé (giá cơ bản hoặc giá theo mùa có nguồn).", "",
         "| Trạng thái | Số điểm |", "|---|---|"]
    for k, t in (("chua_co_nguon", "Giá chưa có nguồn (ước lượng)"), ("qua_han", "Có nguồn, quá hạn kiểm tra"),
                 ("con_han", "Có nguồn, còn hạn"), ("khong_ban_ve", "Không bán vé (kiểm tay theo loại điểm)")):
        R.append(f"| {t} | {dem.get(k, 0)} |")
    R.append(f"| Có bảng giá theo mùa đã hết hạn | {sum(x['gia_mua_het_han'] for x in ds)} |")
    R.append(f"| *trong đó giá ước lượng > 0 đ (ảnh hưởng chi phí lịch)* | "
             f"{sum(x['trang_thai'] == 'chua_co_nguon' and x['gia_ve'] > 0 for x in ds)} |")
    R += ["", "## 40 điểm ưu tiên kiểm tra", "",
          "Thứ tự: giá theo mùa hết hạn → giá ước lượng > 0 đ → có nguồn nhưng quá hạn → giá 0 đ ước lượng; trong mỗi nhóm "
          "điểm phổ biến (nhiều tour / ảnh) trước.", "",
          "| Điểm | Vùng | Giá hiện tại | Kiểm tra gần nhất | Trạng thái |", "|---|---|---|---|---|"]
    for x in [x for x in ds if G.muc_uu_tien(x) <= 4][:40]:
        R.append(f"| {x['ten']} | {x['vung']} | {x['gia_ve']:,.0f} đ | {x['ngay_kiem_tra'] or '–'} | {x['trang_thai']}"
                 f"{' + giá mùa hết hạn' if x['gia_mua_het_han'] else ''} |".replace(",", "."))

    if a.tai_lai:
        van_tay = json.load(open(F_VAN_TAY, encoding="utf-8")) if os.path.exists(F_VAN_TAY) else {}
        can = [x for x in ds if x["gia_ve"] > 0 and x["trang_thai"] in ("qua_han", "con_han") and x["nguon"].startswith("http")]
        can.sort(key=lambda x: van_tay.get(f"{x['vung']}|{x['ten']}", {}).get("t", ""))      # lau chua tai truoc
        R += ["", f"## Tải lại trang nguồn ({min(a.toi_da, len(can))}/{len(can)} điểm, lâu chưa tải trước)", "",
              "| Điểm | Kết luận | Giá đang lưu còn trên trang | Số giá mới xuất hiện |", "|---|---|---|---|"]
        for x in can[:a.toi_da]:
            url = x["nguon"].split(" ; ")[0].split()[0]
            kh = f"{x['vung']}|{x['ten']}"
            try:
                kq = G.so_sanh_trang(G.tai_trang(url), x["gia_ve"], van_tay.get(kh))
            except Exception as e:                                   # noqa: BLE001 - trang loi -> ghi lai, di tiep
                R.append(f"| {x['ten']} | không tải được ({type(e).__name__}) | – | – |")
                continue
            van_tay[kh] = dict(dau=kq["dau"], so_gia=kq["so_gia"], url=url, t=dt.datetime.now().isoformat(timespec="seconds"))
            con = {True: "có", False: "**không**", None: "–"}[kq["con_gia"]]
            R.append(f"| {x['ten']} | {kq['ket_luan']} | {con} | "
                     f"{', '.join(f'{g:,}'.replace(',', '.') for g in kq['so_moi']) or '–'} |")
            time.sleep(2)
        os.makedirs(os.path.dirname(F_VAN_TAY), exist_ok=True)
        json.dump(van_tay, open(F_VAN_TAY, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        R += ["", "`trang_doi` = tập số dạng giá trên trang khác lần trước; giá đang lưu “không” còn trên trang = nên xem "
              "lại ngay. Lần đầu chỉ lưu dấu vân tay (`lan_dau`)."]
    open(F_RA, "w", encoding="utf-8").write("\n".join(R) + "\n")
    print("\n".join(R[:14]))
    print("->", F_RA)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
KIEM TRA GIA 12/2026 - buoc 3: ghi ket qua vao app nhu QUAN TRI VIEN SUA GIA (bang sua_dia_diem trong tai_khoan.db,
truong gia_ve) - luu gia cu + nhan tin cay cu (huy duoc tung dong o Quan tri -> Dia diem, hoac chay hoan_tac.py).
Khong sua tep CSV cua quy trinh du lieu. App ap cac dong nay moi lan khoi dong (hoac bam "Nap lai" o trang quan tri).

  python ap_dung.py          -> CHAY THU: chi ghi thay_doi.csv (moi dong se ghi) + in tom tat
  python ap_dung.py --ghi    -> sao luu tai_khoan.db (sao_luu/..._truoc_kiem_tra_gia.db) roi ghi; luu id vao da_ghi.csv

Ket luan -> gia + ly do:
  giu / doi   gia theo nguon (ly do: nguon, ngay, duong link -> app thay nguon cua diem bang link nay)
  mien_phi    0 d, theo nguon
  cong_cong   0 d, "không bán vé" - khong gian cong cong / noi tho tu, XAC DINH THEO LOAI DIEM (khong tra web)
  trong_ve    0 d, "không bán vé riêng – đã gồm trong vé <diem cha>"
  giu_san / khong_ro -> khong ghi (giu nguyen)
"""
import csv
import json
import os
import sys

RA = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(os.path.dirname(RA))
sys.path.insert(0, RA)
sys.path.insert(0, os.path.join(GOC, "web", "backend"))
import phan_loai as P  # noqa: E402

NGAY = "2026-12-02"
ID_QT = 1
LY_DO_TOI_DA = 300


def tien(x):
    return f"{int(x):,}".replace(",", ".") + " đ"


def ly_do_va_gia(r, kl, x):
    """-> (gia moi, ly do) | None (khong ghi)."""
    x = x or {}
    ng = x.get("_nguon") or {}
    url = x.get("url") or ng.get("url", "")
    ghi = x.get("ghi", "")
    if kl in ("giu", "doi"):
        phan = [ng.get("ten") or "theo nguồn trên web"]
        if x.get("tre") not in (None, ""):
            phan.append(f"trẻ em {tien(x['tre'])}" if x["tre"] else "trẻ em miễn phí")
        if ghi:
            phan.append(ghi)
        if kl == "doi" or int(float(r["gia_ve"])) != int(x["gia"]):
            phan.append(f"giá cũ {tien(float(r['gia_ve']))}")
        gia = int(x["gia"])
    elif kl == "mien_phi":
        phan, gia = ["miễn phí", ng.get("ten", "")] + ([ghi] if ghi else []), 0
    elif kl == "cong_cong":
        phan, gia = [f"không bán vé – {ghi or 'không gian công cộng / nơi thờ tự'} (xác định theo loại điểm)"], 0
    elif kl == "trong_ve":
        phan, gia = [f"không bán vé riêng – đã gồm trong {x['cha']}"], 0
    elif kl == "chua_thay_phi":                             # nguoi dung duyet: ha uoc luong khong nguon ve 0 d
        cu = int(float(r["gia_ve"] or 0))                   # diem da 0 d san -> chi ghi nhan da tra, giu 0 d
        sau = f"hạ ước lượng {tien(cu)} về 0 đ theo duyệt của người dùng {NGAY}" if cu else "giữ 0 đ"
        phan, gia = [f"chưa thấy thông tin thu phí (đã tra web 12/2026) – {sau}"] + ([ghi] if ghi else []), 0
    else:
        return None
    dau = f"Kiểm tra giá {NGAY}: "
    than = "; ".join(p for p in phan if p)
    duoi = f" – {url}" if url else ""
    con = LY_DO_TOI_DA - len(dau) - len(duoi)
    if len(than) > con:
        than = than[:con - 1].rstrip(" ,;") + "…"
    return gia, dau + than + duoi


def ke_hoach():
    ds = []
    for r, kl, x in P.phan_loai():
        k = ly_do_va_gia(r, kl, x)
        if k is None:
            continue
        gia, ly_do = k
        if not 0 <= gia <= 50_000_000:
            raise SystemExit(f"gia ngoai khoang: {r['ten']} {gia}")
        cu = {"gia_ve": float(r["gia_ve"] or 0), "muc_tin_cay": r["muc_tin_cay"]}
        if "http" in ly_do:
            cu["nguon"] = r["nguon"]
        ds.append(dict(vung=r["vung"], ten=r["ten"], ten_hien_thi=r["ten_hien_thi"], ket_luan=kl,
                       gia_cu=int(float(r["gia_ve"] or 0)), gia_moi=gia, ly_do=ly_do, gia_tri_cu=cu))
    return ds


def main():
    ds = ke_hoach()
    with open(os.path.join(RA, "thay_doi.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["vung", "ten", "ten_hien_thi", "ket_luan", "gia_cu", "gia_moi", "ly_do"])
        for d in ds:
            w.writerow([d[k] for k in ("vung", "ten", "ten_hien_thi", "ket_luan", "gia_cu", "gia_moi", "ly_do")])
    import collections
    print("se ghi:", len(ds), dict(collections.Counter(d["ket_luan"] for d in ds)))
    doi = [d for d in ds if d["gia_cu"] != d["gia_moi"]]
    print("doi gia:", len(doi))
    for d in doi:
        print(f"  {d['vung']:15} {d['ten_hien_thi'][:38]:38} {d['gia_cu']:>9,} -> {d['gia_moi']:>9,}  {d['ket_luan']}")
    import tai_khoan as tk
    # chi ghi diem CHUA co dong sua gia dang hieu luc giong het (gia + ly do) -> chay lai sau khi bo sung khong ghi trung
    co = {(s["vung"], s["ten"]): (s["gia_tri"], s["ly_do"]) for s in tk.ds_sua_hieu_luc() if s["truong"] == "gia_ve"}
    moi = [d for d in ds if co.get((d["vung"], d["ten"])) != (str(d["gia_moi"]), d["ly_do"])]
    print(f"\ncan ghi moi / thay: {len(moi)} (da co dong giong het: {len(ds) - len(moi)})")
    for d in moi[:60]:
        print(f"  + {d['vung']:15} {d['ten_hien_thi'][:38]:38} {d['gia_cu']:>9,} -> {d['gia_moi']:>9,}  {d['ket_luan']}")
    if "--ghi" not in sys.argv:
        print("\nCHAY THU - chua ghi gi. Xem thay_doi.csv; ghi that: python ap_dung.py --ghi")
        return
    if not moi:
        print("khong co gi de ghi")
        return
    ten_sl = tk.sao_luu(ID_QT, "truoc_kiem_tra_gia")
    print("da sao luu:", ten_sl)
    da = []
    for d in moi:
        i = tk.qt_them_sua(ID_QT, d["vung"], d["ten"], "gia_ve", str(d["gia_moi"]), d["gia_tri_cu"], d["ly_do"])
        da.append((i, d["vung"], d["ten"], d["gia_cu"], d["gia_moi"]))
    f_da = os.path.join(RA, "da_ghi.csv")
    moi_tep = not os.path.exists(f_da)
    with open(f_da, "a", encoding="utf-8-sig" if moi_tep else "utf-8", newline="") as f:
        w = csv.writer(f)
        if moi_tep:
            w.writerow(["id_sua", "vung", "ten", "gia_cu", "gia_moi"])
        w.writerows(da)
    print(f"da ghi {len(da)} dong sua_dia_diem (id {da[0][0]}..{da[-1][0]}); sao luu truoc khi ghi: {ten_sl}")


if __name__ == "__main__":
    main()

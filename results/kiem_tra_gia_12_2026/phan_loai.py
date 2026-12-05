# -*- coding: utf-8 -*-
"""
KIEM TRA GIA 12/2026 - buoc 2: gop danh_sach.csv voi ket qua tra cuu (ket_qua/<vung>.json) + QUY TAC MAC DINH:
  - trang thai 'con_han' (co nguon, kiem tra <= 180 ngay) / 'khong_ban_ve' va khong co trong ket qua -> giu, khong ghi
  - gia 0 d, nhom cho / pho - quang truong - cong trinh / den chua - nha tho, hoac ten la khong gian cong cong (bien,
    bai, song, ho, dam, pha, con, vinh, deo, mui, cau, pho...) -> 'cong_cong' (khong ban ve - xac dinh THEO LOAI DIEM,
    khong tra web)
  - con lai -> 'chua_quyet' (can tra)
CHAY: python phan_loai.py <vung>      -> in cac diem chua quyet cua vung
      python phan_loai.py --tat_ca    -> tom tat moi vung + ghi tong_hop.csv
"""
import csv
import json
import os
import re
import sys
import unicodedata

RA = os.path.dirname(os.path.abspath(__file__))
NHOM_CONG_CONG = {"Chợ & mua sắm", "Quảng trường, phố & công trình", "Đền, chùa & nhà thờ"}
# ten khong gian cong cong (khong dau, chu thuong) - CHI xet khi gia dang la 0 d
TEN_CONG_CONG = re.compile(
    r"^(bai |bai tam|bien |song |ho |dam |pha |con |vinh |deo |mui |cau |pho |duong |quang truong|nha tho|chua |den |"
    r"cho |ben |cang |hai dang|thap chuong|cong vien (?!nuoc)|vuon hoa|cot co|dao )|"
    r"(bai bien|cong vien (?!nuoc|giai tri|chu de)|ho tay|song |bo ke|pho di bo|cho dem)")
# ten cho thay CO THE thu phi -> luon can tra (du nhom / ten trung quy tac cong cong)
TEN_CO_PHI = re.compile(r"vuon quoc gia|khu du lich|khu bao ton|sinh thai|^hang |^dong |thac |cap treo|cong vien nuoc|"
                        r"bao tang|vinwonders|sun world|sunworld|vinpearl|safari|thuy cung|thuy san|show|nha hat|"
                        r"lang |thap ba|thap cham|khu di tich|di tich|resort|ca phe|farm|trang trai|dai noi")


def kd(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def doc_ds():
    with open(os.path.join(RA, "danh_sach.csv"), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def doc_kq(vung):
    p = os.path.join(RA, "ket_qua", f"{vung}.json")
    if not os.path.exists(p):
        return {"nguon": {}, "ds": []}
    return json.load(open(p, encoding="utf-8"))


def quyet(r, kq_ten):
    """-> (kl, muc ket qua | None)."""
    x = kq_ten.get(r["ten"]) or kq_ten.get(r["ten_hien_thi"])
    if x:
        return x["kl"], x
    if r["trang_thai"] in ("con_han", "khong_ban_ve"):
        return "giu_san", None
    t = kd(r["ten_hien_thi"])
    if int(float(r["gia_ve"] or 0)) == 0 and not TEN_CO_PHI.search(t) and (
            r["nhom"] in NHOM_CONG_CONG or TEN_CONG_CONG.search(t)):
        return "cong_cong", None
    return "chua_quyet", None


def phan_loai(vung=None):
    ds = doc_ds()
    ra = []
    for v in sorted({r["vung"] for r in ds}):
        if vung and v != vung:
            continue
        kq = doc_kq(v)
        kq_ten = {x["ten"]: dict(x, _nguon=kq.get("nguon", {}).get(x.get("n"))) for x in kq["ds"]}
        da_dung = set()
        for r in ds:
            if r["vung"] != v:
                continue
            kl, x = quyet(r, kq_ten)
            if x:
                da_dung.add(x["ten"])
            ra.append((r, kl, x))
        la = set(kq_ten) - da_dung
        if la:
            print(f"!! {v}: ten trong ket qua KHONG khop danh sach: {sorted(la)}")
    return ra


if __name__ == "__main__":
    tat_ca = "--tat_ca" in sys.argv
    vung = None if tat_ca else (sys.argv[1] if len(sys.argv) > 1 else None)
    ra = phan_loai(vung)
    if tat_ca:
        import collections
        dem = collections.defaultdict(collections.Counter)
        for r, kl, _ in ra:
            dem[r["vung"]][kl] += 1
        tong = collections.Counter()
        for v, c in sorted(dem.items()):
            tong.update(c)
            print(f"{v:16} " + "  ".join(f"{k}={n}" for k, n in sorted(c.items())))
        print("TONG", dict(tong))
        with open(os.path.join(RA, "tong_hop.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["vung", "ten", "ten_hien_thi", "nhom", "gia_cu", "trang_thai_cu", "ket_luan", "gia_moi", "gia_tre",
                        "nguon_url", "ngay_nguon", "ghi_chu"])
            for r, kl, x in ra:
                x = x or {}
                ng = x.get("_nguon") or {}
                w.writerow([r["vung"], r["ten"], r["ten_hien_thi"], r["nhom"], r["gia_ve"], r["trang_thai"], kl,
                            x.get("gia", ""), x.get("tre", ""), x.get("url") or ng.get("url", ""),
                            x.get("ngay") or ng.get("ngay", ""), x.get("ghi") or x.get("cha") or ng.get("ten", "")])
    else:
        for r, kl, x in ra:
            if kl == "chua_quyet":
                print(f"{r['ten_hien_thi']} | {r['nhom']} | {r['gia_ve']} | {r['trang_thai']} | {r['ngay_kiem_tra']} | "
                      f"{r['nguon'][:70]}")
        import collections
        print(collections.Counter(kl for _, kl, _ in ra))

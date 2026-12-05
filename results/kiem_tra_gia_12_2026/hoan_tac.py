# -*- coding: utf-8 -*-
"""HOAN TAC dot kiem tra gia 12/2026: huy (con_hieu_luc = 0) moi dong sua_dia_diem trong da_ghi.csv - giong bam "Huy"
tung dong o trang quan tri; co ghi nhat ky quan tri. Khoi dong lai app (hoac "Nap lai") de ap.
CHAY: python hoan_tac.py --chac_chan"""
import csv
import os
import sys

RA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(RA)), "web", "backend"))

if __name__ == "__main__":
    if "--chac_chan" not in sys.argv:
        raise SystemExit("Them --chac_chan de huy toan bo cac dong da ghi trong da_ghi.csv")
    import tai_khoan as tk
    n = 0
    for r in csv.DictReader(open(os.path.join(RA, "da_ghi.csv"), encoding="utf-8-sig")):
        try:
            tk.qt_huy_sua(1, int(r["id_sua"]))
            n += 1
        except tk.LoiTaiKhoan:
            pass                                             # da huy truoc do
    print("da huy", n, "dong")

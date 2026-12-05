# -*- coding: utf-8 -*-
"""
QUA DAC SAN MANG VE (03/12/2026). Bang data_vn/toan_quoc/dac_san_qua.csv (vung, ten, mo_ta, gia, mua_o, nguon):
mon qua dac san theo vung + noi mua + gia tham khao, moi dong co nguon (bai cam nang du lich). Gia la tham khao
theo bai viet, KHONG phai gia niem yet - giao dien ghi ro.
"""
import csv
import os

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(GOC, "data_vn", "toan_quoc", "dac_san_qua.csv")
_C = {}


def bang():
    if "b" not in _C:
        try:
            with open(F, encoding="utf-8-sig", newline="") as f:
                _C["b"] = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f) if r.get("vung")]
        except FileNotFoundError:
            _C["b"] = []
    return _C["b"]


def theo_vung(vung_ds, toi_da_moi_vung=3):
    """vung_ds: ma vung theo thu tu chuyen (co the lap) -> [dict(vung, mon=[...])], moi vung 1 lan."""
    out, da = [], set()
    for v in vung_ds:
        if not v or v in da:
            continue
        da.add(v)
        mon = [dict(ten=r["ten"], mo_ta=r["mo_ta"], gia=r["gia"] or None, mua_o=r["mua_o"], nguon=r["nguon"])
               for r in bang() if r["vung"] == v][:toi_da_moi_vung]
        if mon:
            out.append(dict(vung=v, mon=mon))
    return out

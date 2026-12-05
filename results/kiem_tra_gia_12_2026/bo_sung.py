# -*- coding: utf-8 -*-
"""Cap nhat ket luan cho cac diem (thuong la 'khong_ro') vao ket_qua/<vung>.json.
CHAY: python bo_sung.py <tep.json>   - tep: list {vung, ten, kl, gia?, tre?, url?, ngay?, nguon?, ghi?, cha?}
(nguon = mo ta nguon ngan; ghi vao muc 'nguon' rieng cua dong)."""
import json
import os
import sys

RA = os.path.dirname(os.path.abspath(__file__))

if __name__ == "__main__":
    ds = json.load(open(sys.argv[1], encoding="utf-8"))
    theo_vung = {}
    for x in ds:
        theo_vung.setdefault(x.pop("vung"), []).append(x)
    for v, moi in theo_vung.items():
        p = os.path.join(RA, "ket_qua", f"{v}.json")
        d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"vung": v, "nguon": {}, "ds": []}
        for x in moi:
            if x.get("url"):
                k = f"bs_{len(d['nguon'])}"
                d["nguon"][k] = {"url": x.pop("url"), "ngay": x.pop("ngay", ""), "ten": x.pop("nguon", "")}
                x["n"] = k
            d["ds"] = [y for y in d["ds"] if y["ten"] != x["ten"]] + [x]
        json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(v, len(moi))

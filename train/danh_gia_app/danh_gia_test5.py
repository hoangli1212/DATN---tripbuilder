# -*- coding: utf-8 -*-
"""BAO CAO MOT LAN tren TEST5 (du_lieu_train/hieu_cau/cau_doc_lap_chatbot_test5.json, gan nhan SAU khi dong bang ban sua
'ho so / ho boi' - md5 so_thich_v2_dong_bang_4.md5): bo hieu cau cu / v2 ban TEST4 (so_thich_v2_ban_test4.py, dung md5
so_thich_v2_dong_bang_3) / v2 hien tai. Cach do giong danh_gia_so_thich_v2.py (dung = tap so thich trung khop; bia = cau khong co so
thich ma doan ra; bootstrap ghep cap theo cau). -> results/so_thich_test5.md"""
import json
import os
import sys

import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.chdir(os.path.join(GOC, "ung_dung"))
import hieu_cau_ml as H  # noqa: E402
from so_thich_v2 import HieuSoThich  # noqa: E402

import types  # noqa: E402

st_cu = types.ModuleType("st_cu")            # ban cu doc du lieu theo vi tri tep -> gia lap nam trong ung_dung/
st_cu.__file__ = os.path.join(GOC, "ung_dung", "so_thich_v2.py")
exec(compile(open(os.path.join(GOC, "train", "danh_gia_app", "so_thich_v2_ban_test4.py"), encoding="utf-8").read(),
             "so_thich_v2_ban_test4.py", "exec"), st_cu.__dict__)
ds = json.load(open(os.path.join(GOC, "du_lieu_train", "hieu_cau", "cau_doc_lap_chatbot_test5.json"), encoding="utf-8"))["cau"]
h = H.nap()
moi, cu = HieuSoThich(), st_cu.HieuSoThich()
vang = [set(x["so_thich"]) for x in ds]
ra = {"Bộ hiểu câu cũ (hieu_cau_ml)": [], "v2 bản TEST4": [], "v2 sửa “hồ sơ / hồ bơi” (hiện tại)": []}
for x in ds:
    y = h.hieu(x["cau"])
    ra["Bộ hiểu câu cũ (hieu_cau_ml)"].append(set(y.so_thich))
    ra["v2 bản TEST4"].append(set(cu.hieu_ket_hop(x["cau"], y)["so_thich"]))
    ra["v2 sửa “hồ sơ / hồ bơi” (hiện tại)"].append(set(moi.hieu_ket_hop(x["cau"], y)["so_thich"]))
rng = np.random.default_rng(0)
co = [i for i, g in enumerate(vang) if g]
khong = [i for i, g in enumerate(vang) if not g]
goc = np.array([p == g for p, g in zip(ra["v2 bản TEST4"], vang)], float)
f = lambda v: f"{v:.3f}".replace(".", ",")  # noqa: E731
L = ["# Hiểu sở thích – TEST5 (120 câu chatbot mới, báo cáo một lần)", "",
     "Tạo bởi `train/danh_gia_app/danh_gia_test5.py`. TEST5 lấy mẫu (`lay_mau_test5.py`, seed 2030, loại câu đợt 1–4) và gán "
     "nhãn (`gan_nhan_cau_doc_lap_test5.py`, md5 `nhan_test5.md5`) **sau khi** đóng băng bản sửa “hồ sơ / hồ bơi” "
     f"(`so_thich_v2_dong_bang_4.md5`) và **trước khi** chạy mô hình; {len(co)} câu có sở thích, {len(khong)} câu không. "
     "Bản sửa được làm sau khi xem lỗi TEST4 – số trên TEST4 của nó không dùng để báo cáo.", "",
     "| Cách | Đúng hoàn toàn | Đúng ở câu có sở thích | Tỉ lệ bịa (câu không có sở thích) | Chênh đúng so với v2 bản TEST4 [KTC 95 %] |",
     "|---|---|---|---|---|"]
for ten, p in ra.items():
    d = np.array([a == b for a, b in zip(p, vang)], float)
    bs = [(d - goc)[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    chenh = "–" if ten == "v2 bản TEST4" else \
        (f"{(d - goc).mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")).replace(".", ",").replace("-", "−")
    L.append(f"| {ten} | {f(d.mean())} | {f(np.mean([d[i] for i in co]))} | "
             f"{f(np.mean([bool(p[i]) for i in khong]))} | {chenh} |")
L += ["", "## Câu bản hiện tại còn sai", ""]
for i, x in enumerate(ds):
    p = ra["v2 sửa “hồ sơ / hồ bơi” (hiện tại)"][i]
    if p != vang[i]:
        L.append(f"- “{x['cau'][:140]}” → {sorted(p) or '–'} (nhãn: {sorted(vang[i]) or '–'})")
open(os.path.join(GOC, "results", "so_thich_test5.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))

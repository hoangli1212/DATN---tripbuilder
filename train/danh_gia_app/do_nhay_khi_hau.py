# -*- coding: utf-8 -*-
"""
DO NHAY CAC NGUONG KHI HAU TU DAT (11/2026): P_MUA_THAM_CHIEU (mua lon / mua bao), TMAX_TAM_BIEN (bien "nuoc lanh"),
TMAX_VUNG_NUI (vung nui cao - web/backend/dich_vu.py). Moi nguong doi 1 muc thap / cao, giu nguong khac:
  - so cap (vung, thang) bi danh dau; vung nao doi nhan;
  - cai gia NDCG@10 tren tap C cua mo hinh goi y vung khi xep tang "mua bao mien Trung" (nhu xep_tang_khi_hau.py);
  - top 3 vung "hop tam bien" thang 11, 12, 1, 6.
CHAY (tu tripbuilder): python train/danh_gia_app/do_nhay_khi_hau.py -> results/do_nhay_khi_hau.md
"""
import os
import sys

import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "train", "huong1_hanh_vi"))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.chdir(os.path.join(GOC, "ung_dung"))
import lightgbm as lgb  # noqa: E402
import train_goi_y_vung as G  # noqa: E402
import lap_lich_vn as L  # noqa: E402

b = L.BoLapLichVN()
ung = list(b.cp.index)
vg, kh, dd, ev = G.nap()
V = vg.ten_vung.tolist()
app = [a if isinstance(a, str) and a else m for a, m in zip(vg.vung_app, vg.ma_vung)]
S = G.dac_trung_tinh(vg, kh, dd)
ev["tap"] = ev.nguoi.map(G.tap_cua_nguoi(ev))
Xc, yc, gc, mc = G.mau(ev[ev.tap == "C"], G.ThongKe(ev[ev.tap == "A"], V), S, V)
s = lgb.Booster(model_file=G.MODEL).predict(Xc)
n = len(V)
ndcg = lambda r: np.where(r <= 10, 1 / np.log2(r + 1), 0)  # noqa: E731


def ndcg_tang(khoa):
    dg = {(v, t): b.danh_gia_thang(v, t) for v in ung for t in range(1, 13)}
    r_, r0 = [], []
    for i, thang in enumerate(mc.thang):
        sc, y = s[i * n:(i + 1) * n], yc[i * n:(i + 1) * n]
        tang = np.array([1 if app[j] in ung and dg[(app[j], int(thang))][khoa] else 0 for j in range(n)])
        d = int(np.argmax(y))
        r0.append(int((sc > sc[d]).sum()) + 1)
        r_.append(int(((tang < tang[d]) | ((tang == tang[d]) & (sc > sc[d]))).sum()) + 1)
    return ndcg(np.array(r_)).mean() - ndcg(np.array(r0)).mean(), dg


def top_bien(dg, t):
    return [v for v in ung if dg[(v, t)]["bien"] == "tot"]


def tmax_nam(v):
    return np.mean([b.khi_hau(v, m)["tmax"] for m in range(1, 13)])


def vung_nui(nguong):
    return sorted(v for v in ung if tmax_nam(v) <= nguong
                  and sum(1 for k in b.dia_diem_vung(v) if b.the_cua(k) == "bien") < 2)


f = lambda x: f"{x:+.3f}".replace(".", ",").replace("-", "−")  # noqa: E731
md = ["# Độ nhạy các ngưỡng khí hậu tự đặt", "",
      "Tạo bởi `train/danh_gia_app/do_nhay_khi_hau.py`. Mỗi ngưỡng đổi một mức thấp / cao, giữ các ngưỡng khác ở giá trị "
      "ứng dụng. Cái giá NDCG@10: xếp tầng “mưa bão miền Trung” so với mô hình gợi ý vùng, tập C (`xep_tang_khi_hau.md`).", "",
      "## P_MUA_THAM_CHIEU (mưa lớn / mưa bão: tỷ lệ số ngày mưa to ≥ 20 mm)", "",
      "| Ngưỡng | (vùng, tháng) mưa lớn | (vùng, tháng) mưa bão miền Trung | Chênh NDCG@10 | Vùng hợp tắm biển T11 |",
      "|---|---|---|---|---|"]
goc_p = L.P_MUA_THAM_CHIEU
for p in (0.10, 0.15, 0.20):
    L.P_MUA_THAM_CHIEU = p
    d, dg = ndcg_tang("bao")
    md.append(f"| {p:.2f}{' (ứng dụng)' if p == goc_p else ''} | {sum(x['mua'] for x in dg.values())} | "
              f"{sum(x['bao'] for x in dg.values())} | {f(d)} | {', '.join(top_bien(dg, 11))} |")
L.P_MUA_THAM_CHIEU = goc_p
md += ["", "## TMAX_TAM_BIEN (biển “nước lạnh” nếu trưa TB tháng thấp hơn)", "",
       "| Ngưỡng | (vùng, tháng) biển tốt | Vùng hợp tắm biển T11 | T12 | T1 | T6 |", "|---|---|---|---|---|---|"]
goc_t = L.TMAX_TAM_BIEN
for t in (26.0, 27.0, 28.0):
    L.TMAX_TAM_BIEN = t
    dg = {(v, m): b.danh_gia_thang(v, m) for v in ung for m in range(1, 13)}
    md.append(f"| {t:.0f} °C{' (ứng dụng)' if t == goc_t else ''} | {sum(x['bien'] == 'tot' for x in dg.values())} | "
              + " | ".join(", ".join(top_bien(dg, m)) for m in (11, 12, 1, 6)) + " |")
L.TMAX_TAM_BIEN = goc_t
md += ["", "## TMAX_VUNG_NUI (vùng núi cao: trưa TB năm ≤ ngưỡng, không phải vùng biển)", "",
       "| Ngưỡng | Vùng núi cao |", "|---|---|"]
for t in (25.0, 25.7, 26.5):
    md.append(f"| {t} °C{' (ứng dụng)' if t == 25.7 else ''} | {', '.join(vung_nui(t))} |")
md += ["", "Nhiệt độ trưa TB năm quanh ngưỡng: " + ", ".join(f"{v} {tmax_nam(v):.1f}" for v in sorted(ung, key=tmax_nam)
                                                       if 24 <= tmax_nam(v) <= 28) + ".", ""]
open(os.path.join(GOC, "results", "do_nhay_khi_hau.md"), "w", encoding="utf-8").write("\n".join(md))
print("\n".join(md))

# -*- coding: utf-8 -*-
"""
CAI GIA CUA XEP TANG KHI HAU trong goi y vung theo thang (web/backend/dich_vu.py: xep_theo_thang, them 11/2026).

Ung dung khong con xep vung THUAN theo mo hinh LightGBM (train/huong1_hanh_vi/train_goi_y_vung.py): vung dang MUA MUA BAO
thang do (lap_lich_vn.danh_gia_thang: muc_mua >= 0,5) bi day xuong sau cac vung khac (giu thu tu mo hinh trong cung tang).
Luat nay CO CHU Y lam lech khoi "nhieu du khach chon" (khach TripAdvisor van di Da Nang thang 11) -> do lai tren CUNG mau
tap C cua mo hinh (lua chon that, chia theo nguoi 60/20/20 seed 42, thong ke tu A) xem mat bao nhieu NDCG@10 / Hit@5,
va bao nhieu lua chon that roi vao vung mua bao.

CHAY (tu thu muc tripbuilder):  python train/danh_gia_app/xep_tang_khi_hau.py   -> results/xep_tang_khi_hau.md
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
from lap_lich_vn import BoLapLichVN  # noqa: E402

vg, kh, dd, ev = G.nap()
V = vg.ten_vung.tolist()
app = [a if isinstance(a, str) and a else m for a, m in zip(vg.vung_app, vg.ma_vung)]
S = G.dac_trung_tinh(vg, kh, dd)
tap = G.tap_cua_nguoi(ev)
ev["tap"] = ev.nguoi.map(tap)
tk = G.ThongKe(ev[ev.tap == "A"], V)
Xc, yc, gc, mc = G.mau(ev[ev.tap == "C"], tk, S, V)
m = lgb.Booster(model_file=G.MODEL)
s = m.predict(Xc)
b = BoLapLichVN()
ung = set(b.cp.index)
dg = {(v, t): b.danh_gia_thang(v, t) for v in ung for t in range(1, 13)}
QUY_TAC = [("Mô hình LightGBM (như `goi_y_vung.md`)", None),
           ("+ xếp tầng theo mùa mưa TƯƠNG ĐỐI (muc_mua ≥ 0,5 – bản đầu, đã bỏ)", "mua_mua"),
           ("+ xếp tầng theo MƯA LỚN ≥ 15 % số ngày (mọi vùng)", "mua"),
           ("+ xếp tầng chỉ MƯA BÃO miền Trung tháng 9–12 (ứng dụng, khi không nêu sở thích)", "bao")]
n = len(V)
ndcg = lambda r: np.where(r <= 10, 1 / np.log2(r + 1), 0)  # noqa: E731
rng = np.random.default_rng(0)
f = lambda x: f"{x:.3f}".replace(".", ",")  # noqa: E731
fs = lambda x: f"{x:+.3f}".replace(".", ",").replace("-", "−")  # noqa: E731
R, ROI = {}, {}
for ten, khoa in QUY_TAC:
    r_, roi = [], []
    for i, thang in enumerate(mc.thang):
        sc, y = s[i * n:(i + 1) * n], yc[i * n:(i + 1) * n]
        tang = np.array([1 if khoa and app[j] in ung and dg[(app[j], int(thang))][khoa] else 0 for j in range(n)])
        dich = int(np.argmax(y))
        r_.append(int(((tang < tang[dich]) | ((tang == tang[dich]) & (sc > sc[dich]))).sum()) + 1)
        roi.append(bool(tang[dich]))
    R[ten], ROI[ten] = np.array(r_), np.mean(roi)
L = ["# Cái giá của xếp tầng khí hậu trong gợi ý vùng theo tháng", "",
     "Tạo bởi `train/danh_gia_app/xep_tang_khi_hau.py`. Ứng dụng (`web/backend/dich_vu.py: xep_theo_thang`, 11/2026) đẩy "
     "vùng đang mưa nhiều trong tháng (`lap_lich_vn.danh_gia_thang`, khí hậu ERA5 2015–2024) xuống sau, giữ thứ tự mô hình "
     "trong cùng tầng. Đo trên **cùng mẫu tập C** của mô hình gợi ý vùng (lựa chọn thật của du khách, "
     f"{len(mc)} lần chọn), trường hợp không nêu sở thích. NDCG đo *giống lựa chọn của du khách*, không đo *chuyến đi có "
     "gặp mưa bão hay không* – đây là cái giá phải trả, không phải thước đo lợi ích.", "",
     "| Cách xếp | NDCG@10 | Hit@5 | MRR | Chênh NDCG@10 so với mô hình [KTC 95 %] | % lựa chọn thật bị đẩy xuống |",
     "|---|---|---|---|---|---|"]
goc = ndcg(R[QUY_TAC[0][0]])
for ten, khoa in QUY_TAC:
    r_ = R[ten]
    d = ndcg(r_) - goc
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    L.append(f"| {ten} | {f(ndcg(r_).mean())} | {f((r_ <= 5).mean())} | {f((1 / r_).mean())} | "
             + ("–" if khoa is None else f"{fs(d.mean())} [{fs(lo)}; {fs(hi)}]") + f" | {ROI[ten]:.1%} |".replace(".", ","))
L += ["", "**Đọc kết quả:** bản đầu dùng mức mưa *tương đối* của từng vùng nên cả mùa mưa rào miền Nam (8–12 % số ngày "
      "mưa to) cũng bị đẩy xuống. Ngưỡng *tuyệt đối* ≥ 15 % số ngày mưa to (≈ ≥ 4–5 ngày/tháng; quy ước đặt trước khi đo) "
      "vẫn đẩy cả Hà Nội, Sa Pa mùa hè – nơi du khách vẫn đi bình thường. **Ứng dụng chọn theo rủi ro an toàn:** khi người "
      "dùng không nêu sở thích chỉ đẩy xuống **mùa mưa bão – lũ miền Trung (tháng 9–12)**; khi người dùng thích biển thì "
      "xếp theo điều kiện tắm biển (biển tốt → nước lạnh / mưa rào → vùng không có biển → biển đang mưa lớn). Các vùng bị "
      "đẩy xuống vẫn hiện, có nhãn ⚠. Lựa chọn quy tắc dựa trên ý nghĩa (rủi ro), không tối ưu trên tập C.", ""]
open(os.path.join(GOC, "results", "xep_tang_khi_hau.md"), "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L))

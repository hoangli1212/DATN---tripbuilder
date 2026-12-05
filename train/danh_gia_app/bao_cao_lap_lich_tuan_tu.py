# -*- coding: utf-8 -*-
"""
BAO CAO LAP LICH TUAN TU (cham diem dong, lap_lich_vn.BoLapLichVN.lap_ngay / diem_dong) o MUC CA UNG DUNG.

  --chon : doc luoi tren B (results/danh_gia_toan_quoc_app_B_tuan_tu_*.csv), in cau hinh tot nhat theo giong_tour
           (QUY TAC DAT TRUOC: chi bat neu TB giong_tour tren B hon cau hinh hien tai 'tuan_tu_goc').
  (mac dinh): them bang C (results/danh_gia_toan_quoc_app_C_tuan_tu.csv: day_du, dong, bo_hanh_vi, chi_pho_bien),
           bootstrap ghep cap theo yeu cau (vung x so ngay x so thich), 2.000 lan -> results/lap_lich_tuan_tu.md
CHAY (tu thu muc tripbuilder):  python train/danh_gia_app/bao_cao_lap_lich_tuan_tu.py [--chon]
"""
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KQ = os.path.join(GOC, "results")
CS = ["giong_tour", "phu_phai_di", "diem_ngay", "km_giua_diem", "ngay_it_diem", "giay"]
KHOA = ["vung", "so_ngay", "so_thich"]
TEN = {"day_du": "Hiện tại (điểm tĩnh)", "dong": "Chấm điểm động", "bo_hanh_vi": "Bỏ mô hình hành vi",
       "chi_pho_bien": "Chỉ phổ biến + luật"}


def luoi_B():
    rows = []
    for f in sorted(glob.glob(os.path.join(KQ, "danh_gia_toan_quoc_app_B_tuan_tu_*.csv"))):
        d = pd.read_csv(f, encoding="utf-8-sig")
        nhan = re.search(r"_B_(tuan_tu_.*)\.csv", f).group(1)
        rows.append(dict(nhan=nhan, vong=int(d.vong.iat[0]), lam=float(d.lam.iat[0]), n=len(d),
                         **d[CS].mean().round(4).to_dict()))
    return pd.DataFrame(rows).sort_values("giong_tour", ascending=False)


def chenh(a, b, cot, rng):
    x = a.set_index(KHOA)[[cot]].join(b.set_index(KHOA)[[cot]], rsuffix="_b", how="inner")
    d = (x[cot] - x[cot + "_b"]).to_numpy()
    bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")


def md_bang(df):
    f = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)
    return "\n".join(["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)] +
                     ["| " + " | ".join(f(v) for v in r) + " |" for r in df.itertuples(index=False)])


def main():
    L = luoi_B()
    goc_B = L[L.nhan == "tuan_tu_goc"].giong_tour.iat[0]
    dong_B = L[L.nhan != "tuan_tu_goc"].iloc[0]
    print(L.to_string(index=False))
    print(f"\nTot nhat tren B: vong {dong_B.vong}, lam {dong_B.lam} (giong tour {dong_B.giong_tour:.4f} so voi hien tai "
          f"{goc_B:.4f}) -> {'BAT' if dong_B.giong_tour > goc_B else 'GIU TAT'}")
    if "--chon" in sys.argv:
        return
    C = pd.read_csv(os.path.join(KQ, "danh_gia_toan_quoc_app_C_tuan_tu.csv"), encoding="utf-8-sig")
    rng = np.random.default_rng(0)
    g = {ch: x for ch, x in C.groupby("cau_hinh")}
    tb = C.groupby("cau_hinh")[CS].mean().reindex([c for c in TEN if c in g])
    bang = pd.DataFrame({"Cấu hình": [TEN[c] for c in tb.index], "Giống tour": tb.giong_tour, "Phủ phải đi": tb.phu_phai_di,
                         "Điểm/ngày": tb.diem_ngay, "Km giữa điểm/ngày": tb.km_giua_diem,
                         "Ngày ≤ 1 điểm": tb.ngay_it_diem, "Giây/lịch": tb.giay})
    so_sanh = []
    for a, b in (("dong", "day_du"), ("dong", "chi_pho_bien"), ("day_du", "chi_pho_bien"), ("bo_hanh_vi", "day_du")):
        if a in g and b in g:
            so_sanh.append(dict(so_sanh=f"{TEN[a]} − {TEN[b]}", giong_tour=chenh(g[a], g[b], "giong_tour", rng),
                                phu_phai_di=chenh(g[a], g[b], "phu_phai_di", rng),
                                km_giua_diem=chenh(g[a], g[b], "km_giua_diem", rng)))
    S = pd.DataFrame(so_sanh)
    md = ["# Lập lịch tuần tự (chấm điểm động) ở mức cả ứng dụng – toàn quốc", "",
          "**Cách làm** (`ung_dung/lap_lich_vn.py`: `lap_ngay`, `diem_dong`): giải 1 ngày như cũ (OR-Tools, mọi ràng buộc giờ, "
          "km, ngân sách, an toàn), rồi **chấm lại** điểm mô hình hành vi theo ngữ cảnh lịch vừa lập – điểm ở vị trí j dùng "
          "tiền tố j điểm trước nó, điểm chưa chọn được chấm là \"điểm tiếp theo\" sau cả lịch – trộn với điểm tĩnh theo λ, "
          "**giải lại**; lặp tối đa T vòng (dừng khi lịch không đổi).", "",
          "**Đánh giá** (`train/danh_gia_app/danh_gia_toan_quoc_app.py`): như `danh_gia_toan_quoc_app.md` – lịch 2 và 3 ngày, "
          "3 kiểu sở thích, tháng 6, so với ngày tour thật. Chọn (T, λ) trên **B** (học từ A), **báo cáo một lần trên C** "
          "(học từ A+B). Quy tắc đặt trước: chỉ bật nếu giống tour trên B hơn cấu hình hiện tại.", "",
          "## Lưới trên B", "", md_bang(L.rename(columns={"nhan": "nhãn"})), "",
          f"Chọn: **T = {dong_B.vong}, λ = {dong_B.lam}** (giống tour B {dong_B.giong_tour:.3f} so với hiện tại {goc_B:.3f}).", "",
          f"## Kết quả trên C ({len(g['day_du'])} lịch mỗi cấu hình)", "", md_bang(bang), "",
          "## Chênh lệch ghép cặp trên C (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0)", "",
          md_bang(S.rename(columns={"so_sanh": "So sánh", "giong_tour": "Giống tour", "phu_phai_di": "Phủ phải đi",
                                    "km_giua_diem": "Km giữa điểm"})), ""]
    open(os.path.join(KQ, "lap_lich_tuan_tu.md"), "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()

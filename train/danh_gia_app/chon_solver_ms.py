# -*- coding: utf-8 -*-
"""
CHON GIOI HAN THOI GIAN BO GIAI / NGAY (11/2026) - toc do lap lich trong UNG DUNG (che do thoi gian, khong tat dinh).

Bang chung cu (results/toi_uu_bo_giai.md): GLS cho CUNG loi giai o 500 / 1000 / 1500 / 3000 ms -> co the thua thoi gian,
nhung chua thu duoi 500 ms. Lich mac dinh (chia_lai) ~4,6 giay / lich 3 ngay, chu yeu la 500 ms / lan giai.

QUY TAC DAT TRUOC (ghi truoc khi chay):
  1. Tap B (hoc tu A), 108 yeu cau, chien luoc mac dinh chia_lai, CHAY TUAN TU (khong song song) de do giay that.
  2. Muc: 500 (moc), 500 lan 2 (do nhieu nen), 350, 250, 150 ms.
  3. Hop le neu so voi 500: thuong_tong TB giam <= 0,005 VA can duoi KTC 95 % bootstrap ghep cap >= -0,02 VA ty le lich
     giong het >= (ty le 500 vs 500 lan 2) - 0,05 VA giong_tour / phu_phai_di khong giam qua 0,005.
  4. Chon muc NHO NHAT hop le; khong muc nao hop le -> giu 500. Kiem lai tren C mot lan (muc chon vs 500).
CHAY (tu tripbuilder): python train/danh_gia_app/chon_solver_ms.py --b | --chon | --c | --bao-cao
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KQ = os.path.join(GOC, "results")
PY = sys.executable
MUC = {"ms500": 500, "ms500_lan2": 500, "ms350": 350, "ms250": 250, "ms150": 150}
KHOA = ["vung", "so_ngay", "so_thich"]


def f_kq(tap, ten):
    return os.path.join(KQ, f"danh_gia_toan_quoc_app_{tap}_sm_{ten}.csv")


def chay(tap, ds):
    env = dict(os.environ, SO_LOI_GIAI="0", MO_RONG="0", PYTHONIOENCODING="utf-8")
    for ten in ds:                                        # TUAN TU: giay do duoc khong bi tranh CPU
        if os.path.exists(f_kq(tap, ten)):
            continue
        env["SOLVER_MS_GIAO"] = str(min(250, MUC[ten]))
        subprocess.run([PY, os.path.join(GOC, "train", "danh_gia_app", "danh_gia_toan_quoc_app.py"), "--tap", tap,
                        "--nhan", f"sm_{ten}", "--chien_luoc", "chia_lai", "--solver_ms", str(MUC[ten])],
                       cwd=os.path.join(GOC, "ung_dung"), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       check=True)
        print("xong", tap, ten, flush=True)


def ci(d, rng):
    bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
    return np.percentile(bs, [2.5, 97.5])


def so(tap, ten, moc="ms500"):
    a = pd.read_csv(f_kq(tap, moc), encoding="utf-8-sig").set_index(KHOA)
    b = pd.read_csv(f_kq(tap, ten), encoding="utf-8-sig").set_index(KHOA)
    x = a.join(b, rsuffix="_b", how="inner")
    rng = np.random.default_rng(0)
    d = (x.thuong_tong_b - x.thuong_tong).to_numpy()
    lo, hi = ci(d, rng)
    out = dict(muc=ten, n=len(x), thuong=float(x.thuong_tong_b.mean()), d_thuong=float(d.mean()), d_lo=lo, d_hi=hi,
               giong_het=float((x.chu_ky_b == x.chu_ky).mean()))
    for c in ("giong_tour", "phu_phai_di", "diem_ngay", "km_tong"):
        dd = (x[c + "_b"] - x[c]).to_numpy()
        l_, h_ = ci(dd, rng)
        out[c] = float(x[c + "_b"].mean())
        out["d_" + c] = f"{dd.mean():+.3f} [{l_:+.3f}; {h_:+.3f}]" + ("*" if l_ > 0 or h_ < 0 else "")
    out["giay"] = float(x.giay_b.mean())
    return out


def chon():
    L = pd.DataFrame([so("B", t) for t in MUC if os.path.exists(f_kq("B", t))])
    nen = float(L.loc[L.muc == "ms500_lan2", "giong_het"].iloc[0])
    m = L[L.muc == "ms500"].iloc[0]
    hop = L[(L.muc != "ms500_lan2") & (L.d_thuong >= -0.005) & (L.d_lo >= -0.02) & (L.giong_het >= nen - 0.05) &
            (L.giong_tour >= m.giong_tour - 0.005) & (L.phu_phai_di >= m.phu_phai_di - 0.005)]
    tot = hop.sort_values("giay").iloc[0] if len(hop) else m
    tot_ms = MUC[tot.muc]
    print(L.drop(columns=["d_lo", "d_hi"]).to_string(index=False))
    print(f"\nnen 500 vs 500: giong het {nen:.3f}\nhop le: {list(hop.muc)}\nchon: {tot.muc} ({tot_ms} ms)")
    return L, nen, list(hop.muc), tot.muc


def bao_cao():
    L, nen, hop, tot = chon()
    fm = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    md = ["# Giới hạn thời gian bộ giải / ngày – chọn trên B, kiểm trên C", "",
          "Tạo bởi `train/danh_gia_app/chon_solver_ms.py` (quy tắc đặt trước trong docstring). Chế độ ứng dụng (giới hạn "
          "thời gian, không tất định), chiến lược mặc định chia_lai, chạy tuần tự. `giong_het` = tỷ lệ yêu cầu ra lịch "
          "giống hệt mốc 500 ms; `ms500_lan2` = chạy lại 500 ms (nhiễu nền).", "", "## Tập B", "",
          "| " + " | ".join(L.columns) + " |", "|" + "---|" * len(L.columns)]
    for r in L.itertuples(index=False):
        md.append("| " + " | ".join(fm(v) for v in r) + " |")
    md += ["", f"Nhiễu nền 500 vs 500: giống hệt {nen:.3f}. Hợp lệ: {hop}. **Chọn: {tot}**.", ""]
    if tot != "ms500" and os.path.exists(f_kq("C", tot)) and os.path.exists(f_kq("C", "ms500")):
        C = pd.DataFrame([so("C", tot)])
        md += ["## Tập C (một lần)", "", "| " + " | ".join(C.columns) + " |", "|" + "---|" * len(C.columns)]
        for r in C.itertuples(index=False):
            md.append("| " + " | ".join(fm(v) for v in r) + " |")
        g5 = pd.read_csv(f_kq("C", "ms500"), encoding="utf-8-sig").giay.mean()
        md += ["", f"Giây / lịch C: 500 ms {g5:.2f} → {tot} {float(C.giay.iloc[0]):.2f}."]
    open(os.path.join(KQ, "chon_solver_ms.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md).encode("ascii", "replace").decode())


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "--b":
        chay("B", list(MUC))
    elif a == "--chon":
        chon()
    elif a == "--c":
        _, _, _, tot = chon()
        chay("C", list(dict.fromkeys(["ms500", tot])))
    else:
        bao_cao()

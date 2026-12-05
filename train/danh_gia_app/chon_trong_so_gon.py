# -*- coding: utf-8 -*-
"""
CHON LAI TRONG SO AI CUA BO LAP LICH THEO DO GON (11/2026).

Truoc: w_hv (mo hinh hanh vi) va w_cung (ma tran "hay di cung ngay") chon tren B CHI theo giong tour - thuoc do nay da bao
hoa (moi cau hinh 0,430-0,438) nen quang duong chua bao gio duoc xet; ket qua: ung dung day du khong gon hon "chi pho
bien + luat" (lap_lich_tuan_tu.md).

QUY TAC DAT TRUOC (ghi truoc khi chay luoi, khong doi sau khi xem ket qua):
  1. Luoi tren B (hoc tu A): w_hv in {0,25; 0,5; 1,0; 2,0} x w_cung in {0; 0,3; 0,6}; SO_LOI_GIAI=150 (tat dinh).
  2. Hop le: giong_tour >= giong_tour(hien tai 0,5 / 0,3) - 0,005 va ngay_it_diem <= ngay_it_diem(hien tai) + 0,02.
  3. Chon cau hinh hop le co km_giua_diem nho nhat; CHI DOI neu gon hon hien tai >= 1,0 km/ngay tren B.
  4. Bao cao MOT LAN tren C: cau hinh chon (va hien tai) so voi chi_pho_bien, bootstrap ghep cap.

CHAY (tu tripbuilder):  python train/danh_gia_app/chon_trong_so_gon.py --luoi   (chay luoi B song song)
                        python train/danh_gia_app/chon_trong_so_gon.py --chon   (ap quy tac -> in cau hinh)
                        python train/danh_gia_app/chon_trong_so_gon.py --bao-cao (doc ket qua C -> results/chon_trong_so_gon.md)
"""
import glob
import os
import subprocess
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KQ = os.path.join(GOC, "results")
PY = sys.executable
W_HV = [0.25, 0.5, 1.0, 2.0]
W_CUNG = [0.0, 0.3, 0.6]
HIEN_TAI = (0.5, 0.3)
CS = ["giong_tour", "phu_phai_di", "diem_ngay", "km_giua_diem", "ngay_it_diem"]
KHOA = ["vung", "so_ngay", "so_thich"]


def nhan(hv, cg):
    return f"gon_hv{hv}_c{cg}"


def luoi():
    env = dict(os.environ, SO_LOI_GIAI="150", MO_RONG="0", PYTHONIOENCODING="utf-8")
    ps = []
    for hv in W_HV:
        for cg in W_CUNG:
            f = os.path.join(KQ, f"danh_gia_toan_quoc_app_B_{nhan(hv, cg)}.csv")
            if os.path.exists(f):
                continue
            ps.append(subprocess.Popen([PY, os.path.join(GOC, "train", "danh_gia_app", "danh_gia_toan_quoc_app.py"),
                                        "--tap", "B", "--w", str(cg), "--w_hv", str(hv), "--nhan", nhan(hv, cg)],
                                       cwd=os.path.join(GOC, "ung_dung"), env=env, stdout=subprocess.DEVNULL,
                                       stderr=subprocess.DEVNULL))
    for p in ps:
        p.wait()
    print("xong", len(ps), "cau hinh")


def bang_B():
    rows = []
    for hv in W_HV:
        for cg in W_CUNG:
            d = pd.read_csv(os.path.join(KQ, f"danh_gia_toan_quoc_app_B_{nhan(hv, cg)}.csv"), encoding="utf-8-sig")
            rows.append(dict(w_hv=hv, w_cung=cg, n=len(d), **d[CS].mean().round(4).to_dict()))
    return pd.DataFrame(rows)


def chon():
    L = bang_B()
    ht = L[(L.w_hv == HIEN_TAI[0]) & (L.w_cung == HIEN_TAI[1])].iloc[0]
    hop = L[(L.giong_tour >= ht.giong_tour - 0.005) & (L.ngay_it_diem <= ht.ngay_it_diem + 0.02)]
    tot = hop.sort_values("km_giua_diem").iloc[0]
    doi = ht.km_giua_diem - tot.km_giua_diem >= 1.0
    print(L.to_string(index=False))
    print(f"\nhien tai: km {ht.km_giua_diem:.2f}, giong tour {ht.giong_tour:.4f}")
    print(f"tot nhat hop le: w_hv {tot.w_hv}, w_cung {tot.w_cung}, km {tot.km_giua_diem:.2f} -> "
          + ("DOI" if doi else "GIU NGUYEN"))
    return L, ht, tot, doi


def bao_cao():
    L, ht, tot, doi = chon()
    C = pd.read_csv(os.path.join(KQ, "danh_gia_toan_quoc_app_C_gon.csv"), encoding="utf-8-sig")
    g = {ch: x for ch, x in C.groupby("cau_hinh")}
    rng = np.random.default_rng(0)

    def chenh(a, b, cot):
        x = a.set_index(KHOA)[[cot]].join(b.set_index(KHOA)[[cot]], rsuffix="_b", how="inner")
        d = (x[cot] - x[cot + "_b"]).to_numpy()
        bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
        lo, hi = np.percentile(bs, [2.5, 97.5])
        return f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")

    f = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    md = ["# Chọn lại trọng số AI của bộ lập lịch theo độ gọn", "",
          "Tạo bởi `train/danh_gia_app/chon_trong_so_gon.py`. Quy tắc đặt trước (trong docstring script): lưới trên **B** "
          "(w_hv × w_cung), hợp lệ nếu giống tour ≥ hiện tại − 0,005 và tỷ lệ ngày ≤ 1 điểm ≤ hiện tại + 0,02; chọn km/ngày "
          "nhỏ nhất, chỉ đổi nếu gọn hơn hiện tại ≥ 1 km/ngày; báo cáo **một lần** trên **C**. Bộ giải tất định "
          "(`SO_LOI_GIAI=150`).", "", "## Lưới trên B", "",
          "| w_hv | w_cung | n | giống tour | phủ phải đi | điểm/ngày | km giữa điểm/ngày | ngày ≤ 1 điểm |",
          "|---|---|---|---|---|---|---|---|"]
    for r in L.itertuples():
        md.append(f"| {r.w_hv} | {r.w_cung} | {r.n} | {r.giong_tour:.3f} | {r.phu_phai_di:.3f} | {r.diem_ngay:.2f} | "
                  f"{r.km_giua_diem:.1f} | {r.ngay_it_diem:.3f} |")
    md += ["", f"Hiện tại (w_hv {HIEN_TAI[0]}, w_cung {HIEN_TAI[1]}): km {ht.km_giua_diem:.1f}. Tốt nhất hợp lệ: "
           f"w_hv {tot.w_hv}, w_cung {tot.w_cung}, km {tot.km_giua_diem:.1f} → **{'ĐỔI' if doi else 'GIỮ NGUYÊN'}**.", "",
           f"## Kết quả trên C ({len(next(iter(g.values())))} lịch mỗi cấu hình)", "",
           "| Cấu hình | " + " | ".join(CS) + " |", "|---|" + "---|" * len(CS)]
    for ch, x in g.items():
        md.append(f"| {ch} | " + " | ".join(f(float(x[c].mean())) for c in CS) + " |")
    md += ["", "Chênh lệch ghép cặp (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):", "",
           "| So sánh | giống tour | phủ phải đi | km giữa điểm |", "|---|---|---|---|"]
    for a in [c for c in g if c != "chi_pho_bien"]:
        md.append(f"| {a} − chi_pho_bien | {chenh(g[a], g['chi_pho_bien'], 'giong_tour')} | "
                  f"{chenh(g[a], g['chi_pho_bien'], 'phu_phai_di')} | {chenh(g[a], g['chi_pho_bien'], 'km_giua_diem')} |")
    if "chon" in g and "day_du" in g:
        md.append(f"| chon − day_du | {chenh(g['chon'], g['day_du'], 'giong_tour')} | "
                  f"{chenh(g['chon'], g['day_du'], 'phu_phai_di')} | {chenh(g['chon'], g['day_du'], 'km_giua_diem')} |")
    open(os.path.join(KQ, "chon_trong_so_gon.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    {"--luoi": luoi, "--chon": chon, "--bao-cao": bao_cao}[sys.argv[1]]()

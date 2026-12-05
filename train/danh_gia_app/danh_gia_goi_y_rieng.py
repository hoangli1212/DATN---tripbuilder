import os as _os, sys as _sys  # thu muc ung_dung (module + du lieu app)
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), "ung_dung"))
# -*- coding: utf-8 -*-
"""
DANH GIA KHUNG 'GOI Y RIENG CHO BAN' (5 goi y) - cach CU (xep chi theo he so ho so, he >= 1,15) so voi cach MOI
(ca_nhan_hoa.goi_y_rieng: bo loc kha thi + diem thuong cua bo lap lich + ly do + da dang nhom).
Nguoi dung mo phong nhu mo_phong_ca_nhan_hoa.py (seed TEST 101-140), sau 1 vong phan hoi tren lich dau tien.
Chi so tren cac diem DUOC GOI Y: ty le hop gu (pct >= 0,7), trai gu (pct <= 0,3), pct TB, ty le diem tung co trong tour
(muc 'dang di' - diem chua tung co trong tour nao la diem it duoc biet), so goi y. KET QUA MO PHONG.
CHAY: python danh_gia_goi_y_rieng.py
"""
import os

import numpy as np
import pandas as pd

import lap_lich_vn as L
from ca_nhan_hoa import HoSo, goi_y_rieng
from mo_phong_ca_nhan_hoa import YEU_CAU, nguoi_mo_phong

R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "results")


def goi_y_cu(b, hs, kq, yc, n=5):
    co = {x.get("ma") for n_ in kq["ngay"] for x in n_["lich"]} | set(yc.tranh)
    ung = [k for k in b.dia_diem_vung(yc.vung) if k not in co and k not in b.cha and k not in b.chi_di_qua
           and k not in b.loai_bo]
    he = hs.he_so()
    return [k for k in hs.goi_y(ung, n=n) if he.get(k, 1.0) >= 1.15]


def main():
    b = L.BoLapLichVN()
    rows = []
    for seed in range(101, 141):
        vung, ng = YEU_CAU[seed % len(YEU_CAU)]
        pct = nguoi_mo_phong(b, seed, vung)
        hs = HoSo(b)
        mk = lambda tranh, he: L.YeuCauVN(vung=vung, so_ngay=ng, so_dem=ng - 1, so_nguoi=2, ngan_sach=4e6 * ng, thang=6,
                                          so_thich={n: 1 for n in L.NHOM}, toi_da_diem=4, tranh=tranh, ca_nhan=he,
                                          solver_ms=800)
        kq = L.lap_tuyen(b, mk([], {}), [vung])
        tranh = []
        for k in [x["ma"] for n in kq["ngay"] for x in n["lich"] if x.get("loai_nut") == "dia_danh"]:
            if pct.get(k, 0.5) >= 0.7:
                hs.cap_nhat("giu", k)
            elif pct.get(k, 0.5) <= 0.3:
                hs.cap_nhat("bo", k)
                tranh.append(k)
        yc = mk(tranh, hs.he_so())
        kq = L.lap_tuyen(b, yc, [vung])
        for cach, ds in (("cu", goi_y_cu(b, hs, kq, yc)), ("moi", [x["ma"] for x in goi_y_rieng(b, hs, kq, yc)])):
            p = [pct.get(k, 0.5) for k in ds]
            rows.append(dict(nguoi=seed, cach=cach, so=len(ds), pct=np.mean(p) if p else np.nan,
                             hop=np.mean([x >= 0.7 for x in p]) if p else np.nan,
                             trai=np.mean([x <= 0.3 for x in p]) if p else np.nan,
                             co_tour=np.mean([b.so_tour[k] > 0 for k in ds]) if ds else np.nan))
        print(seed, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(R, "danh_gia_goi_y_rieng.csv"), index=False, encoding="utf-8-sig")
    rng = np.random.default_rng(0)
    bang = ["# Khung 'Gợi ý riêng cho bạn' – cách cũ so với cách mới (40 người mô phỏng TEST, sau 1 vòng phản hồi)", "",
            "Script `train/danh_gia_app/danh_gia_goi_y_rieng.py`. [ ] = KTC 95% bootstrap theo người (chỉ tính người có ≥ 1 gợi ý). "
            "KẾT QUẢ MÔ PHỎNG.", "",
            "| Cách | Số gợi ý TB | Có ≥ 1 gợi ý | Mức hợp gu TB | Tỷ lệ hợp gu | Tỷ lệ trái gu | Tỷ lệ điểm từng có trong tour |",
            "|---|---|---|---|---|---|---|"]
    for cach, ten in (("cu", "Cũ: chỉ theo hệ số hồ sơ"), ("moi", "Mới: lọc khả thi + điểm thưởng + lý do + đa dạng")):
        d = df[df.cach == cach]
        o = [ten, f"{d.so.mean():.1f}", f"{(d.so > 0).mean():.0%}"]
        for c in ("pct", "hop", "trai", "co_tour"):
            x = d[c].dropna().values
            m = rng.choice(x, (5000, len(x))).mean(1)
            o.append(f"{x.mean():.3f} [{np.percentile(m, 2.5):.3f}; {np.percentile(m, 97.5):.3f}]")
        bang.append("| " + " | ".join(o) + " |")
    open(os.path.join(R, "danh_gia_goi_y_rieng.md"), "w", encoding="utf-8").write("\n".join(bang) + "\n")
    print("\n".join(bang))


if __name__ == "__main__":
    main()

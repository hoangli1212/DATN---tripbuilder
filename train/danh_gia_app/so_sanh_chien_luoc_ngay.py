# -*- coding: utf-8 -*-
"""
SO SANH CHIEN LUOC TOI UU DI CHUYEN NHIEU NGAY (11/2026) - lap_lich_vn.BoLapLichVN.lap / chien_luoc_ngay, W_KM.

Cau hinh (ung dung day du, w_hv / w_cung mac dinh):
  goc         tham lam tung ngay (hien tai)
  cum         GOM CUM TRUOC, XEP SAU: so_ngay cum dia ly can bang (k-means gioi han kich thuoc), moi ngay 1 cum
  chia_lai    CHON ROI CHIA LAI: tap diem cua cach goc -> bai toan nhieu xe (moi ngay 1 xe) chia lai cho tong km nho nhat,
              chi nhan neu khong mat diem va tong km giam
  wkm*        phat km moi chang trong bo giai tung ngay W_KM = 0,003 / 0,01 / 0,03 (hien tai 0,001)
  chia_lai_wkm0.01  ket hop
Chi so moi (danh_gia_toan_quoc_app.py): km_tong (km ca ngay, ca chang khach san / quan an), zic (duong giua cac diem / duong
ngan nhat qua cung cac diem), sai_ngay (ty le diem gan tam ngay khac hon ngay cua minh).

QUY TAC DAT TRUOC (ghi truoc khi chay, khong doi sau khi xem ket qua):
  1. Chay tren B (hoc tu A), bo giai tat dinh SO_LOI_GIAI=150, MO_RONG=0.
  2. Hop le neu so voi goc tren B: phu_phai_di >= goc - 0,02; giong_tour >= goc - 0,005; diem_ngay >= goc - 0,2;
     ngay_it_diem <= goc + 0,02.
  3. Chon cau hinh hop le co km_tong nho nhat; CHI DOI neu giam >= 2 km/ngay so voi goc.
  4. Bao cao MOT LAN tren C: cau hinh chon so voi goc, bootstrap ghep cap.
CHAY (tu tripbuilder): python train/danh_gia_app/so_sanh_chien_luoc_ngay.py --luoi | --chon | --c | --bao-cao

VONG 2 (11/2026, SAU khi doi mac dinh W_KM = 0,003; moc so sanh = mac dinh MOI "hien_tai"):
  hien_tai          W_KM 0,003, w_cung 0,3 (mac dinh moi)
  w_cung0           bo phat "it di cung ngay" (w_cung = 0). LUU Y: y tuong nay den tu ket qua C cua muc 4.6.3
                    (chi_pho_bien tot hon day_du) -> kiem chung tren C KHONG hoan toan doc lap, phai ghi ro trong bao cao
  chia_lai          chon roi chia lai + W_KM 0,003
  chia_lai_w_cung0  ket hop ca hai
  cum               gom cum + W_KM 0,003 (CHI de mo ta tuy chon "it di chuyen" cho nguoi dung, KHONG tham gia chon)
  QUY TAC (ghi truoc khi chay B):
  1. Hop le: nhu vong 1 nhung so voi hien_tai (phu_phai_di >= -0,02; giong_tour >= -0,005; diem_ngay >= -0,2;
     ngay_it_diem <= +0,02). cum khong tham gia.
  2. Chon cau hinh hop le km_tong nho nhat; DOI neu giam >= 2 km/ngay. Neu khong cau hinh nao giam >= 2 km: DOI sang
     cau hinh hop le co giong_tour cao nhat NEU giong_tour >= hien_tai + 0,01 va km_tong <= hien_tai. Con lai GIU.
  3. Bao cao MOT LAN tren C (hien_tai, cau hinh chon, cum de mo ta).
  CHAY: --luoi2 | --chon2 | --c2 | --bao-cao2
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KQ = os.path.join(GOC, "results")
PY = sys.executable
CAU_HINH = {"goc": [], "cum": ["--chien_luoc", "cum"], "chia_lai": ["--chien_luoc", "chia_lai"],
            "wkm0.003": ["--w_km", "0.003"], "wkm0.01": ["--w_km", "0.01"], "wkm0.03": ["--w_km", "0.03"],
            "chia_lai_wkm0.01": ["--chien_luoc", "chia_lai", "--w_km", "0.01"],
            # VONG 2 (them SAU khi xem B vong 1, TRUOC khi xem C): cum cung lam it diem / ngay -> cum mem (diem ngoai cum x 0,5)
            "cum_mem": ["--chien_luoc", "cum_mem"]}
CAU_HINH_2 = {"hien_tai": [], "w_cung0": ["--w", "0"], "chia_lai": ["--chien_luoc", "chia_lai"],
              "chia_lai_w_cung0": ["--chien_luoc", "chia_lai", "--w", "0"], "cum": ["--chien_luoc", "cum"]}
CS = ["giong_tour", "phu_phai_di", "diem_ngay", "km_giua_diem", "km_tong", "zic", "sai_ngay", "ngay_it_diem", "giay"]
KHOA = ["vung", "so_ngay", "so_thich"]


def f_kq(tap, ten, v=1):
    return os.path.join(KQ, f"danh_gia_toan_quoc_app_{tap}_cl{'' if v == 1 else v}_{ten}.csv")


def chay(tap, ds, v=1):
    ch_ = CAU_HINH if v == 1 else CAU_HINH_2
    env = dict(os.environ, SO_LOI_GIAI="150", MO_RONG="0", PYTHONIOENCODING="utf-8")
    ps = [subprocess.Popen([PY, os.path.join(GOC, "train", "danh_gia_app", "danh_gia_toan_quoc_app.py"), "--tap", tap,
                            "--nhan", f"cl{'' if v == 1 else v}_{ten}"] + ch_[ten], cwd=os.path.join(GOC, "ung_dung"), env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
          for ten in ds if not os.path.exists(f_kq(tap, ten, v))]
    for p in ps:
        p.wait()
    print("xong", tap, len(ps))


def bang(tap, v=1):
    rows = []
    for ten in (CAU_HINH if v == 1 else CAU_HINH_2):
        if os.path.exists(f_kq(tap, ten, v)):
            d = pd.read_csv(f_kq(tap, ten, v), encoding="utf-8-sig")
            rows.append(dict(cau_hinh=ten, n=len(d), ap_dung=round(float((d.chien_luoc != "goc").mean()), 3),
                             **d[CS].mean().round(4).to_dict()))
    return pd.DataFrame(rows)


def chon():
    L = bang("B")
    g = L[L.cau_hinh == "goc"].iloc[0]
    hop = L[(L.phu_phai_di >= g.phu_phai_di - 0.02) & (L.giong_tour >= g.giong_tour - 0.005) &
            (L.diem_ngay >= g.diem_ngay - 0.2) & (L.ngay_it_diem <= g.ngay_it_diem + 0.02)]
    tot = hop.sort_values("km_tong").iloc[0]
    doi = g.km_tong - tot.km_tong >= 2.0 and tot.cau_hinh != "goc"
    print(L.to_string(index=False))
    print(f"\nhop le: {list(hop.cau_hinh)}\nchon: {tot.cau_hinh} (km_tong {tot.km_tong:.2f} so voi goc {g.km_tong:.2f}) -> "
          + ("DOI" if doi else "GIU GOC"))
    return L, g, tot, doi


def chenh(a, b, cot, rng):
    x = a.set_index(KHOA)[[cot]].join(b.set_index(KHOA)[[cot]], rsuffix="_b", how="inner")
    d = (x[cot] - x[cot + "_b"]).to_numpy()
    bs = [rng.choice(d, len(d)).mean() for _ in range(2000)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return (f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")).replace("-", "−")


def bao_cao():
    L, g, tot, doi = chon()
    rng = np.random.default_rng(0)
    fm = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    md = ["# Tối ưu di chuyển cho lịch nhiều ngày – so sánh chiến lược", "",
          "Tạo bởi `train/danh_gia_app/so_sanh_chien_luoc_ngay.py` (quy tắc chọn đặt trước trong docstring). Chỉ số: "
          "`km_tong` = km cả ngày (cả chặng khách sạn, quán ăn); `km_giua_diem` = km giữa các điểm tham quan; `zic` = đường đi "
          "giữa các điểm / đường ngắn nhất qua cùng các điểm (1 = không zic zắc); `sai_ngay` = tỷ lệ điểm nằm gần tâm của "
          "ngày khác hơn ngày của mình; `ap_dung` = tỷ lệ yêu cầu chiến lược được nhận (còn lại giữ cách gốc). Bộ giải tất "
          "định (`SO_LOI_GIAI=150`).", "", "## Tập B (chọn)", "",
          "| " + " | ".join(L.columns) + " |", "|" + "---|" * len(L.columns)]
    for r in L.itertuples(index=False):
        md.append("| " + " | ".join(fm(v) for v in r) + " |")
    md += ["", f"Chọn: **{tot.cau_hinh}** (km_tong {tot.km_tong:.1f} so với gốc {g.km_tong:.1f}) → "
           f"**{'ĐỔI' if doi else 'GIỮ CÁCH GỐC'}**.", ""]
    ten_c = [t for t in CAU_HINH if os.path.exists(f_kq("C", t))]
    C = {t: pd.read_csv(f_kq("C", t), encoding="utf-8-sig") for t in ten_c}
    if "goc" in C and tot.cau_hinh in C:
        nhan = {t: ("cấu hình chọn theo quy tắc" if t == tot.cau_hinh else "gốc" if t == "goc" else
                    "THĂM DÒ – không được chọn theo quy tắc") for t in C}
        md += [f"## Tập C ({len(C['goc'])} lịch mỗi cấu hình)", "",
               "| Cấu hình | vai trò | " + " | ".join(CS) + " |", "|---|---|" + "---|" * len(CS)]
        for t, x in C.items():
            md.append(f"| {t} | {nhan[t]} | " + " | ".join(fm(float(x[c].mean())) for c in CS) + " |")
        md += ["", "Chênh ghép cặp so với gốc (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):", "",
               "| Chỉ số | " + " | ".join(f"{t} ({'chọn' if t == tot.cau_hinh else 'thăm dò'})" for t in C if t != "goc")
               + " |", "|---|" + "---|" * (len(C) - 1)]
        for c in CS[:-1]:
            md.append(f"| {c} | " + " | ".join(chenh(C[t], C["goc"], c, rng) for t in C if t != "goc") + " |")
    open(os.path.join(KQ, "chien_luoc_ngay.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


def chon2():
    L = bang("B", 2)
    g = L[L.cau_hinh == "hien_tai"].iloc[0]
    ung = L[L.cau_hinh != "cum"]
    hop = ung[(ung.phu_phai_di >= g.phu_phai_di - 0.02) & (ung.giong_tour >= g.giong_tour - 0.005) &
              (ung.diem_ngay >= g.diem_ngay - 0.2) & (ung.ngay_it_diem <= g.ngay_it_diem + 0.02)]
    tot = hop.sort_values("km_tong").iloc[0]
    doi, ly_do = False, "giu hien_tai"
    if tot.cau_hinh != "hien_tai" and g.km_tong - tot.km_tong >= 2.0:
        doi, ly_do = True, f"km_tong giam {g.km_tong - tot.km_tong:.2f}"
    else:
        h2 = hop[(hop.cau_hinh != "hien_tai") & (hop.giong_tour >= g.giong_tour + 0.01) & (hop.km_tong <= g.km_tong)]
        if len(h2):
            tot = h2.sort_values("giong_tour").iloc[-1]
            doi, ly_do = True, f"giong_tour +{tot.giong_tour - g.giong_tour:.3f}, km khong tang"
        else:
            tot = g
    print(L.to_string(index=False))
    print(f"\nhop le: {list(hop.cau_hinh)}\nchon: {tot.cau_hinh} -> {'DOI' if doi else 'GIU'} ({ly_do})")
    return L, g, tot, doi, ly_do


def bao_cao2():
    L, g, tot, doi, ly_do = chon2()
    rng = np.random.default_rng(0)
    fm = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    md = ["", "# Vòng 2 – sau khi đổi mặc định W_KM = 0,003", "",
          "Mốc so sánh `hien_tai` = mặc định mới. `w_cung0` = bỏ phạt \"ít đi cùng ngày\" (ý tưởng xuất phát từ kết quả "
          "tập C ở mục 4.6.3 nên kiểm chứng trên C không hoàn toàn độc lập). `cum` chỉ để mô tả tuỳ chọn \"ít di chuyển\" "
          "cho người dùng, không tham gia chọn. Quy tắc chọn ghi trong docstring trước khi chạy B.", "", "## Tập B", "",
          "| " + " | ".join(L.columns) + " |", "|" + "---|" * len(L.columns)]
    for r in L.itertuples(index=False):
        md.append("| " + " | ".join(fm(v) for v in r) + " |")
    md += ["", f"Chọn: **{tot.cau_hinh}** → **{'ĐỔI' if doi else 'GIỮ'}** ({ly_do}).", ""]
    ten_c = [t for t in CAU_HINH_2 if os.path.exists(f_kq("C", t, 2))]
    C = {t: pd.read_csv(f_kq("C", t, 2), encoding="utf-8-sig") for t in ten_c}
    if "hien_tai" in C:
        nhan = {t: ("mốc" if t == "hien_tai" else "chọn theo quy tắc" if t == tot.cau_hinh else
                    "mô tả tuỳ chọn người dùng" if t == "cum" else "thăm dò") for t in C}
        md += [f"## Tập C ({len(C['hien_tai'])} lịch mỗi cấu hình)", "",
               "| Cấu hình | vai trò | " + " | ".join(CS) + " |", "|---|---|" + "---|" * len(CS)]
        for t, x in C.items():
            md.append(f"| {t} | {nhan[t]} | " + " | ".join(fm(float(x[c].mean())) for c in CS) + " |")
        md += ["", "Chênh ghép cặp so với hien_tai (bootstrap 2.000 lần, KTC 95 %; * = không chứa 0):", "",
               "| Chỉ số | " + " | ".join(f"{t} ({nhan[t]})" for t in C if t != "hien_tai") + " |",
               "|---|" + "---|" * (len(C) - 1)]
        for c in CS[:-1]:
            md.append(f"| {c} | " + " | ".join(chenh(C[t], C["hien_tai"], c, rng) for t in C if t != "hien_tai") + " |")
    f = os.path.join(KQ, "chien_luoc_ngay.md")
    cu = open(f, encoding="utf-8").read().split("\n# Vòng 2")[0].rstrip("\n")
    open(f, "w", encoding="utf-8").write(cu + "\n" + "\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "--luoi":
        chay("B", list(CAU_HINH))
    elif a == "--chon":
        chon()
    elif a == "--luoi2":
        chay("B", list(CAU_HINH_2), 2)
    elif a == "--chon2":
        chon2()
    elif a == "--c2":
        _, _, tot, _, _ = chon2()
        chay("C", list(dict.fromkeys(["hien_tai", tot.cau_hinh, "cum"])), 2)
    elif a == "--bao-cao2":
        bao_cao2()
    elif a == "--c":
        _, _, tot, _ = chon()
        chay("C", list(dict.fromkeys(["goc", tot.cau_hinh])))
    else:
        bao_cao()

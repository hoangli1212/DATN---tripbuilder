# -*- coding: utf-8 -*-
"""DANH GIA AI THEO TUNG VUNG: moi vung lap lich 3 ngay / 2 nguoi / 12 trieu CO AI va KHONG AI (w_hv = w_cung = 0, nhu
/api/ai_giup_gi). SUA_DU_LIEU=1 / 0: co / khong ap ra soat du lieu (xu_ly/ra_soat_du_lieu_toan_quoc.py).
Chay: SUA_DU_LIEU=0 python train/danh_gia_app/ai_theo_vung.py results/ai_theo_vung/truoc_ra_soat.json
      python train/danh_gia_app/ai_theo_vung.py results/ai_theo_vung/sau_ra_soat.json
      BAO_GOM=1 python train/danh_gia_app/ai_theo_vung.py results/ai_theo_vung/bao_gom.json   (co AI = cau hinh app moi
                cho lich nhieu ngay: mo hinh "bao gom", w_hv 1, w_cung 0 - ghi_chu_han_che.md muc 89)
      python train/danh_gia_app/ai_theo_vung.py --bao-cao"""
import json
import os
import sys
import time
from dataclasses import replace

os.environ.setdefault("MO_RONG", "1")
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def bao_cao():
    import numpy as np
    th = os.path.join(GOC, "results", "ai_theo_vung")
    A = json.load(open(os.path.join(th, "truoc_ra_soat.json"), encoding="utf-8"))
    B = json.load(open(os.path.join(th, "sau_ra_soat.json"), encoding="utf-8"))
    rng = np.random.default_rng(0)

    def tk(D):
        v = [x for x in D if not D[x].get("loi")]
        d = np.array([D[x]["co_ai"]["km_ngay"] - D[x]["khong_ai"]["km_ngay"] for x in v])
        bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
        return dict(v=v, d=d, tb=d.mean(), tv=np.median(d), ci=np.percentile(bs, [2.5, 97.5]),
                    xa=int((d > 2).sum()), gon=int((d < -2).sum()),
                    xau=sum(len(D[x]["co_ai"]["xau"]) + len(D[x]["khong_ai"]["xau"]) for x in v),
                    vung_xau=sum(1 for x in v if D[x]["co_ai"]["xau"] or D[x]["khong_ai"]["xau"]),
                    diem=np.mean([D[x]["co_ai"]["so_diem"] for x in v]),
                    tien=np.mean([D[x]["co_ai"]["tong"] for x in v]), tien0=np.mean([D[x]["khong_ai"]["tong"] for x in v]))
    a, b = tk(A), tk(B)
    f_bg = os.path.join(th, "bao_gom.json")
    CG = json.load(open(f_bg, encoding="utf-8")) if os.path.exists(f_bg) else None
    cg = tk(CG) if CG else None
    f = lambda x: f"{x:+.1f}".replace(".", ",")  # noqa: E731
    L = ["# AI có giúp lịch tốt hơn ở TỪNG vùng? (trước / sau rà soát dữ liệu)", "",
         "Tạo bởi `train/danh_gia_app/ai_theo_vung.py`. Mỗi vùng (32) **3 yêu cầu** (không nêu sở thích / thích văn hóa / "
         "thích thiên nhiên): 3 ngày, 2 người, 12 triệu, tháng 11, **chỉ dùng khí hậu trung bình** (tắt dự báo thời tiết "
         "thật để kết quả tái lập được); số liệu mỗi vùng là trung bình 3 yêu cầu, khoảng tin cậy bootstrap theo vùng. *Có AI* = cấu hình ứng dụng; *không AI* = bỏ mô hình hành vi "
         "và ma trận cùng ngày (chỉ độ nổi tiếng + luật thực tế) – giống nút “AI đã giúp gì?”. Chỉ số: km/ngày (có AI − "
         "không AI; âm = AI gọn hơn).", "",
         "| | Trước rà soát | Sau rà soát |", "|---|---|---|",
         f"| km/ngày có AI − không AI, trung bình [KTC 95 % bootstrap] | {f(a['tb'])} [{f(a['ci'][0])}; {f(a['ci'][1])}] "
         f"| **{f(b['tb'])}** [{f(b['ci'][0])}; {f(b['ci'][1])}] |",
         f"| trung vị | {f(a['tv'])} | **{f(b['tv'])}** |",
         f"| số vùng AI đi XA hơn > 2 km/ngày | {a['xa']} | **{b['xa']}** |",
         f"| số vùng AI GỌN hơn > 2 km/ngày | {a['gon']} | **{b['gon']}** |",
         f"| lượt điểm sai dữ liệu được xếp vào lịch (cả 2 cấu hình) | {a['xau']} ({a['vung_xau']} vùng) | **{b['xau']}** |",
         f"| số điểm / chuyến (có AI) | {a['diem']:.1f} | {b['diem']:.1f} |".replace(".", ","),
         f"| tổng chi phí TB có AI / không AI (triệu đ) | {a['tien'] / 1e6:.2f} / {a['tien0'] / 1e6:.2f} "
         f"| {b['tien'] / 1e6:.2f} / {b['tien0'] / 1e6:.2f} |".replace(".", ","), "",
         "**Đọc kết quả:** rà soát dữ liệu loại hết điểm sai khỏi lịch (tên cả vườn quốc gia, tên xã, toạ độ ở tỉnh khác, "
         "tin bất động sản…) và giảm chi phí ước lượng. Về quãng đường, lịch có AI và lịch chỉ dùng độ nổi tiếng + luật "
         "**không khác biệt có ý nghĩa** ở cả hai phiên bản dữ liệu – khớp với ablation trên tập C (`lap_lich_tuan_tu.md`: "
         "đầy đủ − chỉ phổ biến + luật không khác biệt; chỉ khi bỏ RIÊNG mô hình hành vi, giữ ma trận cùng ngày, lịch mới đi "
         "xa hơn). **Đính chính:** bản trước của phép đo này (1 yêu cầu / vùng, dùng dự báo thời tiết thật lúc chạy) cho "
         "−5,7 km/ngày [−10,0; −1,5] – không tái lập được khi dự báo cập nhật và khi đo nhiều yêu cầu hơn; số đó đã bỏ.", "",
         "| Vùng | Trước | Sau | Điểm sai dữ liệu từng được xếp (trước) |", "|---|---|---|---|"]
    da, db = dict(zip(a["v"], a["d"])), dict(zip(b["v"], b["d"]))
    for v in sorted(db, key=lambda x: db[x]):
        xau = sorted(set(A[v]["co_ai"]["xau"] + A[v]["khong_ai"]["xau"])) if v in A and not A[v].get("loi") else []
        L.append(f"| {v} | {f(da.get(v, float('nan')))} | {f(db[v])} | {', '.join(xau)} |")
    L += ["", "## Vùng AI vẫn đi xa hơn sau rà soát", ""]
    for v in [x for x in db if db[x] > 2]:
        c, k = B[v]["co_ai"]["ten"], B[v]["khong_ai"]["ten"]
        L.append(f"- **{v}** ({f(db[v])} km/ngày): chỉ lịch có AI chọn {', '.join(sorted(set(c) - set(k))) or '–'}; "
                 f"chỉ lịch không AI chọn {', '.join(sorted(set(k) - set(c))) or '–'}.")
    L += ["", "Các điểm AI chọn thêm ở những vùng này là điểm có thật và được nhiều tour ghé (vd Nhà tù Phú Quốc, Hang "
          "Luồn); AI đổi quãng đường lấy điểm nổi tiếng theo hành vi tour. Đây là hạn chế đã biết của mô hình học từ tour "
          "(tour đi xe riêng, chấp nhận đi xa) – xem `results/han_che_hien_tai.md`.", ""]
    if cg:
        ddiem = np.array([CG[x]["co_ai"]["so_diem"] - CG[x]["khong_ai"]["so_diem"] for x in cg["v"]]) / 3
        bs = [ddiem[rng.integers(0, len(ddiem), len(ddiem))].mean() for _ in range(5000)]
        ci_d = np.percentile(bs, [2.5, 97.5])
        L += ["## Cấu hình ứng dụng mới cho lịch nhiều ngày (mô hình “bao gồm”, `bao_gom.md`)", "",
              "Cùng 32 vùng × 3 yêu cầu, dữ liệu sau rà soát; *có AI* = mô hình bao gồm (w_hv 1, w_cung 0), *không AI* = chỉ "
              "độ nổi tiếng + luật.", "",
              "| | Cấu hình cũ (sau rà soát) | **Mô hình bao gồm** |", "|---|---|---|",
              f"| km/ngày có AI − không AI, trung bình [KTC 95 %] | {f(b['tb'])} [{f(b['ci'][0])}; {f(b['ci'][1])}] "
              f"| **{f(cg['tb'])}** [{f(cg['ci'][0])}; {f(cg['ci'][1])}] |",
              f"| trung vị | {f(b['tv'])} | **{f(cg['tv'])}** |",
              f"| số vùng AI đi XA hơn > 2 km/ngày | {b['xa']} | **{cg['xa']}** |",
              f"| số vùng AI GỌN hơn > 2 km/ngày | {b['gon']} | **{cg['gon']}** |",
              f"| lượt điểm sai dữ liệu được xếp vào lịch | {b['xau']} | **{cg['xau']}** |",
              f"| số điểm / chuyến (có AI) | {b['diem']:.1f} | {cg['diem']:.1f} |".replace(".", ","),
              f"| điểm / ngày có AI − không AI [KTC 95 %] | – | {ddiem.mean():+.2f} [{ci_d[0]:+.2f}; {ci_d[1]:+.2f}] |"
              .replace(".", ","),
              f"| tổng chi phí TB có AI / không AI (triệu đ) | {b['tien'] / 1e6:.2f} / {b['tien0'] / 1e6:.2f} "
              f"| {cg['tien'] / 1e6:.2f} / {cg['tien0'] / 1e6:.2f} |".replace(".", ","), "",
              "| Vùng | km/ngày (bao gồm − không AI) |", "|---|---|"]
        dc = dict(zip(cg["v"], cg["d"]))
        L += [f"| {v} | {f(dc[v])} |" for v in sorted(dc, key=lambda x: dc[x])]
        L.append("")
    open(os.path.join(GOC, "results", "ai_theo_vung.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L[:16]))


if len(sys.argv) > 1 and sys.argv[1] == "--bao-cao":
    bao_cao()
    sys.exit(0)
F_RA = os.path.abspath(sys.argv[1])              # duong dan ra TRUOC khi doi thu muc (truoc: duong dan tuong doi hong)
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
os.chdir(os.path.join(GOC, "ung_dung"))
import pandas as pd  # noqa: E402
from lap_lich_vn import BoLapLichVN, YeuCauVN, lap_tuyen  # noqa: E402

sua = pd.read_csv(os.path.join(GOC, "ung_dung", "sua_du_lieu_toan_quoc.csv"), encoding="utf-8", dtype=str)
xau = set(zip(sua[sua.truong == "loai_bo"].vung, sua[sua.truong == "loai_bo"].ten))
b = BoLapLichVN()
NHOM = sorted({r["nhom"] for r in b.dd})


def so_lieu(kq):
    ngay = kq.get("ngay", [])
    dd = [x for n in ngay for x in n.get("lich", []) if x.get("loai_nut") == "dia_danh"]
    km = [sum(float(x.get("km") or 0) for x in n.get("lich", [])) for n in ngay]
    return dict(so_diem=len(dd), km_ngay=round(sum(km) / max(len(ngay), 1), 2), tong=float(kq.get("tong", 0)),
                ngay_thua=sum(1 for n in ngay if n.get("so_diem", 0) <= 1 and not n.get("di_chuyen")),
                ve=sum(float(x.get("ve") or x.get("gia_ve") or 0) for x in dd),
                ten=[b.dd[x["ma"]]["ten"] for x in dd],
                xau=[b.dd[x["ma"]]["ten"] for x in dd if (b.dd[x["ma"]]["vung"], b.dd[x["ma"]]["ten"]) in xau])


# (sua 11/2026) PHEP DO TAI LAP DUOC: TAT du bao thoi tiet that (chuyen 16/11 nam trong 16 ngay du bao Open-Meteo -> lich
# doi theo ban du bao luc chay; hai lan chay cach nhau vai gio cho ket luan khac nhau) -> chi khi hau TB thang 11.
# 3 YEU CAU / VUNG (khong so thich / van hoa / thien nhien, nhu danh_gia_toan_quoc_app) thay vi 1 -> bot nhieu; so lieu
# vung = trung binh 3 yeu cau, KTC bootstrap theo VUNG.
b.dung_du_bao = False
BG = None
if os.environ.get("BAO_GOM") == "1":
    b.dat_bao_gom(os.path.join(GOC, "models", "bao_gom_app.json"))
    BG, b.bao_gom = b.bao_gom, None
SO_THICH = {"trung_tinh": {}, "van_hoa": {"Di tích lịch sử": 2, "Bảo tàng & nghệ thuật": 2, "Đền, chùa & nhà thờ": 2},
            "thien_nhien": {"Thiên nhiên": 2, "Công viên, hồ & cảnh quan": 2}}


def gop(ds):
    """trung binh cac yeu cau cua 1 vung (ten: cua yeu cau khong so thich; xau: hop cac yeu cau)."""
    tb = lambda k: round(sum(x[k] for x in ds) / len(ds), 2)  # noqa: E731
    return dict(so_diem=tb("so_diem"), km_ngay=tb("km_ngay"), tong=tb("tong"), ngay_thua=tb("ngay_thua"), ve=tb("ve"),
                ten=ds[0]["ten"], xau=sorted({t for x in ds for t in x["xau"]}))


out = {}
for v in b.cp.index:
    t = time.time()
    try:
        ca, kh, loi = [], [], None
        for st in SO_THICH.values():
            yc = YeuCauVN(vung=v, so_ngay=3, so_dem=2, so_nguoi=2, ngan_sach=12_000_000, hang_ks="3sao",
                          muc_an="trung_binh", so_thich={n: st.get(n, 1) for n in NHOM}, the={}, thu_bat_dau=0, thang=11,
                          ngay_bat_dau="2026-11-16", bat_buoc=[])
            g = (b.w_hv, b.w_cung, b.bao_gom)
            if BG is not None:                            # cau hinh app moi cho lich nhieu ngay (web/backend/dich_vu._lap)
                b.w_hv, b.w_cung, b.bao_gom = 1.0, 0.0, BG
            try:
                a = lap_tuyen(b, yc, [v])
            finally:
                b.w_hv, b.w_cung, b.bao_gom = g
            b.w_hv, b.w_cung, b.bao_gom = 0.0, 0.0, None
            try:
                c = lap_tuyen(b, replace(yc), [v])
            finally:
                b.w_hv, b.w_cung, b.bao_gom = g
            loi = loi or a.get("loi") or c.get("loi")
            ca.append(so_lieu(a))
            kh.append(so_lieu(c))
        out[v] = dict(co_ai=gop(ca), khong_ai=gop(kh), loi=loi,
                      yeu_cau={k: dict(co_ai=x["km_ngay"], khong_ai=y["km_ngay"]) for k, x, y in zip(SO_THICH, ca, kh)})
    except Exception as e:  # noqa: BLE001
        out[v] = dict(loi=repr(e))
    print(v, round(time.time() - t, 1), out[v].get("loi") or (out[v]["co_ai"]["km_ngay"], out[v]["khong_ai"]["km_ngay"]),
          flush=True)
json.dump(out, open(F_RA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

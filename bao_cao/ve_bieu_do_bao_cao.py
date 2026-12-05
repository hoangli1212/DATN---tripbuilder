# -*- coding: utf-8 -*-
"""
VE BIEU DO BAO CAO cho 2 huong AI tu ket qua train MOI NHAT trong results/ (PNG, de chen slide / luan van).
  Huong 1 (goi y diem den tiep theo, LightGBM): so sanh voi moc, ablation, do quan trong dac trung, duong hoc tren B,
           theo nguon du lieu, luoi sieu tham so; mo rong: goi y vung theo thang, "nguoi den day cung di".
  Huong 2 (so khop cau voi dia diem, PhoBERT): so sanh mo hinh nhung (cau nguoi dung, cau tour), cham lai mo hinh app.
Mau: mo hinh de xuat = xanh, moc so sanh = xam; bieu do nhieu nhom dung 3 mau da kiem (dataviz validate_palette: PASS,
xanh ngoc can nhan so -> moi cot deu ghi so).
CHAY (tu thu muc tripbuilder):  python bao_cao/ve_bieu_do_bao_cao.py [--h2-chay-lai results/cosine_toan_quoc_chay_lai.csv]
"""
import argparse
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(HERE, "results")
RA = os.path.join(HERE, "bao_cao", "hinh_bao_cao")
XANH, XAM, CAM, NGOC = "#2a78d6", "#b9b8b3", "#eb6834", "#1baf7a"
NEN, CHU, CHU2, LUOI_ = "#fcfcfb", "#0b0b0b", "#52514e", "#e7e6e2"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10.5, "axes.facecolor": NEN, "figure.facecolor": NEN,
                     "axes.edgecolor": LUOI_, "axes.labelcolor": CHU2, "xtick.color": CHU2, "ytick.color": CHU,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
                     "axes.titlesize": 12.5, "axes.titlelocation": "left", "axes.titlecolor": CHU})


def luu(fig, ten, nguon):
    import textwrap
    axs = fig.get_axes()
    if len(axs) == 1 and axs[0].get_title(loc="left"):     # tieu de 1 truc -> dau ANH, canh trai, tu xuong dong (khong bi cat)
        t = axs[0].get_title(loc="left")
        axs[0].set_title("", loc="left")
        fig.suptitle(textwrap.fill(t, 78), x=0.01, ha="left", fontweight="bold", fontsize=12.5)
    fig.text(0.01, 0.005, "Nguồn: " + nguon, fontsize=8, color=CHU2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(os.path.join(RA, ten), dpi=170)
    plt.close(fig)
    print("ghi", ten)


def thanh_ngang(ax, nhan, gt, mau, sai=None, dinh_dang="{:.3f}", xmax=None):
    y = np.arange(len(nhan))[::-1]
    ax.barh(y, gt, color=mau, height=0.62, xerr=sai, error_kw=dict(ecolor=CHU2, lw=1, capsize=3) if sai is not None else None,
            edgecolor=NEN, linewidth=2)
    for yi, v in zip(y, gt):
        ax.text(v + (xmax or max(gt)) * 0.012, yi, dinh_dang.format(v), va="center", fontsize=9.5, color=CHU)
    ax.set_yticks(y, nhan)
    ax.set_xlim(0, (xmax or max(gt)) * 1.13)
    ax.grid(axis="x", color=LUOI_, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)


# ============================================================================ HUONG 1
def huong_1():
    d = pd.read_csv(os.path.join(R, "hanh_vi_toan_quoc.csv"), encoding="utf-8-sig")
    tc = d[d.nhom == "tat ca"]
    tb = tc.groupby("cach")[["Hit@1", "Hit@10", "MRR", "NDCG@10"]].agg(["mean", "std"])
    ten = {"LightGBM day du": "LightGBM (đề xuất)", "moc: Markov": "Markov (điểm trước → sau)",
           "moc: cung chuyen": "Hay đi cùng chuyến", "moc: pho bien": "Phổ biến", "moc: noi dung (cosine TF-IDF)":
           "Nội dung (TF-IDF)", "moc: gan nhat": "Gần nhất", "moc: khop the": "Khớp nhãn chủ đề"}
    # 1. so sanh voi moc
    th = [k for k in ten if k in tb.index]
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    thanh_ngang(ax, [ten[k] for k in th], [tb.loc[k, ("NDCG@10", "mean")] for k in th],
                [XANH if k.startswith("LightGBM") else XAM for k in th], xmax=1.0)
    ax.set_title(f"Hướng 1 – Gợi ý điểm đến tiếp theo: NDCG@10 trên tập C ({int(tc.so_mau.iloc[0])} lần dự đoán)")
    ax.set_xlabel("NDCG@10 (càng cao càng tốt)")
    luu(fig, "h1_01_so_sanh_moc.png", "results/hanh_vi_toan_quoc.csv – LightGBM trung bình 3 seed, tập C báo cáo một lần")
    # 2. ablation
    ab = ["LightGBM day du", "LightGBM khong noi dung", "LightGBM khong thich nghi phien", "LightGBM chi hanh vi tap the"]
    ab_ten = ["Đầy đủ 33 đặc trưng", "Bỏ đặc trưng nội dung", "Bỏ thích nghi trong phiên", "Chỉ hành vi tập thể"]
    ab = [(a, t) for a, t in zip(ab, ab_ten) if a in tb.index]
    fig, ax = plt.subplots(figsize=(8.2, 3.3))
    thanh_ngang(ax, [t for _, t in ab], [tb.loc[a, ("NDCG@10", "mean")] for a, _ in ab],
                [XANH] + [XAM] * (len(ab) - 1), sai=[tb.loc[a, ("NDCG@10", "std")] for a, _ in ab], xmax=0.75)
    ax.set_title("Hướng 1 – Đóng góp của từng nhóm đặc trưng (ablation, NDCG@10 trên C)")
    ax.set_xlabel("NDCG@10 – thanh sai số = độ lệch chuẩn qua 3 seed")
    luu(fig, "h1_02_ablation.png", "results/hanh_vi_toan_quoc.csv")
    # 3. do quan trong dac trung (gain) - doc tu bao cao moi nhat
    md = open(os.path.join(R, "hanh_vi_toan_quoc.md"), encoding="utf-8").read()
    khoi = md.split("Độ quan trọng đặc trưng", 1)[1]
    imp = [(m.group(1), float(m.group(2))) for m in re.finditer(r"^([a-z0-9_]+)\s+([0-9.]+)\s*$", khoi, re.M)][:12]
    giai = {"cung_chuyen": "Hay đi cùng chuyến với điểm đã đi", "chuyen": "Markov: đi từ điểm vừa ghé sang",
            "da_ghe_truoc": "Đã nằm trong chuyến trước đó", "pho_bien": "Độ phổ biến", "cos_noi_dung":
            "Giống nội dung các điểm đã đi", "cos_max": "Giống nhất 1 điểm đã đi", "kc_hang": "Hạng khoảng cách",
            "chuyen_dem": "Số lần chuyển tiếp thật", "kc_km": "Khoảng cách (km)", "mua_khop": "Hợp mùa",
            "gio_khop": "Hợp giờ", "the_khop": "Khớp nhãn chủ đề", "o_lai": "Thời gian ở lại", "dv_tham_quan":
            "Điểm tham quan xung quanh", "cung_max": "Hay đi cùng nhất với 1 điểm đã đi",
            "m2_p": "Markov bậc 2: từ 2 điểm vừa ghé", "lift": "Đồng xuất hiện vượt kỳ vọng",
            "kc_tuong_doi": "Khoảng cách tương đối", "pb_tour": "Phổ biến trong tour", "pb_anh": "Phổ biến trong ảnh",
            "nguoc": "Chuyển tiếp ngược", "nhom_chuyen": "Chuyển tiếp theo nhóm loại", "m2_dem": "Số lần chuyển bậc 2",
            "kc_dau": "Khoảng cách tới điểm đầu", "kc_tb_da_ghe": "Khoảng cách TB tới điểm đã đi"}
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    thanh_ngang(ax, [f"{giai.get(k, k)}  ({k})" for k, _ in imp], [v * 100 for _, v in imp],
                [XANH] * len(imp), dinh_dang="{:.1f} %", xmax=max(v for _, v in imp) * 100)
    ax.set_title("Hướng 1 – Độ quan trọng đặc trưng (gain, 12 đặc trưng lớn nhất)")
    ax.set_xlabel("% tổng gain (trung bình 3 seed)")
    luu(fig, "h1_03_dac_trung.png", "results/hanh_vi_toan_quoc.md")
    # 4. duong hoc tren B (mo hinh cuoi, 3 seed)
    dh = pd.read_csv(os.path.join(R, "hanh_vi_toan_quoc_duong_hoc.csv"), encoding="utf-8-sig")
    cu = dh[dh.cau_hinh.str.startswith("LightGBM day du")]
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    for (s, g), mau in zip(cu.groupby("seed"), ["#2a78d6", "#5598e7", "#86b6ef"]):
        ax.plot(g.vong, g.ndcg10_B, color=mau, lw=2, label=f"seed {s}")
        i = g.ndcg10_B.idxmax()
        ax.plot(g.vong[i], g.ndcg10_B[i], "o", color=mau, ms=7, mec=NEN, mew=2)
    ax.set_title("Hướng 1 – Đường học: NDCG@10 trên tập B theo số cây (dừng sớm 50 vòng)")
    ax.set_xlabel("Số cây (vòng boosting)")
    ax.set_ylabel("NDCG@10 trên B")
    ax.grid(color=LUOI_, lw=0.8)
    ax.legend(frameon=False, title="Chấm tròn = số cây tốt nhất", title_fontsize=8.5)
    luu(fig, "h1_04_duong_hoc.png", "results/hanh_vi_toan_quoc_duong_hoc.csv")
    # 5. theo nguon du lieu
    ng = d[d.nhom.str.startswith("nguon")].groupby(["nhom", "cach"]).NDCG10 if False else \
        d[d.nhom.str.startswith("nguon")].groupby(["nhom", "cach"])["NDCG@10"].mean()
    nguon = [n for n in ["nguon: tour", "nguon: yfcc", "nguon: commons"] if n in ng.index.get_level_values(0)]
    cach = [("LightGBM day du", "LightGBM (đề xuất)", XANH), ("moc: Markov", "Markov", CAM), ("moc: pho bien", "Phổ biến", NGOC)]
    so = d[d.nhom.isin(nguon)].groupby("nhom").so_mau.first()
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    x = np.arange(len(nguon))
    w = 0.26
    for j, (c, t, mau) in enumerate(cach):
        v = [ng.get((n, c), np.nan) for n in nguon]
        ax.bar(x + (j - 1) * w, v, w, color=mau, label=t, edgecolor=NEN, linewidth=2)
        for xi, vi in zip(x + (j - 1) * w, v):
            ax.text(xi, vi + 0.012, f"{vi:.2f}", ha="center", fontsize=8.5, color=CHU)
    ax.set_xticks(x, [f"{n.split(': ')[1].replace('tour', 'Lịch trình tour').replace('yfcc', 'Ảnh YFCC').replace('commons', 'Ảnh Commons')}"
                      f"\n({int(so[n])} mẫu)" for n in nguon])
    ax.set_ylim(0, 0.85)
    ax.set_ylabel("NDCG@10 trên C")
    ax.grid(axis="y", color=LUOI_, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=3, loc="upper right")
    ax.set_title("Hướng 1 – Kết quả theo nguồn dữ liệu")
    luu(fig, "h1_05_theo_nguon.png", "results/hanh_vi_toan_quoc.csv")
    # 6. luoi sieu tham so tren B
    lu = pd.read_csv(os.path.join(R, "hanh_vi_toan_quoc_luoi.csv"), encoding="utf-8-sig").sort_values("NDCG10_B", ascending=False)
    nh = [f"lá {int(r.num_leaves)} · lr {r.learning_rate:g} · min {int(r.min_child_samples)}" for r in lu.itertuples()]
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    thanh_ngang(ax, nh, lu.NDCG10_B.tolist(), [XANH] + [XAM] * (len(lu) - 1), dinh_dang="{:.4f}", xmax=0.7)
    ax.set_xlim(0.6, 0.66)
    for t, v in zip(ax.texts, lu.NDCG10_B.tolist()):                # truc bat dau 0,60 -> dat so sat dau cot
        t.set_x(v + 0.0006)
    ax.set_title(f"Hướng 1 – Chọn siêu tham số trên tập B ({len(lu)} cấu hình; xanh = được chọn)")
    ax.set_xlabel("NDCG@10 trên B (trục bắt đầu từ 0,60 để thấy chênh lệch nhỏ)")
    luu(fig, "h1_06_luoi_sieu_tham_so.png", "results/hanh_vi_toan_quoc_luoi.csv")


def mo_rong():
    # goi y vung theo thang (doc bang trong results/goi_y_vung.md)
    md = open(os.path.join(R, "goi_y_vung.md"), encoding="utf-8").read()
    nhom = {"tat ca": "Tất cả", "lan dau (khong vung truoc)": "Lần đầu (chưa biết vùng trước)",
            "co vung truoc": "Biết vùng đã đến trước"}
    cach = [("LightGBM day du", "LightGBM (đề xuất)", XANH), ("moc: Markov vung truoc", "Markov vùng trước", CAM),
            ("moc: pho bien", "Phổ biến", NGOC)]
    bang = {}
    for k in nhom:
        khoi = md.split(f"--- C / {k} ---", 1)[1].split("---", 1)[0]
        for c, _, _ in cach:
            m = re.search(rf"^{re.escape(c)}\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)", khoi, re.M)
            bang[(k, c)] = float(m.group(4)) if m else np.nan
    fig, ax = plt.subplots(figsize=(8.2, 3.8))
    x = np.arange(len(nhom))
    w = 0.26
    for j, (c, t, mau) in enumerate(cach):
        v = [bang[(k, c)] for k in nhom]
        ax.bar(x + (j - 1) * w, v, w, color=mau, label=t, edgecolor=NEN, linewidth=2)
        for xi, vi in zip(x + (j - 1) * w, v):
            if np.isfinite(vi):
                ax.text(xi, vi + 0.01, f"{vi:.3f}", ha="center", fontsize=8.5, color=CHU)
    ax.set_xticks(x, list(nhom.values()))
    ax.set_ylim(0, 0.62)
    ax.set_ylabel("NDCG@10 trên C")
    ax.grid(axis="y", color=LUOI_, lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=3, loc="upper right")
    ax.set_title("Mở rộng hướng 1 – Gợi ý vùng đến theo tháng (33 vùng)")
    luu(fig, "h1_07_goi_y_vung.png", "results/goi_y_vung.md")
    # nguoi den day cung di
    md = open(os.path.join(R, "lien_quan.md"), encoding="utf-8").read()
    khoi = md.split("## Kết quả trên C", 1)[1].split("##", 1)[0]
    # ten hang co the chua "|" (P(j | i)) -> khop 2 so o CUOI dong
    hang = [(m.group(1).strip(" *"), float(m.group(2))) for m in re.finditer(r"^\| (.+?) \| ([0-9.]+) \| [0-9.]+ \|$", khoi, re.M)]
    giu = {"Xác suất có điều kiện P(j | i)": "P(j | i) – app dùng", "LightGBM (đặc trưng thống kê từ A)": "LightGBM",
           "Chỉ nhúng mô tả (cos)": "Chỉ giống mô tả", "Phổ biến": "Phổ biến", "Ngẫu nhiên": "Ngẫu nhiên"}
    hang = [(giu[t], v) for t, v in hang if t in giu]
    fig, ax = plt.subplots(figsize=(8.2, 3.2))
    thanh_ngang(ax, [t for t, _ in hang], [v for _, v in hang], [XANH if "app" in t else XAM for t, _ in hang], xmax=0.75)
    ax.set_title("Mở rộng hướng 1 – “Người đến đây cũng đi” (NDCG@5 trên C)")
    ax.set_xlabel("NDCG@5")
    luu(fig, "h1_08_nguoi_den_cung_di.png", "results/lien_quan.md")


# ============================================================================ HUONG 2
def huong_2(f_chay_lai):
    d = pd.read_csv(os.path.join(R, "cosine_so_sanh_mo_hinh.csv"), encoding="utf-8-sig")
    d["mo_hinh"] = d.mo_hinh.astype(str).str.strip()
    chon = [("TF-IDF", "moc", "Chỉ TF-IDF (từ khóa)"), ("bkai", "+ TF-IDF", "PhoBERT gốc + TF-IDF"),
            ("e5", "+ TF-IDF", "e5 + TF-IDF"), ("bge-m3", "+ TF-IDF", "bge-m3 + TF-IDF"),
            ("AITeamVN", "+ TF-IDF", "AITeamVN + TF-IDF"), ("C", "+ TF-IDF", "PhoBERT tinh chỉnh toàn quốc (C) + TF-IDF"),
            ("A", "+ TF-IDF", "PhoBERT tinh chỉnh (A, app dùng) + TF-IDF")]
    hang = []
    for mh, cach, nhan in chon:
        x = d[(d.mo_hinh == mh) & d.cach.astype(str).str.startswith(cach)]
        if len(x):
            hang.append((nhan, float(x.nDCG5_user.iloc[0]), float(x.MRR_test_tour.iloc[0])))
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2), sharey=True)
    for ax, j, tieu, xm in [(axs[0], 1, "Câu người dùng thật – nDCG@5 (80 câu)", 0.75),
                            (axs[1], 2, "Câu mô tả tour – MRR (3.634 câu)", 0.85)]:
        thanh_ngang(ax, [h[0] for h in hang], [h[j] for h in hang], [XANH if "app" in h[0] else XAM for h in hang], xmax=xm)
        ax.set_title(tieu, fontsize=11)
    fig.suptitle("Hướng 2 – So khớp câu với địa điểm: so sánh mô hình nhúng câu (tập test)", x=0.01, ha="left",
                 fontweight="bold", fontsize=12.5)
    luu(fig, "h2_01_so_sanh_mo_hinh.png", "results/cosine_so_sanh_mo_hinh.csv – trọng số TF-IDF chọn trên dev / val")
    if f_chay_lai and os.path.exists(f_chay_lai):                      # cham lai mo hinh app (lan chay moi)
        c = pd.read_csv(f_chay_lai, encoding="utf-8-sig")
        tour = c[c.nhiem_vu == "test_tour"]
        user = c[c.nhiem_vu == "user_test"]
        def lay(cau_hinh, cach, cot, df):                             # khop DUNG ten cau hinh (khong khop mot phan)
            x = df[(df.cau_hinh == cau_hinh) & (df.cach.astype(str).str.strip() == cach)]
            return float(x[cot].iloc[-1]) if len(x) else np.nan
        bien = [("Chỉ TF-IDF", "TF-IDF", "moc", "moc"),
                ("PhoBERT tinh chỉnh – 1 vector", "A", "1 vector", "1 vector"),
                ("PhoBERT tinh chỉnh – 1 vector + TF-IDF", "A", "1 vector + TF-IDF a=0.8", "1 vector + TF-IDF a=0.5"),
                ("PhoBERT tinh chỉnh – nhiều vector", "A", "nhieu vector (max)", "nhieu vector (max)"),
                ("PhoBERT tinh chỉnh – nhiều vector + TF-IDF (cấu hình báo cáo)", "A",
                 "nhieu vector (max) + TF-IDF a=0.8", "nhieu vector (max) + TF-IDF a=0.8")]
        hang = [(t, lay(ch, cu_, "nDCG@5", user), lay(ch, ct_, "MRR", tour)) for t, ch, cu_, ct_ in bien]
        fig, axs = plt.subplots(1, 2, figsize=(12.5, 3.6), sharey=True)
        for ax, j, tieu, xm in [(axs[0], 1, "Câu người dùng – nDCG@5", 0.75), (axs[1], 2, "Câu mô tả tour – MRR", 0.85)]:
            v = [h[j] for h in hang]
            thanh_ngang(ax, [h[0] for h in hang], v, [XAM, "#86b6ef", "#86b6ef", "#86b6ef", XANH], xmax=xm)
            ax.set_title(tieu, fontsize=11)
        fig.suptitle("Hướng 2 – Chấm lại mô hình PhoBERT của app trên tập test (lần chạy mới)", x=0.01, ha="left",
                     fontweight="bold", fontsize=12.5)
        luu(fig, "h2_02_cham_lai_mo_hinh_app.png", os.path.relpath(f_chay_lai, HERE).replace("\\", "/"))


def so_sanh_ho():
    """train/huong1_hanh_vi/chay_song_song.py: 3 ho mo hinh xep hang (moi seed 1 cham) + thoi gian song song / tuan tu."""
    f = os.path.join(R, "so_sanh_song_song.csv")
    if not os.path.exists(f):
        return
    k = pd.read_csv(f, encoding="utf-8-sig")
    ho = [("LightGBM", "LightGBM (LambdaMART)", XANH), ("XGBoost", "XGBoost (rank:ndcg)", CAM),
          ("CatBoost", "CatBoost (YetiRank)", NGOC)]
    x = k[k.bien_the == "day du"]
    # 1. moi seed 1 cham, vach = trung binh
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    for i, (h, ten, mau) in enumerate(ho):
        v = x[x.ho == h]["NDCG@10"].to_numpy()
        y = len(ho) - 1 - i
        ax.scatter(v, np.full(len(v), y) + np.linspace(-0.12, 0.12, len(v)), s=46, color=mau, edgecolor=NEN, lw=1.5,
                   zorder=3)
        ax.plot([v.mean()] * 2, [y - 0.3, y + 0.3], color=CHU, lw=2, zorder=4)
        ax.text(v.max() + 0.0006, y, f"TB {v.mean():.4f} ± {v.std(ddof=1):.4f}", va="center", fontsize=9.5, color=CHU)
    ax.set_yticks(range(len(ho))[::-1], [t for _, t, _ in ho])
    ax.set_xlim(0.640, 0.660)
    ax.set_ylim(-0.6, len(ho) - 0.4)
    ax.grid(axis="x", color=LUOI_, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("NDCG@10 trên C (trục bắt đầu từ 0,64 – mỗi chấm = 1 seed, vạch đen = trung bình)")
    ax.set_title(f"Hướng 1 – Ba họ mô hình xếp hạng cho kết quả ngang nhau ({x.seed.nunique()} seed mỗi họ)")
    luu(fig, "h1_09_so_sanh_3_ho_mo_hinh.png", "results/so_sanh_song_song.csv – cùng dữ liệu, cùng chia A / B / C, "
        "tham số chọn trên B")
    # 2. thoi gian: moi lan train + song song so voi tuan tu
    md = open(os.path.join(R, "so_sanh_song_song.md"), encoding="utf-8").read()
    gd = [(m.group(1).strip(), float(m.group(2)), float(m.group(3)))
          for m in re.finditer(r"^\| ([12] – [^|]+) \| \d+ \| (\d+) \| (\d+) \|", md, re.M)]
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 3.4), gridspec_kw=dict(width_ratios=[1, 1.15]))
    tg = [x[x.ho == h].giay.mean() for h, _, _ in ho]
    thanh_ngang(axs[0], [t for _, t, _ in ho], tg, [m for _, _, m in ho], dinh_dang="{:.0f} s", xmax=max(tg))
    axs[0].set_title("Thời gian mỗi lần train (TB, 3 luồng CPU)", fontsize=11)
    axs[0].set_xlabel("giây")
    yy = np.arange(len(gd))[::-1]
    axs[1].barh(yy + 0.18, [g[2] for g in gd], 0.34, color=XAM, label="Nếu chạy tuần tự", edgecolor=NEN, lw=2)
    axs[1].barh(yy - 0.18, [g[1] for g in gd], 0.34, color=XANH, label="Chạy song song (joblib)", edgecolor=NEN, lw=2)
    for y_, (ten, ss, tt) in zip(yy, gd):
        axs[1].text(tt + 12, y_ + 0.18, f"{tt:.0f} s", va="center", fontsize=9, color=CHU)
        axs[1].text(ss + 12, y_ - 0.18, f"{ss:.0f} s  (×{tt / ss:.1f})", va="center", fontsize=9, color=CHU)
    axs[1].set_yticks(yy, ["Chọn tham số trên B" if g[0].startswith("1") else "Train cuối, chấm C" for g in gd])
    axs[1].set_xlim(0, max(g[2] for g in gd) * 1.25)
    axs[1].grid(axis="x", color=LUOI_, lw=0.8)
    axs[1].set_axisbelow(True)
    axs[1].tick_params(axis="y", length=0)
    axs[1].legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=9)
    axs[1].set_title("Tổng thời gian theo giai đoạn", fontsize=11, pad=24)
    axs[1].set_xlabel("giây")
    fig.suptitle("Hướng 1 – Thời gian train khi chạy song song nhiều mô hình", x=0.01, ha="left", fontweight="bold",
                 fontsize=12.5)
    luu(fig, "h1_10_thoi_gian_song_song.png", "results/so_sanh_song_song.md – máy 12 luồng CPU, 7,8 GB RAM; "
        "XGBoost / CatBoost 2 tiến trình, LightGBM 4 tiến trình")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--h2-chay-lai", default=None)
    a = ap.parse_args()
    os.makedirs(RA, exist_ok=True)
    huong_1()
    mo_rong()
    huong_2(a.h2_chay_lai)
    so_sanh_ho()

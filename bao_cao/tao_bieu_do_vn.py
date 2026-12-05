# -*- coding: utf-8 -*-
"""
Ve bieu do cho PHAN VIET NAM cua bao cao (cung phong cach tao_bieu_do_bao_cao.py) tu cac tep trong ../results/:
  vn1 Hit@10 theo mo hinh - du lieu tour (chia theo nhom tour, 5 seed)          <- tour_vn_nhom.csv
  vn2 Hit@10 theo vung (LightGBM / EASE / Markov / pho bien lan can)            <- tour_vn_nhom.csv
  vn3 Anh huong cua cach chia: theo nhom tour vs theo ngay (ro ri)            <- tour_vn_nhom.csv, tour_vn_ngay.csv
  vn4 Danh gia LICH TRINH: F1 / pairs-F1 theo phuong phap                      <- tour_lich_trinh.csv
  vn5 Nhan dien ten dia diem: do tu dien vs NER hoc may                        <- tour_ner_danh_gia.json
  vn6 Du lieu anh YFCC: mo hinh rieng vs mo hinh chung Viet Nam                 <- vn_chung2.csv
  vn7 Huong 2 - cosine cau nguoi dung: TF-IDF / e5 / PhoBERT (dung nguyen, tinh chinh) <- cosine_danh_gia.csv, cosine_cau_nguoi_dung.csv
  vn8 Huong 2 - cac buoc nang cap PhoBERT (nhieu vector, lai TF-IDF, huan luyen lai, cross-encoder) <- cosine_v2.csv
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_bieu_do_vn.py
"""

import json
import os

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
RA = os.path.join(HERE, "hinh")
os.makedirs(RA, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25, "axes.axisbelow": True})
MH = ["Popularity", "Pho bien lan can (15 km)", "Markov", "Item-CF", "EASE", "LightGBM Ranker (de xuat)"]
TEN = {"Popularity": "Phổ biến\ntoàn quốc", "Pho bien lan can (15 km)": "Phổ biến\nlân cận 15 km", "Markov": "Markov",
       "Item-CF": "Item-CF", "EASE": "EASE", "LightGBM Ranker (de xuat)": "LightGBM\n(đề xuất)"}
MAU = {"Popularity": "#c9d1d8", "Pho bien lan can (15 km)": "#a9b6c2", "Markov": "#5a7d9a", "Item-CF": "#8ea1b3",
       "EASE": "#7389a0", "LightGBM Ranker (de xuat)": "#0f6e77"}


def luu(fig, ten):
    fig.tight_layout()
    fig.savefig(os.path.join(RA, ten), dpi=170)
    plt.close(fig)
    print("  da ve", ten)


def main():
    nh = pd.read_csv(os.path.join(RES, "tour_vn_nhom.csv"), encoding="utf-8-sig")
    ng = pd.read_csv(os.path.join(RES, "tour_vn_ngay.csv"), encoding="utf-8-sig")
    tc = nh[nh.vung == "Tất cả"]

    # ---- vn1: Hit@10 theo mo hinh (tat ca vung)
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    g = tc.groupby("mo_hinh")["Hit@10"]
    m, s = g.mean().reindex(MH), g.std().reindex(MH)
    ax.bar(range(len(MH)), m, yerr=s, color=[MAU[x] for x in MH], capsize=3, error_kw=dict(lw=0.8))
    for i, (v, e) in enumerate(zip(m, s.fillna(0))):
        ax.text(i, v + e + 0.015, f"{v:.3f}", ha="center", fontsize=9)
    ax.set_xticks(range(len(MH)), [TEN[x] for x in MH], fontsize=9)
    ax.set_ylim(0, 1)
    ax.set_ylabel("Hit@10 (tập test)")
    ax.set_title("Dữ liệu lịch trình tour Việt Nam – Hit@10 theo mô hình\n(chia theo nhóm tour, trung bình 5 seed, "
                 "thanh sai số = độ lệch chuẩn)", fontsize=10.5, loc="left")
    luu(fig, "vn1_hit10_theo_mo_hinh.png")

    # ---- vn2: theo vung
    v = nh[nh.vung != "Tất cả"]
    n_test = v[v.mo_hinh == "LightGBM Ranker (de xuat)"].groupby("vung")["n_eval"].mean()
    thu_tu = n_test.sort_values(ascending=False).index.tolist()
    mh2 = ["Pho bien lan can (15 km)", "Markov", "EASE", "LightGBM Ranker (de xuat)"]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    w = 0.2
    for k, mm in enumerate(mh2):
        vals = [v[(v.vung == r) & (v.mo_hinh == mm)]["Hit@10"].mean() for r in thu_tu]
        ax.bar(np.arange(len(thu_tu)) + (k - 1.5) * w, vals, w, color=MAU[mm], label=TEN[mm].replace("\n", " "))
    ax.set_xticks(range(len(thu_tu)), [f"{r}\n(n={n_test[r]:.0f})" for r in thu_tu], fontsize=8.5)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Hit@10 (tập test)")
    ax.set_title("Hit@10 theo vùng – n = số mẫu test trung bình mỗi seed (vùng nhỏ dao động ±0,05–0,13)",
                 fontsize=10.5, loc="left")
    ax.legend(ncol=4, fontsize=8.5, frameon=False, loc="upper right")
    luu(fig, "vn2_hit10_theo_vung.png")

    # ---- vn3: chia theo nhom vs theo ngay
    mh3 = ["Markov", "EASE", "LightGBM Ranker (de xuat)"]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    for k, (ten, d, col) in enumerate([("Chia theo nhóm tour (báo cáo)", nh, "#0f6e77"),
                                       ("Chia theo ngày (rò rỉ tour gần trùng)", ng, "#d9a066")]):
        dd = d[d.vung == "Tất cả"].groupby("mo_hinh")["Hit@10"].mean().reindex(mh3)
        ax.bar(np.arange(3) + (k - 0.5) * 0.36, dd, 0.36, color=col, label=ten)
        for x, val in zip(np.arange(3) + (k - 0.5) * 0.36, dd):
            ax.text(x, val + 0.02, f"{val:.3f}", ha="center", fontsize=8.5)
    ax.set_xticks(range(3), [TEN[x].replace("\n", " ") for x in mh3])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Hit@10 (tập test)")
    ax.set_title("Chia tập sai làm kết quả bị thổi phồng", fontsize=10.5, loc="left")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    luu(fig, "vn3_chia_nhom_vs_ngay.png")

    # ---- vn4: danh gia lich trinh
    lt = pd.read_csv(os.path.join(RES, "tour_lich_trinh.csv"), encoding="utf-8-sig")
    pp = ["OR-Pop", "OR-Markov", "TopK-LightGBM", "OR-LightGBM-2buoc", "OR-Hybrid"]
    ten_pp = {"OR-Pop": "OR + phổ biến\n(không AI)", "OR-Markov": "OR + Markov", "TopK-LightGBM": "Chỉ LightGBM\n(không tối ưu)",
              "OR-LightGBM-2buoc": "OR + LightGBM", "OR-Hybrid": "OR-Hybrid\n(đề xuất)"}
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[2.2, 1]))
    ax = axs[0]
    for k, (cot, col, nhan) in enumerate([("F1", "#0f6e77", "F1 (tập địa điểm)"), ("pairsF1", "#7389a0", "pairs-F1 (thứ tự)")]):
        g = lt.groupby("phuong_phap")[cot]
        m, s = g.mean().reindex(pp), g.std().reindex(pp)
        ax.bar(np.arange(len(pp)) + (k - 0.5) * 0.38, m, 0.38, yerr=s, color=col, label=nhan, capsize=2,
               error_kw=dict(lw=0.8))
        if cot == "F1":
            for x, val, e in zip(np.arange(len(pp)) - 0.19, m, s.fillna(0)):
                ax.text(x, val + e + 0.008, f"{val:.3f}", ha="center", fontsize=8.5)
    ax.set_xticks(range(len(pp)), [ten_pp[x] for x in pp], fontsize=8.5)
    ax.set_ylim(0, 0.55)
    ax.set_ylabel("so với lịch trình tour thật")
    ax.set_title("Đánh giá lịch trình đề xuất (5 seed, ~200 ngày test/seed)", fontsize=10.5, loc="left")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    ax = axs[1]
    kt = lt.groupby("phuong_phap")["kha_thi"].mean().reindex(pp)
    ax.barh(range(len(pp)), kt * 100, color=["#0f6e77" if x >= 0.999 else "#c98a45" for x in kt])
    ax.set_yticks(range(len(pp)), [ten_pp[x].replace("\n", " ") for x in pp], fontsize=8.5)
    ax.set_xlim(0, 105)
    ax.set_xlabel("% lịch trình khả thi (đủ thời gian)")
    for i, val in enumerate(kt):
        ax.text(val * 100 + 1, i, f"{val:.0%}", va="center", fontsize=8.5)
    ax.set_title("Tính khả thi", fontsize=10.5, loc="left")
    luu(fig, "vn4_danh_gia_lich_trinh.png")

    # ---- vn5: NER
    ner = json.load(open(os.path.join(RES, "tour_ner_danh_gia.json"), encoding="utf-8"))
    ds = [("Dò từ điển (tour_chuoi)", "Do tu dien (tour_chuoi)", "#a9b6c2"),
          ("NER học máy (LogReg)", "NER LogReg (tung am tiet)", "#0f6e77")]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, kieu, tieu_de in [(axs[0], "nguyen_cum", "Khớp nguyên cụm"), (axs[1], "mot_phan", "Khớp một phần (chồng lấp)")]:
        for k, (nhan, khoa, col) in enumerate(ds):
            r = ner[khoa][kieu]
            vals = [r["precision"], r["recall"], r["f1"]]
            ax.bar(np.arange(3) + (k - 0.5) * 0.36, vals, 0.36, color=col, label=nhan)
            for x, val in zip(np.arange(3) + (k - 0.5) * 0.36, vals):
                ax.text(x, val + 0.015, f"{val:.2f}", ha="center", fontsize=8.5)
        ax.set_xticks(range(3), ["Precision", "Recall", "F1"])
        ax.set_ylim(0, 0.8)
        ax.set_title(tieu_de, fontsize=10.5, loc="left")
    axs[0].set_ylabel(f"so với nhãn in đậm ({ner['so_ngay_test']} ngày test)")
    axs[0].legend(fontsize=8.5, frameon=False, loc="upper left")
    luu(fig, "vn5_ner.png")

    # ---- vn6: YFCC rieng vs chung
    yc = pd.read_csv(os.path.join(RES, "vn_chung2.csv"), encoding="utf-8-sig")
    tp = ["ha_noi", "tp_hcm", "hoi_an_rong", "hue_rong"]
    ten_tp = {"ha_noi": "Hà Nội", "tp_hcm": "TP.HCM", "hoi_an_rong": "Hội An", "hue_rong": "Huế"}
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    for k, (bt, nhan, col) in enumerate([("rieng", "Mô hình riêng từng thành phố", "#a9b6c2"),
                                         ("chung_vn", "Mô hình chung Việt Nam", "#0f6e77")]):
        g = yc[yc.bien_the == bt].groupby("thanh_pho")["test_Hit@10"]
        m, s = g.mean().reindex(tp), g.std().reindex(tp)
        ax.bar(np.arange(4) + (k - 0.5) * 0.36, m, 0.36, yerr=s, color=col, label=nhan, capsize=2, error_kw=dict(lw=0.8))
        for x, val in zip(np.arange(4) + (k - 0.5) * 0.36, m):
            ax.text(x, val + 0.06, f"{val:.2f}", ha="center", fontsize=8.5)
    n = yc[yc.bien_the == "chung_vn"].groupby("thanh_pho")["n_test"].mean()
    ax.set_xticks(range(4), [f"{ten_tp[c]}\n(n={n[c]:.0f})" for c in tp])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Hit@10 (tập test)")
    ax.set_title("Dữ liệu ảnh YFCC100M – LightGBM, 5 seed", fontsize=10.5, loc="left")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    luu(fig, "vn6_yfcc_rieng_vs_chung.png")


def ve_vn7():
    a = pd.read_csv(os.path.join(RES, "cosine_danh_gia.csv"), encoding="utf-8-sig")
    b = pd.read_csv(os.path.join(RES, "cosine_cau_nguoi_dung.csv"), encoding="utf-8-sig")
    pp = ["TF-IDF + cosine", "e5 (dùng nguyên)", "e5 (tinh chỉnh trên tour)", "phobert (dùng nguyên)",
          "phobert (tinh chỉnh trên tour)"]
    nhan = ["TF-IDF", "e5\ndùng nguyên", "e5\ntinh chỉnh", "PhoBERT\ndùng nguyên", "PhoBERT\ntinh chỉnh"]
    mau = ["#a9b6c2", "#8ea1b3", "#5a7d9a", "#d9a066", "#0f6e77"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.0))
    v1 = a[a.kieu == "cung_vung"].set_index("phuong_phap").reindex(pp)["MRR"]
    v2 = b.set_index("phuong_phap").reindex(pp)["nDCG5"]
    for ax, v, td in [(axs[0], v1, "Câu mô tả trong tour (đã che tên), 1.143 câu – MRR, cùng vùng"),
                      (axs[1], v2, "40 câu kiểu người dùng nhập – nDCG@5, cùng vùng")]:
        ax.bar(range(5), v, color=mau)
        for i, x in enumerate(v):
            ax.text(i, x + 0.01, f"{x:.3f}", ha="center", fontsize=8.5)
        ax.set_xticks(range(5), nhan, fontsize=8.5)
        ax.set_ylim(0, 1)
        ax.set_title(td, fontsize=10, loc="left")
    fig.suptitle("Hướng 2 – so khớp câu với địa điểm bằng độ tương đồng cosine", fontsize=10.5, x=0.01, ha="left")
    luu(fig, "vn7_cosine.png")


def ve_vn8():
    """Cac buoc nang cap PhoBERT (tour_cosine_v2.py): MRR cau tour test va nDCG@5 tren 80 cau nguoi dung TEST."""
    d = pd.read_csv(os.path.join(RES, "cosine_v2.csv"), encoding="utf-8-sig")
    d = d.drop_duplicates(["phuong_phap", "nhiem_vu"], keep="last").set_index(["phuong_phap", "nhiem_vu"])
    v1 = "PhoBERT tinh chỉnh v1 – "
    b3 = "PhoBERT – dữ liệu sạch (lr 2e-05, 2 epoch) – nhiều vector (max)"
    b4 = "PhoBERT – sạch + âm khó (lr 2e-05, 2 epoch) – nhiều vector (max)"
    b5 = "PhoBERT – sạch + âm khó + nhiều epoch (lr 2e-05, 6 epoch) – nhiều vector (max)"
    b6 = "PhoBERT – + câu giả lập người dùng (lr 2e-05, 5 epoch) – nhiều vector (max)"
    hang = [("TF-IDF (mốc)", "TF-IDF (mốc)", "TF-IDF (mốc)"),
            ("PhoBERT dùng nguyên", "PhoBERT gốc – 1 vector / địa điểm", "PhoBERT gốc – 1 vector / địa điểm"),
            ("PhoBERT tinh chỉnh v1 (app cũ)", v1 + "1 vector / địa điểm", v1 + "1 vector / địa điểm"),
            ("B1 nhiều vector / địa điểm", v1 + "nhiều vector (max)", v1 + "nhiều vector (max)"),
            ("B2 v1 + TF-IDF (app mới)", v1 + "1 vector / địa điểm + TF-IDF (lai, a=0.4)",
             v1 + "1 vector / địa điểm + TF-IDF (lai, a=0.9)"),
            ("B3 huấn luyện lại, dữ liệu sạch", b3, b3),
            ("B4 + âm khó", b4, b4),
            ("B5 + 6 epoch, lô khác địa điểm", b5, b5),
            ("B6 + câu giả lập người dùng", b6, b6),
            ("B7 + xếp lại cross-encoder", "+ xếp lại cross-encoder (b=0.4)", "+ xếp lại cross-encoder (b=0.3)"),
            ("B8 bge-m3 dùng nguyên", "bge-m3 dùng nguyên – nhiều vector (max)",
             "bge-m3 dùng nguyên – nhiều vector (max) + TF-IDF (lai, a=0.8)"),
            ("B8 bge-m3 tinh chỉnh 4 lớp", "bge-m3 tinh chỉnh 4 lớp trên (4 epoch) – nhiều vector (max)",
             "bge-m3 tinh chỉnh 4 lớp trên (4 epoch) – nhiều vector (TB top-3) + TF-IDF (lai, a=0.7)")]
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.4), sharey=True)
    y = np.arange(len(hang))[::-1]
    for ax, cot, nv, ct, td in [(axs[0], 1, "tour_test", "MRR", "Câu mô tả tour test (1.143) – MRR"),
                                (axs[1], 2, "user_test", "nDCG@5", "80 câu người dùng TEST – nDCG@5")]:
        v = np.array([d.loc[(h[cot], nv), ct] for h in hang])
        mau = ["#0f6e77" if "app mới" in h[0] else ("#a9b6c2" if "mốc" in h[0] else "#7fa7b0") for h in hang]
        ax.barh(y, v, color=mau, height=0.62)
        for yi, x in zip(y, v):
            ax.text(x + 0.008, yi, f"{x:.3f}", va="center", fontsize=8.5)
        ax.set_xlim(0, 1.0)
        ax.set_title(td, fontsize=10, loc="left")
        ax.grid(axis="y", visible=False)
    axs[0].set_yticks(y, [h[0] for h in hang], fontsize=8.5)
    fig.suptitle("Hướng 2 – các bước nâng cấp mô hình nhúng câu (cùng vùng; tham số chọn trên val / 40 câu dev)",
                 fontsize=10.5, x=0.01, ha="left")
    luu(fig, "vn8_cosine_nang_cap.png")


if __name__ == "__main__":
    main()
    ve_vn7()
    ve_vn8()

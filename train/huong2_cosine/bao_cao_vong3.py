# -*- coding: utf-8 -*-
"""
TONG HOP KET QUA VONG 3 CHO BAO CAO (sau khi chay vong3_tong_hop.py diem ... + bang).
  md  (venv_sthgcn):  results/vong3_ket_qua_tung_mo_hinh.md - moi mo hinh tinh chinh: cau hinh, diem tung epoch,
                      epoch chon, thoi gian, ket qua test 3 thuoc do (goc / + TF-IDF / chenh so voi A, KTC 95 %),
                      cau tour them R@1 / R@5 / R@10; cuoi file: bang tong 15 mo hinh.
  ve  (.venv):        bao_cao/hinh_so_sanh/h2_vong3_duong_epoch.png - diem theo epoch cua 6 mo hinh tinh chinh.
CHAY:  python train/huong2_cosine/bao_cao_vong3.py md | ve
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NHAT_KY = os.path.join(HERE, "results", "vong3_nhat_ky_train")
CSV = os.path.join(HERE, "results", "cosine_vong3_tong_hop.csv")
TINH = ["A-tq", "e5-tq", "bkai-tq", "halong-tq", "gte-tq", "dvt-tq"]
so = lambda x: f"{x:.3f}".replace(".", ",")
ktc_s = lambda d, lo, hi: f"{'+' if d >= 0 else '−'}{so(abs(d))} [{so(lo).replace('-', '−')}; {so(hi).replace('-', '−')}]" + \
    (" \\*" if lo > 0 or hi < 0 else "")


def md():
    import vong3_tong_hop as V
    dl = V.nap()
    R = pd.read_csv(CSV, encoding="utf-8-sig").set_index("ma")
    _, dung, vung = dl.tap["test_tour"]

    def hang_tour(t):
        S = np.load(os.path.join(V.DIEM, f"{t}.npz"))["test_tour"]
        return np.array([int((np.where(dl.vung == vung[i], S[i], -np.inf) > S[i, dung[i]]).sum()) + 1
                         for i in range(len(dung))])

    L = ["# Hướng 2 – vòng 3: kết quả từng mô hình (cho báo cáo)", "",
         "> **Chưa đo sạch**: chạy sau khi tập test đã đóng băng và đã xem kết quả các vòng trước. "
         "Câu tổng hợp do Claude viết, **không phải người thật**. Chỉ dùng mô tả, không thay kết luận vòng 1.", "",
         f"Dữ liệu: câu tour train toàn quốc + {len(dl.tong['train'])} câu tổng hợp train (lặp {V.LAP_TONG} lần); "
         f"dev tổng hợp {len(dl.tong['dev'])} câu, test tổng hợp {len(dl.tong['test'])} câu (30 vùng, chia theo địa điểm đích); "
         f"80 câu người thật test (3 vùng); {len(dung)} câu tour test (33 vùng).",
         "Công thức tinh chỉnh chung: CachedMultipleNegativesRankingLoss, lô 32, lr 2e-5, đóng băng embedding từ vựng, "
         "tối đa 10 epoch, dừng sớm 2 epoch; chọn epoch theo trung bình (val MRR tour, nDCG@5 dev tổng hợp). "
         "nDCG@5 dev người thật chỉ theo dõi, không dùng để chọn.",
         "Kết quả test: mọi mô hình + TF-IDF (trọng số chọn trên dev tương ứng); Δ so với A (mô hình đang dùng), "
         "KTC 95 % bootstrap ghép cặp 2.000 lần; \\* = có ý nghĩa.", ""]
    hA = hang_tour("A")
    for t in TINH:
        nk = json.load(open(os.path.join(NHAT_KY, f"{t}.json"), encoding="utf-8"))
        r = R.loc[t]
        h = hang_tour(t)
        L += [f"## {r.mo_hinh} (`{t}`)", "",
              f"- Mô hình gốc: `{V.MO_HINH[nk['goc']][0]}`; lưu tại `{os.path.relpath(V.MO_HINH[t][0], HERE)}`",
              f"- Tham số được train: {nk['tham_so_train_trieu']} triệu; {nk['so_bo_ba']} bộ ba huấn luyện",
              f"- Epoch chọn: **{nk['epoch_chon']}** / {len(nk['epochs'])} epoch đã chạy; thời gian train {nk['tong_giay'] / 60:.0f} phút",
              "", "| Epoch | val MRR tour | nDCG@5 dev tổng hợp | Tiêu chí chọn | nDCG@5 dev người thật (theo dõi) |",
              "|---|---|---|---|---|"]
        for e in nk["epochs"]:
            b = "**" if e["epoch"] == nk["epoch_chon"] else ""
            L.append(f"| {b}{e['epoch']}{b} | {so(e['val_mrr_tour'])} | {so(e['dev_tong_hop_ndcg5'])} | "
                     f"{b}{so(e['tieu_chi'])}{b} | {so(e['dev_nguoi_that_ndcg5'])} |")
        L += ["", "| Tập test | Không TF-IDF | + TF-IDF | Δ so với A (KTC 95 %) |", "|---|---|---|---|"]
        for k, ten in [("user", "Câu người thật – nDCG@5"), ("tong", "Câu tổng hợp – nDCG@5"), ("tour", "Câu tour – MRR")]:
            L.append(f"| {ten} | {so(r[k + '_goc'])} | {so(r[k])} | {ktc_s(r['d_' + k], r['d_' + k + '_lo'], r['d_' + k + '_hi'])} |")
        L += ["", f"Câu tour (không TF-IDF): R@1 {so((h == 1).mean())}, R@5 {so((h <= 5).mean())}, R@10 {so((h <= 10).mean())} "
              f"(A: {so((hA == 1).mean())} / {so((hA <= 5).mean())} / {so((hA <= 10).mean())}).", ""]
    moc = json.load(open(CSV.replace(".csv", "_moc.json")))
    L += ["## Bảng tổng: 15 mô hình (mọi mô hình + TF-IDF)", "",
          "| Mô hình | Loại | Người thật nDCG@5 | Tổng hợp nDCG@5 | Tour MRR |", "|---|---|---|---|---|"]
    loai = {"chinh": "đang dùng", "tinh_chinh": "tinh chỉnh", "zero_shot": "không tinh chỉnh"}
    for t, r in R.sort_values("tour", ascending=False).iterrows():
        L.append(f"| {r.mo_hinh} | {loai[r.loai]} | {so(r.user)} | {so(r.tong)} | {so(r.tour)} |")
    L.append(f"| Chỉ TF-IDF | mốc | {so(moc['user'])} | {so(moc['tong'])} | {so(moc['tour'])} |")
    L += ["", "## Hình đi kèm (bao_cao/hinh_so_sanh/)", "",
          "- `h2_vong3_cot_mo_hinh_chinh.png` – cột, 7 mô hình × 3 thước đo",
          "- `h2_vong3_cot_cau_tour.png` – cột, chỉ câu tour",
          "- `h2_vong3_cau_tour.png` – chấm, câu tour trước / sau tinh chỉnh",
          "- `h2_vong3_cac_mo_hinh.png` – cột ngang, 15 mô hình × 3 thước đo",
          "- `h2_vong3_chenh_ktc.png` – chênh so với mô hình đang dùng, KTC 95 %",
          "- `h2_vong3_duong_epoch.png` – điểm theo epoch khi tinh chỉnh", ""]
    ra = os.path.join(HERE, "results", "vong3_ket_qua_tung_mo_hinh.md")
    open(ra, "w", encoding="utf-8").write("\n".join(L))
    print("ghi", ra)


def ve():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    R = pd.read_csv(CSV, encoding="utf-8-sig").set_index("ma")
    DUONG = [("val_mrr_tour", "val MRR câu tour", "#1baf7a", "-"), ("dev_tong_hop_ndcg5", "nDCG@5 dev tổng hợp", "#eb6834", "-"),
             ("dev_nguoi_that_ndcg5", "nDCG@5 dev người thật (chỉ theo dõi)", "#2a78d6", "--")]
    CHU, PHU = "#1f2937", "#6b7280"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#9ca3af",
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, axs = plt.subplots(2, 3, figsize=(13, 7), sharey=True)
    for ax, t in zip(axs.flat, TINH):
        nk = json.load(open(os.path.join(NHAT_KY, f"{t}.json"), encoding="utf-8"))
        e = pd.DataFrame(nk["epochs"])
        for k, _, mau, ls in DUONG:
            ax.plot(e.epoch, e[k], color=mau, lw=2, ls=ls, marker="o", ms=4.5)
        ax.axvline(nk["epoch_chon"], color=PHU, lw=1, ls=":")
        ax.text(nk["epoch_chon"], 0.41, f" chọn epoch {nk['epoch_chon']}", fontsize=8.5, color=PHU)
        ax.set_title(R.at[t, "mo_hinh"], loc="left", fontsize=10.5, fontweight="bold", color=CHU)
        ax.set_xticks(e.epoch)
        ax.set_ylim(0.4, 0.87)
        ax.grid(axis="y", color="#eceef1", lw=0.8)
        ax.yaxis.set_major_formatter(lambda v, p: f"{v:.2f}".replace(".", ","))
    for ax in axs[1]:
        ax.set_xlabel("Epoch", color=PHU)
    fig.suptitle("Điểm theo epoch khi tinh chỉnh toàn quốc + câu tổng hợp (tập dev / val)", x=0.012, ha="left",
                 fontsize=13, fontweight="bold", color=CHU)
    fig.legend(handles=[Line2D([], [], color=m, lw=2, ls=ls, marker="o", ms=4.5, label=l) for _, l, m, ls in DUONG],
               loc="upper left", bbox_to_anchor=(0.006, 0.95), ncol=3, frameon=False, fontsize=9.2)
    fig.text(0.012, 0.012, "Epoch chọn theo trung bình (val MRR câu tour, nDCG@5 dev tổng hợp); dừng sớm sau 2 epoch không cải thiện. "
             "Câu tổng hợp do Claude viết, không phải người thật. Vòng 3 – chưa đo sạch.", fontsize=8.2, color=PHU)
    fig.tight_layout(rect=(0, 0.03, 1, 0.9))
    ra = os.path.join(HERE, "bao_cao", "hinh_so_sanh", "h2_vong3_duong_epoch.png")
    fig.savefig(ra, dpi=200, facecolor="white")
    print("ghi", ra)


if __name__ == "__main__":
    {"md": md, "ve": ve}[sys.argv[1]]()

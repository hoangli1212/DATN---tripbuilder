# -*- coding: utf-8 -*-
"""
HUONG 2 - VONG 2 (CHUA DO SACH, 14/11/2026): so sanh MO HINH NHUNG CAU tren cung du lieu / cung danh gia voi
so_sanh_mo_hinh_toan_quoc.py, them KTC 95 % (bootstrap GHEP CAP 2.000 lan theo cau) cua chenh lech so voi mo hinh
chinh A (models/nhung_phobert_ba_vung_v2, dang dung trong ung dung).
  - Diem tung mo hinh: results/_diem_cosine/<ten>.npz (so_sanh_mo_hinh_toan_quoc.py diem <ten>, VONG2=1).
  - + TF-IDF: trong so a (luoi 0,1) CHON TREN user_dev (cau nguoi dung) / val (cau tour) - giong ham tong().
  - Test chi de bao cao. C va e5-tq (vong 1, mo hinh da xoa) lay so tu results/cosine_so_sanh_mo_hinh.md, khong co KTC.
Ra: results/cosine_vong2_ktc.csv/.md + bao_cao/hinh_so_sanh/h2_vong2_*.png
CHAY (tu tripbuilder):  ..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe train\\huong2_cosine\\bieu_do_vong2.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import os

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import json
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIEM = os.path.join(HERE, "results", "_diem_cosine")
OUT = os.path.join(HERE, "results", "cosine_vong2_ktc")
HINH = os.path.join(HERE, "bao_cao", "hinh_so_sanh")
SO_LAN, SEED = 2000, 0
# ten hien thi, loai (chinh / tinh_chinh / zero_shot), co dau tieng Viet can tach tu
TEN = {
    "A": ("PhoBERT tinh chỉnh 3 vùng (mô hình chính)", "chinh"),
    "halong-tq": ("Halong tinh chỉnh", "tinh_chinh"),
    "gte-tq": ("gte-multilingual tinh chỉnh", "tinh_chinh"),
    "gte-tq10": ("gte-multilingual tinh chỉnh (≤10 epoch)", "tinh_chinh"),
    "bkai": ("PhoBERT gốc bkai", "zero_shot"),
    "dvt-phobert": ("dangvantuan vietnamese-embedding", "zero_shot"),
    "halong": ("Halong embedding", "zero_shot"),
    "gte": ("gte-multilingual-base", "zero_shot"),
    "e5": ("multilingual-e5-base", "zero_shot"),
    "bge-m3": ("bge-m3", "zero_shot"),
    "AITeamVN": ("AITeamVN Embedding v1", "zero_shot"),
    "AITeamVN-v2": ("AITeamVN Embedding v2", "zero_shot"),
}
VONG1 = {"C": ("PhoBERT tinh chỉnh toàn quốc*", 0.7307, 0.5953), "e5-tq": ("e5 tinh chỉnh toàn quốc*", 0.7357, 0.5777)}
MAU = {"chinh": "#eb6834", "tinh_chinh": "#2a78d6", "zero_shot": "#9aa5b8", "vong1": "#c9d6ea", "co_so": "#d4d7dd"}
CHU, XAM = "#1f2937", "#6b7280"


def tung_cau_user(S, dl, k):
    """nDCG@5 TUNG cau nguoi dung - dung cong thuc TT.dg_user (ung vien = dia diem thuoc vung app)."""
    ten = dl.dd.ten.to_numpy()
    out = []
    for i, c in enumerate(dl.user[k]):
        idx = np.where(np.isin(dl.vung, list(TT.VUNG_APP.get(c["vung"], {c["vung"]}))))[0]
        tt = idx[np.argsort(-S[i, idx])]
        dung = [ten[t] in c["phu_hop"] for t in tt]
        dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
        idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
        out.append(dcg / idcg)
    return np.array(out)


def tung_cau_tour(S, dl, k):
    """1 / hang TUNG cau tour - dung cong thuc TB.dg_cau (xep hang trong cung vung)."""
    _, dung, vung = dl.tap[k]
    r = [int((np.where(dl.vung == vung[i], S[i], -np.inf) > S[i, dung[i]]).sum()) + 1 for i in range(len(dung))]
    return 1.0 / np.array(r)


def ktc(a, b):
    """chenh trung binh a - b, KTC 95 % bootstrap ghep cap."""
    rng = np.random.default_rng(SEED)
    d = a - b
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(SO_LAN)])
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    global TB, TT                                # ham tung_cau_user dung TT (nap tre: venv ve khong can torch)
    import train_ba_vung as TB
    import train_toan_quoc as TT
    dl = TT.DuLieu()
    Q = {"val": dl.tap["val"][0], "test_tour": dl.tap["test_tour"][0],
         "user_dev": [c["cau"] for c in dl.user["dev"]], "user_test": [c["cau"] for c in dl.user["test"]]}
    ztf = {k: TB.z(TB.tfidf(dl, v)) for k, v in Q.items()}
    luoi = np.round(np.arange(0, 1.01, 0.1), 1)
    kq = {}
    for t in TEN:
        f = os.path.join(DIEM, f"{t}.npz")
        if not os.path.exists(f):
            print("thieu", t)
            continue
        S = dict(np.load(f))
        Z = {k: TB.z(v) for k, v in S.items()}
        au = max(luoi, key=lambda a: TT.dg_user(a * Z["user_dev"] + (1 - a) * ztf["user_dev"], dl, "dev")["nDCG@5"])
        ac = max(luoi, key=lambda a: TB.dg_cau(a * Z["val"] + (1 - a) * ztf["val"], dl, "val")["MRR"])
        kq[t] = dict(a_user=au, a_tour=ac,
                     u_raw=tung_cau_user(S["user_test"], dl, "test"),
                     u_tf=tung_cau_user(au * Z["user_test"] + (1 - au) * ztf["user_test"], dl, "test"),
                     t_raw=tung_cau_tour(S["test_tour"], dl, "test_tour"),
                     t_tf=tung_cau_tour(ac * Z["test_tour"] + (1 - ac) * ztf["test_tour"], dl, "test_tour"))
        print(f"{t:<12} a {au}/{ac}  user nDCG@5 {kq[t]['u_raw'].mean():.3f} -> +TF-IDF {kq[t]['u_tf'].mean():.3f} | "
              f"tour MRR {kq[t]['t_raw'].mean():.3f} -> {kq[t]['t_tf'].mean():.3f}", flush=True)
    tf_u = tung_cau_user(ztf["user_test"], dl, "test")
    tf_t = tung_cau_tour(ztf["test_tour"], dl, "test_tour")
    rows = []
    for t, v in kq.items():
        du, dlo, dhi = ktc(v["u_tf"], kq["A"]["u_tf"])
        dt, tlo, thi = ktc(v["t_tf"], kq["A"]["t_tf"])
        rows.append(dict(ma=t, mo_hinh=TEN[t][0], loai=TEN[t][1], a_user=v["a_user"], a_tour=v["a_tour"],
                         nDCG5_user=round(v["u_raw"].mean(), 4), nDCG5_user_tfidf=round(v["u_tf"].mean(), 4),
                         d_user=round(du, 4), d_user_lo=round(dlo, 4), d_user_hi=round(dhi, 4),
                         MRR_tour=round(v["t_raw"].mean(), 4), MRR_tour_tfidf=round(v["t_tf"].mean(), 4),
                         d_tour=round(dt, 4), d_tour_lo=round(tlo, 4), d_tour_hi=round(thi, 4)))
    R = pd.DataFrame(rows)
    R.to_csv(OUT + ".csv", index=False, encoding="utf-8-sig")
    md = ["# Hướng 2 – vòng 2: so sánh mô hình nhúng câu, KTC 95 % so với mô hình chính (CHƯA ĐO SẠCH)", "",
          "Chạy 14/11/2026, **sau** khi tập test đã đóng băng và đã xem kết quả vòng 1 → chưa đo sạch, chỉ dùng mô tả. "
          f"Trọng số TF-IDF chọn trên dev người dùng / val tour; test: {len(Q['user_test'])} câu người dùng (nDCG@5), "
          f"{len(Q['test_tour'])} câu tour (MRR). Δ = mô hình − A (cả hai + TF-IDF), bootstrap ghép cặp {SO_LAN} lần.",
          f"Mốc chỉ TF-IDF: nDCG@5 {tf_u.mean():.4f}, MRR tour {tf_t.mean():.4f}. C và e5-tq: số vòng 1 "
          "(`cosine_so_sanh_mo_hinh.md`), mô hình đã xóa nên không có KTC.", "", R.to_string(index=False), ""]
    open(OUT + ".md", "w", encoding="utf-8").write("\n".join(md))
    json.dump({"tf_u": float(tf_u.mean()), "tf_t": float(tf_t.mean())}, open(OUT + "_moc.json", "w"))
    print("ghi", OUT + ".csv  -> ve bang .venv:  python train/huong2_cosine/bieu_do_vong2.py --ve")


def vn(x, n=3):
    return f"{x:.{n}f}".replace(".", ",").replace("-", "−")


def ve(R, tf_u, tf_t):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.transforms import blended_transform_factory
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": "#9aa0a8"})
    os.makedirs(HINH, exist_ok=True)
    # ---- Hinh 1: nDCG@5 nguoi dung + MRR tour (ca hai + TF-IDF), them 2 mo hinh vong 1 va moc TF-IDF
    d = [(r.mo_hinh, r.nDCG5_user_tfidf, r.MRR_tour_tfidf, r.loai) for r in R.itertuples()]
    d += [(n, u, m, "vong1") for n, m, u in VONG1.values()]
    d += [("Chỉ TF-IDF", tf_u, tf_t, "co_so")]
    d.sort(key=lambda x: x[1])
    fig, axs = plt.subplots(1, 2, figsize=(12, 0.42 * len(d) + 1.8), sharey=True)
    y = np.arange(len(d))
    for ax, j, tieu_de, gh in ((axs[0], 1, "nDCG@5 – 80 câu người dùng (test)", 0.72),
                               (axs[1], 2, "MRR – 3.634 câu mô tả tour (test)", 0.85)):
        ax.barh(y, [x[j] for x in d], color=[MAU[x[3]] for x in d], height=0.64)
        for yi, x in zip(y, d):
            ax.text(x[j] + 0.006, yi, vn(x[j]), va="center", fontsize=8.6, color=CHU,
                    fontweight="bold" if x[3] == "chinh" else "normal")
        ax.set_xlim(0, gh)                                 # cot bat dau tu 0 (chenh nho xem hinh KTC)
        ax.set_title(tieu_de, fontsize=10.5, loc="left", fontweight="bold", color=CHU)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axs[0].set_yticks(y, [x[0] for x in d], fontsize=8.8)
    for t, x in zip(axs[0].get_yticklabels(), d):
        if x[3] == "chinh":
            t.set_fontweight("bold")
    ten_loai = {"chinh": "Mô hình chính (đang dùng)", "tinh_chinh": "Tinh chỉnh vòng 2", "zero_shot": "Không tinh chỉnh",
                "vong1": "Tinh chỉnh vòng 1 (*số cũ)", "co_so": "Cơ sở"}
    fig.legend(handles=[Patch(color=MAU[k], label=v) for k, v in ten_loai.items()], loc="lower center", ncol=5,
               frameon=False, fontsize=8.6, bbox_to_anchor=(0.55, -0.045))
    fig.suptitle("Hướng 2 – So sánh mô hình nhúng câu (mọi mô hình + TF-IDF; vòng 2, chưa đo sạch)", x=0.01, ha="left",
                 fontsize=11.5, fontweight="bold", color=CHU)
    fig.tight_layout()
    fig.savefig(os.path.join(HINH, "h2_vong2_cac_mo_hinh.png"), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    # ---- Hinh 2: chenh so voi mo hinh chinh, KTC 95 %
    e = R[R.ma != "A"].sort_values("d_user").reset_index(drop=True)
    fig, axs = plt.subplots(1, 2, figsize=(12, 0.45 * len(e) + 1.6), sharey=True)
    y = np.arange(len(e))
    for ax, c, tieu_de in ((axs[0], "user", "Δ nDCG@5 câu người dùng so với mô hình chính"),
                           (axs[1], "tour", "Δ MRR câu tour so với mô hình chính")):
        for i, r in e.iterrows():
            v, lo, hi = r[f"d_{c}"], r[f"d_{c}_lo"], r[f"d_{c}_hi"]
            co = lo > 0 or hi < 0
            mau = MAU[r.loai] if r.loai != "zero_shot" else "#6b7a90"
            ax.plot([lo, hi], [i, i], color=mau, lw=2.4, solid_capstyle="round")
            ax.plot(v, i, "o", ms=7, mfc=mau if co else "white", mec=mau, mew=1.6)
            ax.text(0.99, i, f"{vn(v)} [{vn(lo)}; {vn(hi)}]" + (" *" if co else ""), va="center", ha="right",
                    fontsize=8, color=CHU, transform=blended_transform_factory(ax.transAxes, ax.transData))
        ax.axvline(0, color=MAU["chinh"], lw=1.3)
        ax.set_title(tieu_de, fontsize=10.5, loc="left", fontweight="bold", color=CHU)
        lo_, hi_ = e[f"d_{c}_lo"].min(), e[f"d_{c}_hi"].max()
        ax.set_xlim(lo_ - (hi_ - lo_) * 0.05, hi_ + (hi_ - lo_) * 0.85)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−")))
    axs[0].set_yticks(y, e.mo_hinh, fontsize=8.8)
    fig.text(0.01, -0.02, "Vạch: KTC 95 % bootstrap ghép cặp 2.000 lần theo câu; chấm đặc và * = khác mô hình chính có ý "
             "nghĩa. Mọi mô hình + TF-IDF, trọng số chọn trên dev. Vòng 2 – chưa đo sạch.", fontsize=8.4, color=XAM)
    fig.tight_layout()
    fig.savefig(os.path.join(HINH, "h2_vong2_chenh_ktc.png"), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("ghi h2_vong2_cac_mo_hinh.png, h2_vong2_chenh_ktc.png")


if __name__ == "__main__":
    if "--ve" in sys.argv:                       # buoc 2 (venv co matplotlib): doc csv da tinh
        m = json.load(open(OUT + "_moc.json"))
        ve(pd.read_csv(OUT + ".csv", encoding="utf-8-sig"), m["tf_u"], m["tf_t"])
    else:
        main()

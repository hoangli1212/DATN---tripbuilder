# -*- coding: utf-8 -*-
"""
KIEM CHUNG MO HINH CHUNG CAT TREN CAU NGUOI DUNG THAT (khong phai cau tour) - dung CHINH lop TimKiemCau cua app.

Tap: 121 cau nguoi dung co nhan dia diem phu hop (du_lieu_train/ba_vung/cau_hoi_nguoi_dung_ba_vung.json; dev 41 / test 80),
156 dia diem app ba vung (ung_dung/vector_dia_diem.npz). Xep hang trong vung cua cau (nhu chon_cau_hinh_app.py): nDCG@5,
P@1, MRR. Khong chinh tham so tren tap nay (tham so chon tren val cau tour - chung_cat_tim_kiem.py) -> ca dev va test
deu la kiem chung doc lap; bao cao test. Them ban go KHONG DAU (cung cau, bo dau). Khong xep hang lai (reranker) cho moi
cach de so sanh cong bang. Bootstrap theo cau (2.000 lan).
Can may chu nhung cau dang chay. Ra: results/chung_cat_nguoi_dung.md
CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/danh_gia_chung_cat_nguoi_dung.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
from tim_kiem_cau import TimKiemCau, bo_dau  # noqa: E402


def main():
    z = np.load(os.path.join(HERE, "ung_dung", "vector_dia_diem.npz"), allow_pickle=True)
    tk = TimKiemCau(z)
    u = json.load(open(os.path.join(HERE, "du_lieu_train", "ba_vung", "cau_hoi_nguoi_dung_ba_vung.json"), encoding="utf-8"))
    ten, vung = z["ten"], z["vung"]

    def cham(cau_ds, ep):
        kq = []
        for cau, c in cau_ds:
            m = vung == c["vung"]
            s, _, _ = tk.diem(cau, m, ep)
            tt = np.where(m)[0]
            tt = tt[np.argsort(-s[tt])]
            dung = [ten[t] in c["phu_hop"] for t in tt]
            dcg = sum(d / np.log2(n + 2) for n, d in enumerate(dung[:5]))
            idcg = sum(1 / np.log2(n + 2) for n in range(min(5, len(c["phu_hop"]))))
            kq.append((dcg / idcg, float(dung[0]), next((1 / (n + 1) for n, d in enumerate(dung) if d), 0.0)))
        return np.array(kq)

    CACH = {"TF-IDF có dấu (dự phòng cũ)": "tf", "Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới)": "chung_cat",
            "e5 + TF-IDF (có máy chủ)": "nhung", "App tự chọn (sau thay đổi)": None}
    dong, R = [], {}
    for tap in ("dev", "test"):
        ds = [c for c in u if c["tap"] == tap]
        for kieu, cau_ds in (("có dấu", [(c["cau"], c) for c in ds]), ("không dấu", [(bo_dau(c["cau"]), c) for c in ds])):
            for ten_c, ep in CACH.items():
                r = cham(cau_ds, ep)
                R[(tap, kieu, ten_c)] = r
                dong.append(dict(tap=tap, kieu=kieu, cach=ten_c, n=len(r), nDCG5=r[:, 0].mean(), P1=r[:, 1].mean(),
                                 MRR=r[:, 2].mean()))
    D = pd.DataFrame(dong)
    print(D.to_string(index=False))

    def bs(a, b, n=2000):
        rng = np.random.default_rng(0)
        x = a - b
        v = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
        return x.mean(), np.percentile(v, 2.5), np.percentile(v, 97.5)
    so = []
    for kieu in ("có dấu", "không dấu"):
        for a_, b_ in (("Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới)", "TF-IDF có dấu (dự phòng cũ)"),
                       ("Mô hình chưng cất + TF-IDF bỏ dấu (dự phòng mới)", "e5 + TF-IDF (có máy chủ)")):
            d, lo, hi = bs(R[("test", kieu, a_)][:, 0], R[("test", kieu, b_)][:, 0])
            so.append(f"- {kieu}: chưng cất − {b_.split(' (')[0]}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]"
                      + (" *" if lo > 0 or hi < 0 else ""))

    def md(df):
        h = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            h.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(h)
    T = D[D.tap == "test"].drop(columns="tap")
    out = ["# Kiểm chứng mô hình chưng cất trên câu người dùng thật", "",
           "121 câu người dùng có nhãn (dev 41 / test 80), 156 địa điểm app ba vùng; xếp hạng trong vùng của câu; "
           "không chỉnh tham số trên tập này (tham số chọn trên val câu tour – `chung_cat_tim_kiem.py`). Không xếp hạng "
           "lại cho mọi cách. Dùng chính lớp `ung_dung/tim_kiem_cau.py` của app.", "",
           "## Test (80 câu)", "", md(T), "", "Chênh nDCG@5 trên test (bootstrap theo câu, KTC 95 %):", "", *so, "",
           "## Dev (41 câu, tham khảo)", "", md(D[D.tap == "dev"].drop(columns="tap")), "",
           "Hạn chế: 80 câu, ba vùng; khoảng tin cậy rộng."]
    open(os.path.join(HERE, "results", "chung_cat_nguoi_dung.md"), "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(so))
    print("ghi results/chung_cat_nguoi_dung.md")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
SO SANH 15 MO HINH NHUNG TREN CAU MO TA TOUR (du lieu chinh dung de tinh chinh) - cho muc 4.4.3 cua bao cao.
Dung lai DIEM DA LUU cua vong 3 (results/_diem_vong3/*.npz, vong3_tong_hop.py diem) - KHONG chay lai mo hinh nao.
Moi mo hinh: diem = a * z(cos) + (1 - a) * z(TF-IDF), a = trong so DA CHON TREN VAL (cot tour_a cua
results/cosine_vong3_tong_hop.csv, giong het cot MRR cua bang 4.8) -> tren 3.634 cau tour test (33 vung):
MRR, R@1, R@5, R@10 (hang cua dia diem dung trong vung cua cau); chenh MRR so voi PhoBERT ba vung (A) + KTC 95 %
bootstrap ghep cap 2.000 lan (ham ktc cua vong3_tong_hop.py, cung seed) -> kiem tra khop voi cot d_tour cua csv.
Chua do sach (vong 3 chay sau khi tap test da dong bang) - chi mo ta.
Ra: results/vong3_cau_tour.csv, results/vong3_cau_tour.md
CHAY (venv_sthgcn, tu thu muc tripbuilder):  python train/huong2_cosine/bao_cao_cau_tour.py
"""
import os as _os, sys as _sys
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import os

import numpy as np
import pandas as pd

import vong3_tong_hop as V

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    dl = V.nap()
    Q = V.cau_hoi(dl)
    ztf = V.TB.z(V.TB.tfidf(dl, Q["test_tour"]))
    R = pd.read_csv(V.OUT + ".csv", encoding="utf-8-sig").set_index("ma")
    _, dung, vung = dl.tap["test_tour"]

    def hang(S):
        return np.array([int((np.where(dl.vung == vung[i], S[i], -np.inf) > S[i, dung[i]]).sum()) + 1
                         for i in range(len(dung))])
    H = {}
    for t in R.index:
        Z = V.TB.z(np.load(os.path.join(V.DIEM, f"{t}.npz"))["test_tour"])
        a = float(R.at[t, "tour_a"])
        H[t] = hang(a * Z + (1 - a) * ztf)
    H["TF-IDF"] = hang(ztf)
    rows = []
    for t, h in H.items():
        rr = 1.0 / h
        r = dict(ma=t, mo_hinh=R.at[t, "mo_hinh"] if t in R.index else "Chỉ TF-IDF",
                 loai=R.at[t, "loai"] if t in R.index else "co_so", a=float(R.at[t, "tour_a"]) if t in R.index else 0.0,
                 MRR=rr.mean(), R1=(h == 1).mean(), R5=(h <= 5).mean(), R10=(h <= 10).mean())
        d, lo, hi = V.ktc(rr, 1.0 / H["A"])
        r.update(d=d, lo=lo, hi=hi)
        if t in R.index:
            assert abs(r["MRR"] - R.at[t, "tour"]) < 1e-3, (t, r["MRR"], R.at[t, "tour"])
        rows.append(r)
    D = pd.DataFrame(rows).sort_values("MRR", ascending=False)
    D.to_csv(os.path.join(HERE, "results", "vong3_cau_tour.csv"), index=False, encoding="utf-8-sig")
    so = lambda x: f"{x:.3f}".replace(".", ",")
    md = ["# Câu mô tả tour: 15 mô hình nhúng (CHƯA ĐO SẠCH)", "",
          f"{len(dung)} câu tour test, 33 vùng; xếp hạng trong vùng của câu; mọi mô hình + TF-IDF với trọng số a chọn trên val. "
          "Δ MRR so với PhoBERT ba vùng (bản cũ), KTC 95 % bootstrap ghép cặp 2.000 lần.", "",
          "| Mô hình | a | MRR | R@1 | R@5 | R@10 | Δ MRR (KTC 95 %) |", "|---|---|---|---|---|---|---|"]
    for r in D.itertuples():
        md.append(f"| {r.mo_hinh} | {so(r.a)[:3]} | {so(r.MRR)} | {so(r.R1)} | {so(r.R5)} | {so(r.R10)} | "
                  f"{r.d:+.3f} [{r.lo:+.3f}; {r.hi:+.3f}]{' *' if r.lo > 0 or r.hi < 0 else ''} |")
    open(os.path.join(HERE, "results", "vong3_cau_tour.md"), "w", encoding="utf-8").write("\n".join(md))
    print(D.drop(columns=["loai"]).round(3).to_string(index=False))


if __name__ == "__main__":
    main()

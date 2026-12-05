# -*- coding: utf-8 -*-
"""
PHAN TICH THU NGHIEM SO SANH MU 2 LICH (web: tab "So sanh hai lich"; bang so_sanh trong ung_dung/du_lieu_app/hanh_vi.db).

Moi lan: cung yeu cau, 2 lich do 2 cau hinh, thu tu ngau nhien, nguoi dung cham sao (1-5) tung lich va chon lich muon di
(hoac "nhu nhau"). Chi dung phien DONG Y. Bo cac lan 2 lich giong het (jaccard = 1) khi kiem dinh lua chon.
HAI THU NGHIEM:
  1. day_du / chi_pho_bien    : mo hinh hanh vi + ma tran cung ngay trong bo lap lich (giong ablation offline)
  2. ca_nhan / khong_ca_nhan  : ho so ca nhan dung tu ~10 diem nguoi dung danh dau thich / khong thich
CHI SO (moi thu nghiem):
  - ty le chon cau hinh thu nhat trong cac lan co chon (bo "nhu nhau"), KTC 95 % Wilson; kiem dinh dau chinh xac 2 phia
  - chenh sao ghep cap: TB, KTC 95 % bootstrap theo NGUOI (phien), Wilcoxon signed-rank
  - theo vung; theo muc khac nhau giua 2 lich (jaccard); thien lech vi tri (ty le chon lich o vi tri 1)
  - TOM TAT THEO NGUOI (moi phien 1 phieu = da so lua chon cua phien) -> tranh 1 nguoi lam nhieu luot chiem uu the
  - thu nghiem 2: so diem da danh dau nam trong moi lich; tach HIEU UNG TRUC TIEP (lich ca nhan chua them diem vua thich)
    va KHAI QUAT (khac nhau chi o diem chua danh dau)
Ra: results/so_sanh_nguoi_dung.md
CHAY (tu thu muc tripbuilder):  python train/danh_gia_app/phan_tich_so_sanh.py [--ra duong_dan.md]
  (bien moi truong HANH_VI_DB = co so du lieu khac, vd ban chay thu)
"""
import argparse
import json
import os
import sys

import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(GOC, "ung_dung"))
from ghi_hanh_vi import DB, doc_so_sanh, kiem_dinh_dau  # noqa: E402

THI_NGHIEM = [("day_du", "chi_pho_bien", "Đầy đủ (app hiện tại)", "Chỉ phổ biến + luật",
               "Thí nghiệm 1 – Mô hình hành vi trong bộ lập lịch",
               "Cùng yêu cầu; một lịch do app hiện tại lập, một lịch bỏ mô hình hành vi và ma trận cùng ngày (chỉ mức nổi "
               "tiếng + luật thực tế)."),
              ("ca_nhan", "khong_ca_nhan", "Có hồ sơ cá nhân", "Không có hồ sơ",
               "Thí nghiệm 2 – Cá nhân hóa",
               "Người dùng đánh dấu 👍 / 👎 khoảng 10 địa điểm của vùng; cả hai lịch dùng cấu hình đầy đủ, một lịch có hệ số "
               "cá nhân từ hồ sơ vừa dựng (`ca_nhan_hoa.HoSo`), một lịch không.")]


def wilson(k, n, z=1.96):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    t = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p + z * z / (2 * n) - t) / (1 + z * z / n), (p + z * z / (2 * n) + t) / (1 + z * z / n)


def phan_tich(d, A, B, ten_A, ten_B):
    """cac muc bao cao cho 1 thu nghiem (cap cau hinh A / B) -> danh sach dong markdown."""
    d = d[d.cau_hinh_1.isin([A, B]) & d.cau_hinh_2.isin([A, B])].copy()
    if d.empty:
        return ["**Chưa có dữ liệu.**", ""]
    TEN = {A: ten_A, B: ten_B}
    khac = d[d.jaccard < 1.0]
    co_chon = khac[khac.chon_cau_hinh != "nhu_nhau"]
    k, n = int((co_chon.chon_cau_hinh == A).sum()), len(co_chon)
    lo, hi = wilson(k, n)
    md = ["### Tổng quan", "",
          f"- {len(d)} lượt so sánh từ {d.ma_phien.nunique()} người (phiên); {int((d.jaccard >= 1).sum())} lượt hai lịch "
          f"giống hệt (bỏ khi kiểm định lựa chọn); độ trùng điểm trung bình giữa hai lịch (Jaccard) {d.jaccard.mean():.2f}.",
          f"- Thời gian xem trung vị mỗi lượt: {d.giay_xem.median():.0f} giây.", "",
          "### Lựa chọn lịch muốn đi (theo lượt)", "",
          "| | Số lượt |", "|---|---|",
          f"| Chọn {TEN[A]} | {k} |", f"| Chọn {TEN[B]} | {n - k} |",
          f"| Như nhau | {int((khac.chon_cau_hinh == 'nhu_nhau').sum())} |", "",
          f"- Tỷ lệ chọn **{TEN[A]}** trong các lượt có chọn: **{k / n:.1%}** (KTC 95 % Wilson [{lo:.1%}; {hi:.1%}])"
          if n else "- Chưa có lượt nào chọn hẳn một lịch.",
          f"- Kiểm định dấu chính xác hai phía: p = {kiem_dinh_dau(k, n - k):.4f}", ""]
    # ---- theo nguoi: moi phien 1 phieu
    ph = co_chon.groupby("ma_phien").chon_cau_hinh.agg(lambda s: (s == A).mean())
    ka, kb = int((ph > 0.5).sum()), int((ph < 0.5).sum())
    md += ["### Theo người (mỗi người một phiếu theo đa số lượt của họ)", "",
           f"- Nghiêng về {TEN[A]}: {ka} người · nghiêng về {TEN[B]}: {kb} · cân bằng: {int((ph == 0.5).sum())}",
           f"- Kiểm định dấu: p = {kiem_dinh_dau(ka, kb):.4f}", ""]
    # ---- chenh sao ghep cap
    s = d.dropna(subset=[f"diem_{A}", f"diem_{B}"]).copy()
    s["chenh"] = s[f"diem_{A}"] - s[f"diem_{B}"]
    if len(s):
        rng = np.random.default_rng(0)
        nguoi = s.groupby("ma_phien").chenh.apply(list)
        bs = []
        for _ in range(2000):                                   # bootstrap theo NGUOI (cac luot cua 1 nguoi phu thuoc)
            chon_ = rng.integers(0, len(nguoi), len(nguoi))
            bs.append(np.mean([x for i in chon_ for x in nguoi.iloc[i]]))
        blo, bhi = np.percentile(bs, [2.5, 97.5])
        try:
            from scipy.stats import wilcoxon
            p_w = wilcoxon(s.chenh, zero_method="wilcox").pvalue if (s.chenh != 0).sum() >= 1 else float("nan")
        except Exception:                                        # noqa: BLE001
            p_w = float("nan")
        md += ["### Điểm sao (1–5)", "",
               "| Cấu hình | Sao trung bình |", "|---|---|",
               f"| {TEN[A]} | {s[f'diem_{A}'].mean():.2f} |", f"| {TEN[B]} | {s[f'diem_{B}'].mean():.2f} |", "",
               f"- Chênh ghép cặp ({TEN[A]} − {TEN[B]}): **{s.chenh.mean():+.2f}** sao, KTC 95 % bootstrap theo người "
               f"[{blo:+.2f}; {bhi:+.2f}]; Wilcoxon signed-rank p = {p_w:.4f} (n = {len(s)} lượt).", ""]
    # ---- thien lech vi tri + theo nhom
    md += ["### Kiểm tra thiên lệch vị trí", "",
           f"- Tỷ lệ chọn lịch ở **vị trí 1** (trong các lượt có chọn): {(co_chon.chon == 1).mean():.1%} "
           f"(n = {n}); {TEN[A]} ở vị trí 1 trong {(d.cau_hinh_1 == A).mean():.1%} lượt.", ""]
    yc = [json.loads(y) for y in co_chon.yeu_cau]
    co_chon = co_chon.assign(vung=[y.get("vung") for y in yc],
                             nhom_khac=np.where(co_chon.jaccard >= 0.7, "giống nhiều (Jaccard ≥ 0,7)",
                                                "khác nhiều (Jaccard < 0,7)"))
    nhom = [("vung", "Theo vùng"), ("nhom_khac", "Theo mức khác nhau giữa hai lịch")]
    if A == "ca_nhan":
        # HIEU UNG TRUC TIEP / KHAI QUAT: lich ca nhan co chua NHIEU diem nguoi dung vua danh dau thich hon khong?
        hon = [y.get("dem", {}).get(A, {}).get("thich", 0) - y.get("dem", {}).get(B, {}).get("thich", 0) for y in yc]
        co_chon = co_chon.assign(truc_tiep=np.where(np.array(hon) > 0, "lịch cá nhân có thêm điểm vừa 👍",
                                                    "không thêm điểm vừa 👍 (chỉ khác ở điểm chưa đánh dấu)"))
        nhom.append(("truc_tiep", "Hiệu ứng trực tiếp hay khái quát"))
        dem = [json.loads(x).get("dem", {}) for x in d.yeu_cau]
        tb = lambda ch, c: np.mean([x.get(ch, {}).get(c, 0) for x in dem])  # noqa: E731
        md += ["### Điểm đã đánh dấu nằm trong lịch (trung bình mỗi lượt)", "",
               "| Cấu hình | Điểm 👍 trong lịch | Điểm 👎 trong lịch |", "|---|---|---|",
               f"| {TEN[A]} | {tb(A, 'thich'):.2f} | {tb(A, 'che'):.2f} |",
               f"| {TEN[B]} | {tb(B, 'thich'):.2f} | {tb(B, 'che'):.2f} |", ""]
    for cot, tieu_de in nhom:
        g = co_chon.groupby(cot).chon_cau_hinh.agg(n="size", ty_le=lambda x: (x == A).mean())
        md += [f"### {tieu_de}", "", f"| Nhóm | Số lượt | Tỷ lệ chọn {TEN[A]} |", "|---|---|---|"] + \
              [f"| {i} | {int(r.n)} | {r.ty_le:.0%} |" for i, r in g.sort_values("n", ascending=False).iterrows()] + [""]
    return md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ra", default=os.path.join(GOC, "results", "so_sanh_nguoi_dung.md"))
    a = ap.parse_args()
    d = doc_so_sanh()
    md = ["# Thử nghiệm người dùng: so sánh mù hai lịch trình", "",
          f"Nguồn: `{os.path.relpath(DB, GOC) if DB.startswith(GOC) else DB}`, bảng `so_sanh`, chỉ phiên đã đồng ý. "
          "Mỗi lượt: hai lịch cho cùng yêu cầu, thứ tự hiển thị ngẫu nhiên, người dùng không biết lịch nào của cấu hình "
          "nào; chấm sao từng lịch và chọn lịch muốn đi (hoặc “như nhau”).", ""]
    for A, B, ten_A, ten_B, tieu_de, mo_ta in THI_NGHIEM:
        md += [f"## {tieu_de}", "", mo_ta, ""] + (phan_tich(d, A, B, ten_A, ten_B) if not d.empty
                                                   else ["**Chưa có dữ liệu.**", ""])
    md += ["## Ghi chú cách đọc", "",
           "- Mỗi người có thể làm nhiều lượt; kết luận chính nên dựa trên mục **Theo người** và khoảng tin cậy bootstrap "
           "theo người, không chỉ đếm lượt.",
           "- Thí nghiệm 2: nếu lịch cá nhân thắng chủ yếu ở nhóm “có thêm điểm vừa 👍” thì đó là hiệu ứng trực tiếp (lịch "
           "tôn trọng điều người dùng vừa nói); thắng cả ở nhóm còn lại mới là bằng chứng hồ sơ khái quát được gu.",
           "- Quy mô đề xuất: 20–30 người × 3–5 lượt mỗi thí nghiệm. Lực của kiểm định dấu (α = 0,05, hai phía; tính bằng "
           "phân phối nhị thức): 60 lượt có chọn – 74 % nếu tỷ lệ chọn thật là 68 %, 84 % nếu 70 %; 80 lượt – 88 % / 94 %; "
           "100 lượt – 94 % / 98 %.", ""]
    open(a.ra, "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()

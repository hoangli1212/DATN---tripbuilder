# -*- coding: utf-8 -*-
"""
HANH VI TU TRIPADVISOR cho 156 dia diem 3 vung: moi review khach san (nguoi THAT, ngay o THAT) duoc coi la 1 CHUYEN;
do ten cac dia diem tham quan ma nguoi viet NHAC TOI trong review (vd "di bo ra pho co, chua Cau, roi len Ba Na").

Do ten giong huong 2 (tao_cap_ngoai.py): ten + ten khac (da bo ten sai, them ten tieng Viet), >= 2 am tiet;
voi review, ten khop phai co TU CHI LOAI (bien, chua, cau, cho...) hoac >= 3 am tiet -> tranh "Lang Co" trong ten resort.
Chi giu dia diem CUNG VUNG voi khach san cua review.
Dau ra: du_lieu_train/ba_vung/ba_vung-tripadvisor-nhac.csv (review_id, user_id, vung, ngay_o, mua, kieu_chuyen, clus)
        - KHONG co thu tu ghe (review khong ke theo trinh tu) -> chi dung lam THONG KE (pho bien, cung chuyen, mua).

CHAY (tu thu muc tripbuilder):  python xu_ly/tao_hanh_vi_tripadvisor.py
"""
import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import os
import re

import pandas as pd

from tour_chuoi import chuan
from tao_cap_ngoai import LOAI, bo_ten_sai

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
N = os.path.join(HERE, "data_vn", "ngoai")
# ten dia danh trung ten KHU NGHI DUONG (review resort Lang Co / Laguna Lang Co): "lang" bi hieu nham la tu chi loai
TEN_RESORT = {"lăng cô", "lang co", "lăng cô huế"}


def main():
    dd = bo_ten_sai(pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna(""))
    ten = {}
    for r in dd.itertuples():
        for t in [r.ten] + r.ten_khac.split("|") + r.ten_ung_dung.split("|"):
            t = chuan(t)
            if len(t) >= 6 and len(t.split()) >= 2 and t not in ("hội an", "đà nẵng", "thành phố huế", "thừa thiên huế") \
                    and (LOAI.search(t) or len(t.split()) >= 3) and t not in TEN_RESORT:
                ten.setdefault(t, r.clus)
    pat = re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in sorted(ten, key=len, reverse=True)) + r")(?!\w)")
    vung = dict(zip(dd.clus, dd.vung))
    rv = pd.read_csv(os.path.join(N, "tripadvisor_review.csv")).fillna("")
    rows = []
    for r in rv.itertuples():
        txt = chuan(f"{r.tieu_de}. {r.noi_dung}")
        cs = {ten[k] for k in pat.findall(txt)}
        ngay = pd.to_datetime(r.ngay_o or r.ngay_viet, errors="coerce")
        for c in sorted(cs):
            if vung[c] == r.vung:
                rows.append(dict(review_id=r.review_id, user_id=r.user_id, vung=r.vung, ngay_o=ngay,
                                 mua=(ngay.month - 1) // 3 if pd.notna(ngay) else -1, kieu_chuyen=r.kieu_chuyen, clus=c))
    x = pd.DataFrame(rows)
    x.to_csv(os.path.join(B, "ba_vung-tripadvisor-nhac.csv"), index=False, encoding="utf-8-sig")
    so = x.groupby("review_id").size()
    print(f"{len(rv)} review -> {so.size} review nhac >= 1 dia diem ({(so >= 2).sum()} review nhac >= 2), "
          f"{x.user_id.nunique()} nguoi, {x.clus.nunique()} / {len(dd)} dia diem duoc nhac, {len(x)} luot nhac")
    print("theo vung:", x.drop_duplicates("review_id").vung.value_counts().to_dict())
    print("nhac nhieu nhat:", x.clus.map(dd.set_index("clus").ten).value_counts().head(12).to_dict())


if __name__ == "__main__":
    main()

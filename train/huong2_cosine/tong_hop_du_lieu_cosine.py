# -*- coding: utf-8 -*-
"""
HUONG 2 - GOP TAT CA CAU DU LIEU (dia diem tham quan + khach san) 3 vung Da Nang - Hoi An - Hue THANH 1 FILE de train
mo hinh cosine.

Dau vao: du_lieu_train/ba_vung/ba_vung-dia-diem.csv, ba_vung-cau-hoi-tat-ca.jsonl (tao_cap_ngoai.py),
         ba_vung-khach-san.csv, ba_vung-khach-san-cau.jsonl (tao_khach_san.py)
Dau ra : du_lieu_train/ba_vung/du_lieu_train_cosine.jsonl  + .csv (mo duoc bang Excel)
           cot: loai (dia_diem / khach_san), ma, ten, vung, nhom_dd, cau_goc, cau_che, ngon_ngu, nguon, tai_lieu, tap
         du_lieu_train/ba_vung/so_cau_theo_dia_diem.csv     (so cau moi dia diem / khach san, theo tap)
         du_lieu_train/ba_vung/du_lieu_train_cosine.md      (mo ta cot + thong ke)
Tap train / val / test giu NGUYEN nhu file goc (chia theo tai lieu goc -> khong ro ri).

CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/tong_hop_du_lieu_cosine.py
"""

import json
import os
import re

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
DAU_VIET = re.compile(r"[ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵ]", re.I)
TEN_VUNG = {"da_nang_hoi_an": "Đà Nẵng – Hội An", "hue": "Huế"}
TEN_NGUON = {"tour": "lịch trình tour (11 công ty)", "wikipedia": "Wikipedia – bài riêng của địa điểm",
             "wiki_nhac_ten": "Wikipedia / Wikivoyage – bài khác có nhắc tên", "web_mo_ta": "trang web mô tả (du lịch, báo)", "wikivoyage": "Wikivoyage – mô tả listing",
             "bao": "báo Nhân Dân", "ivivu_tour": "trang tour iVIVU", "ivivu_luu_tru": "trang lưu trú iVIVU",
             "tripadvisor": "review TripAdvisor", "hienbm": "review hienbm", "review_khach_san": "review khách sạn TripAdvisor"}


def main():
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
    q = pd.read_json(os.path.join(B, "ba_vung-cau-hoi-tat-ca.jsonl"), lines=True)
    m = dd.set_index("clus")
    a = pd.DataFrame(dict(loai="dia_diem", ma=q.clus.astype(str), ten=q.clus.map(m.ten), vung=q.clus.map(m.vung),
                          nhom_dd=q.clus.map(m.nhom), cau_goc=q.cau_goc, cau_che=q.cau_che, nguon=q.nguon,
                          tai_lieu=q.nhom, tap=q.tap))
    ks = pd.read_csv(os.path.join(B, "ba_vung-khach-san.csv"), encoding="utf-8-sig").set_index("ks_id")
    k = pd.read_json(os.path.join(B, "ba_vung-khach-san-cau.jsonl"), lines=True)
    b = pd.DataFrame(dict(loai="khach_san", ma="ks" + k.ks_id.astype(str), ten=k.ks_id.map(ks.ten),
                          vung=k.ks_id.map(ks.vung), nhom_dd="Khách sạn", cau_goc=k.cau_goc, cau_che=k.cau_che,
                          nguon="review_khach_san", tai_lieu=k.nhom, tap=k.tap))
    t = pd.concat([a, b], ignore_index=True)
    t["ngon_ngu"] = ["vi" if DAU_VIET.search(s) else "en" for s in t.cau_goc]
    t = t[["loai", "ma", "ten", "vung", "nhom_dd", "cau_goc", "cau_che", "ngon_ngu", "nguon", "tai_lieu", "tap"]]
    t = t.sort_values(["loai", "vung", "ma", "tap"], kind="stable").reset_index(drop=True)
    with open(os.path.join(B, "du_lieu_train_cosine.jsonl"), "w", encoding="utf-8") as f:
        for x in t.to_dict("records"):
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    t.to_csv(os.path.join(B, "du_lieu_train_cosine.csv"), index=False, encoding="utf-8-sig")

    # ---- so cau moi dia diem (ca dia diem 0 cau)
    ds = pd.concat([dd.assign(loai="dia_diem", ma=dd.clus.astype(str))[["loai", "ma", "ten", "vung", "nhom"]],
                    ks.reset_index().assign(loai="khach_san", ma=lambda x: "ks" + x.ks_id.astype(str),
                                            nhom="Khách sạn")[["loai", "ma", "ten", "vung", "nhom"]]])
    so = t.pivot_table(index="ma", columns="tap", values="cau_che", aggfunc="count", fill_value=0)
    so = ds.set_index("ma").join(so).fillna(0)
    for c in ("train", "val", "test"):
        so[c] = so.get(c, 0).astype(int)
    so["tong"] = so.train + so.val + so.test
    so = so.reset_index().sort_values(["loai", "tong"])
    so.to_csv(os.path.join(B, "so_cau_theo_dia_diem.csv"), index=False, encoding="utf-8-sig")

    d = so[so.loai == "dia_diem"]
    so_vn = lambda x: f"{int(x):,}".replace(",", ".")
    bang = lambda s: "\n".join(f"| {i} | {so_vn(v)} |" for i, v in s.items())
    nguon = t.groupby("nguon").tap.value_counts().unstack(fill_value=0).reindex(columns=["train", "val", "test"],
                                                                               fill_value=0)
    nguon["tong"] = nguon.sum(axis=1)
    nguon = nguon.sort_values("tong", ascending=False)
    md = f"""# Dữ liệu train mô hình cosine – Đà Nẵng · Hội An · Huế

File: `du_lieu_train_cosine.jsonl` (và bản `.csv` mở bằng Excel) — **{so_vn(len(t))} câu**, mỗi dòng là 1 câu mô tả gắn với
1 địa điểm tham quan hoặc 1 khách sạn. Tạo bởi `train/huong2_cosine/tong_hop_du_lieu_cosine.py`.

## Các cột

| Cột | Ý nghĩa |
|---|---|
| loai | `dia_diem` (điểm tham quan) hoặc `khach_san` |
| ma | mã địa điểm (`clus` trong ba_vung-dia-diem.csv) hoặc `ks<id>` của khách sạn |
| ten, vung, nhom_dd | tên, vùng (da_nang_hoi_an / hue), loại địa điểm |
| cau_goc | câu gốc lấy từ nguồn (không sửa nội dung) |
| cau_che | câu đã chuẩn hoá chữ thường, **tên địa điểm thay bằng `[địa điểm]`**, bỏ tên tỉnh / thành → dùng để train |
| ngon_ngu | vi / en |
| nguon | nguồn câu (bảng dưới) |
| tai_lieu | tài liệu gốc (bài Wikipedia, trang web, tour, review…) — **tập chia theo cột này** |
| tap | train / val / test (70 / 10 / 20 theo tài liệu gốc → câu cùng một tài liệu không rơi vào 2 tập) |

## Tổng quan

| | Số |
|---|---|
| Tổng số câu | {so_vn(len(t))} |
| train / val / test | {so_vn((t.tap == 'train').sum())} / {so_vn((t.tap == 'val').sum())} / {so_vn((t.tap == 'test').sum())} |
| Câu địa điểm / câu khách sạn | {so_vn((t.loai == 'dia_diem').sum())} / {so_vn((t.loai == 'khach_san').sum())} |
| Tiếng Việt / tiếng Anh | {so_vn((t.ngon_ngu == 'vi').sum())} / {so_vn((t.ngon_ngu == 'en').sum())} |
| Địa điểm tham quan | {len(d)} ({', '.join(f'{TEN_VUNG[v]} {n}' for v, n in d.vung.value_counts().items())}) |
| Địa điểm có ≥ 1 câu / ≥ 5 / ≥ 10 / ≥ 20 câu | {(d.tong >= 1).sum()} / {(d.tong >= 5).sum()} / {(d.tong >= 10).sum()} / {(d.tong >= 20).sum()} |
| Địa điểm có ≥ 1 câu train | {(d.train >= 1).sum()} |
| Khách sạn | {(so.loai == 'khach_san').sum()} |

## Theo nguồn

| Nguồn | train | val | test | Tổng |
|---|---|---|---|---|
"""
    md += "\n".join(f"| {TEN_NGUON.get(i, i)} | {so_vn(r.train)} | {so_vn(r.val)} | {so_vn(r.test)} | {so_vn(r.tong)} |"
                    for i, r in nguon.iterrows())
    md += "\n\n## Theo loại địa điểm (câu)\n\n| Loại | Số câu |\n|---|---|\n" + bang(t.nhom_dd.value_counts())
    con = d[d.tong < 5]
    md += (f"\n\n## Địa điểm còn ít câu (< 5) — {len(con)} điểm\n\n"
           "Không tìm được câu mô tả thật trong các nguồn đã thu thập; KHÔNG tự viết câu. Danh sách đầy đủ: "
           "`so_cau_theo_dia_diem.csv`.\n\n" + ", ".join(f"{r.ten} ({r.tong})" for r in con.itertuples()) + "\n")
    open(os.path.join(B, "du_lieu_train_cosine.md"), "w", encoding="utf-8").write(md)
    print(md)


if __name__ == "__main__":
    main()

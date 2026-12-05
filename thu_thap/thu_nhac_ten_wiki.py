# -*- coding: utf-8 -*-
"""
THU THAP - BAI WIKIPEDIA / WIKIVOYAGE (vi + en) CO NHAC TEN cac dia diem 3 vung Da Nang - Hoi An - Hue.

Khac voi tao_cap_ngoai.py (chi lay bai RIENG cua dia diem): o day lay ca bai KHAC co nhac ten dia diem
(vd hoi quan Phuc Kien duoc mo ta trong bai "Pho co Hoi An", cau Tuan trong bai "Song Huong"...).
Cau nao that su nhac ten dia diem se duoc tao_cap_ngoai.py do ten va gan nhan (nguon "wiki_nhac_ten").

Cach lam (chi dung API chinh thuc, CC BY-SA):
  1. moi dia diem: toi da 4 cach goi (ten + ten khac, >= 2 am tiet) -> tim TOAN VAN "cach goi" tren
     vi.wikipedia, en.wikipedia, vi.wikivoyage, en.wikivoyage (10 ket qua / lan tim);
  2. them cac bai tong quan cua 3 vung (Hoi An, Hue, Da Nang, song Huong, Ngu Hanh Son...);
  3. tai toan van (bo phan Tham khao / Lien ket ngoai), CHI giu bai nhac ten vung >= 3 lan.
Dau ra: data_vn/ngoai/wiki_nhac_ten.jsonl  ({trang, tieu_de, url, noi_dung, tim_tu})
        data_vn/ngoai/wiki_nhac_ten_da_tim.json (cache cac lan tim -> chay lai khong tai lai)

CHAY (tu thu muc tripbuilder):  python thu_thap/thu_nhac_ten_wiki.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import re
import time
import urllib.parse

import pandas as pd

from tour_chuoi import chuan
from tao_cap_ngoai import VUNG_TU, lay_json

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(HERE, "du_lieu_train", "ba_vung")
N = os.path.join(HERE, "data_vn", "ngoai")
TRANG = ["vi.wikipedia.org", "en.wikipedia.org", "vi.wikivoyage.org", "en.wikivoyage.org"]
TONG_QUAN = {"vi.wikipedia.org": ["Phố cổ Hội An", "Hội An", "Huế", "Đà Nẵng", "Quần thể di tích Cố đô Huế",
                                  "Kinh thành Huế", "Sông Hương", "Ngũ Hành Sơn", "Bán đảo Sơn Trà", "Cù Lao Chàm",
                                  "Lăng Cô", "Phá Tam Giang", "Sông Hàn", "Hoàng thành Huế", "Lăng tẩm Huế"],
             "en.wikipedia.org": ["Hội An", "Huế", "Da Nang", "Complex of Huế Monuments", "Imperial City of Huế",
                                  "Perfume River", "Marble Mountains (Vietnam)", "Sơn Trà Peninsula", "Cù Lao Chàm"],
             "vi.wikivoyage.org": ["Hội An", "Huế", "Đà Nẵng"],
             "en.wikivoyage.org": ["Hoi An", "Hue", "Da Nang", "Lang Co", "Cu Lao Cham", "My Son", "Bach Ma National Park"]}
DUOI = re.compile(r"\n=+\s*(Tham khảo|Chú thích|Liên kết ngoài|Xem thêm|Ghi chú|Đọc thêm|Thư mục|References|See also|"
                  r"External links|Notes|Further reading|Bibliography|Sources|Go next|Đi tiếp)\s*=+")


def cach_goi(r):
    ds = []
    for t in [r.ten] + str(r.ten_khac).split("|"):
        t = t.strip()
        if len(t) >= 6 and len(t.split()) >= 2 and chuan(t) not in {chuan(x) for x in ds}:
            ds.append(t)
    return ds[:4]


def tim(trang, cau):
    j = lay_json(f"https://{trang}/w/api.php?format=json&action=query&list=search&srlimit=10&srsearch="
                 + urllib.parse.quote(f'"{cau}"'))
    return [h["title"] for h in j.get("query", {}).get("search", [])]


def toan_van(trang, tieu_de):
    j = lay_json(f"https://{trang}/w/api.php?format=json&action=query&prop=extracts&explaintext=1&redirects=1"
                 f"&titles=" + urllib.parse.quote(tieu_de))
    for p in j.get("query", {}).get("pages", {}).values():
        txt = DUOI.split(p.get("extract", "") or "")[0]
        if len(txt) >= 200:
            return p.get("title", tieu_de), txt
    return None, None


def main():
    dd = pd.read_csv(os.path.join(B, "ba_vung-dia-diem.csv"), encoding="utf-8-sig").fillna("")
    f_tim = os.path.join(N, "wiki_nhac_ten_da_tim.json")
    da_tim = json.load(open(f_tim, encoding="utf-8")) if os.path.exists(f_tim) else {}
    can = {}                                                           # (trang, tieu de) -> cac cach goi tim ra no
    for trang, ds in TONG_QUAN.items():
        for t in ds:
            can.setdefault((trang, t), set()).add("tong_quan")
    for k, r in enumerate(dd.itertuples()):
        for cau in cach_goi(r):
            for trang in TRANG:
                key = f"{trang}|{cau}"
                if key not in da_tim:
                    da_tim[key] = tim(trang, cau)
                    time.sleep(0.4)
                for t in da_tim[key]:
                    can.setdefault((trang, t), set()).add(cau)
        if k % 10 == 9:
            json.dump(da_tim, open(f_tim, "w", encoding="utf-8"), ensure_ascii=False)
            print(f"  da tim {k + 1}/{len(dd)} dia diem, {len(can)} bai ung vien", flush=True)
    json.dump(da_tim, open(f_tim, "w", encoding="utf-8"), ensure_ascii=False)

    f = os.path.join(N, "wiki_nhac_ten.jsonl")
    cu = pd.read_json(f, lines=True) if os.path.exists(f) else pd.DataFrame(columns=["trang", "tieu_de_tim"])
    da_tai = set(zip(cu.trang, cu.tieu_de_tim))
    print(f"  tai toan van {len(can) - len(da_tai & set(can))} bai moi", flush=True)
    giu = loai = 0
    with open(f, "a", encoding="utf-8") as g:
        for i, ((trang, t), tu) in enumerate(can.items()):
            if (trang, t) in da_tai:
                continue
            tt, txt = toan_van(trang, t)
            time.sleep(0.4)
            ok = bool(txt) and sum(chuan(txt).count(v) for v in VUNG_TU) >= 3
            giu, loai = giu + ok, loai + (not ok)
            g.write(json.dumps(dict(trang=trang, tieu_de_tim=t, tieu_de=tt or t, giu=ok,
                                    url=f"https://{trang}/wiki/" + urllib.parse.quote((tt or t).replace(" ", "_")),
                                    tim_tu=sorted(tu), noi_dung=txt if ok else ""), ensure_ascii=False) + "\n")
            if i % 50 == 49:
                g.flush()
                print(f"  {i + 1}/{len(can)}: giu {giu}, loai {loai} (khong nhac vung)", flush=True)
    w = pd.read_json(f, lines=True)
    print(f"  XONG: {len(w)} bai da xet, giu {int(w.giu.sum())} bai "
          f"({w[w.giu].trang.value_counts().to_dict()})")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
CAM NANG WIKIVOYAGE (vi, en) CHO 33 VUNG -> van ban mo ta vung (gioi thieu, nen xem, nen lam, an, di lai...) cho bai
toan GOI Y VUNG DEN theo cau nguoi dung.

Nguon: Wikivoyage vi / en qua MediaWiki API (TextExtracts), CC BY-SA 4.0 - ghi url tung bai.
Tieu de thu: ten vung (vi) + ten tieng Anh thong dung (TEN_EN, chi la cach goi ten, khong phai so lieu); CHI nhan bai
khong phai trang dinh huong; bai CO toa do thi phai cach tam vung <= 1,5 x ban kinh (Wikivoyage nhieu bai khong co toa do).
Ra: data_vn/toan_quoc/wikivoyage_vung.jsonl  {ma_vung, ten_vung, trang, tieu_de, url, noi_dung}
CHAY (tu thu muc tripbuilder):  python thu_thap/wikivoyage_vung.py
"""
import json
import os
import sys
import time

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
sys.path.insert(0, os.path.join(GOC, "thu_thap"))
from tao_du_lieu_toan_quoc import km  # noqa: E402
import wiki_toan_quoc as W  # noqa: E402

TEN_EN = {"Hà Nội": ["Hanoi"], "TP.HCM": ["Ho Chi Minh City"], "Đà Nẵng": ["Da Nang"], "Hội An": ["Hoi An"],
          "Huế": ["Hue"], "Nha Trang": ["Nha Trang"], "Đà Lạt": ["Da Lat", "Dalat"], "Sa Pa": ["Sapa", "Sa Pa"],
          "Hạ Long": ["Ha Long", "Halong Bay", "Ha Long Bay"], "Phú Quốc": ["Phu Quoc"], "Cần Thơ": ["Can Tho"],
          "Ninh Bình": ["Ninh Binh"], "Quy Nhơn": ["Quy Nhon"], "Côn Đảo": ["Con Dao"], "Phú Yên": ["Tuy Hoa", "Phu Yen"],
          "Phong Nha": ["Phong Nha-Ke Bang National Park", "Phong Nha"], "Cao Bằng": ["Cao Bang"],
          "Mỹ Tho - Bến Tre": ["My Tho", "Ben Tre"], "Tây Nguyên": ["Central Highlands (Vietnam)", "Buon Ma Thuot"],
          "Hà Giang": ["Ha Giang"], "Phan Thiết": ["Phan Thiet", "Mui Ne"], "Ninh Thuận": ["Phan Rang-Thap Cham"],
          "Mai Châu": ["Mai Chau"], "Cà Mau": ["Ca Mau"], "Châu Đốc": ["Chau Doc"], "Tây Ninh": ["Tay Ninh"],
          "Vũng Tàu": ["Vung Tau"], "Cát Bà": ["Cat Ba Island", "Cat Ba"], "Cát Tiên": ["Cat Tien National Park"],
          "Mộc Châu": ["Moc Chau"], "Tây Bắc": ["Northwest Vietnam", "Dien Bien Phu"], "Hà Tiên": ["Ha Tien"],
          "Lý Sơn": ["Ly Son Island", "Ly Son"]}
TEN_VI_THEM = {"TP.HCM": ["Thành phố Hồ Chí Minh"], "Hạ Long": ["Vịnh Hạ Long"], "Mỹ Tho - Bến Tre": ["Mỹ Tho", "Bến Tre"],
               "Tây Nguyên": ["Buôn Ma Thuột"], "Phan Thiết": ["Mũi Né"], "Ninh Thuận": ["Phan Rang – Tháp Chàm"],
               "Phong Nha": ["Vườn quốc gia Phong Nha – Kẻ Bàng"], "Cát Bà": ["Đảo Cát Bà"], "Tây Bắc": ["Điện Biên Phủ"]}


def tra(trang, ds):
    import requests  # noqa: F401 (W.goi dung requests)
    out = {}
    for s in range(0, len(ds), 50):
        lo = ds[s:s + 50]
        j = W.goi(f"https://{trang}.wikivoyage.org/w/api.php", action="query", titles="|".join(lo), redirects=1,
                  prop="coordinates|pageprops", ppprop="disambiguation")
        q = j.get("query", {})
        doi = {x["from"]: x["to"] for x in q.get("normalized", []) + q.get("redirects", [])}
        pg = {p["title"]: p for p in q.get("pages", {}).values() if "missing" not in p}
        for t in lo:
            p = pg.get(doi.get(doi.get(t, t), doi.get(t, t)))
            if p and "disambiguation" not in p.get("pageprops", {}):
                c = (p.get("coordinates") or [{}])[0]
                out[t] = (p["title"], c.get("lat"), c.get("lon"))
    return out


def toan_van(trang, tieu_de):
    j = W.goi(f"https://{trang}.wikivoyage.org/w/api.php", action="query", titles=tieu_de, prop="extracts",
              explaintext=1, redirects=1)
    for p in j.get("query", {}).get("pages", {}).values():
        if p.get("extract"):
            return p["extract"].strip()
    return None


def main():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    out = []
    for trang in ("vi", "en"):
        ung = {v.ten_vung: ([v.ten_vung] + TEN_VI_THEM.get(v.ten_vung, [])) if trang == "vi" else TEN_EN.get(v.ten_vung, [])
               for v in vg.itertuples()}
        kq = tra(trang, sorted({t for ts in ung.values() for t in ts}))
        for v in vg.itertuples():
            da = set()
            for t in ung[v.ten_vung]:
                if t not in kq or kq[t][0] in da:
                    continue
                td, la, lo = kq[t]
                if la is not None and km(v.lat, v.lon, la, lo) > v.ban_kinh_km * 1.5:
                    continue
                nd = toan_van(trang, td)
                if nd and len(nd) >= 300:
                    da.add(td)
                    out.append(dict(ma_vung=v.ma_vung, ten_vung=v.ten_vung, trang=trang, tieu_de=td,
                                    url=f"https://{trang}.wikivoyage.org/wiki/" + td.replace(" ", "_"), noi_dung=nd))
            time.sleep(0.5)
        print(trang, "xong", flush=True)
    with open(os.path.join(TQ, "wikivoyage_vung.jsonl"), "w", encoding="utf-8") as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    o = pd.DataFrame(out)
    print(f"XONG: {len(o)} bai, {o.ma_vung.nunique()} vung; theo trang {o.trang.value_counts().to_dict()}; "
          f"tong {int(o.noi_dung.str.len().sum()):,} ky tu; vung thieu: "
          f"{sorted(set(vg.ten_vung) - set(o.ten_vung))}")


if __name__ == "__main__":
    main()

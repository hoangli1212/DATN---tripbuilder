# -*- coding: utf-8 -*-
"""
Bo sung cac dia diem NOI TIENG bi thieu trong danh sach lay theo lop Wikidata (vn_dia_diem.py): tim dich danh
theo ten tren Wikidata (wbsearchentities), lay toa do P625, chi nhan neu nam trong khung thanh pho.

CHAY (sau vn_dia_diem.py):
    python thu_thap/vn_them_dia_diem.py
"""

import os as _os, sys as _sys  # script nam trong thu muc con: them cac thu muc script vao duong dan import
_sys.path[:0] = [_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), _d)
                 for _d in ("thu_vien", "thu_thap", "xu_ly", "train/huong1_hanh_vi", "train/huong2_cosine")]
import json
import os
import time
import urllib.parse
import urllib.request

import pandas as pd

from yfcc_quet import KHUNG_VN
from vn_dia_diem import PHUT

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
UA = {"User-Agent": "tripbuilder-thesis-research/1.0"}
THEM = {
    "ha_noi": [("Đền Ngọc Sơn", "Đền, chùa & nhà thờ"), ("Chợ Đồng Xuân", "Chợ & mua sắm"),
               ("Phố cổ Hà Nội", "Quảng trường, phố & công trình"), ("Cột cờ Hà Nội", "Di tích lịch sử"),
               ("Nhà thờ Cửa Bắc", "Đền, chùa & nhà thờ"), ("Hồ Trúc Bạch", "Công viên, hồ & cảnh quan"),
               ("Bảo tàng Lịch sử Quốc gia", "Bảo tàng & nghệ thuật"), ("Bảo tàng Phụ nữ Việt Nam", "Bảo tàng & nghệ thuật"),
               ("Nhà hát múa rối Thăng Long", "Quảng trường, phố & công trình"), ("Cầu Thê Húc", "Quảng trường, phố & công trình"),
               ("Tháp Rùa", "Di tích lịch sử"), ("Ô Quan Chưởng", "Di tích lịch sử"), ("Phủ Tây Hồ", "Đền, chùa & nhà thờ")],
    "tp_hcm": [("Bưu điện Trung tâm Sài Gòn", "Quảng trường, phố & công trình"),
               ("Đường Nguyễn Huệ", "Quảng trường, phố & công trình"), ("Bitexco Financial Tower", "Quảng trường, phố & công trình"),
               ("Nhà hát Thành phố Hồ Chí Minh", "Quảng trường, phố & công trình"),
               ("Trụ sở Ủy ban nhân dân Thành phố Hồ Chí Minh", "Di tích lịch sử"), ("Dinh Độc Lập", "Di tích lịch sử"),
               ("Phố đi bộ Bùi Viện", "Quảng trường, phố & công trình"), ("Công viên 23 tháng 9", "Công viên, hồ & cảnh quan"),
               ("Chợ Bình Tây", "Chợ & mua sắm"), ("Landmark 81", "Quảng trường, phố & công trình"),
               ("Bến Nhà Rồng", "Bảo tàng & nghệ thuật"), ("Thảo Cầm Viên Sài Gòn", "Công viên, hồ & cảnh quan"),
               ("Đường sách Nguyễn Văn Bình", "Quảng trường, phố & công trình")],
}


def api(params):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            time.sleep(3 * (k + 1))
    return {}


def main():
    for city, ds in THEM.items():
        f = os.path.join(HERE, "du_lieu_train", "yfcc", city, f"{city}-dia-diem.csv")
        df = pd.read_csv(f, encoding="utf-8-sig")
        la0, la1, lo0, lo1 = KHUNG_VN[city]
        moi = []
        for ten, nhom in ds:
            kq = api({"action": "wbsearchentities", "search": ten, "language": "vi", "limit": 5})
            ok = False
            for e in kq.get("search", []):
                if e["id"] in set(df["wikidata"]):
                    print(f"  {city}: '{ten}' da co ({e['id']})")
                    ok = True
                    break
                ent = api({"action": "wbgetentities", "ids": e["id"], "props": "claims|labels", "languages": "vi|en"})
                cl = ent.get("entities", {}).get(e["id"], {}).get("claims", {}).get("P625", [])
                if not cl:
                    continue
                v = cl[0]["mainsnak"].get("datavalue", {}).get("value", {})
                lat, lon = v.get("latitude"), v.get("longitude")
                if lat is None or not (la0 <= lat <= la1 and lo0 <= lon <= lo1):
                    continue
                lb = ent["entities"][e["id"]].get("labels", {})
                moi.append(dict(wikidata=e["id"], ten=lb.get("vi", {}).get("value", ten),
                                ten_en=lb.get("en", {}).get("value", ""), nhom=nhom, latitude=lat, longitude=lon,
                                time=PHUT[nhom] * 60))
                print(f"  {city}: them '{moi[-1]['ten']}' ({e['id']}, {lat:.5f}, {lon:.5f})")
                ok = True
                break
            if not ok:
                print(f"  {city}: KHONG tim thay '{ten}'")
            time.sleep(0.5)
        if moi:
            m = pd.DataFrame(moi)
            m.insert(0, "clus", range(df["clus"].max() + 1, df["clus"].max() + 1 + len(m)))
            df = pd.concat([df, m], ignore_index=True)
            df.to_csv(f, index=False, encoding="utf-8-sig")
        print(f"{city}: {len(df)} dia diem", flush=True)


if __name__ == "__main__":
    main()

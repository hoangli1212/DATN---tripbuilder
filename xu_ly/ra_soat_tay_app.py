# -*- coding: utf-8 -*-
"""
RA SOAT TAY CAC DIEM NOI TIENG BI LOAI KHOI APP TOAN QUOC (results/app_toan_quoc_diem_can_xem_tay.csv, >= 16 luot tour).
xu_ly/ra_soat_toa_do_app.py tra Wikidata / OSM bang TEN TRONG TOUR nen truot nhieu diem noi tieng chi vi ten tour khac ten
chinh thuc ('Thap Ba' = 'Thap Ba Ponagar', 'Notre Dame' = 'Nha tho Duc Ba Sai Gon', 'Chua Dat Set' = 'Buu Son Tu').
Bang TRA duoi day do nguoi rà soát dat: moi ma_dd -> danh sach TEN CHINH THUC de tra (+ vung can tra neu tour ghi sai
vung), hoac BO kem ly do (ten chung / ten vung / khong xac dinh duoc dia diem).
TOA DO VAN CHI LAY TU Wikidata (P625) / OpenStreetMap, cung ham va cung quy tac khop ten (giong >= 0,85 voi ten tra) +
loai hinh OSM (OSM_OK) cua xu_ly/ra_soat_dia_diem.py; khong tim thay -> van bo. Diem trung nhau (vd 3 ban 'Fansipan',
3 ban 'My Khanh') ra cung khoa Wikidata / OSM -> xu_ly/tao_dia_diem_toan_quoc_app.py gop va cong luot tour.
Ra: data_vn/toan_quoc/ra_soat_tay_app.csv (cung cot voi ra_soat_toa_do_app.csv + ten_moi, ten_tra, ly_do) - ghi de
ket qua cua ra_soat_toa_do_app.csv cho cac ma_dd nay.
CHAY (tu thu muc tripbuilder):  python xu_ly/ra_soat_tay_app.py
"""
import json
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ra_soat_dia_diem import F_CACHE, OSM_OK, TQ, giong, goi, vung_trong  # noqa: E402
from tao_du_lieu_toan_quoc import km  # noqa: E402

OUT = os.path.join(TQ, "ra_soat_tay_app.csv")

# ma_dd: ([ten tra], [vung tra] hoac None = vung trong tour, ten hien thi moi hoac None[, loai OSM chap nhan THEM sau khi
#         nguoi ra soat da xem ket qua])  |  "BO: ly do"
TRA = {
    150: (["Tháp Bà Ponagar", "Tháp Po Nagar", "Po Nagar"], None, "Tháp Bà Ponagar"),
    157: (["Bến Ninh Kiều", "Công viên Bến Ninh Kiều", "Ninh Kiều Wharf"], None, None),
    161: (["Bãi biển Nha Trang", "Nha Trang Beach"], None, "Bãi biển Nha Trang"),
    172: (["Chợ Đầm", "Chợ Đầm Nha Trang", "Dam Market"], None, None, r"^shop=mall"),        # OSM ghi toa nha cho la mall
    178: (["Thung lũng Mường Hoa", "Mường Hoa", "Muong Hoa Valley"], None, None),
    181: (["Đèo Thung Khe", "Thung Khe"], None, None),
    221: (["Đèo Thung Khe", "Đèo Đá Trắng", "Thung Khe"], None, None),          # cung mot deo, 2 ten
    185: (["Đồi Cát Bay", "Đồi Cát Đỏ", "Red Sand Dunes"], None, None),
    195: (["Chợ đêm Nha Trang", "Nha Trang Night Market"], None, None),
    203: (["Chợ tình Sa Pa", "Chợ Tình Sapa"], None, None),
    209: (["Trang trại bò sữa Long Thành", "Bò sữa Long Thành"], None, None),
    174: (["Nhà thờ Chánh tòa Kitô Vua", "Nhà thờ Núi", "Nha Trang Cathedral"], None, None),
    224: (["Nhà thờ Tắc Sậy", "Tắc Sậy"], None, None),
    229: (["Bãi Nhát", "Nhat Beach"], None, None),
    240: "BO: tên chung 'Vườn Nho', tour ghi vùng TP.HCM - không xác định được vườn nào",
    241: (["Viện Hải dương học", "Viện Hải dương học Nha Trang", "Institute of Oceanography"], None, None,
          r"^amenity=research_institute"),                    # vien co bao tang hai duong mo cua cho khach
    251: (["Làng gốm Bàu Trúc", "Bàu Trúc"], None, "Làng Gốm Bàu Trúc"),
    249: (["Công viên Phù Đổng"], None, None),
    252: (["Thiền viện Trúc Lâm Hộ Quốc", "Chùa Hộ Quốc"], None, None, r"^building="),
    256: (["Làng hoa Vạn Thành"], None, None),
    262: (["Thác Tiên Sa", "Tien Sa cascada"], None, None),
    254: (["Chợ Cốc Lếu"], None, None),
    279: (["Miếu Bà Chúa Xứ Núi Sam", "Miếu Bà Chúa Xứ"], ["Châu Đốc"], "Miếu Bà Chúa Xứ Núi Sam"),  # tour tu TP.HCM
    358: (["Miếu Bà Chúa Xứ Núi Sam", "Miếu Bà Chúa Xứ"], ["Châu Đốc"], "Miếu Bà Chúa Xứ Núi Sam"),  # tour tu Can Tho
    277: (["Sunset Sanato"], None, None),
    278: "BO: tên khu vực (Mũi Né), không phải một điểm tham quan",
    280: "BO: tên khu vực (thung lũng Mai Châu), không phải một điểm tham quan",
    282: (["Làng chài Hàm Ninh", "Hàm Ninh"], None, None),
    290: (["Chùa Một Mái"], None, None),
    293: "BO: tên chung 'Chùa Khmer' - không xác định được chùa nào",
    292: (["Chùa Sắc tứ Khải Đoan", "Khải Đoan"], None, None),
    288: (["Thung lũng mận Nà Ka", "Nà Ka"], None, None),
    295: (["Làng du lịch Mỹ Khánh", "Khu du lịch Mỹ Khánh"], None, None),
    321: (["Làng du lịch Mỹ Khánh", "Khu du lịch Mỹ Khánh"], None, None),
    405: (["Làng du lịch Mỹ Khánh", "Khu du lịch Mỹ Khánh"], None, None),
    300: (["Chùa Đất Sét", "Bửu Sơn Tự"], None, None),
    283: (["Vũng Chùa", "Vũng Chùa - Đảo Yến"], None, None),
    307: (["Chợ đêm Sa Pa", "Sa Pa Night Market"], None, None),
    311: (["Fansipan", "Phan Xi Păng"], None, "Đỉnh Fansipan"),
    367: (["Fansipan", "Phan Xi Păng"], None, "Đỉnh Fansipan"),
    382: (["Fansipan", "Phan Xi Păng"], None, "Đỉnh Fansipan"),
    316: (["Chùa Gò Kén", "Thiền Lâm Tự"], None, "Chùa Gò Kén"),     # "Gò Kén" tran khop nham 1 con muong (waterway=ditch)
    314: (["Cồn Thới Sơn", "Thới Sơn"], None, None),
    322: (["Đảo Điệp Sơn"], None, None),                    # "Điệp Sơn" tran khop nham 1 tac pham (tourism=artwork)
    323: (["Hồ Cốc", "Bãi biển Hồ Cốc"], ["Vũng Tàu"], None),                   # tour ghi TP.HCM, toa do o Quan 1
    330: (["Địa Trung Hải Phú Quốc", "Thị trấn Địa Trung Hải", "Địa Trung Hải"], None, None),
    332: (["Làng chài Mũi Né"], None, None),
    386: "BO: tên chung 'Vườn Dâu Tây' - Đà Lạt có nhiều vườn",
    335: (["Suối Hoa Lan"], None, None),
    333: (["Chùa Linh Phong"], None, None),
    273: (["Dốc Lết", "Bãi biển Dốc Lết"], None, None),
    336: "BO: tên vùng (Lào Cai / Sa Pa), không phải một điểm tham quan",
    339: "BO: 'Thiền Viện Trúc Lâm' có nhiều nơi, tour ghi Hà Nội - không xác định được thiền viện nào",
    338: (["Cầu Kính Tình Yêu"], None, None),
    342: "BO: tên chung 'Làng Gốm', tour ghi TP.HCM - không xác định được làng nào",
    345: (["Bãi Nồm"], None, None),
    349: "BO: 'Phố Sơn' không xác định được",
    352: (["Con Sẻ Tre", "Khu du lịch Con Sẻ Tre"], None, None),
    346: (["Nhà thờ Đức Bà Sài Gòn", "Nhà thờ chính tòa Đức Bà Sài Gòn", "Saigon Notre-Dame Cathedral"], None,
          "Nhà Thờ Đức Bà Sài Gòn"),
    351: (["Quảng trường Nguyễn Tất Thành", "Quảng trường Quy Nhơn"], None, None),
    366: "BO: tên chung 'Vườn Nho' - Ninh Thuận có nhiều vườn",
    363: (["Bãi đá Ông Địa"], None, None),
    359: (["Tòa Thánh Tây Ninh", "Tòa thánh Cao Đài Tây Ninh", "Tòa Thánh Cao Đài"], None, "Tòa Thánh Tây Ninh"),
    356: "BO: bờ kè (đường ven biển), không phải một điểm tham quan",
    383: (["Hồ Kỳ Lân"], None, None),
    391: (["Dinh Hoàng A Tưởng", "Hoàng A Tưởng"], None, None),
    393: (["Tháp Trầm Hương"], None, None, r"^building="),
    381: (["Làng Chài Xưa"], None, None),
    400: (["Đèo Ô Quy Hồ", "Ô Quy Hồ", "Cổng Trời Ô Quy Hồ"], None, None),
    404: "BO: 'Thành Công' không xác định được",
    413: (["Chùa Từ Vân"], None, None),
    411: (["Typhoon Water Park", "Công viên nước Typhoon"], None, None),
    551: (["Bản Cát Cát", "Cát Cát"], None, "Bản Cát Cát"),
    429: (["Đồi cát Quang Phú"], None, None),
    427: (["Đền Đôi Cô"], None, None),
    419: (["Chùa Chén Kiểu", "Chùa Sà Lôn"], None, None),
    425: (["Chợ đêm Cà Mau"], None, None),
    420: (["Chợ đêm Tuy Hòa"], None, None),
    432: (["Cố đô Hoa Lư", "Hoa Lư"], None, None),
    435: (["Hồ Suối Chiếu"], None, None),
    # TRUNG diem khac trong app (phat hien khi danh dau diem phai di tau, xu_ly/diem_can_tau.py)
    179: "BO: trùng 'Vinwonders Nha Trang' (Vinpearl Land Nha Trang đã đổi tên thành VinWonders); tọa độ Wikidata "
         "12,3667; 109,4 nằm ngoài biển",
    765: "BO: trùng 'Hòn Thơm' (cùng đảo, cách 0,2 km)",
}


# DIEM KHONG CO TREN Wikidata (P625) / khong dung ten tren OSM: toa do chi nhan khi >= 2 NGUON MO DOC LAP trung nhau
# (<= 1 km) - ung vien do xu_ly/tim_toa_do_con_thieu.py gom (Overture ban day du, Nominatim theo phan ten rieng / ten khac,
# anh Commons co toa do), nguoi ra soat doi chieu tay. ma_dd -> (lat, lon, khoa OSM, nguon doi chieu, ten hien thi moi).
# Toa do tour cu cua cac diem nay chep tu 1 ban ghi Overture nguon Meta -> nhieu ban lech 3-10 km (Doi Cat Bay, Bai Da
# Ong Dia, Nha tho Tac Say, Con Se Tre).
HAI_NGUON = {
    157: (10.03235, 105.78876, "commons:Cong vien ben Ninh Kieu Cantho",
          "anh Commons 'Cong vien ben Ninh Kieu Cantho' + 'Ninh Kieu Quay' (cach 0,4 km) + Overture 'Cho Co Ben Ninh Kieu'", None),
    185: (10.94907, 108.29536, "way/1453744510 natural=dune",
          "OSM way/1453744510 natural=dune 'Doi cat bay Mui Ne' + Overture 'Red Sand Dunes' (0,1 km)", "Đồi Cát Bay Mũi Né"),
    209: (10.83519, 106.93442, "node/8987507238 highway=bus_stop",
          "OSM node/8987507238 'Tram dung chan Bo Sua Long Thanh' + 2 anh Commons + Overture (<= 0,1 km)", None),
    224: (9.22180, 105.39743, "node/4278629792 amenity=place_of_worship",
          "OSM node/4278629792 'Mo Cha Diep' + anh Commons 'Nha Tho Tac Say - Bac Lieu' + Overture 'Nha tho Giao xu Tac Say'",
          "Nhà thờ Tắc Sậy (Mộ Cha Diệp)"),
    254: (22.50118, 103.96837, "commons:Cho Coc Leu - panoramio",
          "anh Commons 'Cho Coc Leu' + OSM node/5274640418 khu pho Coc Leu (0,6 km)", None),
    277: (10.15127, 103.97404, "node/12104426720 highway=bus_stop",
          "Overture 'Sunset Sanato' (beach) + OSM node/12104426720 diem dung 'Sunset Sanato' (0,7 km)", None),
    295: (9.98835, 105.70603, "node/679022452 tourism=hotel",
          "OSM node/679022452 'My Khanh' (tourism) + Overture 'Lang du lich My Khanh' amusement_park (0,1 km)",
          "Làng du lịch Mỹ Khánh"),
    321: (9.98835, 105.70603, "node/679022452 tourism=hotel", "trung 295 (cung khu du lich My Khanh)", None),
    405: (9.98835, 105.70603, "node/679022452 tourism=hotel", "trung 295 (vuon trai cay trong khu My Khanh)", None),
    330: (10.02943, 104.00831, "way/718108394 landuse=commercial",
          "OSM way/718108394 'Sun Premier Village Primavera' + relation/20340998 'Cau Hon' + Overture 'Thi tran Dia Trung "
          "Hai' (0,2 km)", "Thị trấn Địa Trung Hải (Sunset Town)"),
    332: (10.94098, 108.27936, "node/12698776242 information=board",
          "OSM node/12698776242 bang 'Lang Chai Mui Ne' + Overture 'Lang Chai Mui Ne - Muine Fishing Village' (0,02 km)", None),
    333: (13.95309, 109.23453, "node/1966237296 amenity=place_of_worship",
          "OSM node/1966237296 'Chua Ong Nui' + Overture 'Chua Ong Nui - Chua Linh Phong' (0,07 km)",
          "Chùa Linh Phong (Chùa Ông Núi)"),
    352: (12.22790, 109.23053, "node/5123397937 amenity=restaurant",
          "OSM node/5123397937 'Con se tre' + anh Commons 'Entrance of Con Se Tre tourist attraction' (0,02 km)", None),
    363: (10.93685, 108.18425, "node/12698785329 information=board",
          "OSM node/12698785329 'Bai Da Ong Dia' + 9 anh Commons + Overture (<= 0,1 km)", None),
    381: (10.93942, 108.16487, "node/5933102986 amenity=theatre",
          "Overture 'Bao tang nuoc mam Lang Chai Xua' (tin cay 0,99) + OSM node/5933102986 'Lang Chai theatre' (0,1 km)", None),
    413: (11.90933, 109.14906, "node/5307980522 amenity=place_of_worship",
          "OSM node/5307980522 'Tu Van' (chua oc, Cam Ranh) + Overture 'Chua Tu Van Cam Ranh' (0,2 km)",
          "Chùa Từ Vân (chùa ốc Cam Ranh)"),
}
# KHONG DU 2 NGUON (van bo): 203 Cho Tinh Sapa (su kien toi thu 7, khong co dia diem co dinh), 249, 256, 288, 290, 307,
# 316 ('Chua Go' mo ho: chua Go TP.HCM hay chua Go Ken Tay Ninh), 322 (cang ra Diep Son thuoc Khanh Hoa), 335, 338, 345,
# 351, 383, 411, 419, 420, 425, 427, 429, 435 - chi co 1 ban ghi Overture (Meta) hoac khong co ung vien nao.


def tra(ten, tim_vung, vgi, cache, loai_them=None):
    """Wikidata roi Nominatim cho 1 ten tra; giong ham trong ra_soat_toa_do_app.py, khop ten voi TEN TRA."""
    bc = {}
    for lang in ("vi", "en"):
        j = goi("https://www.wikidata.org/w/api.php", cache, f"wd:{ten}" if lang == "vi" else f"wd_en:{ten}",
                action="wbsearchentities", search=ten, language=lang, uselang=lang, type="item", limit=7, format="json")
        ids = [x["id"] for x in (j or {}).get("search", []) if giong(ten, x.get("label", "")) >= 0.85
               or any(giong(ten, a) >= 0.85 for a in x.get("aliases", []))]
        if not ids:
            continue
        e = goi("https://www.wikidata.org/w/api.php", cache, "wde:" + "|".join(ids), action="wbgetentities",
                ids="|".join(ids), props="claims|labels", languages="vi", format="json")
        for q in ids:
            c = ((e or {}).get("entities", {}).get(q, {}).get("claims", {}).get("P625") or [{}])[0]
            v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
            if v and any(km(v["latitude"], v["longitude"], vgi.at[t, "lat"], vgi.at[t, "lon"]) <= vgi.at[t, "ban_kinh_km"] * 1.5
                         for t in tim_vung):
                bc["wikidata"] = (v["latitude"], v["longitude"], q)
                break
        if bc:
            break
    for t in tim_vung[:2]:
        la0, lo0, rk = vgi.at[t, "lat"], vgi.at[t, "lon"], vgi.at[t, "ban_kinh_km"] * 1.5
        dla, dlo = rk / 111, rk / (111 * np.cos(np.radians(la0)))
        k_ = f"nm:{ten}|{t}"
        moi_goi = k_ not in cache
        j = goi("https://nominatim.openstreetmap.org/search", cache, k_, q=ten, format="jsonv2", countrycodes="vn",
                limit=5, bounded=1, viewbox=f"{lo0 - dlo},{la0 + dla},{lo0 + dlo},{la0 - dla}", **{"accept-language": "vi"})
        if moi_goi:
            time.sleep(1.1)                                   # chinh sach Nominatim: toi da 1 yeu cau / giay
        for x in j or []:
            loai = f"{x.get('category')}={x.get('type')}"
            if (giong(ten, x.get("name") or x.get("display_name", "").split(",")[0]) >= 0.85 and (re.search(OSM_OK, loai) or (loai_them and re.search(loai_them, loai)))):
                bc["osm"] = (float(x["lat"]), float(x["lon"]), f"{x.get('osm_type')}/{x.get('osm_id')} {loai}")
                break
        if "osm" in bc:
            break
    return bc


def main():
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    vgi = vg.set_index("ten_vung")
    d = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig").set_index("ma_dd")
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    rows = []
    for ma, x in TRA.items():
        r = d.loc[ma]
        o = dict(ma_dd=ma, ten=r.ten, vung=r.vung, nguon_tim_thay="", wikidata="", osm="", lat_moi=np.nan, lon_moi=np.nan,
                 vung_moi="", cach_cu_km=np.nan, de_xuat="khong_thay", ten_moi="", ten_tra="", ly_do="")
        if isinstance(x, str):
            o["ly_do"] = x[4:]
            rows.append(o)
            continue
        ten_tra, vung_tra, ten_moi, loai_them = (tuple(x) + (None,))[:4]
        tim_vung = vung_tra or [r.vung]
        if ma in HAI_NGUON:
            la, lo, khoa, nguon, ten_hn = HAI_NGUON[ma]
            kc = float(km(r.latitude, r.longitude, la, lo))
            o.update(nguon_tim_thay="hai_nguon", osm=khoa, lat_moi=la, lon_moi=lo, vung_moi=vung_trong(la, lo, vg)[1] or "",
                     cach_cu_km=round(kc, 1), de_xuat="xac_nhan" if kc <= 2 else "sua", ten_moi=ten_hn or ten_moi or "",
                     ten_tra=ten_tra[0], ly_do=nguon)
            rows.append(o)
            print(f"  {ma} {r.ten} -> {o['de_xuat']} (2 nguon) {o['vung_moi']} {o['cach_cu_km']}", flush=True)
            continue
        for t in ten_tra:
            bc = tra(t, tim_vung, vgi, cache, loai_them)
            if bc:
                uu = "wikidata" if "wikidata" in bc else "osm"
                la, lo = bc[uu][:2]
                kc = float(km(r.latitude, r.longitude, la, lo))
                o.update(nguon_tim_thay=";".join(bc), wikidata=bc.get("wikidata", ("", "", ""))[2],
                         osm=bc.get("osm", ("", "", ""))[2], lat_moi=la, lon_moi=lo, vung_moi=vung_trong(la, lo, vg)[1] or "",
                         cach_cu_km=round(kc, 1), de_xuat="xac_nhan" if kc <= 2 else "sua", ten_moi=ten_moi or "", ten_tra=t)
                break
        else:
            o["ly_do"] = "tên chính thức cũng không có trên Wikidata / OSM: " + " | ".join(ten_tra)
        rows.append(o)
        print(f"  {ma} {r.ten} -> {o['de_xuat']} {o['ten_tra']} {o['wikidata'] or o['osm']} {o['vung_moi']} {o['cach_cu_km']}",
              flush=True)
        json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(out.de_xuat.value_counts().to_string())


if __name__ == "__main__":
    main()

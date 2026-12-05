# -*- coding: utf-8 -*-
"""
DU LIEU UNG DUNG TOAN QUOC (26/10/2026): mo app tu 2 vung (Da Nang - Hoi An, Hue) ra 32 vung cua bo toan quoc.

Ra:
  ung_dung/dia_diem_app_toan_quoc.csv  - 156 diem DA RA SOAT TAY cua 3 vung (giu NGUYEN, theo dung thu tu cu, them ma_dd
      tu anh_xa_toan_quoc.csv) + diem cua 30 vung con lai lay tu data_vn/toan_quoc/dia_diem_day_du.csv (bo vung 'Khac').
      Thuoc tinh diem moi, theo thu tu uu tien, KHONG tu dat so:
        gio mo / dong : gio da tra web / Wikivoyage (gio_mo, gio_dong) > OpenStreetMap > MOT (mode) gio cung nhom trong
                        bang 156 diem da ra soat
        gia ve        : gia co nguon (gia_ve_vnd) > OSM fee=no (mien phi) > P75 gia DA CO NGUON cung nhom tren toan quoc
                        (than trong: uoc cao de khong vuot ngan sach); nhom chua co gia nao -> trung vi bang 156 diem
        thoi luong    : trung vi cung nhom trong bang 156 diem; neu do duoc tu anh (can duoi) lon hon thi lay so do
      muc_tin_cay luon chua 'uoc luong theo loai' (thoi luong la uoc luong) -> bo lap lich coi la diem bo sung.
  ung_dung/chi_phi_vung_them.csv  - chi phi 17 vung CHUA co trong chi_phi_vn.csv: KHONG co gia rieng vung -> lay muc CAO
      NHAT cua cac vung da co (dat lien: bo Phu Quoc, Con Dao; dao: ca bang) -> than trong cho ngan sach; khach san
      dat o TAM VUNG (vung.csv). Ghi ro trong cot ghi_chu.
  models/cung_ngay_app_toan_quoc.npz - ma tran cung ngay theo chi so app: khoi 156 diem = ma tran 3 vung CU (giu cau hinh
      da danh gia), phan con lai = models/cung_ngay_toan_quoc.npz; tran km / ngay = P90 km cac ngay tour cua vung (nhu
      ban 3 vung); s_A / s_AB / tour_B / tour_C giu tu ban cu (danh gia chi tren 3 vung).

CHAY (tu thu muc tripbuilder):  python xu_ly/tao_dia_diem_toan_quoc_app.py
"""
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "train/huong1_hanh_vi"))
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
UD = os.path.join(HERE, "ung_dung")
VUNG_BA = {"Đà Nẵng", "Hội An", "Huế"}                  # da co 156 diem ra soat tay
DAO = {"phu_quoc", "con_dao", "cat_ba", "ly_son"}


# LAM SACH (sau khi ra soat toa do) - quyet dinh theo LOAI THUC THE Wikidata / OSM da xac nhan toa do, khong theo ten:
#  - KHONG PHAI DIEM THAM QUAN: don vi hanh chinh / do thi (vd 'Moc Chau Son La' = place=city, 'Long Hai' = xa), khach san /
#    nha nghi trung ten ('Mekong River' = guest_house), ca vung dong bang ('Red River Delta'). Lang / ban / buon van giu
#    (tham ban la diem den: 'Lang Chai Ham Ninh', 'Ban Cat Cat').
OSM_KHONG_PHAI = (r"^(place=(city|town|suburb|quarter|neighbourhood|county|state|province|district|municipality|region)|"
                  r"boundary=administrative|tourism=(hotel|guest_house|hostel|motel|apartment|chalet))")
WD_KHONG_PHAI = (r"^(xã|phường|thị trấn|thị xã|huyện|quận|thành phố|tỉnh|vùng|đồng bằng|khách sạn|nhà ga|ga|sân bay|"
                 r"bến xe|trường|công ty|bệnh viện) |^(rural commune|commune|ward|township|district|province|city|town|"
                 r"delta|region|hotel|railway station|bus station|airport|school|company|hospital)\b")
TEN_LANG = r"^(bản|làng|buôn|xóm)\b|\bvillage\b"
#  - NHOM theo TIEN TO TEN co dau (do chinh xac cao, theo quy uoc cua 156 diem ra soat tay: song / ho / bien -> Thien nhien,
#    cau / lang ban -> cong trinh); nhom tu dong cua tour mac dinh 'Di tich lich su' khi khong doan duoc (vd 'Deo Ma Pi
#    Leng', 'Hang Son Doong') -> khong co tien to thi dung NHAN MO HINH (the_p_*, xu_ly/lam_giau_dia_diem.py) khi >= 0,5.
NHOM_TIEN_TO = [
    (r"^(thác|hang|động|núi|đèo|đồi|đỉnh|bãi biển|bãi|biển|đảo|hòn|cù lao|mũi|vịnh|suối|thung lũng|cánh đồng|ruộng|"
     r"rừng|vườn quốc gia|khu bảo tồn|ghềnh|gành|cồn|đầm|phá|sông|cao nguyên|đồi cát)\b", "Thiên nhiên"),
    (r"^(chùa|đền|đình|miếu|nhà thờ|thiền viện|tu viện|tịnh xá|thánh thất|tòa thánh|niệm phật đường|thánh đường|am)\b",
     "Đền, chùa & nhà thờ"),
    (r"^(bảo tàng|nhà hát|triển lãm)\b", "Bảo tàng & nghệ thuật"),
    (r"^(chợ|phố đi bộ)\b", "Chợ & mua sắm"),
    (r"^(công viên nước|khu vui chơi|thủy cung|vinwonders|sun world)\b", "Vui chơi giải trí"),
    (r"^(bản|làng|buôn|cầu|quảng trường)\b", "Quảng trường, phố & công trình"),
    (r"^(tháp|lăng|thành|cố đô|di tích|khu di tích|nhà tù|địa đạo|dinh|cột cờ|tượng đài|nghĩa trang|văn miếu|hoàng thành)\b",
     "Di tích lịch sử"),
]
THE_NHOM = {"bien_dao": "Thiên nhiên", "nui_deo": "Thiên nhiên", "thac_hang": "Thiên nhiên", "song_ho": "Thiên nhiên",
            "tam_linh": "Đền, chùa & nhà thờ", "bao_tang": "Bảo tàng & nghệ thuật", "cho": "Chợ & mua sắm",
            "vui_choi": "Vui chơi giải trí", "cong_vien": "Công viên, hồ & cảnh quan", "ngam_canh": "Thiên nhiên",
            "cong_trinh": "Quảng trường, phố & công trình", "lich_su": "Di tích lịch sử"}
#  - VUNG DAO: diem cach cum diem chinh cua dao > KHOANG_DAO km (theo khoang cach toi tam vung) la dat lien / quan dao khac
#    (vd 'Khu Chung Tich Son My' trong vung Ly Son, 'Dao Nam Du' trong vung Phu Quoc) -> khach o dao khong di trong ngay.
KHOANG_DAO = 15.0


CAU_DUONG_BO = {"Q12280", "Q537127", "Q158555", "Q12570", "Q158218", "Q1825472", "Q14276458", "Q2502306", "Q1371849"}
#              cau, cau duong bo, cau day vang, cau treo, cau dam, cau vom, cau dam hop, cau duong cao toc, cau vuot


def overpass_lui(cache, khoa, q, lan_toi_da=7):
    """Overpass API voi cho lui gap doi (may chu hay qua tai 502/504) va may chu du phong; thanh cong moi luu cache."""
    import requests
    if khoa in cache:
        return cache[khoa]
    cho = 15
    for lan in range(lan_toi_da):
        url = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
        try:
            r = requests.post(url, data={"data": q}, timeout=120,
                              headers={"User-Agent": "tripbuilder-do-an-tot-nghiep/1.0 (nghien cuu)"})
            if r.status_code == 200:
                cache[khoa] = r.json()
                time.sleep(2)
                return cache[khoa]
        except requests.RequestException:
            pass
        time.sleep(cho)
        cho = min(cho * 2, 240)
    print(f"  overpass that bai ({khoa}) -> giu nhan 'chi di qua' theo Wikidata")
    return None


def lam_sach(d, rs, vg):
    import json
    import re
    from ra_soat_dia_diem import F_CACHE, goi
    from tao_du_lieu_toan_quoc import bo_dau, km
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    n0 = len(d)
    osm = [str(rs.osm.get(m)) if rs is not None and m in rs.index and isinstance(rs.osm.get(m), str) else
           (str(o) if isinstance(o, str) else "") for m, o in zip(d.ma_dd, d.osm)]
    d["osm_loai"] = [o.split(" ", 1)[1] if " " in o else "" for o in osm]
    d["osm_id"] = [o.split(" ", 1)[0] for o in osm]
    d["qid"] = [k.split(";")[0] if k.startswith("Q") else "" for k in d.khoa]
    qs = sorted(set(d.qid) - {""})
    nhan = {}
    for i in range(0, len(qs), 50):
        ids = "|".join(qs[i:i + 50])
        j = goi("https://www.wikidata.org/w/api.php", cache, "wdl:" + ids, action="wbgetentities", ids=ids,
                props="labels|descriptions", languages="vi|en", format="json")
        nhan.update((j or {}).get("entities", {}))
    mo_ta = {q: " | ".join(e.get("descriptions", {}).get(l, {}).get("value", "") for l in ("vi", "en")).lower()
             for q, e in nhan.items()}
    # 1. khong phai diem tham quan
    lang = d.ten.str.lower().str.match(TEN_LANG)
    # co Wikidata -> xet theo mo ta Wikidata (toa do uu tien Wikidata); khong co -> xet theo loai OSM
    wd_bo = d.qid.map(lambda q: any(re.search(WD_KHONG_PHAI, x.strip()) for x in mo_ta.get(q, "").split("|")))
    osm_bo = d.osm_loai.str.match(OSM_KHONG_PHAI) | d.osm_loai.str.match(r"^place=(village|hamlet)")
    # OSM ghi RO la diem tham quan (vd 'Hang Mua' = natural=cave_entrance, Wikidata khop nham khach san trung ten) -> giu
    osm_tq = d.osm_loai.str.match(r"^(tourism=(attraction|viewpoint|museum|gallery|theme_park|zoo|aquarium)|natural=|"
                                  r"historic=|leisure=(park|nature_reserve|garden)|amenity=place_of_worship|waterway=waterfall)")
    bo = pd.Series(np.where(d.qid != "", wd_bo & ~osm_tq, osm_bo), index=d.index) & ~lang
    for r in d[bo].itertuples():
        print(f"  bo (khong phai diem tham quan): {r.ten} [{r.vung}] {r.osm_loai} {mo_ta.get(r.qid, '')[:60]}")
    d = d[~bo].copy()
    # 2. vung dao: cat tai khoang trong dau tien > KHOANG_DAO km
    vgi = vg.set_index("ten_vung")
    ma_vung = dict(zip(vg.ten_vung, vg.ma_vung))
    bo_dao = []
    for v, g in d[d.vung.map(ma_vung).isin(DAO)].groupby("vung"):
        kc = pd.Series(km(g.latitude.to_numpy(), g.longitude.to_numpy(), vgi.at[v, "lat"], vgi.at[v, "lon"]),
                       index=g.index).sort_values()
        hop = np.flatnonzero(np.diff(np.r_[0.0, kc.to_numpy()]) > KHOANG_DAO)
        if len(hop):
            ngoai = kc.index[hop[0]:]
            bo_dao += list(ngoai)
            print(f"  {v}: bo {len(ngoai)} diem ngoai dao (> {kc.iat[hop[0] - 1] if hop[0] else 0:.0f} km + {KHOANG_DAO:.0f}):",
                  ", ".join(d.loc[ngoai, "ten"]))
    d = d.drop(index=bo_dao)
    # 3. ten tieng Anh -> nhan tieng Viet co nguon (Wikidata label vi > OSM name:vi / name); trung ten trong vung -> gop
    doi = 0
    en = d.ten.map(str.isascii) | d.ten.str.contains(r"\b(?:Prison|Museum|Pagoda|Temple|Cathedral|Church|Bridge|Market|"
                                                     r"Lake|Beach|Island|Cave|Tower|Palace|Citadel|Waterfall)\b")
    for i in d.index[en]:
        moi = nhan.get(d.at[i, "qid"], {}).get("labels", {}).get("vi", {}).get("value", "")
        if (not moi or moi.isascii()) and d.at[i, "osm_id"]:
            t, so = d.at[i, "osm_id"].split("/")
            k_ = f"nml:{d.at[i, 'osm_id']}"
            moi_goi = k_ not in cache
            j = goi("https://nominatim.openstreetmap.org/lookup", cache, k_, osm_ids=t[0].upper() + so, format="jsonv2",
                    namedetails=1)
            if moi_goi:
                time.sleep(1.1)                               # chinh sach Nominatim: toi da 1 yeu cau / giay
            nd = (j or [{}])[0].get("namedetails", {}) if j else {}
            moi = next((x for x in (nd.get("name:vi"), nd.get("name")) if x and not x.isascii()), moi)
        if moi and not moi.isascii():
            d.at[i, "ten"] = moi[0].upper() + moi[1:]
            doi += 1
        else:                                             # 'King S Garden' -> "King's Garden" (loi tach so huu)
            d.at[i, "ten"] = re.sub(r"(\w) S\b", r"\1's", d.at[i, "ten"])
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    # TEN CO DUOI TEN VUNG trung diem khac cung vung <= 2 km ('Bai Sao Phu Quoc' ~ 'Bai Sao') -> cung ten de gop
    duoi = r"\s+(?:" + "|".join(re.escape(t) for t in sorted(set(vg.ten_vung) | {"Sapa", "SaPa"}, key=len, reverse=True)) + r")$"
    for i in d.index:
        goc = re.sub(duoi, "", d.at[i, "ten"])
        if goc != d.at[i, "ten"]:
            cung = d[(d.vung == d.at[i, "vung"]) & (d.ten == goc)]
            if len(cung) and float(km(d.at[i, "latitude"], d.at[i, "longitude"], cung.latitude.to_numpy(),
                                      cung.longitude.to_numpy()).min()) <= 2.0:
                d.at[i, "ten"] = goc
    # TRUNG TEN khi bo dau + bo khoang trang ('Thac Yang Bay' (OSM, 12,1915; 108,9139) ~ 'Thac Yangbay' (Wikidata lam
    # tron 12,25; 109,1833 = trung tam Nha Trang, lech 30 km)) -> gop, giu TOA DO CHINH XAC HON (nhieu chu so le hon),
    # cong luot tour; cung ten y het van gop nhu truoc (giu dong nhieu tour)
    d["_k"] = d.ten.map(lambda s: bo_dau(s).replace(" ", ""))
    d["_so_le"] = [min(len(repr(float(a)).split(".")[1]), len(repr(float(b_)).split(".")[1]))
                   for a, b_ in zip(d.latitude, d.longitude)]
    viet_khac = d.groupby(["vung", "_k"]).ten.transform("nunique") > 1
    d["_uu_tien"] = np.where(viet_khac, d._so_le, 0)
    d = d.sort_values(["_uu_tien", "so_luot_tour"], ascending=False)
    tong = d.groupby(["vung", "_k"]).so_luot_tour.transform("sum")
    d["so_luot_tour"] = tong
    trung = d.duplicated(["vung", "_k"])
    d = d[~trung].drop(columns=["_k", "_so_le", "_uu_tien"]).copy()
    print(f"  ten tieng Anh -> tieng Viet: {doi} (con {int(d.ten.map(str.isascii).sum())} ten khong dau); gop trung ten {int(trung.sum())}")
    # 4. nhom
    the = [c for c in d.columns if c.startswith("the_p_")]
    doi_nhom = []
    for i in d.index:
        t = d.at[i, "ten"].lower()
        moi = next((n for mau, n in NHOM_TIEN_TO if re.match(mau, t)), None)
        if moi is None and d.at[i, "nhom"] == "Di tích lịch sử" and the:
            p = d.loc[i, the].astype(float)
            if p.max() >= 0.5:
                moi = THE_NHOM.get(p.idxmax()[6:])
        if moi and moi != d.at[i, "nhom"] and not (moi == "Thiên nhiên" and d.at[i, "nhom"] == "Công viên, hồ & cảnh quan"):
            doi_nhom.append(f"{d.at[i, 'ten']}: {d.at[i, 'nhom']} -> {moi}")
            d.at[i, "nhom"] = moi
    print(f"  doi nhom {len(doi_nhom)}: " + "; ".join(doi_nhom))
    # 5. CAU GIAO THONG chi di qua (nhu cot chi_di_qua cua dieu_chinh_dia_diem.csv o 3 vung): Wikidata P31 CHI gom cau /
    # cau duong bo / cau day vang / cau treo... (Cau Tran Phu, Rach Mieu, Bai Chay); cau di bo (The Huc), cau duong sat
    # lich su (Long Bien), cau kinh du lich khong thuoc nhom nay -> van la diem tham quan
    d["chi_di_qua"] = ""
    # (04/11/2026) P31 khong phan biet cau di bo / ngam canh (Cau Anh Sao) -> doi chieu OSM: cau CUNG TEN trong 600 m co
    # highway = pedestrian / footway / path (cam xe co gioi) hoac tourism = attraction / viewpoint -> van la diem tham quan
    cau = d.index[d.ten.str.match(r"^Cầu ") & (d.qid != "")]
    cau_di_bo = []
    for i in cau:
        q = d.at[i, "qid"]
        e = goi("https://www.wikidata.org/w/api.php", cache, f"wdp31:{q}", action="wbgetentities", ids=q, props="claims",
                format="json")
        p31 = {c.get("mainsnak", {}).get("datavalue", {}).get("value", {}).get("id")
               for c in ((e or {}).get("entities", {}).get(q, {}).get("claims", {}).get("P31") or [])} - {None}
        if p31 and p31 <= CAU_DUONG_BO:
            d.at[i, "chi_di_qua"] = "1"
            ten_r = d.at[i, "ten"][4:].replace('"', "")
            q_op = (f'[out:json][timeout:60];way(around:600,{d.at[i, "latitude"]:.5f},{d.at[i, "longitude"]:.5f})'
                    f'[bridge][name~"{ten_r}",i];out tags;')
            op = overpass_lui(cache, f"op_cau:{q}", q_op)
            if any(t.get("highway") in ("pedestrian", "footway", "path") or t.get("tourism") in ("attraction", "viewpoint")
                   for t in (e_.get("tags", {}) for e_ in (op or {}).get("elements", []))):
                d.at[i, "chi_di_qua"] = ""
                cau_di_bo.append(d.at[i, "ten"])
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"  cau giao thong (chi di qua): {(d.chi_di_qua == '1').sum()}: " + ", ".join(d.ten[d.chi_di_qua == "1"]))
    print(f"  cau di bo / ngam canh theo OSM (giu la diem tham quan): {len(cau_di_bo)}: " + ", ".join(cau_di_bo))
    print(f"lam sach: {n0} -> {len(d)} diem")
    return d.drop(columns=["osm_loai", "osm_id", "qid"])


def dia_diem():
    bv = pd.read_csv(os.path.join(UD, "dia_diem_ba_vung.csv"), encoding="utf-8", dtype=str).fillna("")
    ax = pd.read_csv(os.path.join(UD, "anh_xa_toan_quoc.csv"), encoding="utf-8-sig").sort_values("chi_so_app")
    assert ax.ten.tolist() == bv.ten.tolist(), "anh_xa_toan_quoc.csv cu - chay lai xu_ly/noi_toan_quoc.py"
    bv["ma_dd"] = ax.ma_dd.to_numpy(int)
    so = bv.copy()
    so["phut"], so["gia_ve"] = so.phut.astype(float), so.gia_ve.replace("", "0").astype(float)
    nhom_phut = so.groupby("nhom").phut.median()
    nhom_mo = so.groupby("nhom").mo.agg(lambda s: s.mode()[0])
    nhom_dong = so.groupby("nhom").dong.agg(lambda s: s.mode()[0])
    # CHO DEM chua co gio co nguon: gio pho bien cua cac cho dem trong 156 diem ra soat tay (17:00-23:00), khong lay gio
    # chung cua nhom cho (06:00-18:00 -> xep cho dem luc 8 gio sang)
    dem = so[so.ten.str.lower().str.contains("chợ đêm") & (so.mo >= "15:00")]
    dem_mo, dem_dong = dem.mo.mode()[0], dem.dong.mode()[0]
    nhom_gia_bv = so.groupby("nhom").gia_ve.median()

    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    ma_vung = dict(zip(vg.ten_vung, vg.ma_vung))
    d = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig")
    gia_p75 = d[d.gia_ve_vnd.notna()].groupby("nhom").gia_ve_vnd.quantile(0.75)
    d = d[~d.vung.isin(VUNG_BA) & d.vung.isin(ma_vung)].copy()
    # TOA DO (xu_ly/ra_soat_toa_do_app.py): diem chua co Wikidata / OSM -> tra lai; khong thay -> app khong dung
    d["khoa"] = np.where(d.wikidata.notna(), d.wikidata.astype(str), np.where(d.osm.notna(), d.osm.astype(str), ""))
    f_rs = os.path.join(TQ, "ra_soat_toa_do_app.csv")
    so_bo, so_sua = 0, 0
    if os.path.exists(f_rs):
        rs = pd.read_csv(f_rs, encoding="utf-8-sig").set_index("ma_dd")
        # RA SOAT TAY (xu_ly/ra_soat_tay_app.py): tra lai bang ten chinh thuc -> ghi de ket qua tu dong, doi ten hien thi
        f_tay = os.path.join(TQ, "ra_soat_tay_app.csv")
        if os.path.exists(f_tay):
            tay = pd.read_csv(f_tay, encoding="utf-8-sig", dtype={"wikidata": str, "osm": str}).set_index("ma_dd")
            rs = pd.concat([rs.drop(index=tay.index, errors="ignore"), tay[[c for c in rs.columns if c in tay.columns]]])
            for ma, t in tay.ten_moi.dropna().items():
                d.loc[d.ma_dd == ma, "ten"] = t
        giu = []
        for i, r in d.iterrows():
            if r.ma_dd not in rs.index:
                giu.append(True)
                continue
            x = rs.loc[r.ma_dd]
            if x.de_xuat == "khong_thay" or (x.de_xuat == "sua" and (not isinstance(x.vung_moi, str)
                                                                     or x.vung_moi in VUNG_BA or x.vung_moi not in ma_vung)):
                giu.append(False)
                continue
            if x.de_xuat == "sua":
                d.loc[i, ["latitude", "longitude", "vung"]] = [x.lat_moi, x.lon_moi, x.vung_moi]
                so_sua += 1
            d.loc[i, "khoa"] = str(x.wikidata) if isinstance(x.wikidata, str) and x.wikidata else str(x.osm).split(" ")[0]
            giu.append(True)
        so_bo = len(d) - sum(giu)
        d = d[np.array(giu)]
    # GOP TRUNG: cung Wikidata / OSM trong cung vung (vd 'Cu Chi Tunnels' + 'Dia Dao Cu Chi') -> giu diem nhieu tour nhat
    d = d.sort_values("so_luot_tour", ascending=False)
    tong_tour = d[d.khoa != ""].groupby(["vung", "khoa"]).so_luot_tour.sum()
    trung = (d.khoa != "") & d.duplicated(["vung", "khoa"])
    d = d[~trung].copy()
    m = d.khoa != ""
    d.loc[m, "so_luot_tour"] = [tong_tour[(v, k)] for v, k in zip(d.vung[m], d.khoa[m])]
    # GOP TEN TIENG ANH TRUNG TEN VIET ('Bai Dinh Pagoda' ~ 'Chua Bai Dinh'): cung vung + nhom, <= 1 km, mot ten khong dau
    # (ASCII) va 2 ten chung >= 2 tu (da bo dau, bo tu chi loai tieng Anh) -> giu ten tieng Viet, cong luot tour
    sys.path.insert(0, os.path.join(HERE, "xu_ly"))
    from tao_du_lieu_toan_quoc import bo_dau, km
    LOAI_EN = {"pagoda", "temple", "museum", "cathedral", "church", "bridge", "prison", "market", "lake", "park",
               "beach", "island", "mountain", "cave", "waterfall", "tower", "citadel", "palace", "ancient", "capital", "s"}
    bo_en = set()
    for _, g in d.groupby(["vung", "nhom"]):
        en = [i for i, t in zip(g.index, g.ten) if t.isascii()]
        vi = [i for i, t in zip(g.index, g.ten) if not t.isascii()]
        for i in en:
            ti = set(bo_dau(d.at[i, "ten"]).split()) - LOAI_EN
            for j in vi:
                if (len(ti & set(bo_dau(d.at[j, "ten"]).split())) >= 2
                        and km(d.at[i, "latitude"], d.at[i, "longitude"], d.at[j, "latitude"], d.at[j, "longitude"]) <= 1.0):
                    d.at[j, "so_luot_tour"] += d.at[i, "so_luot_tour"]
                    bo_en.add(i)
                    break
    d = d.drop(index=sorted(bo_en))
    print(f"ra soat toa do: sua {so_sua}, bo {so_bo} (khong tim thay tren Wikidata / OSM), gop trung {int(trung.sum())}"
          f" + {len(bo_en)} ten tieng Anh")
    d = lam_sach(d, rs if os.path.exists(f_rs) else None, vg)
    rows = []
    for r in d.itertuples():
        uoc, ghi = [], []
        if isinstance(r.gio_mo, str) and r.gio_mo and isinstance(r.gio_dong, str) and r.gio_dong:
            mo, dong, ng_gio = r.gio_mo, r.gio_dong, f"giờ theo {r.gio_nguon}"
        elif isinstance(r.gio_mo_osm, str) and r.gio_mo_osm:
            mo, dong, ng_gio = r.gio_mo_osm, r.gio_dong_osm, "giờ theo OpenStreetMap"
        else:
            mo, dong, ng_gio = ((dem_mo, dem_dong) if "chợ đêm" in r.ten.lower() else (nhom_mo[r.nhom], nhom_dong[r.nhom])) + ("",)
            uoc.append("giờ")
        mo, dong = mo[:5], ("23:59" if dong[:5] in ("00:00", "24:00") else dong[:5])
        nghi = r.ngay_nghi if isinstance(r.ngay_nghi, str) else (r.ngay_nghi_osm if isinstance(r.ngay_nghi_osm, str) else "")
        if pd.notna(r.gia_ve_vnd):
            gia, ng_gia = float(r.gia_ve_vnd), f"giá theo {r.gia_ve_nguon}"
            if isinstance(r.gia_ve_ghi_chu, str) and r.gia_ve_ghi_chu:
                ghi.append(f"Giá vé: {r.gia_ve_ghi_chu}.")
        elif str(r.thu_phi_osm) == "no":
            gia, ng_gia = 0.0, "miễn phí theo OpenStreetMap (fee=no)"
        else:
            gia = float(gia_p75.get(r.nhom, nhom_gia_bv.get(r.nhom, 0.0)))
            ng_gia = ""
            uoc.append("giá")
            ghi.append(f"Chưa có giá vé có nguồn: tạm tính {gia:,.0f} đ/người (mức P75 giá đã xác minh của loại "
                       f"'{r.nhom}' trên toàn quốc – ước lượng thận trọng).".replace(",", "."))
        phut = float(nhom_phut[r.nhom])
        if pd.notna(r.anh_phut_trung_vi) and r.anh_phut_trung_vi > phut:
            phut = float(round(r.anh_phut_trung_vi / 5) * 5)
        co = [x for x in (ng_gia, ng_gio) if x]
        muc = "ước lượng theo loại (" + ", ".join(["thời lượng"] + uoc) + ")" + ("; " + "; ".join(co) if co else "")
        nguon = " ; ".join(str(x) for x in (r.gia_ve_url, r.website) if isinstance(x, str) and x.startswith("http"))
        rows.append(dict(vung=ma_vung[r.vung], ten=r.ten, clus=str(r.ma_dd), nhom=r.nhom, lat=r.latitude,
                         lon=r.longitude, phut=phut, mo=mo, dong=dong, nghi=nghi, gia_ve=gia, muc_tin_cay=muc,
                         ghi_chu=" ".join(ghi), nguon=nguon or "Bộ dữ liệu toàn quốc (data_vn/toan_quoc)",
                         ma_dd=int(r.ma_dd), so_tour=int(r.so_luot_tour),
                         so_yfcc=int(r.so_nguoi_yfcc + r.so_nguoi_commons),
                         nghi_trua=r.nghi_trua_osm if isinstance(r.nghi_trua_osm, str) else "", chi_di_qua=r.chi_di_qua))
    moi = pd.DataFrame(rows).sort_values(["vung", "so_tour"], ascending=[True, False])
    out = pd.concat([bv, moi], ignore_index=True)
    out.to_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), index=False, encoding="utf-8")
    print(f"dia_diem_app_toan_quoc.csv: {len(bv)} diem ra soat + {len(moi)} diem moi o {moi.vung.nunique()} vung")
    print("  gia co nguon / mien phi OSM / uoc luong:", moi.muc_tin_cay.str.contains("giá theo").sum(),
          moi.muc_tin_cay.str.contains("miễn phí").sum(), moi.ghi_chu.str.contains("Chưa có giá").sum(),
          "| gio co nguon:", (~moi.muc_tin_cay.str.contains("giờ\\)|giờ,", regex=True)).sum())
    return out, vg


def chi_phi(vg):
    cp = pd.read_csv(os.path.join(UD, "chi_phi_vn.csv"), encoding="utf-8")
    co = set(cp.vung) | {"da_nang", "hoi_an"}
    cot = ["ks_tiet_kiem", "ks_3sao", "ks_4_5sao", "an_tiet_kiem", "an_trung_binh", "an_cao"]
    dat_lien = cp[~cp.vung.isin(DAO)][cot].max()
    ca_bang = cp[cot].max()
    rows = []
    # KHU O tu OSM (thu_thap/khu_o_osm.py): cho o co nhieu khach san quanh va gan cac diem hay di; khong co -> tam vung
    f_ko = os.path.join(UD, "khu_o_osm.csv")
    ko = pd.read_csv(f_ko, encoding="utf-8").set_index("vung") if os.path.exists(f_ko) else pd.DataFrame()
    for r in vg[~vg.ma_vung.isin(co)].itertuples():
        m = ca_bang if r.ma_vung in DAO else dat_lien
        if r.ma_vung in ko.index:
            k = ko.loc[r.ma_vung]
            la_ks, lo_ks = float(k.lat), float(k.lon)
            gan_ = f", gần {k.ten_gan}" if isinstance(k.ten_gan, str) and k.ten_gan.strip() else ""
            khu = f"Khu nhiều khách sạn (OSM: {int(k.so_cho_o_1km)} chỗ ở trong 1 km{gan_})"
            vt = (f"Vị trí khách sạn = khu có nhiều chỗ ở nhất gần các điểm hay đi (OpenStreetMap {k.osm}).")
        else:
            la_ks, lo_ks, khu = r.lat, r.lon, "Trung tâm vùng"
            vt = "Vị trí khách sạn = tâm vùng (trung vị tọa độ điểm tour) – ước lượng."
        rows.append(dict(vung=r.ma_vung, ten_vung=r.ten_vung, **{c: int(m[c]) for c in cot},
                         taxi_mo_cua=28473, taxi_km_dau=2, taxi_moi_km=9818, khach_san_lat=la_ks, khach_san_lon=lo_ks,
                         khu_khach_san=khu,
                         ghi_chu=("CHƯA CÓ GIÁ RIÊNG CỦA VÙNG: phòng và ăn uống lấy mức CAO NHẤT của các vùng "
                                  + ("đã có (vùng đảo)" if r.ma_vung in DAO else "đất liền đã có trong chi_phi_vn.csv")
                                  + " để không vượt ngân sách; taxi theo bảng giá GrabCar (áp dụng chung). " + vt),
                         nguon="https://www.grab.com/vn/blog/bang-thong-tin-cac-dich-vu-tren-ung-dung-grab/"))
    them = pd.DataFrame(rows)
    # GIU dong cua VUNG THEM TAY (khong co trong vung.csv, diem o data_vn/toan_quoc/dia_diem_them_tinh.csv; vd khe_sanh
    # 02/12/2026) - chay lai script khong lam mat vung do
    f_cu = os.path.join(UD, "chi_phi_vung_them.csv")
    if os.path.exists(f_cu):
        cu = pd.read_csv(f_cu, encoding="utf-8")
        tay = cu[~cu.vung.isin(set(vg.ma_vung) | co)]
        if len(tay):
            them = pd.concat([them, tay[them.columns]], ignore_index=True)
    them.to_csv(f_cu, index=False, encoding="utf-8")
    print(f"chi_phi_vung_them.csv: {len(them)} vung ({', '.join(them.vung)})")


def cung_ngay(app):
    import train_hanh_vi_toan_quoc as T
    from danh_gia_lap_lich_toan_quoc import ma_tran_duong
    sys.path.insert(0, os.path.join(HERE, "xu_ly"))
    from tao_du_lieu_toan_quoc import km as km_chim
    cu = dict(np.load(os.path.join(HERE, "models", "cung_ngay.npz")))
    tq = np.load(os.path.join(HERE, "models", "cung_ngay_toan_quoc.npz"), allow_pickle=True)
    n, nb = len(app), len(cu["s"])
    ma = app.ma_dd.to_numpy(int)
    s = np.zeros((n, n))
    ok = ma >= 0
    s[np.ix_(ok, ok)] = tq["s"][np.ix_(ma[ok], ma[ok])]
    s[:nb, :nb] = cu["s"]
    # BAN THEO TAP cho danh gia ca ung dung 30 vung moi (train/danh_gia_app/danh_gia_toan_quoc_app.py): khoi toan quoc = s_A / s_AB
    # cua cung_ngay_toan_quoc.npz (hoc tu ngay tap A / A+B), khoi 3 vung = s_A / s_AB cu
    tach = {}
    for tap in ("A", "AB"):
        s_t = np.zeros((n, n))
        s_t[np.ix_(ok, ok)] = tq[f"s_{tap}"][np.ix_(ma[ok], ma[ok])]
        s_t[:nb, :nb] = cu[f"s_{tap}"]
        tach[f"s_tq{tap}"] = s_t
    dd, lg = T.nap()
    KM, _ = ma_tran_duong(dd)
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    ma_vung = dict(zip(vg.ten_vung, vg.ma_vung))
    # TRAN KM / NGAY: chi ngay tour co MOI diem nam trong app (toa do da xac nhan Wikidata / OSM); toa do goc cua diem chua
    # xac nhan bi geocode ve tam thanh pho / sai tinh -> ngay tour 'Ca Mau' tung ra 1.351 km. Km giua 2 diem: OSRM neu ca
    # hai giu toa do goc, nguoc lai chim bay x 1,3 tren toa do app (nhu ma_tran_duong). Vung < 20 ngay hop le: P90 gop
    # cac vung moi.
    moi_app = app.iloc[nb:]
    vi_tri = {int(m): (la, lo) for m, la, lo in zip(moi_app.ma_dd, moi_app.lat, moi_app.lon)}
    vung_app = dict(zip(moi_app.ma_dd.astype(int), moi_app.vung))
    goc = dd.set_index("ma_dd")[["latitude", "longitude"]] if "ma_dd" in dd.columns else None
    giu = {m for m, (la, lo) in vi_tri.items()
           if goc is not None and m in goc.index and abs(goc.at[m, "latitude"] - la) < 1e-6 and abs(goc.at[m, "longitude"] - lo) < 1e-6}

    def chang(a, b):
        if a in giu and b in giu:
            return KM[a, b]
        (la1, lo1), (la2, lo2) = vi_tri[a], vi_tri[b]
        return float(km_chim(la1, lo1, la2, lo2)) * 1.3

    km, km_tap = {}, {"A": {}, "AB": {}}
    for c in T.hanh_trinh(lg):
        if (c["nguon"] == "tour" and len(c["diem"]) >= 2 and c["vung"] in ma_vung
                and all(vung_app.get(int(x)) == ma_vung[c["vung"]] for x in c["diem"])):
            k_ = sum(chang(int(a), int(b)) for a, b in zip(c["diem"][:-1], c["diem"][1:]))
            km.setdefault(ma_vung[c["vung"]], []).append(k_)
            for tap in ("A", "AB"):
                if c["tap"] in tap:
                    km_tap[tap].setdefault(ma_vung[c["vung"]], []).append(k_)
    gop = float(np.percentile(np.concatenate([x for v, x in km.items() if v not in ("da_nang_hoi_an", "hue")]), 90))
    moi = {f"km_{v}": (float(np.percentile(km[v], 90)) if len(km.get(v, [])) >= 20 else gop)
           for v in sorted(set(app.vung) - {"da_nang_hoi_an", "hue"})}
    print("  tran km / ngay (P90, ngay tour hop le):", {v[3:]: round(x) for v, x in moi.items()},
          "| so ngay:", {v: len(x) for v, x in km.items()}, f"| gop {gop:.0f}")
    for tap, km_t in km_tap.items():                  # tran km chi tu ngay tour cua tap (khong dung ngay danh gia)
        gop_t = float(np.percentile(np.concatenate([x for v, x in km_t.items() if v not in ("da_nang_hoi_an", "hue")]), 90))
        moi.update({f"km_tq{tap}_{v}": (float(np.percentile(km_t[v], 90)) if len(km_t.get(v, [])) >= 20 else gop_t)
                    for v in sorted(set(app.vung) - {"da_nang_hoi_an", "hue"})})
    cu["s"] = s
    cu.update(tach)
    np.savez_compressed(os.path.join(HERE, "models", "cung_ngay_app_toan_quoc.npz"), **cu, **moi)
    print(f"cung_ngay_app_toan_quoc.npz: {n}x{n}, tran km P90 them {len(moi)} vung")


if __name__ == "__main__":
    a, v = dia_diem()
    chi_phi(v)
    cung_ngay(a)

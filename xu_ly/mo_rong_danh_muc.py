# -*- coding: utf-8 -*-
"""
VU TRU UNG VIEN DIA DIEM TU NGUON MO (A1): tach danh muc dia diem khoi du lieu hanh vi (truoc day app CHI biet diem tung
co trong tour / anh YFCC -> vung it tour co 3-8 diem).

NGUON (deu mo, co san tren may):
  - Overture Maps Places VN (../overture_vn/ov_vn_du_lich.parquet, CDLA / ODbL): giu LOAI du lich (LOAI_OV), bo ten
    doanh nghiep / hanh chinh (BO_TEN);
  - Wikidata (thu_thap/wikidata_vn_poi.py, CC0): thuc the loai du lich hoac co xep hang di san;
  - Wikivoyage (wikivoyage_listing.csv, muc see / do / listing, CC BY-SA) - chi lam DAC TRUNG;
  - Overture day du (1,57 trieu POI) - chi dem quan an / cho o / dich vu du lich xung quanh (DAC TRUNG ngu canh).
GOP TRUNG -> "nut": cach <= 300 m (thien nhien 1,5 km) VA ten giong (bo dau, bo tu chung vi / en; ti le >= 0,75 hoac ten
  nay chua ten kia). Gan VUNG: tam vung gan nhat co khoang cach <= ban kinh (vung.csv); ma vung app (da_nang, hoi_an ->
  da_nang_hoi_an).
NHAN: noi 1.301 diem da co (dia_diem_day_du.csv) vao nut qua ma Wikidata, ma Overture, hoac vi tri + ten (ca ten khac);
  y_tour = so ngay tour that (so_luot_tour); nut khong noi duoc -> 0; diem da co khong noi duoc nut nao -> nut rieng
  KHONG co dac trung mo (de mo hinh biet co diem noi tieng thieu du lieu mo). y_chuan = log1p(y) / log1p(max y cua vung)
  (dung dai luong 'muc noi tieng' bo lap lich dung: chuan hoa trong vung).
Ra: data_vn/toan_quoc/ung_vien_mo.csv (1 dong / nut: ten, vung, toa do, nguon, dac trung, nhan)
CHAY (tu thu muc tripbuilder):  python xu_ly/mo_rong_danh_muc.py
"""
import difflib
import os
import re
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "xu_ly"))
from tao_du_lieu_toan_quoc import bo_dau  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
OV_DL = os.path.join(os.path.dirname(HERE), "overture_vn", "ov_vn_du_lich.parquet")
OV_DD = os.path.join(os.path.dirname(HERE), "overture_vn", "ov_vn_2026-09-23.1.parquet")
RA = os.path.join(TQ, "ung_vien_mo.csv")
VUNG_APP = {"da_nang": "da_nang_hoi_an", "hoi_an": "da_nang_hoi_an"}
# loai Overture -> nhom chung (bo music_venue, arts_and_entertainment, agricultural_service, stadium, parking ...: chu yeu
# karaoke / doanh nghiep / ten xa)
LOAI_OV = {"historic_site": "di_tich", "religious_organization": "ton_giao", "park": "cong_vien", "beach": "bien",
           "lake": "ho", "museum": "bao_tang", "mountain": "nui", "monument": "tuong_niem", "national_park": "vuon_quoc_gia",
           "nature_reserve": "bao_ton", "garden": "cong_vien", "zoo": "vui_choi", "aquarium": "vui_choi",
           "amusement_park": "vui_choi", "market": "cho", "fairgrounds": "cho", "waterfall": "thac", "forest": "rung",
           "hot_springs": "suoi_nong", "animal_attraction": "vui_choi", "sculpture_statue": "tuong_niem",
           "theatre_venue": "nha_hat", "art_gallery": "bao_tang", "fort": "di_tich", "castle": "di_tich"}
THIEN_NHIEN = {"bien", "nui", "dao", "ho", "thac", "rung", "vuon_quoc_gia", "bao_ton", "vinh", "dam_pha", "hang", "deo",
               "ban_dao", "mui", "thung_lung", "suoi_nong"}
# bo ten doanh nghiep / hanh chinh. Tu KHONG mo ho: xet o moi vi tri; tu DE NHAM (xa, quan, truong, ap ...: 'Chua Xa Loi',
# 'Chua Quan Am') CHI xet o DAU ten
BO_TEN = re.compile(r"\b(karaoke|khach san|hotel|homestay|nha nghi|motel|hostel|villa|resort|cafe|ca phe|coffee|"
                    r"nha hang|restaurant|cua hang|cong ty|tnhh|dai ly|ubnd|uy ban nhan dan|to dan pho|benh vien|"
                    r"ngan hang|van phong|massage|billiard|bida|studio|san bong|san van dong|bai giu xe|salon|showroom|"
                    r"nha may|travel|guide|tours?|tiny house|guest ?house|khu do thi|chung cu|apartment|residence|"
                    r"sencity|vanh dai|bat dong san|real estate|trung quoc|china|campuchia|cambodia|thpt|thcs|"
                    r"tieu hoc|mam non|ve cap treo|kidzone|kid zone|mini farm)\b"
                    r"|^(xa|phuong|huyen|thi tran|ap|khom|quan|shop|truong|kho|xuong|tiem|spa|gym|bai xe|kham pha|"
                    r"du lich|ve)\b")
# tu chung (bo khi so ten): loai dia diem vi / en + ten tinh / thanh pho hay gan vao duoi ten
TU_CHUNG = set("""chua den dinh mieu lang nha tho thanh that tu vien thien vien bai bien ho nui thac hang dong dao vinh
cong vien khu du lich di tich bao tang cho dem pagoda temple shrine church cathedral beach lake mountain waterfall cave
island bay park museum market national the of and va tp thanh pho tinh viet nam vietnam""".split())
DS_ANH_EN = [("nui", r"mountain|hill|peak"), ("chua", r"pagoda|temple|shrine"), ("bien", r"beach"), ("ho", r"lake"),
             ("thac", r"waterfall|falls"), ("hang", r"cave|grotto"), ("dao", r"island"), ("bao_tang", r"museum"),
             ("cho", r"market"), ("nha_tho", r"church|cathedral")]
NHOM_TEN = [("thac", r"^thac\b"), ("hang", r"^(hang|dong)\b"), ("bien", r"^(bai|bien)\b"), ("dao", r"^(hon|dao|cu lao)\b"),
            ("nui", r"^(nui|deo|dinh|doi)\b"), ("ho", r"^(ho|dam|dam pha|suoi)\b"), ("chua", r"^(chua|thien vien|tu vien|tinh xa)\b"),
            ("den", r"^(den|mieu|dinh|thanh that|lang)\b"), ("nha_tho", r"^(nha tho|giao xu)\b"),
            ("bao_tang", r"^(bao tang|nha trung bay)\b"), ("cho", r"^(cho)\b"), ("cong_vien", r"^(cong vien|vuon)\b"),
            ("vuon_quoc_gia", r"^(vuon quoc gia|khu bao ton|rung)\b"), ("vui_choi", r"^(khu du lich|khu vui choi|sun world|vinwonders)\b"),
            ("di_tich", r"^(di tich|thanh co|lang |phao dai|thap)\b")]


TIEN_TO_HC = re.compile(r"^(xa|phuong|thi tran|thi xa|huyen|quan|thanh pho|tp|tinh|dac khu) ")


def ten_hanh_chinh():
    """ten don vi hanh chinh VN (Wikidata, thu_thap/wikidata_vn_poi.py) da chuan hoa, bo tien to xa / phuong / huyen..."""
    f = os.path.join(TQ, "wikidata_vn_hanh_chinh.csv")
    if not os.path.exists(f):
        return set()
    return {TIEN_TO_HC.sub("", chuan_ten(t)) for t in pd.read_csv(f, encoding="utf-8-sig").ten.dropna()} - {""}


def la_dia_danh(ten, hc, ten_vung):
    """ten CHI la dia danh (hanh chinh / ten vung), khong co tu khoa diem tham quan -> khong phai diem tham quan."""
    t = TIEN_TO_HC.sub("", chuan_ten(str(ten).split(",")[0]))
    if nhom_tu_ten(ten):
        return False
    return t in hc or loi_ten(ten) in ten_vung or not loi_ten(ten)


def chuan_ten(t):
    t = re.sub(r"[^a-z0-9 ]", " ", bo_dau(str(t or "")))
    t = re.split(r"\s{2,}", t.strip())[0]
    return " ".join(w for w in t.split() if w)


def loi_ten(t):
    """phan 'rieng' cua ten (bo tu chung) -> so ten giua nguon vi / en."""
    return " ".join(w for w in chuan_ten(t).split() if w not in TU_CHUNG)


def giong(a, b):
    a, b = loi_ten(a), loi_ten(b)
    if not a or not b:
        return 0.0
    if (len(a) >= 4 and a in b) or (len(b) >= 4 and b in a):
        return 1.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def hav(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    return 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2))


def nhom_tu_ten(t):
    t = chuan_ten(t)
    return next((g for g, p in NHOM_TEN if re.search(p, t)), None)


def gan_vung(lat, lon, V):
    """tam vung gan nhat co khoang cach <= ban kinh -> ma vung app; khong vung nao -> None."""
    D = hav(np.asarray(lat)[:, None], np.asarray(lon)[:, None], V.lat.to_numpy()[None], V.lon.to_numpy()[None])
    D = np.where(D <= V.ban_kinh_km.to_numpy()[None], D, np.inf)
    j = D.argmin(1)
    ma = V.ma_vung.to_numpy()[j]
    return np.where(np.isfinite(D.min(1)), [VUNG_APP.get(m, m) for m in ma], None), D.min(1)


def main():
    t0 = time.time()
    V = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    # ---------------- 1. Overture (loai du lich, bo ten doanh nghiep / hanh chinh)
    ov = pd.read_parquet(OV_DL)
    ov = ov[ov.loai.isin(LOAI_OV) & ov.ten.notna()].copy()
    ov["ten_c"] = ov.ten.map(chuan_ten)
    ten_day_du = ov.ten.map(lambda t: " ".join(re.sub(r"[^a-z0-9 ]", " ", bo_dau(t)).split()))   # CA phan sau dau phay
    ov = ov[~ten_day_du.str.contains(BO_TEN) & (ov.ten_c.str.len() >= 4)]
    ov["nhom"] = ov.loai.map(LOAI_OV)
    ov["vung"], _ = gan_vung(ov.lat, ov.lon, V)
    ov = ov[ov.vung.notna()].reset_index(drop=True)
    # ---------------- 2. Wikidata
    wd = pd.read_csv(os.path.join(TQ, "wikidata_vn_poi.csv"), encoding="utf-8-sig")
    wd["ten"] = wd.ten_vi.fillna(wd.ten_en)
    wd = wd[wd.ten.notna()].copy()
    wd["vung"], _ = gan_vung(wd.lat, wd.lon, V)
    wd = wd[wd.vung.notna()].reset_index(drop=True)
    print(f"Overture (loc) {len(ov)} | Wikidata (loai du lich / di san) {len(wd)} trong 32 vung ({time.time() - t0:.0f}s)",
          flush=True)
    # ---------------- 3. gop thanh nut: Wikidata truoc (moi thuc the 1 nut), roi Overture (so nguon cao truoc)
    nut = []

    def tim_nut(ten, lat, lon, vung, nhom, ung):
        if not ung:
            return None
        L = np.array([nut[i]["lat"] for i in ung]), np.array([nut[i]["lon"] for i in ung])
        d = hav(lat, lon, L[0], L[1])
        r = 1.5 if (nhom in THIEN_NHIEN) else 0.3
        best = None
        for i in np.argsort(d):
            if d[i] > r:
                break
            s = max([giong(ten, x) for x in nut[ung[i]]["cac_ten"]])
            if s >= 0.75 and (best is None or s > best[1]):
                best = (ung[i], s)
        return None if best is None else best[0]

    theo_vung = {}
    for r in wd.itertuples():
        theo_vung.setdefault(r.vung, []).append(len(nut))
        nut.append(dict(ten=r.ten, cac_ten=[r.ten] + ([r.ten_en] if isinstance(r.ten_en, str) else []), lat=r.lat,
                        lon=r.lon, vung=r.vung, wikidata=r.wikidata, nhom_wd=r.nhom_wd, ov=[], nhom_ov=None))
    for r in ov.sort_values("so_nguon", ascending=False).itertuples():
        ung = theo_vung.setdefault(r.vung, [])
        i = tim_nut(r.ten, r.lat, r.lon, r.vung, r.nhom, ung)
        if i is None:
            i = len(nut)
            ung.append(i)
            nut.append(dict(ten=r.ten, cac_ten=[r.ten], lat=r.lat, lon=r.lon, vung=r.vung, wikidata=None, nhom_wd=None,
                            ov=[], nhom_ov=r.nhom))
        nut[i]["ov"].append(dict(id=r.id, tin_cay=r.tin_cay, so_nguon=r.so_nguon, web=isinstance(r.website, str),
                                 nhom=r.nhom))
        nut[i]["nhom_ov"] = nut[i]["nhom_ov"] or r.nhom
        if r.ten not in nut[i]["cac_ten"]:
            nut[i]["cac_ten"].append(r.ten)
    print(f"{len(nut)} nut sau khi gop ({time.time() - t0:.0f}s)", flush=True)
    # ---------------- 4. noi 1.301 diem da co (nhan) vao nut
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig")
    vg_ten = dict(zip(V.ten_vung, V.ma_vung))
    dd["vung_app"] = dd.vung.map(lambda x: VUNG_APP.get(vg_ten.get(x), vg_ten.get(x)))
    dd = dd[dd.vung_app.notna()]
    theo_wd = {n["wikidata"]: i for i, n in enumerate(nut) if n["wikidata"]}
    theo_ov = {o["id"]: i for i, n in enumerate(nut) for o in n["ov"]}
    cach_noi = {"wikidata": 0, "overture": 0, "vi_tri_ten": 0, "nut_rieng": 0}
    for r in dd.itertuples():
        i = theo_wd.get(r.wikidata) if isinstance(r.wikidata, str) else None
        if i is not None and nut[i]["vung"] == r.vung_app:
            cach_noi["wikidata"] += 1
        else:
            i = theo_ov.get(r.ov_id) if isinstance(r.ov_id, str) else None
            if i is not None and nut[i]["vung"] == r.vung_app:
                cach_noi["overture"] += 1
            else:
                cac = [r.ten] + [x.strip() for x in str(r.ten_khac or "").split("|") if x.strip() and x.strip() != "nan"]
                i = None
                ung = theo_vung.get(r.vung_app, [])
                if ung:
                    L = np.array([nut[j]["lat"] for j in ung]), np.array([nut[j]["lon"] for j in ung])
                    d = hav(r.latitude, r.longitude, L[0], L[1])
                    best = 0.0
                    for j in np.argsort(d):
                        if d[j] > 2.0:
                            break
                        s = max(giong(a, b) for a in cac for b in nut[ung[j]]["cac_ten"])
                        rr = 1.5 if (nut[ung[j]]["nhom_wd"] or nut[ung[j]]["nhom_ov"]) in THIEN_NHIEN else 0.5
                        if d[j] <= rr and s >= 0.75 and s > best:
                            i, best = ung[j], s
                if i is not None:
                    cach_noi["vi_tri_ten"] += 1
        if i is None:
            cach_noi["nut_rieng"] += 1
            i = len(nut)
            theo_vung.setdefault(r.vung_app, []).append(i)
            nut.append(dict(ten=r.ten, cac_ten=[r.ten], lat=r.latitude, lon=r.longitude, vung=r.vung_app, wikidata=None,
                            nhom_wd=None, ov=[], nhom_ov=None, chi_tu_du_lieu=True))
        n = nut[i]
        n.setdefault("ma_dd", []).append(int(r.ma_dd))
        n["y_tour"] = max(n.get("y_tour", 0), int(r.so_luot_tour))
        n["y_anh"] = max(n.get("y_anh", 0), int(r.so_nguoi_yfcc + r.so_nguoi_commons))
    print("noi diem da co:", cach_noi, flush=True)
    # ---------------- 5. dac trung
    W = wd.set_index("wikidata")
    wv = pd.read_csv(os.path.join(TQ, "wikivoyage_listing.csv"), encoding="utf-8-sig")
    wv = wv[wv.loai_mau.isin(["see", "do", "listing"])].copy()
    wv["vung_app"] = wv.vung.map(lambda x: VUNG_APP.get(vg_ten.get(x), vg_ten.get(x)))
    wv_vung = {v: g for v, g in wv.groupby("vung_app")}
    # ngu canh tu Overture day du: quan an / cho o / dich vu du lich (BallTree haversine)
    from sklearn.neighbors import BallTree
    dd_ov = pd.read_parquet(OV_DD, columns=["loai", "lat", "lon"])
    NHOM_NC = {"an": {"restaurant", "casual_eatery", "coffee_shop", "cafe", "non_alcoholic_beverage_venue", "bar",
                      "fast_food_restaurant", "food_court"},
               "o": {"hotel", "resort", "hostel", "motel", "bed_and_breakfast", "guest_house", "accommodation", "inn"},
               "du_lich": {"travel_service", "tour_operator", "travel_agency"}}
    cay = {}
    for k, s in NHOM_NC.items():
        x = dd_ov[dd_ov.loai.isin(s)]
        cay[k] = BallTree(np.radians(x[["lat", "lon"]].to_numpy()), metric="haversine")
    P = np.radians(np.array([[n["lat"], n["lon"]] for n in nut]))
    nc = {f"{k}_{m}": c.query_radius(P, r=m / 6371000, count_only=True) for k, c in cay.items() for m in (500, 2000)}
    cay_nut = BallTree(P, metric="haversine")
    mat_do = cay_nut.query_radius(P, r=1000 / 6371000, count_only=True) - 1
    Vi = V.assign(ma_app=V.ma_vung.map(lambda m: VUNG_APP.get(m, m))).groupby("ma_app").agg(
        lat=("lat", "mean"), lon=("lon", "mean"), r=("ban_kinh_km", "max"), tour=("so_ngay_tour", "sum"))
    hc = ten_hanh_chinh()
    ten_vung = {loi_ten(x) for x in V.ten_vung} | {loi_ten(x) for x in V.ten_vung.str.split(" - ").explode()}
    bo_dia_danh = 0
    rows = []
    for i, n in enumerate(nut):
        w = W.loc[n["wikidata"]] if n["wikidata"] else None
        ovs = n["ov"]
        g = wv_vung.get(n["vung"])
        co_wv = 0
        if g is not None:
            for x in g.itertuples():
                gan = isinstance(x.lat, float) and np.isfinite(x.lat) and hav(n["lat"], n["lon"], x.lat, x.long) <= 1.0
                if max(giong(x.name, t) for t in n["cac_ten"]) >= 0.8 and (gan or not (isinstance(x.lat, float) and np.isfinite(x.lat))):
                    co_wv = 1
                    break
        # nhom: Wikidata > TEN (vd 'Thac ...' ma Overture gan historic_site) > Overture
        nhom = n["nhom_wd"] or nhom_tu_ten(n["ten"]) or n["nhom_ov"] or "khac"
        if not n.get("ma_dd") and la_dia_danh(n["ten"], hc, ten_vung):
            bo_dia_danh += 1
            continue                                       # dia danh hanh chinh / ten vung (diem co tour thi van giu)
        vg = Vi.loc[n["vung"]]
        rows.append(dict(
            nut=i, ten=n["ten"], vung=n["vung"], lat=n["lat"], lon=n["lon"], nhom=nhom,
            nhom_ten=nhom_tu_ten(n["ten"]) or "khac", wikidata=n["wikidata"],
            ov_ids="|".join(o["id"] for o in ovs), ma_dd="|".join(map(str, n.get("ma_dd", []))),
            chi_tu_du_lieu=int(n.get("chi_tu_du_lieu", False)),
            # dac trung Wikidata
            co_wd=int(w is not None), lien_ket=float(np.log1p(w.so_lien_ket)) if w is not None else 0.0,
            viwiki=int(w.co_viwiki) if w is not None else 0, enwiki=int(w.co_enwiki) if w is not None else 0,
            wd_wikivoyage=int(w.co_wikivoyage) if w is not None else 0, wd_anh=int(w.co_anh) if w is not None else 0,
            di_san=int(w.di_san) if w is not None else 0, wd_commons=int(w.co_commons) if w is not None else 0,
            # dac trung Overture
            so_ban_ghi_ov=len(ovs), ov_tin_cay=max((o["tin_cay"] for o in ovs), default=0.0),
            ov_so_nguon=max((o["so_nguon"] for o in ovs), default=0), ov_web=int(any(o["web"] for o in ovs)),
            # Wikivoyage, ngu canh, vi tri
            wikivoyage=co_wv, mat_do_1km=int(mat_do[i]), **{k: int(v[i]) for k, v in nc.items()},
            kc_tam=float(hav(n["lat"], n["lon"], vg.lat, vg.lon) / vg.r), log_tour_vung=float(np.log1p(vg.tour)),
            # nhan
            y_tour=int(n.get("y_tour", 0)), y_anh=int(n.get("y_anh", 0))))
    print(f"bo {bo_dia_danh} nut chi la dia danh (hanh chinh / ten vung)", flush=True)
    U = pd.DataFrame(rows)
    mx = U.groupby("vung").y_tour.transform("max")
    U["y_chuan"] = np.log1p(U.y_tour) / np.log1p(mx).clip(lower=1e-9)
    U.to_csv(RA, index=False, encoding="utf-8-sig")
    tk = U.groupby("vung").agg(nut=("nut", "size"), co_tour=("y_tour", lambda s: int((s > 0).sum())),
                               chi_du_lieu=("chi_tu_du_lieu", "sum"))
    print(tk.sort_values("nut").to_string())
    print(f"XONG: {len(U)} nut, {int((U.y_tour > 0).sum())} co tour ({time.time() - t0:.0f}s) -> {RA}")


if __name__ == "__main__":
    main()

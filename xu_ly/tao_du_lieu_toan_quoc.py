# -*- coding: utf-8 -*-
"""
DUNG BO DU LIEU TOAN QUOC (33 vung du lich Viet Nam)  ->  data_vn/toan_quoc/

1. VUNG (vung.csv): 33 vung cua lich trinh tour (tour_vn-ngay.csv). Tam = trung vi toa do dia diem tour cua vung,
   ban kinh = phan vi 90 khoang cach toi tam, kep [10; 60] km.
2. DIA DIEM (dia_diem.csv)
   - goc: dia diem tour (tour_vn-dia-diem.csv, 905 diem, ten lay tu Wikidata khi trich tour);
   - 3 vung Da Nang - Hoi An - Hue: thay bang bo DA RA SOAT TAY du_lieu_train/ba_vung/ba_vung-dia-diem.csv (sua ten, gop,
     tach, bo diem sai - sua_dia_diem.csv); dia diem tour bi bo khi ra soat thi khong dua lai;
   - them dia diem Wikidata (data_tour/tu_dien_vn.csv + danh sach rieng Ha Noi / TP.HCM) nam trong khung quet YFCC, cach moi diem da co > 150 m,
     CHI giu neu >= 2 nguoi YFCC khac nhau ghe (bo ten ban do khong ai di);
   - gan ma Wikidata cho dia diem tour: cung ten (bo dau, so voi moi ten vi / en / ten khac) va cach <= 3 km.
3. HANH TRINH (hanh_trinh.csv, luot_ghe.csv)
   - tour: moi ngay lich trinh (gio gia lap 08:00 + thu tu, nhu tour_chuoi.py) - 'hanh vi tap the' cua cong ty tour;
   - YFCC100M (anh Flickr 2004-2014, CC): anh trong 31 khung quet (yfcc_vn, yfcc_vn2), accuracy >= 13, gan dia diem
     gan nhat <= 100 m (250 m cho cong vien / canh quan / thien nhien); tach chuyen khi 2 anh cach > 8 gio; anh lien
     tiep cung diem gop 1 luot -> hanh vi CA NHAN that (co ma nguoi dung, gio that).
4. CHIA TAP A / B / C (cot 'tap' trong hanh_trinh.csv): theo NHOM (tour = nhom tour gan trung, YFCC = nguoi dung) ->
   moi ngay cua 1 nhom vao cung 1 tap (khong ro ri); can theo so hanh trinh 60 / 20 / 20, rieng tung nguon, seed 42.
5. VAN BAN: cau mo ta tour (cau_hoi.jsonl, da che ten dia diem) + tai lieu dia diem; tap train / val / test DAT LAI
   theo A / B / C cua nhom tour (cung mot cach chia cho moi bai toan).
6. CHUOI VUNG (chuoi_vung_tripadvisor.csv): chuoi khach san moi nguoi da o (Zenodo 7967494, TripAdvisor, CC BY 4.0)
   -> vung -> hanh vi chon VUNG DEN that (cap vung), kem kieu chuyen di (gia dinh, cap doi, ...).

CHAY (tu thu muc tripbuilder):  python xu_ly/tao_du_lieu_toan_quoc.py
"""
import glob
import json
import os
import re
import sys
import unicodedata

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(HERE, "data_vn")
D_TRAIN = os.path.join(HERE, "du_lieu_train")   # du lieu train / danh gia
RA = os.path.join(D, "toan_quoc")
RA_TRAIN = os.path.join(os.path.dirname(os.path.dirname(RA)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
KHUNG_BA_VUNG = {"da_nang_hoi_an": (15.75, 16.25, 107.80, 108.60), "hue": (16.10, 16.80, 107.20, 108.00)}
NHOM_RONG = {"Công viên, hồ & cảnh quan", "Thiên nhiên"}
THOI_GIAN = {"Di tích lịch sử": 3600, "Bảo tàng & nghệ thuật": 3600, "Đền, chùa & nhà thờ": 1800, "Chợ & mua sắm": 3600,
             "Công viên, hồ & cảnh quan": 3600, "Quảng trường, phố & công trình": 1800, "Thiên nhiên": 5400,
             "Vui chơi giải trí": 7200}
SEED = 42
RA_SOAT_CLUS = set()
TOUR = os.environ.get("TEN_BO_TOUR", "tour_vn")    # tour_vn2 = ban co them tour moi (tour_chuoi.py voi TEN_BO_TOUR)


def km(la1, lo1, la2, lo2):
    p = np.pi / 180
    a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def bo_dau(x):
    x = unicodedata.normalize("NFD", str(x).lower()).replace("đ", "d")
    return re.sub(r"\s+", " ", "".join(c for c in x if unicodedata.category(c) != "Mn")).strip()


def ma_vung(ten):
    return re.sub(r"[^a-z0-9]+", "_", bo_dau(ten).replace(".", "")).strip("_")


def trong_ba_vung(la, lo):
    return any(a <= la <= b and c <= lo <= d for a, b, c, d in KHUNG_BA_VUNG.values())


def viet_hoa(t):
    t = str(t)
    return " ".join(w[:1].upper() + w[1:] for w in t.split()) if t == t.lower() else t


# ============================================================================ 1. vung
def vung(tdd):
    rows = []
    for v, g in tdd.groupby("vung"):
        la, lo = g.latitude.median(), g.longitude.median()
        r = float(np.clip(np.percentile(km(la, lo, g.latitude.to_numpy(), g.longitude.to_numpy()), 90), 10, 60))
        rows.append(dict(ma_vung=ma_vung(v), ten_vung=v, lat=round(la, 5), lon=round(lo, 5), ban_kinh_km=round(r, 1)))
    vg = pd.DataFrame(rows)
    app = {"Đà Nẵng": "da_nang_hoi_an", "Hội An": "da_nang_hoi_an", "Huế": "hue"}
    vg["vung_app"] = vg.ten_vung.map(app).fillna("")
    return vg


def vung_gan_nhat(la, lo, vg, chi=None):
    g = vg if chi is None else vg[vg.ten_vung.isin(chi)]
    kc = km(la, lo, g.lat.to_numpy(), g.lon.to_numpy())
    j = int(kc.argmin())
    return g.ten_vung.iat[j], kc[j], g.ban_kinh_km.iat[j]


# ============================================================================ 2. dia diem
NGUONG_LICH_TRINH_KM = 60


def kiem_toa_do(tdd, vg):
    """Toa do dia diem tour co NHAT QUAN voi lich trinh khong: moi ngay tour co ghe diem -> khoang cach toi diem GAN NHAT
    khac trong cung ngay (ngay chi 1 diem -> cac diem khac cua ca tour); lay trung vi qua cac ngay.
    -> {clus: (giu, vung, ly_do)}. LOAI khi trung vi > NGUONG_LICH_TRINH_KM VA toa do nam ngoai vung cua nhan
    (ten chung bi gan nham noi cung ten o tinh khac, vd 'chua ong' Da Nang -> TP.HCM, 'cap treo Ba Na' -> Ha Noi).
    Nhan vung sai nhung toa do dung (nhat quan lich trinh) -> sua vung theo toa do (vd 'cho dem Can Tho' gan nhan Ha Tien)."""
    lg = pd.read_csv(os.path.join(D_TRAIN, TOUR, f"{TOUR}-luot-ghe.csv"), encoding="utf-8-sig")
    ng = pd.read_csv(os.path.join(D_TRAIN, TOUR, f"{TOUR}-ngay.csv"), encoding="utf-8-sig")
    lg = lg.merge(ng[["trail_id", "tour"]], on="trail_id")
    t = tdd.set_index("clus")
    ngay, tour = lg.groupby("trail_id").clus.apply(set), lg.groupby("tour").clus.apply(set)
    vgi = vg.set_index("ten_vung")
    out = {}
    for c, g in lg.groupby("clus"):
        ds = []
        for tid, to in zip(g.trail_id, g.tour):
            khac = (ngay[tid] - {c}) or (tour[to] - {c})
            if khac:
                o = t.loc[list(khac)]
                ds.append(km(t.at[c, "latitude"], t.at[c, "longitude"], o.latitude.to_numpy(), o.longitude.to_numpy()).min())
        tv = float(np.median(ds)) if ds else 0.0
        nhan = t.at[c, "vung"]
        la, lo = t.at[c, "latitude"], t.at[c, "longitude"]
        trong = isinstance(nhan, str) and km(la, lo, vgi.at[nhan, "lat"], vgi.at[nhan, "lon"]) <= vgi.at[nhan, "ban_kinh_km"] * 1.5
        rc, kc, bk = vung_gan_nhat(la, lo, vg)
        rc = rc if kc <= bk * 1.5 else None
        if tv <= NGUONG_LICH_TRINH_KM:
            out[c] = (True, nhan if trong else (rc or nhan if isinstance(nhan, str) else "Khác"),
                      "" if trong else f"sua vung theo toa do ({nhan} -> {rc})")
        elif trong:
            out[c] = (True, nhan, "")
        else:
            out[c] = (False, nhan, f"toa do mau thuan lich trinh: cach diem gan nhat cung ngay {tv:.0f} km, "
                                   f"nam ngoai vung '{nhan}' (nghi gan nham noi cung ten)")
    return out


def doi_ma_tour(tdd_moi):
    """ma dia diem tour_vn (cu) -> ma trong bo tour moi: cung ten (bo dau) cach <= 300 m, hoac cach <= 50 m."""
    cu = pd.read_csv(os.path.join(D_TRAIN, "tour_vn", "tour_vn-dia-diem.csv"), encoding="utf-8-sig")
    k_moi = tdd_moi.ten.map(bo_dau).to_numpy()
    out = {}
    for r in cu.itertuples():
        kc = km(r.latitude, r.longitude, tdd_moi.latitude.to_numpy(), tdd_moi.longitude.to_numpy())
        ung = np.where((k_moi == bo_dau(r.ten)) & (kc <= 0.3))[0]
        if not len(ung):
            ung = np.where(kc <= 0.05)[0]
        if len(ung):
            out[str(r.clus)] = str(int(tdd_moi.clus.iat[ung[np.argmin(kc[ung])]]))
    print(f"  doi ma tour_vn -> {TOUR}: {len(out)}/{len(cu)} diem")
    return out


def doc_ra_soat():
    """data_vn/toan_quoc/ra_soat_tu_dong.csv (xu_ly/ra_soat_dia_diem.py): ten (bo dau) -> dong de xuat khoi phuc / xac nhan."""
    f = os.path.join(RA, "ra_soat_tu_dong.csv")
    if not os.path.exists(f):
        return {}
    x = pd.read_csv(f, encoding="utf-8-sig", dtype=str).fillna("")
    out = {}
    for r in x.itertuples():
        out.setdefault(r.khoa_ten, []).append(r)
    return out


def ap_ra_soat(tdd, vg):
    """sua toa do / vung diem tour theo ra soat co bang chung; tra ve tdd moi + tap clus da ra soat."""
    rs = doc_ra_soat()
    tdd = tdd.copy()
    da = set()
    for i in tdd.index:
        for r in rs.get(bo_dau(viet_hoa(tdd.at[i, "ten"])), []):
            if tdd.at[i, "vung"] not in (r.vung_nhan, r.vung_de_xuat) and r.vung_nhan != "":
                continue
            if r.sua_toa_do == "True" and r.lat_de_xuat:
                tdd.at[i, "latitude"], tdd.at[i, "longitude"] = float(r.lat_de_xuat), float(r.lon_de_xuat)
                if r.vung_de_xuat:
                    tdd.at[i, "vung"] = r.vung_de_xuat
            da.add(int(tdd.at[i, "clus"]))
            break
    print(f"  ap dung ra soat co bang chung: {len(da)} diem tour (sua toa do / vung, coi la da xac nhan)")
    return tdd, da


def dia_diem(tdd, vg):
    bv = pd.read_csv(os.path.join(D_TRAIN, "ba_vung", "ba_vung-dia-diem.csv"), encoding="utf-8-sig", dtype=str).fillna("")
    if TOUR != "tour_vn":                                 # tour_clus cua bo ra soat tay tro ma tour_vn CU -> doi sang ma moi
        doi = doi_ma_tour(tdd)
        bv["tour_clus"] = [";".join(dict.fromkeys(doi[c] for c in cs.split(";") if c in doi)) for cs in bv.tour_clus]
        ma_cu = set(doi.values())                         # diem tour CU (da qua ra soat tay: giu / gop / bo)
    else:
        ma_cu = set(tdd.clus.astype(str))
    da_bv = {c for cs in bv.tour_clus for c in cs.split(";") if c}
    # diem tour MOI (chi co trong bo tour moi) nam trong 3 vung: ghep vao diem da ra soat neu cung ten (ke ca ten khac,
    # ten ung dung) trong 2 km (vd 'ba na hills' -> 'Sun World Ba Na Hills'); khong ghep duoc -> giu nhu diem tour thuong
    from difflib import SequenceMatcher
    ten_bv = [[bo_dau(x) for x in [r.ten] + r.ten_khac.split("|") + r.ten_ung_dung.split("|") if len(x.strip()) >= 4]
              for r in bv.itertuples()]
    la_bv, lo_bv = bv.latitude.astype(float).to_numpy(), bv.longitude.astype(float).to_numpy()
    ghep_moi = 0
    for r in tdd.itertuples():
        c = str(r.clus)
        if c in da_bv or c in ma_cu or not trong_ba_vung(r.latitude, r.longitude):
            continue
        a, kc = bo_dau(r.ten), km(r.latitude, r.longitude, la_bv, lo_bv)
        tot = None
        for j in np.where(kc <= 6.0)[0]:                  # ten chua tron ten kia: <= 6 km (toa do tour vung nui tho,
            for b in ten_bv[j]:                           # vd 'ba na hills' lech 5,6 km); ten gan giong: <= 2 km
                ngan, dai = sorted((a, b), key=len)
                s = 1.0 if len(ngan) >= 5 and ngan in dai else (SequenceMatcher(None, a, b).ratio() if kc[j] <= 2 else 0)
                if s >= 0.85 and (tot is None or s > tot[0] or (s == tot[0] and kc[j] < kc[tot[1]])):
                    tot = (s, j)
        if tot:
            j = bv.index[tot[1]]
            bv.at[j, "tour_clus"] = ";".join(x for x in [bv.at[j, "tour_clus"], c] if x)
            da_bv.add(c)
            ghep_moi += 1
    print(f"  diem tour moi trong 3 vung ghep vao diem da ra soat: {ghep_moi}")
    rows = []
    # ---- 3 vung: bo ra soat tay
    for r in bv.itertuples():
        la, lo = float(r.latitude), float(r.longitude)
        v, _, _ = vung_gan_nhat(la, lo, vg, chi=["Đà Nẵng", "Hội An", "Huế"])
        rows.append(dict(ten=r.ten, nhom=r.nhom, latitude=la, longitude=lo, time=int(float(r.time)) if r.time else np.nan, vung=v,
                         tour_clus=r.tour_clus, wikidata=r.wikidata, ten_khac=r.ten_khac,
                         nguon="ba_vung:" + r.nguon, so_lan_nhac_tour=0))
    # ---- noi khac: dia diem tour (kiem tra toa do theo lich trinh; diem da ra soat co bang chung -> giu)
    global RA_SOAT_CLUS
    tdd, RA_SOAT_CLUS = ap_ra_soat(tdd, vg)
    kt = kiem_toa_do(tdd, vg)
    for c in RA_SOAT_CLUS:
        if c in kt:
            kt[c] = (True, tdd.loc[tdd.clus == c, "vung"].iat[0], "")
    loai, sua = [], []
    bo_ra_soat = 0
    for r in tdd.itertuples():
        if str(r.clus) in da_bv:
            continue
        if trong_ba_vung(r.latitude, r.longitude) and r.vung in ("Đà Nẵng", "Hội An", "Huế") and str(r.clus) in ma_cu:
            bo_ra_soat += 1                                       # da bi bo / gop khi ra soat tay 3 vung
            continue
        ten = viet_hoa(r.ten)
        giu, v, ly_do = kt.get(r.clus, (True, r.vung, ""))
        if not giu:
            loai.append(dict(tour_clus=r.clus, ten=ten, vung_nhan=r.vung, latitude=r.latitude, longitude=r.longitude,
                             so_lan_nhac_tour=r.so_lan_nhac, ly_do=ly_do))
            continue
        if ly_do:
            sua.append(ly_do)
        if not isinstance(v, str):                                # diem tour chua gan vung -> vung gan nhat / "Khác"
            v, kc, bk = vung_gan_nhat(r.latitude, r.longitude, vg)
            v = v if kc <= bk * 1.5 else "Khác"
        rows.append(dict(ten=ten, nhom=r.nhom, latitude=r.latitude, longitude=r.longitude, time=r.time,
                         vung=v, tour_clus=str(r.clus), wikidata="",
                         ten_khac=r.ten if ten != r.ten else "", nguon="tour", so_lan_nhac_tour=int(r.so_lan_nhac)))
    pd.DataFrame(loai).to_csv(os.path.join(RA, "dia_diem_loai.csv"), index=False, encoding="utf-8-sig")
    print(f"  kiem tra toa do theo lich trinh: loai {len(loai)} diem (dia_diem_loai.csv), sua vung {len(sua)} diem")
    dd = pd.DataFrame(rows)
    so_nhac = dict(zip(tdd.clus.astype(str), tdd.so_lan_nhac))
    m = dd.nguon.str.startswith("ba_vung")
    dd.loc[m, "so_lan_nhac_tour"] = [sum(int(so_nhac.get(c, 0)) for c in cs.split(";") if c) for cs in dd.tour_clus[m]]
    print(f"  dia diem: ra soat 3 vung {int(m.sum())} + tour noi khac {int((~m).sum())} (bo {bo_ra_soat} diem tour 3 vung "
          f"da loai khi ra soat)")
    # ---- gan Wikidata + ten khac cho dia diem tour
    w = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
    w["k"] = w.ten.map(bo_dau)
    wv = w.sort_values("loai_ten", key=lambda s: s.ne("vi")).drop_duplicates("wikidata")
    gan = 0
    for i in dd.index[dd.wikidata.eq("")]:
        la, lo = dd.at[i, "latitude"], dd.at[i, "longitude"]
        kc = km(la, lo, w.latitude.to_numpy(), w.longitude.to_numpy())
        ung = w[(w.k == bo_dau(dd.at[i, "ten"])) & (kc <= 3)]
        if len(ung) == 0:
            continue
        q = ung.wikidata.iat[0]
        dd.at[i, "wikidata"] = q
        khac = [t for t in w[w.wikidata == q].ten if bo_dau(t) != bo_dau(dd.at[i, "ten"])][:6]
        dd.at[i, "ten_khac"] = " | ".join(dict.fromkeys([x for x in [dd.at[i, "ten_khac"]] + khac if x]))
        gan += 1
    print(f"  gan Wikidata cho {gan} dia diem tour")
    # ---- ung vien Wikidata trong khung YFCC (ngoai 3 vung da ra soat) - loc theo luot ghe YFCC o buoc 3
    from importlib import util
    spec = util.spec_from_file_location("yq", os.path.join(HERE, "thu_thap", "yfcc_quet.py"))
    src = open(spec.origin, encoding="utf-8").read()
    khung = {}
    for ten_bien in ("KHUNG_VN", "KHUNG_VN2", "KHUNG_VN3"):
        mm = re.search(ten_bien + r" = (\{.*?\})\n", src, re.S)
        khung.update(eval(re.sub(r"#.*", "", mm.group(1))))                 # chi doc hang so khung, khong chay script
    # danh sach Wikidata rieng cua Ha Noi / TP.HCM (vn_dia_diem.py, lop rong hon tu dien) - bo "diem nong" khong ten
    for tp in ("ha_noi", "tp_hcm"):
        x = pd.read_csv(os.path.join(D_TRAIN, "yfcc", tp, f"{tp}-dia-diem-mo-rong.csv"), encoding="utf-8-sig")
        x = x[x.wikidata.astype(str).str.startswith("Q") & ~x.ten.astype(str).str.startswith("Khu vực gần")]
        wv = pd.concat([wv, x[["wikidata", "ten", "nhom", "latitude", "longitude", "time"]].assign(loai_ten="vi")])
    wv = wv.drop_duplicates("wikidata")
    them = tho = gop = 0
    for r in wv.itertuples():
        if trong_ba_vung(r.latitude, r.longitude):
            continue
        if not any(a <= r.latitude <= b and c <= r.longitude <= d for a, b, c, d in khung.values()):
            continue
        if round(r.latitude, 2) == r.latitude and round(r.longitude, 2) == r.longitude:
            tho += 1                                              # toa do lam tron ~1 km (vd Thac Yangbay roi vao TP Nha Trang)
            continue
        kc = km(r.latitude, r.longitude, dd.latitude.to_numpy(), dd.longitude.to_numpy())
        if kc.min() <= 0.15:
            continue
        j = trung_ten(r.ten, dd, kc)
        if j is not None:                                         # cung dia diem, khac ten / lech toa do -> gop vao diem co san
            if not dd.at[j, "wikidata"]:
                dd.at[j, "wikidata"] = r.wikidata
            dd.at[j, "ten_khac"] = " | ".join(dict.fromkeys(x for x in [dd.at[j, "ten_khac"], r.ten] if x))
            gop += 1
            continue
        v, kc, bk = vung_gan_nhat(r.latitude, r.longitude, vg)
        if kc > bk * 1.5:
            continue
        dd.loc[len(dd)] = dict(ten=r.ten, nhom=r.nhom, latitude=r.latitude, longitude=r.longitude, time=r.time,
                               vung=v, tour_clus="", wikidata=r.wikidata, ten_khac="", nguon="wikidata_yfcc",
                               so_lan_nhac_tour=0)
        them += 1
    print(f"  ung vien Wikidata trong khung YFCC: {them} (bo {tho} toa do lam tron, gop {gop} trung ten vao diem co san)")
    dd["time"] = dd.time.fillna(dd.nhom.map(THOI_GIAN)).fillna(3600).astype(int)
    dd = gop_trung_ten(dd)
    return dd.reset_index(drop=True), khung


def tho(la, lo):
    return round(la, 2) == la or round(lo, 2) == lo                    # toa do lam tron (sai so >= ~1 km)


def gop_trung_ten(dd):
    """Cung ten (bo dau) trong cung vung -> 1 dia diem (vd 2 'Vinh Ha Long' tu 2 cach viet trong tour). Toa do lay tu
    ban KHONG lam tron, uu tien diem duoc nhac nhieu nhat; gop tour_clus / wikidata / ten_khac / so lan nhac."""
    dd = dd.reset_index(drop=True).copy()
    bo, n = [], 0
    for _, g in dd.groupby([dd.ten.map(bo_dau), dd.vung]):
        if len(g) < 2:
            continue
        g = g.sort_values("so_lan_nhac_tour", ascending=False)
        i = g.index[0]
        tot = [j for j in g.index if not tho(dd.at[j, "latitude"], dd.at[j, "longitude"])]
        if tot:
            dd.at[i, "latitude"], dd.at[i, "longitude"] = dd.at[tot[0], "latitude"], dd.at[tot[0], "longitude"]
        for c, sep in (("tour_clus", ";"), ("wikidata", ";"), ("ten_khac", " | ")):
            dd.at[i, c] = sep.join(dict.fromkeys(x for v in g[c] for x in str(v).split(sep) if x.strip() and x != "nan"))
        dd.at[i, "so_lan_nhac_tour"] = int(g.so_lan_nhac_tour.sum())
        bo += list(g.index[1:])
        n += 1
    print(f"  gop {n} nhom trung ten trong cung vung (bo {len(bo)} dong)")
    return dd.drop(index=bo)


GOP_TAY = {"Đường Nguyễn Huệ": "Phố Đi Bộ Nguyễn Huệ"}       # cung con duong, ten khac han nhau


def trung_ten(ten, dd, kc):
    """chi so dia diem co san TRUNG voi ung vien: cach <= 1 km va ten (hoac ten khac) giong >= 0,9 hoac chua nhau (>= 8 ky tu)."""
    from difflib import SequenceMatcher
    a = bo_dau(ten)
    for j in np.where(kc <= 1.0)[0]:
        ds = [bo_dau(dd.ten.iat[j])] + [bo_dau(x) for x in str(dd.ten_khac.iat[j]).split("|") if x.strip()]
        if GOP_TAY.get(ten) == dd.ten.iat[j]:
            return dd.index[j]
        for b in ds:
            if SequenceMatcher(None, a, b).ratio() >= 0.9 or (min(len(a), len(b)) >= 8 and (a in b or b in a)):
                return dd.index[j]
    return None


# ============================================================================ 3. hanh trinh
def hanh_trinh_tour(dd):
    lg = pd.read_csv(os.path.join(D_TRAIN, TOUR, f"{TOUR}-luot-ghe.csv"), encoding="utf-8-sig")
    ng = pd.read_csv(os.path.join(D_TRAIN, TOUR, f"{TOUR}-ngay.csv"), encoding="utf-8-sig")
    ma = {int(c): k for k, cs in zip(dd.index, dd.tour_clus) for c in str(cs).split(";") if c}
    n0 = len(lg)
    lg = lg[lg.clus.isin(ma)].copy()
    lg["clus"] = lg.clus.map(ma)
    lg = lg.drop_duplicates(["trail_id", "clus"])                       # 2 ten tour cung gop vao 1 diem
    meta = ng.set_index("trail_id")
    print(f"  tour: {n0} luot -> {len(lg)} (bo luot vao diem da loai khi ra soat / trung)")
    return lg, meta


def hanh_trinh_yfcc(dd, khung):
    fs = [f for s in ["", "2", "3"] for f in glob.glob(os.path.join(HERE, "..", f"yfcc_vn{s}", "anh_*.csv"))]
    a = pd.concat([pd.read_csv(f, dtype={"uid": str}) for f in fs]).drop_duplicates("photoid")
    n_tho = len(a)
    a["t"] = pd.to_datetime(a.datetaken, errors="coerce")
    a = a[(a.t.dt.year.between(2004, 2014)) & (a.accuracy >= 13)].copy()
    n_loc = len(a)
    lg, n_gan = anh_thanh_hanh_trinh(a, dd)
    print(f"  YFCC: {n_tho} anh trong khung -> {n_loc} (2004-2014, accuracy >= 13) -> {n_gan} gan duoc dia diem")
    return lg, dict(anh_trong_khung=n_tho, anh_sau_loc=n_loc, anh_gan_dia_diem=n_gan)


def hanh_trinh_commons(dd):
    """anh Wikimedia Commons chup tu 2015 (thu_thap/commons_toan_quoc.py) - gan lai dia diem THEO TOA DO (khong theo ma)."""
    f = os.path.join(RA, "commons_anh.csv")
    if not os.path.exists(f):
        return pd.DataFrame(columns=["trail_id", "user_id", "clus", "so_anh", "t_dau", "t_cuoi"]), {}
    a = pd.read_csv(f, encoding="utf-8-sig").dropna(subset=["lat", "lon", "chup_luc"])
    a = a.rename(columns={"nguoi": "uid"}).drop_duplicates("pageid")
    a["uid"] = a.uid.astype(str)
    a["t"] = pd.to_datetime(a.chup_luc, errors="coerce")
    a = a.dropna(subset=["t"])
    lg, n_gan = anh_thanh_hanh_trinh(a, dd)
    print(f"  Commons: {len(a)} anh (tu 2015) -> {n_gan} gan duoc dia diem, {lg.user_id.nunique() if len(lg) else 0} nguoi")
    return lg, dict(commons_anh=len(a), commons_anh_gan_dia_diem=n_gan)


def anh_thanh_hanh_trinh(a, dd):
    """anh (uid, t, lat, lon) -> luot ghe: gan dia diem gan nhat <= 100 m (250 m thien nhien / cong vien); tach chuyen khi
    2 anh cach > 8 gio; anh lien tiep cung diem gop 1 luot."""
    la, lo = dd.latitude.to_numpy(), dd.longitude.to_numpy()
    ban_kinh = np.where(dd.nhom.isin(NHOM_RONG), 0.25, 0.10)
    gan = np.full(len(a), -1)
    X, Y = a.lat.to_numpy(), a.lon.to_numpy()
    for s in range(0, len(a), 2000):
        kc = km(X[s:s + 2000, None], Y[s:s + 2000, None], la[None, :], lo[None, :])
        j = kc.argmin(1)
        ok = kc[np.arange(len(j)), j] <= ban_kinh[j]
        gan[s:s + 2000] = np.where(ok, j, -1)
    a["clus"] = gan
    a = a[a.clus >= 0].sort_values(["uid", "t"])
    rows, tid = [], 0
    for uid, g in a.groupby("uid", sort=False):
        truoc_t, truoc_c = None, None
        for r in g.itertuples():
            if truoc_t is None or (r.t - truoc_t).total_seconds() > 8 * 3600:
                tid += 1
                truoc_c = None
            if r.clus == truoc_c:
                rows[-1]["so_anh"] += 1
                rows[-1]["t_cuoi"] = r.t
            else:
                rows.append(dict(trail_id=tid, user_id=uid, clus=int(r.clus), so_anh=1, t_dau=r.t, t_cuoi=r.t))
            truoc_t, truoc_c = r.t, r.clus
    return pd.DataFrame(rows, columns=["trail_id", "user_id", "clus", "so_anh", "t_dau", "t_cuoi"]), int(len(a))


# ============================================================================ 3b. lam sach theo do tin cay
def khoa_ten(t, v):
    return (bo_dau(t), v)


def doc_xac_nhan():
    """khoa (ten bo dau, vung) cua dia diem da duoc OSM / Overture / Wikipedia xac nhan (tep cua lan thu thap truoc)."""
    out = {}
    for ten_tep, cot in (("dia_diem_osm.csv", "osm"), ("dia_diem_overture.csv", "ov_id")):
        f = os.path.join(RA, ten_tep)
        if os.path.exists(f):
            x = pd.read_csv(f, encoding="utf-8-sig", dtype=str).fillna("")
            out[cot] = {khoa_ten(t, v) for t, v, c in zip(x.ten, x.vung, x[cot]) if c}
    f = os.path.join(RA, "wikipedia_dia_diem.jsonl")
    if os.path.exists(f):
        x = pd.read_json(f, lines=True)
        out["wiki"] = {khoa_ten(t, v) for t, v in zip(x.ten, x.vung)}
    return out


def lam_sach(dd, vg, lg_t, meta_t, lg_y, lg_c):
    """Cham DO TIN CAY moi dia diem = so nguon DOC LAP xac nhan: Wikidata, OSM, Overture, Wikipedia, >= 2 nguoi chup anh
    (YFCC + Commons), tour 'manh'. Giu: diem ra soat tay, hoac >= 1 nguon xac nhan.
    Tour 'manh' = >= 5 lan nhac, hoac >= 2 lan tu >= 2 cong ty.
    Loai: 0 nguon (thuong la cum tu chung bi bat nham khi trich tour: 'Ho Boi', 'Vuon Dua', 'Giao Hoi Phat Giao Viet Nam').
    Kiem them XUNG DOT TEN - VUNG: ten chua dia danh cua vung khac (vd 'Cho Dam Nha Trang' gan vung TP.HCM):
    toa do o dung vung trong ten -> sua vung; toa do khong o do -> loai (toa do sai)."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tour_chuoi import VUNG as VUNG_TU_KHOA
    xn = doc_xac_nhan()
    k = [khoa_ten(t, v) for t, v in zip(dd.ten, dd.vung)]
    cty = lg_t.merge(meta_t[["nguon"]], left_on="trail_id", right_index=True).groupby("clus").nguon.nunique()
    nguoi = pd.concat([lg_y.assign(u="y" + lg_y.user_id.astype(str)), lg_c.assign(u="c" + lg_c.user_id.astype(str))]
                      ).groupby("clus").u.nunique()
    nguon = pd.DataFrame(index=dd.index)
    nguon["wikidata"] = dd.wikidata.fillna("").ne("")
    for c in ("osm", "ov_id", "wiki"):
        nguon[c] = [x in xn.get(c, set()) for x in k]
    nguon["anh"] = [nguoi.get(i, 0) >= 2 for i in dd.index]
    nguon["ra_soat"] = [any(int(c) in RA_SOAT_CLUS for c in str(dd.at[i, "tour_clus"]).split(";") if c.isdigit())
                        for i in dd.index]
    nguon["tour_manh"] = [(dd.at[i, "so_lan_nhac_tour"] >= 5) or (dd.at[i, "so_lan_nhac_tour"] >= 2 and cty.get(i, 0) >= 2)
                          for i in dd.index]
    dd = dd.copy()
    dd["so_nguon_xac_nhan"] = nguon.sum(1).astype(int)
    dd["nguon_xac_nhan"] = [";".join(c for c in nguon.columns if nguon.at[i, c]) for i in dd.index]
    dd["so_cong_ty"] = [int(cty.get(i, 0)) for i in dd.index]
    ra_soat = dd.nguon.str.startswith("ba_vung") | nguon["ra_soat"]      # ra soat tay 3 vung + ra soat co bang chung
    loai, sua = [], 0
    # ---- xung dot ten - vung
    vgi = vg.set_index("ten_vung")
    for i in dd.index[~ra_soat]:
        ten = " " + bo_dau(dd.at[i, "ten"]) + " "
        if re.match(r" (pho|duong|cong vien|quang truong|tuong|bai bien|cau) ", ten):
            continue                                      # ten rieng dat theo dia danh (Pho Dien Bien Phu, Cong vien Hoa Binh)
        for v2, (la2, lo2, tk) in VUNG_TU_KHOA.items():
            if v2 == dd.at[i, "vung"] or v2 not in vgi.index:
                continue
            if any(f" {w} " in ten for w in tk.split("|") if len(w) >= 5):
                kc = km(dd.at[i, "latitude"], dd.at[i, "longitude"], vgi.at[v2, "lat"], vgi.at[v2, "lon"])
                if kc <= vgi.at[v2, "ban_kinh_km"] * 1.5:
                    dd.at[i, "vung"] = v2
                    sua += 1
                else:
                    loai.append((i, f"ten chua dia danh vung '{v2}' nhung toa do cach vung do {kc:.0f} km (toa do sai)"))
                break
    # ---- ten trung khop MOT muc Wikidata duy nhat ca nuoc nhung toa do cach muc do > 30 km -> toa do sai (vd 'Ho Guom' gan Ha Long)
    bd, toa = bi_danh()
    da_loai = {i for i, _ in loai}
    for i in dd.index[~ra_soat]:
        if i in da_loai or str(dd.at[i, "wikidata"]).startswith("Q"):
            continue
        if set(filter(None, dd.at[i, "nguon_xac_nhan"].split(";"))) - {"tour_manh", "anh"}:
            continue                                  # OSM / Overture / Wikipedia xac nhan TAI DUNG VI TRI -> giu (vd Nui Nhan Phu Yen)
        qs = set()
        for t in {bo_dau(dd.at[i, "ten"]), ten_loi(dd.at[i, "ten"])}:
            qs |= bd.get(t, set())
        if not qs:                                    # ten CHUA ten mot muc Wikidata duy nhat (>= 8 ky tu, co tu dac trung)
            tn = " " + bo_dau(dd.at[i, "ten"]) + " "
            for t, q in bd.items():
                if len(q) == 1 and len(t) >= 8 and dac_trung(t) and f" {t} " in tn:
                    qs |= q
            if len(qs) > 1:
                qs = set()
        if len(qs) == 1:
            c = toa.get(next(iter(qs)))
            if c:
                kc = km(dd.at[i, "latitude"], dd.at[i, "longitude"], c["latitude"], c["longitude"])
                if kc > 30:
                    loai.append((i, f"ten trung khop duy nhat muc Wikidata {next(iter(qs))} nhung cach muc do {kc:.0f} km (toa do sai)"))
                    da_loai.add(i)
    # ---- khong nguon xac nhan
    for i in dd.index[~ra_soat & dd.so_nguon_xac_nhan.eq(0)]:
        if i not in da_loai:
            loai.append((i, f"khong co nguon xac nhan (tour {int(dd.at[i, 'so_lan_nhac_tour'])} lan / "
                            f"{int(cty.get(i, 0))} cong ty, khong Wikidata / OSM / Overture / Wikipedia, < 2 nguoi chup)"))
    bo = [i for i, _ in loai]
    ghi = dd.loc[bo, ["ten", "vung", "latitude", "longitude", "so_lan_nhac_tour"]].assign(ly_do=[r for _, r in loai])
    f = os.path.join(RA, "dia_diem_loai.csv")
    cu = pd.read_csv(f, encoding="utf-8-sig") if os.path.exists(f) else pd.DataFrame()
    pd.concat([cu, ghi.rename(columns={"vung": "vung_nhan"})], ignore_index=True).to_csv(f, index=False, encoding="utf-8-sig")
    print(f"  lam sach: sua vung theo ten {sua}, loai {len(bo)} diem (xung dot ten-vung "
          f"{sum('toa do sai' in r for _, r in loai)}, khong nguon xac nhan {sum('khong co nguon' in r for _, r in loai)})")
    return dd.drop(index=bo), bo


CHUNG = r"\b(khu du lich sinh thai|khu du lich|khu sinh thai|sinh thai|quan the danh thang|quan the|danh thang|khu di tich|di tich|vuon quoc gia|national park|ben thuyen|ben)\b"


def ten_loi(t):
    """ten bo dau, bo tu chung (khu du lich, quan the, danh thang, di tich, ben, vuon quoc gia...) va ten tinh / vung o cuoi."""
    from tour_chuoi import VUNG as VTK, TINH_63
    x = re.sub(CHUNG, " ", bo_dau(t))
    for w in sorted({bo_dau(v) for v in list(VTK) + TINH_63} | {"sai gon", "saigon", "ha noi", "hanoi"}, key=len, reverse=True):
        y = re.sub(rf"\s{re.escape(w)}$", "", x.strip())
        if y != x.strip() and set(y.split()) - LOAI_TU:   # chi cat ten vung khi phan con lai con tu dac trung
            x = y
    return re.sub(r"\s+", " ", x).strip()


_BI_DANH = None


def bi_danh():
    """ten bo dau -> {ma Wikidata} tu tu dien (ten vi / en / ten khac); va ma -> (lat, lon)."""
    global _BI_DANH
    if _BI_DANH is None:
        w = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
        ten = {}
        for t, q in zip(w.ten, w.wikidata):
            ten.setdefault(bo_dau(t), set()).add(q)
        toa = w.drop_duplicates("wikidata").set_index("wikidata")[["latitude", "longitude"]].to_dict("index")
        _BI_DANH = (ten, toa)
    return _BI_DANH


LOAI_TU = {"cho", "dem", "noi", "chua", "den", "ho", "song", "bai", "bien", "cau", "pho", "nha", "tho", "cong", "vien",
           "tuong", "thap", "dinh", "mieu", "lang", "nui", "dao", "hon", "thac", "hang", "dong", "quang", "truong", "khu",
           "vuon", "lang", "co", "di", "bo", "duong", "suoi", "deo", "rung", "vinh", "mui", "ben", "tau", "bao", "tang"}


def dac_trung(loi):
    return bool(set(loi.split()) - LOAI_TU)


def nhom_trung(dd):
    """nhom chi so dia diem TRUNG nhau (hop - tim), cung vung:
       - cung ma Wikidata (ke ca ma cua muc cung ten / bi danh o gan) va cach <= 3 km;
       - TEN LOI trung khop: cach <= 3 km, hoac <= 8 km neu ten loi co tu dac trung (vd 'trang an'; khong ap cho 'cho dem');
       - ten giong >= 0,9 hoac chua nhau (ty le do dai >= 0,6): cach <= 1,5 km (3 km neu co tu dac trung)."""
    from difflib import SequenceMatcher
    idx = list(dd.index)
    cha = {i: i for i in idx}

    def goc(i):
        while cha[i] != i:
            cha[i] = cha[cha[i]]
            i = cha[i]
        return i
    ten = {i: list(dict.fromkeys(y for x in [dd.at[i, "ten"]] + [x for x in str(dd.at[i, "ten_khac"]).split("|") if len(x.strip()) >= 4]
                                 for y in (bo_dau(x), ten_loi(x)) if len(y) >= 4)) for i in idx}
    bd, toa = bi_danh()
    wd = {}
    for i in idx:                                      # ma Wikidata rieng + ma cua MUC CUNG TEN / BI DANH o gan (<= 5 km)
        q = {x for x in str(dd.at[i, "wikidata"]).split(";") if x.startswith("Q")}
        for t in ten[i]:
            for x in bd.get(t, ()):
                c = toa.get(x)
                if c and km(dd.at[i, "latitude"], dd.at[i, "longitude"], c["latitude"], c["longitude"]) <= 5:
                    q.add(x)
        wd[i] = q
    for v, g in dd.groupby("vung"):
        gi = list(g.index)
        la, lo = g.latitude.to_numpy(), g.longitude.to_numpy()
        for a_, i in enumerate(gi):
            kc = km(la[a_], lo[a_], la, lo)
            for b_ in range(a_ + 1, len(gi)):
                if bo_dau(dd.at[gi[a_], "ten"]) == bo_dau(dd.at[gi[b_], "ten"]):   # trung ten day du trong vung -> luon gop
                    cha[goc(gi[a_])] = goc(gi[b_])
                    continue
                if kc[b_] > 8.0:
                    continue
                j = gi[b_]
                trung = bool(wd[i] & wd[j]) and kc[b_] <= 3.0
                if not trung:
                    for x in ten[i]:
                        for y in ten[j]:
                            ngan, dai = sorted((x, y), key=len)
                            gh = 3.0 if dac_trung(ngan) else 1.5     # ten loi co tu dac trung -> cho phep xa hon
                            if (x == y and (kc[b_] <= 3.0 or (dac_trung(x) and len(x) >= 6))) or                                     (kc[b_] <= gh and (SequenceMatcher(None, x, y).ratio() >= 0.9 or
                                                       (len(ngan) >= 6 and ngan in dai and len(ngan) >= 0.6 * len(dai)))):
                                trung = True
                                break
                        if trung:
                            break
                if trung:
                    cha[goc(i)] = goc(j)
    nh = {}
    for i in idx:
        nh.setdefault(goc(i), []).append(i)
    return [g for g in nh.values() if len(g) > 1]


# ============================================================================ 4. chia tap
def chia_tap(ht):
    tap = {}
    for nguon, g in ht.groupby("nguon"):
        so = g.groupby("nhom").size()
        nh = list(so.index)
        np.random.default_rng(SEED).shuffle(nh)
        nh.sort(key=lambda x: -so[x])
        muc = {"A": 0.6 * so.sum(), "B": 0.2 * so.sum(), "C": 0.2 * so.sum()}
        co = {"A": 0, "B": 0, "C": 0}
        for x in nh:
            p = max(muc, key=lambda k: (muc[k] - co[k]) / muc[k])
            tap[x] = p
            co[p] += so[x]
    return ht.nhom.map(tap)


# ============================================================================ 6. chuoi vung TripAdvisor
def chuoi_vung(vg):
    t = pd.read_csv(os.path.join(D, "ngoai", "tripadvisor_chuoi_nguoi_dung.csv"), encoding="utf-8-sig")
    t = t.dropna(subset=["latitude", "longitude"]).copy()
    vs = []
    for la, lo in zip(t.latitude, t.longitude):
        v, kc, bk = vung_gan_nhat(la, lo, vg)
        vs.append(v if kc <= bk * 1.5 else "")
    t["vung_du_lich"] = vs
    t = t[t.vung_du_lich != ""].sort_values(["user_id", "ngay"])
    t = t[["user_id", "ngay", "vung_du_lich", "khach_san_id", "ten", "rating", "tripType"]]
    t = t.rename(columns={"ten": "khach_san", "tripType": "kieu_chuyen_di"})
    return t


def main():
    os.makedirs(RA, exist_ok=True)
    tdd = pd.read_csv(os.path.join(D_TRAIN, TOUR, f"{TOUR}-dia-diem.csv"), encoding="utf-8-sig")
    vg = vung(tdd)
    dd, khung = dia_diem(tdd, vg)
    lg_t, meta_t = hanh_trinh_tour(dd)
    lg_y, tk_y = hanh_trinh_yfcc(dd, khung)
    lg_c, tk_c = hanh_trinh_commons(dd)
    tk_y.update(tk_c)
    # ---- loc ung vien Wikidata: >= 2 nguoi chup anh (YFCC + Commons) khac nhau
    nguoi = pd.concat([lg_y.assign(u="y:" + lg_y.user_id.astype(str)), lg_c.assign(u="c:" + lg_c.user_id.astype(str))]
                      ).groupby("clus").u.nunique()
    ung = dd.index[dd.nguon.eq("wikidata_yfcc")]
    bo = [i for i in ung if nguoi.get(i, 0) < 2]
    print(f"  Wikidata trong khung YFCC: giu {len(ung) - len(bo)} / {len(ung)} (>= 2 nguoi YFCC ghe)")
    lg_y = lg_y[~lg_y.clus.isin(bo)]
    lg_c = lg_c[~lg_c.clus.isin(bo)]
    # gop lai luot lien tiep cung diem sau khi bo
    lg_y = lg_y[lg_y.clus.ne(lg_y.groupby("trail_id").clus.shift())]
    lg_c = lg_c[lg_c.clus.ne(lg_c.groupby("trail_id").clus.shift())]
    dd = dd.drop(index=bo)
    dd, bo2 = lam_sach(dd, vg, lg_t, meta_t, lg_y, lg_c)
    lg_t, lg_y, lg_c = (x[~x.clus.isin(bo2)] for x in (lg_t, lg_y, lg_c))
    # GOP DIEM TRUNG viet khac nhau (vd 'Thac Ban Gioc' / 'Thac Ban Doc', 'Den Ngoc' / 'Den Ngoc Son', 'Ho Guom' /
    # 'Ho Hoan Kiem' qua ten khac Wikidata; ca trung ten sau khi sua vung) -> chuyen luot ghe sang diem giu
    gop = {}
    for g in nhom_trung(dd):
        if len(g) > 1:
            g = dd.loc[g].sort_values(["so_nguon_xac_nhan", "so_lan_nhac_tour"], ascending=False)
            i = g.index[0]
            for c, sep in (("tour_clus", ";"), ("wikidata", ";"), ("ten_khac", " | ")):
                dd.at[i, c] = sep.join(dict.fromkeys(x for v in g[c] for x in str(v).split(sep) if x.strip() and x != "nan"))
            dd.at[i, "so_lan_nhac_tour"] = int(g.so_lan_nhac_tour.sum())
            gop.update({j: i for j in g.index[1:]})
    if gop:
        dd = dd.drop(index=list(gop))
        lg_t, lg_y, lg_c = (x.assign(clus=x.clus.map(lambda c: gop.get(c, c))) for x in (lg_t, lg_y, lg_c))
        print(f"  gop {len(gop)} diem trung (cung Wikidata / ten gan giong / ten chua nhau, <= 1,5 km)")
    lg_t, lg_y, lg_c = (x[x.clus.ne(x.groupby("trail_id").clus.shift())] for x in (lg_t, lg_y, lg_c))
    moi = {c: i for i, c in enumerate(dd.index)}
    dd = dd.reset_index(drop=True)
    dd.insert(0, "ma_dd", range(len(dd)))
    lg_t["clus"], lg_y["clus"], lg_c["clus"] = lg_t.clus.map(moi), lg_y.clus.map(moi), lg_c.clus.map(moi)
    # ---- trail_id moi
    tt = sorted(lg_t.trail_id.unique())
    ty = sorted(lg_y.trail_id.unique())
    ma_t = {t: i for i, t in enumerate(tt)}
    ma_y = {t: i + len(tt) for i, t in enumerate(ty)}
    ht = [dict(trail_id=ma_t[t], nguon="tour", nhom=f"tour:{meta_t.at[t, 'nhom_tour']}",
               nguoi_dung=f"tour:{meta_t.at[t, 'nhom_tour']}", cong_ty=meta_t.at[t, "nguon"], url=meta_t.at[t, "url"],
               ngay_thu=meta_t.at[t, "ngay"], trail_goc=int(t)) for t in tt]           # trail_goc = ma ngay trong bo tour
    u = lg_y.groupby("trail_id").user_id.first()
    ht += [dict(trail_id=ma_y[t], nguon="yfcc", nhom=f"yfcc:{u[t]}", nguoi_dung=f"yfcc:{u[t]}", cong_ty="", url="",
                ngay_thu="") for t in ty]
    tc = sorted(lg_c.trail_id.unique())
    ma_c = {t: i + len(tt) + len(ty) for i, t in enumerate(tc)}
    uc = lg_c.groupby("trail_id").user_id.first()
    ht += [dict(trail_id=ma_c[t], nguon="commons", nhom=f"commons:{uc[t]}", nguoi_dung=f"commons:{uc[t]}", cong_ty="",
                url="", ngay_thu="") for t in tc]
    ht = pd.DataFrame(ht)
    lg_t = lg_t.assign(trail_id=lg_t.trail_id.map(ma_t))
    lg_y = lg_y.assign(trail_id=lg_y.trail_id.map(ma_y))
    lg_c = lg_c.assign(trail_id=lg_c.trail_id.map(ma_c))
    cot = ["trail_id", "clus", "so_anh", "t_dau", "t_cuoi"]
    lg = pd.concat([lg_t[cot], lg_y[cot], lg_c[cot]], ignore_index=True).rename(columns={"clus": "ma_dd"})
    lg["thu_tu"] = lg.groupby("trail_id").cumcount()
    lg = lg[["trail_id", "thu_tu", "ma_dd", "t_dau", "t_cuoi", "so_anh"]]
    vgd = lg.merge(dd[["ma_dd", "vung"]], on="ma_dd").groupby("trail_id").vung.agg(lambda s: s.dropna().mode().iat[0] if s.notna().any() else "")
    ht["vung"] = ht.trail_id.map(vgd)
    ht["so_diem"] = ht.trail_id.map(lg.groupby("trail_id").size())
    t0 = lg.groupby("trail_id").t_dau.first().astype(str)
    ht["ngay_that"] = np.where(ht.nguon.isin(["yfcc", "commons"]), ht.trail_id.map(t0).str[:10], "")
    ht["tap"] = chia_tap(ht)
    # dia diem: so luot / nguoi ghe
    dd["so_luot_tour"] = dd.ma_dd.map(lg[lg.trail_id.isin(ht.trail_id[ht.nguon == "tour"])].groupby("ma_dd").size()).fillna(0).astype(int)
    lgu = lg.merge(ht[["trail_id", "nguoi_dung", "nguon"]], on="trail_id")
    dd["so_nguoi_yfcc"] = dd.ma_dd.map(lgu[lgu.nguon == "yfcc"].groupby("ma_dd").nguoi_dung.nunique()).fillna(0).astype(int)
    vg["so_dia_diem"] = vg.ten_vung.map(dd.vung.value_counts()).fillna(0).astype(int)
    vg["so_ngay_tour"] = vg.ten_vung.map(ht[ht.nguon == "tour"].vung.value_counts()).fillna(0).astype(int)
    vg["so_hanh_trinh_yfcc"] = vg.ten_vung.map(ht[ht.nguon == "yfcc"].vung.value_counts()).fillna(0).astype(int)
    vg["so_hanh_trinh_commons"] = vg.ten_vung.map(ht[ht.nguon == "commons"].vung.value_counts()).fillna(0).astype(int)
    dd["so_nguoi_commons"] = dd.ma_dd.map(lgu[lgu.nguon == "commons"].groupby("ma_dd").nguoi_dung.nunique()).fillna(0).astype(int)
    # ---- van ban: map ma + dat lai tap theo A/B/C cua nhom tour
    q = pd.read_json(os.path.join(D_TRAIN, TOUR, "cau_hoi.jsonl"), lines=True)
    tl = pd.read_json(os.path.join(D_TRAIN, TOUR, "tai_lieu_dia_diem.jsonl"), lines=True)
    ma_tc = {int(c): m for m, cs in zip(dd.ma_dd, dd.tour_clus) for c in str(cs).split(";") if c}
    tap_nhom = dict(zip(ht.nhom, ht.tap))
    q = q[q.clus.isin(ma_tc)].copy()
    q["ma_dd"] = q.clus.map(ma_tc)
    q["tap"] = q.nhom_tour.map(lambda n: {"A": "train", "B": "val", "C": "test"}.get(tap_nhom.get(f"tour:{n}"), "train"))
    q = q[["ma_dd", "cau_che", "cau_goc", "tap", "nhom_tour"]]
    tl = tl[tl.clus.isin(ma_tc)].copy()
    tl["ma_dd"] = tl.clus.map(ma_tc)
    tl = tl.drop_duplicates("ma_dd")[["ma_dd", "tai_lieu"]].merge(dd[["ma_dd", "ten", "nhom", "vung"]], on="ma_dd")
    # ---- chuoi vung
    cv = chuoi_vung(vg)
    # ---- ghi
    dd.to_csv(os.path.join(RA, "dia_diem.csv"), index=False, encoding="utf-8-sig")
    vg.to_csv(os.path.join(RA, "vung.csv"), index=False, encoding="utf-8-sig")
    ht.to_csv(os.path.join(RA_TRAIN, "hanh_trinh.csv"), index=False, encoding="utf-8-sig")
    lg.to_csv(os.path.join(RA_TRAIN, "luot_ghe.csv"), index=False, encoding="utf-8-sig")
    q.to_json(os.path.join(RA_TRAIN, "cau_mo_ta.jsonl"), orient="records", lines=True, force_ascii=False)
    tl.to_json(os.path.join(RA_TRAIN, "tai_lieu_dia_diem.jsonl"), orient="records", lines=True, force_ascii=False)
    cv.to_csv(os.path.join(RA_TRAIN, "chuoi_vung_tripadvisor.csv"), index=False, encoding="utf-8-sig")
    h2 = ht[ht.so_diem >= 2]
    tk = dict(
        bo_tour=TOUR,
        vung=len(vg), dia_diem=len(dd), dia_diem_theo_nguon=dd.nguon.str.split(":").str[0].value_counts().to_dict(),
        dia_diem_co_wikidata=int(dd.wikidata.ne("").sum()),
        hanh_trinh=len(ht), hanh_trinh_theo_nguon=ht.nguon.value_counts().to_dict(),
        hanh_trinh_ge2_diem=h2.nguon.value_counts().to_dict(), luot_ghe=len(lg),
        chuyen_diem=int((ht.so_diem - 1).clip(lower=0).sum()),
        nguoi_dung_yfcc=int(ht[ht.nguon == "yfcc"].nguoi_dung.nunique()),
        nguoi_dung_commons=int(ht[ht.nguon == "commons"].nguoi_dung.nunique()), nhom_tour=int(ht[ht.nguon == "tour"].nhom.nunique()),
        tap_theo_nguon={n: g.tap.value_counts().to_dict() for n, g in ht.groupby("nguon")},
        cau_mo_ta=len(q), cau_theo_tap=q.tap.value_counts().to_dict(), tai_lieu=len(tl),
        chuoi_vung_luot=len(cv), chuoi_vung_nguoi=int(cv.user_id.nunique()),
        chuoi_vung_nguoi_ge2_vung=int((cv.groupby("user_id").vung_du_lich.nunique() >= 2).sum()), **tk_y)
    json.dump(tk, open(os.path.join(RA, "thong_ke.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=int)
    for k, v in tk.items():
        print(f"  {k:<26} {v}")


if __name__ == "__main__":
    main()

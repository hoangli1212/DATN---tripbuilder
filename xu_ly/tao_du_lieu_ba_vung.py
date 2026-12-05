# -*- coding: utf-8 -*-
"""
DUNG BO DU LIEU CHUNG CHO 3 VUNG CHINH: DA NANG - HOI AN - HUE  ->  du_lieu_train/ba_vung/
(cung dinh dang data_vn/<tp>/ de train/huong1_hanh_vi/vn_train.doc_vn("ba_vung") doc duoc)

1. DIA DIEM THONG NHAT (ba_vung-dia-diem.csv)
   goc = dia diem tour (tour_vn-dia-diem.csv) trong 2 khung toa do; them, neu cach moi diem da co > 150 m:
     - dia diem Wikidata cua YFCC Hoi An / Hue (data_vn/<tp>_rong/*-dia-diem-mo-rong.csv, bo "diem nong" khong ten)
     - dia diem Wikidata trong khung Da Nang (data_tour/tu_dien_vn.csv) -> CHI giu neu co anh YFCC ghe
     - dia diem cua ung dung (ung_dung/dia_diem_vn*.csv, vung da_nang_hoi_an / hue)
   moi dia diem giu: tour_clus (ma cu), ten_ung_dung, ten_khac (data_vn/ngoai/ten_khac_dia_diem.csv), nguon.
2. HANH TRINH (ba_vung-luot-ghe.csv + ba_vung-hanh-trinh.csv)
   - tour: ngay lich trinh, chi giu cac diem trong 3 vung (gio gia lap nhu tour_chuoi.py)
   - YFCC: dung lai cho CA 3 vung tren danh sach dia diem chung: anh 2004-2014, accuracy >= 13, gan dia diem gan
     nhat <= 100 m (250 m cho cong vien / canh quan / thien nhien); tach chuyen khi 2 anh cach > 8 gio; anh lien
     tiep cung dia diem gop 1 luot.
   ba_vung-hanh-trinh.csv: trail_id, nguon (tour/yfcc), nhom (de chia tap KHONG ro ri: tour = nhom tour gan trung,
   yfcc = nguoi dung), vung, so_diem.
3. VAN BAN HUONG 2 (ba_vung-cau-hoi.jsonl, ba_vung-tai-lieu.jsonl)
   cau mo ta tour cua dia diem 3 vung (giu nguyen tap train/val/test theo nhom tour), CHE THEM ten goi khac.

CHAY (tu thu muc tripbuilder):  python xu_ly/tao_du_lieu_ba_vung.py
"""

import glob
import json
import os
import re
import unicodedata

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
D = os.path.join(HERE, "data_vn")
D_TRAIN = os.path.join(HERE, "du_lieu_train")   # du lieu train / danh gia
RA = os.path.join(D_TRAIN, "ba_vung")
KHUNG = {"da_nang_hoi_an": (15.75, 16.25, 107.80, 108.60), "hue": (16.10, 16.80, 107.20, 108.00)}
NHOM_RONG = {"Công viên, hồ & cảnh quan", "Thiên nhiên"}
THOI_GIAN = {"Di tích lịch sử": 3600, "Bảo tàng & nghệ thuật": 3600, "Đền, chùa & nhà thờ": 1800, "Chợ & mua sắm": 3600,
             "Công viên, hồ & cảnh quan": 3600, "Quảng trường, phố & công trình": 1800, "Thiên nhiên": 5400,
             "Vui chơi giải trí": 7200}


def vung_cua(la, lo):
    for v, (a, b, c, d) in KHUNG.items():
        if a <= la <= b and c <= lo <= d:
            return v
    return None


def km(la1, lo1, la2, lo2):
    p = np.pi / 180
    a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def chuan(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", str(s)).lower()).strip()


# ============================================================================ 1. dia diem
def dia_diem():
    t = pd.read_csv(os.path.join(D_TRAIN, "tour_vn", "tour_vn-dia-diem.csv"), encoding="utf-8-sig")
    t["vung"] = [vung_cua(a, b) for a, b in zip(t.latitude, t.longitude)]
    t = t[t.vung.notna()].reset_index(drop=True)
    dd = pd.DataFrame({"ten": t.ten, "nhom": t.nhom, "latitude": t.latitude, "longitude": t.longitude, "time": t.time,
                       "vung": t.vung, "tour_clus": t.clus.astype(int).astype(str), "wikidata": "", "nguon": "tour",
                       "ten_ung_dung": ""})
    them = []
    # ---- Wikidata cua YFCC Hoi An / Hue (bo diem nong "Khu vuc gan ...")
    for city in ["hoi_an_rong", "hue_rong"]:
        x = pd.read_csv(os.path.join(D_TRAIN, "yfcc", city, f"{city}-dia-diem-mo-rong.csv"), encoding="utf-8-sig")
        x = x[~x.ten.astype(str).str.startswith("Khu vực gần") & x.wikidata.astype(str).str.startswith("Q")]
        for r in x.itertuples():
            them.append(dict(ten=r.ten, nhom=r.nhom, latitude=r.latitude, longitude=r.longitude, time=r.time,
                             wikidata=r.wikidata, nguon="yfcc_wikidata"))
    # ---- Wikidata trong khung Da Nang (tu dien), ten tieng Viet uu tien
    w = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
    w = w.sort_values("loai_ten", key=lambda s: s.ne("vi")).drop_duplicates("wikidata")
    w = w[[vung_cua(a, b) == "da_nang_hoi_an" for a, b in zip(w.latitude, w.longitude)]]
    for r in w.itertuples():
        them.append(dict(ten=r.ten, nhom=r.nhom, latitude=r.latitude, longitude=r.longitude, time=r.time,
                         wikidata=r.wikidata, nguon="wikidata_dn"))
    for r in them:
        v = vung_cua(r["latitude"], r["longitude"])
        if v is None:
            continue
        kc = km(r["latitude"], r["longitude"], dd.latitude.to_numpy(), dd.longitude.to_numpy())
        j = int(kc.argmin())
        if kc[j] <= 0.15:
            if not dd.at[j, "wikidata"]:
                dd.at[j, "wikidata"] = r["wikidata"]
            continue
        dd.loc[len(dd)] = dict(ten=r["ten"], nhom=r["nhom"], latitude=r["latitude"], longitude=r["longitude"],
                               time=r["time"], vung=v, tour_clus="", wikidata=r["wikidata"], nguon=r["nguon"],
                               ten_ung_dung="")
    # ---- dia diem cua ung dung
    a = pd.concat([pd.read_csv(os.path.join(HERE, "ung_dung", f)) for f in ["dia_diem_vn.csv", "dia_diem_vn_tu_dong.csv"]])
    a = a[a.vung.isin(KHUNG)]
    tc = {c: i for i, cs in enumerate(dd.tour_clus) for c in cs.split(";") if c}
    for r in a.itertuples():
        ma = [tc[c] for c in str(r.clus).split(";") if c.strip() in tc]
        if ma:
            j = ma[0]
        else:
            kc = km(r.lat, r.lon, dd.latitude.to_numpy(), dd.longitude.to_numpy())
            j = int(kc.argmin()) if kc.min() <= 0.15 else None
        if j is None:
            dd.loc[len(dd)] = dict(ten=r.ten, nhom=r.nhom, latitude=r.lat, longitude=r.lon, time=int(r.phut) * 60,
                                   vung=r.vung, tour_clus="", wikidata="", nguon="ung_dung", ten_ung_dung=r.ten)
        else:
            dd.at[j, "ten_ung_dung"] = (dd.at[j, "ten_ung_dung"] + " | " if dd.at[j, "ten_ung_dung"] else "") + r.ten
    tk = pd.read_csv(os.path.join(D, "ngoai", "ten_khac_dia_diem.csv"))
    tk = dict(zip(tk.clus.astype(str), tk.ten_khac))
    dd["ten_khac"] = dd.tour_clus.map(lambda c: tk.get(c, ""))
    dd = sua_dia_diem(dd)
    dd = lam_sach_ten_khac(dd)
    dd["time"] = dd.time.fillna(dd.nhom.map(THOI_GIAN)).fillna(3600).astype(int)
    dd.to_csv(os.path.join(RA, "ba_vung-dia-diem-goc.csv"), index=False, encoding="utf-8-sig")   # truoc khi mo rong
    dd = mo_rong(dd)
    dd = sua_dia_diem(dd, lan_hai=True)                                # dong sua cho dia diem MO RONG (vd 'An Bang')
    # ten tu tour viet thuong het ("cho han") -> viet hoa de hien thi; ten cu giu trong ten_khac
    for i in dd.index:
        t = str(dd.at[i, "ten"])
        if t == t.lower():
            dd.at[i, "ten_khac"] = them_ten(dd.at[i, "ten_khac"], [t])
            dd.at[i, "ten"] = " ".join(w[:1].upper() + w[1:] for w in t.split())
    dd.insert(0, "clus", range(len(dd)))
    return dd


def tach_ten(x):
    return [t.strip() for t in x.split("|") if t.strip() and t.strip().lower() != "nan"] if isinstance(x, str) else []


def them_ten(cu, moi):
    ds = tach_ten(cu) + [str(x).strip() for x in moi if isinstance(x, str) and x.strip() and x.strip().lower() != "nan"]
    return " | ".join(dict.fromkeys(ds))


def sua_dia_diem(dd, lan_hai=False):
    """Ap dung du_lieu_train/ba_vung/sua_dia_diem.csv (tay, co ly do): sua ten / nhom / vung / toa do, gop trung, bo.
    Ten cu cua dia diem bi gop / doi ten duoc giu lai trong ten_khac (de do ten va che ten).
    Goi 2 lan: truoc mo_rong (dia diem tour / Wikidata) va sau mo_rong (lan_hai=True, dia diem moi tim duoc);
    lan hai bo qua im lang cac dong da ap dung o lan dau."""
    f = os.path.join(RA, "sua_dia_diem.csv")
    if not os.path.exists(f):
        return dd
    s = pd.read_csv(f, encoding="utf-8-sig", dtype=str).fillna("")
    dd = dd.reset_index(drop=True).copy()
    for r in s[s.hanh_dong == "them"].itertuples():                   # dia diem moi them tay (vd tach chua Linh Ung)
        if r.ten not in set(dd.ten):
            dd.loc[len(dd)] = dict(ten=r.ten, nhom=r.nhom_moi, latitude=float(r.lat_moi), longitude=float(r.lon_moi),
                                   time=np.nan, vung=r.vung_moi, tour_clus="", wikidata="", nguon="them_tay",
                                   ten_ung_dung="", ten_khac="")
    vi_tri = {t: i for i, t in enumerate(dd.ten)}
    for r in s[s.hanh_dong == "gop"].itertuples():
        i, j = vi_tri.get(r.ten), vi_tri.get(r.gop_vao)
        if i is None or j is None:
            if not lan_hai:
                print("   bo qua dong sua (khong thay ten):", r.ten)
            continue
        for c in ["tour_clus", "wikidata", "ten_ung_dung"]:
            a, b = str(dd.at[j, c] or ""), str(dd.at[i, c] or "")
            sep = ";" if c != "ten_ung_dung" else " | "
            dd.at[j, c] = sep.join(x for x in dict.fromkeys((a + sep + b).split(sep)) if x.strip())
        dd.at[j, "ten_khac"] = them_ten(dd.at[j, "ten_khac"], [dd.at[i, "ten"]] + tach_ten(dd.at[i, "ten_khac"]))
        dd.at[i, "nguon"] = "_gop"
    for r in s[s.hanh_dong == "bo"].itertuples():
        if r.ten in vi_tri:
            dd.at[vi_tri[r.ten], "nguon"] = "_bo"
    for r in s[s.hanh_dong == "sua"].itertuples():
        i = vi_tri.get(r.ten)
        if i is None:
            continue
        if r.ten_moi:
            dd.at[i, "ten_khac"] = them_ten(dd.at[i, "ten_khac"], [dd.at[i, "ten"]])
            dd.at[i, "ten"] = r.ten_moi
        if r.nhom_moi:
            dd.at[i, "nhom"] = r.nhom_moi
        if r.vung_moi:
            dd.at[i, "vung"] = r.vung_moi
        if r.lat_moi and r.lon_moi:
            dd.at[i, "latitude"], dd.at[i, "longitude"] = float(r.lat_moi), float(r.lon_moi)
    for r in s[s.ten_khac_them != ""].itertuples() if "ten_khac_them" in s else []:
        t = r.ten_moi or r.ten
        j = next((k for k in range(len(dd)) if dd.at[k, "ten"] == t), None)
        if j is not None:
            dd.at[j, "ten_khac"] = them_ten(dd.at[j, "ten_khac"], r.ten_khac_them.split(";"))
    # ---- tu dong gop: cung ten (bo dau, chu thuong) va cach <= 3 km -> giu dong tour, toa do lay theo Wikidata / YFCC
    def bd(x):
        x = unicodedata.normalize("NFD", str(x).lower()).replace("đ", "d")
        return re.sub(r"\s+", " ", "".join(ch for ch in x if unicodedata.category(ch) != "Mn")).strip()
    con = dd[~dd.nguon.isin(["_gop", "_bo"])]
    for k, g in con.groupby(con.ten.map(bd)):
        if len(g) < 2:
            continue
        g = g.sort_values("nguon", key=lambda s: s.ne("tour"))
        i = g.index[0]
        for j in g.index[1:]:
            if km(dd.at[i, "latitude"], dd.at[i, "longitude"], dd.at[j, "latitude"], dd.at[j, "longitude"]) > 3:
                continue
            if dd.at[j, "nguon"] != "tour":
                dd.at[i, "latitude"], dd.at[i, "longitude"] = dd.at[j, "latitude"], dd.at[j, "longitude"]
            for c in ["tour_clus", "wikidata"]:
                dd.at[i, c] = ";".join(x for x in dict.fromkeys(f"{dd.at[i, c] or ''};{dd.at[j, c] or ''}".split(";")) if x)
            dd.at[i, "ten_khac"] = them_ten(dd.at[i, "ten_khac"], [dd.at[j, "ten"]] + tach_ten(dd.at[j, "ten_khac"]))
            dd.at[j, "nguon"] = "_gop"
            print(f"   tu dong gop trung ten: {dd.at[j, 'ten']}")
    n0 = len(dd)
    dd = dd[~dd.nguon.isin(["_gop", "_bo"])].reset_index(drop=True)
    print(f"  sua_dia_diem.csv{' (lan 2, sau mo rong)' if lan_hai else ''}: {n0} -> {len(dd)} dia diem (gop {int((s.hanh_dong == 'gop').sum())}, "
          f"bo {int((s.hanh_dong == 'bo').sum())}, sua {int((s.hanh_dong == 'sua').sum())})")
    return dd


def lam_sach_ten_khac(dd):
    """Dia diem co tu chi loai (cho, cau, chua...): bo ten khac KHONG co tu chi loai ma chi la mot phan ten goc
    (vd 'Son Tra' cua 'cho dem Son Tra' -> de nham voi ban dao Son Tra khi do ten / tim bai Wikipedia)."""
    from tim_dia_diem_ba_vung import kieu, tu_dac_trung
    bo = 0
    for i in dd.index:
        if not kieu(dd.at[i, "ten"]):
            continue
        goc = tu_dac_trung(dd.at[i, "ten"])
        giu = []
        for t in tach_ten(dd.at[i, "ten_khac"]):
            if not kieu(t) and tu_dac_trung(t) and tu_dac_trung(t) < goc:
                bo += 1
                continue
            giu.append(t)
        dd.at[i, "ten_khac"] = " | ".join(giu)
    print(f"  bo {bo} ten khac thieu tu chi loai (vd 'Son Tra' cua 'cho dem Son Tra')")
    return dd


def mo_rong(dd):
    """Them dia diem MOI tim duoc (xu_ly/tim_dia_diem_ba_vung.py -> dia_diem_mo_rong.csv, cot khop_ten rong)."""
    f = os.path.join(RA, "dia_diem_mo_rong.csv")
    if not os.path.exists(f):
        return dd
    m = pd.read_csv(f, encoding="utf-8-sig").fillna("")
    m = m[m.giu == "co"]
    # dia diem dang co duoc nguon khac XAC NHAN: danh dau giu lai + bo sung ten khac tu cac nguon do
    vi_tri = {t: i for i, t in enumerate(dd.ten)}
    dd["xac_nhan"] = ""
    for r in m[m.khop_ten != ""].itertuples():
        j = vi_tri.get(r.khop_ten)
        if j is not None:
            dd.at[j, "ten_khac"] = them_ten(dd.at[j, "ten_khac"], [r.ten] + tach_ten(r.ten_khac)[:6])
            dd.at[j, "xac_nhan"] = r.nguon
    m = m[m.khop_ten == ""]
    for r in m.itertuples():
        dd.loc[len(dd)] = dict(ten=r.ten, nhom=r.nhom, latitude=r.lat, longitude=r.lon, time=np.nan, vung=r.vung,
                               tour_clus="", wikidata="", nguon="mo_rong:" + r.nguon, ten_ung_dung="",
                               ten_khac=r.ten_khac, xac_nhan=r.nguon)
    print(f"  them {len(m)} dia diem mo rong")
    return dd


# ============================================================================ 2. hanh trinh
def hanh_trinh_tour(dd):
    lg = pd.read_csv(os.path.join(D_TRAIN, "tour_vn", "tour_vn-luot-ghe.csv"), encoding="utf-8-sig")
    ng = pd.read_csv(os.path.join(D_TRAIN, "tour_vn", "tour_vn-ngay.csv"), encoding="utf-8-sig")
    ma = {int(c): k for k, cs in zip(dd.clus, dd.tour_clus) for c in cs.split(";") if c}
    lg = lg[lg.clus.isin(ma)].copy()
    lg["clus"] = lg.clus.map(ma)
    lg = lg.merge(ng[["trail_id", "nhom_tour"]], on="trail_id")
    return lg, {t: f"tour:{n}" for t, n in zip(lg.trail_id, lg.nhom_tour)}


def hanh_trinh_yfcc(dd):
    fs = [f for s in ["", "2"] for f in glob.glob(os.path.join(HERE, "..", f"yfcc_vn{s}", "anh_[0-9]*.csv"))]
    a = pd.concat([pd.read_csv(f, dtype={"uid": str}) for f in fs]).drop_duplicates("photoid")
    a["t"] = pd.to_datetime(a.datetaken, errors="coerce")
    a = a[(a.t.dt.year.between(2004, 2014)) & (a.accuracy >= 13)]
    a = a[[vung_cua(x, y) is not None for x, y in zip(a.lat, a.lon)]].copy()
    la, lo = dd.latitude.to_numpy(), dd.longitude.to_numpy()
    ban_kinh = np.where(dd.nhom.isin(NHOM_RONG), 0.25, 0.10)
    gan = []
    for x, y in zip(a.lat.to_numpy(), a.lon.to_numpy()):
        kc = km(x, y, la, lo)
        j = int(kc.argmin())
        gan.append(j if kc[j] <= ban_kinh[j] else -1)
    a["clus"] = gan
    so_anh_tho = len(a)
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
                rows.append(dict(trail_id=tid, user_id=uid, clus=r.clus, so_anh=1, t_dau=r.t, t_cuoi=r.t))
            truoc_t, truoc_c = r.t, r.clus
    lg = pd.DataFrame(rows)
    return lg, {t: f"yfcc:{u}" for t, u in zip(lg.trail_id, lg.user_id)}, so_anh_tho, len(a)


BA_NA = {"Sun World Bà Nà Hills", "Cầu Vàng (Bà Nà)", "Chùa Linh Ứng Bà Nà"}
LINH_UNG_KHAC = {"Chùa Linh Ứng Bãi Bụt (Sơn Trà)": {"Bán đảo Sơn Trà", "Bãi biển Mỹ Khê", "Chùa Linh Ứng Bãi Bụt (Sơn Trà)",
                                                       "chợ đêm sơn trà", "cầu rồng", "chợ hàn"},
                 "Chùa Linh Ứng Non Nước": {"Ngũ Hành Sơn", "Làng đá mỹ nghệ Non Nước", "Bãi Tắm Non Nước", "động huyền không"}}


def tach_linh_ung(lg, dd, trail_tour):
    """'Chua Linh Ung' trong tour la ten chung cua 3 chua. Luot ghe trong ngay tour KHONG co diem Ba Na nhung co diem
    Son Tra (hoac Ngu Hanh Son) -> chuyen sang chua Linh Ung Bai But (hoac Non Nuoc). YFCC da gan theo toa do that."""
    ma = dict(zip(dd.ten, dd.clus))
    if "Chùa Linh Ứng Bà Nà" not in ma:
        return lg
    goc = ma["Chùa Linh Ứng Bà Nà"]
    ten_cua = dict(zip(dd.clus, dd.ten))
    lg = lg.copy()
    doi = 0
    for tid, g in lg[lg.trail_id.isin(trail_tour)].groupby("trail_id"):
        if goc not in set(g.clus):
            continue
        ten = {ten_cua.get(c) for c in g.clus}
        if ten & (BA_NA - {"Chùa Linh Ứng Bà Nà"}):
            continue
        for dich, lan_can in LINH_UNG_KHAC.items():
            if dich in ma and ten & lan_can:
                m = (lg.trail_id == tid) & (lg.clus == goc)
                lg.loc[m, "clus"] = ma[dich]
                doi += int(m.sum())
                break
    print(f"  tach chua Linh Ung: chuyen {doi} luot ghe tour sang Bai But / Non Nuoc")
    return lg


# ============================================================================ 3. van ban
def van_ban(dd):
    q = pd.read_json(os.path.join(D_TRAIN, "tour_vn", "cau_hoi.jsonl"), lines=True)
    tl = pd.read_json(os.path.join(D_TRAIN, "tour_vn", "tai_lieu_dia_diem.jsonl"), lines=True)
    ma = {int(c): k for k, cs in zip(dd.clus, dd.tour_clus) for c in cs.split(";") if c}
    ten_khac = {k: [chuan(x) for x in s.split("|") if len(x.strip()) >= 4] for k, s in zip(dd.clus, dd.ten_khac) if s}
    q = q[q.clus.isin(ma)].copy()
    q["clus"] = q.clus.map(ma)
    da_che_them = 0
    out = []
    for r in q.itertuples():
        c = r.cau_che
        for t in sorted(ten_khac.get(r.clus, []), key=len, reverse=True):
            moi = re.sub(rf"(?<!\w){re.escape(t)}(?!\w)", "[địa điểm]", c)
            if moi != c:
                da_che_them += 1
                c = moi
        out.append(dict(clus=int(r.clus), cau_che=c, cau_goc=r.cau_goc, tap=r.tap, nhom_tour=int(r.nhom_tour)))
    tl = tl[tl.clus.isin(ma)].copy()
    tl["clus"] = tl.clus.map(ma)
    return out, tl, da_che_them


def main():
    os.makedirs(RA, exist_ok=True)
    dd = dia_diem()
    lg_t, nhom_t = hanh_trinh_tour(dd)
    lg_y, nhom_y, anh_tho, anh_gan = hanh_trinh_yfcc(dd)
    # trail_id moi, khong trung giua 2 nguon
    ma_t = {t: i for i, t in enumerate(sorted(lg_t.trail_id.unique()))}
    ma_y = {t: i + len(ma_t) for i, t in enumerate(sorted(lg_y.trail_id.unique()))}
    meta = [dict(trail_id=ma_t[t], nguon="tour", nhom=nhom_t[t]) for t in ma_t] + \
           [dict(trail_id=ma_y[t], nguon="yfcc", nhom=nhom_y[t]) for t in ma_y]
    lg_t["trail_id"] = lg_t.trail_id.map(ma_t)
    lg_y["trail_id"] = lg_y.trail_id.map(ma_y)
    lg = pd.concat([lg_t[["trail_id", "user_id", "clus", "so_anh", "t_dau", "t_cuoi"]], lg_y], ignore_index=True)
    # bo dia diem khong co ai ghe, tru dia diem tour / ung dung / mo rong (da xac nhan tu nhieu nguon)
    ghe = set(lg.clus)
    # Wikidata Da Nang chua ai ghe: chi giu khi Overture / Wikivoyage xac nhan (loai ten ban do: Khe Bao, Da Krenh...)
    xn = dd.get("xac_nhan", pd.Series("", index=dd.index)).fillna("")
    xn_ok = xn.ne("") & ~(dd.nguon.eq("wikidata_dn") & ~xn.str.contains("overture|wikivoyage"))
    giu = dd.clus.isin(ghe) | dd.nguon.isin(["tour", "ung_dung", "them_tay"]) | dd.ten_ung_dung.ne("") | \
        dd.nguon.str.startswith("mo_rong") | xn_ok
    bo = int((~giu).sum())
    dd = dd[giu].copy()
    moi = {c: i for i, c in enumerate(dd.clus)}
    dd["clus"] = dd.clus.map(moi)
    lg["clus"] = lg.clus.map(moi)
    lg = tach_linh_ung(lg, dd, set(meta[k]["trail_id"] for k in range(len(meta)) if meta[k]["nguon"] == "tour"))
    meta = pd.DataFrame(meta)
    vg = lg.merge(dd[["clus", "vung"]], on="clus").groupby("trail_id").vung.agg(lambda s: s.mode().iat[0])
    meta["vung"] = meta.trail_id.map(vg)
    meta["so_diem"] = meta.trail_id.map(lg.groupby("trail_id").size())
    dd.to_csv(os.path.join(RA, "ba_vung-dia-diem.csv"), index=False, encoding="utf-8-sig")
    lg.to_csv(os.path.join(RA, "ba_vung-luot-ghe.csv"), index=False, encoding="utf-8-sig")
    meta.to_csv(os.path.join(RA, "ba_vung-hanh-trinh.csv"), index=False, encoding="utf-8-sig")
    # ---- van ban (dung clus moi)
    dd_tam = dd.copy()
    cau, tl, che = van_ban(dd_tam)
    with open(os.path.join(RA, "ba_vung-cau-hoi.jsonl"), "w", encoding="utf-8") as f:
        for x in cau:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    tl.to_json(os.path.join(RA, "ba_vung-tai-lieu.jsonl"), orient="records", lines=True, force_ascii=False)
    # ---- bao cao
    cq = pd.DataFrame(cau)
    tk = {
        "dia_diem": len(dd), "dia_diem_theo_nguon": dd.nguon.value_counts().to_dict(),
        "dia_diem_theo_vung": dd.vung.value_counts().to_dict(), "dia_diem_bo_vi_khong_ai_ghe": bo,
        "hanh_trinh": int(meta.shape[0]), "hanh_trinh_theo_nguon": meta.nguon.value_counts().to_dict(),
        "hanh_trinh_>=2_diem": meta[meta.so_diem >= 2].groupby("nguon").size().to_dict(),
        "hanh_trinh_theo_vung": meta.vung.value_counts().to_dict(), "luot_ghe": int(len(lg)),
        "yfcc_anh_trong_khung": anh_tho, "yfcc_anh_gan_duoc_dia_diem": anh_gan,
        "yfcc_nguoi_dung": int(lg_y.user_id.nunique()),
        "cau_mo_ta": int(len(cq)), "cau_mo_ta_theo_tap": cq.tap.value_counts().to_dict(),
        "cau_che_them_ten_khac": che, "tai_lieu": int(len(tl)),
    }
    json.dump(tk, open(os.path.join(RA, "thong_ke.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in tk.items():
        print(f"  {k:<30} {v}")


if __name__ == "__main__":
    main()

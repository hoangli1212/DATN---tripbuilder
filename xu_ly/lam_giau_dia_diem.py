# -*- coding: utf-8 -*-
"""
LAM GIAU THUOC TINH DIA DIEM CUA BO TOAN QUOC BANG DU LIEU THAT (khong uoc luong tay, khong dien gia tri mac dinh):

1. THOI GIAN LUU LAI THAT (anh YFCC + Commons): moi luot ghe co >= 2 anh -> phut tu anh dau toi anh cuoi (<= 5 gio).
   Trung vi / phan vi 75 khi diem co >= 3 luot do duoc. Day la CAN DUOI (khach o lau hon khoang thoi gian chup anh).
2. BUOI TRONG NGAY THEO LICH TRINH TOUR: trong mo ta ngay tour, ten dia diem nam sau moc 'Sang / Trua / Chieu / Toi /
   Dem' nao -> dem; ty le sang / trua / chieu / toi moi diem (>= 3 lan dem duoc).
3. GIO CHUP ANH THAT: ty le luot ghe (YFCC + Commons) bat dau 5-11h / 11-14h / 14-18h / 18-24h; >= 5 luot.
4. MUA (vung_thang_anh.csv): moi vung x thang, so ngay-nguoi chup anh (moi nguoi 1 lan / ngay) -> ty le theo thang
   (2004-2026, YFCC + Commons). Bo vung < 30 ngay-nguoi.
5. TINH / THANH PHO: tinh cua muc Wikidata gan nhat (<= 15 km, data_tour/tu_dien_vn.csv).
6. THE CHI TIET (hoc may, nhieu nhan): 12 the (bien dao, nui deo, thac / hang, song ho, tam linh, lich su, bao tang -
   nghe thuat, cho - mua sam, vui choi, cong vien - sinh thai, ngam canh, cau - cong trinh).
   NHAN HUAN LUYEN: loai hinh CO CAU TRUC tu OSM (loai_osm) va Overture (ov_loai) - doc lap voi van ban.
   DAC TRUNG: ten + ten khac + cau mo ta tour (tap train) + phan mo dau Wikipedia -> TF-IDF (tu + ky tu) -> Logistic
   Regression mot-chong-phan-con-lai (them 8 nhom tho lam dac trung). Danh gia: kiem dinh cheo 5 phan (phan tang) tren cac diem co nhan; so voi luat
   anh xa tu 8 nhom tho. Nguong xac suat moi the chon tren du doan kiem dinh cheo (toi da F1).
Ra: data_vn/toan_quoc/dia_diem_lam_giau.csv, vung_thang_anh.csv; results/the_dia_diem_danh_gia.md
CHAY (tu thu muc tripbuilder, sau tao_du_lieu_toan_quoc.py va thu thap OSM / Overture / Wikipedia):
    python xu_ly/lam_giau_dia_diem.py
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
TQ = os.path.join(HERE, "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402

# BO TOUR da dung de dung data_vn/toan_quoc (ghi trong thong_ke.json) - KHONG doc bien moi truong (de tranh lech bo)
TOUR = json.load(open(os.path.join(TQ, "thong_ke.json"), encoding="utf-8")).get("bo_tour", "tour_vn")

THE = {
    "bien_dao": (r"natural=(beach|bay)|^(beach|island|pier)$", "Biển, đảo"),
    "nui_deo": (r"natural=peak|^mountain$", "Núi, đèo"),
    "thac_hang": (r"natural=(cave_entrance|waterfall)|^waterfall$", "Thác, hang động"),
    "song_ho": (r"^(lake|river)$", "Sông, hồ"),
    "tam_linh": (r"amenity=place_of_worship|^religious_organization$", "Tâm linh"),
    "lich_su": (r"historic=|^(historic_site|monument)$", "Lịch sử, di tích"),
    "bao_tang": (r"tourism=(museum|gallery)|^(museum|art_gallery|arts_and_entertainment|theatre_venue|cultural_center|music_venue)$",
                 "Bảo tàng, nghệ thuật"),
    "cho": (r"amenity=marketplace|^(market|farmers_market)$", "Chợ, mua sắm"),
    "vui_choi": (r"tourism=(theme_park|zoo)|^(amusement_park|zoo|animal_attraction|fairgrounds|amusement_attraction|playground)$",
                 "Vui chơi"),
    "cong_vien": (r"leisure=park|^(park|national_park|nature_reserve|garden|forest)$", "Công viên, sinh thái"),
    "ngam_canh": (r"tourism=viewpoint", "Ngắm cảnh"),
    "cong_trinh": (r"^(bridge|public_plaza|sculpture_statue|stadium_arena)$", "Cầu, công trình"),
}
# luat so sanh: 8 nhom tho -> the (moc so sanh cho mo hinh)
LUAT_NHOM = {"Đền, chùa & nhà thờ": "tam_linh", "Di tích lịch sử": "lich_su", "Bảo tàng & nghệ thuật": "bao_tang",
             "Chợ & mua sắm": "cho", "Vui chơi giải trí": "vui_choi", "Công viên, hồ & cảnh quan": "cong_vien",
             "Thiên nhiên": "nui_deo", "Quảng trường, phố & công trình": "cong_trinh"}
TIEN_TO = {"thac_hang": r"(thac|hang|dong) ", "bien_dao": r"(vinh|bai bien|bai|bien|dao|hon|cu lao|mui) ",
           "song_ho": r"(ho(?! chi minh)|song|dam|pha) ", "nui_deo": r"(nui|deo|doi) ",
           "tam_linh": r"(chua|den|nha tho|mieu|thien vien|tinh xa|thanh that|dinh|lang mo) ",
           "bao_tang": r"(bao tang|nha hat|trien lam) ", "cho": r"(cho|pho di bo) ", "cong_trinh": r"(cau|thap|toa|quang truong) ",
           "cong_vien": r"(cong vien|vuon quoc gia|vuon|khu bao ton|rung) ", "vui_choi": r"(cong vien nuoc|khu vui choi|thuy cung) "}
MOC_BUOI = re.compile(r"(?:^|[\n.;:!•\-–])\s*(?:buổi\s+)?(sáng|trưa|chiều|tối|đêm)\b", re.I)
# moc gio CHAC CHAN: co phut ('07h30', '14:00', '8g15') hoac 'Xh' dau dong ('8h Doan khoi hanh'); bo '2 gio' (thoi luong)
MOC_GIO = re.compile(r"(?<![\d.,])([01]?\d|2[0-3])\s*(?:h|g|:)\s*([0-5]\d)(?!\d)|(?:^|\n)\s*([01]?\d|2[0-3])\s*h\b(?!\d)", re.I)
BO_MOC_DIEM_KHAC = False           # xem buoi_tour (thi nghiem 04/11/2026: khong cai thien -> tat)
BUOI = {"sáng": "sang", "trưa": "trua", "chiều": "chieu", "tối": "toi", "đêm": "toi"}


def doc(t):
    # hanh trinh / luot ghe nam o du_lieu_train/toan_quoc, file khac o data_vn/toan_quoc
    return pd.read_csv(os.path.join(TQ_TRAIN if os.path.exists(os.path.join(TQ_TRAIN, t)) else TQ, t), encoding="utf-8-sig")


def nfc(s):
    return unicodedata.normalize("NFC", str(s)).lower()


# ---------------------------------------------------------------------------- 1, 3, 4: tu anh
def tu_anh(dd, ht, lg):
    x = lg.merge(ht[["trail_id", "nguon", "nguoi_dung", "vung"]], on="trail_id")
    x = x[x.nguon.isin(["yfcc", "commons"])].copy()
    x["t0"], x["t1"] = pd.to_datetime(x.t_dau, errors="coerce"), pd.to_datetime(x.t_cuoi, errors="coerce")
    x["phut"] = (x.t1 - x.t0).dt.total_seconds() / 60
    o = pd.DataFrame(index=dd.ma_dd)
    d = x[(x.so_anh >= 2) & (x.phut > 0) & (x.phut <= 300)].groupby("ma_dd").phut
    o["anh_so_luot_do_duoc"] = d.size()
    o["anh_phut_trung_vi"] = d.median().round(0)
    o["anh_phut_p75"] = d.quantile(0.75).round(0)
    o.loc[o.anh_so_luot_do_duoc.fillna(0) < 3, ["anh_phut_trung_vi", "anh_phut_p75"]] = np.nan
    h = x.t0.dt.hour
    x["khung"] = np.select([h.between(5, 10), h.between(11, 13), h.between(14, 17), h >= 18], ["sang", "trua", "chieu", "toi"], "dem")
    g = x.groupby("ma_dd")
    o["anh_so_luot"] = g.size()
    for k in ["sang", "trua", "chieu", "toi"]:
        o[f"anh_ty_le_{k}"] = (g.khung.apply(lambda s, k=k: (s == k).mean())).round(3)
    o.loc[o.anh_so_luot.fillna(0) < 5, [f"anh_ty_le_{k}" for k in ["sang", "trua", "chieu", "toi"]]] = np.nan
    # mua theo vung
    x["ngay"] = x.t0.dt.date
    nd = x.dropna(subset=["t0"]).drop_duplicates(["nguoi_dung", "ngay", "vung"])
    nd = nd.assign(thang=pd.to_datetime(nd.ngay).dt.month)
    m = nd.groupby(["vung", "thang"]).size().unstack(fill_value=0)
    m = m[m.sum(axis=1) >= 30]
    mua = (m.div(m.sum(axis=1), axis=0).round(3).stack().rename("ty_le").reset_index()
           .merge(m.sum(axis=1).rename("so_ngay_nguoi").reset_index(), on="vung"))
    return o.reset_index(), mua


# ---------------------------------------------------------------------------- 2: buoi theo tour
def buoi_tour(dd):
    D = os.path.join(HERE, "du_lieu_train", TOUR)
    N = pd.read_csv(os.path.join(D, f"{TOUR}-ngay.csv"), encoding="utf-8-sig")
    L = pd.read_csv(os.path.join(D, f"{TOUR}-luot-ghe.csv"), encoding="utf-8-sig")
    T = pd.read_csv(os.path.join(D, f"{TOUR}-dia-diem.csv"), encoding="utf-8-sig").set_index("clus")
    ma = {int(c): m for m, cs in zip(dd.ma_dd, dd.tour_clus.fillna("").astype(str)) for c in cs.split(";") if c}
    tour = {}
    for f in glob.glob(os.path.join(HERE, "data_tour", "*", "*.json")):
        t = json.load(open(f, encoding="utf-8"))
        tour[t["url"]] = t
    poi = L.groupby("trail_id").clus.apply(list)
    dem, gio_luot = {}, []
    for r in N.itertuples():
        t = tour.get(r.url)
        if t is None or r.trail_id not in poi.index:
            continue
        nd = [x for x in t["ngay"] if x["ngay"] == r.ngay]
        if not nd:
            continue
        txt = nfc(nd[0].get("tieu_de", "") + ". " + nd[0].get("mo_ta", ""))
        moc = [(m.start(), BUOI[m.group(1).lower()]) for m in MOC_BUOI.finditer(txt)]
        gio = [(m.start(), int(m.group(1) or m.group(3)) + int(m.group(2) or 0) / 60) for m in MOC_GIO.finditer(txt)]
        if not moc and not gio:
            continue
        vi_tri = {c: txt.find(nfc(T.at[c, "ten"])) for c in dict.fromkeys(poi[r.trail_id])}
        for c in dict.fromkeys(poi[r.trail_id]):
            if c not in ma:
                continue
            p = vi_tri[c]
            if p < 0:
                continue
            truoc = [b for q, b in moc if q <= p]
            if truoc:
                dem.setdefault(ma[c], []).append(truoc[-1])
            g = [(q, h) for q, h in gio if q <= p and p - q <= 250 and 5 <= h <= 23]
            # (04/11/2026) tuy chon: moc gio thuoc DIEM KHAC neu giua moc gio va ten diem co ten mot diem khac cua ngay
            # do (vd "11h15 an trua ... Cho noi Cai Rang") -> bo. TAT mac dinh: bo 20 % nhan gio, NDCG@10 tren B khong
            # tang (0,6339 so voi 0,6376 - train/huong1_hanh_vi/thu_gio_tour.py, results/gio_tour_sua.md)
            if BO_MOC_DIEM_KHAC and g and any(g[-1][0] < q2 < p for c2, q2 in vi_tri.items() if c2 != c):
                g = []
            if g:                                       # moc gio ghi ro gan nhat dung truoc ten diem
                gio_luot.append(dict(trail_goc=int(r.trail_id), ma_dd=ma[c], gio_lich_trinh=round(g[-1][1], 2)))
    rows = []
    for m, ds in dem.items():
        s = pd.Series(ds)
        r = dict(ma_dd=m, tour_so_lan_biet_buoi=len(ds))
        for k in ["sang", "trua", "chieu", "toi"]:
            r[f"tour_ty_le_{k}"] = round(float((s == k).mean()), 3) if len(ds) >= 3 else np.nan
        rows.append(r)
    b = pd.DataFrame(rows)
    gl = pd.DataFrame(gio_luot, columns=["trail_goc", "ma_dd", "gio_lich_trinh"])
    gg = gl.groupby("ma_dd").gio_lich_trinh
    st = pd.DataFrame({"tour_so_lan_biet_gio": gg.size(), "tour_gio_trung_vi": gg.median().round(2),
                       "tour_gio_p25": gg.quantile(0.25).round(2), "tour_gio_p75": gg.quantile(0.75).round(2)})
    st.loc[st.tour_so_lan_biet_gio < 3, ["tour_gio_trung_vi", "tour_gio_p25", "tour_gio_p75"]] = np.nan
    b = b.merge(st.reset_index(), on="ma_dd", how="outer") if len(b) else st.reset_index()
    return b, gl


# ---------------------------------------------------------------------------- 5: tinh
def tinh(dd):
    w = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig").dropna(subset=["tinh"])
    w = w.drop_duplicates("wikidata")
    out = []
    for la, lo in zip(dd.latitude, dd.longitude):
        k = km(la, lo, w.latitude.to_numpy(), w.longitude.to_numpy())
        j = int(k.argmin())
        out.append(w.tinh.iat[j] if k[j] <= 15 else "")
    return out


# ---------------------------------------------------------------------------- 6: the (hoc may)
def van_ban(dd):
    q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    q = q[q.tap == "train"].groupby("ma_dd").cau_goc.apply(lambda s: " ".join(list(s)[:15]))
    w = pd.read_json(os.path.join(TQ, "wikipedia_dia_diem.jsonl"), lines=True) if os.path.exists(
        os.path.join(TQ, "wikipedia_dia_diem.jsonl")) else pd.DataFrame(columns=["ten", "vung", "noi_dung"])
    wk = {(bo_dau(t), v): n[:1500] for t, v, n in zip(w.ten, w.vung, w.noi_dung)}
    return [" ".join([str(r.ten), str(r.ten).replace(" ", "_"), str(r.ten_khac or ""), q.get(r.ma_dd, ""),
                      wk.get((bo_dau(r.ten), r.vung), "")]) for r in dd.itertuples()]


def nhan_cau_truc(dd):
    o = pd.read_csv(os.path.join(TQ, "dia_diem_osm.csv"), encoding="utf-8-sig", dtype=str).fillna("")
    v = pd.read_csv(os.path.join(TQ, "dia_diem_overture.csv"), encoding="utf-8-sig", dtype=str).fillna("")
    lo = {(bo_dau(t), vv): x for t, vv, x in zip(o.ten, o.vung, o.loai_osm) if x}
    lv = {(bo_dau(t), vv): x for t, vv, x in zip(v.ten, v.vung, v.ov_loai) if x}
    Y = np.zeros((len(dd), len(THE)), int)
    for i, r in enumerate(dd.itertuples()):
        k = (bo_dau(r.ten), r.vung)
        for j, (mau, _) in enumerate(THE.values()):
            if (k in lo and re.search(mau, lo[k])) or (k in lv and re.search(mau, lv[k])):
                Y[i, j] = 1
    return Y


def hoc_the(dd):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import f1_score
    from sklearn.model_selection import StratifiedKFold
    from scipy.sparse import hstack
    X_txt = [bo_dau(t) for t in van_ban(dd)]
    Y = nhan_cau_truc(dd)
    co = Y.sum(1) > 0
    vt = TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=40000)
    vc = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=3, sublinear_tf=True, max_features=40000)
    from scipy.sparse import csr_matrix
    nh = pd.get_dummies(dd.nhom.fillna("")).to_numpy(float) * 3.0    # 8 nhom tho la dac trung (mo hinh hoc ket hop)
    X = hstack([vt.fit_transform(X_txt), vc.fit_transform(X_txt), csr_matrix(nh)]).tocsr()
    ten_the = list(THE)
    Xl, Yl = X[co], Y[co]
    # nhan chinh de phan tang = the dau tien
    strat = Yl.argmax(1)
    strat = np.where(np.bincount(strat)[strat] >= 5, strat, -1)
    P = np.zeros(Yl.shape)
    skf = StratifiedKFold(5, shuffle=True, random_state=42)
    for tr, te in skf.split(Xl, strat):
        for j in range(len(ten_the)):
            if Yl[tr, j].sum() < 3:
                continue
            m = LogisticRegression(C=4.0, max_iter=2000, class_weight="balanced").fit(Xl[tr], Yl[tr, j])
            P[te, j] = m.predict_proba(Xl[te])[:, 1]
    nguong, bang = {}, []
    luat = np.zeros(Yl.shape, int)
    nhom_l = dd.nhom[co].to_numpy()
    for i, n in enumerate(nhom_l):
        if n in LUAT_NHOM:
            luat[i, ten_the.index(LUAT_NHOM[n])] = 1
    for j, t in enumerate(ten_the):
        if Yl[:, j].sum() < 3:
            continue
        ths = np.arange(0.1, 0.91, 0.05)
        f = [f1_score(Yl[:, j], P[:, j] >= h, zero_division=0) for h in ths]
        nguong[t] = float(ths[int(np.argmax(f))])
        bang.append(dict(the=THE[t][1], so_diem_co_nhan=int(Yl[:, j].sum()), f1_mo_hinh=round(max(f), 3),
                         f1_luat_8_nhom=round(f1_score(Yl[:, j], luat[:, j], zero_division=0), 3), nguong=nguong[t]))
    b = pd.DataFrame(bang)
    pred_cv = np.column_stack([P[:, j] >= nguong.get(t, 1.1) for j, t in enumerate(ten_the)])
    tong = dict(macro_f1_mo_hinh=round(f1_score(Yl, pred_cv, average="macro", zero_division=0), 3),
                macro_f1_luat=round(f1_score(Yl, luat, average="macro", zero_division=0), 3),
                micro_f1_mo_hinh=round(f1_score(Yl, pred_cv, average="micro", zero_division=0), 3),
                micro_f1_luat=round(f1_score(Yl, luat, average="micro", zero_division=0), 3), so_diem_co_nhan=int(co.sum()))
    # mo hinh cuoi tren moi diem co nhan -> du doan cho TAT CA
    Pall = np.zeros((len(dd), len(ten_the)))
    for j, t in enumerate(ten_the):
        if t in nguong:
            m = LogisticRegression(C=4.0, max_iter=2000, class_weight="balanced").fit(Xl, Yl[:, j])
            Pall[:, j] = m.predict_proba(X)[:, 1]
    out = pd.DataFrame(Pall.round(3), columns=[f"the_p_{t}" for t in ten_the])
    out.insert(0, "ma_dd", dd.ma_dd.to_numpy())
    # THE CUOI = du doan mo hinh + the tu TIEN TO TEN ro nghia (do chinh xac cao). KHONG dung thang nhan Overture / OSM
    # (nhieu: Overture gan 'historic_site' cho ca Vinh Ha Long; ghep nham Thac Datanla voi muc bao tang).
    the, nguon_the = [], []
    for i, r in enumerate(dd.itertuples()):
        tt = [t for t, mau in TIEN_TO.items() if re.match(mau, bo_dau(r.ten))]
        ds = [t for j, t in enumerate(ten_the) if t in nguong and Pall[i, j] >= nguong[t]]
        tat_ca = list(dict.fromkeys(tt + ds))
        if not tat_ca:                                   # khong the nao qua nguong -> the xac suat cao nhat
            tat_ca = [ten_the[int(Pall[i].argmax())]]
        the.append("; ".join(THE[t][1] for t in tat_ca))
        nguon_the.append("ten+mo_hinh" if tt else "mo_hinh")
    out["the"] = the
    out["the_nguon"] = nguon_the
    return out, b, tong


def main():
    dd = doc("dia_diem.csv").fillna({"ten_khac": "", "tour_clus": ""})
    ht, lg = doc("hanh_trinh.csv"), doc("luot_ghe.csv")
    a, mua = tu_anh(dd, ht, lg)
    b, gl = buoi_tour(dd)
    # gio lich trinh theo TUNG LUOT GHE tour (thay gio gia lap khi tour co ghi gio ro)
    tm = ht[ht.nguon == "tour"][["trail_id", "trail_goc"]].dropna().astype(int)      # noi theo MA ngay tour goc
    gl = gl.merge(tm, on="trail_goc").drop_duplicates(["trail_id", "ma_dd"])
    gl[["trail_id", "ma_dd", "gio_lich_trinh"]].to_csv(os.path.join(TQ_TRAIN, "luot_ghe_gio_tour.csv"), index=False, encoding="utf-8-sig")
    the, bang, tong = hoc_the(dd)
    out = dd[["ma_dd", "ten", "vung"]].copy()
    out["tinh"] = tinh(dd)
    out = out.merge(a, on="ma_dd", how="left").merge(b, on="ma_dd", how="left").merge(the, on="ma_dd", how="left")
    out.to_csv(os.path.join(TQ, "dia_diem_lam_giau.csv"), index=False, encoding="utf-8-sig")
    mua.to_csv(os.path.join(TQ, "vung_thang_anh.csv"), index=False, encoding="utf-8-sig")
    md = ["# Gán thẻ chi tiết cho địa điểm bằng học máy (bộ toàn quốc)", "",
          "Nhãn huấn luyện lấy từ loại hình **có cấu trúc** của OSM và Overture, độc lập với văn bản.",
          "Đặc trưng là văn bản: tên, câu mô tả tour (tập train), phần mở đầu Wikipedia; biểu diễn bằng TF-IDF.",
          "Mô hình: Logistic Regression một-chống-phần-còn-lại. Đánh giá: kiểm định chéo 5 phần (phân tầng) trên các điểm có nhãn.",
          "Mốc so sánh: luật ánh xạ từ 8 nhóm thô sang thẻ.", "",
          f"- Số điểm có nhãn cấu trúc: {tong['so_diem_co_nhan']}",
          f"- **Macro-F1: mô hình {tong['macro_f1_mo_hinh']} – luật 8 nhóm {tong['macro_f1_luat']}**",
          f"- Micro-F1: mô hình {tong['micro_f1_mo_hinh']} – luật 8 nhóm {tong['micro_f1_luat']}", "",
          bang.to_string(index=False), ""]
    open(os.path.join(HERE, "results", "the_dia_diem_danh_gia.md"), "w", encoding="utf-8").write("\n".join(md))
    n = len(out)
    pct = lambda c: f"{int(out[c].notna().sum())} ({out[c].notna().mean():.0%})"
    print(f"XONG {n} dia diem | thoi gian that tu anh: {pct('anh_phut_trung_vi')} | buoi theo tour: "
          f"{pct('tour_ty_le_sang')} | gio chup anh: {pct('anh_ty_le_sang')} | tinh: {int((out.tinh != '').sum())} | "
          f"mua: {mua.vung.nunique()} vung")
    print("the:", tong)
    print(bang.to_string(index=False))


if __name__ == "__main__":
    main()

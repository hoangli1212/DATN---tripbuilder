# -*- coding: utf-8 -*-
"""
TIEN XU LY DU LIEU NGOAI (D:\\DoAnTotNghiep\\du_lieu_ngoai, tai ve 17/10/2026) cho Da Nang - Hoi An - Hue.
Doc du lieu tho (chi doc, khong sua), ghi bang da lam sach vao data_vn/ngoai/:

  1. tripadvisor_khach_san.csv, tripadvisor_review.csv   <- Zenodo 7967494 (CC BY 4.0), loc theo TOA DO khach san
     tripadvisor_chuoi_nguoi_dung.csv                     <- nguoi dung co >= 2 khach san (ca Viet Nam), theo ngay o (H1)
  2. review_khia_canh_hienbm.csv                          <- hienbm/tripadvisor_vietnam: review nhac ten 3 noi, 6 khia canh
  3. vlsp2018_absa.csv                                     <- VLSP 2018 khach san + nha hang (giu nguyen chia train/dev/test)
  4. review_nha_hang.csv                                   <- pqthinh232 (32.713 review nha hang, nhan goc 0/1/2)
  5. khach_san_da_nang_gia.csv                             <- trungtrandinh/hotel_danang_vietnam: tach truong tu van ban
  6. bai_bao_du_lich.csv                                   <- jasong03/nhandan_dulich: bai nhac ten 3 noi
  7. tour_ivivu.csv                                        <- MartinDang/travel-dataset-chatbot: CHI giu trang tour goc
                                                              (cot instructions, bo trung), BO cau hoi - dap sinh tu dong
  8. geonames_dia_danh.csv                                 <- GeoNames VN (CC BY 4.0) trong 2 khung
     ten_khac_dia_diem.csv                                 <- ten goi khac cho dia diem tour (clus) tu Wikidata + GeoNames
  BAO_CAO.md                                               <- so dong truoc / sau tung buoc, nguon, giay phep

Lam sach van ban chung: chuan Unicode NFC, bo the HTML, gop khoang trang, bo dong qua ngan, bo trung (khoa = 200 ky tu
dau da bo dau cau, chu thuong). Gan vung: theo toa do neu co; neu khong thi theo ten (Da Nang / Hoi An / Hue, co hoac
khong dau). Ma vung giong ung dung: da_nang_hoi_an, hue.

Loai bo co chu y (ghi trong BAO_CAO.md): hienbm/tripadvisor_hotel_review_correction (review viet lai tu dong),
P829692/vietnamese_restaurant (nhan theo tung tu, khong ro dinh dang), cau hoi - dap cua MartinDang (sinh tu dong).

CHAY (tu thu muc tripbuilder):  python xu_ly/tien_xu_ly_ngoai.py
"""

import glob
import html
import json
import os
import re
import unicodedata

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
THO = os.path.join(HERE, "..", "du_lieu_ngoai")
RA = os.path.join(HERE, "data_vn", "ngoai")
KHUNG = {"da_nang_hoi_an": (15.75, 16.25, 107.80, 108.60), "hue": (16.10, 16.80, 107.20, 108.00)}
TEN = {"Đà Nẵng": r"đà nẵng|da nang|danang", "Hội An": r"hội an|hoi an|hoian|cù lao chàm|cu lao cham",
       "Huế": r"(?<![a-zà-ỹ])(huế|hue)(?![a-zà-ỹ])"}
VUNG_CUA = {"Đà Nẵng": "da_nang_hoi_an", "Hội An": "da_nang_hoi_an", "Huế": "hue"}
BAO = []


def ghi_bao(buoc, nguon, truoc, sau, ghi_chu=""):
    BAO.append(dict(buoc=buoc, nguon=nguon, dong_tho=truoc, dong_sau=sau, ghi_chu=ghi_chu))
    print(f"  {buoc:<34} {truoc:>9,} -> {sau:>8,}  {ghi_chu}", flush=True)


def sach(s):
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFC", html.unescape(s))
    s = re.sub(r"<[^>]+>", " ", s).replace("\\n", " ").replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def khoa(s):
    return re.sub(r"[\W_]+", "", s.lower())[:200]


def bo_trung(df, cot):
    k = df[cot].map(khoa)
    return df[~k.duplicated() & (k.str.len() > 0)]


def trong_khung(la, lo):
    for v, (a, b, c, d) in KHUNG.items():
        if a <= la <= b and c <= lo <= d:
            return v
    return None


def khu_nhac(s):
    s = s.lower()
    return ";".join(k for k, p in TEN.items() if re.search(p, s))


def vung_tu_khu(khu):
    return ";".join(sorted({VUNG_CUA[k] for k in khu.split(";") if k}))


def doc_hf(ten):
    d = os.path.join(THO, "hf", ten)
    ds = []
    url = json.load(open(os.path.join(d, "_urls.json"), encoding="utf-8"))
    for _, tach in url.items():
        for split, us in tach.items():
            for u in us:
                import hashlib
                f = os.path.join(d, hashlib.md5((u + "\n").encode()).hexdigest()[:8] + ".parquet")
                if os.path.exists(f):
                    x = pd.read_parquet(f)
                    x["split_goc"] = split
                    ds.append(x)
    if not ds:                                                    # du phong: doc moi parquet, khong biet split
        ds = [pd.read_parquet(f) for f in glob.glob(os.path.join(d, "*.parquet"))]
    return pd.concat(ds, ignore_index=True)


# ============================================================================ 1. TripAdvisor (Zenodo)
def tripadvisor():
    h = pd.read_csv(os.path.join(THO, "zenodo_7967494", "hotel_coordinate.csv"))
    r = pd.read_csv(os.path.join(THO, "zenodo_7967494", "Reviews.csv"))
    h["vung"] = [trong_khung(a, b) for a, b in zip(h.latitude, h.longitude)]
    h["ten"] = h["name"].map(sach)
    r["noi_dung"] = r["text"].map(sach)
    r["tieu_de"] = r["title"].map(sach)
    # ---- chuoi nguoi dung (H1): ca Viet Nam, nguoi co >= 2 khach san khac nhau, sap theo ngay o / ngay viet
    hv = r.merge(h[["locationId", "ten", "latitude", "longitude", "vung", "parentGeo"]], on="locationId", how="inner")
    hv["ngay"] = pd.to_datetime(hv["stayDate"].fillna(hv["createdDate"]), errors="coerce")
    so = hv.groupby("userId")["locationId"].nunique()
    ch = hv[hv.userId.isin(so[so >= 2].index)].sort_values(["userId", "ngay"])
    ch = ch[["userId", "ngay", "locationId", "ten", "latitude", "longitude", "parentGeo", "vung", "rating", "tripType"]]
    ch.rename(columns={"userId": "user_id", "locationId": "khach_san_id", "parentGeo": "khu_vuc_goc"}).to_csv(
        os.path.join(RA, "tripadvisor_chuoi_nguoi_dung.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("1c TripAdvisor chuoi nguoi dung", "zenodo 7967494", r.userId.nunique(), int((so >= 2).sum()),
            f"nguoi co >=2 khach san (ca VN); {len(ch):,} luot; trong 2 khung: "
            f"{ch[ch.vung.notna()].userId.nunique():,} nguoi")
    # ---- khach san + review trong 2 khung
    hk = h[h.vung.notna()].copy()
    rk = r[r.locationId.isin(hk.locationId)].copy()
    n0 = len(rk)
    rk = rk[rk.noi_dung.str.len() >= 30]
    rk = bo_trung(rk, "noi_dung")
    rk = rk.merge(hk[["locationId", "vung"]], on="locationId")
    rk = rk.rename(columns={"id": "review_id", "locationId": "khach_san_id", "userId": "user_id", "createdDate": "ngay_viet",
                            "stayDate": "ngay_o", "tripType": "kieu_chuyen", "language": "ngon_ngu", "rating": "diem"})
    rk[["review_id", "khach_san_id", "vung", "user_id", "diem", "ngay_viet", "ngay_o", "kieu_chuyen", "ngon_ngu",
        "tieu_de", "noi_dung"]].to_csv(os.path.join(RA, "tripadvisor_review.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("1b TripAdvisor review (2 khung)", "zenodo 7967494", n0, len(rk),
            f"bo <30 ky tu + trung; tieng Viet {int((rk.ngon_ngu == 'vi').sum()):,}")
    tk = rk.groupby("khach_san_id").agg(so_review=("review_id", "size"), diem_tb=("diem", "mean")).reset_index()
    hk = hk.merge(tk, left_on="locationId", right_on="khach_san_id", how="left").fillna({"so_review": 0})
    hk[["locationId", "ten", "latitude", "longitude", "vung", "parentGeo", "so_review", "diem_tb"]].rename(
        columns={"locationId": "khach_san_id", "parentGeo": "khu_vuc_goc", "latitude": "lat", "longitude": "lon"}).to_csv(
        os.path.join(RA, "tripadvisor_khach_san.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("1a TripAdvisor khach san (2 khung)", "zenodo 7967494", len(h), len(hk), "loc theo toa do")
    return set(rk.noi_dung.map(khoa))


# ============================================================================ 2. hienbm
def hienbm(da_co):
    x = doc_hf("hienbm_tripadvisor_vietnam")
    n0 = len(x)
    x["noi_dung"] = x["input"].map(sach)
    x["khu"] = x.noi_dung.map(khu_nhac)
    x = x[x.khu != ""]
    x = bo_trung(x, "noi_dung")
    trung_zenodo = x.noi_dung.map(khoa).isin(da_co)
    x = x[~trung_zenodo]
    kc = pd.json_normalize(x["output"].tolist()).set_index(x.index)
    x = pd.concat([x, kc], axis=1)
    x["vung"] = x.khu.map(vung_tu_khu)
    cot = ["vung", "khu", "language", "split_goc", "noi_dung"] + list(kc.columns)
    x[cot].rename(columns={"language": "ngon_ngu"}).to_csv(os.path.join(RA, "review_khia_canh_hienbm.csv"), index=False,
                                                            encoding="utf-8-sig")
    ghi_bao("2 hienbm review khia canh", "hienbm/tripadvisor_vietnam", n0, len(x),
            f"chi review nhac ten 3 noi; bo {int(trung_zenodo.sum())} review trung voi Zenodo")


# ============================================================================ 3. VLSP 2018
def vlsp():
    ds = []
    for ten, mien in [("visolex_VLSP2018-ABSA-Hotel", "khach_san"), ("visolex_VLSP2018-ABSA-Restaurant", "nha_hang")]:
        x = doc_hf(ten)
        n0 = len(x)
        x["noi_dung"] = x["Review"].map(sach)
        kc = [c for c in x.columns if "#" in c]
        ma = {1: "tich_cuc", 2: "tieu_cuc", 3: "trung_tinh"}
        x["khia_canh"] = x[kc].apply(lambda r: ";".join(f"{c}={ma[v]}" for c, v in r.items() if v in ma), axis=1)
        x["khu"] = x.noi_dung.map(khu_nhac)
        x["mien"] = mien
        x = x[x.noi_dung.str.len() > 0]
        ds.append(x[["mien", "type", "noi_dung", "khia_canh", "khu"]].rename(columns={"type": "tap"}))
        ghi_bao(f"3 VLSP 2018 {mien}", ten.replace("_", "/", 1), n0, len(x),
                "giu nguyen chia train/dev/test; nhan 1/2/3 -> tich_cuc/tieu_cuc/trung_tinh")
    pd.concat(ds).to_csv(os.path.join(RA, "vlsp2018_absa.csv"), index=False, encoding="utf-8-sig")


# ============================================================================ 4. review nha hang
def nha_hang():
    x = doc_hf("pqthinh232_vietnamese-restaurant-review-sentiment-dataset")
    n0 = len(x)
    x["noi_dung"] = x["review"].map(sach)
    x = x[x.noi_dung.str.len() >= 20]
    x = bo_trung(x, "noi_dung")
    x["khu"] = x.noi_dung.map(khu_nhac)
    x[["review_id", "split_goc", "label", "khu", "noi_dung"]].rename(columns={"label": "nhan_goc"}).to_csv(
        os.path.join(RA, "review_nha_hang.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("4 review nha hang", "pqthinh232/...", n0, len(x),
            "bo <20 ky tu + trung; nhan_goc 0/1/2 giu nguyen (the du lieu khong ghi y nghia)")


# ============================================================================ 5. khach san Da Nang co gia
MAU_KS = re.compile(r"^(?P<ten>.+?) là (?P<loai>khách sạn|.+?) (?P<sao>\d) sao tọa lạc tại (?P<dia>[^.]+)\.")


def so_tien(s):
    return int(re.sub(r"\D", "", s)) if s else np.nan


def ks_da_nang():
    x = doc_hf("trungtrandinh_hotel_danang_vietnam")
    n0 = len(x)
    rows = []
    for t in x["output"].map(sach):
        m = MAU_KS.search(t)
        g = re.search(r"Giá gốc là ([\d.]+) VND", t)
        k = re.search(r"giá khuyến mãi là ([\d.]+) VND", t)
        d = re.search(r"được đánh giá ([\d.]+) \(([\d.]+) đánh giá\)", t)
        tn = re.search(r"Tiện nghi nổi bật bao gồm: ([^.]+)\.", t)
        ud = re.search(r"Ưu đãi hiện tại: ([^.]+)\.", t)
        dia = m.group("dia") if m else ""
        rows.append(dict(ten=m.group("ten") if m else "", sao=int(m.group("sao")) if m else np.nan,
                         phuong=dia.split(",")[0].strip() if dia else "", quan=dia.split(",")[-1].strip() if dia else "",
                         diem=float(d.group(1)) if d else np.nan, so_danh_gia=so_tien(d.group(2)) if d else np.nan,
                         tien_nghi=tn.group(1).strip() if tn else "", gia_goc=so_tien(g.group(1)) if g else np.nan,
                         gia_khuyen_mai=so_tien(k.group(1)) if k else np.nan, uu_dai=ud.group(1).strip() if ud else "",
                         van_ban=t))
    y = pd.DataFrame(rows)
    tach_duoc = y.ten.str.len() > 0
    y = y[tach_duoc & y.gia_goc.notna()]
    y = y.drop_duplicates(["ten", "gia_goc", "gia_khuyen_mai"])
    y["vung"] = "da_nang_hoi_an"
    y.to_csv(os.path.join(RA, "khach_san_da_nang_gia.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("5 khach san Da Nang co gia", "trungtrandinh/hotel_danang_vietnam", n0, len(y),
            f"chi {int(tach_duoc.sum()):,} dong la ho so day du (phan con lai la bien the hoi-dap sinh tu dong); "
            f"{y.ten.nunique():,} khach san khac ten; "
            f"gia khuyen mai trung vi {y.gia_khuyen_mai.median():,.0f} VND")


# ============================================================================ 6. bai bao Nhan Dan
def bai_bao():
    x = doc_hf("jasong03_nhandan_dulich")
    n0 = len(x)
    for c in ["title", "summary", "content"]:
        x[c] = x[c].map(sach)
    x["khu"] = (x.title + " " + x.summary + " " + x.content).map(khu_nhac)
    x = x[(x.khu != "") & (x.content.str.len() >= 200)]
    x = bo_trung(x, "content")
    x["ngay"] = x["metadata"].map(lambda m: str(m.get("published_date", ""))[:10] if isinstance(m, dict) else "")
    x["the"] = x["metadata"].map(lambda m: ";".join(m.get("tags", [])) if isinstance(m, dict) else "")
    x["vung"] = x.khu.map(vung_tu_khu)
    x[["vung", "khu", "title", "summary", "content", "url", "ngay", "the"]].rename(
        columns={"title": "tieu_de", "summary": "tom_tat", "content": "noi_dung"}).to_csv(
        os.path.join(RA, "bai_bao_du_lich.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("6 bai bao du lich Nhan Dan", "jasong03/nhandan_dulich", n0, len(x), "bai nhac ten 3 noi, >=200 ky tu")


# ============================================================================ 7. trang tour iVIVU (MartinDang)
RAC = re.compile(r"Vé máy bay trải nghiệm.*?(?=— Thông tin sản phẩm —|Giới thiệu|$)|Tìm nhanh khách sạn.*?Đăng ký(?: bằng)?"
                 r"|Đăng nhập bằng:.*?Xác nhận|\(028\) ?\d{4} ?\d{4}|1900 ?18 ?70|Trang chủ", re.S)


def tour_ivivu():
    x = doc_hf("MartinDang_travel-dataset-chatbot")
    n0 = len(x)
    t = x["instructions"].drop_duplicates()
    y = pd.DataFrame({"noi_dung": t.map(sach)})
    y["noi_dung"] = y.noi_dung.map(lambda s: re.sub(r"\s+", " ", RAC.sub(" ", s)).strip())
    y["khu"] = y.noi_dung.map(khu_nhac)
    y = y[(y.khu != "") & (y.noi_dung.str.len() >= 300)]
    y = bo_trung(y, "noi_dung")
    dau = y.noi_dung.str[:300]
    y["loai_trang"] = np.where(y.noi_dung.str.contains(r"Ngày 1|Lịch trình|Thời lượng") | dau.str.contains("Tour"), "tour",
                               np.where(y.noi_dung.str.contains(r"Thông tin khu vực|nơi nghỉ|Nhận phòng"), "luu_tru", "khac"))
    y["ten_tour"] = y.noi_dung.str.extract(r"(Tour [^|Ð]{5,90}?)(?:\||Ðiểm| Điểm)")[0].fillna("").str.strip()
    y["gia_tu"] = y.noi_dung.str.extract(r"Giá chỉ từ ?([\d.]{5,})")[0].map(lambda s: so_tien(s) if isinstance(s, str) else np.nan)
    y["vung"] = y.khu.map(vung_tu_khu)
    y[["vung", "khu", "loai_trang", "ten_tour", "gia_tu", "noi_dung"]].to_csv(os.path.join(RA, "trang_ivivu.csv"),
                                                                              index=False, encoding="utf-8-sig")
    lt = y.loai_trang.value_counts().to_dict()
    ghi_bao("7 trang iVIVU (tour + luu tru)", "MartinDang/travel-dataset-chatbot", n0, len(y),
            f"{t.size:,} trang khac nhau; giu trang nhac ten 3 noi ({lt}); BO {n0:,} cau hoi-dap sinh tu dong")


# ============================================================================ 8. GeoNames + ten goi khac
def bo_dau(s):
    s = unicodedata.normalize("NFD", s.lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


CHUNG = set("hoi an da nang danang hue viet nam vietnam city thanh pho tp quang tinh thua thien old the of and".split())
LUU_TRU = re.compile(r"hotel|resort|khách sạn|villa|homestay|hostel|apartment|spa|novotel|boutique", re.I)


def tu(s):
    return set(re.findall(r"\w+", bo_dau(s))) - CHUNG


def km(la1, lo1, la2, lo2):
    p = np.pi / 180
    a = np.sin((la2 - la1) * p / 2) ** 2 + np.cos(la1 * p) * np.cos(la2 * p) * np.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def geonames_ten_khac():
    c = ["id", "ten", "ten_ascii", "ten_khac", "lat", "lon", "fclass", "fcode", "cc", "cc2", "a1", "a2", "a3", "a4", "dan_so",
         "cao", "dem", "tz", "ngay_sua"]
    g = pd.read_csv(os.path.join(THO, "geonames", "VN.txt"), sep="\t", header=None, names=c, low_memory=False,
                    keep_default_na=False)
    n0 = len(g)
    g["vung"] = [trong_khung(a, b) for a, b in zip(g.lat, g.lon)]
    g = g[g.vung.notna()]
    g[["id", "ten", "ten_ascii", "ten_khac", "fclass", "fcode", "lat", "lon", "vung"]].to_csv(
        os.path.join(RA, "geonames_dia_danh.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("8a GeoNames dia danh", "GeoNames VN.zip", n0, len(g), "trong 2 khung")
    # ---- ten goi khac cho dia diem tour: thuc the Wikidata / GeoNames cach <= 300 m va co ten giong (>= 1/2 so tu)
    dd = pd.read_csv(os.path.join(HERE, "du_lieu_train", "tour_vn", "tour_vn-dia-diem.csv"), encoding="utf-8-sig")
    dd["vung2"] = [trong_khung(a, b) for a, b in zip(dd.latitude, dd.longitude)]
    dd = dd[dd.vung2.notna()]
    wd = pd.read_csv(os.path.join(HERE, "data_tour", "tu_dien_vn.csv"), encoding="utf-8-sig")
    ung = [(r.latitude, r.longitude, [r.ten], "wikidata:" + r.wikidata) for r in wd.itertuples()]
    ung += [(r.lat, r.lon, [r.ten] + [x for x in r.ten_khac.split(",") if x], f"geonames:{r.id}") for r in g.itertuples()]
    la = np.array([u[0] for u in ung]); lo = np.array([u[1] for u in ung])
    rows = []
    for r in dd.itertuples():
        gan = np.where(km(r.latitude, r.longitude, la, lo) <= 0.3)[0]
        t0 = tu(r.ten)
        ten_k, nguon = set(), set()
        for j in gan:
            ds = [n for n in ung[j][2] if not LUU_TRU.search(n)]          # bo ten khach san / nha nghi gan do
            # giong ten: chung >= 1 tu dac trung (khong tinh ten dia danh) va >= 1/2 so tu dac trung cua ten goc
            if t0 and any(len(t0 & tu(n)) >= max(1, len(t0) / 2) for n in ds):
                for n in ds:
                    n = sach(n)
                    if n and bo_dau(n) != bo_dau(r.ten) and len(n) <= 80 and tu(n) & t0:
                        ten_k.add(n)
                nguon.add(ung[j][3])
        if ten_k:
            rows.append(dict(clus=r.clus, ten=r.ten, vung=r.vung2, ten_khac=" | ".join(sorted(ten_k)),
                             so_ten_khac=len(ten_k), nguon=";".join(sorted(nguon))))
    tk = pd.DataFrame(rows)
    tk.to_csv(os.path.join(RA, "ten_khac_dia_diem.csv"), index=False, encoding="utf-8-sig")
    ghi_bao("8b ten goi khac dia diem tour", "Wikidata + GeoNames", len(dd), len(tk),
            f"dia diem tour trong 2 khung co it nhat 1 ten khac; TB {tk.so_ten_khac.mean():.1f} ten/dia diem")


def main():
    os.makedirs(RA, exist_ok=True)
    print("Tien xu ly du lieu ngoai ->", os.path.normpath(RA))
    da_co = tripadvisor()
    hienbm(da_co)
    vlsp()
    nha_hang()
    ks_da_nang()
    bai_bao()
    tour_ivivu()
    geonames_ten_khac()
    b = pd.DataFrame(BAO)
    b.to_csv(os.path.join(RA, "bao_cao_tien_xu_ly.csv"), index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()

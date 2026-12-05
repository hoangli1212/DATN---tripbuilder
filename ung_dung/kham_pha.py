# -*- coding: utf-8 -*-
"""
KHAM PHA - GOI Y KIEU SAN THUONG MAI / VIDEO (Shopee, YouTube) CHO TRANG DAU CUA APP.

(1) TIM DIEM DEN THEO CAU ("toi muon di bien"): diem khop cau cua TUNG dia diem (huong 2: cosine e5 + TF-IDF,
    ham diem_cosine cua app) -> diem VUNG = trung binh 3 dia diem khop nhat trong vung -> xep vung + diem minh chung.
(2) "NGUOI DI DIEM NAY CUNG DI" (item-to-item collaborative filtering, Linden, Smith, York 2003 - Amazon):
    dem dong xuat hien trong CUNG MOT HANH TRINH (1 ngay tour / 1 ngay chup anh) tu hanh_trinh.csv toan quoc:
        s(i, j) = C_ij / (n_i ^ ALPHA * n_j ^ (1 - ALPHA)) * C_ij / (C_ij + LAM)  +  BETA * cos(e_i, e_j)
    cos tren vector mo ta dia diem (da tru trung binh vung, nhu HoSo) -> diem chua ai ghe cung van co lien quan.
    Them LightGBM LambdaMART tren dac trung cap (DAC_TRUNG_LQ) - app dung khi hon P(j|i) co y nghia tren C.
    ALPHA, LAM, BETA chon tren tap B (dong xuat hien tu A), bao cao 1 lan tren C (dong xuat hien tu A+B):
    train/huong1_hanh_vi/danh_gia_lien_quan.py -> results/lien_quan.md. App dung dong xuat hien tu ca A+B+C.
(3) "DANH CHO BAN": he so ho so ca nhan (HoSo, Rocchio + Beta) TRON do pho bien, LAMBDA chon tren B ban thuc
    (results/tron_pho_bien.md): ho so chi hon kem nhu diem pho bien ngang nhau - ca nhan hoa can du lieu that.
"""
import json
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TQ = os.path.join(os.path.dirname(HERE), "data_vn", "toan_quoc")
TQ_TRAIN = os.path.join(os.path.dirname(os.path.dirname(TQ)), "du_lieu_train", "toan_quoc")   # du lieu train (hanh trinh, cau mo ta, ...)
F_THAM_SO = os.path.join(os.path.dirname(HERE), "models", "lien_quan.json")
MAC_DINH = dict(alpha=0.5, lam=1.0, beta=0.1)        # ghi de bang models/lien_quan.json (chon tren B)
TRON_PHO_BIEN = 0.5                                   # (3): log he so + LAMBDA * z(log pho bien) trong vung; ghi de bang
F_TRON = os.path.join(os.path.dirname(HERE), "models", "tron_pho_bien.json")   # LAMBDA chon tren B ban thuc
if os.path.exists(F_TRON):                            # (train/huong1_hanh_vi/chon_tron_pho_bien.py, results/tron_pho_bien.md)
    TRON_PHO_BIEN = float(json.load(open(F_TRON, encoding="utf-8"))["LAMBDA"])


def dong_xuat_hien(bo, tap=("A", "B", "C")):
    """C (n x n, so hanh trinh co ca i va j), n_i (so hanh trinh co i) - chi so theo bo.dd."""
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig", usecols=["trail_id", "tap"])
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig", usecols=["trail_id", "ma_dd"])
    lg = lg[lg.trail_id.isin(ht[ht.tap.isin(list(tap))].trail_id)]
    chi_so = {}
    for k, d in enumerate(bo.dd):
        m = int(float(d["ma_dd"]))
        if m >= 0:
            chi_so.setdefault(m, []).append(k)
    n = len(bo.dd)
    C = np.zeros((n, n), np.float32)
    for _, g in lg.groupby("trail_id").ma_dd:
        ks = sorted({k for m in g for k in chi_so.get(int(m), [])})
        if ks:
            C[np.ix_(ks, ks)] += 1
    nn = np.diag(C).copy()
    np.fill_diagonal(C, 0)
    return C, nn


def nhung_vung(bo):
    """vector mo ta dia diem da tru trung binh vung, chuan hoa (giong HoSo) - cos = giong nhau VE LOAI trong vung."""
    from lap_lich_vn import vector_app              # F_VECTOR + diem quan tri them (khop chi so bo.dd)
    vec = vector_app(bo)["vec"].astype(float)
    vung = np.array([d["vung"] for d in bo.dd])
    E = vec.copy()
    for v in set(vung):
        E[vung == v] -= vec[vung == v].mean(0, keepdims=True)
    return E / np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)


DAC_TRUNG_LQ = ["p_j_i", "p_i_j", "log_c_ij", "cosine_cf", "cos_mo_ta", "log_n_j", "km", "cung_nhom", "gia_ve_j"]
F_LGB = os.path.join(os.path.dirname(HERE), "models", "lien_quan_lgb.txt")


def _km(bo, i, ung):
    la = np.radians([bo.dd[k]["lat"] for k in ung]).astype(float)
    lo = np.radians([bo.dd[k]["lon"] for k in ung]).astype(float)
    a, b = np.radians(float(bo.dd[i]["lat"])), np.radians(float(bo.dd[i]["lon"]))
    h = np.sin((la - a) / 2) ** 2 + np.cos(a) * np.cos(la) * np.sin((lo - b) / 2) ** 2
    return 2 * 6371 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def dac_trung_lien_quan(bo, C, nn, E, i, ung):
    """dac trung cap (i, j) cho LightGBM 'lien quan' - thu tu nhu DAC_TRUNG_LQ."""
    ung = np.asarray(ung)
    c = C[i, ung].astype(float)
    nj = np.maximum(nn[ung], 1).astype(float)
    ni = max(float(nn[i]), 1.0)
    nhom = np.array([bo.dd[k]["nhom"] == bo.dd[i]["nhom"] for k in ung], float)
    gia = np.array([float(bo.dd[k]["gia_ve"] or 0) for k in ung])
    return np.column_stack([c / ni, c / nj, np.log1p(c), c / np.sqrt(ni * nj), E[ung] @ E[i], np.log1p(nn[ung]),
                            _km(bo, i, ung), nhom, np.log1p(gia)])


def diem_lien_quan(C, nn, E, i, ung, alpha, lam, beta):
    c = C[i, ung]
    cf = np.where(c > 0, c / (max(nn[i], 1) ** alpha * np.maximum(nn[ung], 1) ** (1 - alpha)) * c / (c + lam), 0.0)
    return cf + beta * (E[ung] @ E[i])


def ma_vung_app():
    """ten vung toan quoc (vung.csv, hanh_trinh.csv) -> ma vung app (Da Nang, Hoi An -> da_nang_hoi_an)."""
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    return {t: (a if isinstance(a, str) and a else m) for t, a, m in zip(vg.ten_vung, vg.vung_app, vg.ma_vung)}


def pho_bien_vung(tap=("A",)):
    """{ma vung app: log(1 + so ngay tour)} dem tren hanh trinh tour cua tap cho phep (mac dinh A - khong ro ri khi
    danh gia tren cau mo ta tour tap val / test)."""
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig", usecols=["nguon", "vung", "tap"])
    ht = ht[(ht.nguon == "tour") & ht.tap.isin(list(tap))]
    ma = ma_vung_app()
    dem = ht.vung.map(ma).value_counts()
    return {v: float(np.log1p(n)) for v, n in dem.items()}


def xep_vung_cau(diem, uu_tien, k=3, lam=0.0, n=6):
    """diem {chi so: diem khop}, vung_cua {chi so: ma vung} qua tuple (diem, vung) -> [(vung, diem vung, [k diem minh
    chung])]: diem vung = trung binh k dia diem khop nhat + lam * z(log pho bien vung)."""
    theo = {}
    for idx, (s, v) in diem.items():
        theo.setdefault(v, []).append((s, idx))
    vs = [v for v, ds in theo.items() if len(ds) >= k]
    p = np.array([uu_tien.get(v, 0.0) for v in vs])
    z = (p - p.mean()) / (p.std() + 1e-9) if len(vs) > 1 else np.zeros(len(vs))
    ra = []
    for v, zz in zip(vs, z):
        ds = sorted(theo[v], reverse=True)
        ra.append((v, float(np.mean([s for s, _ in ds[:k]]) + lam * zz), [i for _, i in ds[:k]]))
    return sorted(ra, key=lambda x: -x[1])[:n]


# ====================================================================== SO THICH NGUOI DUNG CHON (nhan chu de that)
# 12 nhan chu de cua dia diem (data_vn/toan_quoc/dia_diem_day_du.csv, cot "the") -> bieu tuong hien thi
THE_CHU_DE = {"Biển, đảo": "🏖️", "Núi, đèo": "⛰️", "Thác, hang động": "💧", "Sông, hồ": "🛶", "Lịch sử, di tích": "🏯",
              "Bảo tàng, nghệ thuật": "🖼️", "Tâm linh": "⛩️", "Chợ, mua sắm": "🛍️", "Vui chơi": "🎡",
              "Công viên, sinh thái": "🌳", "Ngắm cảnh": "🌄", "Cầu, công trình": "🌉"}
# nhan chu de -> nhom dia diem va the (bien / nui) cua bo lap lich (YeuCauVN.so_thich, YeuCauVN.the)
THE_SANG_NHOM = {"Biển, đảo": ["Thiên nhiên"], "Núi, đèo": ["Thiên nhiên"], "Thác, hang động": ["Thiên nhiên"],
                 "Sông, hồ": ["Công viên, hồ & cảnh quan", "Thiên nhiên"], "Lịch sử, di tích": ["Di tích lịch sử"],
                 "Bảo tàng, nghệ thuật": ["Bảo tàng & nghệ thuật"], "Tâm linh": ["Đền, chùa & nhà thờ"],
                 "Chợ, mua sắm": ["Chợ & mua sắm"], "Vui chơi": ["Vui chơi giải trí"],
                 "Công viên, sinh thái": ["Công viên, hồ & cảnh quan"], "Ngắm cảnh": ["Thiên nhiên"],
                 "Cầu, công trình": ["Quảng trường, phố & công trình"]}
THE_SANG_BIEN_NUI = {"Biển, đảo": "bien", "Núi, đèo": "nui"}
# ---- CHI TIET DIA DIEM (21/11/2026): bo suu tap anh Commons + doan gioi thieu Wikipedia
SO_ANH = 8
# cap (ten diem, tieu de Wikipedia) da kiem tra la SAI (ma Wikidata cua diem tro nham thuc the gan do)
WIKI_SAI = {("Chùa Cầu (Cầu Nhật Bản)", "Bảo tàng Văn hóa Sa Huỳnh (Hội An)"),
            ("Chùa Cầu (Cầu Nhật Bản)", "Museum of Sa Huỳnh Culture"),
            ("Hồ Bán Nguyệt", "Khu đô thị Phú Mỹ Hưng")}        # 05/12/2026: bai ve ca khu do thi, khong phai ho
# tu chi LOAI dia diem / dia danh chung (khong tinh khi so ten diem voi tieu de bai Wikipedia khop theo ten)
TU_LOAI_DD = {"cho", "chua", "den", "cau", "bai", "bien", "ho", "nui", "pho", "cong", "vien", "bao", "tang", "nha", "tho",
              "khu", "du", "lich", "viet", "nam", "ha", "noi", "thanh", "song", "dao", "thac", "deo", "thap", "hang", "dong",
              "vinh", "cu", "lao", "con", "dam", "doi", "dinh", "lang", "van", "hoa", "di", "tich", "quoc", "gia", "ban",
              "tam", "co", "khe", "suoi", "the", "of", "and", "in", "temple", "pagoda", "museum", "beach", "mountain",
              "lake", "park", "national", "vietnam"}
NHOM_SANG_THE = {"Di tích lịch sử": "Lịch sử, di tích", "Bảo tàng & nghệ thuật": "Bảo tàng, nghệ thuật",
                 "Đền, chùa & nhà thờ": "Tâm linh", "Chợ & mua sắm": "Chợ, mua sắm", "Vui chơi giải trí": "Vui chơi"}
TY_LE_HOP = 0.2            # vung "co dieu ban thich": >= 5 diem mang nhan ban chon, HOAC >= 20 % dia diem (va >= 3 diem)
SO_DIEM_HOP = 5            # (chi ty le thi loai vung lon nhieu loai diem: Da Nang - Hoi An 9 diem bien / 86 = 10 %)


class KhamPha:
    def __init__(self, bo, tap=("A", "B", "C")):
        self.bo = bo
        self.C, self.nn = dong_xuat_hien(bo, tap)
        self.E = nhung_vung(bo)
        self.vung = np.array([d["vung"] for d in bo.dd])
        self.ts = dict(MAC_DINH)
        if os.path.exists(F_THAM_SO):
            self.ts.update(json.load(open(F_THAM_SO, encoding="utf-8")).get("tham_so", {}))
        self.pop = np.log1p(np.asarray(bo.so_tour) + np.asarray(bo.so_yfcc))
        self.anh_nhieu = {}                   # ma_dd -> [anh] (bo suu tap); _anh() dien
        self.anh = self._anh()
        self.wiki_ma, self.wiki_ten = self._gioi_thieu()
        self.the = self._the()
        self.lgb = None                       # LightGBM chi dung khi danh_gia_lien_quan.py ghi 'dung' = true
        try:
            j = json.load(open(F_THAM_SO, encoding="utf-8")).get("lgb", {})
            if j.get("dung") and j.get("dac_trung") == DAC_TRUNG_LQ and os.path.exists(F_LGB):
                import lightgbm as lgb
                self.lgb = lgb.Booster(model_file=F_LGB)
        except Exception:                     # noqa: BLE001 - thieu file -> dung cong thuc
            self.lgb = None

    def _anh(self):
        """ma_dd -> (ten tep Wikimedia Commons, tac gia, giay phep) - anh co giay phep mo, ghi nguon khi hien.
        Gan anh THEO TOA DO (anh gan nhat <= 100 m, 250 m voi cong vien / thien nhien - cung quy uoc
        tao_du_lieu_toan_quoc.anh_thanh_hanh_trinh): cot ma_dd cua commons_anh.csv la ma CU truoc khi danh so lai dia
        diem, gan theo ma lam anh lech dia diem (vd Cho noi Cai Rang mang anh Lang Bac)."""
        f = os.path.join(TQ, "commons_anh.csv")
        if not os.path.exists(f):
            return {}
        a = pd.read_csv(f, encoding="utf-8-sig").dropna(subset=["lat", "lon"]).drop_duplicates("pageid")
        d = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig",
                        usecols=["ma_dd", "ten", "nhom", "latitude", "longitude"]).dropna(subset=["latitude", "longitude"])
        la1, lo1 = np.radians(d.latitude.to_numpy())[:, None], np.radians(d.longitude.to_numpy())[:, None]
        la2, lo2 = np.radians(a.lat.to_numpy())[None, :], np.radians(a.lon.to_numpy())[None, :]
        kc = 2 * 6371 * np.arcsin(np.sqrt(np.sin((la2 - la1) / 2) ** 2
                                          + np.cos(la1) * np.cos(la2) * np.sin((lo2 - lo1) / 2) ** 2))
        ban_kinh = np.where(d.nhom.isin({"Công viên, hồ & cảnh quan", "Thiên nhiên"}), 2.0, 1.0)
        import re
        import unicodedata

        def tu(s):                                          # tap tu (bo dau, chu thuong, >= 2 ky tu)
            s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
            return {w for w in re.findall(r"[a-z]{2,}", "".join(c for c in s if unicodedata.category(c) != "Mn"))}
        chung = {"cho", "chua", "den", "cau", "bai", "bien", "ho", "nui", "pho", "cong", "vien", "bao", "tang", "nha",
                 "tho", "khu", "du", "lich", "viet", "nam", "ha", "noi", "thanh", "song", "dao", "the", "of", "and", "in",
                 "jpg", "jpeg", "png", "file", "img", "dsc"}
        tu_tep = [tu(t) - chung for t in a.tep]
        # 21/11/2026: phan trung phai co >= 1 tu RIENG CO NGHIA (>= 3 chu cai, khong phai ten vung cua chinh diem, khong
        # phai tu chi loai dia diem TU_LOAI_DD) - truoc: "Khong Gian Van Hoa Vong Luc Bo Hue" nhan 7 anh "Bun bo Hue - Cho
        # Dong Ba" (chi trung "bo" + "Hue"), "Cho Con" nhan "Nha tho Con Ga". Ten tep chua NGUYEN ten diem -> luon nhan.
        # ANH_LUAT_CU=1 -> quy tac cu (so sanh).
        luat_moi = os.environ.get("ANH_LUAT_CU") != "1"
        chuoi_tep = [" ".join(sorted(tu(t))) for t in a.tep]
        nguyen_tep = [" " + " ".join(re.findall(r"[a-z]{2,}", "".join(
            c for c in unicodedata.normalize("NFD", str(t).lower().replace("đ", "d")) if unicodedata.category(c) != "Mn")))
            + " " for t in a.tep]
        del chuoi_tep
        vung_cua = {}
        for x in self.bo.dd:
            try:
                vung_cua.setdefault(int(float(x["ma_dd"])), x["vung"])
            except (TypeError, ValueError, KeyError):
                pass
        ten_vung = getattr(self.bo, "cp", pd.DataFrame()).get("ten_vung", pd.Series(dtype=str)).to_dict()
        ra = {}
        for i, (m, ten) in enumerate(zip(d.ma_dd.astype(int), d.ten)):
            tt = tu(ten) - chung                            # bo tu chi loai dia diem / ten tinh, chi giu ten rieng
            if not tt:
                continue
            nghia = {w for w in tt if len(w) >= 3} - TU_LOAI_DD - tu(ten_vung.get(vung_cua.get(int(m)), ""))
            ten_nguyen = " " + " ".join(re.findall(r"[a-z]{2,}", "".join(
                c for c in unicodedata.normalize("NFD", str(ten).lower().replace("đ", "d"))
                if unicodedata.category(c) != "Mn"))) + " "
            can = min(2, len(tt))
            # CHI nhan anh co ten tep trung >= `can` tu rieng voi ten dia diem (anh gan nhat thuong la anh khong lien
            # quan: mon an, toa nha ben canh); nhieu tu trung truoc, roi gan nhat
            ung = [j for j in np.where(kc[i] <= ban_kinh[i])[0] if len(tt & tu_tep[j]) >= can and (
                not luat_moi or (nghia & tu_tep[j]) or (len(ten_nguyen) > 6 and ten_nguyen in nguyen_tep[j]))]
            if not ung:
                continue
            # 21/11/2026: giu TOI DA SO_ANH anh (bo suu tap o trang chi tiet), anh dau = anh dai dien nhu truoc
            ung.sort(key=lambda j: (-len(tt & tu_tep[j]), kc[i, j]))
            ra[int(m)] = [(a.iloc[j].tep, a.iloc[j].nguoi, a.iloc[j].giay_phep) for j in ung[:SO_ANH]]
        # UU TIEN anh Wikidata P18 (anh cong dong chon cho DUNG thuc the, thu_thap/anh_wikidata_p18.py) hon anh gan toa do
        f18 = os.path.join(TQ, "anh_p18.csv")
        if os.path.exists(f18):
            for r in pd.read_csv(f18, encoding="utf-8-sig").itertuples():
                cu = [x for x in ra.get(int(r.ma_dd), []) if x[0] != r.tep]
                ra[int(r.ma_dd)] = ([(r.tep, r.tac_gia, r.giay_phep)] + cu)[:SO_ANH]
        # 04/12/2026: anh BO SUNG cho diem con < 3 anh (thu_thap/bo_sung_anh_mo_ta.py: danh muc Commons cua thuc the
        # Wikidata, anh dau bai Wikipedia, Commons quanh toa do / theo ten - deu da kiem tra ten + khoang cach). Noi SAU
        # anh co san; diem ma_dd < 0 (diem them tinh) ghep theo (vung, ten) -> self.anh_ten.
        self.anh_ten = {}
        fbs = os.path.join(TQ, "anh_bo_sung.csv")
        if os.path.exists(fbs) and os.environ.get("KHAM_PHA_BO_SUNG") != "0":   # =0: bo thu thap tinh lai
            for r in pd.read_csv(fbs, encoding="utf-8-sig").itertuples():
                ds = ra.setdefault(int(r.ma_dd), []) if int(r.ma_dd) >= 0 else self.anh_ten.setdefault((r.vung, r.ten), [])
                if len(ds) < SO_ANH and r.tep not in {x[0] for x in ds}:
                    ds.append((r.tep, r.tac_gia, r.giay_phep))
        self.anh_nhieu = ra
        return {m: ds[0] for m, ds in ra.items() if ds}

    def _gioi_thieu(self):
        """ma_dd -> {vi / en: (tieu_de, url, noi_dung)} tu wikipedia_dia_diem.jsonl (thu_thap/wiki_toan_quoc.py).
        Khop qua Wikidata: nhan (tru cap da biet sai); khop THEO TEN: chi nhan khi tieu de trung ten hoac co chung tu
        rieng (khong tinh tu chi loai dia diem) - vd 'Thac Tien Sa' -> 'Thac Cat Cat' bi loai. Dong ma_dd = -1 (diem
        khong co trong dia_diem_day_du) khop theo dung ten."""
        f = os.path.join(TQ, "wikipedia_dia_diem.jsonl")
        if not os.path.exists(f):
            return {}, {}
        import re
        import unicodedata

        def tu(s):
            s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
            return set(re.findall(r"[a-z]{2,}", "".join(c for c in s if unicodedata.category(c) != "Mn")))
        theo_ma, theo_ten = {}, {}
        for dong in open(f, encoding="utf-8"):
            x = json.loads(dong)
            if (x["ten"], x["tieu_de"]) in WIKI_SAI or not str(x.get("noi_dung", "")).strip():
                continue
            if x.get("cach") != "wikidata" and tu(x["ten"]) != tu(x["tieu_de"]) and \
                    not (tu(x["ten"]) - TU_LOAI_DD) & (tu(x["tieu_de"]) - TU_LOAI_DD):
                continue
            gt = (x["tieu_de"], x["url"], x["noi_dung"])
            (theo_ma.setdefault(int(x["ma_dd"]), {}) if int(x["ma_dd"]) >= 0 else
             theo_ten.setdefault(x["ten"], {})).setdefault(x["trang"], gt)
        # 04/12/2026: mo ta BO SUNG (thu_thap/bo_sung_anh_mo_ta.py) cho diem chua co bai: Wikipedia tim quanh toa do /
        # theo ten (da kiem tra ten + khoang cach), roi muc liet ke Wikivoyage. Chi dung khi diem chua co gioi thieu.
        fbs = os.path.join(TQ, "mo_ta_bo_sung.jsonl")
        if os.path.exists(fbs) and os.environ.get("KHAM_PHA_BO_SUNG") != "0":
            for dong in open(fbs, encoding="utf-8"):
                x = json.loads(dong)
                dich = theo_ma.setdefault(int(x["ma_dd"]), {}) if int(x["ma_dd"]) >= 0 else theo_ten.setdefault(x["ten"], {})
                if not dich:
                    dich[x["trang"]] = (x["tieu_de"], x["url"], x["noi_dung"], x.get("nguon") or "Wikipedia")
        # 05/12/2026: mo ta TONG HOP tu trang web (thu_thap/tra_mo_ta_web.py tra Tavily, doan van viet lai tu trich doan,
        # ghi ro cac nguon) - chi cho diem van chua co bai Wikipedia / Wikivoyage nao.
        fth = os.path.join(TQ, "mo_ta_tong_hop_web.jsonl")
        if os.path.exists(fth) and os.environ.get("KHAM_PHA_BO_SUNG") != "0":
            for dong in open(fth, encoding="utf-8"):
                if not dong.strip():
                    continue
                x = json.loads(dong)
                dich = theo_ma.setdefault(int(x["ma_dd"]), {}) if int(x["ma_dd"]) >= 0 else theo_ten.setdefault(x["ten"], {})
                if not dich and x.get("nguon"):
                    dich["vi"] = (x["ten"], x["nguon"][0]["url"], x["noi_dung"], "Tổng hợp", (x["nguon"], x.get("ngay_tra", "")))
        return theo_ma, theo_ten

    def ds_anh_tho(self, k):
        """[(tep, tac_gia, giay_phep)] cua diem k: theo ma_dd, diem ma_dd < 0 theo (vung, ten)."""
        d = self.bo.dd[k]
        m = int(float(d["ma_dd"]))
        return self.anh_nhieu.get(m, []) if m >= 0 else getattr(self, "anh_ten", {}).get((d["vung"], d["ten"]), [])

    def anh_ds(self, k, n=SO_ANH):
        """bo suu tap anh (Wikimedia Commons, giay phep mo) cua diem k: [{url, nho, trang, tac_gia, giay_phep}]."""
        from urllib.parse import quote
        ra = []
        for tep, tac_gia, gp in self.ds_anh_tho(k)[:n]:
            tep = tep[5:] if str(tep).startswith("File:") else str(tep)
            q = quote(tep)
            ra.append(dict(url=f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=1024",
                           nho=f"https://commons.wikimedia.org/wiki/Special:FilePath/{q}?width=240",
                           trang=f"https://commons.wikimedia.org/wiki/File:{q}", tac_gia=str(tac_gia), giay_phep=str(gp)))
        return ra

    def gioi_thieu_cua(self, k, toi_da=900):
        """doan gioi thieu Wikipedia (uu tien tieng Viet) cua diem k, cat o het cau <= toi_da ky tu; None neu khong co."""
        d = self.bo.dd[k]
        x = self.wiki_ma.get(int(float(d["ma_dd"]))) or self.wiki_ten.get(d["ten"])
        if not x:
            return None
        ngon_ngu = "vi" if "vi" in x else "en"
        tieu_de, url, nd, nguon, nguon_ds = (tuple(x[ngon_ngu]) + ("Wikipedia", None))[:5]
        nd = " ".join(str(nd).split())
        if len(nd) > toi_da:
            cat = nd[:toi_da]
            j = max(cat.rfind(". "), cat.rfind("; "))
            nd = (cat[:j + 1] if j > toi_da * 0.4 else cat.rsplit(" ", 1)[0] + " …")
        cau_dau = nd.split(". ")[0].rstrip(".") + "."
        return dict(noi_dung=nd, tom_tat=cau_dau if len(cau_dau) <= 220 else cau_dau[:217].rsplit(" ", 1)[0] + " …",
                    tieu_de=tieu_de, url=url, ngon_ngu=ngon_ngu, nguon=nguon,
                    **(dict(giay_phep="", nguon_ds=nguon_ds[0], ngay_tra=nguon_ds[1]) if nguon_ds else
                       dict(giay_phep="CC BY-SA 4.0")))

    def _the(self):
        """chi so dia diem -> tap nhan chu de (rong neu chua co nhan)."""
        f = os.path.join(TQ, "dia_diem_day_du.csv")
        d = pd.read_csv(f, encoding="utf-8-sig", usecols=["ma_dd", "the"]).dropna()
        m = {int(a): {t.strip() for t in str(b).split(";") if t.strip()} for a, b in zip(d.ma_dd, d.the)}
        # + nhan suy tu NHOM cua app khi nhom ro nghia (13 diem nhom "Di tich lich su" thieu nhan "Lich su, di tich")
        return [m.get(int(float(x["ma_dd"])), set()) | ({NHOM_SANG_THE[x["nhom"]]} if x["nhom"] in NHOM_SANG_THE else set())
                for x in self.bo.dd]

    def khop(self, k, thich):
        """nhan chu de cua diem k trung voi so thich (giu thu tu so thich)."""
        return [t for t in thich if t in self.the[k]]

    def khop_vung(self, v, thich):
        """-> (ty le diem trong vung mang nhan ban chon, {nhan: so diem})."""
        ds = self.ung_vien(v)
        dem = {t: sum(1 for k in ds if t in self.the[k]) for t in thich}
        co = sum(1 for k in ds if self.the[k] & set(thich))
        return (co / len(ds) if ds else 0.0), {t: n for t, n in dem.items() if n}

    def hop_vung(self, v, thich):
        """vung co du dieu ban thich: >= SO_DIEM_HOP diem mang nhan da chon, hoac >= TY_LE_HOP so diem (toi thieu 3)."""
        tl, dem = self.khop_vung(v, thich)
        so = sum(1 for k in self.ung_vien(v) if self.the[k] & set(thich))
        return so >= SO_DIEM_HOP or (tl >= TY_LE_HOP and so >= 3)

    def theo_so_thich(self, v, thich, n=8, bo_qua=()):
        """diem trong vung mang nhan ban chon: nhieu nhan trung truoc, roi pho bien."""
        ung = [k for k in self.ung_vien(v) if k not in bo_qua and self.the[k] & set(thich)]
        return sorted(ung, key=lambda k: (-len(self.the[k] & set(thich)), -self.pop[k]))[:n]

    def anh_cua(self, k):
        m = int(float(self.bo.dd[k]["ma_dd"]))
        x = self.anh.get(m) if m >= 0 else (self.ds_anh_tho(k) or [None])[0]
        if not x:
            return None
        from urllib.parse import quote
        tep = x[0][5:] if x[0].startswith("File:") else x[0]
        return dict(url=f"https://commons.wikimedia.org/wiki/Special:FilePath/{quote(tep)}?width=480",
                    trang=f"https://commons.wikimedia.org/wiki/File:{quote(tep)}", tac_gia=x[1], giay_phep=x[2])

    def ung_vien(self, vung):
        return [k for k in self.bo.dia_diem_vung(vung) if not self.bo.dd[k].get("chi_di_qua_app")]

    # ------------------------------------------------------------------ (1) tim theo cau
    def xep_vung(self, diem, n=6, top=3):
        """diem = {chi so: diem khop 0-1} tren moi vung -> [(vung, diem vung, [3 diem minh chung])]."""
        theo = {}
        for k, s in diem.items():
            theo.setdefault(self.vung[k], []).append((s, k))
        ra = []
        for v, ds in theo.items():
            if len(ds) < top:
                continue
            ds.sort(reverse=True)
            ra.append((v, float(np.mean([s for s, _ in ds[:top]])), [k for _, k in ds[:top]]))
        return sorted(ra, key=lambda x: -x[1])[:n]

    # ------------------------------------------------------------------ (2) lien quan
    def lien_quan(self, i, n=6, bo_qua=()):
        ung = [k for k in self.ung_vien(self.vung[i]) if k != i and k not in bo_qua]
        if not ung:
            return []
        if self.lgb is not None:
            s = self.lgb.predict(dac_trung_lien_quan(self.bo, self.C, self.nn, self.E, i, np.array(ung)))
        else:
            s = diem_lien_quan(self.C, self.nn, self.E, i, np.array(ung), **self.ts)
        thu_tu = np.argsort(-s)[:n]
        return [(ung[j], float(s[j]), int(self.C[i, ung[j]])) for j in thu_tu]

    # ------------------------------------------------------------------ (3) pho bien / danh cho ban
    def pho_bien(self, vung, n=8, bo_qua=()):
        ung = [k for k in self.ung_vien(vung) if k not in bo_qua]
        return sorted(ung, key=lambda k: -self.pop[k])[:n]

    def danh_cho_ban(self, hs, vung, n=8, bo_qua=()):
        he = hs.he_so()
        if not he:
            return []
        ung = [k for k in self.ung_vien(vung) if k not in bo_qua and hs.w.get(k, 0) == 0]
        if not ung:
            return []
        p = self.pop[ung]
        z = (p - p.mean()) / (p.std() + 1e-9)
        s = np.log([he.get(k, 1.0) for k in ung]) + TRON_PHO_BIEN * z
        return [ung[j] for j in np.argsort(-s)[:n]]


# ====================================================================== (4) GOI Y VUNG THEO THANG / KIEU CHUYEN DI
KIEU_VN = {"Cặp đôi": "COUPLES", "Gia đình": "FAMILY", "Bạn bè": "FRIENDS", "Một mình": "SOLO", "Công tác": "BUSINESS"}


class GoiYVung:
    """Mo hinh LightGBM goi y vung den (train/huong1_hanh_vi/train_goi_y_vung.py, hoc tu 7.256 lan o khach san TripAdvisor +
    anh YFCC / Commons cua nguoi that): xep 33 vung theo THANG di, KIEU chuyen di, vung da den. Thong ke tinh tu tap A
    - dung nhu luc danh gia tren C (results/goi_y_vung.md) -> so lieu bao cao ap dung dung cho app.
    Ly do hien cho nguoi dung lay tu chinh dac trung (mua thang do / trung binh nam, nhiet do, ty le kieu chuyen di)."""

    def __init__(self):
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "train/huong1_hanh_vi"))
        import lightgbm as lgb
        import train_goi_y_vung as G
        self.G = G
        vg, kh, dd, ev = G.nap()
        self.V = vg.ten_vung.tolist()
        self.app = [a if isinstance(a, str) and a else m for a, m in zip(vg.vung_app, vg.ma_vung)]
        tap = G.tap_cua_nguoi(ev)
        self.tk = G.ThongKe(ev[ev.nguoi.map(tap) == "A"], self.V)
        self.S = G.dac_trung_tinh(vg, kh, dd)
        self.m = lgb.Booster(model_file=G.MODEL)

    def _chi_so(self, v_app):
        """ma vung app -> chi so vung cua mo hinh (da_nang_hoi_an -> Da Nang + Hoi An)."""
        return [i for i, a in enumerate(self.app) if a == v_app]

    def xep(self, thang, kieu=None, n=6, chi_vung=None, truoc=()):
        """-> [(ma vung app, diem, [ly do])], gop Da Nang + Hoi An -> da_nang_hoi_an (lay diem cao hon).
        truoc = vung app nguoi dung da xem / chon (dac trung 'vung truoc' cua mo hinh: tren C, nhom co vung truoc
        NDCG@10 0,501 so voi pho bien 0,334 - results/goi_y_vung.md); vung trong truoc khong dua vao ket qua."""
        G, nV = self.G, len(self.V)
        k = G.KIEU.index(KIEU_VN[kieu]) if kieu in KIEU_VN else -1
        t = int(thang) - 1
        tr = [i for v in truoc for i in self._chi_so(v)]
        s = self.m.predict(G.dac_trung_mot(self.tk, self.S, nV, t, k, tr, False))
        tot = {}
        for i in np.argsort(-s):
            v = self.app[i]
            if v not in tot and v not in truoc and (chi_vung is None or v in chi_vung):
                tot[v] = (float(s[i]), self._ly_do(i, t, k))
        return [(v, d, l) for v, (d, l) in list(tot.items())[:n]]

    def cung_den(self, v_app, b_app):
        """so du khach (tap A: TripAdvisor + anh) da den CA vung v va vung b - bang chung cho 'nguoi den X cung den Y'.
        Vung gop (Da Nang + Hoi An): lay so lon nhat cua cac cap (khong cong de khoi dem trung nguoi)."""
        I, J = self._chi_so(v_app), self._chi_so(b_app)
        return int(self.tk.C[np.ix_(I, J)].max()) if I and J else 0

    def _ly_do(self, i, t, k):
        G, S = self.G, self.S
        kh = dict(zip(G.KH, S["KH"][t][i]))
        ld = []
        lech = S["MUA_LECH"][t][i]
        if np.isfinite(lech) and lech <= 0.6:
            ld.append(f"tháng {t + 1} khô ráo (lượng mưa ≈ {lech:.0%} một tháng bình thường trong năm)")
        elif np.isfinite(lech) and lech >= 1.6:
            ld.append(f"⚠ tháng {t + 1} là mùa mưa (lượng mưa ≈ {lech:.1f} lần một tháng bình thường)")
        if np.isfinite(kh.get("tmax_tb", np.nan)):
            ld.append(f"trưa ~{kh['tmax_tb']:.0f}°C")
        if k >= 0:
            p = self.tk.kieu_p[k]
            if p[i] >= np.sort(p)[-6]:
                ld.append("nhiều " + {0: "cặp đôi", 1: "gia đình", 2: "nhóm bạn", 3: "người đi một mình",
                                      4: "khách công tác"}[k] + " chọn")
        tl = self.tk.thang_p[t]
        if tl[i] >= np.sort(tl)[-6]:
            ld.append(f"được chọn nhiều vào tháng {t + 1}")
        return ld

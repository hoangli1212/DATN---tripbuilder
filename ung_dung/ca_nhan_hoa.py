# -*- coding: utf-8 -*-
"""
GOI Y THEO HANH VI NGUOI DUNG TRONG UNG DUNG.

(1) HO SO CA NHAN (HoSo) - hoc NGAY trong phien tu phan hoi cua chinh nguoi dung:
    Thich (+1), Khong thich (-1), Doi (-0,5), Chot lich (+0,3 moi diem), cham sao (+/- theo so sao) ->
    a) VECTOR SO THICH trong khong gian nhung cau (e5 tinh chinh) cua dia diem (vector_dia_diem.npz; da TRU VECTOR TRUNG BINH CUA
       VUNG vi nhung bi di huong va ma hoa vung manh hon loai diem): u = sum(w+ e) - BETA * sum(w- e)  (Rocchio); do hop = cos(u, e_k);
    b) MUC UA THICH THEO NHOM dia diem: hau nghiem Beta(2 + thich, 2 + che) -> p_nhom (0,5 = trung lap).
    He so thuong cua dia diem k: exp(GAMMA * cos(u, e_k)) * (2 p_nhom) ^ DELTA, cat trong [0,3; 3].
    Ly do hien cho nguoi dung: "giong <diem ban da thich nhat voi k>".
(2) CONG DONG (CongDong) - "nguoi chon X cung hay chon Y": dong xuat hien cua cac diem DUOC THICH / CHOT trong cung
    phien tren TAT CA nguoi dung app (du_lieu_app/hanh_vi.db); tron voi ma tran cung ngay hoc tu tour theo luong bang
    chung (s = (c_ab * s_app + K * s_tour) / (c_ab + K)) -> khi chua co du lieu, dung nguyen ma tran tour.
Luu ho so cho lan sau: bang ho_so trong hanh_vi.db (chi khi nguoi dung dong y), khoa = ma ca nhan ngau nhien.
"""
import json
import os
import sqlite3

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRONG_SO = {"giu": 1.0, "bo": -1.0, "doi": -0.5, "chot": 0.3}   # trong so phan hoi (cham sao: chot x (sao - 3) / 2)
BETA = 1.0                         # Rocchio: trong so diem bi che
GAMMA = 3.0                        # do manh cua do hop nhung - chon tren 20 nguoi mo phong DEV (mo_phong_ca_nhan_hoa.py)
DELTA = 1.0                        # do manh cua muc ua thich nhom - chon tren DEV (gamma 1-3 x delta 1-2 x tran 3, 5; sau khi tru trung binh theo vung)
TRAN = 5.0                         # tran he so (san = 1 / TRAN) - chon tren DEV
PRIOR_NHOM = 2.0                   # Beta(2, 2): can vai phan hoi moi lech khoi trung lap
K_CONG_DONG = 5.0                  # so phien cung chon de du lieu app ngang ma tran tour
TOI_THIEU_PHIEN = 20               # it hon -> chua dung du lieu cong dong
HE_GOI_Y = 1.3                     # khung goi y rieng: chi diem co he so ca nhan >= 1,3 (cung moc mien loc 'diem yeu')
TOI_DA_MOI_NHOM = 2                # khung goi y: toi da 2 diem moi nhom (tranh 5 goi y deu la lang / chua)
P_NHOM_LY_DO = 0.6                 # ly do 'ban da thich N diem nhom G' chi khi muc ua thich nhom >= 0,6


class HoSo:
    def __init__(self, bo, vec=None):
        if vec is None:
            from lap_lich_vn import vector_app          # F_VECTOR + diem quan tri them (khop chi so bo.dd)
            vec = vector_app(bo)["vec"]
        assert len(vec) == len(bo.dd)
        # TRU TRUNG BINH THEO VUNG (khong phai toan bo): mo hinh nhung cau ma hoa "thuoc Hue" manh hon "la chua" -> tru
        # trung binh toan bo thi thich 2 chua Hue lam MOI diem Hue duoc thuong; nguoi dung da tu chon vung nen ho so
        # chi can hoc LOAI diem trong vung
        vung = np.array([d["vung"] for d in bo.dd])
        E = vec.astype(float).copy()
        self.vung = vung
        for v in set(vung):
            E[vung == v] -= vec[vung == v].mean(0, keepdims=True)
        self.E = E / np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)
        self.nhom = [d["nhom"] for d in bo.dd]
        self.ten = [d["ten"] for d in bo.dd]
        self.w = {}                                              # chi so dia diem -> tong trong so phan hoi
        # NGUONG 'GIONG': phan vi 95 do tuong dong cua cac cap KHAC NHOM trong cung vung -> chi noi "giong X" khi cap
        # diem giong nhau hon 95% cac cap khac loai (truoc dat tay 0,2: "Cau Rong giong bai bien My Khe" 0,24)
        S, g = self.E @ self.E.T, np.array(self.nhom)
        m = (vung[:, None] == vung[None, :]) & (g[:, None] != g[None, :])
        self.nguong_giong = float(np.percentile(S[m], 95))

    # ---------------------------------------------------------------- cap nhat
    def cap_nhat(self, loai, k, he=1.0):
        if k is None or loai not in TRONG_SO:
            return
        self.w[k] = self.w.get(k, 0.0) + TRONG_SO[loai] * he

    def cham_sao(self, ds_k, sao):
        for k in ds_k:
            self.cap_nhat("chot", k, he=(sao - 3) / 2.0)

    @property
    def rong(self):
        return not any(abs(v) > 1e-9 for v in self.w.values())

    # ---------------------------------------------------------------- suy ra
    def vector(self):
        u = np.zeros(self.E.shape[1])
        for k, v in self.w.items():
            u += (v if v > 0 else BETA * v) * self.E[k]
        n = np.linalg.norm(u)
        return u / n if n > 1e-9 else None

    def p_nhom(self):
        cong, tru = {}, {}
        for k, v in self.w.items():
            g = self.nhom[k]
            (cong if v > 0 else tru)[g] = (cong if v > 0 else tru).get(g, 0.0) + abs(v)
        return {g: (PRIOR_NHOM + cong.get(g, 0)) / (2 * PRIOR_NHOM + cong.get(g, 0) + tru.get(g, 0))
                for g in set(cong) | set(tru)}

    def he_so(self, gamma=None, delta=None, tran=None):
        """{chi so dia diem: he so thuong} cho MOI dia diem (1 neu chua co phan hoi)."""
        gamma = GAMMA if gamma is None else gamma
        delta = DELTA if delta is None else delta
        tran = TRAN if tran is None else tran
        if self.rong:
            return {}
        u = self.vector()
        cs = self.E @ u if u is not None else np.zeros(len(self.E))
        pn = self.p_nhom()
        hs = np.exp(gamma * cs) * np.array([(2 * pn.get(g, 0.5)) ** delta for g in self.nhom])
        return {k: float(np.clip(h, 1.0 / tran, tran)) for k, h in enumerate(hs)}

    def ly_do(self, k):
        """ly do goi y diem k: 'giong <diem da thich CUNG NHOM gan nhat>' hoac 'ban da thich N diem nhom G' (None neu
        khong co bang chung -> khung goi y bo diem k)."""
        # chi so voi diem CUNG NHOM: giong khac nhom thuong do trung chu trong ten ("Cho Dem Son Tra" ~ "Ban dao Son Tra")
        thich = [j for j, v in self.w.items() if v > 0 and j != k and self.nhom[j] == self.nhom[k]]
        j = max(thich, key=lambda j: float(self.E[k] @ self.E[j])) if thich else None
        if j is not None and float(self.E[k] @ self.E[j]) >= self.nguong_giong:
            return f"giống {self.ten[j]} bạn đã thích"
        g, pn = self.nhom[k], self.p_nhom()
        m = sum(1 for j, v in self.w.items() if v > 0 and self.nhom[j] == g and j != k)
        if m and pn.get(g, 0.5) >= P_NHOM_LY_DO:
            return f"bạn đã thích {m} điểm nhóm {g.lower()}"
        return None

    def mo_ta_gu(self):
        """cau ngan cho nguoi dung: nhom hay thich / it thich (thay cho con so p_nhom)."""
        pn = self.p_nhom()
        thich = [g.lower() for g, v in sorted(pn.items(), key=lambda x: -x[1]) if v >= P_NHOM_LY_DO]
        it = [g.lower() for g, v in sorted(pn.items(), key=lambda x: x[1]) if v <= 1 - P_NHOM_LY_DO]
        phan = (["hay thích: " + ", ".join(thich)] if thich else []) + (["ít thích: " + ", ".join(it)] if it else [])
        return "; ".join(phan)

    def goi_y(self, ung, n=5):
        """xep hang CHI theo he so ho so (cach cu - giu de doi chieu; app dung goi_y_rieng)."""
        hs = self.he_so()
        return sorted(ung, key=lambda k: -hs.get(k, 1.0))[:n] if hs else []

    # ---------------------------------------------------------------- luu / nap
    def sang_dict(self):
        return {"w": {self.ten[k]: v for k, v in self.w.items()}}

    def tu_dict(self, d):
        vt = {t: i for i, t in enumerate(self.ten)}
        self.w = {vt[t]: float(v) for t, v in d.get("w", {}).items() if t in vt}


def _db():
    from ghi_hanh_vi import DB
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.execute("CREATE TABLE IF NOT EXISTS ho_so (ma_nguoi TEXT PRIMARY KEY, t TEXT, du_lieu TEXT)")
    return c


def luu_ho_so(ma, ho_so):
    import datetime as dt
    with _db() as c:
        c.execute("INSERT OR REPLACE INTO ho_so VALUES (?, ?, ?)",
                  (ma, dt.datetime.now().isoformat(timespec="seconds"), json.dumps(ho_so.sang_dict(), ensure_ascii=False)))


def nap_ho_so(ma, ho_so):
    with _db() as c:
        r = c.execute("SELECT du_lieu FROM ho_so WHERE ma_nguoi = ?", (ma,)).fetchone()
    if r:
        ho_so.tu_dict(json.loads(r[0]))
    return bool(r)


class CongDong:
    """Dong xuat hien cua cac diem duoc THICH / CHOT trong cung phien, tren moi nguoi dung app (co dong y)."""

    def __init__(self, bo):
        self.n = len(bo.dd)
        vt = {(d["ten"], d["vung"]): k for k, d in enumerate(bo.dd)}
        self.phien = []
        try:
            from ghi_hanh_vi import DB
            if os.path.exists(DB):
                with sqlite3.connect(DB, timeout=10) as c:
                    rows = c.execute("SELECT s.ma_phien, s.loai, s.ten, s.vung FROM su_kien s JOIN phien p "
                                     "ON s.ma_phien = p.ma_phien WHERE p.dong_y = 1 AND s.loai IN ('giu', 'them', 'chot')").fetchall()
                tap = {}
                for ma, _, ten, vung in rows:
                    if (ten, vung) in vt:
                        tap.setdefault(ma, set()).add(vt[(ten, vung)])
                self.phien = [s for s in tap.values() if len(s) >= 2]
        except sqlite3.Error:
            self.phien = []

    @property
    def du(self):
        return len(self.phien) >= TOI_THIEU_PHIEN

    def tron(self, s_tour):
        """ma tran cung ngay da tron du lieu app (giu nguyen s_tour neu chua du phien)."""
        if not self.du or s_tour is None:
            return s_tour
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "train/huong1_hanh_vi"))
        from hoc_cung_ngay import ma_tran
        s_app, _ = ma_tran(self.phien, self.n)
        c = np.zeros((self.n, self.n))
        for s in self.phien:
            s = sorted(s)
            for i, a in enumerate(s):
                for b in s[i + 1:]:
                    c[a, b] += 1
                    c[b, a] += 1
        return (c * s_app + K_CONG_DONG * s_tour) / (c + K_CONG_DONG)


# ---------------------------------------------------------------- MO HINH PHAN HOI (hoc tu nhat ky app)
# train/huong1_hanh_vi/train_phan_hoi_app.py hoc tren nhat ky that: moi LAN HIEN (lich trinh / khung goi y rieng) la 1 nhom xep
# hang, nhan = phan ung cua nguoi dung SAU lan hien. DUNG CHUNG ham dac_trung_phan_hoi luc train va luc chay.
DT_PHAN_HOI = ["cos_ho_so", "p_nhom", "n_thich_nhom", "n_che_nhom", "giong_thich_max", "giong_che_max", "da_phan_hoi",
               "log_he_so", "so_phan_hoi", "pho_bien", "log_ve", "phut", "km_ks", "vi_tri", "loai_hien"]
F_MO_HINH_PH = os.path.join(os.path.dirname(HERE), "models", "phan_hoi_app.txt")


def dac_trung_phan_hoi(bo, hs, ung, vi_tri, loai_hien):
    """ung: chi so dia diem duoc hien; vi_tri: thu hang luc hien (1 = dau); loai_hien: 0 lich trinh, 1 goi y rieng.
    Ho so hs phai chi chua phan hoi TRUOC lan hien (khong ro ri nhan)."""
    ung = np.asarray(ung, int)
    u = hs.vector()
    pn = hs.p_nhom()
    he = hs.he_so()
    thich = [j for j, v in hs.w.items() if v > 0]
    che = [j for j, v in hs.w.items() if v < 0]
    S = hs.E[ung]
    F = []
    for i, k in enumerate(ung):
        g = hs.nhom[k]
        th = [j for j in thich if j != k]
        ch = [j for j in che if j != k]
        d = bo.dd[k]
        c = bo.cp.loc[d["vung"]] if d["vung"] in bo.cp.index else None
        km = (float(np.hypot(d["lat"] - float(c["khach_san_lat"]), (d["lon"] - float(c["khach_san_lon"])) *
                             np.cos(np.radians(d["lat"])))) * 111.0) if c is not None else np.nan
        F.append([float(S[i] @ u) if u is not None else 0.0, pn.get(g, 0.5),
                  sum(1 for j in th if hs.nhom[j] == g), sum(1 for j in ch if hs.nhom[j] == g),
                  float(max(S[i] @ hs.E[j] for j in th)) if th else np.nan,
                  float(max(S[i] @ hs.E[j] for j in ch)) if ch else np.nan,
                  hs.w.get(k, 0.0), float(np.log(he.get(k, 1.0))), len(thich) + len(che),
                  float(np.log1p(bo.so_tour[k]) + np.log1p(bo.so_yfcc[k])), float(np.log1p(max(d["gia_ve"] or 0, 0))),
                  float(d["phut"]), km, float(vi_tri[i]), float(loai_hien)])
    return np.array(F, float)


_MH_PH = []


def mo_hinh_phan_hoi():
    """Booster LightGBM neu da train tren du lieu THAT va qua kiem tra tren tap C (cau_hinh dung_trong_app); khac -> None."""
    if not _MH_PH:
        mh = None
        try:
            ch = json.load(open(F_MO_HINH_PH.replace(".txt", ".json"), encoding="utf-8"))
            if ch.get("dung_trong_app") and ch.get("dac_trung") == DT_PHAN_HOI and os.path.exists(F_MO_HINH_PH):
                import lightgbm as lgb
                mh = lgb.Booster(model_file=F_MO_HINH_PH)
        except (OSError, ValueError):
            mh = None
        _MH_PH.append(mh)
    return _MH_PH[0]


def goi_y_rieng(bo, hs, kq, yc, n=5):
    """KHUNG 'GOI Y RIENG CHO BAN': [dict(ma, ten, nhom, ly_do, km, tien, phut, vung, diem)].
    - Ung vien qua CUNG bo loc kha thi voi bo lap lich: chua co trong lich / bi tranh, khong phai diem con / cau di qua /
      diem da loai, nhom & the khong bi tat, tre nho, mua bao, mo cua it nhat 1 ngay cua chuyen o vung do.
    - Diem = DIEM THUONG cua bo lap lich CO he so ca nhan (muc noi tieng + mo hinh hanh vi + thoi luong + mua) -> diem
      hop gu nhung it ai di khong vuot diem hop gu va dang di; chi giu diem he so >= HE_GOI_Y va CO ly do.
    - Da dang: toi da TOI_DA_MOI_NHOM diem moi nhom."""
    import dataclasses
    import lap_lich_vn as L
    he = hs.he_so()
    if not he:
        return []
    co = {x.get("ma") for n_ in kq.get("ngay", []) for x in n_.get("lich", [])} | set(yc.tranh)
    ung = []
    truoc_cu = getattr(bo, "truoc_chuyen", ())
    for v in kq.get("tuyen") or [yc.vung]:
        ngay_v = [n_ for n_ in kq.get("ngay", []) if "thu" in n_ and n_.get("vung", yc.vung) == v]
        if not ngay_v:
            continue
        ds = bo.dia_diem_vung(v, yc.gom_tu_dong)
        bo.truoc_chuyen = ()
        try:
            th = dict(zip(ds, bo.phan_thuong(dataclasses.replace(yc, vung=v, ca_nhan=he), ds, None, 9.0,
                                             ngay_v[0]["thu"])[0]))
        finally:
            bo.truoc_chuyen = truoc_cu
        c = bo.cp.loc[v]
        for k in ds:
            d = bo.dd[k]
            the_k = bo.the_cua(k)
            if (k in co or k in bo.cha or k in bo.chi_di_qua or k in bo.loai_bo or he.get(k, 1.0) < HE_GOI_Y
                    or yc.so_thich.get(d["nhom"], 1) == 0 or (the_k and yc.the.get(the_k, 1) == 0)
                    or (yc.so_tre_nho > 0 and k in bo.cam_tre_nho)
                    or (bo.muc_mua(v, yc.thang) >= L.MUC_MUA_CANH_BAO and bo.mua_mua.get(k, 1.0) <= 0.25)
                    or not any(bo.khung(k, n_["thu"]) is not None and n_["thu"] not in d["nghi_so"] for n_ in ngay_v)):
                continue
            ly = hs.ly_do(k)
            if not ly:
                continue
            km = float(np.ravel(L.haversine_vec(float(c["khach_san_lat"]), float(c["khach_san_lon"]),
                                                np.array([d["lat"]]), np.array([d["lon"]])))[0])
            ung.append(dict(ma=k, ten=d["ten"], nhom=d["nhom"], ly_do=ly, km=round(km, 1), tien=bo.ve_nhom(k, yc),
                            phut=int(d["phut"]), vung=v, diem=th[k]))
    mh = mo_hinh_phan_hoi()
    if mh is not None and ung:                     # xep lai bang mo hinh phan hoi (vi tri dat co dinh = 1)
        p = mh.predict(dac_trung_phan_hoi(bo, hs, [x["ma"] for x in ung], [1] * len(ung), 1))
        for x, s in zip(ung, p):
            x["diem"] = float(s)
    ung.sort(key=lambda x: -x["diem"])
    ra, dem = [], {}
    for x in ung:
        if dem.get(x["nhom"], 0) < TOI_DA_MOI_NHOM:
            ra.append(x)
            dem[x["nhom"]] = dem.get(x["nhom"], 0) + 1
        if len(ra) == n:
            break
    return ra

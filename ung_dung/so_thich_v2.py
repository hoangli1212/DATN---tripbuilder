# -*- coding: utf-8 -*-
"""
HIEU SO THICH V2 - ket hop 3 nguon cho TUNG nhom so thich, co DIEM TIN CAY va BANG CHUNG (giai thich duoc):

  1. DOI CHIEU DIA DIEM THAT (grounding): ma hoa cau bang mo hinh CHUNG CAT tu e5 (CPU, khong can may chu ->
     ket qua on dinh), cos voi tai lieu 1.813 dia diem cua app; top K dia diem khop nhat -> phan bo theo NHOM dia diem
     -> nhom so thich (vd 'cheo thuyen kayak' khop vinh / bai bien -> Thien nhien). Bang chung = cac dia diem khop.
  2. TU KHOA MIEN DU LICH theo nhom, so tren chu CO DAU ('den' / 'cho' / 'rung' bo dau trung 'den' (toi), 'cho' (cho),
     'rung' (rung)); cau go khong dau dung ban bo dau, bo cac tu de nham.
  3. BO HIEU CAU HIEN TAI (hieu_cau_ml: gan nhan cum THICH + phan loai nhom).
  diem(g) = w_tk * tu_khoa + w_dd * doi_chieu + w_ml * hoc_may; chan cau hoi THU TUC (bao gom / gia / dang ky / phu phi ...
  khong co dong tu so thich) nhan (1 - chan). Chon nhom co diem >= nguong. Tach ve: ve co 'khong thich / ghet / tranh'
  -> nhom vao KHONG THICH (nhom vua thich vua khong -> giu thich).
Tham so (w_*, chan, nguong, K) CHON tren 80 cau DEV doc lap (du_lieu_train/hieu_cau/cau_doc_lap_chatbot.json), bao cao
MOT LAN tren 80 cau TEST: train/danh_gia_app/danh_gia_so_thich_v2.py -> results/so_thich_v2.md.
"""
import json
import os
import re
import unicodedata

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F_THAM_SO = os.path.join(os.path.dirname(HERE), "models", "so_thich_v2.json")
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
NHOM = [AT, VH, MS, TL, TN, GT]
# nhom dia diem cua app -> nhom so thich (nguoc voi NHOM_TU_SO_THICH cua web/backend; Am thuc khong co nhom dia diem)
DD_SANG_ST = {"Di tích lịch sử": VH, "Bảo tàng & nghệ thuật": VH, "Đền, chùa & nhà thờ": TL, "Chợ & mua sắm": MS,
              "Công viên, hồ & cảnh quan": TN, "Thiên nhiên": TN, "Vui chơi giải trí": GT,
              "Quảng trường, phố & công trình": GT}
# TU KHOA (chu thuong, CO dau). Tu co the go khong dau ma KHONG nham -> cung dung ban bo dau (cau khong dau)
TU_KHOA = {
    AT: r"ẩm thực|món ăn|món ngon|đặc sản|ăn vặt|hải sản|quán ăn|food|ăn chay|thưởng thức|ăn uống ngon|tour ăn|nhà hàng|"
        r"phở|bún|bánh|cà phê|ẩm thực đường phố|ăn thử|ăn dâu|ăn đồ",
    VH: r"văn hóa|văn hoá|lịch sử|bảo tàng|di tích|lễ hội|làng cổ|phố cổ|kiến trúc|truyền thống|di sản|làng nghề|"
        r"phố người hoa|thành cổ|cung điện|lăng tẩm|nghệ thuật|triển lãm|cổ kính|làng chài|dân tộc|bản làng",
    MS: r"mua sắm|lưu niệm|món quà|mua quà|shopping|trung tâm thương mại|mall|đồ thủ công|\bchợ\b|siêu thị|outlet",
    TL: r"\bchùa\b|\bđền\b|nhà thờ|thánh địa|tâm linh|lễ phật|hành hương|\bmiếu\b|thiền viện|tu viện|thánh thất",
    TN: r"thiên nhiên|\bbiển\b|bãi biển|bãi tắm|\bnúi\b|núi non|\brừng\b|\bthác\b|\bhồ\b(?! (?:sơ|bơi|chí minh))|\bđảo\b|hang động|lặn|kayak|"
        r"leo núi|trekking|cắm trại|ngoài trời|cảnh đẹp|ngắm cảnh|hoàng hôn|bình minh|ruộng bậc thang|săn mây|mạo hiểm|"
        r"chèo thuyền|lướt ván|bơi|đồi|khí hậu mát|sông nước|vịnh|suối|thảo nguyên|chim|động vật hoang dã|\bđèo\b|"
        r"săn tuyết",                    # đèo, săn tuyết: them 13/11/2026 SAU TEST4 (chua do sach)
    GT: r"giải trí|vui chơi|công viên giải trí|công viên nước|\bshow\b|\bbar\b|\bpub\b|club|về đêm|sôi động|nhạc sống|"
        r"sở thú|safari|vinwonders|trò chơi|khu vui chơi|biểu diễn|xiếc|pháo hoa",
}
DE_NHAM_KHONG_DAU = {"den", "cho", "rung", "ho", "dao", "nui", "chua", "bien", "thac", "mieu", "bun", "banh", "pho", "lan",
                     "boi", "doi", "chim", "bar", "show"}
THU_TUC = r"bao gồm|có bao|bao nhiêu|giá|phụ phí|đăng ký|thanh toán|chi phí|hoàn tiền|giấy tờ|thủ tục|an toàn|thời tiết|" \
          r"check-in|check-out|số lượng người|ngôn ngữ|điện áp|phương tiện di chuyển|lịch khởi hành"
DONG_TU_THICH = r"thích|mê|yêu|đam mê|quan tâm|muốn (đi|đến|thử|khám phá|ngắm|tham quan|mua|ăn|tìm hiểu (về|thêm về) (các|những|lễ|lịch|món|nhà|làng|phố|bảo))|" \
                r"khám phá|tham quan|trải nghiệm|ngắm|thưởng thức|ghé|nghe có vẻ"
PHU_DINH = r"không thích|không muốn|ghét|chán|tránh|không ưa|sợ"
# TEN SAN PHAM (them 11/2026): cau hoi ve 1 tour / san pham CO TEN ("muc do an toan cua tour Chau Doc - Nui Cam - Rung Tram")
# -> tu khoa trong TEN (nui, rung...) khong phai so thich (quy tac gan nhan: "hoi ve 1 san pham tour -> khong"). Doan ten =
# sau tu san pham den dau cau / dau phay / dong tu so thich; chi coi la TEN khi co chu HOA hoac dau phan cach (- | :) -
# "tour leo nui" (kieu tour, viet thuong) van la so thich.
SAN_PHAM = r"(?i)\b(tour|sản phẩm(?: du lịch)?|gói (?:dịch vụ|tour)|khu nghỉ dưỡng|du thuyền|chuyến du lịch|khách sạn|resort|"            r"homestay)\b"
DUNG_TEN = r"[.?!,;]|\b(?:thích|mê|yêu|muốn đi|muốn thử|nhưng)\b"
TACH_VE = r"[,.;!?]|\bnhưng\b|\btuy nhiên\b"
MAC_DINH = dict(w_tk=1.0, w_dd=1.0, w_ml=0.5, chan=0.5, nguong=0.8, K=10, tau_them=1.0)


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _khong_dau(c):
    c = str(c).lower()
    return bool(re.search(r"[a-z]", c)) and bo_dau(c) == c


class HieuSoThich:
    def __init__(self, f_vector=None, f_dd=None, tham_so=None):
        from tim_kiem_cau import TimKiemCau
        import pandas as pd
        if f_vector is None:
            mr = os.path.join(HERE, "vector_dia_diem_mo_rong.npz")
            f_vector = mr if os.path.exists(mr) else os.path.join(HERE, "vector_dia_diem_toan_quoc.npz")
        if f_dd is None:
            mr = os.path.join(HERE, "dia_diem_app_mo_rong.csv")
            f_dd = mr if os.path.exists(mr) else os.path.join(HERE, "dia_diem_app_toan_quoc.csv")
        z = np.load(f_vector, allow_pickle=True)
        self.tk = TimKiemCau(z)
        dd = pd.read_csv(f_dd, encoding="utf-8", dtype=str).fillna("")
        nhom = dict(zip(zip(dd.ten, dd.vung), dd.nhom))
        f_sua = os.path.join(os.path.dirname(HERE), "data_vn", "toan_quoc", "sua_danh_muc.csv")
        if os.path.exists(f_sua):                          # ra soat danh muc 17/11/2026: loai sai -> loai dung (nhu backend)
            s = pd.read_csv(f_sua, encoding="utf-8", dtype=str).fillna("")
            for r in s[s.truong == "doi_nhom"].itertuples():
                nhom[(r.ten, r.vung)] = r.gia_tri
        self.st_dd = np.array([DD_SANG_ST.get(nhom.get((t, v), ""), "") for t, v in zip(self.tk.ten, self.tk.vung)])
        self.ten_dd = np.array(self.tk.ten)
        # 17/11/2026: chi doi chieu voi diem HIEN trong app (an != 1). Diem an (906 diem nguon mo chua ra soat) co ten rac
        # ("Dan Chuong Trinh 0942722589") lot vao bang chung "giong: ..." hien cho nguoi dung. Voi tham so da chon
        # (w_dd = 0) quyet dinh so thich khong doi - chi doi phan giai thich.
        an = set(zip(dd.ten[dd.get("an", pd.Series("", index=dd.index)) == "1"], dd.vung[dd.get("an", pd.Series("", index=dd.index)) == "1"]))
        self.hien = np.array([(t, v) not in an for t, v in zip(self.tk.ten, self.tk.vung)])
        self.ts = dict(MAC_DINH)
        if tham_so is not None:
            self.ts.update(tham_so)
        elif os.path.exists(F_THAM_SO):
            self.ts.update(json.load(open(F_THAM_SO, encoding="utf-8")).get("tham_so", {}))
        kd = {g: "|".join(t for t in p.split("|") if bo_dau(t.replace("\\b", "")) not in DE_NHAM_KHONG_DAU)
              for g, p in TU_KHOA.items()}
        self.re_co_dau = {g: re.compile(p) for g, p in TU_KHOA.items()}
        self.re_khong_dau = {g: re.compile(bo_dau(p)) for g, p in kd.items() if p}

    # ------------------------------------------------------------------ 3 nguon
    def tu_khoa(self, ve):
        kd = _khong_dau(ve)
        bang = self.re_khong_dau if kd else self.re_co_dau
        s = ve.lower() if not kd else bo_dau(ve)
        return {g: (m.group(0) if (m := r.search(s)) else None) for g, r in bang.items()}

    def doi_chieu(self, cau):
        """-> {nhom: diem 0-1}, [(dia diem, nhom so thich, cos)] top K."""
        Q = self.tk._chung_cat([cau]) if self.tk.cc is not None else None
        if Q is None:
            return {g: 0.0 for g in NHOM}, []
        cos = np.where(self.hien, (self.tk.vec @ Q.T)[:, 0], -1.0)
        K = int(self.ts["K"])
        top = np.argsort(-cos)[:K]
        w = np.exp((cos[top] - cos[top].max()) / 0.05)
        w = w / w.sum()
        tin = float(np.clip(cos[top].max(), 0, 1))
        out = {g: 0.0 for g in NHOM}
        for i, wi in zip(top, w):
            if self.st_dd[i]:
                out[self.st_dd[i]] += float(wi) * tin
        return out, [(str(self.ten_dd[i]), self.st_dd[i], round(float(cos[i]), 3)) for i in top[:5]]

    # ------------------------------------------------------------------ ket hop
    def hieu(self, cau, so_thich_ml=(), khong_thich_ml=()):
        """-> dict(so_thich, khong_thich, tin_cay {nhom: diem}, bang_chung {nhom: [ly do]})."""
        ts = self.ts
        thu_tuc = bool(re.search(THU_TUC, cau.lower())) and not re.search(DONG_TU_THICH, cau.lower())
        dd_diem, top = self.doi_chieu(cau)
        diem = {g: 0.0 for g in NHOM}
        bc = {g: [] for g in NHOM}
        khong = set(khong_thich_ml)
        for ve in [v.strip() for v in re.split(TACH_VE, cau) if v and v.strip()]:
            tk = self.tu_khoa(ve)
            phu_dinh = bool(re.search(PHU_DINH, ve.lower() if not _khong_dau(ve) else bo_dau(ve)))
            for g, t in tk.items():
                if not t:
                    continue
                if phu_dinh:
                    khong.add(g)
                    bc[g].append(f"“{t}” trong vế phủ định")
                else:
                    diem[g] = max(diem[g], ts["w_tk"])
                    bc[g].append(f"từ khóa “{t}”")
        for g in NHOM:
            diem[g] += ts["w_dd"] * dd_diem[g]
            if dd_diem[g] >= 0.1:
                bc[g].append("giống: " + ", ".join(t for t, gg, _ in top if gg == g)[:80])
            if g in so_thich_ml:
                diem[g] += ts["w_ml"]
                bc[g].append("mô hình hiểu câu")
            if thu_tuc:
                diem[g] *= (1 - ts["chan"])
        tong = max(ts["w_tk"] + ts["w_dd"] + ts["w_ml"], 1e-9)
        tin = {g: round(min(1.0, diem[g] / tong), 3) for g in NHOM}
        so_thich = [g for g in NHOM if diem[g] >= ts["nguong"]]
        # vua thich vua khong (vd 'khong thich bien, muon nui' - cung nhom Thien nhien) -> giu THICH
        khong = sorted(g for g in khong if g not in so_thich)
        phu_dinh_tk = {g for g in NHOM if bc[g] and all("phủ định" in b or "giống:" in b or "mô hình" in b for b in bc[g])
                       and any("phủ định" in b for b in bc[g])}
        return dict(so_thich=so_thich, khong_thich=khong, tin_cay=tin, thu_tuc=thu_tuc, diem=diem, phu_dinh=phu_dinh_tk,
                    bang_chung={g: bc[g] for g in NHOM if bc[g]}, dia_diem_khop=top)

    @staticmethod
    def bo_ten_san_pham(cau):
        """-> (cau da bo doan TEN san pham, [cac doan da bo])."""
        bo, out, i = [], [], 0
        for m in re.finditer(SAN_PHAM, cau):
            if m.start() < i:
                continue
            dung = re.search(DUNG_TEN, cau[m.end():])
            j = m.end() + (dung.start() if dung else len(cau) - m.end())
            ten = cau[m.end():j]
            if any(ch.isupper() for ch in ten) or re.search(r"\s[-–|:]\s|[|:]", ten):
                out.append(cau[i:m.end()])
                bo.append(ten.strip())
                i = j
        out.append(cau[i:])
        return "".join(out), bo

    def hieu_ket_hop(self, cau, yc_ml):
        r = self._hieu_ket_hop(cau, yc_ml)
        cau_bo, ten_sp = self.bo_ten_san_pham(cau)
        if ten_sp and r["so_thich"]:
            # chi giu nhom co bang chung NGOAI ten san pham (tu khoa / doi chieu tren cau da bo ten)
            r2 = self.hieu(cau_bo)
            bo_nhom = [g for g in r["so_thich"] if g not in r2["so_thich"]]
            if bo_nhom:
                r["so_thich"] = [g for g in r["so_thich"] if g not in bo_nhom]
                for g in bo_nhom:
                    r["bang_chung"].setdefault(g, []).append(f"bỏ: chỉ xuất hiện trong tên sản phẩm “{ten_sp[0][:40]}”")
                r["ten_san_pham"] = ten_sp
        return r

    def _hieu_ket_hop(self, cau, yc_ml):
        """KET HOP THEO LOAI CAU (yc_ml = ket qua hieu_cau_ml cua chinh cau nay):
          - CAU CHUYEN DI (bo hieu cau thay diem den / so ngay / ngan sach - dang cau nguoi dung go vao app; mo hinh cu hoc
            dung quy uoc nay, 91,5 % tren cau_thu.json): giu so thich cua mo hinh cu, THEM nhom v2 chac chan (diem >=
            tau_them - sua loi bo sot nhu 'doi thong', 'cho noi'), BO nhom chi xuat hien trong ve phu dinh ('khong thich
            mua sam' bi mo hinh cu hieu nham la thich);
          - CAU HOI TU DO (khong co cac truong do - mo hinh cu hay bia so thich): dung v2."""
        r = self.hieu(cau, yc_ml.so_thich, yc_ml.khong_thich)
        chuyen_di = bool(getattr(yc_ml, "diem_den", None) or yc_ml.so_ngay or yc_ml.ngan_sach)
        r["loai_cau"] = "chuyen_di" if chuyen_di else "tu_do"
        if chuyen_di:
            them = [g for g in NHOM if r["diem"][g] >= self.ts["tau_them"] and g not in yc_ml.so_thich]
            st = [g for g in NHOM if (g in yc_ml.so_thich or g in them) and g not in r["phu_dinh"]]
            for g in them:
                r["bang_chung"].setdefault(g, []).append("v2 chắc chắn, thêm vào kết quả mô hình cũ")
            khong = sorted((set(yc_ml.khong_thich) | set(r["khong_thich"]) | r["phu_dinh"]) - set(st))
            r.update(so_thich=st, khong_thich=khong)
        return r

# -*- coding: utf-8 -*-
"""
CHINH LICH BANG CAU NOI (11/2026): "bo Chua Cau, them Ba Na vao ngay 2", "ngay 2 thong tha hon", "khong di chua nua",
"them cho chup anh" -> danh sach thao tac tren lich dang xem. LUAT minh bach (khong hoc may): tach ve, tim dong tu, khop
TEN diem (bo dau, ty le tu cua ten co trong ve), nhom diem theo tu khoa, so ngay, nhip. Nguoi dung xem "App hieu la..."
truoc khi ap dung; ve khong hieu duoc -> bao lai nguyen van (khong doan).

Thao tac (dict 'loai'):
  bo / doi / giu  ma, i_ngay        - diem DANG CO trong lich
  them            ma, i_ngay|None   - diem cua vung trong tuyen (ke ca chua co trong lich)
  nhom            nhom, muc 0|2     - khong thich / thich them mot LOAI diem -> lap lai voi so_thich
  nhe_ngay        i_ngay            - bot 1 diem (it noi tieng nhat, khong phai diem nguoi dung chon) cua ngay do
  nhip            thong_tha True|False
  them_vung       vung, so_ngay, vi_tri - (03/12/2026) ghep THEM NGAY o vung CHUA co trong tuyen (tach_them_vung)
"""
import re
import unicodedata


def bo_dau(s):
    s = str(s).lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


DONG_TU = [  # (mau bo dau, loai) - thu tu uu tien: mau dai truoc
    (r"\b((khong|chua) (muon |can )?(di|tham|ghe|den|xem)|bo qua|bo bot|bo|xoa|loai|huy|khong thich|ghet)\b", "bo"),
    (r"\b(doi|thay( the)?)\b", "doi"),
    (r"\b(them|bo sung|muon (di|ghe|den|xem)|cho (di|ghe)|ghe them|di them|thich)\b", "them"),
    (r"\b(giu( lai)?|chac chan di|nhat dinh)\b", "giu"),
]
# CAU CO DAU: so tren chu CO DAU de khong nham cac cap trung khi bo dau (cho / chợ / chỗ, chua / chùa / chưa, den /
# đền / đến, bo / bỏ / bộ / bố, doi / đổi / đồi / đợi) - cau go khong dau van dung mau bo dau o tren.
DONG_TU_CO_DAU = [
    (r"\b((không|chưa|chẳng) (muốn |cần )?(đi|thăm|ghé|đến|tới|xem)|bỏ qua|bỏ bớt|bỏ|xóa|xoá|loại|hủy|huỷ|không thích|ghét)\b", "bo"),
    (r"\b(đổi|thay( thế)?)\b", "doi"),
    (r"\b(thêm|bổ sung|muốn (đi|ghé|đến|tới|xem)|ghé thêm|đi thêm|thích)\b", "them"),
    (r"\b(giữ( lại)?|chắc chắn đi|nhất định)\b", "giu"),
]
NHOM_TU_CO_DAU = [
    (r"\b(chụp ảnh|sống ảo|check[ -]?in|phố đi bộ|quảng trường|cây cầu|cầu)\b",
     ["Quảng trường, phố & công trình", "Công viên, hồ & cảnh quan"]),
    (r"\b(chùa|đền|nhà thờ|tâm linh|miếu|phủ|thánh thất)\b", ["Đền, chùa & nhà thờ"]),
    (r"\b(bảo tàng|triển lãm|nghệ thuật)\b", ["Bảo tàng & nghệ thuật"]),
    (r"\b(chợ|mua sắm|shopping|trung tâm thương mại)\b", ["Chợ & mua sắm"]),
    (r"\b(di tích|lăng( tẩm)?|thành cổ|lịch sử|văn hóa|văn hoá)\b", ["Di tích lịch sử"]),
    (r"\b(vui chơi|giải trí|công viên nước|trò chơi)\b", ["Vui chơi giải trí"]),
    (r"\b(biển|núi|thác|hang|thiên nhiên|rừng|đảo)\b", ["Thiên nhiên"]),
    (r"\b(công viên|hồ|cảnh quan|vườn)\b", ["Công viên, hồ & cảnh quan"]),
]


def co_dau(s):
    s = str(s).lower()
    return "đ" in s or any(unicodedata.category(c) == "Mn" for c in unicodedata.normalize("NFD", s))


NHIP_NHE = r"\b(thong tha|nhe nhang|it diem|bot diem|cham lai|khong voi|thoai mai hon|nhe hon|it hon)\b"
NHIP_DAY = r"\b(nhieu diem( hon)?|day hon|di nhieu hon|tham nhieu hon|kin lich)\b"
NHOM_TU = [  # (mau bo dau, [nhom]) - chup anh TRUOC cho ("cho chup anh" khong dau)
    (r"\b(chup anh|song ao|check in|checkin|pho di bo|quang truong)\b",
     ["Quảng trường, phố & công trình", "Công viên, hồ & cảnh quan"]),
    (r"\b(chua|den|nha tho|tam linh|mieu|phu|thanh that)\b", ["Đền, chùa & nhà thờ"]),
    (r"\b(bao tang|trien lam|nghe thuat)\b", ["Bảo tàng & nghệ thuật"]),
    (r"\b(cho|mua sam|shopping|trung tam thuong mai)\b", ["Chợ & mua sắm"]),
    (r"\b(di tich|lang( tam)?|thanh co|lich su|van hoa)\b", ["Di tích lịch sử"]),
    (r"\b(bien|nui|thac|hang|thien nhien|rung|dao)\b", ["Thiên nhiên"]),
    (r"\b(cong vien|ho|canh quan|vuon)\b", ["Công viên, hồ & cảnh quan"]),
    (r"\b(vui choi|giai tri|cong vien nuoc|tro choi|khu vui choi)\b", ["Vui chơi giải trí"]),
    (r"\b(chup anh|song ao|check in|checkin|pho di bo|quang truong|cau)\b",
     ["Quảng trường, phố & công trình", "Công viên, hồ & cảnh quan"]),
]
TU_CHUNG = {"chua", "den", "bao", "tang", "cho", "ho", "nui", "pho", "cau", "lang", "dinh", "cong", "vien", "khu", "di",
            "tich", "nha", "tho", "bien", "thac", "hang", "dao", "song", "quang", "truong", "thanh", "co", "the", "va",
            "cua", "o", "tai", "hoi", "an", "da", "nang", "hue"}
SO = {"mot": 1, "nhat": 1, "hai": 2, "ba": 3, "bon": 4, "tu": 4, "nam": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9,
      "muoi": 10, "cuoi": -1, "dau": 1}


def tach_ve(cau):
    return [v.strip() for v in re.split(r"[,;.!?\n]|\bvà\b|\brồi\b|\bsau đó\b|\bvoi lai\b|\bcòn\b", cau) if v.strip()]


def _ngay(vb, so_ngay):
    m = re.search(r"\bngay (thu )?(\d{1,2}|mot|nhat|hai|ba|bon|tu|nam|sau|bay|tam|chin|muoi|cuoi|dau)\b", vb)
    if not m:
        return None
    x = m.group(2)
    n = int(x) if x.isdigit() else SO[x]
    n = so_ngay if n == -1 else n
    return n - 1 if 1 <= n <= so_ngay else None


def _khop(vb, ten):
    """ty le TU (khong tinh tu chung) cua ten co trong ve; ca cum ten nam trong ve -> 1."""
    t = bo_dau(ten)
    if len(t) >= 4 and f" {t} " in f" {vb} ":
        return 1.0
    tu = [w for w in t.split() if w not in TU_CHUNG and len(w) > 1]
    if not tu:
        return 0.0
    co = sum(1 for w in tu if re.search(rf"\b{re.escape(w)}\b", vb))
    return co / len(tu) if co >= min(2, len(tu)) else 0.0


def hieu(cau, lich_diem, tim_vung, so_ngay):
    """cau; lich_diem = [(ma, ten, i_ngay, nhom, la_cua_nguoi_dung)] trong lich; tim_vung(ve) -> [(ma, ten, diem)] diem
    cua cac vung trong tuyen khop ve (cho 'them'). -> (thao_tac, khong_hieu)."""
    tt, khong, dt_truoc = [], [], None
    for ve in tach_ve(cau):
        vb = bo_dau(ve)
        cd = co_dau(ve)
        vt = " ".join(str(ve).lower().split())
        dt = next((l for m, l in DONG_TU_CO_DAU if re.search(m, vt)), None) if cd else None
        if dt is None:                                    # khong dau, hoac go tron ("bo nhà thờ…"): chi xet TU go khong dau
            vk = vb if not cd else bo_dau(" ".join(w for w in vt.split() if not co_dau(w)))   # ("đi bộ" khong thanh "bo")
            dt = next((l for m, l in DONG_TU if re.search(m, vk)), None)
        i_ngay = _ngay(vb, so_ngay)
        if re.search(NHIP_NHE, vb):
            tt.append(dict(loai="nhe_ngay", i_ngay=i_ngay) if i_ngay is not None else dict(loai="nhip", thong_tha=True))
            continue
        if re.search(NHIP_DAY, vb) and dt != "bo":
            tt.append(dict(loai="nhip", thong_tha=False))
            continue
        dt = dt or dt_truoc                               # "bo Chua Cau va Hoi quan Phuc Kien": ve 2 dung dong tu ve 1
        if dt is None:
            khong.append(ve)
            continue
        dt_truoc = dt
        # 1) diem DANG CO trong lich
        kh = sorted(((_khop(vb, ten), ma, ten, i) for ma, ten, i, _, _ in lich_diem), reverse=True)
        if kh and kh[0][0] >= 0.6 and dt in ("bo", "doi", "giu"):
            s, ma, ten, i = kh[0]
            tt.append(dict(loai=dt, ma=ma, ten=ten, i_ngay=i))
            continue
        # 2) them diem theo ten
        if dt == "them":
            ds = tim_vung(ve)
            if ds and not any(m_ == ds[0][0] for m_, *_ in lich_diem):
                tt.append(dict(loai="them", ma=ds[0][0], ten=ds[0][1], i_ngay=i_ngay))
                continue
            if ds:
                tt.append(dict(loai="giu", ma=ds[0][0], ten=ds[0][1], i_ngay=next(i for m_, _, i, *_ in lich_diem
                                                                                 if m_ == ds[0][0]), da_co=True))
                continue
        # 3) ca LOAI diem
        nhom = (next((g for m, g in NHOM_TU_CO_DAU if re.search(m, vt)), None) if cd
                else next((g for m, g in NHOM_TU if re.search(m, vb)), None))
        if nhom and dt in ("bo", "them"):
            for g in nhom:
                tt.append(dict(loai="nhom", nhom=g, muc=0 if dt == "bo" else 2))
            continue
        khong.append(ve)
    # bo trung (cung ma / nhom)
    seen, ra = set(), []
    for x in tt:
        k = (x["loai"], x.get("ma"), x.get("nhom"), x.get("i_ngay"))
        if k not in seen:
            seen.add(k)
            ra.append(x)
    return ra, khong


SO_CHU_NGAY = {"mot": 1, "hai": 2, "ba": 3, "bon": 4, "tu": 4, "nam": 5, "sau": 6, "bay": 7}
_SO = r"(\d{1,2}|mot|hai|ba|bon|nam|sau|bay)"
DONG_TU_VUNG = r"\b(them|ket hop|ghep|cong them|keo dai|noi tiep|di tiep|sau do|roi (di|ve|ra|vao)|di them|o them|choi them|ghe)\b"


def tach_them_vung(cau, tuyen, so_ngay_hien_tai, toi_da_ngay=14, nmv=None):
    """(03/12/2026) "thêm 2 ngày ở Huế", "kết hợp thêm 2 ngày Huế", "sau 3 ngày ở Quảng Bình thêm 2 ngày ở Huế",
    "trước đó 1 ngày ở Đà Nẵng" -> thao tac them_vung (vung CHUA co trong tuyen, so ngay, vi tri chen vao tuyen).
    -> (ds thao tac, phan cau con lai (bo cac ve da dung)). Khong noi so ngay -> 2 ngay (ghi ro trong mo ta).
    LUAT minh bach: so ngay = cum "N ngay" sat truoc / sau ten vung; vi tri: "truoc <vung cu>" / "truoc|dau chuyen" ->
    chen truoc; "sau <vung cu>" hoac mac dinh -> sau vung do / cuoi tuyen."""
    try:
        from doc_cau_them import VUNG_TU, _chuan
    except ImportError:                                  # pragma: no cover - thieu module hieu cau
        return [], cau
    ra, dung = [], set()
    ve = tach_ve(cau) or [cau]
    them = 0
    for i_ve, v_ in enumerate(ve):
        s_ = _chuan(v_)
        vt = sorted((m.start(), m.end(), v) for v, mau in VUNG_TU for m in [re.search(mau, s_)] if m)
        moi = [(a, z, v) for a, z, v in vt if v not in tuyen and v not in [x["vung"] for x in ra]]
        if not moi:
            continue
        a, z, v = moi[0]
        truoc_, sau_ = s_[max(0, a - 30):a], s_[z:z + 25]
        m_ = re.search(_SO + r" ngay\b(?: (?:o|tai|di|den|tham|choi|ra|vao|nua))*\s*$", truoc_) or             re.search(r"^\s*(?:them |nua )?" + _SO + r" ngay\b", sau_)
        if not m_ and not re.search(DONG_TU_VUNG, s_):
            continue                                       # nhac ten vung nhung khong phai yeu cau them (vd "nhu Hue")
        n = m_.group(1) if m_ else None
        n = (int(n) if n.isdigit() else SO_CHU_NGAY.get(n, 2)) if n else None
        if n is not None and not 1 <= n <= 7:
            ra.append(dict(loai="them_vung", vung=v, so_ngay=n, vi_tri=len(tuyen), loi="mỗi lần thêm 1–7 ngày"))
            dung.add(i_ve)
            continue
        nd = n or 2
        if so_ngay_hien_tai + them + nd > toi_da_ngay:
            ra.append(dict(loai="them_vung", vung=v, so_ngay=nd, vi_tri=len(tuyen), loi=f"chuyến tối đa {toi_da_ngay} ngày"))
            dung.add(i_ve)
            continue
        cu = [(m2.start(), w) for w, mau in VUNG_TU for m2 in [re.search(mau, s_)] if m2 and w in tuyen]
        vi_tri = len(tuyen)
        tr = re.search(r"\btruoc\b", s_[:a])
        if re.search(r"\b(truoc (do|khi|chuyen)|dau chuyen|bat dau (bang|o|tai))\b", s_) and not cu:
            vi_tri = 0
        elif cu:
            p_cu, w = cu[0]
            if re.search(r"\btruoc\b", s_[max(0, p_cu - 12):p_cu]) or (tr and p_cu > a):
                vi_tri = tuyen.index(w)
            else:
                vi_tri = tuyen.index(w) + 1
        m_ng = re.search(r"\b(sau|truoc) ngay (thu )?(\d\d?)\b", s_)
        if m_ng and nmv:                                 # (04/12/2026) "... sau ngay 2" / "truoc ngay 3"
            from sua_vung import vi_tri_sau_ngay
            k_ = int(m_ng.group(3))
            vi_tri = vi_tri_sau_ngay(nmv, k_)[0] - (0 if m_ng.group(1) == "sau" else 1)
            vi_tri = max(0, min(vi_tri, len(tuyen)))
        ra.append(dict(loai="them_vung", vung=v, so_ngay=nd, mac_dinh=n is None, vi_tri=vi_tri))
        them += nd
        dung.add(i_ve)
    if not ra:
        return [], cau
    return ra, ", ".join(v_ for i, v_ in enumerate(ve) if i not in dung)


def mo_ta(x, ten_ngay=lambda i: f"ngày {i + 1}"):
    if x["loai"] == "them_vung":
        ten = x.get("ten_vung") or x["vung"]
        vt = x.get("mo_ta_vi_tri") or ""
        return (f"Thêm {x['so_ngay']} ngày ở {ten}{vt}" + (" (chưa nói số ngày nên để 2 ngày)" if x.get("mac_dinh") else "")
                + (f" – không làm được: {x['loi']}" if x.get("loi") else ""))
    if x["loai"] == "bo":
        return f"Bỏ {x['ten']} ({ten_ngay(x['i_ngay'])})"
    if x["loai"] == "doi":
        return f"Đổi {x['ten']} ({ten_ngay(x['i_ngay'])}) sang điểm khác"
    if x["loai"] == "giu":
        return f"Giữ {x['ten']}" + (" (đã có trong lịch)" if x.get("da_co") else "")
    if x["loai"] == "them":
        return f"Thêm {x['ten']} (bộ lập lịch chọn ngày hợp giờ mở cửa và khu vực)"
    if x["loai"] == "nhom":
        return ("Bớt / không xếp " if x["muc"] == 0 else "Ưu tiên thêm ") + f"loại “{x['nhom']}”"
    if x["loai"] == "nhe_ngay":
        return f"{ten_ngay(x['i_ngay']).capitalize()} nhẹ hơn: bớt 1 điểm, đi chậm hơn"
    if x["loai"] == "nhip":
        return "Cả chuyến đi thong thả hơn (ít điểm / ngày)" if x["thong_tha"] else "Cả chuyến thêm điểm (dày hơn)"
    return str(x)

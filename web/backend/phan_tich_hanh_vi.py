# -*- coding: utf-8 -*-
"""
PHAN TICH HANH VI KHACH HANG cho trang quan tri (27/11/2026) - doc nhat ky AN DANH ung_dung/du_lieu_app/hanh_vi.db
(ghi_hanh_vi.py; chi phien DANG dong y ghi: phien.dong_y = 1 - rut lai dong y -> phien do bi bo khoi moi so lieu).

Chi tra SO LIEU GOP (dem, ty le, phan bo), khong tra du lieu tung phien. Cau nguoi dung go (tim kiem) chi hien khi it
nhat NGUONG_CAU phien khac nhau cung go -> mot cau rieng tu cua mot nguoi khong bao gio len trang quan tri.

Cac huong phan tich:
  kpi        phien, phien co lich, lich / phien, ty le tuong tac voi lich, ty le chot, sao TB, ty le quay lai,
             ty le yeu cau khong lap duoc vi ngan sach
  pheu       vao app -> neu nhu cau (tim / ke chuyen di) -> co lich -> chinh lich -> chot / danh gia
  theo_ngay  phien hoat dong + lich tao moi ngay
  gio_thu    ma tran 7 x 24 so thao tac (gio cao diem)
  vung       lich theo vung + ty le chot + so lan duoc chon tu ket qua tim
  ho_so      so ngay, so nguoi, ngan sach / nguoi / ngay, so thich, cach lap lich, muc chi tieu chon nhanh
  tim_kiem   ty le chon ket qua, vi tri duoc chon, MRR thuc te (1 / vi tri cua lan chon dau, 0 neu khong chon),
             cau tim pho bien, cau tim KHONG ai chon ket qua (nhu cau chua dap ung)
  hieu_cau   ty le nguoi dung sua cach app hieu cau + truong hay bi sua
  tro_ly     so cau hoi, ty le loi, cong cu hay dung
  sua_nhanh  so lan dung nut sua nhanh khi ngan sach khong du
"""
import datetime as dt
import json
import re
from collections import Counter, defaultdict

NGUONG_CAU = 2                     # cau tim chi hien khi >= 2 phien khac nhau cung go
HANG_LOAT = {"hien_lich_trinh", "hien_kham_pha"}       # su kien he thong ghi hang loat (khong phai thao tac)
NHU_CAU = {"tim_kham_pha", "nhap_cau", "chon_vung_tim", "luu", "tao_lich"}
TUONG_TAC = {"giu", "bo", "doi", "them", "sua_bang_cau", "sap_xep", "hoan_tac", "lap_lai_hom_nay", "lap_lai_du_bao",
             "ai_giup_gi", "sua_nhanh"}
CHOT = {"chot", "danh_gia"}
TEN_TRUONG = {"tuyen": "Nơi đến", "so_ngay": "Số ngày", "so_nguoi": "Số người", "ngan_sach_tong": "Ngân sách",
              "so_thich": "Sở thích", "khong_thich": "Không thích", "nhip": "Nhịp đi", "it_di_chuyen": "Ít di chuyển",
              "noi_di": "Nơi xuất phát", "hang_ks": "Hạng khách sạn"}
TEN_NGUON = {"kham_pha": "Trang Khám phá", "mot_cau": "Một câu / trợ lý AI", "yeu_thich": "Từ điểm yêu thích",
             "di_dau_gan": "Đi đâu gần nhà"}
TEN_MUC = {"tiet_kiem": "Tiết kiệm", "vua": "Vừa phải", "thoai_mai": "Thoải mái", "": "Tự nhập"}
TEN_SUA_NHANH = {"ngan_sach": "Tăng ngân sách", "so_ngay": "Bớt số ngày", "hang": "Hạ hạng khách sạn / ăn uống"}


def _chuan_cau(s):
    s = re.sub(r"\s+", " ", str(s or "").strip().lower())
    return s.strip(" .,!?;:")


def _thoi_diem(t):
    try:
        return dt.datetime.fromisoformat(str(t)[:19])
    except ValueError:
        return None


def _nhom(gia_tri, moc, nhan):
    """gia_tri -> nhan cua khoang [moc[i-1], moc[i]); None -> 'Chưa nêu'."""
    if gia_tri is None:
        return "Chưa nêu"
    for m, n in zip(moc, nhan):
        if gia_tri < m:
            return n
    return nhan[-1]


def _phan_bo(dem, thu_tu=None):
    ds = list(thu_tu) if thu_tu else [k for k, _ in dem.most_common()]
    return [dict(nhan=k, so=int(dem.get(k, 0))) for k in ds if dem.get(k, 0) or thu_tu]


def _ty_le(a, b):
    return round(a / b, 4) if b else None


def doc_su_kien(ket_noi, tu=None, den=None):
    """su kien cua phien DANG dong y trong [tu, den) (chuoi ISO, None = khong chan) -> list dict, sap theo thoi gian."""
    sql = ("SELECT s.ma_phien, s.t, s.loai, s.ma_lich, s.ten, s.vung, s.hang, s.du_lieu FROM su_kien s "
           "JOIN phien p ON p.ma_phien = s.ma_phien WHERE p.dong_y = 1")
    ts = ()
    if tu:
        sql += " AND s.t >= ?"
        ts += (tu,)
    if den:
        sql += " AND s.t < ?"
        ts += (den,)
    out = []
    for mp, t, loai, ml, ten, vung, hang, du in ket_noi.execute(sql + " ORDER BY s.t, s.id", ts):
        try:
            d = json.loads(du) if du else {}
        except ValueError:
            d = {}
        out.append(dict(phien=mp, t=t, tg=_thoi_diem(t), loai=loai, lich=ml, ten=ten, vung=vung, hang=hang, d=d))
    return out


def _vung_cua_phien(sk):
    """phien -> tap vung nguoi dung THAT SU chon / nhan lich (khong tinh ca danh sach ket qua tim)."""
    out = defaultdict(set)
    for x in sk:
        if x["loai"] in ("chon_vung_tim", "hien_lich_trinh", "lich_loi", "luu", "chot") and x["vung"]:
            out[x["phien"]].add(x["vung"])
        if x["loai"] in ("tao_lich", "lich_loi"):
            out[x["phien"]].update(x["d"].get("tuyen") or [])
    return out


def loc_vung(sk, vung):
    """chi giu su kien cua cac phien quan tam vung (chon tu ket qua tim / lap lich / nhan lich o vung do)."""
    if not vung:
        return sk
    vp = _vung_cua_phien(sk)
    return [x for x in sk if vung in vp.get(x["phien"], ())]


def _kpi_pheu(sk):
    """chi so chinh + pheu su dung cua mot tap su kien (dung cho ky nay va ky truoc)."""
    phien = sorted({x["phien"] for x in sk})
    theo_phien = defaultdict(list)
    for x in sk:
        theo_phien[x["phien"]].append(x)
    loai_phien = {p: {x["loai"] for x in ds} for p, ds in theo_phien.items()}

    # ---------------------------------------------------------------- lich (thanh cong) + vung chinh cua moi lich
    lich_vung = defaultdict(Counter)                       # (phien, ma_lich) -> Counter vung cac diem hien
    lich_ngay = {}
    for x in sk:
        if x["loai"] == "hien_lich_trinh":
            k = (x["phien"], x["lich"])
            if x["vung"]:
                lich_vung[k][x["vung"]] += 1
            lich_ngay.setdefault(k, x["tg"])
    lich_chot = {(x["phien"], x["lich"]) for x in sk if x["loai"] in CHOT}
    lich_loi = [x for x in sk if x["loai"] == "lich_loi"]
    yeu_cau = [x for x in sk if x["loai"] in ("tao_lich", "nhap_cau")]
    sao = [float(x["d"]["sao"]) for x in sk if x["loai"] == "danh_gia" and x["d"].get("sao") is not None]
    co_lich = {p for p, _ in lich_vung} | {p for p, _ in lich_ngay}
    tuong_tac = {p for p in co_lich if loai_phien[p] & TUONG_TAC}
    chot = {p for p in co_lich if loai_phien[p] & CHOT}
    quay_lai = {p for p, ds in theo_phien.items() if len({x["t"][:10] for x in ds}) >= 2}
    kpi = dict(phien=len(phien), phien_co_lich=len(co_lich), ty_le_co_lich=_ty_le(len(co_lich), len(phien)),
               lich=len(lich_ngay), lich_moi_phien=round(len(lich_ngay) / len(co_lich), 2) if co_lich else None,
               ty_le_tuong_tac=_ty_le(len(tuong_tac), len(co_lich)), ty_le_chot=_ty_le(len(chot), len(co_lich)),
               sao_tb=round(sum(sao) / len(sao), 2) if sao else None, so_danh_gia=len(sao),
               phien_quay_lai=len(quay_lai), ty_le_quay_lai=_ty_le(len(quay_lai), len(phien)),
               yeu_cau=len(yeu_cau), lich_loi=len(lich_loi), ty_le_lich_loi=_ty_le(len(lich_loi), len(yeu_cau)))

    # ---------------------------------------------------------------- pheu su dung
    buoc = [("Vào ứng dụng (phiên có thao tác)", set(phien)),
            ("Nêu nhu cầu: tìm nơi đi / kể chuyến đi", {p for p in phien if loai_phien[p] & NHU_CAU}),
            ("Nhận được lịch trình", co_lich),
            ("Chỉnh lịch (giữ, bỏ, đổi, thêm, sửa bằng câu …)", tuong_tac),
            ("Chốt hoặc đánh giá lịch", chot)]
    pheu, truoc = [], None
    for ten, tap in buoc:
        pheu.append(dict(buoc=ten, so=len(tap), ty_le_dau=_ty_le(len(tap), len(phien)),
                         ty_le_buoc=_ty_le(len(tap), truoc) if truoc is not None else None))
        truoc = len(tap)
    return dict(kpi=kpi, pheu=pheu, phien=phien, lich_vung=lich_vung, lich_ngay=lich_ngay, lich_chot=lich_chot,
                lich_loi=lich_loi, yeu_cau=yeu_cau)


CHUA_GHI = "chua_ghi"              # lich / goi y truoc khi nhat ky ghi phien ban mo hinh (truoc 01/12/2026)


def theo_mo_hinh(sk):
    """PHAN UNG CUA NGUOI DUNG THAT THEO PHIEN BAN MO HINH GOI Y (01/12/2026). Phien ban = ngay train mo hinh app, ghi kem
    hien_lich_trinh (bo lap lich chon diem bang mo hinh) va hien_di_tiep (🧭 Di tiep dau?).
      lich: so lich, so diem o lan hien DAU, so lan bo / doi diem, ty le bo + doi tren diem, ty le chot, sao TB;
      di_tiep (chi lan xep bang mo hinh): so lan goi y, so lan co chon, ty le chon, MRR thuc te (1 / hang cua lan chon
        DAU, 0 neu khong chon), ty le chon dung goi y so 1.
    du_du_lieu: >= NGUONG_NHAN_DINH lich hoac luot goi y. Day la so sanh TRUOC / SAU (khac thoi diem, khac nguoi dung),
    KHONG phai thu nghiem ngau nhien."""
    pb_lich, dau, diem_dau = {}, {}, defaultdict(set)
    for x in sk:
        if x["loai"] == "hien_lich_trinh":
            k = (x["phien"], x["lich"])
            if k not in dau:
                dau[k] = x["t"]
                pb_lich[k] = x["d"].get("mo_hinh") or CHUA_GHI
            if x["t"] == dau[k]:
                diem_dau[k].add(x["ten"])
    bo_doi, sao = Counter(), defaultdict(list)
    for x in sk:
        k = (x["phien"], x["lich"])
        if x["loai"] in ("bo", "doi") and k in pb_lich:
            bo_doi[k] += 1
        elif x["loai"] == "danh_gia" and x["d"].get("sao") is not None:
            sao[k].append(float(x["d"]["sao"]))
    chot = {(x["phien"], x["lich"]) for x in sk if x["loai"] in CHOT}
    hien = {x["d"]["ma_goi_y"]: x for x in sk if x["loai"] == "hien_di_tiep" and x["d"].get("ma_goi_y")}
    chon_dau = {}
    for x in sk:
        g = x["d"].get("ma_goi_y") if x["loai"] == "chon_di_tiep" else None
        if g in hien and g not in chon_dau:
            chon_dau[g] = int(x["hang"] or 0)
    pb_goi_y = {g: (x["d"].get("mo_hinh") or CHUA_GHI) for g, x in hien.items() if x["d"].get("nguon_xep") == "mo_hinh"}
    out = []
    for v in set(pb_lich.values()) | set(pb_goi_y.values()):
        ks = [k for k, vv in pb_lich.items() if vv == v]
        n_diem = sum(len(diem_dau[k]) for k in ks)
        n_bd = sum(bo_doi[k] for k in ks)
        s_ = [s for k in ks for s in sao[k]]
        gs = [g for g, vv in pb_goi_y.items() if vv == v]
        rr = [1 / chon_dau[g] if chon_dau.get(g, 0) > 0 else 0.0 for g in gs]
        co_chon = [g for g in gs if chon_dau.get(g, 0) > 0]
        out.append(dict(
            phien_ban=v, phien=len({k[0] for k in ks} | {hien[g]["phien"] for g in gs}),
            lich=len(ks), diem=n_diem, bo_doi=n_bd, ty_le_bo_doi=_ty_le(n_bd, n_diem),
            ty_le_lich_bo_doi=_ty_le(sum(bo_doi[k] > 0 for k in ks), len(ks)),
            ty_le_chot=_ty_le(sum(k in chot for k in ks), len(ks)),
            sao_tb=round(sum(s_) / len(s_), 2) if s_ else None, so_danh_gia=len(s_),
            goi_y=len(gs), goi_y_co_chon=len(co_chon), ty_le_chon_goi_y=_ty_le(len(co_chon), len(gs)),
            mrr_goi_y=round(sum(rr) / len(rr), 3) if rr else None,
            ty_le_chon_so_1=_ty_le(sum(chon_dau[g] == 1 for g in co_chon), len(co_chon)),
            du_du_lieu=len(ks) >= NGUONG_NHAN_DINH or len(gs) >= NGUONG_NHAN_DINH))
    # moi nhat truoc ("2026-12-01" > "2026-11-25"), "chua ghi" cuoi
    return sorted(out, key=lambda r: (r["phien_ban"] != CHUA_GHI, r["phien_ban"]), reverse=True)


def phan_tich(ket_noi, ngay=30, ten_vung=None, bay_gio=None, vung=None, mo_hinh=None):
    """ngay: so ngay gan nhat (0 = toan bo). ten_vung: {ma: ten}. bay_gio: datetime (kiem thu). vung: chi xet cac phien
    quan tam vung nay ("" / None = tat ca). Kem chi so KY TRUOC (cung so ngay, lien truoc) + NHAN DINH tu dong.
    mo_hinh: thong tin mo hinh app (mo_hinh_hanh_vi_toan_quoc.thong_tin_ban_app + ban may chu dang chay) -> out["mo_hinh"]."""
    ten_vung = ten_vung or {}
    bay_gio = bay_gio or dt.datetime.now()
    n_ngay = max(0, int(ngay or 0))
    bd = (bay_gio - dt.timedelta(days=n_ngay - 1)).replace(hour=0, minute=0, second=0, microsecond=0) \
        if n_ngay > 0 else None                          # "7 ngay" = hom nay + 6 ngay truoc (khop truc bieu do)
    tu = bd.isoformat(timespec="seconds") if bd else None
    sk = loc_vung(doc_su_kien(ket_noi, tu), vung)
    kp = _kpi_pheu(sk)
    kpi, pheu = kp["kpi"], kp["pheu"]
    lich_vung, lich_ngay, lich_chot, lich_loi, yeu_cau = (kp["lich_vung"], kp["lich_ngay"], kp["lich_chot"],
                                                          kp["lich_loi"], kp["yeu_cau"])
    kpi_truoc = None
    if bd:
        tu_truoc = (bd - dt.timedelta(days=n_ngay)).isoformat(timespec="seconds")
        kpi_truoc = _kpi_pheu(loc_vung(doc_su_kien(ket_noi, tu_truoc, tu), vung))["kpi"]

    # ---------------------------------------------------------------- theo ngay
    ngay_dau = (bay_gio - dt.timedelta(days=n_ngay - 1)).date() if tu else \
        (min(x["tg"] for x in sk if x["tg"]).date() if sk else bay_gio.date())
    ngay_dau = max(ngay_dau, bay_gio.date() - dt.timedelta(days=179))        # toi da ~6 thang tren bieu do
    phien_ngay, lich_moi_ngay = defaultdict(set), Counter()
    for x in sk:
        if x["tg"]:
            phien_ngay[x["tg"].date()].add(x["phien"])
    for tg in lich_ngay.values():
        if tg:
            lich_moi_ngay[tg.date()] += 1
    theo_ngay = []
    d0 = ngay_dau
    while d0 <= bay_gio.date():
        theo_ngay.append(dict(ngay=d0.isoformat(), phien=len(phien_ngay.get(d0, ())), lich=lich_moi_ngay.get(d0, 0)))
        d0 += dt.timedelta(days=1)

    # ---------------------------------------------------------------- gio x thu (thao tac nguoi dung)
    gio_thu = [[0] * 24 for _ in range(7)]
    da_dem_chot = set()
    for x in sk:
        if not x["tg"] or x["loai"] in HANG_LOAT:
            continue
        if x["loai"] == "chot":                            # chot ghi 1 dong / diem -> dem 1 lan / lich
            k = (x["phien"], x["lich"])
            if k in da_dem_chot:
                continue
            da_dem_chot.add(k)
        gio_thu[x["tg"].weekday()][x["tg"].hour] += 1
    o_ = sorted(((gio_thu[t][g], t, g) for t in range(7) for g in range(24)), reverse=True)
    cao_diem = [dict(thu=t, gio=g, so=n) for n, t, g in o_[:3] if n > 0]

    # ---------------------------------------------------------------- vung
    chon_tim = Counter(x["vung"] for x in sk if x["loai"] == "chon_vung_tim" and x["vung"])
    v_lich, v_chot = Counter(), Counter()
    for k, c in lich_vung.items():
        v = c.most_common(1)[0][0]
        v_lich[v] += 1
        v_chot[v] += k in lich_chot
    loi_vung = Counter(x["vung"] or (x["d"].get("tuyen") or [None])[0] for x in lich_loi)
    ds_vung = [dict(ma=v, ten=ten_vung.get(v, v), lich=v_lich[v], chot=v_chot[v], ty_le_chot=_ty_le(v_chot[v], v_lich[v]),
                    chon_tim=chon_tim.get(v, 0), khong_du_ngan_sach=loi_vung.get(v, 0))
               for v in sorted(set(v_lich) | set(chon_tim) | {v for v in loi_vung if v},
                               key=lambda v: (-v_lich[v], -chon_tim.get(v, 0), -loi_vung.get(v, 0), v))][:15]

    # ---------------------------------------------------------------- ho so chuyen di (moi yeu cau lap lich)
    so_ngay, so_nguoi, ns, so_thich, nguon, muc = Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
    for x in yeu_cau:
        d = x["d"]
        n, m, tien = d.get("so_ngay"), d.get("so_nguoi"), d.get("ngan_sach")
        so_ngay[_nhom(n, [2, 3, 4, 5], ["1 ngày", "2 ngày", "3 ngày", "4 ngày", "5 ngày trở lên"])] += 1
        so_nguoi[_nhom(m, [2, 3, 5], ["1 người", "2 người", "3–4 người", "5 người trở lên"])] += 1
        mn = tien / (max(1, int(m or 1)) * max(1, int(n or 1))) if tien and (m or n) else None
        ns[_nhom(mn, [500e3, 1e6, 2e6], ["< 500 nghìn", "500 nghìn – 1 triệu", "1 – 2 triệu", "≥ 2 triệu"])] += 1
        for s in d.get("so_thich") or []:
            so_thich[s] += 1
        nguon[TEN_NGUON.get(d.get("nguon") or ("mot_cau" if x["loai"] == "nhap_cau" else ""), d.get("nguon") or "Khác")] += 1
        if x["loai"] == "tao_lich" and d.get("nguon", "kham_pha") == "kham_pha":
            muc[TEN_MUC.get(d.get("muc") or "", "Tự nhập")] += 1
    for x in sk:                                            # trang chinh: bam muc chi tieu goi y khi cau chua neu tien
        if x["loai"] == "chon_muc" and x["d"].get("muc") in TEN_MUC:
            muc[TEN_MUC[x["d"]["muc"]]] += 1
    for x in sk:                                            # so thich nguoi dung sua tren chip "Ung dung hieu la"
        if x["loai"] == "sua_hieu_cau":
            for s in (x["d"].get("nguoi_sua") or {}).get("so_thich") or []:
                so_thich[s] += 1
    ho_so = dict(
        so_ngay=_phan_bo(so_ngay, ["1 ngày", "2 ngày", "3 ngày", "4 ngày", "5 ngày trở lên", "Chưa nêu"]),
        so_nguoi=_phan_bo(so_nguoi, ["1 người", "2 người", "3–4 người", "5 người trở lên", "Chưa nêu"]),
        ngan_sach_nguoi_ngay=_phan_bo(ns, ["< 500 nghìn", "500 nghìn – 1 triệu", "1 – 2 triệu", "≥ 2 triệu", "Chưa nêu"]),
        so_thich=_phan_bo(so_thich)[:10], nguon=_phan_bo(nguon), muc_chi_tieu=_phan_bo(muc))

    # ---------------------------------------------------------------- tim kiem (mo-dun 2 khi dung that)
    tim = [x for x in sk if x["loai"] == "tim_kham_pha"]
    chon = [x for x in sk if x["loai"] == "chon_vung_tim" and x["d"].get("nguon", "tim") in ("tim", "mua_bao")]
    co_chon, rr, vi_tri = 0, [], Counter()
    cau_phien, cau_khong_chon = defaultdict(set), defaultdict(set)
    for x in tim:
        c = _chuan_cau(x["d"].get("cau"))
        cs = [y for y in chon if y["phien"] == x["phien"] and _chuan_cau(y["d"].get("cau")) == c and y["t"] >= x["t"]]
        if c:
            cau_phien[c].add(x["phien"])
        if cs:
            co_chon += 1
            h = int(cs[0]["hang"] or 0)
            rr.append(1 / h if h > 0 else 0)
        else:
            rr.append(0.0)
            if c:
                cau_khong_chon[c].add(x["phien"])
    for y in chon:
        h = int(y["hang"] or 0)
        vi_tri[_nhom(h, [2, 3, 4, 7], ["Vị trí 1", "Vị trí 2", "Vị trí 3", "Vị trí 4–6", "Vị trí 7 trở xuống"])] += 1
    tim_kiem = dict(
        so_tim=len(tim), so_co_chon=co_chon, ty_le_chon=_ty_le(co_chon, len(tim)),
        mrr=round(sum(rr) / len(rr), 3) if rr else None,
        vi_tri=_phan_bo(vi_tri, ["Vị trí 1", "Vị trí 2", "Vị trí 3", "Vị trí 4–6", "Vị trí 7 trở xuống"]),
        cau_pho_bien=[dict(cau=c, so_phien=len(p)) for c, p in sorted(cau_phien.items(), key=lambda z: -len(z[1]))
                      if len(p) >= NGUONG_CAU][:10],
        cau_khong_chon=[dict(cau=c, so_phien=len(p)) for c, p in sorted(cau_khong_chon.items(), key=lambda z: -len(z[1]))
                        if len(p) >= NGUONG_CAU][:10],
        nguong_cau=NGUONG_CAU)

    # ---------------------------------------------------------------- hieu cau
    so_cau = sum(x["loai"] == "nhap_cau" for x in sk)
    sua = [x for x in sk if x["loai"] == "sua_hieu_cau"]
    truong = Counter()
    for x in sua:
        may, nguoi = x["d"].get("may_hieu") or {}, x["d"].get("nguoi_sua") or {}
        for k, v in nguoi.items():
            if k in TEN_TRUONG and may.get(k) != v:
                truong[TEN_TRUONG[k]] += 1
    hieu_cau = dict(so_cau=so_cau, so_sua=len(sua), ty_le_sua=_ty_le(len(sua), so_cau), truong=_phan_bo(truong),
                    so_sua_bang_cau=sum(x["loai"] == "sua_bang_cau" for x in sk))

    # ---------------------------------------------------------------- tro ly AI + sua nhanh
    hoi = [x for x in sk if x["loai"] == "hoi_tro_ly"]
    cc = Counter(c for x in hoi for c in set(x["d"].get("cong_cu") or []))
    tro_ly = dict(so_hoi=len(hoi), so_phien=len({x["phien"] for x in hoi}), so_loi=sum(bool(x["d"].get("loi")) for x in hoi),
                  khong_cong_cu=sum(not x["d"].get("cong_cu") for x in hoi), cong_cu=_phan_bo(cc)[:10])
    sn = Counter(TEN_SUA_NHANH.get(x["d"].get("kieu"), x["d"].get("kieu") or "Khác") for x in sk if x["loai"] == "sua_nhanh")
    sua_nhanh = dict(so=sum(sn.values()), theo_loai=_phan_bo(sn), lich_loi=len(lich_loi))
    out = dict(khoang=dict(ngay=n_ngay, tu=tu[:10] if tu else (theo_ngay[0]["ngay"] if theo_ngay else None),
                           den=bay_gio.date().isoformat(), vung=vung or "", ten_vung=ten_vung.get(vung, vung) if vung else ""),
               kpi=kpi, kpi_truoc=kpi_truoc, pheu=pheu, theo_ngay=theo_ngay, gio_thu=gio_thu, cao_diem=cao_diem,
               vung=ds_vung, ho_so=ho_so, tim_kiem=tim_kiem, hieu_cau=hieu_cau, tro_ly=tro_ly, sua_nhanh=sua_nhanh,
               mo_hinh=dict(thong_tin=mo_hinh or {}, theo_phien_ban=theo_mo_hinh(sk)))
    out["nhan_dinh"] = nhan_dinh(out)
    return out


THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
NGUONG_NHAN_DINH = 5            # can >= 5 phien / yeu cau / luot moi rut ra nhan dinh (tranh ket luan tu 1-2 lan)


def _pt(x):
    return f"{round(x * 100)} %"


def _ngay_vn(s):
    """'2026-12-01' -> '01/12/2026' (khac dinh dang -> giu nguyen)."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else str(s)


def nhan_dinh(r):
    """NHAN DINH TU DONG bang loi (luat don gian, co nguong toi thieu) -> list dict(muc: canh | tot | tt, chu, den: the
    quan tri lien quan | None). Can chu y dung truoc, toi da 7 dong."""
    k, kt_, out = r["kpi"], r.get("kpi_truoc"), []
    n_ngay = r["khoang"]["ngay"]
    if kt_ and kt_["phien"] >= NGUONG_NHAN_DINH and k["phien"]:
        d = (k["phien"] - kt_["phien"]) / kt_["phien"]
        if abs(d) >= 0.3:
            out.append(dict(muc="tot" if d > 0 else "canh", den=None,
                            chu=f"Số phiên hoạt động {'tăng' if d > 0 else 'giảm'} {_pt(abs(d))} so với {n_ngay} ngày "
                                f"trước đó ({kt_['phien']} → {k['phien']})."))
    if k["yeu_cau"] >= NGUONG_NHAN_DINH and (k["ty_le_lich_loi"] or 0) >= 0.1:
        v_ = max(r["vung"], key=lambda v: v.get("khong_du_ngan_sach", 0), default=None)
        o_vung = f", nhiều nhất ở {v_['ten']} ({v_['khong_du_ngan_sach']} lần)" if v_ and v_.get("khong_du_ngan_sach") else ""
        out.append(dict(muc="canh", den="chi_phi",
                        chu=f"{_pt(k['ty_le_lich_loi'])} yêu cầu lập lịch không đủ ngân sách{o_vung}; người dùng bấm sửa "
                            f"nhanh {r['sua_nhanh']['so']} lần. Nên kiểm tra chi phí lưu trú / ăn uống của vùng."))
    ung = [(r["pheu"][i]["ty_le_buoc"], i) for i in range(1, len(r["pheu"]))
           if r["pheu"][i]["ty_le_buoc"] is not None and r["pheu"][i - 1]["so"] >= NGUONG_NHAN_DINH]
    if ung:
        tl, i = min(ung)
        if tl < 0.8:
            out.append(dict(muc="canh" if tl < 0.5 else "tt", den=None,
                            chu=f"Phễu rơi nhiều nhất ở bước “{r['pheu'][i - 1]['buoc']}” → “{r['pheu'][i]['buoc']}”: "
                                f"chỉ {_pt(tl)} đi tiếp."))
    tk = r["tim_kiem"]
    if tk["so_tim"] >= NGUONG_NHAN_DINH and tk["ty_le_chon"] is not None:
        if tk["ty_le_chon"] < 0.5:
            out.append(dict(muc="canh", den=None, chu=f"Chỉ {_pt(tk['ty_le_chon'])} lượt tìm nơi đi bằng câu có chọn một "
                                                     f"kết quả – kết quả tìm có thể chưa hợp nhu cầu."))
        elif (tk["mrr"] or 0) >= 0.5:
            out.append(dict(muc="tot", den=None, chu=f"Người dùng thường chọn kết quả tìm ở 1–2 vị trí đầu (MRR thực tế "
                                                    f"{str(tk['mrr']).replace('.', ',')}): mô-đun so khớp câu xếp hạng tốt."))
    if tk["cau_khong_chon"]:
        cau = ", ".join(f"“{x['cau']}”" for x in tk["cau_khong_chon"][:3])
        out.append(dict(muc="canh", den="dia_diem", chu=f"Câu tìm không ai chọn kết quả: {cau} – nên bổ sung / sửa mô tả "
                                                       f"địa điểm liên quan."))
    if k["ty_le_chot"] is not None and k["phien_co_lich"] >= NGUONG_NHAN_DINH:
        thap = [v for v in r["vung"] if v["lich"] >= NGUONG_NHAN_DINH and v["ty_le_chot"] is not None
                and v["ty_le_chot"] <= k["ty_le_chot"] / 2]
        if thap:
            v = min(thap, key=lambda v: v["ty_le_chot"])
            out.append(dict(muc="canh", den="chat_luong",
                            chu=f"Lịch ở {v['ten']} ít được chốt ({_pt(v['ty_le_chot'])} so với {_pt(k['ty_le_chot'])} "
                                f"chung) – xem điểm hay bị bỏ / đổi của vùng."))
    hc = r["hieu_cau"]
    if hc["so_cau"] >= NGUONG_NHAN_DINH and (hc["ty_le_sua"] or 0) >= 0.2 and hc["truong"]:
        out.append(dict(muc="canh", den=None, chu=f"{_pt(hc['ty_le_sua'])} câu kể chuyến đi phải sửa cách app hiểu; hay "
                                                 f"sai nhất phần “{hc['truong'][0]['nhan']}”."))
    tl_ = r["tro_ly"]
    if tl_["so_hoi"] >= NGUONG_NHAN_DINH and tl_["so_loi"] / tl_["so_hoi"] >= 0.1:
        out.append(dict(muc="canh", den=None, chu=f"{_pt(tl_['so_loi'] / tl_['so_hoi'])} câu hỏi trợ lý AI bị lỗi (hết hạn "
                                                 f"mức hoặc mất kết nối dịch vụ mô hình)."))
    muc = r["ho_so"]["muc_chi_tieu"]
    n_muc = sum(x["so"] for x in muc)
    if n_muc >= NGUONG_NHAN_DINH:
        chon = sum(x["so"] for x in muc if x["nhan"] != "Tự nhập")
        out.append(dict(muc="tt", den=None, chu=f"{_pt(chon / n_muc)} lần lập lịch dùng mức chi tiêu chọn nhanh thay vì tự "
                                               f"nhập ngân sách."))
    if k["phien"] >= NGUONG_NHAN_DINH and (k["ty_le_quay_lai"] or 0) >= 0.2:
        out.append(dict(muc="tot", den=None, chu=f"{_pt(k['ty_le_quay_lai'])} phiên quay lại dùng ứng dụng ở ngày khác."))
    pb = [x for x in (r.get("mo_hinh") or {}).get("theo_phien_ban", []) if x["phien_ban"] != CHUA_GHI
          and x["lich"] >= NGUONG_NHAN_DINH and x["ty_le_bo_doi"] is not None]
    if len(pb) >= 2:                                        # 2 phien ban moi nhat cung du du lieu: so ty le bo / doi diem
        m, c_ = pb[0], pb[1]
        d = m["ty_le_bo_doi"] - c_["ty_le_bo_doi"]
        out.append(dict(muc="canh" if d >= 0.05 else "tot" if d <= -0.05 else "tt", den=None,
                        chu=f"Mô hình gợi ý bản {_ngay_vn(m['phien_ban'])}: người dùng bỏ / đổi {_pt(m['ty_le_bo_doi'])} số "
                            f"điểm, so với {_pt(c_['ty_le_bo_doi'])} ở bản {_ngay_vn(c_['phien_ban'])} (so sánh trước / sau, "
                            f"chưa phải thử nghiệm ngẫu nhiên)."))
    if r["cao_diem"] and k["phien"] >= NGUONG_NHAN_DINH:
        c = r["cao_diem"][0]
        out.append(dict(muc="tt", den="thong_bao", chu=f"Khung giờ đông nhất: {THU[c['thu']]} {c['gio']}h–{c['gio'] + 1}h "
                                                       f"– thời điểm hợp để đăng thông báo."))
    thu_tu = {"canh": 0, "tot": 1, "tt": 2}
    return sorted(out, key=lambda x: thu_tu[x["muc"]])[:7]


TEN_KPI = dict(phien="Phiên hoạt động", phien_co_lich="Phiên nhận được lịch", ty_le_co_lich="Tỷ lệ phiên có lịch",
               lich="Lịch trình đã tạo", lich_moi_phien="Lịch / phiên có lịch", ty_le_tuong_tac="Tỷ lệ chỉnh lịch",
               ty_le_chot="Tỷ lệ chốt / đánh giá", sao_tb="Sao trung bình", so_danh_gia="Số đánh giá",
               phien_quay_lai="Phiên quay lại", ty_le_quay_lai="Tỷ lệ quay lại", yeu_cau="Yêu cầu lập lịch",
               lich_loi="Yêu cầu không đủ ngân sách", ty_le_lich_loi="Tỷ lệ không đủ ngân sách")


def bang_phang(r):
    """ket qua phan_tich -> dong CSV (phan, chi_so, gia_tri, ky_truoc) cho nut tai bao cao."""
    rows = []

    def them(phan, chi_so, gia_tri, ky_truoc=""):
        rows.append(dict(phan=phan, chi_so=chi_so, gia_tri="" if gia_tri is None else gia_tri,
                         ky_truoc="" if ky_truoc is None else ky_truoc))
    kh = r["khoang"]
    them("Khoảng", "Từ ngày", kh["tu"])
    them("Khoảng", "Đến ngày", kh["den"])
    them("Khoảng", "Vùng", kh["ten_vung"] or "Tất cả")
    for k, ten in TEN_KPI.items():
        them("Chỉ số", ten, r["kpi"].get(k), (r.get("kpi_truoc") or {}).get(k, ""))
    for b in r["pheu"]:
        them("Phễu", b["buoc"], b["so"])
    for x in r["theo_ngay"]:
        them("Theo ngày – phiên", x["ngay"], x["phien"])
        them("Theo ngày – lịch", x["ngay"], x["lich"])
    for v in r["vung"]:
        for k, ten in (("lich", "lịch"), ("chot", "chốt"), ("chon_tim", "chọn từ kết quả tìm"),
                       ("khong_du_ngan_sach", "không đủ ngân sách")):
            them("Vùng", f"{v['ten']} – {ten}", v[k])
    for k, ten in (("so_ngay", "Số ngày"), ("so_nguoi", "Số người"), ("ngan_sach_nguoi_ngay", "Ngân sách / người / ngày"),
                   ("so_thich", "Sở thích"), ("nguon", "Cách lập lịch"), ("muc_chi_tieu", "Mức chi tiêu")):
        for x in r["ho_so"][k]:
            them(f"Hồ sơ – {ten}", x["nhan"], x["so"])
    tk = r["tim_kiem"]
    for k, ten in (("so_tim", "Lượt tìm"), ("so_co_chon", "Lượt có chọn kết quả"), ("ty_le_chon", "Tỷ lệ chọn"),
                   ("mrr", "MRR thực tế")):
        them("Tìm kiếm", ten, tk[k])
    for x in tk["vi_tri"]:
        them("Tìm kiếm – vị trí được chọn", x["nhan"], x["so"])
    for x in tk["cau_pho_bien"]:
        them("Tìm kiếm – câu phổ biến", x["cau"], x["so_phien"])
    for x in tk["cau_khong_chon"]:
        them("Tìm kiếm – câu không ai chọn", x["cau"], x["so_phien"])
    hc = r["hieu_cau"]
    them("Hiểu câu", "Câu kể chuyến đi", hc["so_cau"])
    them("Hiểu câu", "Tỷ lệ phải sửa", hc["ty_le_sua"])
    for x in hc["truong"]:
        them("Hiểu câu – phần bị sửa", x["nhan"], x["so"])
    tl = r["tro_ly"]
    them("Trợ lý AI", "Câu hỏi", tl["so_hoi"])
    them("Trợ lý AI", "Lỗi", tl["so_loi"])
    for x in tl["cong_cu"]:
        them("Trợ lý AI – công cụ", x["nhan"], x["so"])
    for x in r["sua_nhanh"]["theo_loai"]:
        them("Sửa nhanh", x["nhan"], x["so"])
    for x in (r.get("mo_hinh") or {}).get("theo_phien_ban", []):
        ten = "Trước khi ghi phiên bản" if x["phien_ban"] == CHUA_GHI else f"Bản {_ngay_vn(x['phien_ban'])}"
        for k, nhan in (("lich", "lịch"), ("diem", "điểm (lần hiện đầu)"), ("ty_le_bo_doi", "tỷ lệ bỏ / đổi điểm"),
                        ("ty_le_chot", "tỷ lệ chốt"), ("sao_tb", "sao TB"), ("goi_y", "lượt gợi ý Đi tiếp đâu"),
                        ("ty_le_chon_goi_y", "tỷ lệ chọn gợi ý"), ("mrr_goi_y", "MRR gợi ý")):
            them("Mô hình gợi ý", f"{ten} – {nhan}", x[k])
    for x in r["nhan_dinh"]:
        them("Nhận định", {"canh": "Cần chú ý", "tot": "Tích cực", "tt": "Thông tin"}[x["muc"]], x["chu"])
    return rows

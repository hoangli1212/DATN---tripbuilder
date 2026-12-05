# -*- coding: utf-8 -*-
"""
THOI DIEM DI + DI DAU GAN NHA (23/11/2026; tham khao Google Travel "best time to visit", Google Flights / Kayak Explore).

1) thang_nen_di(dv, vung): 12 thang cua 1 vung - KHI HAU THAT (khi_hau_thang.csv: Open-Meteo / ERA5 2015-2024, cung du
   lieu bo lap lich dung): luong mua TB, ty le ngay mua to, trua nong ~bao nhieu do, bien (vung co >= 2 bai bien) + NGAY LE
   CHINH THUC (thu vien holidays) cua lan toi cua thang do. Muc moi thang theo CUNG cach nhin cua app (results/
   xep_tang_khi_hau.md: chi MUA BAO / BIEN DONG moi la "khong hop"; mua mua thuong la mua rao -> "luu y", khong day xuong):
     khong_hop: mua bao mien Trung (T9-12) hoac bien dong (vung bien)
     luu_y    : mua lon nhieu ngay, mua mua, nang nong (>= 10 % so ngay), bien lanh / mua rao (vung bien)
     hop      : con lai;  chua_ro: vung chua co du lieu khi hau
2) di_dau_gan(dv, tu, ...): vung di NGAN NGAY tu noi o (vung cua app hoac tinh / thanh -> vung gan nhat): thoi gian + phuong
   tien + tien di lai khu hoi (lap_lich_vn.di_chuyen_lien_tinh - cung uoc luong voi lich), o + an (uoc_tinh), ve (diem noi
   tieng nhat: 3 diem / ngay), muc thoi tiet thang di; du bao that cho cac vung dau danh sach neu ngay di trong tam du bao.
   TAT CA LA UOC LUONG (ghi ro tren giao dien), chua gom taxi trong vung.
"""
import datetime as dt
import math
import re

MUC_THU_TU = {"hop": 0, "luu_y": 1, "chua_ro": 1, "khong_hop": 2}
LE_DONG_KHACH = ("Tết Nguyên Đán", "Ngày Chiến thắng", "Ngày Quốc tế Lao động", "Quốc khánh")
THANG_HE = (6, 7, 8)


def _ten_le(t):
    """gop ten ngay le cua thu vien holidays -> ten ngan; ngay hoan doi nghi -> None."""
    t = re.sub(r"\s*\(nghỉ bù\)", "", str(t)).strip()
    if t.startswith("Ngày nghỉ"):
        return None
    if "Tết Nguyên Đán" in t or t == "29 Tết":
        return "Tết Nguyên Đán"
    return t


def le_thang(thang, hom_nay=None):
    """ngay le chinh thuc cua LAN TOI cua thang (thang da qua trong nam -> nam sau) -> (nam, [ten], so_ngay_nghi)."""
    from lap_lich_vn import ngay_le_vn
    hn = hom_nay or dt.date.today()
    nam = hn.year if thang >= hn.month else hn.year + 1
    ngay = [(d, t) for d, t in ngay_le_vn(nam).items() if d.month == thang]
    ten = []
    for _, t in sorted(ngay):
        x = _ten_le(t)
        if x and x not in ten:
            ten.append(x)
    return nam, ten, len(ngay)


def muc_thang(dv, vung, thang):
    """-> dict(muc, ly_do [codes + chu]) cho 1 vung, 1 thang."""
    b = dv.b
    kh = b.khi_hau(vung, thang)
    if kh is None:
        return dict(muc="chua_ro", ma_ly_do=[], ly_do=["chưa có dữ liệu khí hậu"], kh=None)
    dg = b.danh_gia_thang(vung, thang)
    nong = b.nang_nong(vung, thang)
    ma, chu = [], []
    if dg["bao"]:
        ma.append("bao"), chu.append("mùa mưa bão")
    elif dg["mua"]:
        ma.append("mua_lon"), chu.append(f"~{kh['p_mua']:.0%} số ngày mưa to")
    elif dg["mua_mua"]:
        ma.append("mua_rao"), chu.append("mùa mưa, chủ yếu mưa rào")
    if dg["bien"] == "dong":
        ma.append("bien_dong"), chu.append("biển động, không hợp tắm biển")
    elif dg["bien"] == "lanh":
        ma.append("bien_lanh"), chu.append(f"nước biển lạnh (trưa ~{kh['tmax']:.0f}°C)")
    elif dg["bien"] == "tot":
        ma.append("bien_tot"), chu.append("hợp tắm biển")
    if nong:
        ma.append("nang_nong"), chu.append("hay nắng nóng")
    if math.isfinite(kh["tmax"]) and kh["tmax"] < 18:
        ma.append("lanh"), chu.append(f"lạnh (trưa ~{kh['tmax']:.0f}°C)")
    if dg["bao"] or dg["bien"] == "dong":
        muc = "khong_hop"
    elif dg["mua"] or dg["mua_mua"] or nong or dg["bien"] in ("lanh", "mua"):
        muc = "luu_y"
    else:
        muc = "hop"
    return dict(muc=muc, ma_ly_do=ma, ly_do=chu, kh=kh)


def thang_nen_di(dv, vung, hom_nay=None):
    b = dv.b
    if vung not in b.cp.index:
        raise ValueError("Không có vùng này")
    out = []
    for m in range(1, 13):
        x = muc_thang(dv, vung, m)
        nam, le, so_ngay_le = le_thang(m, hom_nay)
        kh = x.pop("kh")
        out.append(dict(thang=m, muc=x["muc"], ma_ly_do=x["ma_ly_do"], ly_do=x["ly_do"],
                        mua_mm=round(kh["mua_tb_mm"]) if kh else None,
                        p_mua=round(kh["p_mua"], 3) if kh else None,
                        tmax=round(kh["tmax"], 1) if kh and math.isfinite(kh["tmax"]) else None,
                        nam_le=nam, le=le, so_ngay_le=so_ngay_le,
                        dong_khach=any(t in LE_DONG_KHACH for t in le) or m in THANG_HE))
    tot = [x["thang"] for x in out if x["muc"] == "hop"]
    return dict(vung=vung, ten_vung=dv.vung.get(vung, vung), thang=out, thang_hop=tot,
                nguon="Khí hậu: Open-Meteo / ERA5 trung bình 2015–2024 · Ngày lễ: thư viện holidays (lịch nghỉ chính thức)")


# ================================================================================ di dau gan nha
def _thu_bay_toi(hn):
    d = (5 - hn.weekday()) % 7
    return hn + dt.timedelta(days=d or 7)


def _noi_di(dv, tu):
    """-> (ma vung goc, ten hien thi noi di, ghi chu) ; tu = ma vung | 'tinh:<ma>' | ten vung / tinh (co dau / khong dau)."""
    b = dv.b
    tu = str(tu or "").strip()
    if tu in b.cp.index:
        return tu, dv.vung.get(tu, tu), None
    r = dv.tinh_theo_ma(tu) if tu.startswith("tinh:") else None
    if r is None and tu:
        from tim_kiem_cau import bo_dau
        q = bo_dau(tu).replace(" ", "")
        for ma, ten in dv.vung.items():
            if q and q in (bo_dau(ten).replace(" ", ""), ma.replace("_", "")):
                return ma, ten, None
        r = next((x for x in dv._tinh_thanh()[0] if q in (bo_dau(str(x.get("ten"))).replace(" ", ""),
                                                          bo_dau(str(x.get("ten_ngan"))).replace(" ", ""))), None)
    if r is None or r.get("vung_gan") not in b.cp.index:
        raise ValueError("Không nhận ra nơi đi – chọn một tỉnh / thành hoặc vùng trong danh sách")
    ten_tinh = r.get("ten_ngan") or r.get("ten")
    return r["vung_gan"], ten_tinh, (f"Tính đường đi từ khu {dv.vung.get(r['vung_gan'])} (gần {ten_tinh} nhất, ~"
                                     f"{float(r.get('km_vung') or 0):.0f} km)")


def _ve_uoc(b, v, so_ngay, so_nguoi):
    """tien ve uoc luong: 3 diem NOI TIENG nhat (so_tour) moi ngay x so nguoi (gia nguoi Viet)."""
    ds = sorted(b.dia_diem_vung(v), key=lambda k: -float(b.so_tour[k]))[:3 * so_ngay]
    return sum(float(b.gia_1(k, "viet") or 0) for k in ds) * so_nguoi


def _trieu(x):
    t = math.ceil(x / 500_000) * 0.5
    return (f"{t:.1f}".rstrip("0").rstrip(".")).replace(".", ",")


def di_dau_gan(dv, tu, so_ngay=2, so_nguoi=2, ngan_sach=None, ngay_bd=None, gio_toi_da=None, n=8, hom_nay=None,
               du_bao=True):
    from lap_lich_vn import di_chuyen_lien_tinh
    b = dv.b
    goc, ten_di, ghi_chu = _noi_di(dv, tu)
    so_ngay, so_nguoi = max(1, min(int(so_ngay or 2), 7)), max(1, min(int(so_nguoi or 2), 10))
    hn = hom_nay or dt.date.today()
    bd = dt.date.fromisoformat(ngay_bd) if ngay_bd else _thu_bay_toi(hn)
    gio_toi_da = float(gio_toi_da) if gio_toi_da else {1: 3.0, 2: 5.0, 3: 7.0}.get(so_ngay, 10.0)
    ds = []
    for v in b.cp.index:
        if v == goc:
            continue
        di = di_chuyen_lien_tinh(b, goc, v, so_nguoi)
        gio = di["phut"] / 60
        if gio > gio_toi_da:
            continue
        ve_ = di_chuyen_lien_tinh(b, v, goc, so_nguoi)
        o_an = dv.uoc_tinh([v], so_ngay, so_nguoi, 0)["o_an"]
        ve = _ve_uoc(b, v, so_ngay, so_nguoi)
        tong = o_an + di["tien"] + ve_["tien"] + ve
        m = muc_thang(dv, v, bd.month)
        m.pop("kh", None)
        the = dv.the_vung(v, [])
        ds.append(dict(ma=v, ten=dv.vung.get(v, v), anh=the.get("anh"), phuong_tien=di["phuong_tien"], km=di.get("km"),
                       gio=round(gio, 1), di_lai=round(di["tien"] + ve_["tien"]), o_an=round(o_an), ve=round(ve),
                       tong=round(tong), muc=m["muc"], ma_ly_do=m["ma_ly_do"], ly_do=m["ly_do"],
                       vuot_ngan_sach=bool(ngan_sach) and tong > float(ngan_sach),
                       co_nguon=bool(di.get("co_nguon")),
                       cau=f"Đi {dv.vung.get(v, v)} {so_ngay} ngày {so_nguoi} người "
                           f"{_trieu(float(ngan_sach) if ngan_sach else tong)} triệu từ {ten_di}"))
    ds.sort(key=lambda x: (MUC_THU_TU[x["muc"]], x["vuot_ngan_sach"], x["gio"], x["tong"]))
    ds = ds[:n]
    if du_bao and 0 <= (bd - hn).days <= 10:
        import thoi_tiet
        for x in ds[:6]:
            try:
                t = thoi_tiet.ngay_du_bao(x["ma"], bd.isoformat())
            except Exception:                                       # noqa: BLE001 - mat mang / thieu khoa
                t = None
            if t and t.get("tmax") is not None:
                x["du_bao"] = dict(mo_ta=t.get("mo_ta"), tmin=t.get("tmin"), tmax=t.get("tmax"), p_mua=t.get("p_mua"))
    return dict(tu=goc, ten_di=ten_di, ghi_chu=ghi_chu, ngay_bd=bd.isoformat(), so_ngay=so_ngay, so_nguoi=so_nguoi,
                gio_toi_da=gio_toi_da, ngan_sach=float(ngan_sach) if ngan_sach else None, ds=ds,
                luu_y="Ước lượng: đi lại khứ hồi theo quãng đường, ở + ăn theo mức vùng, vé 3 điểm nổi tiếng mỗi ngày; "
                      "chưa gồm taxi trong vùng.")


# ================================================================================ so sanh vung (25/11/2026)
def so_sanh_vung(dv, ds_vung, thang=None, tu=None, so_nguoi=2):
    """⚖️ SO SANH 2-3 VUNG CANH NHAU (Kayak / Google Travel compare): chi phi o (3 sao / phong) + an (trung binh / nguoi) moi
    ngay, thoi tiet thang chon (cung danh gia voi 'Thang nen di'), cac thang hop, so diem theo nhom, 3 diem noi tieng nhat,
    bien / nui, va (neu co noi di) thoi gian + tien di lai mot chieu. Tat ca tu du lieu co san cua app."""
    from lap_lich_vn import di_chuyen_lien_tinh
    b = dv.b
    ds_vung = [v for v in dict.fromkeys(ds_vung or []) if v in b.cp.index]
    if not 2 <= len(ds_vung) <= 3:
        raise ValueError("Chọn 2 hoặc 3 vùng để so sánh")
    thang = int(thang) if thang else dt.date.today().month
    goc = _noi_di(dv, tu)[0] if tu else None
    out = []
    for v in ds_vung:
        cp = b.cp.loc[v]
        m = muc_thang(dv, v, thang)
        kh = m.pop("kh")
        ds = b.dia_diem_vung(v)
        nhom = {}
        for k in ds:
            nhom[b.dd[k]["nhom"]] = nhom.get(b.dd[k]["nhom"], 0) + 1
        noi_bat = sorted(ds, key=lambda k: -float(b.so_tour[k]))[:3]
        the = dv.the_vung(v, [])
        x = dict(ma=v, ten=dv.vung.get(v, v), anh=the.get("anh"), so_diem=len(ds),
                 nhom=sorted(([k, n] for k, n in nhom.items()), key=lambda z: -z[1])[:5],
                 noi_bat=[dict(ma=int(k), ten=b.dd[k]["ten"]) for k in noi_bat],
                 ks_dem=dict(tiet_kiem=float(cp["ks_tiet_kiem"]), ba_sao=float(cp["ks_3sao"]), cao_cap=float(cp["ks_4_5sao"])),
                 an_ngay=float(cp["an_trung_binh"]),
                 ngay_nguoi=round(float(cp["ks_3sao"]) / 2 + float(cp["an_trung_binh"])),
                 thang=thang, muc=m["muc"], ma_ly_do=m["ma_ly_do"], ly_do=m["ly_do"],
                 mua_mm=round(kh["mua_tb_mm"]) if kh else None, tmax=round(kh["tmax"]) if kh and math.isfinite(kh["tmax"]) else None,
                 thang_hop=[t for t in range(1, 13) if muc_thang(dv, v, t)["muc"] == "hop"],
                 bien=dv.dem_the(v)["bien"] >= 2, nui=bool(dv.vung_nui(v)))
        if goc and goc != v:
            di = di_chuyen_lien_tinh(b, goc, v, int(so_nguoi))
            x["di_tu"] = dict(phuong_tien=di["phuong_tien"], gio=round(di["phut"] / 60, 1), tien=round(di["tien"]), km=di.get("km"))
        out.append(x)
    return dict(thang=thang, tu=goc, ten_tu=dv.vung.get(goc) if goc else None, vung=out,
                ghi_chu="Giá phòng / ăn theo mức của vùng (ước lượng); ngày / người = nửa phòng 3 sao + ăn trung bình.")

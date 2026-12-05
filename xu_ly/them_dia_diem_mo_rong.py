# -*- coding: utf-8 -*-
"""
DANH MUC MO RONG CHO UNG DUNG (A1 + A2): them dia diem tu NGUON MO vao du lieu app, muc noi tieng UOC LUONG bang mo hinh
cold-start (train/huong1_hanh_vi/mo_hinh_cold_start.py, danh gia bo-mot-vung: results/cold_start.md).

Vao: ung_dung/dia_diem_app_toan_quoc.csv (818 diem cu - GIU NGUYEN thu tu, chi so khong doi),
     data_vn/toan_quoc/ung_vien_mo_du_doan.csv (nut cua vu tru ung vien + diem_mo = du doan NGOAI VUNG: moi vung du doan
     bang mo hinh hoc tren 31 vung con lai), models/lgbm_cold_start_cau_hinh.json (nguong chon tren DEV).
CHON:
  - bo nut DA CO trong du lieu (noi duoc ma_dd) va nut gan / trung ten diem app cung vung (<= 80 m, hoac <= 1 km va ten
    giong >= 0,75);
  - XAC NHAN >= 2 NGUON: Wikidata + (bai Wikipedia vi / en hoac ban ghi Overture), hoac Overture + Wikivoyage, hoac
    Overture tong hop tu >= 2 nha cung cap voi do tin cay >= 0,8;
  - HIEN (bo lap lich tu xep): diem_mo >= nguong VA da xac nhan;
  - VUNG IT DU LIEU: diem cu + diem hien < SO_HIEN_TOI_THIEU -> them diem DA XAC NHAN theo diem_mo cho du (ghi chu
    "bo sung vi vung nay co it du lieu");
  - AN (chi xep khi nguoi dung tim va chon them - A3): con lai co xac nhan hoac diem_mo >= nguong / 2; toi da AN_TOI_DA
    diem / vung theo diem_mo (gioi han kich thuoc ma tran trong app);
  - bo nhom khong ro (khac).
THUOC TINH (KHONG tu dat so - lay theo NHOM tu 818 diem cu, nhu tao_dia_diem_toan_quoc_app.py):
  thoi luong = trung vi nhom; gio mo / dong = gio pho bien nhat nhom; gia ve = P75 nhom (than trong cho ngan sach);
  so_tour = muc UOC LUONG: expm1(diem_mo x he_so x log1p(max so_tour cua vung)) - cung thang "muc noi tieng" bo lap
    lich dung; he_so = y_chuan TB cua nut co tour (mo hinh cho XAC SUAT duoc tour ghe -> doi ra muc noi tieng KY VONG);
  muc_tin_cay ghi ro "uoc luong"; ma_dd = -1 (khong co trong du lieu hanh vi).
Ra: ung_dung/dia_diem_app_mo_rong.csv (818 + diem moi), data_vn/toan_quoc/mo_rong_bao_cao.csv (thong ke theo vung)
    -> sau do: tao vector (train/huong2_cosine/tao_vector_ung_dung.py --mo-rong, venv_sthgcn).
CHAY (tu thu muc tripbuilder):  python xu_ly/them_dia_diem_mo_rong.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "xu_ly"))
from mo_rong_danh_muc import giong, hav  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
UD = os.path.join(HERE, "ung_dung")
AN_TOI_DA = 40
SO_HIEN_TOI_THIEU = 12             # vung it du lieu: lap toi it nhat 12 diem hien (~3 diem / ngay x 4 ngay)
SAN_BO_SUNG = 0.08                 # chi lap vung thua bang diem co diem_mo >= 0,08 (ti le nen ~13 %: thap hon la nhieu)
NHOM_APP = {  # nhom chung cua vu tru ung vien -> 8 nhom cua app
    "di_tich": "Di tích lịch sử", "khao_co": "Di tích lịch sử", "thanh_co": "Di tích lịch sử", "lang_mo": "Di tích lịch sử",
    "cung_dien": "Di tích lịch sử", "tuong_niem": "Di tích lịch sử", "van_mieu": "Di tích lịch sử", "cong": "Di tích lịch sử",
    "di_san": "Di tích lịch sử", "lang": "Di tích lịch sử",
    "bao_tang": "Bảo tàng & nghệ thuật", "nha_hat": "Bảo tàng & nghệ thuật",
    "chua": "Đền, chùa & nhà thờ", "den": "Đền, chùa & nhà thờ", "dinh": "Đền, chùa & nhà thờ",
    "nha_tho": "Đền, chùa & nhà thờ", "ton_giao": "Đền, chùa & nhà thờ",
    "cho": "Chợ & mua sắm",
    "cong_vien": "Công viên, hồ & cảnh quan", "ho": "Công viên, hồ & cảnh quan", "quang_truong": "Quảng trường, phố & công trình",
    "bien": "Thiên nhiên", "nui": "Thiên nhiên", "dao": "Thiên nhiên", "thac": "Thiên nhiên", "hang": "Thiên nhiên",
    "rung": "Thiên nhiên", "vuon_quoc_gia": "Thiên nhiên", "bao_ton": "Thiên nhiên", "vinh": "Thiên nhiên",
    "dam_pha": "Thiên nhiên", "deo": "Thiên nhiên", "ban_dao": "Thiên nhiên", "mui": "Thiên nhiên",
    "thung_lung": "Thiên nhiên", "suoi_nong": "Thiên nhiên",
    "vui_choi": "Vui chơi giải trí", "diem_du_lich": "Vui chơi giải trí"}


def main():
    cfg = json.load(open(os.path.join(HERE, "models", "lgbm_cold_start_cau_hinh.json"), encoding="utf-8"))
    nguong = float(cfg["nguong"])
    he_so = float(cfg.get("he_so_muc_noi_tieng", 1.0))   # xac suat duoc tour ghe -> muc noi tieng ky vong (cold_start.md)
    app = pd.read_csv(os.path.join(UD, "dia_diem_app_toan_quoc.csv"), encoding="utf-8", dtype=str).fillna("")
    D = pd.read_csv(os.path.join(TQ, "ung_vien_mo_du_doan.csv"), encoding="utf-8-sig")
    D = D[D.ma_dd.isna() | (D.ma_dd.astype(str).str.strip() == "")].copy()          # chua co trong du lieu
    D["nhom_app"] = D.nhom.map(NHOM_APP).fillna(D.nhom_ten.map(NHOM_APP))
    D = D[D.nhom_app.notna()]
    D["xac_nhan"] = (((D.co_wd == 1) & ((D.viwiki == 1) | (D.enwiki == 1) | (D.so_ban_ghi_ov > 0)))
                     | ((D.so_ban_ghi_ov > 0) & (D.wikivoyage == 1))
                     | ((D.ov_so_nguon >= 2) & (D.ov_tin_cay >= 0.8)))
    # TRUNG voi diem app (va voi diem moi da nhan truoc - xet theo diem_mo giam dan): <= 80 m; cung vung, <= 1 km va ten
    # giong >= 0,75; MOI vung, <= 5 km va phan ten rieng gan trung (>= 0,9) - toa do giua cac nguon lech > 1 km (Thac Ban
    # Gioc) va vung chong nhau (Ta Xua o Moc Chau / Tay Bac)
    # chi xet ung vien CO THE duoc dung (da xac nhan hoac diem_mo >= nguong / 2) - cac nut khac khong bao gio vao app
    D = D[D.xac_nhan | (D.diem_mo >= nguong / 2)].sort_values("diem_mo", ascending=False)
    lat_a, lon_a = app.lat.astype(float).to_numpy(), app.lon.astype(float).to_numpy()
    ten_a, vung_a = app.ten.to_numpy(), app.vung.to_numpy()
    nhan_lat, nhan_lon, nhan_ten, nhan_vung, giu = [], [], [], [], []
    for r in D.itertuples():
        la = np.r_[lat_a, nhan_lat]
        lo = np.r_[lon_a, nhan_lon]
        tn = np.r_[ten_a, nhan_ten]
        vg = np.r_[vung_a, nhan_vung]
        d = hav(r.lat, r.lon, la, lo)
        gan = np.flatnonzero(d <= 5.0)
        trung = (d <= 0.08).any() or any(
            (d[j] <= 1.0 and vg[j] == r.vung and giong(r.ten, tn[j]) >= 0.75) or giong(r.ten, tn[j]) >= 0.9 for j in gan)
        giu.append(not trung)
        if not trung:
            nhan_lat.append(r.lat)
            nhan_lon.append(r.lon)
            nhan_ten.append(r.ten)
            nhan_vung.append(r.vung)
    D = D[np.array(giu)]
    D["an"] = ~((D.diem_mo >= nguong) & D.xac_nhan)
    hien = D[~D.an]
    # VUNG IT DU LIEU: neu diem cu + diem hien moi < SO_HIEN_TOI_THIEU -> dua them diem DA XAC NHAN (>= 2 nguon) theo
    # diem_mo cho du (do chinh xac top 5 / 10 o vung thua: 36 % / 26 % la diem co tour, ngau nhien 14 % - cold_start.md)
    so_cu = app.groupby("vung").size()
    D["bo_sung"] = False
    for v, g in D[D.an & D.xac_nhan & (D.diem_mo >= SAN_BO_SUNG)].sort_values("diem_mo", ascending=False).groupby("vung"):
        thieu = SO_HIEN_TOI_THIEU - int(so_cu.get(v, 0)) - int((hien.vung == v).sum())
        if thieu > 0:
            D.loc[g.index[:thieu], ["an", "bo_sung"]] = [False, True]
    hien = D[~D.an]
    an = D[D.an & (D.xac_nhan | (D.diem_mo >= nguong / 2))].sort_values("diem_mo", ascending=False) \
        .groupby("vung").head(AN_TOI_DA)
    M = pd.concat([hien, an]).sort_values(["vung", "diem_mo"], ascending=[True, False])
    # thuoc tinh theo NHOM tu 818 diem cu
    cu = app.copy()
    for c in ("phut", "gia_ve", "so_tour"):
        cu[c] = pd.to_numeric(cu[c], errors="coerce")
    tk = cu.groupby("nhom").agg(phut=("phut", "median"), gia_ve=("gia_ve", lambda s: s.quantile(0.75)),
                                mo=("mo", lambda s: s[s != ""].mode().iat[0]), dong=("dong", lambda s: s[s != ""].mode().iat[0]))
    max_tour = cu.groupby("vung").so_tour.max()
    rows = []
    for r in M.itertuples():
        t = tk.loc[r.nhom_app]
        ten = str(r.ten).split(",")[0].strip()
        nguon = ([f"https://www.wikidata.org/wiki/{r.wikidata}"] if isinstance(r.wikidata, str) else []) + \
                (["Overture Maps Places"] if r.so_ban_ghi_ov > 0 else [])
        rows.append(dict(
            vung=r.vung, ten=ten, clus="", nhom=r.nhom_app, lat=f"{r.lat:.6f}", lon=f"{r.lon:.6f}",
            phut=f"{t.phut:.0f}", mo=t.mo, dong=t.dong, nghi="", gia_ve=f"{t.gia_ve:.0f}",
            muc_tin_cay="ước lượng theo loại (thời lượng, giờ, giá); điểm từ dữ liệu mở, độ nổi tiếng ước lượng bằng mô hình",
            ghi_chu="Điểm bổ sung từ dữ liệu mở (" + ", ".join(
                x for x, c in (("Wikidata", isinstance(r.wikidata, str)), ("Overture", r.so_ban_ghi_ov > 0),
                               ("Wikivoyage", r.wikivoyage == 1)) if c) + ") – chưa có trong lịch trình tour"
                    + ("; bổ sung vì vùng này có ít dữ liệu" if r.bo_sung else "")
                    + "; giá và giờ ước lượng theo loại, hãy kiểm tra trước khi đi.",
            nguon="; ".join(nguon), ma_dd="-1",
            so_tour=f"{np.expm1(max(r.diem_mo, 0) * he_so * np.log1p(max_tour.get(r.vung, 1))):.2f}", so_yfcc="0",
            nghi_trua="", chi_di_qua="", an="1" if r.an else "0", mo_rong="1", diem_mo=f"{r.diem_mo:.4f}"))
    moi = pd.DataFrame(rows).drop_duplicates(["vung", "ten"])
    for c in ("an", "mo_rong", "diem_mo"):
        app[c] = "0" if c != "diem_mo" else ""
    out = pd.concat([app, moi[app.columns]], ignore_index=True)
    out.to_csv(os.path.join(UD, "dia_diem_app_mo_rong.csv"), index=False, encoding="utf-8")
    bc = out.assign(cu=(out.mo_rong != "1"), hien=(out.mo_rong == "1") & (out.an == "0"), an_=out.an == "1") \
        .groupby("vung").agg(diem_cu=("cu", "sum"), them_hien=("hien", "sum"), them_an=("an_", "sum"))
    bc["tong_hien"] = bc.diem_cu + bc.them_hien
    bc = bc.sort_values("diem_cu")
    bc.to_csv(os.path.join(TQ, "mo_rong_bao_cao.csv"), encoding="utf-8-sig")
    print(bc.to_string())
    print(f"XONG: {len(app)} diem cu + {int(bc.them_hien.sum())} hien + {int(bc.them_an.sum())} an "
          f"(nguong {nguong:.4f}) -> ung_dung/dia_diem_app_mo_rong.csv")


if __name__ == "__main__":
    main()

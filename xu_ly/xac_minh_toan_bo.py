# -*- coding: utf-8 -*-
"""
XAC MINH TOAN BO DANH MUC DIA DIEM CUA APP (11/2026) - moi diem trong bo lap lich (MO_RONG=1, 1813 diem, sau tep sua du
lieu), KHONG chi cac nhom da ra soat truoc (3 vung tay, diem bi loai, diem noi tieng thieu toa do).

NGUON DOI CHIEU NGOAI TUYEN (da tai, doc lap voi nguon tao danh muc):
  Wikidata  data_vn/toan_quoc/wikidata_vn_poi.csv (5 144 muc co P625)                     - hinh hoc rieng
  GeoNames  du_lieu_ngoai/geonames/VN.txt (67 143 muc, ca ten khac)                        - hinh hoc rieng
  OSM       data_vn/toan_quoc/dia_diem_osm.csv (ghep truoc theo ten + toa do) + ket qua ra_soat_toa_do_app / ra_soat_tay_app
  Overture  ../overture_vn/ov_vn_du_lich.parquet (57 235 muc du lich)                      - danh ba (co ca tin rao)
TIEU CHI (ghi truoc khi chay):
  khop ten: giong() cua xu_ly/ra_soat_dia_diem.py >= 0,85 (Overture >= 0,9)
  muc bang chung (manh -> yeu):
    tay         : 156 diem ra soat tay (Da Nang - Hoi An - Hue)
    hinh_hoc    : Wikidata / GeoNames / OSM khop ten trong 2 km
    overture_hv : Overture khop ten trong 1 km VA co tour (>= 2 luot) hoac anh
    chi_overture: chi Overture khop trong 1 km
    chi_hanh_vi : chi co trong lich trinh tour / anh nguoi dung
    khong       : khong nguon nao
  co canh bao:
    lech_toa_do : nguon hinh hoc khop ten (>= 0,9) nhung cach 2-30 km va khong nguon hinh hoc nao khop trong 2 km
    xa_vung     : cach tam vung > max(30 km, 3 x trung vi khoang cach cac diem cung vung)
    trung_lap   : diem khac cung vung ten giong >= 0,9 va cach <= 0,3 km
    ten_nghi_ngo: ten co so dien thoai / can ho / khach san / resort / homestay / villa / cong ty / du an / shop ...
Ra: data_vn/toan_quoc/xac_minh_toan_bo.csv, results/xac_minh_toan_bo.md
CHAY (tu tripbuilder):  python xu_ly/xac_minh_toan_bo.py
"""
import collections
import difflib
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
sys.path.insert(0, os.path.join(HERE, "xu_ly"))
os.environ["MO_RONG"] = "1"
from ra_soat_dia_diem import giong  # noqa: E402
from tao_du_lieu_toan_quoc import bo_dau  # noqa: E402

TQ = os.path.join(HERE, "data_vn", "toan_quoc")
NGHI_NGO = re.compile(r"\d{3}[ .]?\d{3}[ .]?\d{3,4}|căn hộ|can ho|apartment|khách sạn|hotel|resort|homestay|villa|biệt thự|"
                      r"công ty|cty|dự án|shop|cửa hàng|nhà hàng|restaurant|quán|cafe|cà phê|coffee|hostel|lodge|"
                      r"\bspa\b|beach club|camping|phòng khám|bến xe|văn phòng|showroom", re.I)


NOI_DIA = {v: True for v in ("ha_noi", "sa_pa", "mai_chau", "moc_chau", "cao_bang", "ha_giang", "tay_bac", "tay_nguyen",
                             "da_lat", "cat_tien", "tay_ninh", "chau_doc", "can_tho", "ninh_binh", "phong_nha")}
LANG = re.compile(r"^(lang|ban|thon|xom|pho co|pho|lang co|lang nghe|khu pho co) ")


def km(la, lo, LA, LO):
    p = np.pi / 180
    a = np.sin((LA - la) * p / 2) ** 2 + np.cos(la * p) * np.cos(LA * p) * np.sin((LO - lo) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def doc_nguon():
    wd = pd.read_csv(os.path.join(TQ, "wikidata_vn_poi.csv"), encoding="utf-8-sig")
    wd = pd.concat([wd.assign(ten=wd.ten_vi), wd.assign(ten=wd.ten_en)]).dropna(subset=["ten", "lat", "lon"])
    wd = wd.rename(columns={"wikidata": "ma"})[["ma", "ten", "lat", "lon"]]
    gn = pd.read_csv(os.path.join(HERE, "..", "du_lieu_ngoai", "geonames", "VN.txt"), sep="\t", header=None,
                     usecols=[0, 1, 2, 3, 4, 5, 6, 7], names=["ma", "ten", "ascii", "khac", "lat", "lon", "lop", "loai"],
                     dtype={"khac": str}, quoting=3, encoding="utf-8")
    hang = []
    for r in gn.itertuples(index=False):
        for t in {r.ten, r.ascii, *(str(r.khac).split(",") if isinstance(r.khac, str) else [])}:
            if isinstance(t, str) and len(t) >= 3:
                hang.append(("gn" + str(r.ma), t, r.lat, r.lon, r.lop in ("P", "A")))
    gn = pd.DataFrame(hang, columns=["ma", "ten", "lat", "lon", "dan_cu"])
    ov = pd.read_parquet(os.path.join(HERE, "..", "overture_vn", "ov_vn_du_lich.parquet"),
                         columns=["id", "ten", "lat", "lon", "loai", "so_nguon", "nguon"]).dropna(subset=["ten"])
    ov = ov.rename(columns={"id": "ma"})
    # DIA DANH HANH CHINH (tinh, huyen, thi tran - GeoNames ADM1/ADM2/PPLA*): ten (>= 2 tu) -> danh sach toa do
    hc = pd.read_csv(os.path.join(HERE, "..", "du_lieu_ngoai", "geonames", "VN.txt"), sep="	", header=None,
                     usecols=[1, 2, 4, 5, 7], names=["ten", "ascii", "lat", "lon", "loai"], quoting=3, encoding="utf-8")
    hc = hc[hc.loai.isin(["ADM1", "ADM2", "PPLA", "PPLA2", "PPLA3"])]
    dia_danh = collections.defaultdict(list)
    for r in hc.itertuples(index=False):
        t = re.sub(r"^(tinh|thanh pho|thi xa|thi tran|huyen|quan|tp) ", "", bo_dau(r.ten)).strip()
        if len(t.split()) >= 2 and len(t) >= 7:
            dia_danh[t].append((r.lat, r.lon))
    out = {"dia_danh": dia_danh}
    for ten, d in (("wikidata", wd), ("geonames", gn), ("overture", ov)):
        d = d.reset_index(drop=True)
        tb = [bo_dau(str(t)) for t in d.ten]
        dc = d.dan_cu.to_numpy(bool) if "dan_cu" in d else np.zeros(len(d), bool)
        out[ten] = (d, d.lat.to_numpy(float), d.lon.to_numpy(float), tb,
                    [set(w for w in re.findall(r"[a-z0-9]+", t) if len(w) >= 3) for t in tb], dc)
    return out


def khop(nguon, ten, la, lo, r_km, nguong):
    """-> (giong tot nhat trong r_km, km, ma) va (giong tot nhat trong 30 km >= nguong, km, ma) hoac None."""
    d, LA, LO, tb, tu, dc = nguon
    k = km(la, lo, LA, LO)
    gan = np.flatnonzero(k <= 30)
    tot_gan, tot_xa = None, None
    t_ = bo_dau(ten)
    w_ = set(w for w in re.findall(r"[a-z0-9]+", t_) if len(w) >= 3)
    for j in gan:
        if not (w_ & tu[j]):                       # loc nhanh: khong chung tu nao (>= 3 ky tu) -> khong the giong >= 0,85
            continue
        if dc[j]:
            # (sua sau khi kiem mau) khu dan cu / don vi hanh chinh (GeoNames lop P / A): "Cho Dem Dinh Quan" chua ten thi tran
            # "Dinh Quan" KHONG chung minh co cho dem -> chi tinh khi chinh diem la lang / ban / pho va phan ten con lai khop
            m_ = LANG.match(t_)
            if not m_:
                continue
            g = difflib.SequenceMatcher(None, t_[m_.end():], re.sub(LANG, "", tb[j])).ratio()
        else:
            # (sua sau khi kiem mau) "nam trong" chi tinh khi ten ngan phu >= 75 % ten dai ('den tran' trong 'den tran vu' -> khong)
            ngan_, dai_ = sorted((t_, tb[j]), key=len)
            g = (difflib.SequenceMatcher(None, t_, tb[j]).ratio() if ngan_ in dai_ and len(ngan_) < 0.75 * len(dai_)
                 else giong(t_, tb[j]))
        if g < nguong:
            continue
        if k[j] <= r_km and (tot_gan is None or g > tot_gan[0] or (g == tot_gan[0] and k[j] < tot_gan[1])):
            tot_gan = (g, float(k[j]), str(d.ma.iat[j]))
        if tot_xa is None or g > tot_xa[0] or (g == tot_xa[0] and k[j] < tot_xa[1]):
            tot_xa = (g, float(k[j]), str(d.ma.iat[j]))
    return tot_gan, tot_xa


def main():
    import lap_lich_vn as L
    B = L.BoLapLichVN()
    ng = doc_nguon()
    tay = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_ba_vung.csv"), encoding="utf-8", dtype=str)
    tay = set(zip(tay.vung, tay.ten))
    # OSM / Wikidata da xac nhan o cac lan ra soat truoc (theo ma_dd cua bo du lieu hanh vi)
    osm = pd.read_csv(os.path.join(TQ, "dia_diem_osm.csv"), encoding="utf-8-sig", dtype=str)
    osm = osm[(osm.giong_ten.astype(float) >= 0.85) & (osm.km.astype(float) <= 2)]
    osm_ok = set(osm.ma_dd)
    dd0 = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig", dtype=str).fillna("")
    xn_cu = {r.ma_dd: r.nguon_xac_nhan for r in dd0.itertuples()}
    ten_cu = {r.ma_dd: r.ten for r in dd0.itertuples()}
    for f in ("ra_soat_toa_do_app.csv", "ra_soat_tay_app.csv"):
        x = pd.read_csv(os.path.join(TQ, f), encoding="utf-8-sig", dtype=str).fillna("")
        osm_ok |= set(x.loc[x.de_xuat.isin(["xac_nhan", "sua"]), "ma_dd"])
    f_tt = os.path.join(TQ, "xac_minh_truc_tuyen.csv")      # ket qua tra truc tuyen (xu_ly/xac_minh_truc_tuyen.py)
    tt = pd.concat([pd.read_csv(f, encoding="utf-8-sig").fillna("") for f in
                    (f_tt, f_tt.replace(".csv", "_mau.csv"), f_tt.replace(".csv", "_con_lai.csv")) if os.path.exists(f)]
                   + [pd.DataFrame(columns=["vung", "ten", "ket_qua"])])
    truc_tuyen = set(zip(tt.vung[tt.ket_qua == "xac_nhan"], tt.ten[tt.ket_qua == "xac_nhan"]))
    vung_diem = collections.defaultdict(list)
    for i, d in enumerate(B.dd):
        vung_diem[d["vung"]].append(i)
    tam = {}
    for v, ids in vung_diem.items():
        la = np.median([B.dd[i]["lat"] for i in ids])
        lo = np.median([B.dd[i]["lon"] for i in ids])
        kc = km(la, lo, np.array([B.dd[i]["lat"] for i in ids]), np.array([B.dd[i]["lon"] for i in ids]))
        tam[v] = (la, lo, max(30.0, 3 * float(np.median(kc))))
    rows = []
    for i, d in enumerate(B.dd):
        ten, la, lo, v = d["ten"], float(d["lat"]), float(d["lon"]), d["vung"]
        ma = str(d.get("ma_dd") or "")
        # (sua) diem mo rong deu co ma_dd = -1 -> KHONG tra theo ma; diem hanh vi chi tra theo ma khi ten khop ban goc
        if d.get("mo_rong") or not ma.lstrip("-").isdigit() or int(ma) < 0 or giong(ten_cu.get(ma, ""), ten) < 0.85:
            ma = "#"
        r = dict(i=i, vung=v, ten=ten, lat=la, lon=lo, tu_xep=int(not d.get("an")), bi_loai=int(i in B.loai_bo),
                 mo_rong=int(bool(d.get("mo_rong"))), nguon_danh_muc=str(d.get("nguon", ""))[:60],
                 so_tour=int(float(d.get("so_tour") or 0)), so_anh=int(float(d.get("so_yfcc") or 0)))
        hh = []
        for tn, rk in (("wikidata", 2), ("geonames", 2)):
            g, x = khop(ng[tn], ten, la, lo, rk, 0.85)
            r[tn] = f"{g[2]} ({g[0]:.2f}, {g[1]:.1f} km)" if g else ""
            r[tn + "_xa"] = f"{x[2]} ({x[0]:.2f}, {x[1]:.1f} km)" if x and not g and x[0] >= 0.9 else ""
            if g:
                hh.append(tn)
        xn = xn_cu.get(ma, "")
        if ma in osm_ok or "osm" in xn.split(";") or "tìm thêm: osm" in r["nguon_danh_muc"]:
            hh.append("osm")
        if "wikidata" in xn.split(";") or "tìm thêm: wikidata" in r["nguon_danh_muc"]:
            hh.append("wikidata_cu")
        if (v, ten) in truc_tuyen:
            hh.append("truc_tuyen")
        g, _ = khop(ng["overture"], ten, la, lo, 1, 0.9)
        r["overture"] = f"{g[2][:8]} ({g[0]:.2f}, {g[1]:.2f} km)" if g else ""
        co_ov = bool(g) or "ov_id" in xn.split(";") or r["nguon_danh_muc"].startswith("Overture")
        hv = r["so_tour"] >= 2 or r["so_anh"] >= 2 or "tour_manh" in xn or "anh" in xn.split(";")
        r["nguon_hinh_hoc"] = ";".join(dict.fromkeys(hh))
        r["muc"] = ("tay" if (v, ten) in tay else "hinh_hoc" if hh else "overture_hv" if co_ov and hv else
                    "chi_overture" if co_ov else "chi_hanh_vi" if hv or r["so_tour"] >= 1 else "khong")
        canh = []
        if not hh and (r["wikidata_xa"] or r["geonames_xa"]) and r["muc"] != "tay":
            canh.append("lech_toa_do")
        t0 = tam[v]
        if km(la, lo, t0[0], t0[1]) > t0[2]:
            canh.append("xa_vung")
        for j in vung_diem[v]:
            if j != i and j not in B.loai_bo and km(la, lo, B.dd[j]["lat"], B.dd[j]["lon"]) <= 0.3 and giong(ten, B.dd[j]["ten"]) >= 0.9:
                canh.append("trung_lap")
                break
        if NGHI_NGO.search(ten):
            canh.append("ten_nghi_ngo")
        # (da thu va BO: "ten chua dia danh hanh chinh o xa" -> ~100 % bao nham vi ten pho / cong vien trung dia danh khac)
        if NOI_DIA.get(v) and re.match(r"(bien|bai bien|bai tam|bai) ", bo_dau(ten)):
            canh.append("bien_o_vung_noi_dia")
        r["canh_bao"] = ";".join(canh)
        rows.append(r)
        if i % 200 == 0:
            print(i, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(TQ, "xac_minh_toan_bo.csv"), index=False, encoding="utf-8-sig")
    bao_cao(df)


def bao_cao(df):
    THU = ["tay", "hinh_hoc", "overture_hv", "chi_overture", "chi_hanh_vi", "khong"]
    dung = df[df.bi_loai == 0]
    md = ["# Xác minh toàn bộ danh mục địa điểm", "",
          "Tạo bởi `xu_ly/xac_minh_toan_bo.py` (tiêu chí ghi trong docstring trước khi chạy). Đối chiếu **mọi** điểm trong bộ "
          f"lập lịch ({len(df)} điểm, {int(df.bi_loai.sum())} đã bị loại khỏi gợi ý) với Wikidata, GeoNames, OSM, Overture "
          "– ngoại tuyến. Chi tiết: `data_vn/toan_quoc/xac_minh_toan_bo.csv`.", "",
          "## Mức bằng chứng (điểm đang dùng, chưa bị loại)", "",
          "| Mức | Tự xếp vào lịch | Chỉ hiện khi tìm | Tổng |", "|---|---|---|---|"]
    for m in THU:
        x = dung[dung.muc == m]
        md.append(f"| {m} | {int(x.tu_xep.sum())} | {int((1 - x.tu_xep).sum())} | {len(x)} |")
    md.append(f"| **tổng** | {int(dung.tu_xep.sum())} | {int((1 - dung.tu_xep).sum())} | {len(dung)} |")
    md += ["", "## Cảnh báo (điểm đang dùng)", "", "| Cảnh báo | Tự xếp | Chỉ hiện khi tìm |", "|---|---|---|"]
    for c in ("lech_toa_do", "xa_vung", "trung_lap", "ten_nghi_ngo", "bien_o_vung_noi_dia"):
        x = dung[dung.canh_bao.str.contains(c)]
        md.append(f"| {c} | {int(x.tu_xep.sum())} | {int((1 - x.tu_xep).sum())} |")
    md += ["", "## Điểm TỰ XẾP cần xem (bằng chứng yếu hoặc có cảnh báo)", ""]
    can = dung[(dung.tu_xep == 1) & (dung.muc.isin(["chi_overture", "chi_hanh_vi", "khong"]) | dung.canh_bao.ne(""))]
    md += ["| Vùng | Điểm | Mức | Cảnh báo | Tour / ảnh | Nguồn xa (tên khớp) |", "|---|---|---|---|---|---|"]
    for r in can.sort_values(["vung", "muc"]).itertuples():
        md.append(f"| {r.vung} | {r.ten} | {r.muc} | {r.canh_bao} | {r.so_tour} / {r.so_anh} | "
                  f"{r.wikidata_xa or r.geonames_xa} |")
    md += ["", "## Quy trình và độ tin cậy của phép đối chiếu", "",
           "- **Hai lỗi của chính phép đối chiếu, phát hiện khi kiểm mẫu và đã sửa:** (1) 995 điểm mở rộng cùng mã `ma_dd = -1` "
           "nên tra theo mã cho xác nhận giả – nay chỉ tra theo mã khi mã hợp lệ và tên khớp; (2) quy tắc “tên ngắn nằm trong "
           "tên dài” xác nhận nhầm theo tên thị trấn / tỉnh (“Chợ Đêm Định Quán” ↔ thị trấn Định Quán) và theo tên đền khác "
           "(“Đền Trần” ↔ “Đền Trấn Vũ”) – nay khu dân cư / hành chính (GeoNames lớp P, A) chỉ tính khi chính điểm là làng / "
           "bản / phố, và “nằm trong” chỉ tính khi tên ngắn phủ ≥ 75 % tên dài. Kiểm mẫu 40 điểm xác nhận (trước khi siết "
           "bước 2b): 39 đúng.",
           "- **Đã thử và bỏ:** cờ “tên chứa địa danh hành chính ở xa” – gần như toàn báo nhầm (tên phố / công viên trùng "
           "tên địa danh khác: “Chợ Đồng Xuân”, “Công viên Thống Nhất”).",
           "- **Tra trực tuyến** (`xu_ly/xac_minh_truc_tuyen.py`, Wikidata + Nominatim, chỉ gửi tên địa điểm): 44 điểm tự "
           "xếp bằng chứng yếu → 14 xác nhận; 7 loại (tên cả vùng, tên chung, trùng, nhà dòng tu); 19 không tìm thấy và chỉ "
           "có Overture → **không tự xếp nữa** (trường `an`, nhãn “chưa xác minh vị trí”, vẫn tìm / thêm được); điểm có "
           "nhiều tour / ảnh giữ lại.",
           "- **Mẫu 40 điểm ẩn chỉ có Overture** (`xac_minh_truc_tuyen_mau.csv`, seed 11): 9 xác nhận, 3 lệch, 28 không "
           "thấy – phần lớn do tên tiếng Anh (“Red Sand Dunes”, “Thang Long Water Puppet Theatre”) không khớp tên tiếng Việt; "
           "đọc tay: ~6/40 là rác (tên phố, tên huyện, công ty), ~6–8/40 là bản tiếng Anh trùng điểm đã có. 18 điểm rác "
           "(mẫu + duyệt danh sách tên) đã loại.",
           "- **Tra trực tuyến TẤT CẢ điểm còn bằng chứng yếu** (13/11/2026, `xac_minh_truc_tuyen.py --con-lai`, 659 điểm; "
           "quy tắc đặt trước khi xem kết quả): 60 xác nhận; 566 điểm ẩn không thấy / lệch > 2 km và **không có tour / ảnh "
           "nào → bỏ khỏi danh mục** (đọc mẫu 25: phần lớn là trạm BOT, hồ bơi, nhóm đạo, du thuyền, khách sạn, bản tiếng Anh "
           "trùng – vài điểm thật như “Bãi biển Hà My” cũng bị bỏ, chỉ mất khả năng tìm theo tên); 26 điểm ẩn có tour / ảnh "
           "giữ lại kèm nhãn “chưa xác minh vị trí”; 7 điểm tự xếp không thấy (tên tiếng Anh): kiểm tay toạ độ 3 điểm khớp vị "
           "trí thật (Sunset Town, Long Beach Phú Quốc, Bãi biển Hùng Thắng), 4 điểm còn lại không tự xếp nữa.",
           "- **Trùng tên tiếng Anh / không dấu** (`xu_ly/loc_trung_ten_anh.py`): 12 cặp ứng viên, đọc tay 2 cặp trùng thật "
           "(Hang Pắc Bó ↔ Pác Bó, Vườn Hoa Đà Lạt ↔ Vườn Hoa Thành Phố Đà Lạt) → không tự xếp bản trùng; bản tiếng Anh dịch "
           "nghĩa (“Red Sand Dunes”) không bắt được bằng so tên, nhưng đã bị bỏ ở bước trên nếu không có bằng chứng.",
           "- `bien_o_vung_noi_dia` tìm ra “Biển Thịnh Long” có toạ độ giữa Hoàn Kiếm (đã loại); các cờ khác là điểm thật "
           "(hồ “Biển Lạc”, “Bãi đá cổ Sa Pa”). `xa_vung` phần lớn là điểm đi trong ngày có thật (Yên Tử từ Hạ Long, Củ Chi "
           "từ TP.HCM); `ten_nghi_ngo` là báo nhầm (“Đền Quán Thánh”, “Hội quán”); `trung_lap` còn lại: Dinh Cậu / Chợ Đêm "
           "Dinh Cậu là hai nơi khác nhau.",
           "- **Giá vé** (13/11/2026): 162 điểm tự xếp có giá “ước lượng theo loại” > 0 được rà lại – 30 điểm có giá từ "
           "trang du lịch / báo chí (tra web, ghi URL từng điểm; chưa phải bảng giá chính thức, nhiều nguồn mâu thuẫn), 45 "
           "điểm kiểm tay là không bán vé riêng (núi, đài tưởng niệm, đền chùa, công trình ngoài trời), 4 điểm loại / 4 điểm không "
           "tự xếp (không mở cửa đón khách, không còn tồn tại, tên đường, tên cả đảo / xã); ~80 điểm còn lại không tìm được giá trên web, vẫn ước lượng. Sai lớn nhất được sửa: VinWonders "
           "Phú Quốc 200.000 → 950.000 đ. **Giờ mở cửa** phần lớn vẫn ước lượng theo loại (OSM chỉ có giờ cho 51 / 1.301 "
           "điểm); 6 điểm có giờ từ trang du lịch. Mức tin cậy ghi trên từng điểm."]
    open(os.path.join(HERE, "results", "xac_minh_toan_bo.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md[:30]))


if __name__ == "__main__":
    main()

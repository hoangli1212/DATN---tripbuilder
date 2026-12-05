# -*- coding: utf-8 -*-
"""
UNG DUNG LAP LICH TRINH DU LICH VIET NAM (Ha Noi, Da Nang - Hoi An, Hue, Nha Trang, Phu Quoc).

Nguoi dung nhap: vung, so ngay / dem, so nguoi, NGAN SACH (tong, dong), hang khach san, muc an uong, so thich,
ngay bat dau, gio trong ngay, diem bat buoc / khong muon ghe. Ket qua: lich tung ngay (ban do + the theo gio, ve,
di chuyen, bua an) va bang chi phi - tong chi phi KHONG VUOT ngan sach da nhap.

CHAY (tu thu muc tripbuilder\\ung_dung):
    ..\\.venv\\Scripts\\streamlit.exe run app_vn.py
"""

import os as _os_mr
_os_mr.environ.setdefault("MO_RONG", "1")    # danh muc mo rong tu nguon mo (lap_lich_vn.MO_RONG)
import dataclasses
import datetime as dt
import os

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lap_lich_vn import BoLapLichVN, YeuCauVN, NHOM, HANG_KS, MUC_AN, TEN_THU, _so_tien, lap_tuyen, chia_ngay, TEN_PHUONG_TIEN, F_VECTOR, APP_TOAN_QUOC
from ghi_hanh_vi import NhatKy, SUS, diem_sus

st.set_page_config(page_title="Lập lịch trình du lịch Việt Nam", page_icon="🗺️", layout="wide")
st.markdown("""<style>
.block-container {max-width: 1180px; padding-top: 1.6rem;}
.gio {font-variant-numeric: tabular-nums; font-weight: 600; color: #0f6e77;}
.nho {color: #5b6875; font-size: 0.88rem;}
.huy {background:#e8f3f4; color:#0f6e77; border-radius: 999px; padding: 1px 9px; font-size: 0.8rem; margin-right: 4px;}
.canh {background:#fbe6d4; color:#9a4a08; border-radius: 999px; padding: 1px 9px; font-size: 0.8rem; margin-right: 4px;}
.chan {color:#5b6875; font-size:0.86rem; padding: 2px 0 2px 14px; border-left: 2px dashed #c7d0d8; margin-left: 22px;}
.chip {display:inline-block; border-radius:999px; padding:1px 9px; margin:2px 4px 2px 0; font-size:0.78rem; font-weight:500;}
.c-hop {background:#e3f4e8; color:#1e7b3c;} .c-nguoi {background:#e6eefc; color:#2453a6;}
.c-xu {background:#fdeedd; color:#a3530b;} .c-tim {background:#f1e8fb; color:#6b3aa8;}
.c-tt {background:#eef1f4; color:#4a5866;} .c-mua {background:#fde4e4; color:#a12b2b;}
.huy-hieu {background:#0f6e77; color:#fff; border-radius:6px; padding:1px 8px; font-size:0.74rem; font-weight:600;}
.ke {font-size:1.12rem; font-weight:700; margin:1.1rem 0 0.1rem 0;}
.ke-phu {color:#5b6875; font-size:0.84rem; margin-bottom:0.45rem;}
</style>""", unsafe_allow_html=True)

VUNG = {}                          # ten hien thi -> ma vung (doc tu chi_phi_vn.csv sau khi nap)
BIEU_TUONG = {"Di tích lịch sử": "🏯", "Bảo tàng & nghệ thuật": "🖼️", "Đền, chùa & nhà thờ": "⛩️",
              "Chợ & mua sắm": "🛍️", "Công viên, hồ & cảnh quan": "🌳", "Quảng trường, phố & công trình": "🌉",
              "Thiên nhiên": "🏝️", "Vui chơi giải trí": "🎡"}
SO_THICH_NHANH = {"Văn hóa – lịch sử": ["Di tích lịch sử", "Bảo tàng & nghệ thuật", "Đền, chùa & nhà thờ"],
                  "Ẩm thực – mua sắm": ["Chợ & mua sắm"], "Thiên nhiên – biển": ["Thiên nhiên", "Công viên, hồ & cảnh quan"],
                  "Vui chơi giải trí": ["Vui chơi giải trí"]}


@st.cache_resource(show_spinner="Đang nạp mô hình hiểu câu…")
def nap_hieu_cau():
    import hieu_cau_ml
    return hieu_cau_ml.nap()


@st.cache_resource
def nap_doc_them(_b):
    from doc_cau_them import DocCauThem
    return DocCauThem(_b)


@st.cache_resource
def nap_vector():
    """Vector tai lieu dia diem + bo so khop cau dung chung voi web/backend (tim_kiem_cau.py): e5 tinh chinh khi may chu chay,
    mo hinh CHUNG CAT chay CPU khi khong; cau go khong dau dung TF-IDF bo dau (results/tim_kiem_chung_cat.md)."""
    import numpy as np
    from tim_kiem_cau import TimKiemCau
    f = F_VECTOR                             # app toan quoc: vector_dia_diem_toan_quoc.npz (tao_vector_ung_dung.py)
    if not os.path.exists(f):
        return None
    return TimKiemCau(np.load(f, allow_pickle=True), A_LAI)


A_LAI = 0.9     # mac dinh; ban 3 vung luu a_lai = 0,7 trong vector_dia_diem.npz (chon tren 41 cau dev, cosine_ba_vung.csv)


def diem_cosine(cau, tuyen, xep_lai=True):
    """HUONG 2: diem khop (cau nguoi dung, tai lieu dia diem) cho cac dia diem thuoc tuyen -> {chi so b.dd: diem}, ten cach.
    xep_lai = False: bo buoc reranker (trang Kham pha can nhanh, chi xep VUNG)."""
    import numpy as np
    v = nap_vector()
    if v is None:
        return {}, "chưa có vector địa điểm"
    m = np.isin(v.vung, list(tuyen))
    s, cach, co_nhung = v.diem(cau, m)
    if s is None:
        return {}, cach
    if co_nhung and xep_lai:                    # xep hang lai top K bang cross-encoder (bge-reranker-v2-m3, chon tren DEV)
        s, them = v.xep_lai(cau, s, m)
        cach += them
    chi_so = {(r["ten"], r["vung"]): k for k, r in enumerate(b.dd)}
    return {chi_so[(t, vg)]: float(x) for t, vg, x in zip(v.ten, v.vung, s)
            if vg in tuyen and (t, vg) in chi_so}, cach


@st.cache_resource(show_spinner="Đang nạp mô hình gợi ý (lần đầu khoảng 30 giây)…")
def nap():
    bo = BoLapLichVN()
    from ca_nhan_hoa import CongDong
    cd = CongDong(bo)                       # GOI Y THEO CONG DONG: du lieu app du nhieu -> tron vao ma tran cung ngay
    bo.so_phien_cong_dong = len(cd.phien)
    if cd.du:
        bo.cung_ngay = cd.tron(bo.cung_ngay)
    return bo


@st.cache_resource(show_spinner="Đang nạp gợi ý khám phá…")
def nap_kham_pha(_b):
    from kham_pha import KhamPha
    return KhamPha(_b)


@st.cache_resource(show_spinner="Đang nạp mô hình gợi ý điểm đến…")
def nap_goi_y_vung():
    from kham_pha import GoiYVung
    return GoiYVung()


def ve_ban_do(n, mau="#0f6e77"):
    pts = [x for x in n["lich"] if "lat" in x]
    fig = go.Figure()
    fig.add_trace(go.Scattermap(lat=[x["lat"] for x in pts], lon=[x["lon"] for x in pts], mode="lines",
                                line=dict(width=4, color=mau), hoverinfo="skip", showlegend=False))
    so, nhan = 0, []
    for x in pts:
        if x["loai_nut"] == "dia_danh":
            so += 1
            nhan.append(str(so))
        else:
            nhan.append("🏨")
    fig.add_trace(go.Scattermap(lat=[x["lat"] for x in pts], lon=[x["lon"] for x in pts], mode="markers+text",
                                marker=dict(size=[24 if t != "🏨" else 16 for t in nhan],
                                            color=[mau if t != "🏨" else "#18232e" for t in nhan]),
                                text=nhan, textfont=dict(color="white", size=12), showlegend=False,
                                hovertext=[f"{x['gio']} · {x['ten']}" for x in pts], hoverinfo="text"))
    la, lo = [x["lat"] for x in pts], [x["lon"] for x in pts]
    rong = max(max(la) - min(la), (max(lo) - min(lo)) * 0.75, 0.004)
    zoom = 14.5 if rong < 0.01 else 13.2 if rong < 0.03 else 12 if rong < 0.08 else 10.8 if rong < 0.2 else 9.6
    fig.update_layout(map=dict(style="open-street-map", zoom=zoom,
                               center=dict(lat=(max(la) + min(la)) / 2, lon=(max(lo) + min(lo)) / 2)),
                      height=500, margin=dict(l=0, r=0, t=0, b=0))
    return fig


@st.cache_data(ttl=3600)
def kiem_tra_gia():
    """ket qua thu_thap/kiem_tra_gia.py: ten -> (trang_thai, ngay_kiem_tra)."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kiem_tra_gia.csv")
    if not os.path.exists(f):
        return {}
    import pandas as _pd
    return {r.ten: (r.trang_thai, r.ngay_kiem_tra) for r in _pd.read_csv(f, dtype=str).fillna("").itertuples()}


def bao_sai(ten, vung, loai, gia_tri, ghi_chu):
    """nguoi dung BAO GIA / GIO SAI (chu dong gui) -> bang bao_sai trong hanh_vi.db de nguoi quan tri doi chieu."""
    import sqlite3, datetime as _dt
    from ghi_hanh_vi import DB
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    with sqlite3.connect(DB, timeout=10) as c:
        c.execute("CREATE TABLE IF NOT EXISTS bao_sai (t TEXT, ten TEXT, vung TEXT, loai TEXT, gia_tri TEXT, ghi_chu TEXT)")
        c.execute("INSERT INTO bao_sai VALUES (?, ?, ?, ?, ?, ?)",
                  (_dt.datetime.now().isoformat(timespec="seconds"), ten, vung, loai, gia_tri, ghi_chu))


def the_ngay(n, i_ngay=0):
    so = 0
    for x in n["lich"]:
        loai = x["loai_nut"]
        if x.get("tu_do_truoc"):                                # khoang trong >= 45 phut -> ghi ro, khong de trong
            bd, phut = x["tu_do_truoc"]
            gio_bd = int(bd[:2])
            goi_y = ("nghỉ trưa, tránh nắng" if 11 <= gio_bd < 14 else "nghỉ ngơi, cà phê hoặc về khách sạn"
                     if gio_bd < 18 else "dạo tự do, ăn vặt")
            st.markdown(f"<div class='chan'>⏸ Từ {bd}: thời gian tự do khoảng {phut // 60} giờ {phut % 60:02d} phút "
                        f"– {goi_y}</div>", unsafe_allow_html=True)
            for g in x.get("goi_y_lap", []):                    # goi y lap khoang trong (khong bat buoc)
                st.markdown(f"<div class='chan'>&nbsp;&nbsp;💡 Có thể ghé <b>{g['ten']}</b> ({g['nhom'].lower()}"
                            f"{', trong nhà' if g['trong_nha'] else ''}) ~{g['km']} km, khoảng {g['phut']} phút, "
                            f"vé + xe khứ hồi ~{_so_tien(g['tien'])} – chưa tính vào chi phí</div>",
                            unsafe_allow_html=True)
        if loai in ("dia_danh", "ket_thuc", "gui_do") and x.get("km"):
            if x["phuong_tien"] in ("taxi", "xe máy", "xe riêng"):
                bt = {"taxi": "🚕", "xe máy": "🛵", "xe riêng": "🚗"}[x["phuong_tien"]]
                don = (" <span class='nho'>(điểm xa, ít xe quay đầu: tính như gọi xe từ trung tâm ra đón – nên hẹn "
                       "tài xế trước)</span>" if x.get("don_xa") else "")
                st.markdown(f"<div class='chan'>{bt} {x['phuong_tien']} ~{x['km']:.1f} km · {_so_tien(x['tien_xe'])}{don}</div>",
                            unsafe_allow_html=True)
            else:
                st.markdown(f"<div class='chan'>🚶 đi bộ {x['km'] * 1000:.0f} m</div>", unsafe_allow_html=True)
        bieu_tuong = "✈️" if "Sân bay" in x.get("ten", "") else "🚆" if "Ga " in x.get("ten", "") else "🏨"
        if loai == "xuat_phat":
            st.markdown(f"<span class='gio'>{x['gio']}</span> &nbsp;{bieu_tuong} **Rời {x['ten']}**", unsafe_allow_html=True)
        elif loai == "ket_thuc":
            st.markdown(f"<span class='gio'>{x['gio']}</span> &nbsp;{bieu_tuong} **{x['ten']}**", unsafe_allow_html=True)
        elif loai == "gui_do":                                  # ghe khach san gui hanh ly truoc khi di choi
            st.markdown(f"<span class='gio'>{x['gio']}</span> &nbsp;🧳 **{x['ten']}**", unsafe_allow_html=True)
        elif loai == "an" and x.get("trong_khu"):        # an trua TRONG khu tham quan tron ngay (Ba Na, dao)
            st.markdown(f"<span class='gio'>trưa</span> &nbsp;🍜 **{x['ten']}** <span class='nho'>(trong khu, "
                        f"dự tính {_so_tien(x['du_tinh'])})</span>", unsafe_allow_html=True)
        elif loai == "an":
            st.markdown(f"<span class='gio'>{x['gio']}–{x['roi']}</span> &nbsp;🍜 **{x['ten']}** "
                        f"<span class='nho'>· dự tính {_so_tien(x['du_tinh'])}</span>", unsafe_allow_html=True)
            if not x.get("quan") and not x.get("trong_khu"):
                st.markdown("<div class='chan nho'>Chưa có dữ liệu quán gần đây – ăn tại khu tham quan hoặc dọc đường"
                            "</div>", unsafe_allow_html=True)
            for j, q in enumerate(x.get("quan", [])):
                nhan = "⭐ " if "Michelin" in q["ghi_nhan"] else ""
                st.markdown(f"<div class='chan'>{'👉 Gợi ý' if j == 0 else 'hoặc'}: <b>{q['ten']}</b> – {q['mon']} · "
                            f"{q['dia_chi']} ({q['khu']}, ~{q['km']} km) · {q['gia']} · 🕘 {q['gio_mo']}<br>"
                            f"<span class='huy'>{nhan}{q['ghi_nhan']}</span>"
                            + (f" <span class='canh'>{q['tin_cay']}</span>" if 'ước lượng' in q['tin_cay'] else "")
                            + (f" <span class='nho'>· {q['ghi_chu']}</span>" if q['ghi_chu'] else "") + "</div>",
                            unsafe_allow_html=True)
        else:
            so += 1
            with st.container(border=True):
                c1, c2 = st.columns([0.16, 0.84])
                c1.markdown(f"<div class='gio' style='font-size:1.05rem'>{x['gio']}</div>"
                            f"<div class='nho'>đến {x['roi']}</div>", unsafe_allow_html=True)
                c2.markdown(f"**{so}. {BIEU_TUONG.get(x['nhom'], '📍')} {x['ten']}**  \n<span class='nho'>{x['nhom']} · "
                            f"tham quan khoảng {x['tham_quan']:.0f} phút</span>", unsafe_allow_html=True)
                _khop = nap_kham_pha(b).khop(x["ma"], so_thich_chon())
                if _khop:
                    c2.markdown(dong_hop(_khop))
                if x.get("gom"):                          # diem con nam trong diem nay (pho co, Dai Noi, Ba Na...)
                    c2.markdown("<span class='nho'>🧭 Gồm: " + ", ".join(x["gom"]) + "</span>", unsafe_allow_html=True)
                don_vi = ("/thuyền" + (f" {int(b.gia_thuyen[x['ma']])} người" if b.gia_thuyen[x['ma']] else "")
                          if x["ma"] in b.gia_thuyen else "/người")
                ca_nhom = (f" · cả nhóm {_so_tien(x['tien_ve'])}" if x.get("tien_ve") and x["gia_ve"]
                           and abs(x["tien_ve"] - x["gia_ve"]) > 1 else "")
                nhan = [f"<span class='huy'>🎟️ {'Miễn phí' if not x['gia_ve'] else _so_tien(x['gia_ve']) + don_vi}{ca_nhom}</span>",
                        f"<span class='huy'>🕘 {x['gio_mo']}</span>"]
                # tren the CHI giu gia ve + gio mo cua (+ canh bao gia co the da doi); ghi chu muc tin cay, nguon, bao sai
                # nam trong nut "Chi tiet" cho gon
                kt_ = kiem_tra_gia().get(x["ten"])
                chu_y = []
                if kt_ and kt_[0] == "khop":
                    chu_y.append(f"✔ Giá đã đối chiếu nguồn, kiểm tra lại {kt_[1][8:10]}/{kt_[1][5:7]}: nguồn vẫn ghi giá này.")
                elif kt_:
                    nhan.append("<span class='canh'>⚠ giá có thể đã đổi</span>")
                    chu_y.append(f"⚠ Kiểm tra {kt_[1][8:10]}/{kt_[1][5:7]}: nguồn không còn ghi giá này – hãy hỏi trước.")
                elif x["gia_ve"] and "đối chiếu" not in str(x["tin_cay"]):
                    chu_y.append("Giá vé ước lượng theo loại điểm.")
                if x.get("tu_dong"):
                    chu_y.append("Điểm ít nổi tiếng – giá / giờ là ước lượng.")
                elif x["tin_cay"] in ("chưa xác minh", "ước lượng thận trọng"):
                    chu_y.append(f"Giá / giờ: {x['tin_cay']}.")
                c2.markdown(" ".join(nhan), unsafe_allow_html=True)
                if x["ly_do"]:                                   # vi sao diem nay co trong lich
                    c2.markdown("".join(chip("💡 " + l, "nguoi") for l in x["ly_do"][:2]), unsafe_allow_html=True)
                k1, k2, k3, k4 = c2.columns([1, 1.1, 1.25, 1])
                khoa = f"{st.session_state.get('ma_lich', 0)}_{i_ngay}_{x['ma']}"
                if k1.button("👍 Thích", key=f"giu_{khoa}", help="Điểm này hợp với tôi"):
                    nk.ghi("giu", ten=x["ten"], vung=b.dd[x["ma"]]["vung"], ngay=i_ngay, thu_tu=so - 1)
                    hs.cap_nhat("giu", x["ma"])
                    luu_hs()
                    st.toast(f"Đã ghi nhận bạn thích {x['ten']} – các lần lập lịch sau sẽ ưu tiên điểm giống vậy")
                if k2.button("🔁 Đổi", key=f"doi_{khoa}", help="Thay bằng một điểm khác"):
                    st.session_state["hanh_dong"] = ("doi", x["ma"], i_ngay, so - 1)
                    st.rerun()
                if k3.button("❌ Không thích", key=f"bo_{khoa}", help="Bỏ điểm này và không gợi ý lại"):
                    st.session_state["hanh_dong"] = ("bo", x["ma"], i_ngay, so - 1)
                    st.rerun()
                with k4.popover("ℹ️"):
                    for cy_ in chu_y:
                        st.caption(cy_)
                    if x["ghi_chu"]:
                        st.write(x["ghi_chu"])
                    st.caption(f"Mức tin cậy: {x['tin_cay']}" + (f" · Nguồn: {x['nguon']}" if x["nguon"] else "")
                               + " (tra cứu 10/2026 – hãy kiểm tra lại trước khi đi)")
                    st.markdown("**✏️ Báo giá / giờ sai**")
                    loai_ = st.selectbox("Thông tin sai", ["Giá vé", "Giờ mở cửa", "Đã đóng cửa", "Khác"],
                                         key=f"bs_loai_{khoa}")
                    gt_ = st.text_input("Thông tin đúng (vd 120.000 đ, 7:30–17:00)", key=f"bs_gt_{khoa}")
                    gc_ = st.text_input("Nguồn / ghi chú (không bắt buộc)", key=f"bs_gc_{khoa}")
                    if st.button("Gửi", key=f"bs_gui_{khoa}") and (gt_.strip() or loai_ == "Đã đóng cửa"):
                        bao_sai(x["ten"], b.dd[x["ma"]]["vung"], loai_, gt_.strip(), gc_.strip())
                        st.toast("Cảm ơn bạn – thông tin sẽ được đối chiếu và cập nhật")


# ============================== GIAO DIEN ==============================
st.title("🗺️ Du lịch Việt Nam – khám phá & lập lịch" if APP_TOAN_QUOC else "🗺️ Lập lịch trình du lịch Đà Nẵng – Hội An – Huế")
st.caption("Làm theo 4 bước ở thẻ đầu tiên: chọn nơi đi → chọn vài điểm muốn ghé (không bắt buộc) → nhập ngày, "
           "số người, ngân sách → xem lịch. Lịch không bao giờ vượt ngân sách bạn nhập.")
b = nap()
try:                                                         # THOI TIET HIEN TAI (WeatherAPI.com, luu dem 30 phut)
    from thoi_tiet import hien_tai
    _vg = st.session_state.get("tuyen_lap", (["da_nang_hoi_an", "hue"], None))[0]   # vung cua lich vua lap
    _ht = [(b.ten_vung(v_), hien_tai(v_)) for v_ in _vg[:3] if v_ in b.cp.index]
    _ht = [f"{t_} {x_['mo_ta']} {x_['temperature_2m']:.0f}°C (cảm giác {x_['apparent_temperature']:.0f}°C)"
           for t_, x_ in _ht if x_]
    if _ht:
        st.caption("🌤️ Thời tiết bây giờ: " + " · ".join(_ht) + " – dự báo WeatherAPI.com, tự làm mới mỗi 30 phút")
except Exception:                                            # noqa: BLE001 - mat mang khong lam hong app
    pass
nk = NhatKy(st.session_state)
# ---------- HO SO HANH VI CA NHAN (ca_nhan_hoa.py): hoc tu Thich / Khong thich / Doi / Chot / sao trong app
from ca_nhan_hoa import HoSo, luu_ho_so, nap_ho_so            # noqa: E402
if "ho_so" not in st.session_state:
    st.session_state["ho_so"] = HoSo(b)
    _ma_u = st.query_params.get("u")
    if _ma_u and nap_ho_so(_ma_u, st.session_state["ho_so"]):  # quay lai bang duong dan ca nhan ?u=...
        st.session_state["ma_nguoi"] = _ma_u
hs = st.session_state["ho_so"]


def luu_hs():
    if nk.bat and st.session_state.get("ma_nguoi"):
        luu_ho_so(st.session_state["ma_nguoi"], hs)


def ca_nhan_yc():
    """he so thuong + ly do tu ho so hanh vi (rong neu chua co phan hoi)."""
    he = hs.he_so()
    return dict(ca_nhan=he, ca_nhan_ly_do={k: hs.ly_do(k) for k, v in he.items() if v >= 1.3})
# ---------- THANH BEN: mac dinh chi NGAY DI + dong y ghi thao tac; tuy chon khac nam trong CHE DO NANG CAO
st.sidebar.header("⚙️ Chuyến đi")
def ngay_cua_thang(m):
    """ngay bat dau mac dinh cho thang m: thang hien tai -> ngay mai (con trong thang) hoac hom nay; thang khac -> ngay 1
    cua lan gan nhat sap toi cua thang do."""
    hom_nay = dt.date.today()
    if m == hom_nay.month:
        mai = hom_nay + dt.timedelta(days=1)
        return mai if mai.month == m else hom_nay
    return dt.date(hom_nay.year + (m < hom_nay.month), m, 1)


def _doi_thang():                    # chon thang o trang Kham pha -> ngay bat dau sang thang do
    st.session_state["kp_thang"] = st.session_state["w_thang"]
    st.session_state["ngay_bd"] = ngay_cua_thang(st.session_state["kp_thang"])


def _doi_so_thich():                 # o chon so thich -> khoa giu rieng (khong mat khi sang buoc khac)
    st.session_state["so_thich_the"] = list(st.session_state["w_so_thich"] or [])
    nk.ghi("chon_so_thich", so_thich=st.session_state["so_thich_the"])


st.session_state.setdefault("ngay_bd", ngay_cua_thang(dt.date.today().month))
st.session_state.setdefault("kp_thang", st.session_state["ngay_bd"].month)
ngay_bd = st.session_state["ngay_bd"]       # ngay di: chon trong buoc "Thong tin chuyen di" / tab mot cau / tu chon
dong_y = st.sidebar.checkbox("Cho phép ghi lại **ẩn danh** thao tác để cải thiện gợi ý",
                             value=st.session_state.get("dong_y", False),
                             help="Ghi câu nhập, điểm đã lưu / bỏ, đánh giá – không thu tên, email, số điện thoại hay vị "
                                  "trí. Mỗi lần dùng chỉ gắn một mã ngẫu nhiên. Dữ liệu chỉ dùng cho đồ án tốt nghiệp, "
                                  "không chia sẻ cho bên thứ ba.")
nk.dat_dong_y(dong_y)
nang_cao = st.sidebar.toggle("🔧 Chế độ nâng cao", key="nang_cao",
                             help="Hiện thêm: hạng khách sạn, mức ăn, phương tiện, giá vé khách quốc tế, giờ bay / tàu, "
                                  "trẻ em và thẻ “Tự chọn” với đầy đủ tùy chỉnh.")
PHUONG_TIEN = {"Taxi / Grab": "taxi", "Xe máy tự lái (thuê)": "xe_may", "Thuê xe riêng có tài xế (theo ngày)": "xe_rieng"}
KHACH = {"Người Việt": "viet", "Khách quốc tế": "quoc_te"}
DIEM_DV = {"Sân bay Đà Nẵng": "san_bay_da_nang", "Ga Đà Nẵng": "ga_da_nang", "Sân bay Phú Bài (Huế)": "san_bay_phu_bai",
           "Ga Huế": "ga_hue"}
den_ve = {}
hang, an, pt_chon, khach_chon, so_tre_em, so_tre_nho = list(HANG_KS)[1], list(MUC_AN)[1], "taxi", "viet", 0, 0
if nang_cao:
    _tuy_chon = st.sidebar.expander("🏨 Khách sạn, ăn uống, đi lại", expanded=True)
    hang = _tuy_chon.selectbox("🏨 Khách sạn", list(HANG_KS), index=1, format_func=HANG_KS.get)
    an = _tuy_chon.selectbox("🍜 Ăn uống", list(MUC_AN), index=1, format_func=MUC_AN.get)
    pt_chon = PHUONG_TIEN[_tuy_chon.selectbox(
        "Phương tiện đi lại trong thành phố", list(PHUONG_TIEN),
        help="Taxi: tính theo cước GrabCar từng chặng · Xe máy: khoảng 130 nghìn/xe/ngày + xăng, 2 người/xe, cần bằng lái "
             "A1 và mũ bảo hiểm · Xe riêng có tài xế: tối thiểu khoảng 500 nghìn/ngày (xe 4 chỗ) hoặc khoảng 9 nghìn/km. "
             "Giá tham khảo từ trang cho thuê tháng 10/2026 – kiểm tra lại khi đặt. Dưới 1 km luôn đi bộ.")]
    khach_chon = KHACH[_tuy_chon.selectbox("Đối tượng khách (giá vé)", list(KHACH),
                                           help="Một số nơi bán vé khác giá: phố cổ Hội An 80.000 / 120.000 đ, Mỹ Sơn "
                                                "khoảng 100.000 / 160.000 đ. Chưa có giá trẻ em, người cao tuổi.")]
    with st.sidebar.expander("✈️ Giờ đến & giờ về (sân bay / ga)"):
        if st.checkbox("Tính theo giờ chuyến bay / tàu", key="co_den_ve"):
            noi_den = st.selectbox("Đến tại", list(DIEM_DV), key="noi_den")
            gio_den = st.time_input("Giờ đến (ngày đầu)", dt.time(10, 30), step=900, key="gio_den")
            noi_ve = st.selectbox("Về từ", list(DIEM_DV), key="noi_ve")
            gio_ve = st.time_input("Giờ khởi hành (ngày cuối)", dt.time(17, 0), step=900, key="gio_ve")
            st.caption("Ra khỏi sân bay sau khoảng 30 phút (ga: 10 phút); có mặt ở sân bay trước giờ bay 90 phút "
                       "(ga: 30 phút). Đến muộn / về sớm thì đêm đầu / đêm cuối ở khu gần sân bay, ga.")
            den_ve = dict(noi_den=DIEM_DV[noi_den], gio_den=gio_den.hour * 60 + gio_den.minute,
                          noi_ve=DIEM_DV[noi_ve], gio_ve=gio_ve.hour * 60 + gio_ve.minute)
    with st.sidebar.expander("👨‍👩‍👧 Đi cùng trẻ em"):
        so_tre_em = int(st.number_input("Số trẻ 6–11 tuổi (tính trong số người)", 0, 10, 0, key="so_tre_em"))
        so_tre_nho = int(st.number_input("Số trẻ dưới 6 tuổi (tính trong số người)", 0, 10, 0, key="so_tre_nho"))
        st.caption("Chỉ những nơi có nguồn giá trẻ em mới được giảm (Đại Nội, Bà Nà, phố cổ Hội An, Ngũ Hành Sơn, một số "
                   "bảo tàng, show Ký ức Hội An); nơi chưa có nguồn tính như người lớn. Show Teh Dar không nhận trẻ dưới "
                   "5 tuổi.")
else:
    st.sidebar.caption(f"Đang dùng mặc định: {HANG_KS[hang]}, ăn {MUC_AN[an].lower()}, đi taxi / Grab. "
                       "Bật chế độ nâng cao để đổi.")
them_yc = dict(den_ve, khach=khach_chon, so_tre_em=so_tre_em, so_tre_nho=so_tre_nho)   # den / ve + doi tuong khach
VUNG.update({r.ten_vung: v for v, r in b.cp.iterrows()})
ten_ma_toan_cuc = {v: k for k, v in VUNG.items()}

ten_ma = {v: k for k, v in VUNG.items()}
_ten_the = ["🔎 Khám phá & lập lịch", "💬 Lập lịch bằng một câu"] + (["📋 Tự chọn (nâng cao)"] if nang_cao else [])
_the = st.tabs(_ten_the)
tab_kp, tab_ai = _the[0], _the[1]
tab_tu_chon = _the[2] if nang_cao else None

# ============================================================================ KHAM PHA (kham_pha.py)
# tim diem den theo cau (nhung cau, huong 2) -> the vung -> the dia diem (Luu) + "nguoi den day cung di" (loc cong tac
# item-to-item tu hanh trinh that) + "danh cho ban" (ho so ca nhan tron pho bien) -> lap lich voi cac diem da luu
CHIP_KP = {"🏖️ Biển đảo": "tôi muốn đi biển, tắm biển, lặn ngắm san hô",
           "⛰️ Núi, săn mây": "leo núi săn mây, ngắm ruộng bậc thang",
           "🏯 Văn hóa, di tích": "tham quan di tích lịch sử, chùa cổ, bảo tàng",
           "🍜 Ẩm thực, chợ": "ăn đặc sản, đi chợ, phố ẩm thực",
           "🛶 Sông nước, miệt vườn": "đi thuyền trên sông, chợ nổi, miệt vườn",
           "🎡 Vui chơi gia đình": "khu vui chơi giải trí cho gia đình có trẻ em"}
st.session_state.setdefault("kp_luu", [])


def tim_kham_pha(cau):
    kp_ = nap_kham_pha(b)
    dc_, cach_ = diem_cosine(cau, list(b.cp.index), xep_lai=False)
    diem_ = {k: s for k, s in dc_.items() if not b.dd[k].get("chi_di_qua_app")}
    xep_ = kp_.xep_vung(diem_, n=6)
    try:                                                 # cau co ten noi ("bien o Quy Nhon") -> noi do len dau
        ma_ = {"da_nang": "da_nang_hoi_an", "hoi_an": "da_nang_hoi_an", "tp_hcm": "tphcm"}
        ten_ = [ma_.get(d, d) for d in getattr(nap_hieu_cau().hieu(cau), "diem_den", [])]
        xep_ = [x for x in xep_ if x[0] in ten_] + [x for x in xep_ if x[0] not in ten_]
        for v_ in ten_:
            if v_ in b.cp.index and v_ not in [x[0] for x in xep_]:
                ds_ = sorted(((s, k) for k, s in diem_.items() if b.dd[k]["vung"] == v_), reverse=True)[:3]
                xep_.insert(0, (v_, float(np.mean([s for s, _ in ds_])) if ds_ else 0.0, [k for _, k in ds_]))
    except Exception:                                     # noqa: BLE001
        pass
    return dict(cau=cau, xep=xep_, diem=diem_, cach=cach_)


def so_thich_chon():
    """nhan chu de nguoi dung chon o buoc 'Ban thich gi?' (rong neu chua chon)."""
    return list(st.session_state.get("so_thich_the") or [])


def dong_hop(the_):
    """dong xanh 'Hop so thich: ...' (bang chung = nhan chu de that cua dia diem)."""
    from kham_pha import THE_CHU_DE
    return ":green[**✓ Hợp sở thích:** " + ", ".join(f"{THE_CHU_DE.get(t, '')} {t}" for t in the_) + "]"


def chip(chu, loai):
    """nhan ly do goi y co mau: hop (so thich) / nguoi (nguoi khac cung di) / xu (nhieu nguoi chon) / tim (khop cau tim)
    / tt (thoi tiet) / mua (canh bao)."""
    import html as _html
    return f"<span class='chip c-{loai}'>{_html.escape(chu)}</span>"


def hang_chip(ds):
    if ds:
        st.markdown("".join(chip(c, l) for c, l in ds), unsafe_allow_html=True)


def tieu_de_ke(chu, phu=""):
    st.markdown(f"<div class='ke'>{chu}</div>" + (f"<div class='ke-phu'>{phu}</div>" if phu else ""),
                unsafe_allow_html=True)


def chip_thoi_tiet(ld):
    """ly do cua mo hinh vung (kham_pha.GoiYVung._ly_do) -> nhan co mau."""
    ra = []
    for x in ld:
        if x.startswith("⚠"):
            ra.append((x.split("(")[0].strip(), "mua"))
        elif "khô ráo" in x:
            ra.append(("☀️ " + x.split("(")[0].strip(), "tt"))
        elif x.startswith("trưa"):
            ra.append(("🌡️ " + x, "tt"))
        else:
            ra.append(("🔥 " + x, "xu"))
    return ra


def the_kp(k, khu, hang_=None, chips=()):
    """the 1 dia diem: anh (Commons, ghi nguon), ten, NHAN LY DO (vi sao goi y), gia, nut Chon."""
    from kham_pha import THE_CHU_DE
    kp_ = nap_kham_pha(b)
    d_ = b.dd[k]
    with st.container(border=True):
        a_ = kp_.anh_cua(k)
        if a_:
            st.image(a_["url"], width="stretch")
            st.markdown(f"<span class='nho' style='font-size:0.7rem'>Ảnh: {a_['tac_gia']} · {a_['giay_phep']} · "
                        f"<a href='{a_['trang']}'>Commons</a></span>", unsafe_allow_html=True)
        st.markdown(f"**{BIEU_TUONG.get(d_['nhom'], '📍')} {d_['ten']}**")
        khop_ = kp_.khop(k, so_thich_chon())
        hang_chip([(f"✓ {THE_CHU_DE.get(t, '')} {t}", "hop") for t in khop_] + [c for c in chips if c[1] != "hop"])
        gia_ = b.gia_1(k, khach_chon)
        st.caption("miễn phí / chưa có giá vé" if not gia_ else f"vé ~{_so_tien(gia_)}")
        da_luu = k in st.session_state["kp_luu"]
        if st.button("💚 Đã chọn" if da_luu else "➕ Chọn", key=f"kp_{khu}_{k}", width="stretch",
                     type="primary" if da_luu else "secondary",
                     help="Bấm lại để bỏ chọn" if da_luu else "Đưa vào chuyến đi – lịch sẽ luôn có điểm này"):
            if da_luu:
                st.session_state["kp_luu"].remove(k)
                hs.w[k] = hs.w.get(k, 0.0) - 1.0
                if abs(hs.w[k]) < 1e-9:
                    hs.w.pop(k)
                nk.ghi("bo_luu", ten=d_["ten"], vung=d_["vung"], hang=hang_, khu=khu)
            else:
                st.session_state["kp_luu"].append(k)
                hs.cap_nhat("giu", k)
                nk.ghi("luu", ten=d_["ten"], vung=d_["vung"], hang=hang_, khu=khu)
                st.session_state["thong_bao"] = (f"Đã chọn {d_['ten']} – xem hàng gợi ý “Vì bạn chọn "
                                                 f"{d_['ten']}” ở trên", "✨")
            luu_hs()
            st.rerun()


def ke_kp(tieu_de, phu, ds, khu, chips_cua, da_hien, n=4):
    """1 HANG goi y dia diem (kieu YouTube): tieu de noi ro LY DO + toi da n the (bo diem da hien o hang tren)."""
    ds = [k for k in ds if k not in da_hien][:n]
    if not ds:
        return []
    tieu_de_ke(tieu_de, phu)
    khoa_ = (khu, tuple(ds))
    if st.session_state.get(f"kp_ghi_{khu}") != khoa_:              # luot hien -> du lieu cho mo hinh phan hoi
        for h_, k in enumerate(ds):
            nk.ghi("hien_kham_pha", ten=b.dd[k]["ten"], vung=b.dd[k]["vung"], hang=h_ + 1, khu=khu)
        st.session_state[f"kp_ghi_{khu}"] = khoa_
    for c_, (h_, k) in zip(st.columns(n), enumerate(ds)):
        with c_:
            the_kp(k, khu, h_ + 1, chips_cua(k))
    da_hien.update(ds)
    return ds


def the_vung(v_, i_, chips, khoa_nut, nguon, dau=False):
    """the 1 diem den: anh, (huy hieu goi y hang dau), ten, NHAN LY DO, nut chon."""
    from kham_pha import THE_CHU_DE
    kp_ = nap_kham_pha(b)
    thich_ = so_thich_chon()
    with st.container(border=True):
        tieu_bieu = (kp_.theo_so_thich(v_, thich_, n=10) if thich_ else []) + kp_.pho_bien(v_, n=10)
        anh_ = next((kp_.anh_cua(k) for k in tieu_bieu if kp_.anh_cua(k)), None)
        if anh_:
            st.image(anh_["url"], width="stretch")
        st.markdown(("<span class='huy-hieu'>🏆 Gợi ý hàng đầu</span> " if dau else "") + f"**{b.ten_vung(v_)}**",
                    unsafe_allow_html=True)
        dem_ = kp_.khop_vung(v_, thich_)[1] if thich_ else {}
        hang_chip([(f"✓ {n} điểm {THE_CHU_DE.get(t, '')} {t.lower()}", "hop") for t, n in dem_.items()] + list(chips))
        st.caption("Nổi bật: " + " · ".join(b.dd[k]["ten"] for k in tieu_bieu[:3]))
        if st.button("Chọn nơi này →", key=f"{khoa_nut}_{v_}", width="stretch"):
            chon_vung(v_, nguon, i_ + 1)
            st.rerun()


def ke_vung(tieu_de, phu, ds, khoa, nguon, cot=3):
    """1 HANG goi y diem den: ds = [(vung, [nhan])]."""
    if not ds:
        return
    tieu_de_ke(tieu_de, phu)
    khoa_ghi = (khoa, tuple(v for v, _ in ds))
    if st.session_state.get(f"kp_ghi_vung_{khoa}") != khoa_ghi:
        for h_, (v_, _) in enumerate(ds):
            nk.ghi("hien_goi_y_vung", vung=v_, hang=h_ + 1, khu=khoa)
        st.session_state[f"kp_ghi_vung_{khoa}"] = khoa_ghi
    cs_ = st.columns(cot)
    for i_, (v_, chips) in enumerate(ds):
        with cs_[i_ % cot]:
            the_vung(v_, i_, chips, f"{khoa}", nguon, dau=i_ == 0)


BUOC = {1: "① Nơi đi", 2: "② Điểm muốn ghé", 3: "③ Thông tin chuyến đi", 4: "④ Lịch trình"}
st.session_state.setdefault("buoc", 1)
st.session_state.setdefault("kp_da_xem", [])
st.session_state.setdefault("kp_them_vung", [])


def sang_buoc(n):
    st.session_state["buoc"] = n
    nk.ghi("sang_buoc", buoc=n)


def thanh_buoc():
    """thanh tien trinh 4 buoc; bam de quay lai buoc da qua (buoc chua du dieu kien thi mo)."""
    co_noi = bool(st.session_state.get("kp_vung") or st.session_state["kp_luu"])
    co_lich = "kq" in st.session_state and st.session_state.get("kq_nguon") == "kham_pha"
    duoc = {1: True, 2: co_noi, 3: co_noi, 4: co_lich}
    for c_, (n, ten) in zip(st.columns(4), BUOC.items()):
        if c_.button(ten, key=f"thanh_buoc_{n}", width="stretch", disabled=not duoc[n],
                     type="primary" if st.session_state["buoc"] == n else "tertiary"):
            sang_buoc(n)
            st.rerun()


def o_ngay(khoa, nhan="📅 Ngày bắt đầu"):
    """o chon ngay di (dung chung moi cach lap lich, luu o st.session_state['ngay_bd'])."""
    def _doi():
        st.session_state["ngay_bd"] = st.session_state[khoa]
        st.session_state["kp_thang"] = st.session_state[khoa].month
    return st.date_input(nhan, value=st.session_state["ngay_bd"], key=khoa, on_change=_doi, format="DD/MM/YYYY",
                         help="Trong 3 ngày tới: lịch dùng dự báo thời tiết thật theo giờ; xa hơn: khí hậu trung bình.")


def chon_vung(v_, nguon, hang_=None):
    st.session_state["kp_vung"] = v_
    xem = [x for x in st.session_state["kp_da_xem"] if x != v_] + [v_]
    st.session_state["kp_da_xem"] = xem[-5:]                          # lich su xem -> hang "Vi ban da xem ..."
    st.session_state["kp_them_vung"] = [x for x in st.session_state["kp_them_vung"] if x != v_]
    nk.ghi("chon_vung_kham_pha", vung=v_, hang=hang_, nguon=nguon)
    sang_buoc(2)


with tab_kp:
    kp = nap_kham_pha(b)
    if "thong_bao" in st.session_state:
        _tb, _bt = st.session_state.pop("thong_bao")
        st.toast(_tb, icon=_bt)
    from kham_pha import KIEU_VN, THE_CHU_DE
    hom_nay = dt.date.today()
    thanh_buoc()
    buoc = st.session_state["buoc"]
    thich = so_thich_chon()
    kq_kp = st.session_state.get("kp_kq")
    luu_ = st.session_state["kp_luu"]
    v_kp = st.session_state.get("kp_vung")

    # ================================================================ BUOC 1: NOI DI (nhieu hang goi y)
    if buoc == 1:
        with st.form("form_tim", border=False):
            c_q, c_b = st.columns([5, 1], vertical_alignment="bottom")
            cau_kp = c_q.text_input("Bạn muốn đi đâu, làm gì?", key="kp_cau",
                                    placeholder="Gõ tự do, vd: tôi muốn đi biển · leo núi săn mây · đi chơi với gia đình")
            bam_tim = c_b.form_submit_button("🔎 Tìm", type="primary", width="stretch")
        if bam_tim and cau_kp.strip():
            with st.spinner("Đang tìm điểm đến phù hợp…"):
                st.session_state["kp_kq"] = kq_kp = tim_kham_pha(cau_kp.strip())
            nk.ghi("tim_kham_pha", cau=cau_kp.strip(), vung=[x[0] for x in kq_kp["xep"]])
        c_s, c_m, c_k = st.columns([3, 1, 1], vertical_alignment="bottom")
        with c_s:
            st.pills("⭐ Bạn thích gì? (không bắt buộc)", list(THE_CHU_DE), selection_mode="multi", key="w_so_thich",
                     default=so_thich_chon(), on_change=_doi_so_thich, format_func=lambda t: f"{THE_CHU_DE[t]} {t}")
            thich = so_thich_chon()
        thang = st.session_state.get("kp_thang") or ngay_bd.month
        c_m.selectbox("Tháng đi", list(range(1, 13)), index=thang - 1, key="w_thang", on_change=_doi_thang,
                      format_func=lambda m: f"Tháng {m}" + (" (tháng này)" if m == hom_nay.month else ""))
        KIEU_CHON = ["Ai cũng được", *KIEU_VN]
        c_k.selectbox("Đi cùng ai?", KIEU_CHON, key="w_kieu",
                      index=KIEU_CHON.index(st.session_state.get("kp_kieu", "Ai cũng được")),
                      on_change=lambda: st.session_state.update(kp_kieu=st.session_state["w_kieu"]))
        kieu_kp = st.session_state.get("kp_kieu")
        kieu_kp = None if kieu_kp in (None, "Ai cũng được") else kieu_kp
        mh_vung = nap_goi_y_vung()
        ung_vung = set(b.cp.index)

        if kq_kp and kq_kp["xep"]:                                 # ---- hang: khop cau tim
            c_t, c_x = st.columns([5, 1], vertical_alignment="bottom")
            with c_t:
                tieu_de_ke(f"🔎 Hợp với “{kq_kp['cau']}”", "so khớp nghĩa câu bạn gõ với mô tả hàng trăm địa điểm")
            if c_x.button("✕ Xóa tìm kiếm", key="kp_xoa_tim", width="stretch"):
                st.session_state.pop("kp_kq", None)
                st.rerun()
            if "chỉ so khớp từ khóa" in kq_kp["cach"]:
                st.caption("⚠️ Máy chủ hiểu nghĩa câu (e5) chưa chạy – đang so khớp theo từ, kết quả kém chính xác hơn.")
            elif "rút gọn" in kq_kp["cach"]:
                st.caption("ℹ️ Máy chủ hiểu nghĩa câu (e5) chưa chạy – đang dùng mô hình hiểu nghĩa rút gọn chạy trên máy.")
            cs = st.columns(3)
            for i_, (v_, s_, minh_) in enumerate(kq_kp["xep"]):
                with cs[i_ % 3]:
                    the_vung(v_, i_, [("🔎 có " + ", ".join(b.dd[k]["ten"] for k in minh_[:2]), "tim")], "kp_xem", "tim",
                             dau=i_ == 0)

        da_xem = [v for v in st.session_state["kp_da_xem"] if v in ung_vung]
        if da_xem:                                                 # ---- hang: vi ban da xem X (mo hinh + vung truoc)
            goc = da_xem[-1]
            ds_ = [(v, [(f"👥 {mh_vung.cung_den(goc, v)} du khách đến {b.ten_vung(goc)} cũng đến đây", "nguoi")]
                    + chip_thoi_tiet(ld)[:1])
                   for v, _, ld in mh_vung.xep(thang, kieu_kp, n=3, chi_vung=ung_vung, truoc=[goc])]
            ke_vung(f"👥 Vì bạn đã xem {b.ten_vung(goc)}", "du khách từng đến đó thường đi tiếp những nơi này "
                    "(mô hình học từ hành trình thật của hàng nghìn du khách)", ds_, "kp_daxem", "da_xem")

        if thich:                                                  # ---- hang: nhieu diem dung so thich
            dem = sorted(((sum(kp.khop_vung(v, thich)[1].values()), v) for v in ung_vung), reverse=True)
            ds_ = [(v, []) for n_, v in dem[:3] if n_ > 0]
            ke_vung("⭐ Nhiều điểm đúng sở thích của bạn", "đếm theo nhãn chủ đề thật của từng địa điểm: "
                    + ", ".join(f"{THE_CHU_DE[t]} {t}" for t in thich), ds_, "kp_sothich", "so_thich")

        try:                                                       # ---- hang: thang nay nhieu nguoi chon
            gyv_ = mh_vung.xep(thang, kieu_kp, n=40, chi_vung=ung_vung)
            if thich:   # co so thich: giu thu tu mo hinh, dua len truoc vung co du diem mang nhan ban chon
                hop_ = [x for x in gyv_ if kp.hop_vung(x[0], thich)]
                gyv_ = hop_ + [x for x in gyv_ if x not in hop_]
        except Exception:                                          # noqa: BLE001 - thieu du lieu -> bo qua muc nay
            gyv_ = []
        so_vung = st.session_state.get("kp_so_vung", 3)
        ke_vung(f"🔥 Tháng {thang}{' (tháng này)' if thang == hom_nay.month else ''}: nơi nhiều du khách chọn"
                + (f" – {kieu_kp.lower()}" if kieu_kp else ""),
                "xếp hạng bằng mô hình học từ lựa chọn thật của hàng nghìn du khách theo tháng, kiểu chuyến đi, khí hậu",
                [(v, chip_thoi_tiet(ld)[:2]) for v, _, ld in gyv_[:so_vung]], "kp_xemt", "thang")
        if so_vung < 9 and st.button("Xem thêm nơi gợi ý", key="kp_them_vung_nut"):
            st.session_state["kp_so_vung"] = so_vung + 3
            st.rerun()
        v_chon = st.selectbox("Hoặc chọn thẳng điểm đến", list(b.cp.index), index=None, format_func=b.ten_vung,
                              placeholder="Gõ hoặc chọn tên nơi muốn đi…", key="kp_chon_thang")
        if v_chon:
            chon_vung(v_chon, "chon_thang")
            st.rerun()

    # ================================================================ BUOC 2: DIEM MUON GHE (nhieu hang goi y)
    elif buoc == 2:
        if not v_kp:
            sang_buoc(1)
            st.rerun()
        c_t, c_d = st.columns([4, 1], vertical_alignment="bottom")
        c_t.markdown(f"### Chọn nơi muốn ghé ở {b.ten_vung(v_kp)}")
        if c_d.button("← Đổi nơi khác", key="kp_doi_noi", width="stretch"):
            sang_buoc(1)
            st.rerun()
        st.caption("Bấm **➕ Chọn** những nơi bạn chắc chắn muốn đi – lịch sẽ luôn có các điểm này. Không chọn cũng được: "
                   "app tự chọn. Mỗi hàng ghi rõ vì sao app gợi ý.")
        da_hien = set(luu_)
        ten_tim = kq_kp["cau"][:30] if kq_kp else ""
        goc_ = [k for k in reversed(luu_) if b.dd[k]["vung"] == v_kp][:1]
        if goc_:                                                    # vi ban chon X -> nguoi den X cung ghe (P(j|i))
            g_ = goc_[0]
            lq_ = [(j, c_) for j, _, c_ in kp.lien_quan(g_, n=12, bo_qua=luu_) if c_ > 0]
            c_lq = dict(lq_)
            ke_kp(f"👥 Vì bạn chọn {b.dd[g_]['ten']}", "những nơi người đến đó cũng ghé trong cùng ngày "
                  "(đếm từ hàng nghìn lịch trình tour và ảnh du lịch thật)", [j for j, _ in lq_], "lien_quan",
                  lambda k: [(f"👥 {c_lq.get(k, 0)} lịch trình có cả 2 điểm", "nguoi")], da_hien)
        if kq_kp:
            khop_ = sorted((k for k in kq_kp["diem"] if b.dd[k]["vung"] == v_kp), key=lambda k: -kq_kp["diem"][k])
            ke_kp(f"🔎 Khớp với “{ten_tim}”", "mô tả địa điểm gần nghĩa nhất với câu bạn gõ", khop_, "khop",
                  lambda k: [("🔎 khớp câu tìm", "tim")], da_hien)
        if thich:
            ke_kp("⭐ Đúng sở thích của bạn", ", ".join(f"{THE_CHU_DE[t]} {t}" for t in thich) + " – theo nhãn chủ đề "
                  "của địa điểm", kp.theo_so_thich(v_kp, thich, n=12, bo_qua=luu_), "so_thich", lambda k: [], da_hien)
        rieng_ = [k for k in kp.danh_cho_ban(hs, v_kp, n=8, bo_qua=luu_) if hs.ly_do(k)]
        ke_kp("✨ Giống những nơi bạn đã thích", "từ các lần Thích / Chọn của bạn", rieng_, "rieng",
              lambda k: [("✨ " + hs.ly_do(k), "hop")], da_hien)
        so_the = st.session_state.get("kp_so_the", 4)
        ke_kp(f"🔥 Được ghé nhiều nhất ở {b.ten_vung(v_kp)}", "theo số ngày tour và số người chụp ảnh tại điểm",
              kp.pho_bien(v_kp, n=40, bo_qua=luu_), "pho_bien",
              lambda k: [(f"🔥 có trong {int(b.so_tour[k])} ngày tour", "xu")] if b.so_tour[k] >= 1 else [], da_hien,
              n=so_the)
        if so_the < 12 and st.button("Xem thêm địa điểm", key="kp_xem_them"):
            st.session_state["kp_so_the"] = so_the + 4
            st.rerun()

        # ---- di them noi khac: mo hinh vung voi 'vung truoc' = noi dang xem
        them_ = st.session_state["kp_them_vung"]
        kieu_ = st.session_state.get("kp_kieu")
        kieu_ = kieu_ if kieu_ in KIEU_VN else None
        di_tiep = [(v, ld) for v, _, ld in nap_goi_y_vung().xep(st.session_state.get("kp_thang") or ngay_bd.month, kieu_,
                                                                 n=6, chi_vung=set(b.cp.index), truoc=[v_kp])
                   if v not in them_][:3]
        if di_tiep:
            tieu_de_ke(f"🧭 Đi thêm nơi khác sau {b.ten_vung(v_kp)}?", "du khách đến đây thường đi tiếp – thêm vào để "
                       "lập lịch nhiều điểm đến")
            for c_, (v_, ld) in zip(st.columns(3), di_tiep):
                with c_, st.container(border=True):
                    st.markdown(f"**{b.ten_vung(v_)}**")
                    hang_chip([(f"👥 {nap_goi_y_vung().cung_den(v_kp, v_)} du khách đến cả 2 nơi", "nguoi")]
                              + chip_thoi_tiet(ld)[:1])
                    if st.button("➕ Thêm vào chuyến đi", key=f"kp_dithem_{v_}", width="stretch"):
                        st.session_state["kp_them_vung"] = them_ + [v_]
                        nk.ghi("them_vung", vung=v_, tu=v_kp)
                        st.session_state["thong_bao"] = (f"Đã thêm {b.ten_vung(v_)} vào chuyến đi", "🧭")
                        st.rerun()
        with st.container(border=True):
            c_l, c_n = st.columns([3, 1], vertical_alignment="center")
            tuyen_ = list(dict.fromkeys([v_kp] + them_ + [b.dd[k]["vung"] for k in luu_]))
            c_l.markdown(f"**Chuyến đi:** {' → '.join(map(b.ten_vung, tuyen_))}"
                         + (f"  \n**Đã chọn {len(luu_)} điểm:** " + " · ".join(b.dd[k]["ten"] for k in luu_) if luu_
                            else "  \nChưa chọn điểm nào – app sẽ tự chọn."))
            if c_n.button("Tiếp tục →" if luu_ else "Bỏ qua, để app chọn →", type="primary", width="stretch",
                          key="kp_tiep_2"):
                sang_buoc(3)
                st.rerun()

    # ================================================================ BUOC 3: THONG TIN CHUYEN DI
    elif buoc == 3:
        them_ = st.session_state["kp_them_vung"]
        tuyen_kp = list(dict.fromkeys(([v_kp] if v_kp else []) + them_ + [b.dd[k]["vung"] for k in luu_]))
        st.markdown(f"### Chuyến đi {' → '.join(map(b.ten_vung, tuyen_kp))}")
        for v_ in them_:
            if st.button(f"✕ Bỏ {b.ten_vung(v_)} khỏi chuyến đi", key=f"kp_bo_vung_{v_}"):
                st.session_state["kp_them_vung"] = [x for x in them_ if x != v_]
                st.rerun()
        if thich:
            st.markdown(":green[⭐ Lịch sẽ ưu tiên: " + ", ".join(f"{THE_CHU_DE[t]} {t}" for t in thich) + "]")
        if luu_:
            st.markdown(f"**Chắc chắn ghé ({len(luu_)}):** " + " · ".join(b.dd[k]["ten"] for k in luu_))
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            ngay_kp = o_ngay("w_ngay_kp")
        mac_dinh = 3 if len(tuyen_kp) == 1 else min(14, 2 * len(tuyen_kp) + 1)    # nhieu noi: ~2 ngay / noi + 1
        nd_kp = c2.number_input("Số ngày", len(tuyen_kp), 14, mac_dinh, key="kp_ngay")
        ng_kp = c3.number_input("Số người", 1, 10, 2, key="kp_nguoi")
        ns_kp = c4.number_input("Ngân sách cả nhóm (triệu đ)", 0.5, 500.0, 8.0, 0.5, key="kp_ns",
                                help="Tổng tối đa cho ở, ăn, vé, đi lại (chưa gồm vé máy bay / tàu tới nơi). "
                                     "Lịch không bao giờ vượt số này.")
        # UOC TINH toi thieu cho o + an (bang chi phi vung cua app, cung bang bo lap lich dung) -> canh bao som
        cp_ = b.cp.loc[tuyen_kp]
        uoc = ((int(nd_kp) - 1) * -(-int(ng_kp) // 2) * float(cp_[f"ks_{hang}"].mean())
               + int(nd_kp) * int(ng_kp) * float(cp_[f"an_{an}"].mean()))
        thap = ns_kp * 1e6 < uoc * 1.15
        (st.warning if thap else st.caption)(
            f"💰 Ước tính riêng ở ({HANG_KS[hang]}) + ăn ({MUC_AN[an].lower()}): khoảng **{_so_tien(uoc)}** – chưa gồm vé "
            f"tham quan và đi lại." + (" Ngân sách đang sát hoặc thấp hơn mức này, nên tăng thêm." if thap else ""))
        b1, b2 = st.columns([1, 3])
        if b1.button("← Quay lại", key="kp_lui_3", width="stretch"):
            sang_buoc(2)
            st.rerun()
        if b2.button("🗓️ Lập lịch trình", type="primary", width="stretch", key="kp_lap"):
            from kham_pha import THE_SANG_NHOM, THE_SANG_BIEN_NUI
            st_kp = {n: 1 for n in NHOM}                          # so thich da chon -> nhom uu tien + the bien / nui
            for t in thich:
                for n in THE_SANG_NHOM.get(t, []):
                    st_kp[n] = 2
            the_kp_ = {THE_SANG_BIEN_NUI[t]: 2 for t in thich if t in THE_SANG_BIEN_NUI}
            yc = YeuCauVN(vung=tuyen_kp[0], so_ngay=int(nd_kp), so_dem=int(nd_kp) - 1, so_nguoi=int(ng_kp),
                          ngan_sach=ns_kp * 1e6, hang_ks=hang, muc_an=an, so_thich=st_kp, the=the_kp_,
                          thu_bat_dau=ngay_kp.weekday(), thang=ngay_kp.month, ngay_bat_dau=ngay_kp.isoformat(),
                          bat_buoc=list(luu_), phuong_tien=pt_chon, **them_yc, **ca_nhan_yc())
            nk.lich_moi()
            nk.ghi("tao_lich", nguon="kham_pha", tuyen=tuyen_kp, so_ngay=int(nd_kp), so_nguoi=int(ng_kp), so_thich=thich,
                   ngan_sach=ns_kp * 1e6, bat_buoc=[b.dd[k]["ten"] for k in luu_])
            with st.spinner("Đang tối ưu lịch trình…"):
                st.session_state["kq"] = (lap_tuyen(b, yc, tuyen_kp), yc)
                st.session_state.update(kq_nguon="kham_pha", bat_buoc_nguoi_dung=list(yc.bat_buoc),
                                        tuyen_lap=(tuyen_kp, None))
                st.session_state.pop("da_chot", None)
                nk.ghi_lich_trinh(st.session_state["kq"][0], b)
            sang_buoc(4)
            st.rerun()

    # ================================================================ BUOC 4: LICH TRINH (hien ngay ben duoi)
    else:
        _yc = st.session_state["kq"][1] if "kq" in st.session_state else None
        if _yc is not None:
            st.markdown(f"**{' → '.join(map(b.ten_vung, st.session_state.get('tuyen_lap', ([_yc.vung], None))[0]))}** · "
                        f"{_yc.so_ngay} ngày · {_yc.so_nguoi} người · ngân sách {_so_tien(_yc.ngan_sach)} · "
                        f"bắt đầu {dt.date.fromisoformat(_yc.ngay_bat_dau):%d/%m/%Y}")
        c1, c2, c3 = st.columns(3)
        if c1.button("✏️ Sửa ngày / người / ngân sách", key="kp_sua_3", width="stretch"):
            sang_buoc(3)
            st.rerun()
        if c2.button("📍 Đổi điểm muốn ghé", key="kp_sua_2", width="stretch"):
            sang_buoc(2)
            st.rerun()
        if c3.button("🔄 Lên chuyến đi mới", key="kp_moi", width="stretch"):
            for k_ in ("kp_vung", "kp_kq", "kq", "kq_nguon", "da_chot", "kp_so_the", "kp_so_vung"):
                st.session_state.pop(k_, None)
            st.session_state["kp_luu"] = []
            st.session_state["kp_them_vung"] = []
            sang_buoc(1)
            st.rerun()


with tab_ai:
    st.markdown("Kể chuyến đi bằng **một câu** (có dấu hoặc không dấu) – mô hình học máy hiểu điểm đến, số ngày, số "
                "người, ngân sách, sở thích, phương tiện, điểm muốn / không muốn ghé.")
    CAU_MAU = {"👨‍👩‍👧 Gia đình có trẻ nhỏ": "Gia đình 4 người có 1 bé 4 tuổi đi Đà Nẵng Hội An 3 ngày 2 đêm, tổng 12 triệu, "
                                             "đi thong thả, thích biển và ẩm thực",
               "🛵 Phượt xe máy tiết kiệm": "2 bạn trẻ phượt Huế 2 ngày bằng xe máy, mỗi người 2 triệu, thích di tích và "
                                            "đồ ăn đường phố",
               "💑 Cặp đôi miền Trung": "Cặp đôi đi Đà Nẵng, Hội An, Huế 5 ngày 4 đêm, 15 triệu cho 2 người, thích biển, "
                                       "phố cổ, không thích leo núi",
               "🏛️ Văn hóa – lịch sử": "Đi Huế 3 ngày một mình, 5 triệu, muốn xem Đại Nội và lăng Tự Đức, thích chùa cổ",
               "🏔️ Miền Bắc": "2 người đi Hà Nội rồi Sa Pa 5 ngày 4 đêm, tổng 16 triệu, thích núi và văn hóa, không thích mua sắm"}
    cm_ = st.columns(len(CAU_MAU))
    for c_, (nhan_, cau_) in zip(cm_, CAU_MAU.items()):
        if c_.button(nhan_, key=f"mau_{nhan_}", width="stretch"):
            st.session_state["cau_nhap"] = cau_
    # am thuc -> uu tien quan ngon (yc.am_thuc), KHONG day lich vao cho
    NHOM_TU_SO_THICH = {"Ẩm thực": [], "Văn hóa & lịch sử": ["Di tích lịch sử", "Bảo tàng & nghệ thuật"],
                        "Mua sắm": ["Chợ & mua sắm"], "Tâm linh": ["Đền, chùa & nhà thờ"],
                        "Thiên nhiên & cảnh quan": ["Thiên nhiên", "Công viên, hồ & cảnh quan"],
                        "Giải trí về đêm": ["Vui chơi giải trí", "Quảng trường, phố & công trình"]}
    MA_UNG_DUNG = {"da_nang": "da_nang_hoi_an", "hoi_an": "da_nang_hoi_an", "tp_hcm": "tphcm"}
    o_ngay("w_ngay_cau")
    cau = st.text_area("Gõ yêu cầu bằng một câu (hoặc bấm một câu mẫu ở trên)", key="cau_nhap",
                       placeholder="Vd: Tôi muốn đi Đà Nẵng 4 ngày 3 đêm, chi phí 8 triệu cho 1 người, thích biển, ẩm thực và chùa cổ "
                                   "văn hóa và mua sắm — hoặc: Đà Nẵng, Hội An, Huế 5 ngày, 2 người, mỗi người 6 triệu")
    if st.button("Hiểu câu và lập lịch", type="primary") and cau.strip():
        yc_cau = nap_hieu_cau().hieu(cau, bo_qua=nap_doc_them(b).ten_trong_cau(cau))
        st.session_state.update(yc_cau=yc_cau, cau_da_hieu=cau, ns_moi_nguoi=bool(yc_cau.ngan_sach_moi_nguoi), can_lap=True)
        st.session_state.pop("chon_ns", None)
        nk.lich_moi()
        nk.ghi("nhap_cau", cau=cau, so_ngay=yc_cau.so_ngay, so_nguoi=yc_cau.so_nguoi, ngan_sach=yc_cau.ngan_sach,
               ngan_sach_moi_nguoi=bool(yc_cau.ngan_sach_moi_nguoi), so_thich=list(yc_cau.so_thich),
               khong_thich=list(yc_cau.khong_thich), diem_den=list(getattr(yc_cau, "diem_den", [])))

    if "yc_cau" in st.session_state:
        # ket qua hieu cau LUU TRONG PHIEN -> van hien sau moi lan trang chay lai; nguoi dung SUA duoc cach hieu ngan sach
        yc_cau, cau_h = st.session_state["yc_cau"], st.session_state["cau_da_hieu"]
        tuyen_c = []
        for d in getattr(yc_cau, "diem_den", []):
            v = MA_UNG_DUNG.get(d, d)
            if v in b.cp.index and v not in tuyen_c:
                tuyen_c.append(v)
        khong_ho_tro = [d for d in getattr(yc_cau, "diem_den", []) if MA_UNG_DUNG.get(d, d) not in b.cp.index]
        # DOC THEM tu cau (doc_cau_them.py): thu tu vung ("tu Da Nang ra Hue"), ten dia diem -> bat buoc / tranh, phuong tien
        doc = nap_doc_them(b)
        vung_cau = [v for v in doc.thu_tu_vung(cau_h) if v in b.cp.index]
        if len(vung_cau) >= len(tuyen_c) and set(tuyen_c) <= set(vung_cau):
            tuyen_c = vung_cau
        bb_cau, tr_cau = doc.dia_diem(cau_h)
        for k in bb_cau:                                       # diem bat buoc o vung chua co trong tuyen -> them vung
            if b.dd[k]["vung"] not in tuyen_c and tuyen_c:
                tuyen_c.append(b.dd[k]["vung"])
        pt_cau = doc.phuong_tien(cau_h)
        from doc_cau_them import tre_em as _tre_em        # tre em trong cau ("1 be 4 tuoi") khi thanh ben de 0
        te_c, tn_c = _tre_em(cau_h)
        them_yc_c = (dict(them_yc, so_tre_em=te_c, so_tre_nho=tn_c)
                     if (te_c or tn_c) and not (them_yc.get("so_tre_em") or them_yc.get("so_tre_nho")) else them_yc)
        pt_dung = pt_cau or pt_chon
        the_cau = {}
        for t_, ls_ in getattr(yc_cau, "the", {}).items():
            if t_ != "chung":
                the_cau[t_] = 0 if "KTHICH" in ls_ and "THICH" not in ls_ else 2 if "THICH" in ls_ else 1
        if yc_cau.ngan_sach and yc_cau.so_nguoi > 1:
            CHON = ["Tổng cho cả nhóm", "Mỗi người"]
            chon = st.radio(f"Số tiền {_so_tien(yc_cau.ngan_sach)} trong câu của bạn là:", CHON, horizontal=True,
                            index=int(st.session_state["ns_moi_nguoi"]), key="chon_ns",
                            help="Hệ thống tự đoán từ câu; nếu đoán sai hãy chọn lại — lịch trình sẽ được lập lại.")
            if (chon == "Mỗi người") != st.session_state["ns_moi_nguoi"]:
                st.session_state.update(ns_moi_nguoi=chon == "Mỗi người", can_lap=True)
                nk.lich_moi()
                nk.ghi("sua_ngan_sach", ngan_sach=yc_cau.ngan_sach, moi_nguoi=chon == "Mỗi người")
        yc_cau.ngan_sach_moi_nguoi = st.session_state["ns_moi_nguoi"]
        st.markdown("**Hệ thống hiểu (mô hình học máy):** " + " · ".join([
            "điểm đến: " + (" → ".join(ten_ma_toan_cuc.get(v, v) for v in tuyen_c) or "?"),
            f"{yc_cau.so_ngay or '?'} ngày {yc_cau.so_dem if yc_cau.so_dem is not None else '?'} đêm",
            f"{yc_cau.so_nguoi} người",
            "ngân sách tối đa: " + (f"{_so_tien(yc_cau.ngan_sach_tong)} cho cả nhóm" if yc_cau.ngan_sach_tong else "?"),
            "thích: " + (", ".join(yc_cau.so_thich) or "—"),
            *(["không thích: " + ", ".join(yc_cau.khong_thich)] if yc_cau.khong_thich else []),
            f"nhịp: {yc_cau.nhip}",
            *([f"phương tiện: {TEN_PHUONG_TIEN[pt_cau]}"] if pt_cau else []),
            *([f"trẻ em: {them_yc_c['so_tre_em']} trẻ 6–11 tuổi, {them_yc_c['so_tre_nho']} trẻ dưới 6 tuổi"]
              if them_yc_c.get("so_tre_em") or them_yc_c.get("so_tre_nho") else []),
            *(["thích " + ", ".join({"bien": "biển, đảo", "nui": "núi, rừng"}[t_] for t_, v_ in the_cau.items() if v_ == 2)]
              if any(v_ == 2 for v_ in the_cau.values()) else []),
            *(["không thích " + ", ".join({"bien": "biển, đảo", "nui": "núi, rừng"}[t_] for t_, v_ in the_cau.items()
                                           if v_ == 0)] if any(v_ == 0 for v_ in the_cau.values()) else []),
            *(["phải ghé: " + ", ".join(b.dd[k]["ten"] for k in bb_cau)] if bb_cau else []),
            *(["tránh: " + ", ".join(b.dd[k]["ten"] for k in tr_cau)] if tr_cau else [])]))
        if nang_cao:
            with st.expander("Các cụm mô hình nhận ra trong câu"):
                st.write([f"{l}: “{s}”" for l, s, _ in yc_cau.cum])
        if khong_ho_tro:
            st.warning("Chưa hỗ trợ: " + ", ".join(khong_ho_tro) + ". Ứng dụng hỗ trợ: " + ", ".join(VUNG) + ".")
        thieu = list(yc_cau.hoi_lai) if tuyen_c else ["Bạn muốn đi đâu (" + ", ".join(VUNG) + ")?"] + \
            [h for h in yc_cau.hoi_lai if "thành phố" not in h]
        if thieu:
            st.info("Cần bổ sung: " + " ".join(thieu) + " — hãy viết lại câu hoặc dùng thẻ “📋 Tự chọn”.")
        elif st.session_state.pop("can_lap", False) or \
                st.session_state.get("pt_da_lap") not in (None, (pt_chon, tuple(them_yc.items()))):
            st.session_state["pt_da_lap"] = (pt_chon, tuple(them_yc.items()))   # doi phuong tien / gio den-ve -> lap lai
            st_c = {n: 1 for n in NHOM}
            chi_the = lambda l_: (bool(the_cau) and all(t_ != "chung" for t_, ls_ in getattr(yc_cau, "the", {}).items()
                                                         if l_ in ls_))
            for g in yc_cau.so_thich:
                if g == "Thiên nhiên & cảnh quan" and chi_the("THICH"):
                    continue                                   # chi thich bien / nui -> uu tien THE, khong ca nhom
                for n in NHOM_TU_SO_THICH.get(g, []):
                    st_c[n] = 2
            for g in yc_cau.khong_thich:
                if g == "Thiên nhiên & cảnh quan" and chi_the("KTHICH"):
                    continue                                   # "khong thich leo nui" -> chi bo nui, KHONG bo bien
                for n in NHOM_TU_SO_THICH.get(g, []):
                    st_c[n] = 0
            so_ngay_c = max(int(yc_cau.so_ngay), len(tuyen_c))
            dc, cach = diem_cosine(cau_h, tuyen_c)
            if dc:
                for h, (k, s_) in enumerate(sorted(dc.items(), key=lambda x: -x[1])[:10]):
                    nk.ghi("hien_goi_y", ten=b.dd[k]["ten"], vung=b.dd[k]["vung"], hang=h + 1, diem=round(s_, 4))
                st.session_state["top_cau"] = (cach, [(b.dd[k]["ten"], s_) for k, s_ in
                                                      sorted(dc.items(), key=lambda x: -x[1])[:5]])
            ngay_di = ngay_bd                                  # ngay di / khach san / an uong: thanh ben (dung chung)
            yc = YeuCauVN(vung=tuyen_c[0], so_ngay=so_ngay_c, so_dem=int(yc_cau.so_dem or so_ngay_c - 1),
                          so_nguoi=int(yc_cau.so_nguoi), ngan_sach=float(yc_cau.ngan_sach_tong), so_thich=st_c,
                          hang_ks=hang, muc_an=an,
                          thu_bat_dau=ngay_di.weekday(), thang=ngay_di.month, ngay_bat_dau=ngay_di.isoformat(),
                          # so diem / ngay gan tour that (3,4): thong tha 3, vua phai 4, day dac 6
                          toi_da_diem={"Thong thả": 3, "Vừa phải": 4, "Dày đặc": 6}.get(yc_cau.nhip, 4), diem_cau=dc,
                          phuong_tien=pt_dung, bat_buoc=list(bb_cau), tranh=list(tr_cau), the=the_cau,
                          am_thuc="Ẩm thực" in yc_cau.so_thich, thong_tha=yc_cau.nhip == "Thong thả", **them_yc_c,
                          **ca_nhan_yc())
            with st.spinner("Đang tối ưu lịch trình…"):
                st.session_state["kq"] = (lap_tuyen(b, yc, tuyen_c), yc)
                st.session_state["kq_nguon"] = "cau"
                st.session_state["bat_buoc_nguoi_dung"] = list(yc.bat_buoc)
                st.session_state["tuyen_lap"] = (tuyen_c, None)
                st.session_state.pop("da_chot", None)
                nk.ghi_lich_trinh(st.session_state["kq"][0], b)
        if st.session_state.get("top_cau") and not thieu:
            cach, top = st.session_state["top_cau"]
            st.markdown(f"**Địa điểm có mô tả khớp nhất với câu của bạn** (điểm khớp 0–1 từ cosine, {cach}): " +
                        " · ".join(f"{t} ({s_:.2f})" for t, s_ in top))


if tab_tu_chon is not None:
    with tab_tu_chon:
        st.markdown("##### 1. Chuyến đi")
        o_ngay("w_ngay_tc")
        TUYEN_MAU = {"Đà Nẵng – Hội An – Huế": ["da_nang_hoi_an", "hue"], "Huế – Đà Nẵng – Hội An": ["hue", "da_nang_hoi_an"],
                     "Hà Nội – Ninh Bình – Hạ Long": ["ha_noi", "ninh_binh", "ha_long"], "Hà Nội – Sa Pa": ["ha_noi", "sa_pa"],
                     "Huế – Phong Nha": ["hue", "phong_nha"], "Nha Trang – Đà Lạt": ["nha_trang", "da_lat"],
                     "Quy Nhơn – Phú Yên": ["quy_nhon", "phu_yen"],
                     "Huế – Đà Nẵng – Hội An – Quy Nhơn": ["hue", "da_nang_hoi_an", "quy_nhon"],
                     "TP.HCM – Mỹ Tho – Cần Thơ": ["tphcm", "my_tho_ben_tre", "can_tho"],
                     "TP.HCM – Vũng Tàu – Phan Thiết": ["tphcm", "vung_tau", "phan_thiet"],
                     "Hà Nội – Mai Châu – Mộc Châu": ["ha_noi", "mai_chau", "moc_chau"], "Hà Nội – Hà Giang": ["ha_noi", "ha_giang"],
                     "Cần Thơ – Châu Đốc – Hà Tiên – Phú Quốc": ["can_tho", "chau_doc", "ha_tien", "phu_quoc"],
                     "Quy Nhơn – Lý Sơn": ["quy_nhon", "ly_son"], "Tự chọn": []}
        # chi giu tuyen ma moi vung deu duoc ho tro (ban 3 vung chinh: Da Nang - Hoi An, Hue)
        TUYEN_MAU = {k: v for k, v in TUYEN_MAU.items() if all(x in b.cp.index for x in v)}
        che_do = st.radio("Kiểu chuyến đi", ["Một điểm đến", "Tuyến nhiều điểm đến"], horizontal=True)
        if che_do == "Một điểm đến":
            tuyen = [VUNG[st.selectbox("Điểm đến", list(VUNG))]]
        else:
            mau_t = st.selectbox("Tuyến gợi ý", list(TUYEN_MAU))
            tuyen = st.multiselect("Các điểm đến (theo thứ tự đi)", list(VUNG.values()), default=TUYEN_MAU[mau_t],
                                   format_func=ten_ma.get)
            if not tuyen:
                st.warning("Chọn ít nhất một điểm đến.")
                tuyen = [VUNG[list(VUNG)[0]]]
        c2, c3, c4 = st.columns(3)
        so_ngay = c2.number_input("Tổng số ngày", len(tuyen), 14, max(len(tuyen), 3 if len(tuyen) == 1 else 2 * len(tuyen) + 1))
        so_dem = c3.number_input("Tổng số đêm", 0, 14, max(0, int(so_ngay) - 1))
        so_nguoi = c4.number_input("Số người", 1, 10, 1)
        ngay_moi_vung = None
        if len(tuyen) > 1:
            goi_y_ngay = chia_ngay(b, tuyen, int(so_ngay))
            cot = st.columns(len(tuyen))
            ngay_moi_vung = [cot[i].number_input(f"Số ngày ở {ten_ma[v]}", 1, 14, int(goi_y_ngay[i]), key=f"nv_{v}")
                             for i, v in enumerate(tuyen)]
            if sum(ngay_moi_vung) != so_ngay:
                st.warning(f"Tổng số ngày các nơi ({sum(ngay_moi_vung)}) khác tổng số ngày ({so_ngay}) — sẽ dùng cách chia tự động.")
                ngay_moi_vung = None
        ngan_sach_tr = st.number_input("Ngân sách tổng (triệu đồng)", 0.5, 500.0, 8.0, 0.5,
                                       help="Tổng tiền cho cả nhóm: lưu trú, ăn uống, vé tham quan, di chuyển trong vùng và "
                                            "giữa các điểm đến (chưa gồm vé máy bay/tàu từ nơi ở của bạn đến điểm đầu tiên).")

        st.markdown("##### 2. Bạn thích gì?")
        thich = st.multiselect("Rất thích", list(SO_THICH_NHANH), default=["Văn hóa – lịch sử", "Ẩm thực – mua sắm"])
        with st.expander("Tuỳ chọn thêm"):
            khong = st.multiselect("Không muốn đi loại", NHOM)
            ds_vung = [k for v in tuyen for k in b.dia_diem_vung(v)]
            ten = {k: f"{b.dd[k]['ten']} ({ten_ma[b.dd[k]['vung']]})" for k in ds_vung}
            bat_buoc = st.multiselect("Nhất định phải ghé", ds_vung, format_func=ten.get)
            tranh = st.multiselect("Không muốn ghé", [k for k in ds_vung if k not in bat_buoc], format_func=ten.get)
            c1, c2, c3 = st.columns(3)
            gio_bd = c1.time_input("Bắt đầu mỗi ngày", dt.time(8, 0))
            gio_kt = c2.time_input("Kết thúc mỗi ngày", dt.time(22, 0))
            toi_da = c3.slider("Số điểm tối đa / ngày", 2, 8, 4, help="Tour thực tế trung bình 3–4 điểm / ngày")
            gom_td = st.checkbox("Gồm cả điểm ít nổi tiếng (gợi ý từ dữ liệu tour, thông tin giá/giờ là ước lượng)", True)

        so_thich = {n: 1 for n in NHOM}
        for t in thich:
            for n in SO_THICH_NHANH[t]:
                so_thich[n] = 2
        for n in khong:
            so_thich[n] = 0

        if st.button("Tạo lịch trình", type="primary", width="stretch"):
            yc = YeuCauVN(vung=tuyen[0], so_ngay=int(so_ngay), so_dem=int(so_dem), so_nguoi=int(so_nguoi),
                          ngan_sach=ngan_sach_tr * 1e6, hang_ks=hang, muc_an=an, so_thich=so_thich,
                          thu_bat_dau=ngay_bd.weekday(), thang=ngay_bd.month, ngay_bat_dau=ngay_bd.isoformat(), gio_bat_dau=gio_bd.hour * 60 + gio_bd.minute,
                          gio_ket_thuc=gio_kt.hour * 60 + gio_kt.minute, bat_buoc=list(bat_buoc), tranh=list(tranh),
                          toi_da_diem=int(toi_da), gom_tu_dong=gom_td, phuong_tien=pt_chon, **them_yc, **ca_nhan_yc())
            nk.lich_moi()
            nk.ghi("tao_lich", tuyen=tuyen, so_ngay=int(so_ngay), so_dem=int(so_dem), so_nguoi=int(so_nguoi),
                   ngan_sach=ngan_sach_tr * 1e6, hang_ks=hang, muc_an=an, so_thich=thich, khong=khong,
                   bat_buoc=[b.dd[k]["ten"] for k in bat_buoc], tranh=[b.dd[k]["ten"] for k in tranh], ngay_bd=ngay_bd)
            with st.spinner("Đang tối ưu lịch trình…"):
                st.session_state["kq"] = (lap_tuyen(b, yc, tuyen, ngay_moi_vung), yc)
                st.session_state["kq_nguon"] = "tu_chon"
                st.session_state["bat_buoc_nguoi_dung"] = list(yc.bat_buoc)
                st.session_state["tuyen_lap"] = (tuyen, ngay_moi_vung)
                st.session_state.pop("da_chot", None)
                nk.ghi_lich_trinh(st.session_state["kq"][0], b)


if "kq" in st.session_state and st.session_state.get("hanh_dong"):
    # nguoi dung bam Doi / Khong thich tren mot dia diem -> ghi lai, them vao danh sach tranh va LAP LAI lich trinh
    loai, ma_bo, i_ngay, thu_tu = st.session_state.pop("hanh_dong")
    kq_cu, yc_cu = st.session_state["kq"]
    nk.ghi(loai, ten=b.dd[ma_bo]["ten"], vung=b.dd[ma_bo]["vung"], ngay=i_ngay, thu_tu=thu_tu)
    hs.cap_nhat("giu" if loai == "them" else loai, ma_bo)            # cap nhat ho so hanh vi
    luu_hs()
    thay = b.goi_y_thay_the(kq_cu, i_ngay, ma_bo, yc_cu) if loai == "doi" else []
    # DOI: diem mo hinh hanh vi xep dau (diem hay duoc ghe TIEP sau cac diem truoc no) thanh diem bat buoc
    # THAY DOI TOI THIEU: giu cac diem dang co trong lich (bat buoc), chi them / bo / doi DUNG 1 diem -> mot thao tac
    # khong xao tron ca chuyen (truoc: lap lai tu dau voi ho so moi -> them 1 diem lam doi 8 diem)
    _cu_ds = [x["ma"] for n_ in kq_cu["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
    if loai == "them":                                               # them diem goi y rieng vao lich
        _he = hs.he_so()
        _ung = [k for k in _cu_ds if b.dd[k]["vung"] == b.dd[ma_bo]["vung"] and hs.w.get(k, 0) <= 0
                and k not in st.session_state.get("bat_buoc_nguoi_dung", [])]
        _khu = b.khu_o(b.dd[ma_bo]["vung"])
        if _khu and any(b.khu_cua(_khu, k) == b.khu_cua(_khu, ma_bo) for k in _ung):
            _ung = [k for k in _ung if b.khu_cua(_khu, k) == b.khu_cua(_khu, ma_bo)]
        _bo = min(_ung, key=lambda k: (_he.get(k, 1.0), b.so_tour[k])) if _ung else None   # diem kem hop gu nhat
        yc_moi = dataclasses.replace(yc_cu, bat_buoc=[k for k in dict.fromkeys(list(yc_cu.bat_buoc) + _cu_ds)
                                                      if k != _bo] + [ma_bo], **ca_nhan_yc())
    else:
        _giu = [k for k in dict.fromkeys(list(yc_cu.bat_buoc) + _cu_ds) if k != ma_bo]
        yc_moi = dataclasses.replace(yc_cu, tranh=list(yc_cu.tranh) + [ma_bo], bat_buoc=_giu, **ca_nhan_yc())
    if thay:
        nk.ghi("goi_y_thay", ten=b.dd[ma_bo]["ten"], goi_y=[b.dd[k]["ten"] for k, _ in thay])
    tuyen_l, nmv = st.session_state.get("tuyen_lap", ([yc_cu.vung], None))
    _dat = lambda kq_: {x["ma"]: i for i, n_ in enumerate(kq_["ngay"]) for x in n_["lich"] if x.get("loai_nut") == "dia_danh"}
    kq_moi, _thay_duoc = None, None
    with st.spinner(f"Đang lập lại lịch trình {'có' if loai == 'them' else 'không có'} {b.dd[ma_bo]['ten']}…"):
        for k_, _ in thay:                     # DOI: thu lan luot diem mo hinh hanh vi goi y, giu diem DAU TIEN xep duoc
            y_ = dataclasses.replace(yc_moi, bat_buoc=list(yc_moi.bat_buoc) + [k_])
            kq_ = lap_tuyen(b, y_, tuyen_l, nmv)
            if k_ in _dat(kq_):
                kq_moi, yc_moi, _thay_duoc = kq_, y_, k_
                break
        if kq_moi is None:
            kq_moi = lap_tuyen(b, yc_moi, tuyen_l, nmv)
    st.session_state["kq"] = (kq_moi, yc_moi)
    st.session_state.pop("da_chot", None)
    nk.lich_moi()
    nk.ghi_lich_trinh(kq_moi, b)
    _cu, _moi = set(_cu_ds), _dat(kq_moi)
    _vao = [b.dd[k]["ten"] for k in _moi if k not in _cu and k != ma_bo]
    if loai == "them":                                               # bao ro: diem them roi vao ngay nao, thay diem nao
        if ma_bo in _moi:
            _mat = [b.dd[k]["ten"] for k in _cu - set(_moi)]
            st.toast(f"Đã thêm {b.dd[ma_bo]['ten']} vào ngày {_moi[ma_bo] + 1}" +
                     (f"; thay cho: {', '.join(_mat)}" if _mat else ""))
        else:                                                        # khong xep duoc -> giu lich cu
            st.session_state["kq"] = (kq_cu, yc_cu)
            st.toast(f"Không xếp được {b.dd[ma_bo]['ten']} vào lịch (thời gian / ngân sách / giờ mở cửa) – giữ lịch cũ.")
    elif _thay_duoc is not None:
        st.toast(f"Đã đổi {b.dd[ma_bo]['ten']} → {b.dd[_thay_duoc]['ten']} (mô hình hành vi: điểm hay được ghé tiếp)")
    else:
        st.toast(("Đã đổi " if loai == "doi" else "Đã bỏ ") + b.dd[ma_bo]["ten"] +
                 (f" → {', '.join(_vao)}" if _vao else " (không có điểm thay vừa khung giờ – ngày đó nhẹ hơn)"))

if "kq" in st.session_state and (st.session_state.get("kq_nguon") != "kham_pha" or st.session_state.get("buoc") == 4):
    kq, yc = st.session_state["kq"]
    st.divider()
    if kq.get("loi"):
        st.error(kq["loi"])
        if kq.get("goi_y"):
            st.info("Các lựa chọn vừa ngân sách: " + "; ".join(kq["goi_y"]) + ". Hoặc tăng ngân sách / giảm số đêm.")
        else:
            st.info("Không có hạng khách sạn / mức ăn nào vừa ngân sách — hãy tăng ngân sách hoặc rút ngắn chuyến đi.")
    else:
        # ---------- DU BAO DONG: so du bao luc lap lich voi du bao moi nhat (lam moi moi gio) -> de nghi lap lai
        if yc.ngay_bat_dau and any(n_.get("thoi_tiet") for n_ in kq["ngay"]):
            from thoi_tiet import ngay_du_bao, thay_doi
            doi_ = []
            for i_, n_ in enumerate(kq["ngay"]):
                ngay_ = dt.date.fromisoformat(yc.ngay_bat_dau) + dt.timedelta(days=i_)
                ds_ = thay_doi(n_.get("thoi_tiet"), ngay_du_bao(n_.get("vung", yc.vung), ngay_))
                if ds_:
                    doi_.append(f"{ngay_:%d/%m}: " + ", ".join(ds_))
            if doi_:
                st.warning("🔄 **Dự báo thời tiết đã thay đổi** kể từ lúc lập lịch – " + "; ".join(doi_))
                if st.button("Lập lại lịch theo dự báo mới", type="primary"):
                    tuyen_l, nmv = st.session_state.get("tuyen_lap", ([yc.vung], None))
                    with st.spinner("Đang lập lại lịch theo dự báo mới…"):
                        st.session_state["kq"] = (lap_tuyen(b, yc, tuyen_l, nmv), yc)
                    nk.lich_moi()
                    nk.ghi_lich_trinh(st.session_state["kq"][0], b)
                    st.rerun()
        cd = kq["co_dinh"]
        nhieu = "tuyen" in kq
        for cb in kq.get("canh_bao", []):                      # mua mua bao / nang nong
            st.warning(cb, icon="🌦️")
        st.markdown("## 🗓️ Lịch trình của bạn")
        c1, c2, c3 = st.columns(3)
        c1.metric("Ngân sách", _so_tien(kq["ngan_sach"]))
        c2.metric("Dự kiến chi", _so_tien(kq["tong"]), f"{kq['tong'] / kq['ngan_sach']:.0%} ngân sách", delta_color="off")
        c3.metric("Còn dư", _so_tien(kq["con_du"]))
        # ---------- DIEU APP CAM KET: tong chi <= ngan sach (rang buoc cung cua bo toi uu), muc do co nguon cua gia ve,
        # diem da tranh vi an toan (mua bao / bien dong) -> nguoi dung biet lich dang tin den dau
        _dd_lich = [x for n_ in kq["ngay"] for x in n_.get("lich", []) if x.get("loai_nut") == "dia_danh"]
        # gia UOC LUONG: diem toan quoc ghi "Chua co gia ve co nguon" trong ghi chu; diem 3 vung: muc tin cay chi la
        # "uoc luong..." / "chua xac minh". Gia uoc luong = 0 (nhom thuong mien phi) khong tinh la "tinh muc cao"
        _uoc = [x for x in _dd_lich if x.get("gia_ve", 0) > 0 and (
            "Chưa có giá" in str(x.get("ghi_chu", "")) or
            str(x.get("tin_cay", "")) in ("ước lượng", "ước lượng theo loại", "chưa xác minh", "ước lượng thận trọng"))]
        _an_toan = {}
        for n_ in kq["ngay"]:
            _an_toan.update(n_.get("tranh_an_toan", {}))
        _thich = so_thich_chon()
        if _thich and _dd_lich:                        # TONG KET: bao nhieu diem trong lich mang nhan chu de ban chon
            from kham_pha import THE_CHU_DE as _TCD
            _kp = nap_kham_pha(b)
            _hop = [x for x in _dd_lich if _kp.khop(x["ma"], _thich)]
            _dem = {t: sum(1 for x in _dd_lich if t in _kp.the[x["ma"]]) for t in _thich}
            st.info(f"⭐ **{len(_hop)}/{len(_dd_lich)} điểm trong lịch hợp sở thích của bạn** – " +
                    " · ".join(f"{_TCD.get(t, '')} {n} điểm {t.lower()}" for t, n in _dem.items() if n) +
                    (". Các điểm còn lại được thêm vì hay được đi cùng, gần đường hoặc vừa giờ / ngân sách."
                     if len(_hop) < len(_dd_lich) else "."))
        st.success(f"✅ Không vượt ngân sách: dự kiến {_so_tien(kq['tong'])} ≤ {_so_tien(kq['ngan_sach'])}, "
                   f"đã giữ {_so_tien(kq['du_phong'])} dự phòng."
                   + (f" Đã tránh {len(_an_toan)} điểm vì thời tiết / an toàn." if _an_toan else ""))
        from xuat_lich import tao_ics, tao_van_ban, link_ban_do
        x1, x2 = st.columns(2)
        x1.download_button("📅 Thêm vào lịch điện thoại", tao_ics(kq, yc, set(b.gia_thuyen)).encode("utf-8"),
                           file_name="lich_trinh.ics", mime="text/calendar", width="stretch",
                           help="File .ics – mở trên điện thoại / Google Calendar / Outlook: mỗi điểm thành một sự kiện")
        x2.download_button("📝 Tải về để chia sẻ (Zalo, email)",
                           tao_van_ban(kq, yc, b.ten_vung, set(b.gia_thuyen)).encode("utf-8"),
                           file_name="lich_trinh.md", mime="text/markdown", width="stretch")
        # chi tiet chi phi / khach san / nguon: GOM vao 1 muc thu gon (nguoi dung binh thuong khong can doc ngay)
        chi_tiet = st.expander("💰 Chi tiết chi phí, khách sạn, nguồn dữ liệu")
        with chi_tiet:
            if _dd_lich:
                st.markdown(f"🏷️ **Giá vé:** {len(_dd_lich) - len(_uoc)}/{len(_dd_lich)} điểm trong lịch có giá theo nguồn "
                            f"hoặc miễn phí; {len(_uoc)} điểm chưa có nguồn được **tính mức cao** để không thiếu tiền"
                            + (f" ({', '.join(x['ten'] for x in _uoc[:4])}{'…' if len(_uoc) > 4 else ''})." if _uoc else "."))
            if _an_toan:
                st.markdown("🛡️ **Đã tránh vì an toàn:** " + "; ".join(f"{t} – {l}" for t, l in list(_an_toan.items())[:5])
                            + ("…" if len(_an_toan) > 5 else ""))
        bua_bo = (f"; trừ {cd['bua_bo']} bữa không ăn trong chuyến (đến muộn / đã ra sân bay)"
                  if cd.get("bua_bo") else "")
        if nhieu:
            st.markdown("**Tuyến:** " + " → ".join(f"{ten_ma[v]} ({d} ngày, {dm} đêm)" for v, d, dm in
                                                  zip(kq["tuyen"], kq["ngay_moi_vung"], kq["dem_moi_vung"])))
        if nhieu:
            dong = [("Lưu trú", f"{yc.so_dem} đêm × {cd['so_phong']} phòng ({HANG_KS[yc.hang_ks]}), giá theo từng nơi",
                     cd["luu_tru"]),
                    ("Ăn uống", f"{yc.so_ngay} ngày × {yc.so_nguoi} người ({MUC_AN[yc.muc_an]}), giá theo từng nơi" + bua_bo,
                     cd["an_uong"]),
                    ("Di chuyển giữa các điểm đến", "; ".join(f"{c['phuong_tien']} ~{c['km']} km" for c in kq["chuyen"]),
                     cd["lien_tinh"])]
        else:
            dong = [("Lưu trú", f"{yc.so_dem} đêm × {cd['so_phong']} phòng × {_so_tien(cd['gia_phong'])} "
                                f"({HANG_KS[yc.hang_ks]})", cd["luu_tru"]),
                    ("Ăn uống", f"{yc.so_ngay} ngày × {yc.so_nguoi} người × {_so_tien(cd['an_nguoi_ngay'])} "
                                f"({MUC_AN[yc.muc_an]})" + bua_bo, cd["an_uong"])]
        dong += [("Vé tham quan", f"{yc.so_nguoi} người" + (
                     f" (gồm {yc.so_tre_em} trẻ 6–11 tuổi, {yc.so_tre_nho} trẻ dưới 6 tuổi)"
                     if yc.so_tre_em or yc.so_tre_nho else "") + (", giá khách quốc tế" if yc.khach == "quoc_te" else ""), sum(n["tien_ve"] for n in kq["ngay"])),
                 ("Di chuyển trong vùng", {"taxi": "taxi theo bảng giá GrabCar 4 chỗ; ≤ 1 km đi bộ",
                                           "xe_may": "xăng xe máy theo km; ≤ 1 km đi bộ",
                                           "xe_rieng": "xe riêng có tài xế theo km; ≤ 1 km đi bộ"}.get(yc.phuong_tien, ""),
                  sum(n["tien_xe"] for n in kq["ngay"])),
                 *([("Thuê xe theo ngày", {"xe_may": "khoảng 130 nghìn/xe/ngày, 2 người/xe",
                                            "xe_rieng": "phần bù cho đủ mức tối thiểu khoảng 500 nghìn/ngày"}[yc.phuong_tien],
                     sum(n.get("thue_xe", 0.0) for n in kq["ngay"]))] if yc.phuong_tien != "taxi" else []),
                 ("Dự phòng (giữ lại)", "5% ngân sách, không chi", kq["du_phong"])]
        with chi_tiet:
            bang = pd.DataFrame(dong, columns=["Khoản", "Cách tính", "Số tiền"])
            bang["Số tiền"] = bang["Số tiền"].map(_so_tien)
            st.dataframe(bang, hide_index=True, width="stretch")
            st.markdown(f"**🏨 Gợi ý khách sạn {HANG_KS[yc.hang_ks]} vừa ngân sách**")
            for vg in (kq["tuyen"] if nhieu else [yc.vung]):
                gia_max = float(b.cp.loc[vg, f"ks_{yc.hang_ks}"])
                ds_ks = b.goi_y_khach_san(vg, yc.hang_ks, gia_max)
                if not ds_ks:
                    st.markdown(f"**{ten_ma.get(vg, vg)}**")
                    st.caption("Chưa có dữ liệu khách sạn cho vùng này.")
                    continue
                if pd.notna(ds_ks[0]["gia"]):
                    st.markdown(f"**{ten_ma.get(vg, vg)}** — hạng {HANG_KS[yc.hang_ks]}, giá phòng/đêm ≤ "
                                f"{_so_tien(gia_max)} (mức đã tính trong ngân sách)")
                else:
                    st.markdown(f"**{ten_ma.get(vg, vg)}** — chưa có dữ liệu giá khách sạn ở vùng này: dưới đây là nơi ở "
                                f"được đánh giá nhiều trên TripAdvisor, **chưa lọc theo hạng và giá** "
                                f"(ngân sách đã tính {_so_tien(gia_max)}/đêm)")
                kb = pd.DataFrame([{"Khách sạn": k["ten"], "Hạng": f"{int(k['sao'])} sao" if pd.notna(k["sao"]) else "—",
                                    "Khu vực": k["khu"], "Điểm đánh giá": f"{k['diem']:.1f}/10" if pd.notna(k["diem"]) else "—",
                                    "Giá/đêm": _so_tien(k["gia"]) if pd.notna(k["gia"]) else "chưa có giá",
                                    "Nguồn": k["nguon"]} for k in ds_ks])
                st.dataframe(kb, hide_index=True, width="stretch")
            if any("Hội An" in str(n.get("ks_cuoi", ("",))[0]) for n in kq["ngay"]):
                st.caption("Khu Hội An: chưa có dữ liệu khách sạn có giá (bộ dữ liệu giá chỉ có Đà Nẵng) — giá phòng "
                           "trong ngân sách dùng mức chung của vùng; hãy kiểm tra giá thực tế khi đặt.")
        dem_o = [n["ks_cuoi"][0] for n in kq["ngay"][:yc.so_dem] if n.get("ks_cuoi")]
        if len(set(dem_o)) > 1:                                  # KHU O: doi khach san giua chuyen (Da Nang -> Hoi An)
            nhom_dem, i0 = [], 0
            for i in range(1, len(dem_o) + 1):
                if i == len(dem_o) or dem_o[i] != dem_o[i0]:
                    nhom_dem.append(f"đêm {i0 + 1}" + (f"–{i}" if i - i0 > 1 else "") + f": {dem_o[i0]}")
                    i0 = i
            st.info("🏨 **Nơi ở theo khu** (bớt chạy qua lại ~30 km mỗi ngày): " + " · ".join(nhom_dem))
        tabs = st.tabs([f"Ngày {i + 1} · {TEN_THU[n['thu']]}" + (f" · {ten_ma[n['vung']]}" if nhieu else "")
                        for i, n in enumerate(kq["ngay"])])
        for tab, n in zip(tabs, kq["ngay"]):
            with tab:
                if n.get("loi"):
                    st.warning(n["loi"])
                    continue
                if n.get("di_chuyen"):
                    dc = n["di_chuyen"]
                    st.info(f"🚌 **Di chuyển {dc['tu']} → {dc['den']}** bằng {dc['phuong_tien']}: {dc['gio_di']} → "
                            f"{dc['gio_den']} (~{dc['km']} km, {_so_tien(dc['tien'])} cho cả nhóm). {dc['ghi_chu']}."
                            + (" Ăn trưa trên đường." if dc.get("ghe") else ""))
                if n["so_diem"] == 0 and not n.get("di_chuyen"):
                    st.info("Đã đi hết các điểm phù hợp ở những ngày trước — ngày tự do: nghỉ ngơi, mua sắm, "
                            "ăn uống quanh khách sạn.")
                tt = n.get("thoi_tiet")
                if tt:                                           # DU BAO THUC TE (WeatherAPI.com) cho ngay nay
                    dong_ = (f"**Dự báo:** {tt['mo_ta']} · mưa {tt['mua_mm']:.0f} mm (khả năng {tt['p_mua']:.0%}) · "
                             f"{tt['tmin']:.0f}–{tt['tmax']:.0f} °C · gió {tt['gio']:.0f} km/h"
                             + (f" · sóng {tt['song']:.1f} m" if tt.get("song") is not None else ""))
                    if tt.get("gio_mua"):
                        dong_ += " · **giờ mưa:** " + ", ".join(f"{a // 60}–{b // 60}h" for a, b in tt["gio_mua"])
                    dieu_ = []
                    if (tt.get("muc_mua") or 0) >= 0.25:
                        dieu_.append(f"giảm ưu tiên điểm ngoài trời, ưu tiên điểm trong nhà (mức mưa {tt['muc_mua']:.2f})")
                    if tt.get("gio_mua"):
                        dieu_.append("biển, thiên nhiên, công viên được xếp ngoài giờ mưa")
                    if tt["nang_nong"]:
                        dieu_.append("tránh xếp điểm ngoài trời 11:00–14:00 (nắng nóng ≥ 35 °C)")
                    if tt["bien_dong"]:
                        dieu_.append("không xếp đảo / đi thuyền ra biển (biển động)")
                    (st.warning if dieu_ else st.info)(dong_ + ((" — " + "; ".join(dieu_)) if dieu_ else ""))
                    if tt.get("theo_gio"):                       # dai kha nang mua theo gio (7h - 22h)
                        o_ = "".join("🟦" if p_ >= 0.7 and mm_ >= 1 else "🟨" if p_ >= 0.4 and mm_ >= 0.2 else "⬜"
                                     for g_, p_, mm_, *_ in tt["theo_gio"] if 7 <= g_ <= 22)
                        st.caption(f"Mưa theo giờ 7h→22h: {o_} (🟦 mưa ≥ 1 mm/giờ, khả năng ≥ 70% · 🟨 có thể mưa nhỏ)")
                u_bd = link_ban_do(n)
                if u_bd:
                    st.link_button("🗺️ Mở đường đi ngày này trên Google Maps", u_bd)
                thue = (f" · gồm thuê {TEN_PHUONG_TIEN.get(n.get('phuong_tien'), '')} cả ngày {_so_tien(n['thue_xe'])}"
                        if n.get("thue_xe") else "")
                st.caption(f"Chi trong ngày (vé + đi lại): {_so_tien(n['chi_phi'])}{thue}")
                for ten_bb, ly_do in n["bat_buoc_bi_bo"].items():
                    st.warning(f"Không xếp được **{ten_bb}**: {ly_do}")
                c1, c2 = st.columns([1.05, 1])
                with c1:
                    the_ngay(n, kq["ngay"].index(n))
                with c2:
                    if n["so_diem"]:
                        st.plotly_chart(ve_ban_do(n), width="stretch")
        # ---------- GOI Y THEM CHO LICH NAY: loc cong tac P(j|i) tu cac diem DANG CO trong lich -> nut Them vao lich
        _kp = nap_kham_pha(b)
        _trong = {x["ma"] for n_ in kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"}
        _diem, _vi = {}, {}
        for i_ in _trong:
            for j_, s_, c_ in _kp.lien_quan(i_, n=10, bo_qua=_trong | set(yc.tranh)):
                if c_ > 0:
                    _diem[j_] = _diem.get(j_, 0.0) + s_
                    _vi.setdefault(j_, []).append(i_)
        _top = sorted(_diem, key=lambda j: -_diem[j])[:4]
        if _top:
            tieu_de_ke("➕ Gợi ý thêm cho lịch này", "người đến các điểm trong lịch của bạn cũng hay ghé những nơi này "
                       "(đếm từ lịch trình thật) – bấm để thêm, app tự sắp lại giờ và giữ trong ngân sách")
            _khoa = (st.session_state.get("ma_lich", 0), tuple(_top))
            if st.session_state.get("them_lich_da_ghi") != _khoa:
                for h_, j_ in enumerate(_top):
                    nk.ghi("hien_kham_pha", ten=b.dd[j_]["ten"], vung=b.dd[j_]["vung"], hang=h_ + 1, khu="them_lich")
                st.session_state["them_lich_da_ghi"] = _khoa
            for c_, j_ in zip(st.columns(4), _top):
                with c_, st.container(border=True):
                    st.markdown(f"**{BIEU_TUONG.get(b.dd[j_]['nhom'], '📍')} {b.dd[j_]['ten']}**")
                    hang_chip([(f"👥 người đến {b.dd[_vi[j_][0]]['ten']} cũng ghé", "nguoi")]
                              + [(f"✓ {t}", "hop") for t in _kp.khop(j_, so_thich_chon())])
                    if st.button("➕ Thêm vào lịch", key=f"them_lq_{st.session_state.get('ma_lich', 0)}_{j_}",
                                 width="stretch"):
                        st.session_state["hanh_dong"] = ("them", j_, 0, 0)
                        st.rerun()
        # ---------- GOI Y RIENG THEO HANH VI cua nguoi dung trong app
        if not hs.rong:
            with st.container(border=True):
                st.markdown("#### 🎯 Gợi ý riêng cho bạn (học từ các lần Thích / Không thích / Đổi / Chốt của bạn)")
                from ca_nhan_hoa import goi_y_rieng
                gy_ = [x for x in goi_y_rieng(b, hs, kq, yc, n=8) if x["ma"] not in _top][:5]   # khong lap hang tren
                _khoa_gy = (st.session_state.get("ma_lich", 0), tuple(x["ma"] for x in gy_))
                if gy_ and st.session_state.get("gy_da_ghi") != _khoa_gy:     # luot hien (1 lan / bo goi y) -> nhan am
                    for h_, x in enumerate(gy_):                               # yeu cho mo hinh phan hoi
                        nk.ghi("hien_goi_y_rieng", ten=x["ten"], vung=b.dd[x["ma"]]["vung"], hang=h_ + 1)
                    st.session_state["gy_da_ghi"] = _khoa_gy
                for x in gy_:
                    ve_ = "vé miễn phí" if x["tien"] <= 0 else "vé ~" + f"{x['tien']:,.0f}".replace(",", ".") + " đ"
                    g1, g2 = st.columns([4, 1])
                    g1.markdown(f"**{x['ten']}** <span class='nho'>· {x['ly_do']} · {x['nhom']} · ~{x['phut']} phút · "
                                f"cách khách sạn ~{x['km']:.0f} km · {ve_}</span>", unsafe_allow_html=True)
                    if g2.button("➕ Thêm vào lịch", key=f"them_{st.session_state.get('ma_lich', 0)}_{x['ma']}"):
                        st.session_state["hanh_dong"] = ("them", x["ma"], 0, 0)
                        st.rerun()
                if gy_:
                    st.caption("Bấm “Thêm” thì app lập lại lịch có điểm đó; nếu hết chỗ, một điểm ít hợp hơn sẽ được thay "
                               "và app sẽ báo điểm nào.")
                else:
                    st.caption("Chưa có điểm nào vừa hợp gu bạn vừa đi được trong chuyến này – hãy Thích / Không thích "
                               "thêm vài điểm để app hiểu bạn hơn.")
                gu_ = hs.mo_ta_gu()
                if gu_:
                    st.caption("App hiểu là bạn " + gu_ + ".")
                if nk.bat and not st.session_state.get("ma_nguoi"):
                    if st.button("💾 Ghi nhớ sở thích của tôi cho lần sau"):
                        import uuid as _uuid
                        st.session_state["ma_nguoi"] = _uuid.uuid4().hex[:12]
                        luu_hs()
                        st.query_params["u"] = st.session_state["ma_nguoi"]
                        st.rerun()
                elif st.session_state.get("ma_nguoi"):
                    st.caption(f"Sở thích đang được ghi nhớ – mở lại app bằng đường dẫn có `?u={st.session_state['ma_nguoi']}` "
                               "(chỉ lưu tên các điểm bạn thích / không thích, không lưu thông tin cá nhân).")
                elif not nk.bat:
                    st.caption("Muốn ghi nhớ sở thích cho lần sau, hãy đánh dấu đồng ý ghi lại thao tác ở đầu trang.")
        st.caption("Giá vé, giờ mở cửa, chi phí ăn ở và di chuyển liên tỉnh là thông tin tra cứu tháng 10/2026 hoặc ước "
                   "lượng (ghi rõ mức tin cậy) — hãy kiểm tra lại trước khi đi.")
        with chi_tiet:
            st.markdown("**📚 Nguồn dữ liệu của lịch trình này**")
            _ds = [x for n_ in kq["ngay"] for x in n_["lich"] if x.get("loai_nut") == "dia_danh"]
            _xm = sum(1 for x in _ds if "đối chiếu" in str(b.dd[x["ma"]]["muc_tin_cay"]))
            _tv = kq.get("tuyen") or [yc.vung]
            _kh = [(v_, b.khi_hau(v_, yc.thang)) for v_ in _tv]
            _tt = "; ".join(f"{b.ten_vung(v_)} mưa TB {k_['mua_tb_mm']:.0f} mm, ~{k_['p_mua']:.0%} số ngày mưa to, "
                            f"~{k_['p_nong']:.0%} số ngày ≥ 35 °C" for v_, k_ in _kh if k_)
            st.markdown(
                f"- **Giá vé / giờ mở cửa:** {_xm}/{len(_ds)} điểm trong lịch đã đối chiếu web (có link nguồn trong "
                "từng điểm); còn lại ước lượng theo loại điểm.\n"
                "- **Quãng đường:** đường bộ thật từ OpenStreetMap (OSRM) giữa điểm, khách sạn, sân bay, ga, quán ăn; "
                "điểm lên bằng cáp treo / thuyền (Bà Nà, Cù Lao Chàm, đầm phá) dùng đường chim bay × hệ số vòng đo từ dữ "
                "liệu. Thời gian đi theo tốc độ nội thành ước lượng (22 km/h, đường dài 35 km/h).\n"
                + (f"- **Thời tiết tháng {yc.thang}:** {_tt} (Open-Meteo / ERA5, trung bình 2015–2024).\n" if _tt else "")
                + "- **Điểm hay đi cùng nhau, mô hình gợi ý:** học từ 614 ngày lịch trình tour công ty và ảnh du khách "
                "(YFCC); hồ sơ sở thích học từ thao tác của bạn trong app.")

        # ---------- chot lich trinh + danh gia + khao sat (du lieu cho huong 1 va danh gia nguoi dung)
        st.divider()
        if not st.session_state.get("da_chot"):
            if st.button("✅ Tôi chọn lịch trình này", type="primary"):
                st.session_state["da_chot"] = True
                nk.ghi_lich_trinh(kq, b, loai="chot")
                for n_ in kq["ngay"]:
                    for x_ in n_["lich"]:
                        if x_.get("loai_nut") == "dia_danh":
                            hs.cap_nhat("chot", x_["ma"])
                luu_hs()
                st.rerun()
        else:
            st.success("Bạn đã chọn lịch trình này. Cảm ơn bạn!")
            st.markdown("**Bạn chấm lịch trình này mấy sao?**")
            sao = st.feedback("stars", key=f"sao_{st.session_state.get('ma_lich', 0)}")
            if sao is not None and st.session_state.get("sao_da_ghi") != (st.session_state.get("ma_lich"), sao):
                nk.ghi("danh_gia", sao=sao + 1)
                hs.cham_sao([x_["ma"] for n_ in kq["ngay"] for x_ in n_["lich"] if x_.get("loai_nut") == "dia_danh"],
                            sao + 1)
                luu_hs()
                st.session_state["sao_da_ghi"] = (st.session_state.get("ma_lich"), sao)
            if nk.bat and not st.session_state.get("da_khao_sat"):
                with st.expander("📝 Phiếu khảo sát ngắn (khoảng 3 phút) — giúp đánh giá đồ án", expanded=True):
                    with st.form("khao_sat"):
                        st.markdown("**Phần 1.** Mức đồng ý: 1 = rất không đồng ý … 5 = rất đồng ý")
                        sus = [st.radio(f"{i + 1}. {c}", [1, 2, 3, 4, 5], index=None, horizontal=True, key=f"sus_{i}")
                               for i, c in enumerate(SUS)]
                        st.markdown("**Phần 2.** Về gợi ý của ứng dụng (1 = rất kém … 5 = rất tốt)")
                        hai_long = st.radio("Mức hài lòng chung với lịch trình", [1, 2, 3, 4, 5], index=None,
                                            horizontal=True)
                        hop_st = st.radio("Các điểm gợi ý hợp với sở thích của bạn", [1, 2, 3, 4, 5], index=None,
                                          horizontal=True)
                        hop_ns = st.radio("Chi phí hợp với ngân sách bạn nhập", [1, 2, 3, 4, 5], index=None,
                                          horizontal=True)
                        se_dung = st.radio("Bạn sẽ dùng ứng dụng này cho chuyến đi thật", [1, 2, 3, 4, 5], index=None,
                                           horizontal=True)
                        cau_mm = st.text_area("**Phần 3.** Hãy viết 2–3 câu mô tả chuyến đi Đà Nẵng / Hội An / Huế bạn "
                                              "mong muốn (mỗi câu một dòng), vd: muốn ngắm hoàng hôn trên sông và ăn "
                                              "bún bò")
                        gop_y = st.text_area("Góp ý thêm (không bắt buộc)")
                        if st.form_submit_button("Gửi phiếu"):
                            thieu = [i + 1 for i, v in enumerate(sus) if v is None]
                            thieu2 = None in (hai_long, hop_st, hop_ns, se_dung)
                            if thieu or thieu2:
                                st.warning("Bạn còn thiếu: " + ", ".join(f"câu {i}" for i in thieu) +
                                           (" và phần 2" if thieu2 else ""))
                            else:
                                nk.ghi_khao_sat(sus, hai_long, hop_st, hop_ns, se_dung, cau_mm.strip(), gop_y.strip())
                                st.session_state["da_khao_sat"] = diem_sus(sus)
                                st.rerun()
            elif st.session_state.get("da_khao_sat"):
                st.info(f"Đã nhận phiếu khảo sát (điểm SUS của bạn: {st.session_state['da_khao_sat']:.0f}/100). "
                        "Cảm ơn bạn!")
            elif not nk.bat:
                st.caption("Đánh dấu ô đồng ý ở đầu trang nếu bạn muốn tham gia khảo sát.")

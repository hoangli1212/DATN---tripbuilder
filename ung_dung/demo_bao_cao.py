# -*- coding: utf-8 -*-
"""
DEMO BAO CAO - 2 HUONG AI CUA DO AN (ban rut gon cua app_vn.py, chi giu 2 bai toan):
  (1) GOI Y DIEM DEN TIEP THEO - LightGBM LambdaMART hoc tu hanh trinh that (train/huong1_hanh_vi/train_hanh_vi_toan_quoc.py,
      results/hanh_vi_toan_quoc.md): biet cac diem da di (theo thu tu), gio, mua -> xep hang diem nen ghe tiep.
  (2) SO KHOP CAU VOI DIA DIEM - e5 tinh chinh toan quoc + TF-IDF (train/huong2_cosine, results/cosine_vong3_tong_hop.md):
      cau nguoi dung -> dia diem co mo ta gan nghia nhat.
Giao dien: kieu cong cu nghien cuu - khong bieu tuong cam xuc, chu trung tinh, so lieu dang bang.
CHAY (tu thu muc tripbuilder\\ung_dung; huong 2 can may chu nhung cau nhung_cau_server.py):
    ..\\.venv\\Scripts\\streamlit.exe run demo_bao_cao.py --server.port 8501
"""
import html
import json
import math
import os
import urllib.request

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lap_lich_vn import BoLapLichVN, F_VECTOR

HERE = os.path.dirname(os.path.abspath(__file__))
TQ_TRAIN = os.path.join(os.path.dirname(HERE), "du_lieu_train", "toan_quoc")
CHINH, PHU, VACH, NHAN = "#1f2933", "#6b7280", "#e5e7eb", "#1d5fa8"

st.set_page_config(page_title="Gợi ý điểm tham quan – demo", layout="wide")
st.markdown(f"""<style>
html, body, [class*="css"] {{font-family: "Segoe UI", system-ui, -apple-system, sans-serif;}}
.block-container {{max-width: 1180px; padding-top: 2rem;}}
h1 {{font-size: 1.55rem !important; font-weight: 600 !important; letter-spacing: -0.01em; margin-bottom: 0 !important;}}
h3, h4 {{font-weight: 600 !important;}}
.phu {{color: {PHU}; font-size: 0.88rem;}}
.dau-trang {{border-bottom: 1px solid {VACH}; padding-bottom: 0.7rem; margin-bottom: 0.4rem;}}
.chuoi {{font-size: 0.95rem; color: {CHINH}; padding: 0.55rem 0.8rem; background: #f6f7f9; border-radius: 6px;
        border: 1px solid {VACH};}}
.chuoi b {{color: {NHAN}; font-weight: 600;}}
.dong {{padding: 0.55rem 0 0.6rem 0; border-bottom: 1px solid {VACH};}}
.ten {{font-weight: 600; color: {CHINH};}}
.hang {{display: inline-block; width: 1.6rem; color: {PHU}; font-variant-numeric: tabular-nums;}}
.vach-diem {{height: 4px; background: {VACH}; border-radius: 2px; margin: 0.35rem 0 0.3rem 1.6rem; width: 60%;}}
.vach-diem > div {{height: 4px; background: {NHAN}; border-radius: 2px;}}
.bang-chung {{color: {PHU}; font-size: 0.84rem; margin-left: 1.6rem; font-variant-numeric: tabular-nums;}}
div[data-testid="stButton"] button {{border-radius: 6px; font-weight: 500;}}
</style>""", unsafe_allow_html=True)


# ============================================================================ nap du lieu / mo hinh (1 lan)
@st.cache_resource(show_spinner="Đang nạp dữ liệu và mô hình…")
def nap():
    b = BoLapLichVN()
    # so lan du khach di THANG tu diem a sang diem b trong hanh trinh that (bang chung hien canh goi y)
    ht = pd.read_csv(os.path.join(TQ_TRAIN, "hanh_trinh.csv"), encoding="utf-8-sig", usecols=["trail_id"])
    lg = pd.read_csv(os.path.join(TQ_TRAIN, "luot_ghe.csv"), encoding="utf-8-sig", usecols=["trail_id", "thu_tu", "ma_dd"])
    lg = lg[lg.trail_id.isin(ht.trail_id)].sort_values(["trail_id", "thu_tu"])
    chi_so = {}
    for k, d in enumerate(b.dd):
        m = int(float(d["ma_dd"]))
        if m >= 0:
            chi_so.setdefault(m, k)
    chuyen = {}
    for _, g in lg.groupby("trail_id").ma_dd:
        ks = [chi_so[int(m)] for m in g if int(m) in chi_so]
        for a, c in zip(ks[:-1], ks[1:]):
            if a != c:
                chuyen[(a, c)] = chuyen.get((a, c), 0) + 1
    return b, chuyen


@st.cache_resource(show_spinner="Đang nạp vector mô tả địa điểm…")
def nap_vector():
    from sklearn.feature_extraction.text import TfidfVectorizer
    z = np.load(F_VECTOR, allow_pickle=True)
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(z["tai_lieu"])
    return dict(vec=z["vec"], ten=z["ten"], vung=z["vung"], tl=z["tai_lieu"], a=float(z["a_lai"]), tf=tf,
                T=tf.transform(z["tai_lieu"]), mo_hinh=os.path.basename(str(z["mo_hinh"])))


def goi_may_chu(du_lieu, cho=30):
    req = urllib.request.Request("http://127.0.0.1:8765/nhung", data=json.dumps(du_lieu).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=cho).read())


def km(b, i, j):
    a, c = b.dd[i], b.dd[j]
    p1, p2 = math.radians(float(a["lat"])), math.radians(float(c["lat"]))
    h = (math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) *
         math.sin(math.radians(float(c["lon"]) - float(a["lon"])) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(min(1.0, h)))


def so_vn(x, chu_so=1):
    return f"{x:.{chu_so}f}".replace(".", ",")


def ban_do(b, chuoi, goi_y):
    fig = go.Figure()
    if chuoi:
        fig.add_trace(go.Scattermap(lat=[b.dd[k]["lat"] for k in chuoi], lon=[b.dd[k]["lon"] for k in chuoi],
                                    mode="lines+markers+text", text=[str(i + 1) for i in range(len(chuoi))],
                                    textposition="top center", marker=dict(size=11, color="#1f2933"),
                                    line=dict(width=2, color="#1f2933"), name="Hành trình",
                                    hovertext=[b.dd[k]["ten"] for k in chuoi], hoverinfo="text"))
    if goi_y:
        fig.add_trace(go.Scattermap(lat=[b.dd[k]["lat"] for k in goi_y], lon=[b.dd[k]["lon"] for k in goi_y],
                                    mode="markers+text", text=[str(i + 1) for i in range(len(goi_y))],
                                    textposition="bottom center", marker=dict(size=10, color=NHAN),
                                    name="Gợi ý", hovertext=[b.dd[k]["ten"] for k in goi_y], hoverinfo="text"))
    pts = chuoi + goi_y
    if pts:
        fig.update_layout(map=dict(style="carto-positron", zoom=11.5,
                                   center=dict(lat=float(np.mean([b.dd[k]["lat"] for k in pts])),
                                               lon=float(np.mean([b.dd[k]["lon"] for k in pts])))))
    fig.update_layout(height=400, margin=dict(l=0, r=0, t=0, b=0), legend=dict(orientation="h", y=1.04, x=0))
    return fig


b, CHUYEN = nap()
VUNG = list(b.cp.index)
st.session_state.setdefault("chuoi", [])
st.session_state.setdefault("vung_h1", "hue")

st.markdown("<div class='dau-trang'><h1>Gợi ý điểm tham quan du lịch Việt Nam</h1>"
            "<span class='phu'>Demo hai mô-đun của đề tài · dữ liệu 1.301 địa điểm, 33 vùng, 13.122 hành trình thật"
            "</span></div>", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["Gợi ý điểm tiếp theo", "Tìm địa điểm theo mô tả"])

# ============================================================================ HUONG 1
with tab1:
    st.markdown("<span class='phu'>Mô hình xếp hạng LightGBM (LambdaMART) học từ lịch trình tour và ảnh du lịch: "
                "biết các điểm đã đi theo thứ tự, dự đoán điểm nên ghé tiếp.</span>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.6, 1, 1])
    vung = c1.selectbox("Vùng", VUNG, index=VUNG.index(st.session_state["vung_h1"]), format_func=b.ten_vung, key="w_vung")
    if vung != st.session_state["vung_h1"]:
        st.session_state.update(vung_h1=vung, chuoi=[])
    gio = c2.slider("Giờ", 7, 21, 9)
    thang = c3.selectbox("Tháng", list(range(1, 13)), index=9, format_func=lambda m: f"Tháng {m}")
    mua = (thang - 1) // 3
    ung_vung = [k for k in b.dia_diem_vung(vung) if k not in b.chi_di_qua and b.hv.ma[k] >= 0]
    chuoi = st.session_state["chuoi"]

    if not chuoi:
        pb = sorted(ung_vung, key=lambda k: -b.hv.so_nguoi[k])
        k0 = st.selectbox("Điểm xuất phát", pb, format_func=lambda k: f"{b.dd[k]['ten']} ({b.dd[k]['nhom'].lower()})",
                          index=None, placeholder="Chọn điểm bắt đầu")
        if k0 is not None:
            st.session_state["chuoi"] = [k0]
            st.rerun()
        st.caption("Chọn điểm xuất phát để xem gợi ý. Bấm “Chọn” ở một gợi ý để đi tiếp; mô hình xếp hạng lại theo "
                   "toàn bộ chuỗi điểm đã đi.")
    else:
        cc, cb1, cb2 = st.columns([6, 1.1, 1], vertical_alignment="center")
        cc.markdown("<div class='chuoi'>Hành trình: " + " › ".join(
            f"<b>{i + 1}</b>&nbsp;{html.escape(b.dd[k]['ten'])}" for i, k in enumerate(chuoi)) + "</div>",
            unsafe_allow_html=True)
        if cb1.button("Bỏ điểm cuối", disabled=len(chuoi) < 2, width="stretch"):
            st.session_state["chuoi"] = chuoi[:-1]
            st.rerun()
        if cb2.button("Làm lại", width="stretch"):
            st.session_state["chuoi"] = []
            st.rerun()
        cuoi = chuoi[-1]
        d = b.hv.diem([k for k in ung_vung if k not in chuoi], chuoi, gio, mua)
        top = sorted(d, key=lambda k: -d[k])[:10]
        lo, hi = (min(d[k] for k in top), max(d[k] for k in top)) if top else (0, 1)
        col_l, col_r = st.columns([1.2, 1], gap="large")
        with col_l:
            st.markdown(f"#### Nên đi tiếp sau {b.dd[cuoi]['ten']}")
            for i, k in enumerate(top):
                n_ch = CHUYEN.get((cuoi, k), 0)
                bc = [f"{n_ch} lượt đi thẳng từ điểm hiện tại" if n_ch else "chưa có lượt đi thẳng",
                      f"{so_vn(km(b, cuoi, k))} km", f"{int(b.hv.so_nguoi[k])} lượt ghé"]
                a1, a2 = st.columns([5, 1], vertical_alignment="center")
                a1.markdown(f"<div class='dong'><span class='hang'>{i + 1}</span><span class='ten'>"
                            f"{html.escape(b.dd[k]['ten'])}</span> <span class='phu'>· {b.dd[k]['nhom'].lower()}</span>"
                            f"<div class='vach-diem'><div style='width:{100 * (d[k] - lo) / max(hi - lo, 1e-9):.0f}%'>"
                            f"</div></div><div class='bang-chung'>{' · '.join(bc)}</div></div>", unsafe_allow_html=True)
                if a2.button("Chọn", key=f"di_{k}", width="stretch"):
                    st.session_state["chuoi"] = chuoi + [k]
                    st.rerun()
            st.caption("Vạch xanh: điểm mô hình, chuẩn hóa trong 10 gợi ý (gợi ý 1 = đầy, gợi ý 10 = trống). Số liệu bên dưới "
                       "đếm từ hành trình thật, hiển thị để đối chiếu, không phải đầu vào trực tiếp của mô hình.")
        with col_r:
            st.plotly_chart(ban_do(b, chuoi, top[:5]), width="stretch")
            st.markdown("**So sánh với phương pháp cơ sở** <span class='phu'>(5 gợi ý đầu)</span>", unsafe_allow_html=True)
            con = [k for k in ung_vung if k not in chuoi]
            pb5 = sorted(con, key=lambda k: -b.hv.so_nguoi[k])[:5]
            gan5 = sorted(con, key=lambda k: km(b, cuoi, k))[:5]
            st.dataframe(pd.DataFrame({"LightGBM": [b.dd[k]["ten"] for k in top[:5]],
                                       "Phổ biến": [b.dd[k]["ten"] for k in pb5],
                                       "Gần nhất": [b.dd[k]["ten"] for k in gan5]}, index=range(1, 6)), width="stretch")
            st.caption("Danh sách “Phổ biến” không đổi theo vị trí hiện tại; “Gần nhất” bỏ qua hành vi của du khách.")

    with st.expander("Kết quả đánh giá mô hình"):
        st.dataframe(pd.DataFrame([("LightGBM", 0.428, 0.894, 0.651), ("Markov (điểm trước → sau)", 0.376, 0.812, 0.582),
                                   ("Đi cùng chuyến", 0.305, 0.827, 0.549), ("Phổ biến", 0.202, 0.724, 0.442),
                                   ("Gần nhất", 0.118, 0.485, 0.279)],
                                  columns=["Phương pháp", "Hit@1", "Hit@10", "NDCG@10"]), hide_index=True, width="stretch")
        st.caption("Tập kiểm tra C: 2.994 lần dự đoán, trung bình 69 ứng viên mỗi lần. Chia tập theo người (A học, "
                   "B chọn siêu tham số, C báo cáo một lần). Chi tiết: results/hanh_vi_toan_quoc.md.")

# ============================================================================ HUONG 2
with tab2:
    st.markdown("<span class='phu'>Mô hình nhúng câu multilingual-e5 tinh chỉnh trên câu mô tả tour toàn quốc, kết hợp TF-IDF: tìm "
                "địa điểm có mô tả gần nghĩa nhất với câu người dùng.</span>", unsafe_allow_html=True)
    v = nap_vector()
    MAU = ["ngắm hoàng hôn trên biển và ăn hải sản", "tìm hiểu lịch sử triều Nguyễn, thăm lăng tẩm",
           "đi chợ đêm, ăn vặt đường phố", "chùa cổ yên tĩnh để chiêm bái", "leo núi ngắm mây, ruộng bậc thang"]
    c1, c2 = st.columns([3, 1.2])
    cau = c1.text_input("Mô tả điều bạn muốn", key="cau_h2", placeholder="Ví dụ: ngắm hoàng hôn trên biển và ăn hải sản")
    vung2 = c2.selectbox("Phạm vi", ["(cả nước)"] + VUNG, format_func=lambda x: "Cả nước" if x == "(cả nước)" else b.ten_vung(x),
                         key="vung_h2")
    st.pills("Câu ví dụ", MAU, key="mau_h2", label_visibility="collapsed",   # callback chay TRUOC khi ve o nhap cau
             on_change=lambda: st.session_state.update(cau_h2=st.session_state["mau_h2"] or st.session_state.get("cau_h2", "")))
    xep_lai = st.checkbox("Xếp hạng lại 10 kết quả đầu bằng cross-encoder (bge-reranker-v2-m3)", value=False)
    if cau.strip():
        m = np.ones(len(v["ten"]), bool) if vung2 == "(cả nước)" else (v["vung"] == vung2)
        try:
            q = np.array(goi_may_chu({"cau": cau})["vec"], np.float32)
            cos = v["vec"] @ q
        except Exception:                                             # noqa: BLE001
            cos = None
            st.warning("Máy chủ nhúng câu chưa chạy, kết quả chỉ dùng TF-IDF. Chạy nhung_cau_server.py để có kết quả đầy đủ.")
        tfc = (v["T"] @ v["tf"].transform([cau]).T).toarray().ravel()
        zz = lambda x: (x - x[m].mean()) / (x[m].std() + 1e-9)
        s = zz(tfc) if cos is None else v["a"] * zz(cos) + (1 - v["a"]) * zz(tfc)
        idx = np.where(m)[0]
        top = idx[np.argsort(-s[idx])][:10]
        if xep_lai and cos is not None:
            try:
                rr = np.array(goi_may_chu({"rerank": {"cau": cau, "tai_lieu": [str(v["tl"][i]) for i in top]}}, 60)["diem"])
                top = top[np.argsort(-rr)]
            except Exception:                                         # noqa: BLE001
                st.caption("Máy chủ chưa nạp reranker, giữ thứ tự cũ.")
        smin, smax = s[idx].min(), s[idx].max()
        chi_so = {(d["ten"], d["vung"]): k for k, d in enumerate(b.dd)}
        if vung2 == "(cả nước)":                                       # vung phu hop nhat = TB 3 dia diem khop nhat
            theo = {}
            for i in idx:
                theo.setdefault(v["vung"][i], []).append(s[i])
            xv = sorted(((np.mean(sorted(x)[-3:]), vv) for vv, x in theo.items() if len(x) >= 3), reverse=True)[:5]
            st.markdown("**Vùng phù hợp:** " + ", ".join(b.ten_vung(vv) for _, vv in xv))
        bang = []
        for h, i in enumerate(top):
            k = chi_so.get((v["ten"][i], v["vung"][i]))
            bang.append({"#": h + 1, "Địa điểm": v["ten"][i], "Vùng": b.ten_vung(v["vung"][i]),
                         "Loại": b.dd[k]["nhom"] if k is not None else "",
                         "Độ khớp": round(float((s[i] - smin) / max(smax - smin, 1e-9)), 2),
                         "Cosine e5": round(float(cos[i]), 3) if cos is not None else None,
                         "Cosine TF-IDF": round(float(tfc[i]), 3)})
        st.dataframe(pd.DataFrame(bang), hide_index=True, width="stretch",
                     column_config={"Độ khớp": st.column_config.ProgressColumn(min_value=0, max_value=1, format="%.2f")})
        st.caption(f"Độ khớp = {so_vn(v['a'])} × e5 + {so_vn(1 - v['a'])} × TF-IDF, chuẩn hóa trong phạm vi tìm. "
                   "e5 nắm nghĩa của câu kể cả khi không trùng từ; TF-IDF nắm từ khóa trùng.")
        with st.expander("Mô tả của 3 địa điểm đầu"):
            for h, i in enumerate(top[:3]):
                st.markdown(f"**{h + 1}. {v['ten'][i]}**")
                st.markdown(f"<span class='phu'>{html.escape(str(v['tl'][i])[:600])}"
                            f"{'…' if len(str(v['tl'][i])) > 600 else ''}</span>", unsafe_allow_html=True)
        k1 = chi_so.get((v["ten"][top[0]], v["vung"][top[0]]))
        if k1 is not None and b.hv.ma[k1] >= 0 and st.button(f"Dùng “{v['ten'][top[0]]}” làm điểm xuất phát ở thẻ Gợi ý "
                                                             f"điểm tiếp theo"):
            st.session_state.update(vung_h1=b.dd[k1]["vung"], chuoi=[k1],
                                    da_chuyen=f"Đã đặt “{v['ten'][top[0]]}” làm điểm xuất phát. Mở thẻ Gợi ý điểm tiếp "
                                              f"theo để xem kết quả.")
            st.session_state.pop("w_vung", None)
            st.rerun()                                     # ve lai the 1 voi diem xuat phat moi
        if "da_chuyen" in st.session_state:
            st.success(st.session_state.pop("da_chuyen"))

    with st.expander("Kết quả đánh giá mô hình"):
        st.dataframe(pd.DataFrame([("e5 tinh chỉnh toàn quốc + TF-IDF (đang dùng)", 0.741, 0.618), ("PhoBERT tinh chỉnh 3 vùng + TF-IDF (cũ)", 0.696, 0.608), ("PhoBERT gốc + TF-IDF", 0.696, 0.584),
                                   ("e5 / bge-m3 + TF-IDF", 0.689, 0.573), ("Chỉ TF-IDF", 0.641, 0.498)],
                                  columns=["Phương pháp", "MRR (câu tour)", "nDCG@5 (câu người dùng)"]),
                     hide_index=True, width="stretch")
        st.caption("3.634 câu mô tả tour và 80 câu người dùng trong tập kiểm tra. e5 đo ở vòng 3 (chưa đo sạch). Chi tiết: results/cosine_vong3_tong_hop.md.")

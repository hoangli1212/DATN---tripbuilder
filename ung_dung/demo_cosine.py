# -*- coding: utf-8 -*-
"""
DEMO HUONG 2 - nhap mot cau, xep hang dia diem theo do tuong dong cosine (e5 tinh chinh toan quoc + TF-IDF).
Can may chu nhung_cau_server.py (venv_sthgcn, cong 8765).
CHAY (tu tripbuilder\\ung_dung):  ..\\.venv\\Scripts\\streamlit.exe run demo_cosine.py --server.port 8503
"""

import html
import json
import os
import re
import urllib.request

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer

HERE = os.path.dirname(os.path.abspath(__file__))
MAY_CHU = "http://127.0.0.1:8765/nhung"
A_LAI = 0.9                       # mac dinh; vector_dia_diem.npz (ban 3 vung) luu a_lai rieng
VD = {"Huế": ("hue", "muốn ngắm hoàng hôn trên sông và đi chùa cổ"),
      "Lăng vua": ("hue", "xem lăng vua có nội thất khảm sành sứ cầu kỳ"),
      "Bà Nà": ("da_nang_hoi_an", "chụp ảnh cây cầu có đôi bàn tay khổng lồ nâng đỡ"),
      "Hội An": ("da_nang_hoi_an", "tối đi dạo phố cổ thả đèn hoa đăng trên sông"),
      "Sơn Trà": ("da_nang_hoi_an", "muốn ngắm tượng Phật Bà cao nhất nhìn ra biển"),
      "Không dấu": ("da_nang_hoi_an", "ra dao lan bien ngam san ho")}
ICON = {"Di tích lịch sử": "🏯", "Bảo tàng & nghệ thuật": "🖼️", "Đền, chùa & nhà thờ": "⛩️", "Chợ & mua sắm": "🛍️",
        "Công viên, hồ & cảnh quan": "🌳", "Quảng trường, phố & công trình": "🌉", "Thiên nhiên": "🏞️",
        "Vui chơi giải trí": "🎡"}

st.set_page_config(page_title="So khớp câu – cosine", page_icon="🔎", layout="centered")
st.markdown("""<style>
:root { --teal:#0f6e77; --teal-nhat:#e6f2f3; --muc:#18232e; --phu:#5b6875; --vien:#e3e8ec; --nen:#ffffff; }
.block-container {max-width: 860px; padding-top: 2.2rem;}
h1.tieu-de {font-size: 1.9rem; font-weight: 700; color: var(--muc); margin: 0 0 .2rem 0; letter-spacing: -.01em;}
.phu-de {color: var(--phu); font-size: .95rem; margin-bottom: 1.4rem;}
.the {border: 1px solid var(--vien); border-radius: 14px; padding: 14px 18px; margin-bottom: 10px; background: var(--nen);
      display: grid; grid-template-columns: 34px 1fr 92px; gap: 14px; align-items: center;}
.the.dau {border-color: var(--teal); box-shadow: 0 1px 0 var(--teal);}
.hang {font-size: 1.05rem; font-weight: 700; color: var(--phu); text-align: center;}
.ten {font-weight: 650; color: var(--muc); font-size: 1.04rem;}
.loai {color: var(--phu); font-size: .82rem; margin-left: 6px;}
.trich {color: #3b4752; font-size: .88rem; margin-top: 5px; line-height: 1.45;}
.trich b {background: var(--teal-nhat); color: var(--teal); font-weight: 600; padding: 0 2px; border-radius: 3px;}
.diem {text-align: right;}
.diem .so {font-size: 1.35rem; font-weight: 700; color: var(--teal); font-variant-numeric: tabular-nums;}
.diem .cos {font-size: .75rem; color: var(--phu); font-variant-numeric: tabular-nums;}
.thanh {height: 5px; background: var(--teal-nhat); border-radius: 99px; margin-top: 6px; overflow: hidden;}
.thanh > div {height: 100%; background: var(--teal); border-radius: 99px;}
.ve {display:inline-block; background: var(--teal-nhat); color: var(--teal); border-radius: 99px; padding: 2px 11px;
     margin: 0 6px 6px 0; font-size: .84rem;}
@media (max-width: 600px) { .the {grid-template-columns: 26px 1fr 70px; gap: 10px; padding: 12px;} }
</style>""", unsafe_allow_html=True)


@st.cache_resource
def nap():
    z = np.load(os.path.join(HERE, "vector_dia_diem.npz"), allow_pickle=True)
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(z["tai_lieu"])
    cp = pd.read_csv(os.path.join(HERE, "chi_phi_vn.csv"))
    dd = pd.concat([pd.read_csv(os.path.join(HERE, f)) for f in ["dia_diem_ba_vung.csv", "dia_diem_vn.csv",
                                                                   "dia_diem_vn_tu_dong.csv"]
                    if os.path.exists(os.path.join(HERE, f))])
    return dict(vec=z["vec"], ten=z["ten"], vung=z["vung"], tai_lieu=z["tai_lieu"], tf=tf,
                tf_tl=tf.transform(z["tai_lieu"]), ten_vung=dict(zip(cp["vung"], cp["ten_vung"])),
                loai=dict(zip(zip(dd["ten"], dd["vung"]), dd["nhom"])),
                a=float(z["a_lai"]) if "a_lai" in z.files else A_LAI)


def nhung(cac_cau, la_cau_hoi):
    req = urllib.request.Request(MAY_CHU, data=json.dumps({"cac_cau": cac_cau, "la_cau_hoi": la_cau_hoi}).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    return np.array(json.loads(urllib.request.urlopen(req, timeout=30).read())["vecs"], dtype=np.float32)


def tach_ve(cau):
    return [cau] + [x.strip() for x in re.split(r"[,;.]| và | với | rồi | cùng | va | voi | roi | cung ", cau)
                    if len(x.split()) >= 3 and x.strip() != cau.strip()]


def cau_mo_ta(tl, ten):
    hoa = "A-ZĐÀ-ỸÂÊÔƠƯ"
    xs = re.split(rf"(?<=[.!?])\s*(?=[{hoa}])|\s{{2,}}|(?<=[a-zà-ỹ)])\s+(?=(?:Sáng|Trưa|Chiều|Tối|Buổi|Quý khách|Đoàn)\b)",
                  tl)
    xs = [x.strip(" :;-") for x in xs]
    return [x for x in xs if len(x.split()) >= 6 and not x.startswith(ten) and not x.startswith("Loại:")][:25]


DUNG = set("muốn thích đi đến xem trên dưới trong ngoài với và của các những cho một có là được rồi cùng nơi muon thich "
           "den tren duoi trong ngoai voi cua cac nhung cho mot rat".split())


def to_dam(cau, mau, dai=34):
    """Cat 1 cua so ~dai tu quanh cho nhieu tu trung nhat, to dam tu trung (bo tu pho bien)."""
    tu = {w for w in re.findall(r"\w+", cau.lower()) if len(w) >= 2 and w not in DUNG}
    ws = mau.split()
    trung = [any(t in tu for t in re.findall(r"\w+", w.lower())) for w in ws]
    if len(ws) > dai:
        b = max(range(len(ws) - dai + 1), key=lambda i: sum(trung[i:i + dai]))
        ws, trung = ws[b:b + dai], trung[b:b + dai]
        mo, dong = ("…" if b > 0 else ""), "…"
    else:
        mo = dong = ""
    return mo + " ".join(f"<b>{html.escape(w)}</b>" if t else html.escape(w) for w, t in zip(ws, trung)) + dong


v = nap()
st.markdown("<h1 class='tieu-de'>Bạn muốn đi đâu?</h1>"
            "<div class='phu-de'>Mô tả chuyến đi bằng một câu — hệ thống tìm địa điểm có mô tả gần nghĩa nhất.</div>",
            unsafe_allow_html=True)

if "cau" not in st.session_state:
    st.session_state.cau, st.session_state.vung = VD["Huế"][1], "hue"
chon = st.pills("Ví dụ", list(VD), label_visibility="collapsed")
if chon and st.session_state.get("vd_cu") != chon:
    st.session_state.vung, st.session_state.cau = VD[chon]
    st.session_state.vd_cu = chon

ma_vung = sorted(set(v["vung"]), key=lambda m: v["ten_vung"].get(m, m))
c1, c2 = st.columns([1, 3])
vung = c1.selectbox("Vùng", ma_vung, key="vung", format_func=lambda m: v["ten_vung"].get(m, m))
cau = c2.text_input("Câu của bạn", key="cau", placeholder="vd: muốn ngắm hoàng hôn trên sông và đi chùa cổ")
with st.expander("Tùy chỉnh"):
    a = st.slider("Trọng số e5 so với TF-IDF", 0.0, 1.0, v["a"], 0.1,
                  help="1 = chỉ e5 · 0 = chỉ TF-IDF (từ khoá) · mặc định chọn trên tập dev")
    so = st.slider("Số địa điểm hiển thị", 3, 10, 5)
if not cau.strip():
    st.stop()

idx = np.where(v["vung"] == vung)[0]
ve = tach_ve(cau)
try:
    Q = nhung(ve, True)
except Exception:
    st.error("Máy chủ nhúng câu chưa chạy (cổng 8765).")
    st.stop()
C = v["vec"][idx] @ Q.T
s_cos = C.max(1)
s_tf = (v["tf_tl"][idx] @ v["tf"].transform(ve).T).toarray().max(1)
z = lambda x: (x - x.mean()) / (x.std() + 1e-9)
lai = a * z(s_cos) + (1 - a) * z(s_tf)
diem = (lai - lai.min()) / (lai.max() - lai.min() + 1e-9)
thu_tu = np.argsort(-diem)

if len(ve) > 1:
    st.markdown("".join(f"<span class='ve'>{html.escape(x)}</span>" for x in ve[1:]), unsafe_allow_html=True)

top = thu_tu[:so]
ds = [cau_mo_ta(str(v["tai_lieu"][idx[i]]), v["ten"][idx[i]]) for i in top]
phang = [c for d in ds for c in d]
E = nhung(phang, False) if phang else np.zeros((0, Q.shape[1]))
bd = np.r_[0, np.cumsum([len(d) for d in ds])]
for h, (i, d) in enumerate(zip(top, ds)):
    ten = v["ten"][idx[i]]
    loai = v["loai"].get((ten, vung), "")
    trich = ""
    if d:
        S = E[bd[h]:bd[h + 1]] @ Q.T
        trich = f"<div class='trich'>“{to_dam(cau, d[int(S.max(1).argmax())])}”</div>"
    # HTML 1 dong: dong trang/thut dau trong markdown se bien phan sau thanh khoi code
    st.markdown(f"<div class='the{' dau' if h == 0 else ''}'><div class='hang'>{h + 1}</div>"
                f"<div><span class='ten'>{ICON.get(loai, '📍')} {html.escape(ten)}</span>"
                f"<span class='loai'>{html.escape(loai)}</span>{trich}</div>"
                f"<div class='diem'><div class='so'>{diem[i]:.2f}</div><div class='cos'>cosine {s_cos[i]:.3f}</div>"
                f"<div class='thanh'><div style='width:{diem[i] * 100:.0f}%'></div></div></div></div>",
                unsafe_allow_html=True)

with st.expander(f"Bảng đầy đủ ({len(idx)} địa điểm)"):
    bang = pd.DataFrame({"Địa điểm": v["ten"][idx], "Điểm khớp": diem, "Cosine e5": s_cos, "Cosine TF-IDF": s_tf})
    bang = bang.sort_values("Điểm khớp", ascending=False).reset_index(drop=True)
    bang.index += 1
    st.dataframe(bang, width="stretch", height=360,
                 column_config={"Điểm khớp": st.column_config.ProgressColumn(format="%.2f", min_value=0, max_value=1),
                                "Cosine e5": st.column_config.NumberColumn(format="%.3f"),
                                "Cosine TF-IDF": st.column_config.NumberColumn(format="%.3f")})

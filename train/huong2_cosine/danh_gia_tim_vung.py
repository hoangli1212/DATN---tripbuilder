# -*- coding: utf-8 -*-
"""
DANH GIA "TIM DIEM DEN THEO CAU" (trang Kham pha: "toi muon di bien" -> 6 vung).

Tap danh gia (KHONG tu dat): cau mo ta THAT trong tour cong ty (du_lieu_train/toan_quoc/cau_mo_ta.jsonl, ten dia diem da che,
chia train/val/test theo nhom tour). Dap an = vung app cua dia diem cau do noi toi. Truy van = cau da che, BO them ten vung /
tinh / bi danh (de khong "lo" dap an), bo "[dia diem]", >= 5 tu, bo trung. Tai lieu dia diem cua app chi chua cau TRAIN
-> val / test khong ro ri.
Diem dia diem k (nhu app): s = a * z(cos e5) + (1 - a) * z(cos TF-IDF); diem vung = trung binh K dia diem khop nhat
+ LAM * z(log so ngay tour cua vung, chi dem tap A). Chon (a, K, LAM) theo MRR tren VAL, bao cao MOT LAN tren TEST.
Chi so: Hit@1, Hit@6 (app hien 6 the), MRR; bootstrap theo nhom tour. Moc: cau hinh app truoc day (a = a_lai, K = 3,
LAM = 0), chi pho bien vung, ngau nhien.
Can may chu nhung cau (ung_dung/nhung_cau_server.py) dang chay.
Ra: results/tim_vung.md, models/tim_vung.json (app doc a, K, LAM).
CHAY (tu thu muc tripbuilder):  python train/huong2_cosine/danh_gia_tim_vung.py
"""
import itertools
import json
import os
import re
import sys
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "ung_dung"))
from kham_pha import TQ, TQ_TRAIN, ma_vung_app, pho_bien_vung, xep_vung_cau  # noqa: E402

LUOI = dict(a=[0.0, 0.3, 0.5, 0.7, 0.9, 1.0], k=[1, 3, 5, 10], lam=[0.0, 0.1, 0.25, 0.5, 1.0])
BI_DANH = ["sài gòn", "sai gon", "sapa", "tp hcm", "tp. hcm", "tphcm", "hồ chí minh", "quảng bình", "quảng ninh",
           "kiên giang", "bình thuận", "khánh hòa", "khánh hoà", "lâm đồng", "bà rịa", "bình định", "quảng nam",
           "thừa thiên", "an giang", "lào cai", "hà giang", "ninh thuận", "phú yên", "tuy hòa", "tuy hoà", "mũi né",
           "hội an", "đà nẵng", "huế", "côn đảo", "phú quốc", "hạ long", "cát bà", "mộc châu", "mai châu", "tây bắc",
           "tây nguyên", "buôn ma thuột", "đắk lắk", "gia lai", "kon tum", "pleiku", "miền tây", "miền trung",
           "miền bắc", "miền nam", "bến tre", "mỹ tho", "tiền giang", "cần thơ", "cà mau", "châu đốc", "hà tiên",
           "lý sơn", "quảng ngãi", "quy nhơn", "vũng tàu", "phan thiết", "cát tiên", "đồng nai", "tây ninh",
           "phong nha", "cao bằng", "ninh bình", "tràng an", "hà nội", "nha trang", "đà lạt", "sa pa", "đà thành",
           "hà thành", "sài thành", "thủ đô", "phố hội", "xứ huế", "đất mũi", "thành phố hoa", "phố núi", "đảo ngọc",
           "xứ dừa", "tây đô", "hòn ngọc viễn đông", "vịnh hạ long", "cố đô", "đất võ"]
TU_TOI_DA = 8        # cau ngan (5-8 tu) - gan cau nguoi dung
TRUNG = 0.8          # bo cau val / test co cos TF-IDF > 0,8 voi mot cau TRAIN (doan van mau cong ty dung lai giua cac tour)


def nhung(cau, lo=128):
    ra = []
    for i in range(0, len(cau), lo):
        req = urllib.request.Request("http://127.0.0.1:8765/nhung", headers={"Content-Type": "application/json"},
                                     data=json.dumps({"cac_cau": cau[i:i + lo], "la_cau_hoi": True}).encode("utf-8"))
        ra += json.loads(urllib.request.urlopen(req, timeout=300).read())["vecs"]
    return np.array(ra, np.float32)


def truy_van(app_vung):
    q = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig", usecols=["ma_dd", "vung"])
    ma = ma_vung_app()
    q = q.merge(dd, on="ma_dd")
    q["dap"] = q.vung.map(ma)
    q = q[q.dap.isin(app_vung) & q.tap.isin(["val", "test"])]
    ten = sorted({t.lower() for t in list(ma) + BI_DANH} | {p.strip().lower() for t in list(ma) for p in re.split(r"[-–()]", t)
                                                              if len(p.strip()) >= 3}, key=len, reverse=True)
    mau = re.compile(r"\b(" + "|".join(re.escape(t) for t in ten) + r")\b")

    def lam_sach(c):
        c = c.replace("[địa điểm]", " ")
        c = mau.sub(" ", c.lower())
        return re.sub(r"\s+", " ", c).strip()
    q = q.assign(cau=q.cau_che.map(lam_sach))
    q = q[q.cau.str.split().str.len() >= 5].drop_duplicates(["cau", "tap"])
    # GAN TRUNG cau train (cung doan van mau) -> TF-IDF "nhin thay" dap an trong tai lieu -> bo
    from sklearn.feature_extraction.text import TfidfVectorizer
    tr = pd.read_json(os.path.join(TQ_TRAIN, "cau_mo_ta.jsonl"), lines=True)
    tr = tr[tr.tap == "train"].cau_che.map(lam_sach)
    v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(tr)
    Xt = v.transform(tr)
    mx = np.concatenate([(v.transform(q.cau.iloc[i:i + 500]) @ Xt.T).max(1).toarray().ravel()
                         for i in range(0, len(q), 500)])
    print(f"bo {int((mx > TRUNG).sum())}/{len(q)} cau gan trung cau train (cos > {TRUNG})")
    q = q[mx <= TRUNG]
    return q.reset_index(drop=True)


def chi_so(xep, dap):
    v = [x[0] for x in xep]
    r = v.index(dap) + 1 if dap in v else None
    return (float(r == 1), float(r is not None and r <= 6), 1.0 / r if r else 0.0)


def main():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from lap_lich_vn import F_VECTOR
    z = np.load(F_VECTOR, allow_pickle=True)
    app_dd = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8-sig")
    qua = set(app_dd[app_dd.get("chi_di_qua", pd.Series(0, index=app_dd.index)).astype(str).isin(["1", "1.0", "True"])]
              .ten) if "chi_di_qua" in app_dd else set()
    giu = np.array([t not in qua for t in z["ten"]])                    # bo diem chi di qua (cau, duong) nhu app
    vung = z["vung"]
    tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(z["tai_lieu"])
    T = tf.transform(z["tai_lieu"])
    q = truy_van(set(vung))
    print("truy van:", q.tap.value_counts().to_dict(), "| vi du:", q.cau.head(3).tolist())
    Q = nhung(q.cau.tolist())
    COS = Q @ z["vec"].T                                                 # (so cau, so diem)
    TF = (tf.transform(q.cau) @ T.T).toarray()
    zz = lambda M: (M - M.mean(1, keepdims=True)) / (M.std(1, keepdims=True) + 1e-9)
    ZC, ZT = zz(COS), zz(TF)
    uu = pho_bien_vung(("A",))
    a0 = float(z["a_lai"])
    idx = np.where(giu)[0]

    vs = sorted(set(vung[idx]))
    I = {v: idx[vung[idx] == v] for v in vs}
    p_ = np.array([uu.get(v, 0.0) for v in vs])
    zp = (p_ - p_.mean()) / (p_.std() + 1e-9)
    SAP = {}

    def chay(m, a, k, lam):
        """vector hoa xep_vung_cau (kham_pha.py): diem vung = TB k diem khop nhat + lam * z(pho bien); vung < k diem bi bo."""
        key = (m.tobytes(), a)
        if key not in SAP:
            S = a * ZC[m] + (1 - a) * ZT[m]
            SAP[key] = {v: -np.sort(-S[:, I[v]], axis=1) for v in vs}
        R = np.column_stack([SAP[key][v][:, :k].mean(1) + lam * zp[j] if len(I[v]) >= k else np.full(int(m.sum()), -np.inf)
                             for j, v in enumerate(vs)])
        d = np.array([vs.index(x) for x in q.dap[m]])
        hang = (R > R[np.arange(len(d)), d][:, None]).sum(1) + 1
        ok = np.isfinite(R[np.arange(len(d)), d])
        return np.column_stack([(hang == 1) & ok, (hang <= 6) & ok, np.where(ok, 1.0 / hang, 0.0)]).astype(float)

    # CAU NGAN (5-8 tu) gan voi cau nguoi dung go ("toi muon di bien") hon cau mo ta tour dai nhieu ten rieng:
    # chon tham so va bao cao tren tap con nay (kiem tra bang mat cho thay cau hinh chon tren cau dai lam hong cau y dinh)
    ngan = (q.cau.str.split().str.len() <= TU_TOI_DA).to_numpy()
    mv, mt = ((q.tap == "val").to_numpy() & ngan), ((q.tap == "test").to_numpy() & ngan)
    mv_dai, mt_dai = (q.tap == "val").to_numpy(), (q.tap == "test").to_numpy()
    luoi = []
    for a, k, lam in itertools.product(*LUOI.values()):
        r = chay(mv, a, k, lam).mean(0)
        luoi.append(dict(a=a, K=k, LAM=lam, Hit1=r[0], Hit6=r[1], MRR=r[2]))
    L = pd.DataFrame(luoi).sort_values("MRR", ascending=False).reset_index(drop=True)
    tot = dict(a=float(L.iloc[0].a), k=int(L.iloc[0].K), lam=float(L.iloc[0].LAM))
    print(L.head(8).to_string(index=False))

    nhom = q.nhom_tour[mt].to_numpy()
    r_tot = chay(mt, **tot)
    r_pb = np.array([chi_so([(v, 0, []) for v in np.array(vs)[np.argsort(-p_)]], d) for d in q.dap[mt]])
    rng = np.random.default_rng(0)
    r_nn = np.array([chi_so([(v, 0, []) for v in rng.permutation(vs)], d) for d in q.dap[mt]])
    cac = {f"**Đã chọn trên val** (a={tot['a']}, K={tot['k']}, λ={tot['lam']})": r_tot,
           f"App trước đây (a={a0}, K=3, λ=0)": chay(mt, a0, 3, 0.0),
           "Chỉ e5 (a=1, K=3, λ=0)": chay(mt, 1.0, 3, 0.0), "Chỉ TF-IDF (a=0, K=3, λ=0)": chay(mt, 0.0, 3, 0.0),
           "Chỉ phổ biến vùng": r_pb, "Ngẫu nhiên": r_nn}
    K = pd.DataFrame([dict(cach=t, Hit1=r[:, 0].mean(), Hit6=r[:, 1].mean(), MRR=r[:, 2].mean()) for t, r in cac.items()])
    # tham khao: moi do dai cau (test day du) - cau hinh da chon va cau hinh tot nhat neu chon tren cau dai
    L_dai = pd.DataFrame([dict(a=a, K=k, LAM=lam, MRR=chay(mv_dai, a, k, lam)[:, 2].mean())
                          for a, k, lam in itertools.product(*LUOI.values())]).sort_values("MRR", ascending=False)
    t_dai = dict(a=float(L_dai.iloc[0].a), k=int(L_dai.iloc[0].K), lam=float(L_dai.iloc[0].LAM))
    D = pd.DataFrame([dict(cach=f"đã chọn trên câu ngắn {tot}", MRR_test_moi_do_dai=chay(mt_dai, **tot)[:, 2].mean()),
                      dict(cach=f"chọn trên mọi độ dài {t_dai}", MRR_test_moi_do_dai=chay(mt_dai, **t_dai)[:, 2].mean()),
                      dict(cach=f"app trước đây a={a0}, K=3, λ=0", MRR_test_moi_do_dai=chay(mt_dai, a0, 3, 0.0)[:, 2].mean())])
    print(D.to_string(index=False))
    print(K.to_string(index=False))

    def bs(a_, b_, n=2000):                                              # bootstrap theo nhom tour
        g = pd.Series(a_ - b_).groupby(nhom).agg(["sum", "count"])
        s_, c_ = g["sum"].to_numpy(), g["count"].to_numpy()
        r = np.random.default_rng(0)
        x = [(s_[i].sum() / c_[i].sum()) for i in (r.integers(0, len(g), len(g)) for _ in range(n))]
        return float((a_ - b_).mean()), float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))
    ss = [(t, bs(r_tot[:, 2], r[:, 2])) for t, r in cac.items() if not t.startswith("**")]
    for t, v in ss:
        print(" ", t, [round(x, 4) for x in v])
    d_app = dict(ss)[f"App trước đây (a={a0}, K=3, λ=0)"]
    doi = d_app[1] > 0                                   # chi doi cau hinh app khi hon CO Y NGHIA tren cau ngan
    json.dump(dict(**tot, chon_tren="val cau mo ta tour ngan (MRR)", MRR_test=round(float(r_tot[:, 2].mean()), 4),
                   doi_cau_hinh_app=bool(doi), giu=dict(a=a0, k=3, lam=0.0)),
              open(os.path.join(HERE, "models", "tim_vung.json"), "w", encoding="utf-8"), indent=1)

    def md(df):
        hang = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
        for r in df.itertuples(index=False):
            hang.append("| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |")
        return "\n".join(hang)
    dong = ["# Tìm điểm đến theo câu (trang Khám phá) – đánh giá", "",
            "Tập đánh giá: **câu mô tả thật trong tour** của các công ty (`cau_mo_ta.jsonl`, đã che tên địa điểm; bỏ thêm "
            "tên vùng / tỉnh / bí danh để không lộ đáp án; ≥ 5 từ; bỏ trùng; **bỏ câu gần trùng câu train** "
            f"(cos TF-IDF > {TRUNG} – đoạn văn mẫu công ty dùng lại giữa các tour, nếu giữ sẽ thiên vị khớp từ). Đáp án = vùng của địa điểm mà câu nói tới. "
            "Tài liệu địa điểm của app chỉ chứa câu tập train → val / test không rò rỉ. Ứng viên: "
            f"{len(vs)} vùng app.", "",
            f"- **Chọn và báo cáo trên câu ngắn {5}–{TU_TOI_DA} từ** (gần câu người dùng gõ): val {int(mv.sum())}, test "
            f"{int(mt.sum())} (bootstrap theo {len(set(nhom))} nhóm tour). Lý do: chọn trên mọi độ dài cho a = "
            f"{t_dai['a']}, K = {t_dai['k']} – thắng trên câu tour dài nhưng xếp **Sa Pa đầu tiên cho “tôi muốn đi biển”** "
            "(kiểm tra bằng mắt) vì câu tour dài nhiều tên riêng → ưu tiên khớp từ.",
            "- Ví dụ truy vấn: " + " · ".join(f"“{c}”" for c in q.cau[mt].sample(4, random_state=0)), "",
            "## Lưới trên val (8 tốt nhất theo MRR)", "", md(L.head(8)), "",
            "## Kết quả trên test (báo cáo một lần)", "", md(K), "", "Chênh MRR của cấu hình đã chọn (KTC 95 %):", ""]
    dong += [f"- so với {t}: {d:+.3f} [{lo:+.3f}; {hi:+.3f}]{' *' if lo > 0 or hi < 0 else ''}" for t, (d, lo, hi) in ss]
    dong += ["", "## Tham khảo: test mọi độ dài câu", "", md(D), "",
             "## Quyết định", "",
             ("Cấu hình chọn trên val hơn app có ý nghĩa trên câu ngắn → app đổi sang cấu hình này." if doi else
              f"**Giữ cấu hình app** (a = {a0}, K = 3, λ = 0): cấu hình chọn trên val không hơn có ý nghĩa trên câu ngắn, "
              "còn cấu hình thắng trên câu dài làm hỏng câu ý định (“tôi muốn đi biển” → Sa Pa). Cấu hình app hơn rõ "
              "chỉ e5, phổ biến và ngẫu nhiên; ngang chỉ TF-IDF trên câu ngắn. Cần **câu người dùng thật có nhãn** "
              "để chọn tiếp.")]
    dong += ["", "Hạn chế: câu tour là câu **mô tả hoạt động** do công ty viết, không phải câu người dùng gõ "
             "(“tôi muốn đi biển”); nhiều câu nói về hậu cần (đón khách, ăn tối) → khó với mọi cách; app tách câu nhiều vế "
             "và tìm theo từng vế, ở đây dùng nguyên câu."]
    open(os.path.join(HERE, "results", "tim_vung.md"), "w", encoding="utf-8").write("\n".join(dong))
    print("ghi results/tim_vung.md, models/tim_vung.json")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
SUA HAN CHE MUC 43 + 42.4 (ghi_chu_han_che.md) - THI NGHIEM TREN MO HINH GOI Y DIEM TIEP THEO TOAN QUOC:
  (1) do tuong dong noi dung (cos_noi_dung, cos_max) bang vector PhoBERT thay / them vao TF-IDF;
  (2) diem co toa do lech han sang vung khac (gan vung khac hon >= 30 km) ma toa do CHUA duoc Wikidata / OSM xac nhan
      -> khoang cach toi diem do = thieu (NaN, LightGBM tu xu ly) thay vi dung toa do sai.

Vector PhoBERT: CUNG tai lieu nhu TF-IDF (ten + nhom + the + cau tour tap A + Wikipedia 800 ky tu) -> cat doan ~60 tu,
ma hoa tung doan bang may chu nhung cau (cong 8765, mo hinh app), lay trung binh roi chuan hoa. Tai lieu tour chi gom cau
tap A -> khong ro ri. Luu models/vector_noi_dung_toan_quoc.npz (de app dung lai neu duoc chon).

GIAO THUC: sieu tham so co dinh = cau hinh da chon tren B (models/lgbm_hanh_vi_toan_quoc_cau_hinh.json), 3 seed; CHON bien
the theo NDCG@10 trung binh tren B; C chi bao cao (kem bootstrap ghep cap theo NHOM, 2.000 lan) cho bien the chon so voi
ban hien tai. Ra: results/noi_dung_phobert.md
CHAY (tu thu muc tripbuilder, can may chu nhung cau):  python train/huong1_hanh_vi/thu_noi_dung_phobert.py
"""
import json
import os
import re
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(HERE, "train", "huong1_hanh_vi"))
import train_hanh_vi_toan_quoc as T  # noqa: E402

F_VEC = os.path.join(HERE, "models", "vector_noi_dung_toan_quoc.npz")
OUT = os.path.join(HERE, "results", "noi_dung_phobert.md")
MAY_CHU = "http://127.0.0.1:8765/nhung"


def tai_lieu(dd):
    """dung lai dung tai lieu cua T.noi_dung (khong bo dau - PhoBERT can dau)."""
    tl = pd.read_json(os.path.join(T.TQ_TRAIN, "tai_lieu_dia_diem.jsonl"), lines=True).set_index("ma_dd").tai_lieu
    w = pd.read_json(os.path.join(T.TQ, "wikipedia_dia_diem.jsonl"), lines=True)
    w = w[w.ma_dd >= 0].groupby("ma_dd").noi_dung.apply(lambda s: " ".join(x[:800] for x in s))
    return [" ".join(str(x) for x in (r.ten, r.nhom, r.the, tl.get(r.ma_dd, ""), w.get(r.ma_dd, "")) if x == x)
            for r in dd.itertuples()]


def vector_phobert(dd):
    txt = tai_lieu(dd)
    if os.path.exists(F_VEC):
        z = np.load(F_VEC, allow_pickle=True)
        import hashlib
        if len(z["vec"]) == len(dd) and str(z["md5_tai_lieu"]) == hashlib.md5("\n".join(txt).encode()).hexdigest():
            return z["vec"]
    doan, chu = [], []
    for i, t in enumerate(txt):
        tu = re.sub(r"\s+", " ", t).split(" ")
        for s in range(0, max(len(tu), 1), 60):
            doan.append(" ".join(tu[s:s + 60]))
            chu.append(i)
    V = []
    for s in range(0, len(doan), 128):
        req = urllib.request.Request(MAY_CHU, headers={"Content-Type": "application/json"},
                                     data=json.dumps({"cac_cau": doan[s:s + 128], "la_cau_hoi": False}).encode("utf-8"))
        V.append(np.array(json.loads(urllib.request.urlopen(req, timeout=600).read())["vecs"], np.float32))
        print(f"  ma hoa {min(s + 128, len(doan))}/{len(doan)} doan", flush=True)
    V, chu = np.vstack(V), np.array(chu)
    M = np.zeros((len(dd), V.shape[1]), np.float32)
    np.add.at(M, chu, V)
    M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
    import hashlib
    np.savez_compressed(F_VEC, vec=M, ma_dd=dd.ma_dd.to_numpy(), so_doan=len(doan),
                        md5_tai_lieu=hashlib.md5("\n".join(txt).encode()).hexdigest(),
                        mo_ta="PhoBERT (may chu nhung cau cua app), trung binh doan 60 tu cua tai lieu T.noi_dung (co dau)")
    return M


def toa_do_lech(dd):
    """diem gan vung khac hon vung duoc gan >= 30 km va toa do khong co Wikidata / OSM xac nhan."""
    v = pd.read_csv(os.path.join(T.TQ, "vung.csv"), encoding="utf-8-sig")
    la, lo = np.radians(dd.latitude.to_numpy())[:, None], np.radians(dd.longitude.to_numpy())[:, None]
    vla, vlo = np.radians(v.lat.to_numpy())[None], np.radians(v.lon.to_numpy())[None]
    D = 6371 * 2 * np.arcsin(np.sqrt(np.sin((vla - la) / 2) ** 2 + np.cos(la) * np.cos(vla) * np.sin((vlo - lo) / 2) ** 2))
    chi = dd.vung.map(dict(zip(v.ten_vung, range(len(v)))))
    co = chi.notna().to_numpy()
    km_vung = np.full(len(dd), np.nan)
    km_vung[co] = D[np.where(co)[0], chi[co].astype(int)]
    xn = dd.nguon_xac_nhan.fillna("").str.contains("wikidata|osm")
    return co & (km_vung > D.min(1) + 30) & ~xn.to_numpy()


def bootstrap_nhom(a, b, nhom, n=2000):
    nh = pd.factorize(np.asarray(nhom))[0]
    k = nh.max() + 1
    sa, sb, dem = np.bincount(nh, a, k), np.bincount(nh, b, k), np.bincount(nh, minlength=k)
    rng = np.random.default_rng(0)
    v = []
    for _ in range(n):
        c = np.bincount(rng.integers(0, k, k), minlength=k)
        v.append(((c * sa).sum() - (c * sb).sum()) / (c * dem).sum())
    return (a - b).mean(), np.percentile(v, 2.5), np.percentile(v, 97.5)


def main():
    import lightgbm as lgb
    t0 = time.time()
    ch = json.load(open(T.MODEL.replace(".txt", "_cau_hinh.json"), encoding="utf-8"))
    ts = {k: ch["tham_so"][k] for k in ("num_leaves", "learning_rate", "min_child_samples")}
    dd, lg = T.nap()
    ds = T.hanh_trinh(lg)
    n = len(dd)
    tap = {k: [c for c in ds if c["tap"] == k and len(c["diem"]) >= 2] for k in "ABC"}
    lat, lon = np.radians(dd.latitude.to_numpy()), np.radians(dd.longitude.to_numpy())
    KC = 6371 * 2 * np.arcsin(np.sqrt(np.sin((lat[:, None] - lat) / 2) ** 2 +
                                       np.cos(lat[:, None]) * np.cos(lat) * np.sin((lon[:, None] - lon) / 2) ** 2))
    lech = toa_do_lech(dd)
    KCn = KC.copy()
    KCn[lech, :] = np.nan
    KCn[:, lech] = np.nan
    COS_tf = T.noi_dung(dd)
    P = vector_phobert(dd)
    COS_pb = P @ P.T
    print(f"[{time.time() - t0:.0f}s] vector xong; {int(lech.sum())} diem toa do lech", flush=True)

    def S_(KC_, COS_):
        return dict(KC=KC_, NHOM=dd.nhom.to_numpy(), COS=COS_, THE=dd[[f"the_p_{t}" for t in T.THE]].fillna(0).to_numpy(),
                    THOI_GIAN=dd.time.to_numpy() / 3600, XN=dd.so_nguon_xac_nhan.to_numpy(float),
                    AN=np.log1p(dd.so_an_uong_500m.fillna(0).to_numpy()), TQ=np.log1p(dd.so_tham_quan_1000m.fillna(0).to_numpy()),
                    WIKI=(dd.co_wiki_vi == True).to_numpy(float), THEO_VUNG={v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")})

    lich_su, theo_nguoi = {}, {}
    for c in sorted(ds, key=lambda c: (c["t0"] if c["t0"] == c["t0"] else pd.Timestamp(0))):
        lich_su[(c["nguoi"], c["id"])] = list(theo_nguoi.get(c["nguoi"], []))
        theo_nguoi.setdefault(c["nguoi"], []).extend(c["diem"])
    tk = T.ThongKe(tap["A"], n)

    def mau(S):
        Xa, ya, ga, _ = T.tao_mau_oof(tap["A"], lich_su, n, S)
        Xb, yb, gb, _ = T.tao_mau(tap["B"], lich_su, tk, S)
        Xc, yc, gc, mc = T.tao_mau(tap["C"], lich_su, tk, S)
        return Xa, ya, ga, Xb, yb, gb, Xc, yc, gc, mc

    M = {"tf": mau(S_(KC, COS_tf)), "pb": mau(S_(KC, COS_pb)), "tf_lech": mau(S_(KCn, COS_tf))}
    print(f"[{time.time() - t0:.0f}s] tao mau xong", flush=True)
    jc = [T.DT.index("cos_noi_dung"), T.DT.index("cos_max")]
    BIEN = {"TF-IDF (hiện tại)": ("tf", None), "PhoBERT thay TF-IDF": ("pb", None),
            "TF-IDF + PhoBERT (thêm 2 cột)": ("tf", "pb"), "TF-IDF, tọa độ lệch → thiếu": ("tf_lech", None),
            "TF-IDF + PhoBERT, tọa độ lệch → thiếu": ("tf_lech", "pb")}

    def ghep(chinh, them, i):
        X = M[chinh][i]
        return X if them is None else np.hstack([X, M[them][i][:, jc]])

    # cac bo mau co cung thu tu (tao_mau loc giong nhau vi chi phu thuoc diem + vung) -> kiem tra
    for k in ("pb", "tf_lech"):
        assert M[k][5] == M["tf"][5] and M[k][8] == M["tf"][8]
    mc = M["tf"][9]
    nhom_c, theo_vung = [], {v: g.ma_dd.to_numpy() for v, g in dd.groupby("vung")}
    for c in tap["C"]:                                     # nhom cua tung lan du doan C (cung dieu kien loc voi T.tao_mau)
        for k in range(1, len(c["diem"])):
            ung = theo_vung.get(c["vung"])
            if ung is None:
                continue
            ung = ung[~np.isin(ung, c["diem"][:k])]
            if c["diem"][k] in ung and len(ung) >= 2:
                nhom_c.append(c["nguoi"])
    assert len(nhom_c) == len(M["tf"][8])
    dong, R = [], {}
    for ten, (chinh, them) in BIEN.items():
        Xa, Xb, Xc = ghep(chinh, them, 0), ghep(chinh, them, 3), ghep(chinh, them, 6)
        ya, ga, yb, gb, yc, gc = M["tf"][1], M["tf"][2], M["tf"][4], M["tf"][5], M["tf"][7], M["tf"][8]
        b_, c_ = [], []
        for s in T.SEEDS:
            m = lgb.LGBMRanker(**T.CO_DINH, **ts, random_state=s)
            m.fit(Xa, ya, group=ga, eval_set=[(Xb, yb)], eval_group=[gb], eval_at=[10],
                  callbacks=[lgb.early_stopping(T.DUNG_SOM, verbose=False)])
            b_.append(T.chi_so(m.predict(Xb), yb, gb)[:, 4].mean())
            c_.append(T.chi_so(m.predict(Xc), yc, gc)[:, 4])
        R[ten] = np.mean(c_, 0)
        dong.append(dict(bien_the=ten, NDCG10_B=np.mean(b_), NDCG10_B_sd=np.std(b_), NDCG10_C=R[ten].mean(),
                         NDCG10_C_sd=np.std([x.mean() for x in c_])))
        print(f"[{time.time() - t0:.0f}s] {ten}: B {np.mean(b_):.4f} C {R[ten].mean():.4f}", flush=True)
    D = pd.DataFrame(dong)
    # chi doi khoi ban hien tai khi hon tren B qua 2 do lech chuan giua cac seed (nguong nhieu); nguoc lai giu TF-IDF
    goc = D[D.bien_the == "TF-IDF (hiện tại)"].iloc[0]
    tot = D.sort_values("NDCG10_B", ascending=False).iloc[0]
    chon = tot.bien_the if tot.NDCG10_B - goc.NDCG10_B > 2 * max(goc.NDCG10_B_sd, tot.NDCG10_B_sd) else goc.bien_the
    so = [(t, *bootstrap_nhom(R[t], R["TF-IDF (hiện tại)"], nhom_c)) for t in BIEN if t != "TF-IDF (hiện tại)"]
    md = ["# Nội dung PhoBERT và tọa độ lệch vùng trong mô hình gợi ý điểm tiếp theo (toàn quốc)", "",
          f"- Siêu tham số cố định (đã chọn trên B): {ts}; 3 seed; dừng sớm trên B. Chọn biến thể theo NDCG@10 trên B; "
          "C chỉ báo cáo.",
          f"- Vector PhoBERT: cùng tài liệu với TF-IDF (câu tour tập A + Wikipedia), {len(P)} điểm, "
          "trung bình các đoạn 60 từ (`models/vector_noi_dung_toan_quoc.npz`).",
          f"- Tọa độ lệch: {int(lech.sum())} điểm gần vùng khác hơn ≥ 30 km, tọa độ không có Wikidata/OSM xác nhận: "
          + ", ".join(dd.ten[lech].tolist()) + ".", "",
          "| Biến thể | NDCG@10 B | NDCG@10 C |", "|---|---|---|"]
    md += [f"| {r.bien_the} | {r.NDCG10_B:.4f} ± {r.NDCG10_B_sd:.4f} | {r.NDCG10_C:.4f} ± {r.NDCG10_C_sd:.4f} |"
           for r in D.itertuples()]
    md += ["", f"**Chọn trên B: {chon}** (chỉ đổi khi hơn bản hiện tại trên B quá 2 độ lệch chuẩn giữa các seed).", "", "Chênh NDCG@10 trên C so với TF-IDF hiện tại (bootstrap theo nhóm, KTC 95 %):", ""]
    md += [f"- {t}: {d:+.4f} [{lo:+.4f}; {hi:+.4f}]" + (" *" if lo > 0 or hi < 0 else "") for t, d, lo, hi in so]
    open(OUT, "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()

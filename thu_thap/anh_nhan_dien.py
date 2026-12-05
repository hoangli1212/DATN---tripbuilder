# -*- coding: utf-8 -*-
"""
CHI MUC NHAN DIEN DIA DANH QUA ANH (03/12/2026).

Mo hinh: CLIP ViT-B/32 - bo ma hoa anh ban ONNX luong tu hoa (Xenova/clip-vit-base-patch32, ~89 MB, chay bang
onnxruntime, khong can torch). Anh tham chieu (ban thu nho rong 320 px qua Special:FilePath) -> vecto anh chuan hoa:
  1) anh Commons da gan diem (data_vn/toan_quoc/commons_anh.csv, <= 5 anh / diem);
  2) (04/12/2026) anh dai dien Wikidata P18 (anh_p18.csv);
  3) (04/12/2026) anh Commons trong 500 m quanh diem CHUA co anh, ten tep chua ten diem (khop_ten), <= 3 anh.
Ra: models/clip/vision_model_quantized.onnx, preprocessor_config.json, models/clip/chi_muc_anh.npz (vec float16, ma_dd,
tep). Anh thu nho luu dem o data_vn/toan_quoc/_anh_nhan_dien_cache/ (chay lai khong tai lai).
CHAY (tu thu muc tripbuilder):  python thu_thap/anh_nhan_dien.py
"""
import hashlib
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MO = os.path.join(GOC, "models", "clip")
CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_anh_nhan_dien_cache")
HF = "https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/main/"
UA = {"User-Agent": "tripbuilder-research/1.0 (educational travel-planner project)"}
ANH_MOI_DIEM = 5
sys.path.insert(0, os.path.join(GOC, "web", "backend"))


def ten_dem(ten):
    """tep dem theo ten anh Commons - md5 co dinh (hash() cua Python doi moi lan chay -> tai lai het)."""
    return os.path.join(CACHE, hashlib.md5(ten.encode("utf-8")).hexdigest()[:16] + ".jpg")


def tai(url, f, timeout=300):
    if os.path.exists(f) and os.path.getsize(f) > 0:
        return True
    for lan in range(4):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
            open(f, "wb").write(data)
            return True
        except Exception as e:  # noqa: BLE001
            print("   tai loi", lan + 1, repr(e)[:70], flush=True)
            time.sleep(5 * (lan + 1))
    return False


GEO_KM = 0.5                                                 # ban kinh tim anh Commons quanh diem (04/12/2026)
GEO_TOI_DA = 3
GEO_CACHE = os.path.join(GOC, "data_vn", "toan_quoc", "_anh_geo_cache.json")
TU_BO = {"chua", "den", "nha", "tho", "cho", "ho", "song", "cau", "pho", "bai", "nui", "dao", "thac", "khu", "du", "lich",
         "cong", "vien", "bao", "tang", "di", "tich", "the", "va", "cua", "o", "tai", "quan", "thanh", "pho", "co", "le"}


def _bo_dau(s):
    import unicodedata
    s = str(s).lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return " ".join(__import__("re").sub(r"[^a-z0-9]+", " ", s).split())


def khop_ten(ten_dd, ten_tep):
    """ten tep anh chua TEN diem: moi tu 'rieng' (bo tu chung nhu chua / den / ho) cua ten diem co trong ten tep
    (bo dau, ke ca viet lien 'hoankiem'); ten chi toan tu chung -> doi ca cum."""
    a, t = _bo_dau(ten_dd).split(), _bo_dau(ten_tep)
    rieng = [w for w in a if w not in TU_BO and len(w) >= 2]
    if not rieng:
        return " ".join(a) in t
    tl = t.replace(" ", "")
    return all(w in t.split() for w in rieng) or "".join(rieng) in tl


def geo_anh(app, da_co):
    """anh Commons trong GEO_KM quanh diem CHUA co anh, ten tep chua ten diem -> [(ma_dd, tep)]."""
    cache = json.load(open(GEO_CACHE, encoding="utf-8")) if os.path.exists(GEO_CACHE) else {}
    ra = []
    for j, r in enumerate(app.itertuples(), 1):
        if int(r.ma_dd) in da_co or int(r.ma_dd) < 0:
            continue
        k = f"{r.lat:.5f},{r.lon:.5f}"
        if k not in cache:
            url = ("https://commons.wikimedia.org/w/api.php?action=query&list=geosearch&gsnamespace=6&gslimit=100"
                   f"&gsradius={int(GEO_KM * 1000)}&gscoord={r.lat}|{r.lon}&format=json")
            for lan in range(3):
                try:
                    cache[k] = [x["title"] for x in json.loads(urllib.request.urlopen(
                        urllib.request.Request(url, headers=UA), timeout=60).read())["query"]["geosearch"]]
                    break
                except Exception as e:  # noqa: BLE001
                    print("   geosearch loi", lan + 1, repr(e)[:60], flush=True)
                    time.sleep(5 * (lan + 1))
            time.sleep(0.5)
            if j % 25 == 0:
                json.dump(cache, open(GEO_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        hop = [t for t in cache.get(k, []) if t.lower().endswith((".jpg", ".jpeg", ".png")) and khop_ten(r.ten, t)]
        ra += [(int(r.ma_dd), t) for t in hop[:GEO_TOI_DA]]
    json.dump(cache, open(GEO_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    return ra


def main():
    os.makedirs(MO, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    for ten in ("onnx/vision_model_quantized.onnx", "preprocessor_config.json"):
        if not tai(HF + ten, os.path.join(MO, os.path.basename(ten)), 900):
            raise SystemExit("khong tai duoc mo hinh " + ten)
    import nhan_dien_anh as N                                # cung ham tien xu ly + suy luan voi may chu
    app = pd.read_csv(os.path.join(GOC, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8")[
        ["ma_dd", "ten", "lat", "lon"]].drop_duplicates("ma_dd")
    A = set(app.ma_dd)
    # 1) Commons da gan diem (<= 5 anh moi nhat / diem)
    c = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "commons_anh.csv"), encoding="utf-8-sig")
    c = c[c.ma_dd.isin(A)].sort_values("chup_luc", ascending=False).groupby("ma_dd").head(ANH_MOI_DIEM)
    ds = [(int(r.ma_dd), str(r.tep), "commons") for r in c.itertuples()]
    # 2) (04/12/2026) anh dai dien Wikidata P18 (cong dong chon, do chinh xac cao)
    p18 = pd.read_csv(os.path.join(GOC, "data_vn", "toan_quoc", "anh_p18.csv"), encoding="utf-8-sig")
    ds += [(int(r.ma_dd), str(r.tep) if str(r.tep).startswith("File:") else "File:" + str(r.tep), "p18")
           for r in p18[p18.ma_dd.isin(A)].itertuples()]
    # 3) (04/12/2026) Commons theo toa do, ten tep chua ten diem - chi cho diem chua co anh o 1) 2)
    da_co = {m for m, _, _ in ds}
    ds += [(m, t, "geo") for m, t in geo_anh(app, da_co)]
    da, uniq = set(), []
    for m, t, ng in ds:
        if (m, t) not in da:
            da.add((m, t))
            uniq.append((m, t, ng))
    print(f"ung vien: {len(uniq)} anh / {len({m for m, _, _ in uniq})} diem", flush=True)
    vec, ma, tep, nguon = [], [], [], []
    for i, (m, t, ng) in enumerate(uniq, 1):
        ten = t.replace("File:", "", 1)
        f = ten_dem(ten)
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(ten) + "?width=320"
        moi = not os.path.exists(f)
        if not tai(url, f, 60):
            continue
        if moi:
            time.sleep(0.3)                                  # nhe nhang voi may chu Wikimedia
        try:
            v = N.ma_hoa(open(f, "rb").read())
        except Exception as e:  # noqa: BLE001 - anh hong / dinh dang la
            print("   bo anh", ten[:50], repr(e)[:50])
            continue
        vec.append(v)
        ma.append(m)
        tep.append(t)
        nguon.append(ng)
        if i % 50 == 0:
            print(f"{i}/{len(uniq)} anh", flush=True)
    np.savez(os.path.join(MO, "chi_muc_anh.npz"), vec=np.array(vec, dtype=np.float16), ma_dd=np.array(ma),
             tep=np.array(tep), nguon=np.array(nguon))
    print("xong:", len(vec), "anh /", len(set(ma)), "diem;", {k: nguon.count(k) for k in set(nguon)})


if __name__ == "__main__":
    main()

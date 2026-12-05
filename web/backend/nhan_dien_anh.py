# -*- coding: utf-8 -*-
"""
NHAN DIEN DIA DANH QUA ANH (03/12/2026). Hai lop:
  1) EXIF GPS cua anh (dien thoai luu toa do luc chup) -> diem app gan nhat (<= GPS_KM).
  2) CLIP ViT-B/32 (ONNX luong tu hoa, onnxruntime) - so vecto anh voi chi muc anh Commons cua diem app
     (thu_thap/anh_nhan_dien.py -> models/clip/chi_muc_anh.npz); diem = do tuong tu cao nhat trong cac anh cua diem.
  Co ca hai -> uu tien diem gan toa do (GPS loc ung vien, CLIP xep hang).
RIENG TU: anh chi xu ly trong bo nho, KHONG luu, khong ghi nhat ky.
"""
import io
import json
import math
import os

import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MO = os.path.join(GOC, "models", "clip")
GPS_KM = 1.0
NGUONG_CLIP = 0.75                 # do tuong tu cosine toi thieu de goi y theo hinh (CLIP anh - anh)
_M = {}


def _phien():
    if "s" not in _M:
        import onnxruntime as ort
        f = os.path.join(MO, "vision_model_quantized.onnx")
        if not os.path.exists(f):
            raise FileNotFoundError("chưa có mô hình nhận diện ảnh (chạy thu_thap/anh_nhan_dien.py)")
        s = ort.InferenceSession(f, providers=["CPUExecutionProvider"])
        cfg = json.load(open(os.path.join(MO, "preprocessor_config.json"), encoding="utf-8"))
        _M.update(s=s, ten_vao=s.get_inputs()[0].name, ra=[o.name for o in s.get_outputs()],
                  mean=np.array(cfg.get("image_mean", [0.48145466, 0.4578275, 0.40821073]), np.float32),
                  std=np.array(cfg.get("image_std", [0.26862954, 0.26130258, 0.27577711]), np.float32))
    return _M


def _tien_xu_ly(du_lieu):
    """anh (bytes) -> mang 1x3x224x224: canh ngan 224 (bicubic), cat giua, chuan hoa theo CLIP."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(du_lieu))).convert("RGB")
    w, h = im.size
    tl = 224 / min(w, h)
    im = im.resize((max(224, round(w * tl)), max(224, round(h * tl))), Image.BICUBIC)
    w, h = im.size
    l, t = (w - 224) // 2, (h - 224) // 2
    a = np.asarray(im.crop((l, t, l + 224, t + 224)), dtype=np.float32) / 255.0
    m = _phien()
    a = (a - m["mean"]) / m["std"]
    return a.transpose(2, 0, 1)[None]


def ma_hoa(du_lieu):
    """anh (bytes) -> vecto CLIP chuan hoa (float32)."""
    m = _phien()
    out = m["s"].run(None, {m["ten_vao"]: _tien_xu_ly(du_lieu)})
    ten = m["ra"]
    v = out[ten.index("image_embeds")] if "image_embeds" in ten else out[0]
    v = np.asarray(v, np.float32).reshape(-1)
    return v / (np.linalg.norm(v) + 1e-9)


def gps_exif(du_lieu):
    """toa do GPS trong EXIF -> (lat, lon) | None."""
    try:
        from PIL import Image
        ex = Image.open(io.BytesIO(du_lieu)).getexif()
        g = ex.get_ifd(0x8825)                       # GPSInfo
        if not g or 2 not in g or 4 not in g:
            return None

        def doi(v, ref):
            d = float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
            return -d if ref in ("S", "W") else d
        la, lo = doi(g[2], g.get(1, "N")), doi(g[4], g.get(3, "E"))
        return (la, lo) if -90 <= la <= 90 and -180 <= lo <= 180 and (la, lo) != (0.0, 0.0) else None
    except Exception:  # noqa: BLE001 - anh khong co / EXIF hong
        return None


def _chi_muc():
    if "ci" not in _M:
        f = os.path.join(MO, "chi_muc_anh.npz")
        z = np.load(f) if os.path.exists(f) else None
        _M["ci"] = (z["vec"].astype(np.float32), z["ma_dd"]) if z is not None and len(z["vec"]) else None
    return _M["ci"]


def _km(a, b, c, d):
    r = math.pi / 180
    x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))


def nhan_dien(dv, du_lieu, n=5):
    """-> dict(gps=(lat, lon)|None, cach, ung_vien=[the dia diem + do_tin, km, ly_do])."""
    b = dv.b
    gps = gps_exif(du_lieu)
    diem = {}                                         # chi so diem app -> dict(clip, km)
    if gps:
        for k, r in enumerate(b.dd):
            if r.get("an") or k in getattr(b, "loai_bo", {}):
                continue
            km = _km(gps[0], gps[1], float(r["lat"]), float(r["lon"]))
            if km <= GPS_KM:
                diem.setdefault(k, {})["km"] = km
    ci = _chi_muc()
    clip_ok = False
    if ci is not None:
        try:
            v = ma_hoa(du_lieu)
            clip_ok = True
            s = ci[0] @ v
            tot = {}
            for sc, ma in zip(s, ci[1]):
                tot[int(ma)] = max(tot.get(int(ma), -1.0), float(sc))
            ma_ve_k = {}
            for k, r in enumerate(b.dd):
                try:
                    ma_ve_k.setdefault(int(float(r.get("ma_dd", -1))), k)
                except (TypeError, ValueError):
                    pass
            for ma, sc in tot.items():
                k = ma_ve_k.get(ma)
                if k is None or (gps and k not in diem):      # co GPS: chi xep lai diem gan vi tri chup
                    continue
                if sc >= NGUONG_CLIP or k in diem:
                    diem.setdefault(k, {})["clip"] = sc
        except FileNotFoundError:
            pass
    def diem_so(x):
        if not gps:                                   # chi theo hinh: do tuong tu (da >= NGUONG_CLIP)
            return x.get("clip", 0.0)
        # co GPS: khoang cach 0..0,5 + phan hinh VUOT nguong 0..0,5 -> diem khong co anh Commons (hoac anh chup
        # khong giong) khong bi diem lan can co anh do vuot len chi vi do tuong tu nen ~0,5-0,7 (03/12/2026)
        return max(0.0, 1.0 - x["km"] / GPS_KM) * 0.5 + max(0.0, x.get("clip", 0.0) - NGUONG_CLIP) * 2
    xep = sorted(diem.items(), key=lambda t: -diem_so(t[1]))[:n]
    ung = []
    for k, x in xep:
        the = dv.the_dia_diem(k, [])
        ly = []
        if "km" in x:
            ly.append(f"cách vị trí chụp ~{x['km'] * 1000:.0f} m" if x["km"] < 1 else f"cách vị trí chụp ~{x['km']:.1f} km")
        if x.get("clip", 0.0) >= NGUONG_CLIP:
            ly.append(f"ảnh giống {round(x['clip'] * 100)}%")
        the.update(do_tin=round(diem_so(x), 3), ly_do=", ".join(ly))
        ung.append(the)
    cach = ("gps+anh" if gps and clip_ok else "gps" if gps else "anh" if clip_ok else "khong")
    return dict(gps=[round(gps[0], 4), round(gps[1], 4)] if gps else None, cach=cach, ung_vien=ung)

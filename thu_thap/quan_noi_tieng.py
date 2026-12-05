# -*- coding: utf-8 -*-
"""
QUAN AN + CA PHE NOI TIENG (02/12/2026, lam thu 5 vung: Ha Noi, TP.HCM, Da Lat, Nha Trang, Phu Quoc + ca phe cho
Da Nang - Hoi An, Hue). "Noi tieng" = duoc MICHELIN Guide 2026 (Bib Gourmand) hoac bai tong hop cua bao / cong du lich
gioi thieu (khong co so luot khach that: Google / Foody khong cho lay du lieu). Moi quan ghi nguon (duong link + ngay bai).

Toa do: KHOP voi quan cung ten tren OpenStreetMap (Overpass, cache _quan_noi_tieng_osm.json) - uu tien cung so nha + ten
duong; khong khop -> Nominatim theo dia chi, CHI nhan ket qua toi muc so nha; van khong co -> BO quan (khong doan toa do).

Ra:
  ung_dung/quan_an_vn.csv  - GIU nguyen dong cua vung khac (Da Nang - Hoi An, Hue: 44 quan ra soat truoc), thay dong cua
                             5 vung o tren bang danh sach duoi day
  ung_dung/ca_phe_vn.csv   - quan ca phe noi tieng: app chi GOI Y GAN DIEM (lich trinh, trang chi tiet), khong xep vao lich
  data_vn/toan_quoc/quan_noi_tieng_khop.csv - nhat ky khop toa do tung quan (osm id / nominatim / bo)
CHAY (tu thu muc tripbuilder):  python thu_thap/quan_noi_tieng.py [--tai-lai]
"""
import csv
import io
import json
import math
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UD = os.path.join(GOC, "ung_dung")
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
F_CACHE = os.path.join(TQ, "_quan_noi_tieng_osm.json")
F_NOM = os.path.join(TQ, "_quan_noi_tieng_nominatim.json")
UA = {"User-Agent": "tripbuilder-research/1.0"}
KHU = {   # khung (nam, tay, bac, dong) tai quan an / ca phe OSM
    "ha_noi": "20.99,105.80,21.06,105.87", "tphcm": "10.74,106.65,10.82,106.75", "da_lat": "11.90,108.40,11.98,108.48",
    "nha_trang": "12.18,109.17,12.30,109.23", "phu_quoc": "10.05,103.90,10.40,104.10",
    "da_nang_hoi_an": "15.85,108.15,16.10,108.35", "hue": "16.43,107.55,16.50,107.63",
    # Ha Giang: khach san trung tam vung o giua cung duong -> khung phu ca TP Ha Giang va Dong Van (noi co quan)
    "ha_giang": "22.78,104.93,23.31,105.40",
    # Moc Chau: tam vung uoc luong lech ~18 km ve phia tay thi tran -> khung phu thi tran Moc Chau + Nong Truong
    "moc_chau": "20.80,104.40,20.95,104.72",
}
THANH_PHO = {"ha_noi": "Hà Nội", "tphcm": "Hồ Chí Minh", "da_lat": "Đà Lạt", "nha_trang": "Nha Trang", "phu_quoc": "Phú Quốc",
             "da_nang_hoi_an": "Đà Nẵng", "hue": "Huế"}
# quan an cua Da Nang - Hoi An, Hue: 44 quan ra soat tay tu truoc (khong o file nguon) -> GIU nguyen
VUNG_GIU_QUAN = ("da_nang_hoi_an", "hue")

# ---------------------------------------------------------------- DANH SACH QUAN (CSV co nguon)
# data_vn/toan_quoc/quan_noi_tieng_nguon.csv: 1 dong = 1 quan. loai (quan / ca_phe), vung, khu, ten, mon (mon / do uong
# noi bat), so + duong (dia chi theo nguon), bua (quan an: sang;trua;toi), mo, dong, gia_min, gia_max, gia_nguon /
# gio_nguon (1 = co trong nguon, 0 = uoc luong theo mon), nguon ("ten bai @ url | ..."), ghi_chu, ten_osm (ten khac de khop).
F_NGUON = os.path.join(TQ, "quan_noi_tieng_nguon.csv")


def doc_nguon():
    out = {"quan": [], "ca_phe": []}
    for r in csv.DictReader(open(F_NGUON, encoding="utf-8")):
        ng = [tuple(s.strip() for s in p.split(" @ ", 1)) for p in r["nguon"].split(" | ") if " @ " in p]
        out[r["loai"]].append(dict(vung=r["vung"], khu=r["khu"], ten=r["ten"], mon=r["mon"], so=r["so"], duong=r["duong"],
                                   bua=r["bua"], mo=r["mo"], dong=r["dong"], gia_min=int(r["gia_min"]),
                                   gia_max=int(r["gia_max"]), gia_ng=r["gia_nguon"] == "1", gio_ng=r["gio_nguon"] == "1",
                                   nguon=ng, ghi_chu=r["ghi_chu"],
                                   ten_osm=tuple(s for s in r["ten_osm"].split(";") if s.strip())))
    return out


def khung_vung(vung):
    """khung tai quan OSM: KHU (thanh pho lon, ve tay) | khach san trung tam vung +- 0.07 do (~15 km)."""
    if vung in KHU:
        return KHU[vung]
    import pandas as pd
    cp = pd.concat([pd.read_csv(os.path.join(UD, f), encoding="utf-8") for f in ("chi_phi_vn.csv", "chi_phi_vung_them.csv")])
    c = cp.set_index("vung").loc[vung]
    la, lo = float(c["khach_san_lat"]), float(c["khach_san_lon"])
    return f"{la - 0.07:.3f},{lo - 0.07:.3f},{la + 0.07:.3f},{lo + 0.07:.3f}"


# ---------------------------------------------------------------- KHOP TOA DO
def chuan(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9/]+", " ", s).strip()


BO_TU = {"quan", "nha", "hang", "cafe", "ca", "phe", "coffee", "caffe", "cafe", "tiem", "the", "restaurant", "kafe", "&"}


def tu(s):
    return {w for w in chuan(s).split() if w not in BO_TU and len(w) > 1} or set(chuan(s).split())


def km(a, b, c, d):
    return math.hypot((a - c) * 111.0, (b - d) * 111.0 * math.cos(math.radians(a)))


def tai_osm(vungs, tai_lai=False):
    d = {} if tai_lai or not os.path.exists(F_CACHE) else json.load(open(F_CACHE, encoding="utf-8"))
    for v in vungs:
        if v in d:
            continue
        bb = khung_vung(v)
        qy = (f'[out:json][timeout:120];nwr["amenity"~"^(restaurant|cafe|fast_food|ice_cream|food_court|bar|pub)$"]'
              f'["name"]({bb});out center tags;')
        for lan in range(8):
            may = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
            try:
                req = urllib.request.Request(may, data=urllib.parse.urlencode({"data": qy}).encode(), headers=UA)
                j = json.loads(urllib.request.urlopen(req, timeout=180).read())
                break
            except Exception as e:  # noqa: BLE001
                print(f"  {v}: Overpass loi lan {lan + 1} ({repr(e)[:60]}), nghi 20 s", flush=True)
                time.sleep(20)
        else:
            raise SystemExit(f"khong tai duoc OSM cho {v}")
        d[v] = [dict(id=f"{e['type']}/{e['id']}", ten=e.get("tags", {}).get("name", ""),
                     ten_khac=" ".join(e.get("tags", {}).get(k, "") for k in ("name:vi", "name:en", "brand")),
                     amenity=e.get("tags", {}).get("amenity", ""),
                     lat=e.get("lat", e.get("center", {}).get("lat")), lon=e.get("lon", e.get("center", {}).get("lon")),
                     so=e.get("tags", {}).get("addr:housenumber", ""), duong=e.get("tags", {}).get("addr:street", ""),
                     gio=e.get("tags", {}).get("opening_hours", "")) for e in j["elements"]]
        json.dump(d, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  {v}: {len(d[v])} quan OSM", flush=True)
        time.sleep(5)
    return d


def ung_vien_osm(x, ds):
    """-> [(osm, jaccard_ten, cung_dia_chi)] sap xep tot truoc. Ten so theo HAI CHIEU (Jaccard tu khoa, bo tu chung
    'quan / ca phe / nha hang...'): 'Pho Phuong' KHONG khop 'Pho Hung - Nguyen Tri Phuong'. Dia chi: cung so nha + duong."""
    muc = [m for m in [tu(x["ten"])] + [tu(t) for t in x["ten_osm"]] if m]
    so, duong = chuan(x["so"]).split("/")[0], chuan(x["duong"])
    out = []
    for o in ds:
        t_o = tu(o["ten"] + " " + o["ten_khac"])
        t_o1 = tu(o["ten"])
        j = max(max(len(m & t_o1) / len(m | t_o1), len(m & t_o) / len(m | t_o)) for m in muc)
        dc = bool(so) and bool(duong) and chuan(o["so"]).split("/")[0].split("-")[0] == so and duong in chuan(o["duong"])
        if j >= 0.3:
            out.append((o, j, dc))
    return sorted(out, key=lambda t: (t[2], t[1]), reverse=True)


def nominatim(x, cache):
    """Nominatim theo dia chi -> dict(lat, lon, so_nha | None, bbox [nam, bac, tay, dong] cua ket qua) | None."""
    k = f"{x['so']}|{x['duong']}|{x['vung']}"
    if k not in cache:
        pho = f"{x['so'].split('/')[0]} {x['duong']}".strip()
        if x["vung"] in THANH_PHO:
            p = dict(street=pho, city=THANH_PHO[x["vung"]], country="Vietnam", format="jsonv2", addressdetails=1, limit=1)
        else:                                   # vung khac: gioi han trong khung vung (sau sap nhap 2025 ten tinh / TP doi)
            s_, w_, n_, e_ = khung_vung(x["vung"]).split(",")
            p = dict(street=pho, country="Vietnam", viewbox=f"{w_},{n_},{e_},{s_}", bounded=1, format="jsonv2",
                     addressdetails=1, limit=1)
        req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(p), headers=UA)
        try:
            cache[k] = json.loads(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:  # noqa: BLE001
            print("  nominatim loi", k, repr(e)[:60])
            cache[k] = None
        time.sleep(1.2)                                          # chinh sach Nominatim: <= 1 yeu cau / giay
    r = (cache[k] or [None])[0]
    if not r:
        return None
    return dict(lat=float(r["lat"]), lon=float(r["lon"]), so_nha=(r.get("address") or {}).get("house_number"),
                duong=chuan((r.get("address") or {}).get("road", "")))


# ---------------------------------------------------------------- KHUNG CA CON PHO (Overpass)
# OSM chia 1 pho thanh NHIEU doan (way); Nominatim chi tra 1 doan va gom ca pho trung ten o noi khac -> tai MOI duong co
# ten trong khung thanh pho, gop doan cung ten (bo chu 'Pho' / 'Duong' dau ten) -> do duoc ca con pho.
F_DUONG = os.path.join(TQ, "_quan_noi_tieng_duong.json")
PHO_NGAN_KM = 1.0          # 03/12/2026 nguoi dung dong y noi tu 0,6 km: lay tam pho dai <= 1 km (lech toi ~500 m)


def goc_pho(s):
    w = chuan(s).split()
    while w and w[0] in ("pho", "duong", "d"):
        w = w[1:]
    return re.sub(r"\b(\d{1,2})/(\d{1,2})\b", r"\1 thang \2", " ".join(w))      # "30/4" = "30 thang 4"


def tai_duong(vungs, tai_lai=False):
    d = {} if tai_lai or not os.path.exists(F_DUONG) else json.load(open(F_DUONG, encoding="utf-8"))
    for v in vungs:
        if v in d:
            continue
        bb = khung_vung(v)
        qy = f'[out:json][timeout:150];way["highway"]["name"]({bb});out tags bb;'
        for lan in range(8):
            may = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")[lan % 2]
            try:
                req = urllib.request.Request(may, data=urllib.parse.urlencode({"data": qy}).encode(), headers=UA)
                j = json.loads(urllib.request.urlopen(req, timeout=200).read())
                break
            except Exception as e:  # noqa: BLE001
                print(f"  {v}: Overpass (duong) loi lan {lan + 1} ({repr(e)[:60]}), nghi 20 s", flush=True)
                time.sleep(20)
        else:
            raise SystemExit(f"khong tai duoc duong OSM cho {v}")
        gop = {}
        for e in j["elements"]:
            b = e.get("bounds")
            if not b:
                continue
            g = goc_pho(e["tags"]["name"])
            o = gop.setdefault(g, [b["minlat"], b["maxlat"], b["minlon"], b["maxlon"], 0])
            o[0], o[1], o[2], o[3] = min(o[0], b["minlat"]), max(o[1], b["maxlat"]), min(o[2], b["minlon"]), max(o[3], b["maxlon"])
            o[4] += 1
        d[v] = gop
        json.dump(d, open(F_DUONG, "w", encoding="utf-8"), ensure_ascii=False)
        print(f"  {v}: {len(gop)} pho", flush=True)
        time.sleep(5)
    return d


def trong_bbox(o, bb, them_km=0.2):
    d = them_km / 111.0
    return bb[0] - d <= o["lat"] <= bb[1] + d and bb[2] - d <= o["lon"] <= bb[3] + d


def dinh_vi(x, ds, nom_cache, pho):
    """-> ((lat, lon), cach, ten_osm) | (None, ly_do_bo, '').
    1) quan OSM cung ten + cung dia chi -> lay
    2) quan OSM cung ten (Jaccard >= 0.6) NAM TREN con pho cua nguon (bbox Nominatim + 200 m) hoac gan so nha (<= 300 m)
    3) Nominatim toi SO NHA -> lay
    4) Nominatim chi ra con pho: pho NGAN (duong cheo bbox <= PHO_NGAN_KM) -> tam pho (sai so <= nua do dai); pho dai -> bo."""
    uv = ung_vien_osm(x, ds)
    for o, j, dc in uv:
        if dc and j >= 0.3:
            return (o["lat"], o["lon"]), f"OpenStreetMap {o['id']} – cùng tên + địa chỉ", o["ten"]
    if not x["duong"]:          # nguon khong ghi pho (thi tran nho, vd Phong Nha): chi nhan quan OSM GAN NHU TRUNG TEN
        for o, j, dc in uv:
            if j >= 0.8:
                return (o["lat"], o["lon"]), f"OpenStreetMap {o['id']} – trùng tên (nguồn không ghi phố)", o["ten"]
        return None, "BỎ – nguồn không ghi phố, không có quán trùng tên trên OSM", ""
    n = nominatim(x, nom_cache) if x["duong"] else None
    bb = pho.get(goc_pho(x["duong"])) if x["duong"] else None      # khung CA con pho (gop moi doan cung ten)
    for o, j, dc in uv:
        if j < 0.6:
            continue
        if n and n["so_nha"] and km(o["lat"], o["lon"], n["lat"], n["lon"]) <= 0.3:
            return (o["lat"], o["lon"]), f"OpenStreetMap {o['id']} – cùng tên, cách số nhà ≤ 300 m", o["ten"]
        if bb and trong_bbox(o, bb, 0.1):
            return (o["lat"], o["lon"]), f"OpenStreetMap {o['id']} – cùng tên, nằm trên phố {x['duong']}", o["ten"]
    if n and n["so_nha"] and (not bb or trong_bbox(n, bb, 0.1)):
        return (n["lat"], n["lon"]), f"Nominatim – số nhà {n['so_nha']} {x['duong']}", ""
    if bb:
        cheo = km(bb[0], bb[2], bb[1], bb[3])
        if cheo <= PHO_NGAN_KM:
            return (((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2),
                    f"giữa phố {x['duong']} (cả phố dài {cheo:.2f} km, {bb[4]} đoạn OSM)", "")
        return None, f"BỎ – phố {x['duong']} dài {cheo:.1f} km, không có số nhà", ""
    return None, "BỎ – không tìm được tọa độ", ""


def dong(x, toa, cach, loai):
    ng = x["nguon"]
    gia_ng = bool(x["gia_ng"])
    tc = ("giá, giờ theo nguồn" if gia_ng and x["gio_ng"] else "giá theo nguồn, giờ ước lượng" if gia_ng else
          "giờ theo nguồn, giá ước lượng" if x["gio_ng"] else "ước lượng giá/giờ")
    so = f"{x['so']} " if x["so"] else ""
    d = dict(vung=x["vung"], khu=x["khu"], ten=x["ten"], mon=x["mon"], dia_chi=f"{so}{x['duong']}".strip(),
             lat=round(toa[0], 6), lon=round(toa[1], 6), ghi_nhan=ng[0][0],
             mo=x["mo"], dong=x["dong"], gia_min=int(x["gia_min"]), gia_max=int(x["gia_max"]),
             muc_tin_cay=tc + f"; tọa độ: {cach}",
             ghi_chu=(x["ghi_chu"] + (" " if x["ghi_chu"] else "") + (f"Có trong {len(ng)} nguồn." if len(ng) > 1 else "")).strip(),
             nguon=" ; ".join(u for _, u in ng))
    if loai == "quan":
        d["bua"] = x["bua"]
    return d


def ghi_csv(f, cot, rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=cot, lineterminator="\r\n" if b"\r\n" in (open(f, "rb").read() if os.path.exists(f) else b"")
                       else "\n")
    w.writeheader()
    w.writerows(rows)
    open(f, "w", encoding="utf-8", newline="").write(s.getvalue())


def main(tai_lai=False):
    ng = doc_nguon()
    QUAN, CA_PHE = ng["quan"], ng["ca_phe"]
    vungs = sorted({x["vung"] for x in QUAN + CA_PHE})
    osm = tai_osm(vungs, tai_lai)
    duong = tai_duong(vungs, tai_lai)
    nom = json.load(open(F_NOM, encoding="utf-8")) if os.path.exists(F_NOM) else {}
    nk, ra = [], {"quan": [], "ca_phe": []}
    for loai, ds in (("quan", QUAN), ("ca_phe", CA_PHE)):
        for x in ds:
            toa, cach, ten_o = dinh_vi(x, osm[x["vung"]], nom, duong.get(x["vung"], {}))
            nk.append(dict(loai=loai, vung=x["vung"], ten=x["ten"], dia_chi=f"{x['so']} {x['duong']}".strip(), ket_qua=cach,
                           osm_ten=ten_o, lat=round(toa[0], 6) if toa else "", lon=round(toa[1], 6) if toa else ""))
            if toa:
                ra[loai].append(dong(x, toa, cach, loai))
            json.dump(nom, open(F_NOM, "w", encoding="utf-8"), ensure_ascii=False)    # luu dem dan (Nominatim cham)
    json.dump(nom, open(F_NOM, "w", encoding="utf-8"), ensure_ascii=False)
    ghi_csv(os.path.join(TQ, "quan_noi_tieng_khop.csv"), list(nk[0].keys()), nk)
    # quan_an_vn.csv: giu dong cua Da Nang - Hoi An, Hue (ra soat tay) + vung chua co trong file nguon; thay cac vung con lai
    f_q = os.path.join(UD, "quan_an_vn.csv")
    cu = list(csv.DictReader(open(f_q, encoding="utf-8", newline="")))
    cot = list(cu[0].keys())
    vung_quan = {x["vung"] for x in QUAN} - set(VUNG_GIU_QUAN)
    giu = [r for r in cu if r["vung"] not in vung_quan]
    ghi_csv(f_q, cot, giu + [{c: r.get(c, "") for c in cot} for r in ra["quan"]])
    cot_cf = ["vung", "khu", "ten", "mon", "dia_chi", "lat", "lon", "ghi_nhan", "mo", "dong", "gia_min", "gia_max",
              "muc_tin_cay", "ghi_chu", "nguon"]
    ghi_csv(os.path.join(UD, "ca_phe_vn.csv"), cot_cf, [{c: r.get(c, "") for c in cot_cf} for r in ra["ca_phe"]])
    bo = [x for x in nk if x["ket_qua"].startswith("BỎ")]
    print(f"quan an: {len(ra['quan'])}/{len(QUAN)} (giu {len(giu)} quan vung khac); ca phe: {len(ra['ca_phe'])}/{len(CA_PHE)}; "
          f"bo {len(bo)}: {', '.join(x['ten'] for x in bo)}")


if __name__ == "__main__":
    main("--tai-lai" in sys.argv)

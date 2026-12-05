# -*- coding: utf-8 -*-
"""
Quet tep metadata YFCC100M (SQLite 65.6 GB, kho cong khai Multimedia Commons tren AWS) TRUC TIEP qua HTTP
(tai theo doan, KHONG luu ca tep) va giu lai cac anh co toa do nam trong khung Rome / Florence / Pisa.

Cach doc: tu giai ma tung trang (page) SQLite loai "table leaf" (0x0D), doc ban ghi (record) cua bang
yfcc100m_dataset(photoid, uid, unickname, datetaken, dateuploaded, capturedevice, title, description, usertags,
machinetags, longitude, latitude, accuracy, ...). Ban ghi qua dai (tran sang trang overflow) bi bo qua neu
toa do nam o phan tran - ty le duoc dem va in ra.

Chia tep thanh N doan chay song song (--doan i/N), moi doan ghi tien do de chay lai tiep khi mang loi.

Ket qua: ../yfcc/anh_<doan>.csv  (photoid, uid, datetaken, lat, lon, accuracy, thanh_pho)

CHAY (tu thu muc tripbuilder):
    python thu_thap/yfcc_quet.py --thu 50          # thu 50 MB dau
    python thu_thap/yfcc_quet.py --doan 0 --so_doan 4  (x4 tien trinh)
"""

import argparse
import csv
import os
import struct
import time
import urllib.request

URL = "https://multimedia-commons.s3-us-west-2.amazonaws.com/tools/etc/yfcc100m_dataset.sql"
TONG = 65644027904
RA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "yfcc")
# khung toa do (lat_min, lat_max, lon_min, lon_max) - rong hon pham vi diem tham quan cua TripBuilder mot chut
KHUNG = {"rome": (41.80, 41.99, 12.35, 12.62), "florence": (43.73, 43.82, 11.17, 11.33),
         "pisa": (43.67, 43.75, 10.35, 10.45)}
# --vung vn: cac diem du lich chinh cua Viet Nam (khung rong hon khu trung tam mot chut)
KHUNG_VN = {"ha_noi": (20.97, 21.08, 105.78, 105.88), "tp_hcm": (10.74, 10.82, 106.65, 106.73),
            "hoi_an": (15.85, 15.90, 108.30, 108.36), "hue": (16.43, 16.50, 107.54, 107.62),
            "da_nang": (16.00, 16.11, 108.18, 108.27), "ha_long": (20.75, 20.98, 106.95, 107.25),
            "da_lat": (11.90, 11.98, 108.40, 108.48), "sa_pa": (22.29, 22.38, 103.80, 103.88),
            "nha_trang": (12.19, 12.29, 109.16, 109.23)}
# --vung vn2: tinh du lich moi + khung MO RONG cho cac thanh pho cu (khung cu cat mat lang tam Hue, Ba Na / Son Tra
# Da Nang, phan lon vinh Ha Long, bien Hoi An ...). Thu tu: o rieng (my_son) truoc o rong.
KHUNG_VN2 = {"my_son": (15.75, 15.79, 108.09, 108.14),
             "hue_rong": (16.37, 16.53, 107.50, 107.67), "hoi_an_rong": (15.83, 15.93, 108.27, 108.42),
             "da_nang_rong": (15.94, 16.16, 107.97, 108.33), "ha_long_rong": (20.70, 21.05, 106.95, 107.42),
             "da_lat_rong": (11.85, 12.00, 108.35, 108.55), "sa_pa_rong": (22.24, 22.40, 103.74, 103.95),
             "nha_trang_rong": (12.15, 12.36, 109.14, 109.25),
             "ninh_binh": (20.15, 20.32, 105.84, 106.02), "phu_quoc": (9.95, 10.45, 103.80, 104.10),
             "vung_tau": (10.32, 10.42, 107.05, 107.13), "mui_ne": (10.90, 10.99, 108.08, 108.33),
             "quy_nhon": (13.68, 13.83, 109.17, 109.27), "can_tho": (9.99, 10.09, 105.71, 105.81),
             "ha_giang": (22.75, 23.40, 104.90, 105.50), "phong_nha": (17.45, 17.65, 106.10, 106.35),
             "my_tho_ben_tre": (10.20, 10.40, 106.30, 106.45), "con_dao": (8.64, 8.76, 106.55, 106.69),
             "tam_dao": (21.43, 21.48, 105.61, 105.67), "mai_chau": (20.62, 20.71, 105.04, 105.13),
             "moc_chau": (20.79, 20.91, 104.58, 104.76)}
# --vung vn3 (25/10/2026): cac vung du lich it / khong co anh YFCC trong bo toan quoc (khung = pham vi dia diem + 0,05 do)
KHUNG_VN3 = {'cao_bang': (22.44, 23.03, 106.0, 106.77), 'chau_doc': (10.01, 10.77, 104.4, 105.79), 'ca_mau': (8.84, 9.63, 104.91, 105.38), 'cat_ba': (20.67, 20.92, 106.66, 107.19), 'cat_tien': (10.74, 11.7, 106.65, 108.15), 'con_dao': (8.59, 8.78, 106.49, 106.73), 'ha_giang': (22.66, 23.28, 104.63, 105.46), 'ha_tien': (10.07, 10.55, 104.27, 105.06), 'ly_son': (15.08, 15.48, 108.75, 109.17), 'mai_chau': (20.2, 21.28, 105.02, 105.44), 'moc_chau': (20.39, 21.69, 104.19, 104.87), 'ninh_thuan': (11.13, 11.91, 108.66, 109.27), 'phong_nha': (17.41, 18.0, 106.09, 106.69), 'phu_yen': (12.58, 13.43, 109.14, 109.5), 'quy_nhon': (13.47, 14.11, 108.71, 109.4), 'tay_bac': (21.28, 22.23, 103.57, 104.43), 'tay_nguyen': (12.23, 12.92, 107.65, 108.48), 'tay_ninh': (10.71, 11.43, 106.03, 106.85)}
COT = ["uid", "unickname", "datetaken", "dateuploaded", "capturedevice", "title", "description", "usertags",
       "machinetags", "longitude", "latitude", "accuracy"]


def varint(b, i):
    v = 0
    for k in range(9):
        c = b[i + k]
        if k == 8:
            return (v << 8) | c, i + 9
        v = (v << 7) | (c & 0x7F)
        if c < 0x80:
            return v, i + k + 1
    return v, i + 9


def kich_thuoc(t):
    if t >= 12:
        return (t - 12) // 2 if t % 2 == 0 else (t - 13) // 2
    return [0, 1, 2, 3, 4, 6, 8, 8, 0, 0, 0, 0][t]


def doc_trang(p, U, thong_ke):
    """Tra ve danh sach (photoid, cot...) cho trang table-leaf hop le."""
    if p[0] != 0x0D:
        return []
    n = struct.unpack(">H", p[3:5])[0]
    if n == 0 or n > U // 4:
        return []
    out = []
    X = U - 35
    for j in range(n):
        off = struct.unpack(">H", p[8 + 2 * j:10 + 2 * j])[0]
        if off < 8 or off >= U:
            return out
        try:
            P, i = varint(p, off)
            rowid, i = varint(p, i)
            if P <= X:
                local = P
            else:
                M = ((U - 12) * 32 // 255) - 23
                K = M + ((P - M) % (U - 4))
                local = K if K <= X else M
                thong_ke["tran"] += 1
            rec = p[i:i + local]
            hs, h = varint(rec, 0)
            types = []
            while h < hs:
                t, h = varint(rec, h)
                types.append(t)
            if len(types) < 13:
                continue
            pos = hs
            vals = []
            for t in types[:13]:
                L = kich_thuoc(t)
                if pos + L > len(rec):
                    vals = None
                    break
                if t >= 13 and t % 2 == 1:
                    vals.append(rec[pos:pos + L].decode("utf-8", "replace"))
                elif 1 <= t <= 6:
                    vals.append(int.from_bytes(rec[pos:pos + L], "big", signed=True))
                elif t == 8 or t == 9:
                    vals.append(t - 8)
                else:
                    vals.append(None)
                pos += L
            if vals is None:
                thong_ke["mat_toa_do"] += 1
                continue
            thong_ke["ban_ghi"] += 1
            out.append((rowid, vals))
        except (IndexError, struct.error):
            return out
    return out


def loc(rowid, vals):
    # vals[0] = photoid (NULL vi la rowid), vals[1..] = COT
    try:
        lon, lat = float(vals[10]), float(vals[11])
    except (TypeError, ValueError):
        return None
    for tp, (a, b, c, d) in KHUNG.items():
        if a <= lat <= b and c <= lon <= d:
            return [rowid, vals[1], vals[3], lat, lon, vals[12], tp]
    return None


def quet(bat_dau, ket_thuc, U, ten, log_moi=200):
    os.makedirs(RA, exist_ok=True)
    f_tien_do = os.path.join(RA, f"tien_do_{ten}.txt")
    f_ra = os.path.join(RA, f"anh_{ten}.csv")
    pos = bat_dau
    if os.path.exists(f_tien_do):
        pos = int(open(f_tien_do).read().strip() or bat_dau)
    moi = not os.path.exists(f_ra)
    fo = open(f_ra, "a", newline="", encoding="utf-8")
    w = csv.writer(fo)
    if moi:
        w.writerow(["photoid", "uid", "datetaken", "lat", "lon", "accuracy", "thanh_pho"])
    tk = dict(ban_ghi=0, tran=0, mat_toa_do=0, giu=0)
    t0, khoi = time.time(), 64 * U
    while pos < ket_thuc:
        try:
            het = min(pos + 256 * 1024 * 1024, ket_thuc)          # moi lan mo ket noi: toi da 256 MB
            req = urllib.request.Request(URL, headers={"Range": f"bytes={pos}-{het - 1}"})
            with urllib.request.urlopen(req, timeout=60) as r:
                while pos < het:
                    buf = r.read(min(khoi, het - pos))
                    while len(buf) < min(khoi, het - pos):
                        them = r.read(min(khoi, het - pos) - len(buf))
                        if not them:
                            raise IOError("ket noi dong som")
                        buf += them
                    for k in range(0, len(buf), U):
                        so_trang = (pos + k) // U
                        if so_trang == 0:
                            continue
                        for rowid, vals in doc_trang(buf[k:k + U], U, tk):
                            row = loc(rowid, vals)
                            if row:
                                w.writerow(row)
                                tk["giu"] += 1
                    pos += len(buf)
                    if (pos // khoi) % log_moi == 0:
                        fo.flush()
                        open(f_tien_do, "w").write(str(pos))
                        da = (pos - bat_dau) / (ket_thuc - bat_dau)
                        tg = time.time() - t0
                        print(f"[{ten}] {da:6.1%} | {tk['ban_ghi']:>10} ban ghi, giu {tk['giu']:>7}, tran {tk['tran']}, "
                              f"mat toa do {tk['mat_toa_do']} | {(pos - bat_dau) / max(tg, 1) / 1e6:.1f} MB/s", flush=True)
        except Exception as e:  # mang chap chon -> doi roi doc tiep tu vi tri hien tai
            fo.flush()
            open(f_tien_do, "w").write(str(pos))
            print(f"[{ten}] loi mang tai {pos}: {e} -> thu lai sau 10s", flush=True)
            time.sleep(10)
    fo.flush()
    fo.close()
    open(f_tien_do, "w").write(str(pos))
    print(f"[{ten}] XONG: {tk}", flush=True)
    return tk


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thu", type=int, help="chi quet N MB dau de kiem tra")
    ap.add_argument("--doan", type=int, default=0)
    ap.add_argument("--so_doan", type=int, default=1)
    ap.add_argument("--vung", default="it", choices=["it", "vn", "vn2", "vn3"],
                    help="it: 3 thanh pho Y (mac dinh); vn: 9 diem Viet Nam; vn2: tinh moi + khung mo rong")
    ap.add_argument("--rai", type=int, help="lay mau: quet N doan rai deu trong tep (moi doan --mb MB)")
    ap.add_argument("--mb", type=int, default=350)
    args = ap.parse_args()
    global KHUNG, RA
    if args.vung in ("vn", "vn2", "vn3"):
        KHUNG = {"vn": KHUNG_VN, "vn2": KHUNG_VN2, "vn3": KHUNG_VN3}[args.vung]
        RA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "yfcc_" + args.vung)
    head = urllib.request.urlopen(urllib.request.Request(URL, headers={"Range": "bytes=0-99"}), timeout=60).read()
    U = struct.unpack(">H", head[16:18])[0]
    U = 65536 if U == 1 else U
    print(f"Kich thuoc trang SQLite: {U} byte", flush=True)
    if args.thu:
        tk = quet(0, args.thu * 1024 * 1024 // U * U, U, "thu", log_moi=10 ** 9)
        return
    if args.rai:                                     # lay mau rai deu -> uoc luong cho ca tep
        for k in range(args.rai):
            a = (TONG // args.rai * k + TONG // (2 * args.rai)) // U * U
            quet(a, a + args.mb * 1024 * 1024 // U * U, U, f"rai{k}", log_moi=10 ** 9)
        return
    so_trang = TONG // U
    a = so_trang * args.doan // args.so_doan * U
    b = so_trang * (args.doan + 1) // args.so_doan * U if args.doan < args.so_doan - 1 else TONG
    quet(a, b, U, f"{args.doan}")


if __name__ == "__main__":
    main()

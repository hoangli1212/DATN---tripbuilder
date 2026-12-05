"""KIEM THU ANH + MO TA BO SUNG (05/12/2026, thu_thap/bo_sung_anh_mo_ta.py -> data_vn/toan_quoc/anh_bo_sung.csv,
mo_ta_bo_sung.jsonl): app doc du lieu bo sung, ghi dung nguon, khong co cap ghep sai da biet. Khong goi mang (ANH_THEM=0).
CSDL TAM (TAI_KHOAN_DB, HANH_VI_DB) - khong dung CSDL that.
CHAY: ..\\..\\.venv\\Scripts\\python.exe kiem_thu_anh_mo_ta_bo_sung.py"""
import json
import os
import re
import sys
import tempfile
import time

import pandas as pd

tmp = tempfile.mkdtemp(prefix="kt_bs_")
os.environ["TAI_KHOAN_DB"] = os.path.join(tmp, "tk.db")
os.environ["HANH_VI_DB"] = os.path.join(tmp, "hv.db")
os.environ["CAU_HINH_EMAIL"] = os.path.join(tmp, "email.json")
os.environ["ANH_THEM_CACHE"] = os.path.join(tmp, "anh_them.json")
os.environ["ANH_THEM"] = "0"
os.environ.setdefault("TU_BAT_NHUNG", "0")
os.environ["TRA_WEB_CACHE"] = ""
os.environ.setdefault("TRO_LY_THONG_KE", "")
os.environ.setdefault("TRO_LY_BO_NHO", "0")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TQ = os.path.join(HERE, "..", "..", "data_vn", "toan_quoc")
from fastapi.testclient import TestClient  # noqa: E402

import main  # noqa: E402

dem = [0, 0]


def kt(ten, dk, them=""):
    dem[0] += 1
    dem[1] += bool(dk)
    print(("OK  " if dk else "SAI ") + ten + ("" if dk else f"  [{str(them)[:300]}]"))


A = pd.read_csv(os.path.join(TQ, "anh_bo_sung.csv"), encoding="utf-8-sig")
M = [json.loads(x) for x in open(os.path.join(TQ, "mo_ta_bo_sung.jsonl"), encoding="utf-8")]

# ---------- 1) du lieu: giay phep mo, khong svg / ban do, moi diem <= 8 anh, khong trung tep
kt("anh bo sung: > 1.000 anh, > 300 diem", len(A) > 1000 and A.groupby(["ma_dd", "ten"]).ngroups > 300,
   (len(A), A.groupby(["ma_dd", "ten"]).ngroups))
kt("anh bo sung: chi giay phep CC / Public domain", A.giay_phep.str.match(r"^(CC|Public domain|PD|CC0)", case=False).all(),
   A[~A.giay_phep.str.match(r"^(CC|Public domain|PD|CC0)", case=False)].giay_phep.unique()[:5])
kt("anh bo sung: khong .svg, khong ban do / logo", not A.tep.str.contains(r"\.svg$|\bmap\b|\blogo\b", case=False).any(),
   A[A.tep.str.contains(r"\.svg$|\bmap\b|\blogo\b", case=False)].tep.head(3).tolist())
kt("anh bo sung: moi diem <= 8 anh, khong trung tep", A.groupby(["ma_dd", "ten"]).size().max() <= 8
   and not A.duplicated(["ma_dd", "ten", "tep"]).any())
kt("anh bo sung: anh theo toa do cach diem <= 2,5 km", pd.to_numeric(
    A[A.cach == "commons_toa_do"].kc_m, errors="coerce").max() <= 2500)
kt("mo ta bo sung: nguon Wikipedia / Wikivoyage, url + giay phep CC BY-SA",
   all(x["nguon"] in ("Wikipedia", "Wikivoyage") and x["url"].startswith(f"https://{x['trang']}.{x['nguon'].lower()}.org/")
       and x["giay_phep"] == "CC BY-SA 4.0" for x in M), [x["url"] for x in M][:3])
kt("mo ta bo sung: noi dung du dai (Wikipedia >= 100, Wikivoyage >= 60 ky tu)",
   all(len(x["noi_dung"]) >= (100 if x["nguon"] == "Wikipedia" else 60) for x in M))
SAI = {("Biển Cửa Đại", "Cầu Cửa Đại"), ("Sông Nhật Lệ", "Cầu Nhật Lệ"), ("Nhà Cổ Bình Thủy", "Đình Bình Thủy"),
       ("Đèo Ngang", "Hầm đường bộ Đèo Ngang"), ("Công Viên Thương Bạc", "Tòa Thương Bạc"), ("Hồ Bán Nguyệt", "Crescent Mall"),
       ("Chùa Kim Liên", "Kim Liên (phường)"), ("Ngũ Hành Sơn", "Marble Mountain Air Facility"),
       ("Tháp Chàm", "Tháp Chàm station"), ("Suối Tiên", "Suoi Tien Terminal station"), ("Đầm Thị Nại", "Thị Nại Port"),
       ("Viên Sơn", "Trường Trung học phổ thông chuyên Sơn Tây"), ("Đình Kim", "Đình Kim Ngân")}
kt("mo ta bo sung: khong con cap ghep sai da biet (cau / ga / cang / phuong ...)",
   not [(x["ten"], x["tieu_de"]) for x in M if (x["ten"], x["tieu_de"]) in SAI],
   [(x["ten"], x["tieu_de"]) for x in M if (x["ten"], x["tieu_de"]) in SAI])
kt("mo ta bo sung: khong co bai ve xa / phuong",
   not [x["tieu_de"] for x in M if re.search(r"\((phường|xã|quận|huyện)\)|là một (xã|phường)\b", x["tieu_de"] + x["noi_dung"][:200])])
kt("mo ta Wikivoyage: khong co muc phu thuoc ngu canh ('As above ...')",
   not [x for x in M if re.match(r"(as|see|same as)\b", x["noi_dung"], re.I)])

with TestClient(main.app) as c:
    dv = main.dv
    while not dv.san_sang.is_set():
        time.sleep(0.5)
    H = {"x-phien": "ktBoSung0000001"}
    ma = lambda vung, ten: next(k for k, d in enumerate(dv.b.dd) if d["vung"] == vung and d["ten"] == ten)  # noqa: E731
    # ---------- 2) Dai Noi (truoc 0 anh thu san): bo suu tap tu du lieu bo sung, anh dau bai Wikipedia lam anh dai dien
    dn = ma("hue", "Đại Nội – Kinh thành Huế")
    r = c.get(f"/api/dia_diem/{dn}", headers=H).json()
    ds = r.get("anh_ds") or []
    kt("Dai Noi: >= 3 anh (khong can goi Commons luc mo trang)", len(ds) >= 3, len(ds))
    from urllib.parse import unquote
    kt("Dai Noi: anh dai dien = anh dau bai Wikipedia 'Dai noi.jpg'",
       unquote((r.get("anh") or {}).get("trang", "")).endswith("File:Đại nội.jpg"), r.get("anh"))
    # ---------- 3) Chua Cau: cap sai (Bao tang Sa Huynh) van bi bo, nay co bai dung 'Japanese Bridge'
    cc = ma("da_nang_hoi_an", "Chùa Cầu (Cầu Nhật Bản)")
    gt = c.get(f"/api/dia_diem/{cc}", headers=H).json().get("gioi_thieu") or {}
    kt("Chua Cau: gioi thieu 'Japanese Bridge' (Wikipedia en), khong phai Bao tang Sa Huynh",
       gt.get("tieu_de") == "Japanese Bridge" and gt.get("nguon") == "Wikipedia" and gt.get("ngon_ngu") == "en", gt)
    # ---------- 4) diem chi co mo ta Wikivoyage -> nguon = Wikivoyage
    vy = next(x for x in M if x["nguon"] == "Wikivoyage" and x["ma_dd"] >= 0)
    k = next(j for j, d in enumerate(dv.b.dd) if d["ten"] == vy["ten"] and d["vung"] == vy["vung"])
    gt = c.get(f"/api/dia_diem/{k}", headers=H).json().get("gioi_thieu") or {}
    kt(f"{vy['ten']}: gioi thieu nguon Wikivoyage, url trang Wikivoyage",
       gt.get("nguon") == "Wikivoyage" and "wikivoyage.org" in gt.get("url", ""), gt)
    # ---------- 5) diem Wikipedia san co giu nguyen (khong bi mo ta bo sung de len)
    vm = ma("ha_noi", "Văn Miếu Quốc Tử Giám")
    gt = c.get(f"/api/dia_diem/{vm}", headers=H).json().get("gioi_thieu") or {}
    kt("Van Mieu: van la bai Wikipedia tieng Viet cu, nguon = Wikipedia", gt.get("ngon_ngu") == "vi"
       and gt.get("nguon") == "Wikipedia" and "vi.wikipedia.org" in gt.get("url", ""), gt)
    # ---------- 6) Ho Ban Nguyet: bo bai 'Khu do thi Phu My Hung' (WIKI_SAI)
    hb = [j for j, d in enumerate(dv.b.dd) if d["ten"] == "Hồ Bán Nguyệt"]
    gts = [(c.get(f"/api/dia_diem/{j}", headers=H).json().get("gioi_thieu") or {}).get("tieu_de") for j in hb]
    kt("Ho Ban Nguyet: khong gan bai 'Khu do thi Phu My Hung' / 'Crescent Mall'", hb and not {
        "Khu đô thị Phú Mỹ Hưng", "Crescent Mall"} & set(gts), gts)
    # ---------- 7) diem them tinh (ma_dd -1) nhan anh theo (vung, ten)
    tinh = A[A.ma_dd < 0].iloc[0]
    k = next((j for j, d in enumerate(dv.b.dd) if d["ten"] == tinh.ten and d["vung"] == tinh.vung), None)
    r = c.get(f"/api/dia_diem/{k}", headers=H).json() if k is not None else {}
    kt(f"diem them tinh '{tinh.ten}': co anh bo sung theo ten", k is not None and r.get("anh") and r.get("anh_ds"),
       (k, r.get("anh")))
    # ---------- 8) lich: anh nho cho diem chi co anh bo sung
    r = c.post("/api/mot_cau", json={"cau": "Huế 2 ngày 2 người 4 triệu thích văn hóa lịch sử", "ngay_bd": "2026-12-10"},
               headers=H).json()
    dd_lich = [m for n in r.get("lich", {}).get("ngay", []) for m in n.get("muc", []) if m.get("loai_nut") == "dia_danh"]
    # moi dia danh co anh trong du lieu (thu san + bo sung) deu hien anh nho trong lich
    thieu = [m["ten"] for m in dd_lich if dv.kp.anh_cua(m["ma"]) and not m.get("anh")]
    kt("lich Hue: dia danh co anh (ke ca anh bo sung) deu hien anh nho", dd_lich and not thieu, thieu)
    kt("lich Hue: co dia danh dung anh bo sung", any(dv.kp.anh_cua(m["ma"]) and int(float(dv.b.dd[m["ma"]]["ma_dd"])) in
                                                     set(A.ma_dd) for m in dd_lich), [m["ten"] for m in dd_lich])
    # ---------- 9) mo ta "Tong hop" (thu_thap/tra_mo_ta_web.py: viet lai tu trich doan Tavily, co ghi nguon)
    T = [json.loads(x) for x in open(os.path.join(TQ, "mo_ta_tong_hop_web.jsonl"), encoding="utf-8") if x.strip()]
    CACHE = json.load(open(os.path.join(TQ, "_tra_mo_ta_web_cache.json"), encoding="utf-8"))
    url_cache = {r["url"] for v in CACHE.values() for r in v.get("results", [])}
    kt("tong hop: > 300 diem, khoa (ma_dd, vung, ten) khong trung",
       len(T) > 300 and len({(x["ma_dd"], x["vung"], x["ten"]) for x in T}) == len(T), len(T))
    kt("tong hop: 80-900 ky tu, co nguon, ngay tra, cach = tavily_viet_lai",
       all(80 <= len(x["noi_dung"]) <= 900 and x["nguon"] and x["ngay_tra"] == "05/12/2026"
           and x["cach"] == "tavily_viet_lai" for x in T))
    kt("tong hop: moi url nguon deu co trong ket qua tra cuu da luu (khong go tay)",
       all(n["url"] in url_cache for x in T for n in x["nguon"]),
       [n["url"] for x in T for n in x["nguon"] if n["url"] not in url_cache][:3])
    kt("tong hop: khong lay nguon chi la facebook / youtube / tiktok",
       not [x["ten"] for x in T if all(re.search(r"facebook\.com|youtube\.com|tiktok\.com", n["url"]) for n in x["nguon"])])
    kt("tong hop: khong ghi gia ve / gio mo cua (de loi thoi)",
       not [x["ten"] for x in T if re.search(r"\d[\d.]*\s*(đ|đồng|VNĐ|VND)\b|giá vé|giờ mở cửa|\d{1,2}h\d{0,2}\s*[-–]\s*\d{1,2}h",
                                             x["noi_dung"], re.I)])
    kt("tong hop: khong de len diem da co Wikipedia / Wikivoyage",
       not {(x["ma_dd"], x["ten"]) for x in T} & {(x["ma_dd"], x["ten"]) for x in M})
    th = T[0]
    k = next(j for j, d in enumerate(dv.b.dd) if d["ten"] == th["ten"] and d["vung"] == th["vung"])
    gt = c.get(f"/api/dia_diem/{k}", headers=H).json().get("gioi_thieu") or {}
    kt(f"{th['ten']}: API tra nguon 'Tong hop', nguon_ds + ngay_tra, khong ghi giay phep CC",
       gt.get("nguon") == "Tổng hợp" and gt.get("nguon_ds") == th["nguon"] and gt.get("ngay_tra") == "05/12/2026"
       and gt.get("noi_dung") == th["noi_dung"] and not gt.get("giay_phep"), gt)
    vm2 = c.get(f"/api/dia_diem/{vm}", headers=H).json().get("gioi_thieu") or {}
    kt("Van Mieu: bai Wikipedia khong co nguon_ds, giay phep CC BY-SA 4.0",
       not vm2.get("nguon_ds") and vm2.get("giay_phep") == "CC BY-SA 4.0", vm2)
    co = sum(bool(dv.kp.gioi_thieu_cua(j)) for j, d in enumerate(dv.b.dd) if j not in dv.b.loai_bo and not d.get("an"))
    kt("do phu gioi thieu: > 650 diem dang hien co doan gioi thieu", co > 650, co)
print(f"\n{dem[1]}/{dem[0]} phep thu dat  (CSDL tam: {tmp})")

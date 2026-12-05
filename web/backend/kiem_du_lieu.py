# -*- coding: utf-8 -*-
"""
TU KIEM TRA DU LIEU DIA DIEM (quan tri, 11/2026): luat MINH BACH (khong hoc may) tim diem nghi sai -> hang cho duyet.
Phat hien tu ca nguoi dung: "Du An Can Ho Bien Ha Long - Truc Tiep CDT" (quang cao bat dong san) xep loai "Di tich lich
su" va dang hien trong goi y (ghi_chu_han_che.md muc 95-96).

Luat (moi luat la NGHI VAN, quan tri quyet dinh):
  luu_tru      ten co tu chi noi luu tru / bat dong san (can ho, khach san, resort, du an...)
  kinh_doanh   ten co tu chi co so kinh doanh / dich vu (cong ty, cua hang, nha hang, spa, ngan hang...)
  xa_vung      cach tam vung > 1,5 x phan vi 95 cua cac diem trong vung (va > 30 km)
  trung        cung vung, cach <= 60 m va ten giong (Jaccard tu bo dau >= 0,5)
  gio          thoi luong tham quan dai hon khung gio mo cua
Bo qua: diem da loai khoi goi y; cap (vung, ten, luat) quan tri da danh dau "khong phai loi" (bang nghi_van_bo_qua).
"""
import re

import numpy as np

TU_LUU_TRU = r"\b(căn hộ|can ho|apartments?|condotel|chung cư|khách sạn|hotel|resort|homestay|home stay|hostel|motel|" \
             r"nhà nghỉ|villa|biệt thự|dự án|du an|bất động sản|chủ đầu tư|cđt|cdt)\b"
TU_KINH_DOANH = r"\b(công ty|cty|tnhh|cửa hàng|shop|store|nhà hàng|restaurant|quán|cà phê|cafe|coffee|spa|massage|" \
                r"karaoke|ngân hàng|bank|atm|bệnh viện|phòng khám|nha khoa|trường (?:học|đại học|thpt|thcs|tiểu học|mầm non)|văn phòng|showroom|đại lý|garage|" \
                r"tiệm|salon)\b"
TEN_LUAT = {"luu_tru": "Tên giống nơi lưu trú / bất động sản, không phải điểm tham quan",
            "kinh_doanh": "Tên giống cơ sở kinh doanh / dịch vụ",
            "xa_vung": "Tọa độ xa bất thường so với các điểm khác của vùng",
            "trung": "Có thể trùng với điểm khác gần đó",
            "gio": "Thời lượng tham quan dài hơn khung giờ mở cửa"}
MUC_DO = {"luu_tru": 3, "kinh_doanh": 2, "trung": 2, "xa_vung": 2, "gio": 1}


def _tu(s):
    from hieu_cau import bo_dau
    return set(re.findall(r"[a-z0-9]+", bo_dau(str(s))))


def quet(b, km_tam, bo_qua=()):
    """b = BoLapLichVN; km_tam(vung, lat, lon) -> km; bo_qua = {(vung, ten, luat)} -> [dict nghi van] theo muc do."""
    bo_qua = set(bo_qua)
    ra = []

    def them(k, luat, chi_tiet=""):
        r = b.dd[k]
        if (r["vung"], r["ten"], luat) in bo_qua:
            return
        ra.append(dict(ma=k, vung=r["vung"], ten=r["ten"], nhom=r["nhom"], luat=luat, ly_do=TEN_LUAT[luat],
                       chi_tiet=chi_tiet, muc_do=MUC_DO[luat], an=bool(r.get("an")), lat=r["lat"], lon=r["lon"],
                       nguon=str(r.get("nguon") or "")[:200]))

    re_lt, re_kd = re.compile(TU_LUU_TRU, re.I), re.compile(TU_KINH_DOANH, re.I)
    con = [k for k in range(len(b.dd)) if k not in b.loai_bo]
    for k in con:
        r = b.dd[k]
        ten = str(r["ten"])
        m = re_lt.search(ten)
        if m:
            them(k, "luu_tru", f"chứa “{m.group(0)}”, đang xếp loại {r['nhom']}")
        else:
            m = re_kd.search(ten)
            if m and not re.search(r"\b(chợ|phố|làng|bảo tàng|chùa|đền)\b", ten, re.I):
                them(k, "kinh_doanh", f"chứa “{m.group(0)}”, đang xếp loại {r['nhom']}")
        khung = r["dong_phut"] - r["mo_phut"]
        if khung > 0 and r["phut"] > khung:
            them(k, "gio", f"{int(r['phut'])} phút nhưng mở {r['mo']}–{r['dong']}")
    theo_vung = {}
    for k in con:
        theo_vung.setdefault(b.dd[k]["vung"], []).append(k)
    for v, ks in theo_vung.items():
        if v not in b.cp.index or len(ks) < 5:
            continue
        km = np.array([km_tam(v, b.dd[k]["lat"], b.dd[k]["lon"]) for k in ks])
        tran = max(30.0, 1.5 * float(np.percentile(km, 95)))
        for k, x in zip(ks, km):
            if x > tran:
                them(k, "xa_vung", f"cách tâm vùng {x:.0f} km (95 % điểm trong {np.percentile(km, 95):.0f} km)")
        lat = np.radians([b.dd[k]["lat"] for k in ks])
        lon = np.radians([b.dd[k]["lon"] for k in ks])
        tu = [_tu(b.dd[k]["ten"]) for k in ks]
        for i in range(len(ks)):
            h = np.sin((lat - lat[i]) / 2) ** 2 + np.cos(lat[i]) * np.cos(lat) * np.sin((lon - lon[i]) / 2) ** 2
            m_ = 2 * 6371000 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
            for j in np.where((m_ <= 60) & (np.arange(len(ks)) > i))[0]:
                giao = len(tu[i] & tu[j]) / max(1, len(tu[i] | tu[j]))
                if giao >= 0.5:
                    them(ks[j], "trung", f"cách “{b.dd[ks[i]]['ten']}” {m_[j]:.0f} m")
    ra.sort(key=lambda x: (x["an"], -x["muc_do"], x["vung"], x["ten"]))
    return ra

# -*- coding: utf-8 -*-
"""
DIEM PHAI DI TAU / THUYEN cua app toan quoc (dao trong vung dat lien: Hon Mun, Binh Ba o Nha Trang; dao nho quanh Phu Quoc,
Con Dao, Ha Tien...). Truoc day bo lap lich coi la di taxi toi toa do dao -> sai thoi gian, sai an toan mua bao.
Du lieu, khong dat tay theo tung diem:
  1. OSRM (router.project-osrm.org, ho so driving, ban do OSM) - tuyen tu tam vung toi diem: co buoc 'ferry' -> km pha;
     khoang cach tu toa do diem toi duong o to gan nhat (snap) > 1 km -> diem nam ngoai mang duong bo.
  2. Wikidata P31 (loai thuc the) cua diem co ma Wikidata: dao / dao nho / quan dao -> la dao; nui / dinh -> khong.
LA DAO = P31 la dao, HOAC ten mo dau 'Hon / Dao / Cu Lao / Con' va P31 khong phai nui. VUNG CO DAO = vung co >= 1 diem P31
la dao va ngoai mang duong bo. CAN TAU khi:
  - tuyen co pha VA la dao (chua, mieu, song chi bi OSRM chon pha lam duong tat -> khong tinh; OSRM cong khai khong ho
    tro exclude=ferry de kiem lai), HOAC
  - snap > 1 km VA la dao VA (P31 la dao hoac vung co dao) (Hon Giao o Da Lat la deo / nui -> khong), HOAC
  - snap > 5 km, vung co dao, P31 khong phai nui: hang / vinh giua bien (Hang Sung Sot, Hang Luon, vinh Lan Ha).
  Tru: diem di CAP TREO, ve da gom cap treo (VinWonders / Vinpearl, Hon Thom Phu Quoc - Sun World).
tau_km = max(km pha OSRM, min(snap, khoang cach toi diem di duong bo gan nhat cung vung)) (vd Dao Be cach
dao Ly Son vai km, khong phai 25 km toi dat lien).
3 vung cu (Da Nang - Hoi An, Hue) KHONG xet: Cu Lao Cham da la tour ca ngay, gia ve gom ca no (dieu_chinh_dia_diem.csv).
Ra: data_vn/toan_quoc/diem_can_tau.csv (ma_dd, ten, vung, tau_km, snap_km, pha_km, p31, can_tau, ly_do).
CHAY (tu thu muc tripbuilder, sau xu_ly/tao_dia_diem_toan_quoc_app.py):  python xu_ly/diem_can_tau.py
"""
import json
import os
import sys
import time

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ra_soat_dia_diem import F_CACHE, TQ, goi  # noqa: E402
from tao_du_lieu_toan_quoc import km  # noqa: E402

OUT = os.path.join(TQ, "diem_can_tau.csv")
P31_DAO = {"Q23442", "Q207524", "Q33837", "Q1402592", "Q5398426", "Q1244442", "Q124964"}   # dao, dao nho, quan dao,
#                                                         cum dao, dao chan rao, dao song (cu lao), dao canh quan
P31_NUI = {"Q8502", "Q207326", "Q1437459", "Q54050", "Q133056"}    # nui, dinh, nui da, doi, deo
TEN_DAO = r"^(hòn|đảo|cù lao|quần đảo|cồn)\b"
CAP_TREO = r"(?:vinpearl|vinwonders|^hòn thơm(?: phú quốc)?$)"
SNAP_KM = 1.0
XA_BIEN_KM = 5.0


def main():
    app = pd.read_csv(os.path.join(HERE, "ung_dung", "dia_diem_app_toan_quoc.csv"), encoding="utf-8-sig")
    app = app[app.ma_dd.notna() & ~app.vung.isin(["da_nang_hoi_an", "hue"])]
    vg = pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")
    tam = {r.ma_vung: (r.lat, r.lon) for r in vg.itertuples()}
    dd = pd.read_csv(os.path.join(TQ, "dia_diem_day_du.csv"), encoding="utf-8-sig").set_index("ma_dd")
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    rows = []
    for r in app.itertuples():
        if r.vung not in tam:
            continue
        a = tam[r.vung]
        k_ = f"osrm_route:{a[0]:.5f},{a[1]:.5f};{r.lat:.5f},{r.lon:.5f}"
        moi = k_ not in cache
        j = goi(f"https://router.project-osrm.org/route/v1/driving/{a[1]:.5f},{a[0]:.5f};{r.lon:.5f},{r.lat:.5f}", cache,
                k_, steps="true", overview="false")
        if moi:
            time.sleep(1.0)
        snap_km, pha_km = None, 0.0
        if j and j.get("code") == "Ok":
            snap_km = j["waypoints"][1]["distance"] / 1000
            pha_km = sum(s["distance"] for lg in j["routes"][0]["legs"] for s in lg["steps"] if s["mode"] == "ferry") / 1000
        ma = int(r.ma_dd)
        wd = dd.wikidata.get(ma) if ma in dd.index else None
        p31 = set()
        if isinstance(wd, str) and wd.startswith("Q") and (snap_km or 0) > SNAP_KM:
            e = goi("https://www.wikidata.org/w/api.php", cache, f"wdp31:{wd}", action="wbgetentities", ids=wd,
                    props="claims", format="json")
            for c in ((e or {}).get("entities", {}).get(wd, {}).get("claims", {}).get("P31") or []):
                v = c.get("mainsnak", {}).get("datavalue", {}).get("value", {})
                if isinstance(v, dict) and v.get("id"):
                    p31.add(v["id"])
        rows.append(dict(ma_dd=ma, ten=r.ten, vung=r.vung, lat=r.lat, lon=r.lon, snap_km=snap_km, pha_km=pha_km,
                         p31="|".join(sorted(p31))))
        if moi and len(rows) % 50 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            print(len(rows), flush=True)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    out = pd.DataFrame(rows)
    p31 = out.p31.fillna("").map(lambda x: set(x.split("|")) - {""})
    dao_wd = p31.map(lambda x: bool(x & P31_DAO))
    nui = p31.map(lambda x: bool(x & P31_NUI))
    la_dao = dao_wd | (~nui & out.ten.str.lower().str.match(TEN_DAO))
    snap = out.snap_km.fillna(0)
    co_dao = out.vung.isin(set(out.vung[dao_wd & (snap > SNAP_KM)]))
    can = (((out.pha_km > 0) & la_dao) | ((snap > SNAP_KM) & la_dao & (dao_wd | co_dao))
           | ((snap > XA_BIEN_KM) & co_dao & ~nui))
    cap_treo = out.ten.str.lower().str.contains(CAP_TREO)
    out["can_tau"] = can & ~cap_treo
    ly, tau = [], []
    for r, wd_dao, ct in zip(out.itertuples(), dao_wd, cap_treo):
        if ct and (r.pha_km > 0 or (r.snap_km or 0) > SNAP_KM):
            ly.append("đi cáp treo, vé đã gồm cáp treo – không tính tàu")
        elif not r.can_tau:
            ly.append("")
        elif r.pha_km > 0:
            ly.append(f"tuyến OSRM có phà {r.pha_km:.1f} km")
        else:
            ly.append(f"cách đường bộ {r.snap_km:.1f} km; " + ("Wikidata: đảo" if wd_dao else "tên đảo / giữa vịnh, vùng có đảo"))
        if not r.can_tau:
            tau.append(0.0)
        else:          # duong bien = max(pha, min(snap, toi diem duong bo gan nhat cung vung)); OSRM co the di 1 chang
            #            'pha' ngan (vd sang Hon Tre) roi gan diem vao duong gan nhat -> pha 1 km cho Hon Mun cach bo 8 km
            bo = out[(out.vung == r.vung) & ~out.can_tau]
            gan = float(km(r.lat, r.lon, bo.lat.to_numpy(), bo.lon.to_numpy()).min()) if len(bo) else r.snap_km
            tau.append(round(max(r.pha_km, min(r.snap_km, gan)), 2))
    out["ly_do"], out["tau_km"] = ly, tau
    out.to_csv(OUT, index=False, encoding="utf-8-sig")
    print("can tau:", int(out.can_tau.sum()), "/", len(out))
    print(out[out.can_tau | (out.ly_do != "")].drop(columns=["lat", "lon"]).round(2).to_string())


if __name__ == "__main__":
    main()

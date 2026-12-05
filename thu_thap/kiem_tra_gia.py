# -*- coding: utf-8 -*-
"""
KIEM TRA LAI GIA VE DA DOI CHIEU (chay dinh ky, vd moi tuan): mo lai tung trang nguon trong ung_dung/xac_minh_gia_gio.csv
va tim con so gia da ghi (vd "200.000", "200,000", "200k", "200 000"). Ket qua moi diem:
  khop        : it nhat 1 trang nguon van con con so do
  khong_thay  : mo duoc trang nhung khong con thay con so (gia co the da doi / bai da sua) -> CAN DOI CHIEU LAI
  loi         : khong mo duoc trang nao (trang chan, het han)
Ra: ung_dung/kiem_tra_gia.csv (ten, gia_ve, trang_thai, url_khop, so_url, ngay_kiem_tra) - app hien canh gia.
Khong tu sua gia (gia chi doi khi nguoi doi chieu xac nhan) - script chi bao gia nao CAN xem lai.
CHAY: python kiem_tra_gia.py
"""
import datetime as dt
import os
import re
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = {"User-Agent": "Mozilla/5.0 (tripbuilder-do-an-tot-nghiep; kiem tra gia ve)"}


def mau_gia(p):
    p = int(float(p))
    n = f"{p:,}"
    return {n.replace(",", "."), n, n.replace(",", " "), f"{p // 1000}k", f"{p // 1000}.000", f"{p // 1000} nghìn",
            f"{p // 1000} ngàn"}


def main():
    x = pd.read_csv(os.path.join(GOC, "ung_dung", "xac_minh_gia_gio.csv"), dtype=str).fillna("")
    trang, ra = {}, []
    for r in x.itertuples():
        if not r.gia_ve or float(r.gia_ve) <= 0:
            continue
        urls = [u.strip() for u in r.nguon.split(";") if u.strip().startswith("http")]
        mau = mau_gia(r.gia_ve)
        tt, khop, mo_duoc = "loi", "", 0
        for u in urls:
            if u not in trang:
                try:
                    g = requests.get(u, headers=H, timeout=25)
                    trang[u] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", g.text)) if g.status_code == 200 else None
                except requests.RequestException:
                    trang[u] = None
                time.sleep(1)
            if trang[u] is None:
                continue
            mo_duoc += 1
            if any(m in trang[u] for m in mau):
                tt, khop = "khop", u
                break
        if tt != "khop" and mo_duoc:
            tt = "khong_thay"
        ra.append(dict(ten=r.ten, gia_ve=r.gia_ve, trang_thai=tt, url_khop=khop, so_url=len(urls),
                       ngay_kiem_tra=dt.date.today().isoformat()))
        print(r.ten, tt, flush=True)
    df = pd.DataFrame(ra)
    df.to_csv(os.path.join(GOC, "ung_dung", "kiem_tra_gia.csv"), index=False, encoding="utf-8")
    print(df.trang_thai.value_counts().to_dict())


if __name__ == "__main__":
    main()

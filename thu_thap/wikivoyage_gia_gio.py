# -*- coding: utf-8 -*-
"""
GIO MO CUA VA GIA VE TU MUC LIET KE (listing) CUA WIKIVOYAGE (vi, en) - nguon co cau truc, co ngay cap nhat, CC BY-SA.

Wikivoyage ghi moi diem tham quan bang mau {{see | name= | alt= | lat= | long= | hours= | price= | lastedit= }}
(va {{do}}, {{listing|type=...}}). Lay MA NGUON WIKI cua bai vung (wikivoyage_vung.jsonl) + moi trang con theo quan /
khu (vd 'Hanoi/Old Quarter'), tach cac tham so tren.
GHEP voi dia diem: ten (name hoac alt) giong >= 0,85 (bo dau) VA (cach <= 1 km neu listing co toa do, nguoc lai cung vung).
KHONG chuyen doi / doan: giu nguyen chuoi gia va gio goc; them cot so tien (VND) chi khi chuoi ghi ro don vi
(VND, d, dong, k = nghin) va cot 'mien_phi' khi ghi 'free / mien phi'.
Ra: data_vn/toan_quoc/wikivoyage_listing.csv (moi listing), data_vn/toan_quoc/gia_gio_wikivoyage.csv (listing ghep duoc)
CHAY (tu thu muc tripbuilder):  python thu_thap/wikivoyage_gia_gio.py
"""
import difflib
import os
import re
import sys
import time

import numpy as np
import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path.insert(0, os.path.join(GOC, "xu_ly"))
sys.path.insert(0, os.path.join(GOC, "thu_thap"))
from tao_du_lieu_toan_quoc import bo_dau, km  # noqa: E402
import wiki_toan_quoc as W  # noqa: E402

LOAI = r"see|do|buy|eat|drink|sleep|listing|xem|lam|mua"


def tach_mau(wt):
    """cac mau listing -> list dict tham so (xu ly long nhau {{...}} va [[...]] don gian)."""
    out = []
    for m in re.finditer(r"\{\{\s*(" + LOAI + r")\s*\|", wt, flags=re.I):
        i, sau, j = m.end(), 2, m.end()
        while j < len(wt) and sau > 0:
            if wt.startswith("{{", j):
                sau += 2
                j += 2
            elif wt.startswith("}}", j):
                sau -= 2
                j += 2
            else:
                j += 1
        than = wt[i:j - 2]
        than = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", than)
        p = {"loai_mau": m.group(1).lower()}
        for phan in re.split(r"\|(?![^{]*\}\})", than):
            if "=" in phan:
                k, v = phan.split("=", 1)
                p[k.strip().lower()] = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|'''|''", "", v)).strip()
        out.append(p)
    return out


def so_tien(s):
    """so tien VND nho nhat ghi RO don vi trong chuoi gia; None neu khong ro."""
    s = str(s).lower().replace(",", ".")
    ds = []
    for m in re.finditer(r"(\d{1,3}(?:\.\d{3})+|\d+(?:\.\d+)?)\s*(k|nghìn|ngàn|vnd|vnđ|dong|đồng|đ|d)\b", s):
        n, dv = m.group(1), m.group(2)
        v = float(n.replace(".", "")) if re.match(r"\d{1,3}(\.\d{3})+$", n) else float(n)
        ds.append(v * 1000 if dv in ("k", "nghìn", "ngàn") else v)
    ds = [x for x in ds if 1000 <= x <= 5_000_000]
    return min(ds) if ds else None


def main():
    vy = pd.read_json(os.path.join(TQ, "wikivoyage_vung.jsonl"), lines=True)
    trang = []
    for r in vy.itertuples():
        trang.append((r.trang, r.tieu_de, r.ten_vung))
        j = W.goi(f"https://{r.trang}.wikivoyage.org/w/api.php", action="query", list="allpages",
                  apprefix=r.tieu_de + "/", aplimit=100)
        trang += [(r.trang, p["title"], r.ten_vung) for p in j.get("query", {}).get("allpages", [])]
    print(f"{len(trang)} trang (bai vung + trang con)", flush=True)
    rows = []
    for t, td, vung in trang:
        j = W.goi(f"https://{t}.wikivoyage.org/w/api.php", action="query", prop="revisions", rvprop="content",
                  rvslots="main", titles=td, redirects=1)
        for p in j.get("query", {}).get("pages", {}).values():
            wt = ((p.get("revisions") or [{}])[0].get("slots", {}).get("main", {}) or {}).get("*", "")
            for x in tach_mau(wt):
                if not x.get("name"):
                    continue
                rows.append(dict(trang=t, tieu_de=p.get("title", td), vung=vung, loai_mau=x.get("type", x["loai_mau"]),
                                 name=x.get("name", ""), alt=x.get("alt", ""), lat=x.get("lat", ""), long=x.get("long", ""),
                                 hours=x.get("hours", ""), price=x.get("price", ""), lastedit=x.get("lastedit", ""),
                                 url=f"https://{t}.wikivoyage.org/wiki/" + p.get("title", td).replace(" ", "_")))
        time.sleep(0.5)
    L = pd.DataFrame(rows)
    L.to_csv(os.path.join(TQ, "wikivoyage_listing.csv"), index=False, encoding="utf-8-sig")
    print(f"{len(L)} listing; co gio {int(L.hours.ne('').sum())}, co gia {int(L.price.ne('').sum())}", flush=True)
    # ---------- ghep
    dd = pd.read_csv(os.path.join(TQ, "dia_diem.csv"), encoding="utf-8-sig").fillna("")
    L = L[L.loai_mau.str.lower().isin(["see", "do", "xem", "lam", "listing"]) & (L.hours.ne("") | L.price.ne(""))]
    out = []
    for r in dd.itertuples():
        ten = [bo_dau(r.ten)] + [bo_dau(x) for x in str(r.ten_khac).split("|") if len(x.strip()) >= 4]
        c = L[L.vung == r.vung]
        best = None
        for x in c.itertuples():
            s = max(difflib.SequenceMatcher(None, a, bo_dau(b)).ratio() if b else 0 for a in ten for b in (x.name, x.alt))
            ct = max((1.0 if len(a) >= 6 and a in bo_dau(b) else 0) for a in ten for b in (x.name, x.alt) if b)
            s = max(s, ct)
            if s < 0.85:
                continue
            try:
                if km(r.latitude, r.longitude, float(x.lat), float(x.long)) > 1.0:
                    continue
            except ValueError:
                pass
            if best is None or s > best[0]:
                best = (s, x)
        if best:
            s, x = best
            out.append(dict(ma_dd=r.ma_dd, ten=r.ten, vung=r.vung, ten_wikivoyage=x.name, gio_wikivoyage=x.hours,
                            gia_wikivoyage=x.price, gia_vnd_toi_thieu=so_tien(x.price),
                            mien_phi=bool(re.search(r"\bfree\b|miễn phí", x.price.lower())) and so_tien(x.price) is None,
                            lastedit=x.lastedit, nguon=x.url, giong_ten=round(s, 2)))
    o = pd.DataFrame(out)
    o.to_csv(os.path.join(TQ, "gia_gio_wikivoyage.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: ghep {len(o)} dia diem; co gio {int(o.gio_wikivoyage.ne('').sum())}, co gia {int(o.gia_wikivoyage.ne('').sum())} "
          f"(so tien ro {int(o.gia_vnd_toi_thieu.notna().sum())}, mien phi {int(o.mien_phi.sum())}); "
          f"lastedit: {o.lastedit.str[:4].value_counts().sort_index().to_dict()}")


if __name__ == "__main__":
    main()

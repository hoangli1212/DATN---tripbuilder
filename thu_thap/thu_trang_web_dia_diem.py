# -*- coding: utf-8 -*-
"""
THU THAP - TRANG WEB MO TA cac dia diem 3 vung CHUA CO / CO IT cau (Wikipedia, Wikivoyage khong co bai).

Danh sach URL: du_lieu_train/ba_vung/trang_web_dia_diem.csv (ten, url, rieng, kiem) - URL tim bang cong cu tim kiem web,
  rieng = 1: ca trang viet RIENG ve dia diem (moi doan van thuoc dia diem do);
  rieng = 0: trang chung (top N, bai bao) -> chi lay cau CO NHAC TEN dia diem;
  kiem     : tu bat buoc co trong trang (vd 'Mai Thuc Loan') -> chac chan dung dia diem, khong nham noi cung ten.
Tai HTML GOC (luu ../du_lieu_ngoai/web_dia_diem/), CHI lay chu trong the <p> (bo menu, chan trang, quang cao,
  script); khong dung ban tom tat cua cong cu tim kiem -> cau la nguyen van cua trang.
Dau ra: data_vn/ngoai/trang_web_dia_diem.csv  (ten_dd, url, trang, rieng, kiem_ok, so_doan, noi_dung)

CHAY (tu thu muc tripbuilder):  python thu_thap/thu_trang_web_dia_diem.py
"""

import hashlib
import html
import os
import re
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

import pandas as pd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THO = os.path.join(HERE, "..", "du_lieu_ngoai", "web_dia_diem")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36", "Accept-Language": "vi,en;q=0.8"}
BO_THE = {"script", "style", "nav", "footer", "header", "aside", "form", "noscript", "figcaption", "button", "select"}


class LayDoan(HTMLParser):
    """Gom chu trong <p> (khong nam trong nav / footer / aside / script ...)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.bo_the, self.bo_sau = None, 0                             # vung dang bo qua: ten the + do sau long nhau
        self.trong_p, self.doan, self.cur = False, [], []

    def _dong_p(self):
        s = " ".join("".join(self.cur).split())
        if self.trong_p and len(s) >= 40:
            self.doan.append(s)
        self.trong_p, self.cur = False, []

    def handle_starttag(self, tag, attrs):
        if self.bo_the:
            self.bo_sau += tag == self.bo_the
            return
        lop = " ".join(v or "" for k, v in attrs if k in ("class", "id")).lower()
        if tag in BO_THE or (tag in ("div", "section", "ul") and re.search(
                r"related|sidebar|comment|share|breadcrumb|menu|footer|banner|advert|tag-list|lien-quan|xem-them", lop)):
            self._dong_p()
            self.bo_the, self.bo_sau = tag, 1
            return
        if tag == "p":
            self._dong_p()
            self.trong_p = True

    def handle_endtag(self, tag):
        if self.bo_the:
            if tag == self.bo_the:
                self.bo_sau -= 1
                if self.bo_sau == 0:
                    self.bo_the = None
            return
        if tag == "p":
            self._dong_p()

    def handle_data(self, d):
        if self.trong_p and not self.bo_the:
            self.cur.append(d)


def tai(url):
    os.makedirs(THO, exist_ok=True)
    f = os.path.join(THO, hashlib.md5(url.encode()).hexdigest() + ".html")
    if os.path.exists(f):
        return open(f, encoding="utf-8", errors="ignore").read()
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40)
            b = r.read()
            m = re.search(rb'charset=["\']?([\w-]+)', b[:3000])
            txt = b.decode((m.group(1).decode() if m else "utf-8"), errors="ignore")
            open(f, "w", encoding="utf-8").write(txt)
            return txt
        except Exception as e:                                         # noqa: BLE001
            print(f"   loi {i + 1}: {url[:80]} {e}", flush=True)
            time.sleep(3 * (i + 1))
    return ""


def main():
    ds = pd.read_csv(os.path.join(HERE, "du_lieu_train", "ba_vung", "trang_web_dia_diem.csv"), encoding="utf-8-sig").fillna("")
    rows = []
    for r in ds.itertuples():
        txt = tai(r.url)
        time.sleep(1)
        p = LayDoan()
        try:
            p.feed(txt)
        except Exception as e:                                         # noqa: BLE001
            print("   loi doc HTML", r.url[:80], e)
        doan = list(dict.fromkeys(html.unescape(x) for x in p.doan))
        noi = "\n".join(doan)
        ok = (not r.kiem) or r.kiem.lower() in noi.lower()
        rows.append(dict(ten_dd=r.ten, url=r.url, trang=urllib.parse.urlparse(r.url).netloc, rieng=int(r.rieng),
                         kiem_ok=ok, so_doan=len(doan), noi_dung=noi))
        print(f"  {r.ten[:32]:<32} {len(doan):>3} doan {'' if ok else 'THIEU TU KIEM ' + r.kiem!r} {r.url[:60]}",
              flush=True)
    w = pd.DataFrame(rows)
    w.to_csv(os.path.join(HERE, "data_vn", "ngoai", "trang_web_dia_diem.csv"), index=False, encoding="utf-8-sig")
    print(f"XONG: {len(w)} trang, {int((w.so_doan > 0).sum())} trang co chu, {int(w.kiem_ok.sum())} trang dung dia diem, "
          f"{int(w.so_doan.sum())} doan van")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
THU THAP LICH TRINH TOUR TRONG NUOC cua Vietravel (travel.com.vn) - nguon du lieu hanh trinh Viet Nam thay cho
anh YFCC (YFCC chi du cho 4 thanh pho).

  - Danh sach trang tour lay tu sitemap cong khai (chuong-trinh/sitemap.xml); robots.txt cho phep "*" doc cac trang nay
    (kiem tra lai moi lan chay bang urllib.robotparser).
  - Trang tour la Next.js: du lieu nam trong self.__next_f (JSON) -> lay "tourSchedules" (tung ngay: tieu de, mo ta)
    va "breadCrumbs" (Trong nuoc / Nuoc ngoai, vung, tinh). Mo ta dai duoc tach ra chunk rieng ("$1e") -> giai tham chieu.
  - Chi giu tour co breadCrumbs bat dau "Trong nước". Nghi 1.5 s giua 2 yeu cau; trang da tai thi bo qua (chay lai duoc).

Ket qua: data_tour/vietravel/<pid>.json  {url, pid, tieu_de, vung[], ngay: [{ngay, tieu_de, bua_an, mo_ta}], lay_luc}
CHI dung de trich chuoi dia diem cho nghien cuu; khong phat hanh lai van ban mo ta.

CHAY (tu thu muc tripbuilder):
    python thu_thap/tour_vietravel.py            # toan bo
    python thu_thap/tour_vietravel.py --toi_da 5 # thu 5 trang
"""

import argparse
import datetime
import html
import json
import os
import re
import time
import urllib.request
import urllib.robotparser

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
RA = os.path.join(HERE, "data_tour", "vietravel")
GOC = "https://travel.com.vn"
UA = "Mozilla/5.0 (tripbuilder-thesis-research/1.0)"
NGHI = 1.5


def tai(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def van_ban(h):
    """HTML -> van ban thuan (giu xuong dong giua cac muc)."""
    h = re.sub(r"</(p|li|div|h\d)>|<br\s*/?>", "\n", h or "")
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    return "\n".join(re.sub(r"[ \t\xa0]+", " ", d).strip() for d in t.splitlines() if d.strip())


def giai_flight(s):
    """Ghep cac doan self.__next_f.push([1,"..."]) va tach cac chunk van ban 'id:T<hex>,<noi dung>'."""
    doan = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', s, flags=re.S)
    txt = "".join(json.loads('"' + d + '"') for d in doan)
    chunk = {}
    for m in re.finditer(r"(?:^|\n)([0-9a-f]+):T([0-9a-f]+),", txt):
        n = int(m.group(2), 16)
        b = txt[m.end():].encode("utf-8")[:n].decode("utf-8", "ignore")      # do dai tinh theo byte UTF-8
        chunk["$" + m.group(1)] = b
    return txt, chunk


def lay_mang(txt, khoa):
    """Lay mang JSON ngay sau '"khoa":'."""
    i = txt.find(f'"{khoa}":[')
    if i < 0:
        return None
    try:
        return json.JSONDecoder().raw_decode(txt, txt.index("[", i))[0]
    except ValueError:
        return None


def mot_tour(url):
    s = tai(url)
    txt, chunk = giai_flight(s)
    vung = lay_mang(txt, "breadCrumbs") or []
    lich = lay_mang(txt, "tourSchedules") or []
    m = re.search(r'"pageTitle":"(.*?)"', txt)
    ngay = []
    for d in lich:
        mo_ta = d.get("description") or ""
        mo_ta = chunk.get(mo_ta, mo_ta) if mo_ta.startswith("$") else mo_ta
        ngay.append(dict(ngay=d.get("name", ""), tieu_de=(d.get("title") or "").strip(),
                         bua_an=van_ban(d.get("mealInfor")), mo_ta=van_ban(mo_ta)))
    return dict(url=url, pid=int(url.rsplit("-", 1)[-1]), tieu_de=m.group(1) if m else "",
                vung=[b.get("label", "") for b in vung], ngay=ngay,
                lay_luc=datetime.datetime.now().isoformat(timespec="seconds"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--toi_da", type=int)
    args = ap.parse_args()
    os.makedirs(RA, exist_ok=True)
    rp = urllib.robotparser.RobotFileParser(GOC + "/robots.txt")
    rp.read()
    urls = []
    for sm in ["/chuong-trinh/sitemap.xml", "/du-lich/sitemap.xml"]:
        urls += re.findall(r"<loc>(.*?)</loc>", tai(GOC + sm))
    urls = [u for u in dict.fromkeys(urls) if "-pid-" in u and rp.can_fetch("*", u)]
    print(f"{len(urls)} trang tour duoc phep doc", flush=True)
    dem = dict(moi=0, co_san=0, nuoc_ngoai=0, loi=0, khong_lich=0)
    for k, u in enumerate(urls[:args.toi_da]):
        pid = u.rsplit("-", 1)[-1]
        f = os.path.join(RA, f"{pid}.json")
        if os.path.exists(f) or os.path.exists(f + ".bo"):
            dem["co_san"] += 1
            continue
        try:
            t = mot_tour(u)
        except Exception as e:
            dem["loi"] += 1
            print(f"  loi {u}: {e}", flush=True)
            time.sleep(NGHI * 4)
            continue
        if not t["vung"] or t["vung"][0] != "Trong nước":
            open(f + ".bo", "w", encoding="utf-8").write(json.dumps(t["vung"], ensure_ascii=False))     # danh dau da xet
            dem["nuoc_ngoai"] += 1
        elif not t["ngay"]:
            dem["khong_lich"] += 1
        else:
            json.dump(t, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            dem["moi"] += 1
        if k % 25 == 0:
            print(f"[{k}/{len(urls)}] {dem}", flush=True)
        time.sleep(NGHI)
    print("XONG", dem, flush=True)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
THU THAP LICH TRINH TOUR tu Saigontourist (saigontourist.net) va BestPrice (bestprice.vn) - bo sung cho
tour_vietravel.py. Hai trang render san HTML, lich trinh chia theo "Ngày 1 / Ngày 01 ...".

  - Danh sach trang tour lay tu sitemap cong khai; robots.txt cho phep "*" (kiem tra tung URL bang robotparser).
  - Van ban trang (bo script/style) -> cat theo tieu de "Ngày N" -> moi ngay: dong tieu de + mo ta.
  - Giu lai cac cum IN DAM (<strong>/<b>) trong phan lich trinh: Saigontourist thuong in dam ten dia diem -> nhan
    yeu (weak label) cho mo hinh nhan dien ten dia diem sau nay.
  - Chua loc trong nuoc / nuoc ngoai o buoc nay (loc khi ghep dia diem Viet Nam). Nghi 1.5 s giua 2 yeu cau.

Ket qua: data_tour/<nguon>/<ma>.json  {url, nguon, tieu_de, ngay: [{ngay, tieu_de, mo_ta, in_dam[]}], lay_luc}
CHI dung de trich chuoi dia diem cho nghien cuu; khong phat hanh lai van ban mo ta.

CHAY (tu thu muc tripbuilder):
    python thu_thap/tour_web.py saigontourist bestprice
    python thu_thap/tour_web.py saigontourist --toi_da 3
"""

import argparse
import datetime
import hashlib
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import urllib.robotparser

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # thu muc goc tripbuilder
UA = "Mozilla/5.0 (compatible; academic-research-crawler)"      # khong gui thong tin ca nhan
NGHI = 1.5
NGUON = {
    "saigontourist": dict(goc="https://saigontourist.net", sitemap=["/sitemap.xml"], loc=r"saigontourist\.net/tour/"),
    "bestprice": dict(goc="https://www.bestprice.vn", sitemap=["/tour-detail-sitemap.xml"], loc=r"bestprice\.vn/tour/"),
    "benthanhtourist": dict(goc="https://benthanhtourist.com", sitemap=None, loc=r"benthanhtourist\.com/tour/"),
    "vietran": dict(goc="https://www.vietrantour.com.vn", sitemap=None,
                    loc=r"vietrantour\.com\.vn/(?!cam-nang|tin-tuc|tuyen-dung|lien-he|gioi-thieu)[a-z0-9-]+/?$"),
    "luaviet": dict(goc="https://www.luavietours.com", sitemap=None, loc=r"luavietours\.com/du-lich/du-lich-trong-nuoc/.+/.+"),
    "exotravel": dict(goc="https://www.exotravel.com", sitemap=None, loc=r"exotravel\.com/tours/vietnam/[^/]+/?$"),
    "hoangviet": dict(goc="https://hoangviettravel.vn", sitemap=None, loc=r"hoangviettravel\.vn/tour-[^/]+/?$"),
    "goldentour": dict(goc="https://www.goldentour.vn", sitemap=None, loc=r"goldentour\.vn/tour/"),
    "gadventures": dict(goc="https://www.gadventures.com", sitemap=None,
                        loc=r"gadventures\.com/trips/[^/]*(viet|hanoi|saigon|ho-chi-minh|mekong|halong|hoi-an|indochina)"),
    "intrepid": dict(goc="https://www.intrepidtravel.com", sitemap=None, loc=r"intrepidtravel\.com/en/vietnam/"),
    # them 25/10/2026 (robots.txt cho phep "*"; bo trang tour nuoc ngoai theo URL -> bot tai trang khong dung)
    "pystravel": dict(goc="https://pystravel.vn", sitemap=None, loc=r"pystravel\.vn/tour/\d+-"),
    "viettourist": dict(goc="https://viettourist.com", sitemap=None, loc=r"viettourist\.com/tours?/.+-pid-\d+\.html$"),
    "vietnambooking": dict(goc="https://www.vietnambooking.com", sitemap=None,
                           loc=r"vietnambooking\.com/(\./)?du-lich/tour-[^/]+\.html$"),
    "datviettour": dict(goc="https://datviettour.com.vn", sitemap=None, loc=r"datviettour\.com\.vn/(tour|du-lich)-[^/]+-\d+/?$"),
    # them 25/11/2026 (robots.txt: chi cam URL co tham so ?...; bo tour nuoc ngoai theo URL)
    "ivivu": dict(goc="https://www.ivivu.com", sitemap=["/sitemap/tour.xml"], loc=r"ivivu\.com/du-lich/tour-[^/?]+/\d+$"),
    "indochinavoyages": dict(goc="https://www.indochinavoyages.com", sitemap=["/tour-sitemap.xml"],
                             loc=r"indochinavoyages\.com/tour/[^/]+/?$"),
}
NUOC_NGOAI = re.compile(r"(?<![a-z0-9])(trung-quoc|han-quoc|nhat-ban|thai-lan|singapore|malaysia|indonesia|bali|"
                        r"campuchia|myanmar|philippines|dai-loan|hong-kong|ma-cao|an-do|nepal|bhutan|dubai|"
                        r"tho-nhi-ky|chau-au|thuy-si|new-zealand|ai-cap|nam-phi|maldives|sri-lanka|mong-co|uzbekistan|"
                        r"kazakhstan|trieu-tien|quang-chau|thuong-hai|bac-kinh|truong-gia-gioi|phuong-hoang-co-tran|"
                        r"tokyo|osaka|seoul|jeju|bangkok|pattaya|phuket|paris|london|vatican|fatima|lo-duc|australia|"
                        r"canada|hoa-ky|nuoc-my|chau-my|chau-uc|nuoc-uc|nuoc-phap|nuoc-y|nuoc-duc|nuoc-nga|nuoc-anh)(?![a-z0-9])")
TIEU_DE_NGAY = re.compile(r"^\s*(NGÀY|Ngày|ngày|DAY|Day)\s*0?(\d{1,2})\b\s*[:.\-–]?\s*(.*)$")


def tai(url):
    url = urllib.parse.quote(url, safe=":/?&=%#+,;@~!$*'()-._")      # URL co ky tu Unicode (vd dau ’)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def dong_van_ban(s):
    """HTML -> danh sach dong; the in dam duoc boc bang ky hieu \x01...\x02 de lay ra sau."""
    s = re.sub(r"<(script|style|noscript)\b.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<(strong|b)\b[^>]*>", "\x01", s, flags=re.I)
    s = re.sub(r"</(strong|b)>", "\x02", s, flags=re.I)
    s = re.sub(r"</(p|li|div|h\d|tr|section|article)>|<br\s*/?>", "\n", s, flags=re.I)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return [re.sub(r"\s+", " ", d).strip() for d in s.split("\n") if d.strip(" \t\xa0\x01\x02")]


def tach_ngay(dong):
    """Cat danh sach dong thanh cac ngay theo tieu de 'Ngày N'; chon chuoi ngay 1,2,3... dai nhat."""
    dau = [(k, int(m.group(2)), m.group(3)) for k, d in enumerate(dong)
           if (m := TIEU_DE_NGAY.match(d.replace("\x01", "").replace("\x02", ""))) and len(d) < 160]
    # trang co the lap lich trinh (ban tom tat + chi tiet): lay doan 1..n lien tiep co tong van ban dai nhat
    tot, best = [], 0
    for i, (k, n, _) in enumerate(dau):
        if n != 1:
            continue
        chuoi = [dau[i]]
        for x in dau[i + 1:]:
            if x[1] == chuoi[-1][1] + 1:
                chuoi.append(x)
            elif x[1] == 1:
                break
        ket = chuoi[-1][0] + 60
        dai = sum(len(d) for d in dong[chuoi[0][0]:ket])
        if len(chuoi) > len(tot) or (len(chuoi) == len(tot) and dai > best):
            tot, best = chuoi, dai
    ngay = []
    for i, (k, n, td) in enumerate(tot):
        het = tot[i + 1][0] if i + 1 < len(tot) else min(len(dong), k + 60)
        than = dong[k + 1:het]
        if i + 1 == len(tot):        # ngay cuoi: dung truoc cac muc chung cua trang
            for j, d in enumerate(than):
                if re.match(r"^(Giá tour|Giá từ|Tải lịch trình|Bảng giá|Bao gồm|Không bao gồm|Price|Inclusions|Exclusions|What's included|Điều kiện|Lưu ý|Ghi chú|GIÁ TOUR|DỊCH VỤ|Chính sách)", d):
                    than = than[:j]
                    break
        mo_ta = "\n".join(than)
        in_dam = [re.sub(r"\s+", " ", x).strip(" :-–,.") for x in re.findall(r"\x01([^\x01\x02]{2,80})\x02", mo_ta)]
        ngay.append(dict(ngay=f"Ngày {n}", tieu_de=td.replace("\x01", "").replace("\x02", "").strip(),
                         mo_ta=mo_ta.replace("\x01", "").replace("\x02", ""), in_dam=[x for x in in_dam if x]))
    return ngay


def tach_ivivu(s):
    """ivivu.com: lich trinh nhung trong JSON cua trang ("Schedules":[{"Title":"Ngày 1","ShortDescription":...,
    "Description":"<html da escape>"}])."""
    def giai(x):
        x = re.sub(r"\\+u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), x)
        x = x.replace('\\"', '"').replace("\\/", "/").replace("\\n", "\n").replace("\\r", "")
        return x
    ngay = []
    for m in re.finditer(r'"Title":"(Ng[àa]y\s*0?\d{1,2})","ShortDescription":"((?:[^"\\]|\\.)*)".*?'
                         r'"Description":"((?:[^"\\]|\\.)*)"', s, flags=re.S):
        n = int(re.search(r"\d+", m.group(1)).group())
        if ngay and n != ngay[-1]["_n"] + 1:
            if n == 1:
                break
            continue
        if not ngay and n != 1:
            continue
        mo_ta = "\n".join(dong_van_ban(giai(m.group(3)))).replace("\x01", "").replace("\x02", "")
        ngay.append(dict(_n=n, ngay=f"Ngày {n}", tieu_de=html.unescape(giai(m.group(2))).strip(), mo_ta=mo_ta, in_dam=[]))
    for x in ngay:
        x.pop("_n")
    return ngay


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nguon", nargs="+", choices=list(NGUON))
    ap.add_argument("--toi_da", type=int)
    args = ap.parse_args()
    for ten in args.nguon:
        cfg = NGUON[ten]
        ra = os.path.join(HERE, "data_tour", ten)
        os.makedirs(ra, exist_ok=True)
        rp = urllib.robotparser.RobotFileParser(cfg["goc"] + "/robots.txt")
        for lan in range(3):                      # loi SSL chap chon (vd datviettour) -> thu lai
            try:                                  # doc bang CUNG User-Agent voi luc tai trang (mot so trang chan UA mac dinh)
                rp.parse(tai(cfg["goc"] + "/robots.txt").splitlines())
                break
            except Exception as e:
                print(f"  robots.txt loi ({e}), thu lai", flush=True)
                time.sleep(10)
        else:
            print(f"{ten}: khong doc duoc robots.txt -> bo qua nguon", flush=True)
            continue
        urls = []
        if cfg["sitemap"]:
            for sm in cfg["sitemap"]:
                urls += re.findall(r"<loc>(.*?)</loc>", tai(cfg["goc"] + sm))
        else:                                    # sitemap khai bao trong robots.txt (co the la sitemap index)
            hang, da = list(rp.site_maps() or [cfg["goc"] + "/sitemap.xml"]), set()
            while hang and len(da) < 60:
                x = hang.pop(0)
                if x in da:
                    continue
                da.add(x)
                try:
                    L = re.findall(r"<loc>\s*(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?\s*</loc>", tai(x))
                except Exception:
                    continue
                for l in L:
                    (hang if re.search(r"\.xml(\.gz)?$|sitemap", l) else urls).append(l)
        urls = [u.strip() for u in dict.fromkeys(urls) if re.search(cfg["loc"], u) and rp.can_fetch("*", u.strip())]
        n0 = len(urls)
        urls = [u for u in urls if not NUOC_NGOAI.search(u.lower())]
        if n0 != len(urls):
            print(f"  bo {n0 - len(urls)} trang tour nuoc ngoai (theo URL)", flush=True)
        print(f"{ten}: {len(urls)} trang tour duoc phep doc", flush=True)
        dem = dict(moi=0, co_san=0, khong_lich=0, loi=0)
        for k, u in enumerate(urls[:args.toi_da]):
            ma = hashlib.md5(u.encode()).hexdigest()[:12]
            f = os.path.join(ra, f"{ma}.json")
            if os.path.exists(f) or os.path.exists(f + ".rong"):
                dem["co_san"] += 1
                continue
            try:
                s = tai(u)
            except Exception as e:
                dem["loi"] += 1
                print(f"  loi {u}: {e}", flush=True)
                time.sleep(NGHI * 4)
                continue
            m = re.search(r"<title>(.*?)</title>", s, flags=re.S)
            ngay = tach_ivivu(s) if ten == "ivivu" else tach_ngay(dong_van_ban(s))
            if not ngay:
                open(f + ".rong", "w", encoding="utf-8").write(u)
                dem["khong_lich"] += 1
            else:
                json.dump(dict(url=u, nguon=ten, tieu_de=html.unescape(m.group(1)).strip() if m else "", ngay=ngay,
                               lay_luc=datetime.datetime.now().isoformat(timespec="seconds")),
                          open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                dem["moi"] += 1
            if k % 25 == 0:
                print(f"[{ten} {k}/{len(urls)}] {dem}", flush=True)
            time.sleep(NGHI)
        print(f"{ten} XONG", dem, flush=True)


if __name__ == "__main__":
    main()

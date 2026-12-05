# -*- coding: utf-8 -*-
"""TRA NGUON WEB CHO DIEM CHUA CO GIOI THIEU (05/12/2026).

Diem dang hien trong app ma chua co doan gioi thieu nao (Wikipedia / Wikivoyage, ke ca mo_ta_bo_sung.jsonl):
moi diem 1 luot Tavily Search ("<ten> <vung> giới thiệu", basic, 5 ket qua, quoc gia Viet Nam).
Ket qua tho (url, tieu de, trich doan) luu vao data_vn/toan_quoc/_tra_mo_ta_web_cache.json.
Doan mo ta viet TAY tu cac trich doan nay (co ghi nguon) nam o data_vn/toan_quoc/mo_ta_tong_hop_web.jsonl.

CHAY:  python thu_thap/tra_mo_ta_web.py            tra cac diem con thieu (bo qua diem da co trong cache)
       python thu_thap/tra_mo_ta_web.py xem A B     in trich doan diem thu A..B (de viet mo ta)
       python thu_thap/tra_mo_ta_web.py thu_lai I "cau khac"   tra lai diem I bang cau tim khac (1 luot)
       python thu_thap/tra_mo_ta_web.py ghi <tep lo>           ghi cac doan da viet vao mo_ta_tong_hop_web.jsonl
Can TAVILY_API_KEY (khong in khoa). Ton 1 luot / diem; cache giu lai, chay lai khong ton them."""
import json
import os
import sys
import time

import pandas as pd
import requests

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TQ = os.path.join(GOC, "data_vn", "toan_quoc")
sys.path[:0] = [os.path.join(GOC, "ung_dung")]
F_CACHE = os.path.join(TQ, "_tra_mo_ta_web_cache.json")
F_DS = os.path.join(TQ, "_tra_mo_ta_web_ds.json")
TEN_VUNG = dict(pd.read_csv(os.path.join(TQ, "vung.csv"), encoding="utf-8-sig")[["ma_vung", "ten_vung"]].values)
TEN_VUNG.update(da_nang_hoi_an="Đà Nẵng Hội An", tphcm="TP. Hồ Chí Minh", my_tho_ben_tre="Mỹ Tho Bến Tre")


def ds_thieu():
    """[(k, ma_dd, ten, vung, nhom, lat, lon)] diem dang hien, chua co gioi thieu (tinh ca mo ta bo sung)."""
    os.environ.setdefault("ANH_THEM", "0")
    from kham_pha import KhamPha
    from lap_lich_vn import BoLapLichVN
    b = BoLapLichVN()
    kp = KhamPha(b)
    return [dict(k=k, ma_dd=int(float(d["ma_dd"])), ten=d["ten"], vung=d["vung"], nhom=d["nhom"],
                 lat=float(d["lat"]), lon=float(d["lon"]))
            for k, d in enumerate(b.dd) if k not in b.loai_bo and not d.get("an") and not kp.gioi_thieu_cua(k)]


def cau_tim(x):
    return f"{x['ten']} {TEN_VUNG.get(x['vung'], '')} giới thiệu".strip()


def tavily(q):
    khoa = os.environ["TAVILY_API_KEY"]
    than = {"query": q, "search_depth": "basic", "max_results": 5, "topic": "general", "country": "vietnam",
            "include_answer": False, "include_raw_content": False}
    for lan in range(4):
        r = requests.post("https://api.tavily.com/search", json=than, headers={"Authorization": f"Bearer {khoa}"},
                          timeout=40)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (432, 433):
            raise SystemExit("het han muc Tavily")
        time.sleep(5 * (lan + 1))
    raise RuntimeError(f"Tavily HTTP {r.status_code}")


F_RA = os.path.join(TQ, "mo_ta_tong_hop_web.jsonl")
TEN_MIEN = {"vi.wikipedia.org": "Wikipedia tiếng Việt", "en.wikipedia.org": "Wikipedia tiếng Anh"}


def ten_nguon(url):
    from urllib.parse import urlparse
    h = urlparse(url).netloc.lower()
    h = h[4:] if h.startswith("www.") else h
    return TEN_MIEN.get(h, h)


def ghi(f_lo, cache):
    """doc tep lo (moi dong: chi_so<TAB>so nguon 'j,k'<TAB>doan mo ta) -> cap nhat mo_ta_tong_hop_web.jsonl.
    URL lay tu cache theo so thu tu ket qua (khong go tay). Dong '#' / nguon '-' bo qua."""
    ds = json.load(open(F_DS, encoding="utf-8"))
    cu = {}
    if os.path.exists(F_RA):
        for d in open(F_RA, encoding="utf-8"):
            if d.strip():
                x = json.loads(d)
                cu[(x["ma_dd"], x["vung"], x["ten"])] = x
    them = 0
    for dong in open(f_lo, encoding="utf-8"):
        dong = dong.rstrip("\n")
        if not dong.strip() or dong.startswith("#"):
            continue
        i, nguon, nd = dong.split("\t")
        if nguon.strip() == "-":
            continue
        x = ds[int(i)]
        kq = cache[cau_tim(x)]["results"]
        ng, da = [], set()
        for j in nguon.split(","):
            u = kq[int(j)]["url"]
            if u not in da:
                da.add(u)
                ng.append(dict(ten=ten_nguon(u), url=u))
        nd = " ".join(nd.split())
        assert 80 <= len(nd) <= 900, (i, len(nd))
        cu[(x["ma_dd"], x["vung"], x["ten"])] = dict(ma_dd=x["ma_dd"], ten=x["ten"], vung=x["vung"], noi_dung=nd,
                                                     nguon=ng, ngay_tra="05/12/2026", cach="tavily_viet_lai")
        them += 1
    with open(F_RA, "w", encoding="utf-8") as g:
        for x in sorted(cu.values(), key=lambda x: (x["vung"], x["ten"])):
            g.write(json.dumps(x, ensure_ascii=False) + "\n")
    print("ghi", them, "doan | tong", len(cu))


def main():
    cache = json.load(open(F_CACHE, encoding="utf-8")) if os.path.exists(F_CACHE) else {}
    if len(sys.argv) > 2 and sys.argv[1] == "ghi":
        return ghi(sys.argv[2], cache)
    if len(sys.argv) > 3 and sys.argv[1] == "thu_lai":
        # diem khong co / chi co ket qua kem: tra lai bang cau khac (1 luot), ghi de vao cache theo cau goc
        ds = json.load(open(F_DS, encoding="utf-8"))
        x = ds[int(sys.argv[2])]
        if not os.environ.get("TAVILY_API_KEY"):
            raise SystemExit("thieu TAVILY_API_KEY")
        kq = tavily(sys.argv[3])
        kq["cau_tim_lai"] = sys.argv[3]
        cache[cau_tim(x)] = kq
        json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
        print(sys.argv[2], x["ten"], "->", len(kq.get("results", [])), "ket qua")
        return
    if len(sys.argv) > 1 and sys.argv[1] == "xem":
        ds = json.load(open(F_DS, encoding="utf-8"))
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i, x in enumerate(ds[a:b], a):
            print(f"\n##### [{i}] ma_dd={x['ma_dd']} | {x['ten']} | {x['vung']} | {x['nhom']} | {x['lat']:.4f},{x['lon']:.4f}")
            for j, r in enumerate((cache.get(cau_tim(x)) or {}).get("results", [])[:5]):
                if any(m in r["url"] for m in ("tavily.com", "youtube.com", "tiktok.com")):
                    continue
                nd = " ".join(str(r.get("content", "")).split())
                print(f"  ({j}) {ten_nguon(r['url'])} | {r.get('title', '')[:70]}\n      {nd[:420]}")
        return
    ds = ds_thieu()
    json.dump(ds, open(F_DS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("diem thieu gioi thieu:", len(ds))
    if not os.environ.get("TAVILY_API_KEY"):
        raise SystemExit("thieu TAVILY_API_KEY")
    moi = 0
    for i, x in enumerate(ds):
        q = cau_tim(x)
        if q in cache:
            continue
        cache[q] = tavily(q)
        moi += 1
        if moi % 20 == 0:
            json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
            print(i, "/", len(ds), flush=True)
        time.sleep(0.4)
    json.dump(cache, open(F_CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    print("xong, luot Tavily moi:", moi)


if __name__ == "__main__":
    main()

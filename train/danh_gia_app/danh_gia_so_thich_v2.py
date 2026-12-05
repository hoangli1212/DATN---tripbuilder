# -*- coding: utf-8 -*-
"""
DANH GIA HIEU SO THICH V2 (ung_dung/so_thich_v2.py) so voi bo hieu cau hien tai (hieu_cau_ml). Hai pha TACH RIENG:

  --chon     : chon tham so (w_tk, w_dd, w_ml, chan, nguong, K) tren DEV HAI MIEN, muc tieu = TB ti le dung hoan toan
               tap so thich cua (a) 160 cau chatbot dot 1 (du_lieu_train/hieu_cau/cau_doc_lap_chatbot.json) va (b) 71 cau
               CHUYEN DI (ung_dung/cau_thu.json + cau_thu_doc_lap.json - kieu cau nguoi dung go vao app). Ghi
               models/so_thich_v2.json. (Lan dau chi chon tren cau chatbot -> bo han mo hinh cu, cau chuyen di tut 91,5 % ->
               70,2 %: ghi o muc "Lan thu dau" cua bao cao.)
  --bao-cao  : bao cao MOT LAN tren TEST3 (120 cau chatbot dot 3, lay mau + gan nhan SAU khi dong bang ca ma nguon va tham
               so - md5 trong du_lieu_train/hieu_cau/so_thich_v2_dong_bang*.md5) + ablation; them TEST2 (120 cau dot 2 - da
               nhin 1 lan o lan thu dau) va cau_thu_moi.json (30 cau chuyen di) de tham khao.
Ra: results/so_thich_v2.md
CHAY (tu thu muc tripbuilder):  python train/danh_gia_app/danh_gia_so_thich_v2.py --chon | --bao-cao
"""
import itertools
import json
import os
import sys
import time

import numpy as np

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UD = os.path.join(GOC, "ung_dung")
HC = os.path.join(GOC, "du_lieu_train", "hieu_cau")
sys.path.insert(0, UD)
os.chdir(UD)
import hieu_cau_ml  # noqa: E402
import so_thich_v2 as S  # noqa: E402

LUOI = dict(w_tk=[1.0], w_dd=[0.0, 0.5, 1.0, 2.0], w_ml=[0.0, 0.5, 1.0, 2.0], chan=[0.0, 0.5, 1.0],
            nguong=[0.4, 0.6, 0.8, 1.0, 1.2, 1.5], K=[10], tau_them=[0.75, 1.0, 1.5, 99.0])


def doc(f, tap=None):
    d = json.load(open(f, encoding="utf-8"))
    d = d if isinstance(d, list) else d.get("cau", d)
    return [dict(cau=x["cau"], so_thich=x.get("so_thich", [])) for x in d if tap is None or x.get("tap") == tap]


def cham(du, vang):
    dung = np.mean([set(p) == set(g) for p, g in zip(du, vang)])
    tp = sum(len(set(p) & set(g)) for p, g in zip(du, vang))
    fp = sum(len(set(p) - set(g)) for p, g in zip(du, vang))
    fn = sum(len(set(g) - set(p)) for p, g in zip(du, vang))
    co = [i for i, g in enumerate(vang) if g]
    khong = [i for i, g in enumerate(vang) if not g]
    return dict(dung=dung, F1=2 * tp / max(2 * tp + fp + fn, 1),
                dung_cau_co_so_thich=np.mean([set(du[i]) == set(vang[i]) for i in co]) if co else np.nan,
                ti_le_bia=np.mean([bool(du[i]) for i in khong]) if khong else np.nan, n=len(vang))


def bootstrap(a, b, rng, lan=2000):
    d = np.array(a, float) - np.array(b, float)
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(lan)]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return f"{d.mean():+.3f} [{lo:+.3f}; {hi:+.3f}]" + ("*" if lo > 0 or hi < 0 else "")


def md_bang(rows, cot):
    f = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    return "\n".join(["| " + " | ".join(cot) + " |", "|" + "---|" * len(cot)] +
                     ["| " + " | ".join(f(r.get(c, "")) for c in cot) + " |" for r in rows])


class Bo:
    """bo hieu cau cu + v2, co bo nho dem (ket qua hoc may, doi chieu dia diem)."""
    def __init__(self):
        self.ml, self.v2, self.m, self.dem = hieu_cau_ml.nap(), S.HieuSoThich(), {}, {}
        goc = self.v2.doi_chieu

        def dc(cau):
            k = (cau, int(self.v2.ts["K"]))
            if k not in self.dem:
                self.dem[k] = goc(cau)
            return self.dem[k]
        self.v2.doi_chieu = dc

    def ml_ra(self, cau):
        if cau not in self.m:
            self.m[cau] = self.ml.hieu(cau)
        return self.m[cau]

    def chay(self, ds, ts):
        self.v2.ts = dict(S.MAC_DINH, **ts)
        return [self.v2.hieu_ket_hop(x["cau"], self.ml_ra(x["cau"]))["so_thich"] for x in ds]

    def cu(self, ds):
        return [self.ml_ra(x["cau"]).so_thich for x in ds]


def chon():
    t0 = time.time()
    b = Bo()
    cb = doc(os.path.join(HC, "cau_doc_lap_chatbot.json"))
    trip = doc(os.path.join(UD, "cau_thu.json")) + doc(os.path.join(UD, "cau_thu_doc_lap.json"))
    v_cb, v_trip = [x["so_thich"] for x in cb], [x["so_thich"] for x in trip]
    tot = None
    for vals in itertools.product(*LUOI.values()):
        ts = dict(zip(LUOI, vals))
        a, c = cham(b.chay(cb, ts), v_cb), cham(b.chay(trip, ts), v_trip)
        khoa = (round((a["dung"] + c["dung"]) / 2, 4), round((a["F1"] + c["F1"]) / 2, 4),
                -sum(1 for k in ("w_tk", "w_dd", "w_ml") if ts[k] > 0))
        if tot is None or khoa > tot[0]:
            tot = (khoa, ts, a["dung"], c["dung"])
    goc = dict(cb=cham(b.cu(cb), v_cb)["dung"], trip=cham(b.cu(trip), v_trip)["dung"])
    json.dump(dict(tham_so=tot[1], chon_tren="DEV 2 mien: 160 cau chatbot dot 1 + 71 cau chuyen di (cau_thu, cau_thu_doc_lap)",
                   dev=dict(v2_chatbot=tot[2], v2_chuyen_di=tot[3], cu_chatbot=goc["cb"], cu_chuyen_di=goc["trip"]),
                   lan_thu_dau=dict(tham_so=dict(w_tk=0.5, w_dd=0.0, w_ml=0.0, chan=0.5, nguong=0.4, K=5),
                                    ghi_chu="chi chon tren cau chatbot; TEST2 0,792 (cu 0,475) nhung cau_thu.json 0,702 (cu 0,915)"),
                   ngay=time.strftime("%Y-%m-%d")),
              open(S.F_THAM_SO, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print(f"chon: {tot[1]} | DEV chatbot v2 {tot[2]:.3f} (cu {goc['cb']:.3f}) | DEV chuyen di v2 {tot[3]:.3f} "
          f"(cu {goc['trip']:.3f}) ({time.time() - t0:.0f}s)")


def bao_cao():
    t0 = time.time()
    cfg = json.load(open(S.F_THAM_SO, encoding="utf-8"))
    ts = cfg["tham_so"]
    b = Bo()
    rng = np.random.default_rng(0)
    bo_test = [("TEST3 – 120 câu chatbot, sạch (báo cáo chính)", doc(os.path.join(HC, "cau_doc_lap_chatbot_test3.json"))),
               ("TEST2 – 120 câu chatbot (đã nhìn 1 lần ở lần thử đầu)", doc(os.path.join(HC, "cau_doc_lap_chatbot_test2.json"))),
               ("cau_thu_moi.json – 30 câu chuyến đi", doc(os.path.join(UD, "cau_thu_moi.json")))]
    md = ["# Hiểu sở thích v2 – đánh giá trên câu người dùng độc lập", "",
          "**Bộ câu độc lập:** câu người dùng từ HuggingFace `MartinDang/travel-dataset-chatbot` (viết độc lập với đồ án), lọc "
          "câu có từ chỉ sở thích, lấy mẫu ngẫu nhiên; một người gán nhãn **trước khi chạy mô hình** theo quy tắc ghi trong tệp "
          "(gồm cả câu không có sở thích – câu hỏi thủ tục / thông tin – để đo việc *bịa* sở thích).", "",
          "**Quy trình:** đợt 1 (160 câu) dùng phát triển bộ từ khóa và chọn tham số; mã nguồn `so_thich_v2.py` được **đóng "
          "băng** (md5) trước khi lấy đợt 2. Lần thử đầu chọn tham số chỉ trên câu chatbot → đợt 2 (TEST2) tốt nhưng câu chuyến "
          "đi tụt (91,5 % → 70,2 %), nên chọn lại trên **hai miền** (160 câu chatbot + 71 câu chuyến đi), đóng băng tham số, rồi "
          "mới lấy và gán nhãn **TEST3** (120 câu) – phép thử sạch cho cấu hình cuối.", "",
          f"Tham số chọn: `{ts}` (DEV chatbot {cfg['dev']['v2_chatbot']:.3f} so với cũ {cfg['dev']['cu_chatbot']:.3f}; DEV "
          f"chuyến đi {cfg['dev']['v2_chuyen_di']:.3f} so với cũ {cfg['dev']['cu_chuyen_di']:.3f}).", "",
          "Chỉ số: *đúng* = tập sở thích trùng hoàn toàn nhãn; *tỉ lệ bịa* = câu không có sở thích mà đoán ra sở thích; F1 vi "
          "mô; chênh = (đúng của cách) − (đúng của bộ cũ), bootstrap ghép cặp theo câu, KTC 95 %.", ""]
    cot = ["cach", "dung", "dung_cau_co_so_thich", "ti_le_bia", "F1", "chenh"]
    for ten_bo, ds in bo_test:
        vang = [x["so_thich"] for x in ds]
        cu = b.cu(ds)
        d_cu = [set(p) == set(g) for p, g in zip(cu, vang)]
        rows = [dict(cach="Bộ hiểu câu cũ (hieu_cau_ml)", **cham(cu, vang), chenh="–")]
        bien = [("Hiểu sở thích v2", ts)]
        if ten_bo.startswith("TEST3"):
            bien += [("v2 bỏ đối chiếu địa điểm", dict(ts, w_dd=0.0)), ("v2 bỏ từ khóa", dict(ts, w_tk=0.0)),
                     ("v2 bỏ mô hình cũ", dict(ts, w_ml=0.0)), ("v2 bỏ chặn câu hỏi thủ tục", dict(ts, chan=0.0))]
        for ten, t in bien:
            du = b.chay(ds, t)
            rows.append(dict(cach=ten, **cham(du, vang), chenh=bootstrap([set(p) == set(g) for p, g in zip(du, vang)], d_cu, rng)))
        md += [f"## {ten_bo} (n = {len(ds)})", "", md_bang(rows, cot), ""]
    # vi du giai thich (TEST3)
    b.v2.ts = dict(S.MAC_DINH, **ts)
    md += ["## Ví dụ giải thích (TEST3)", ""]
    n = 0
    for x in bo_test[0][1]:
        r = b.v2.hieu_ket_hop(x["cau"], b.ml_ra(x["cau"]))
        if x["so_thich"] and n < 6:
            n += 1
            md.append(f"- “{x['cau'][:90]}” → **{', '.join(r['so_thich']) or '(không)'}** (nhãn: {', '.join(x['so_thich'])}); "
                      + "; ".join(f"{g} {r['tin_cay'][g]:.2f}: {', '.join(bb[:2])}" for g, bb in r["bang_chung"].items()
                                  if g in r["so_thich"]))
    md += ["", "**Hạn chế:** một người gán nhãn; câu chatbot ngắn, khác câu mô tả cả chuyến đi; nhóm “Giải trí về đêm” dùng "
           "cho mọi hoạt động giải trí (đúng cách app ánh xạ nhóm).", ""]
    open(os.path.join(GOC, "results", "so_thich_v2.md"), "w", encoding="utf-8").write("\n".join(md))
    print("\n".join(md))
    print(f"XONG ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    chon() if "--chon" in sys.argv else bao_cao()

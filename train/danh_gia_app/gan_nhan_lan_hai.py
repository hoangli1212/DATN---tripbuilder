# -*- coding: utf-8 -*-
"""
GAN NHAN LAN HAI + DO DONG THUAN (11/2026) - khac phuc han che "cau danh gia hieu so thich chi do MOT nguoi gan nhan".
KHONG tu sinh nhan: moi nhan phai do NGUOI THAT gan bang trang HTML xuat ra o day.

  --xuat TEN_TAP [--nguoi TEN]   tao trang gan nhan DOC LAP (mo bang trinh duyet, chay offline) tu
                                 du_lieu_train/hieu_cau/cau_doc_lap_chatbot_<TEN_TAP>_chua_nhan.json (KHONG lo nhan cu,
                                 thu tu cau XAO TRON theo ten nguoi gan) -> results/gan_nhan/<tap>_<nguoi>.html.
                                 Nguoi gan bam "Tai ket qua" -> tep JSON; dat vao results/gan_nhan/.
  --tu-app DB                    lay cac cau nguoi dung THAT go vao app (su kien nhap_cau, chi phien DONG Y) tu CSDL
                                 thu nghiem (vd ung_dung/du_lieu_app/thu_nghiem_nguoi_dung.db) -> tep *_chua_nhan.json moi
                                 (tap "app"), roi --xuat app cho 2 nguoi gan.
  --tinh TEN_TAP TEP_NGUOI_2.json [TEP_NGUOI_3.json ...]
                                 do dong thuan nguoi gan 1 (nhan goc) vs nguoi 2..: ti le trung hoan toan, Cohen's kappa
                                 tung nhom, kappa trung binh; danh gia lai mo hinh (hieu so thich v2 + bo cu) theo NHAN
                                 NGUOI 2 va theo NHAN DONG THUAN (cau ca 2 trung) -> results/dong_thuan_<tap>.md
TEN_TAP: "" (dot 1, dev) | test2 | test3 | test4 | test5 | app
CHAY (tu thu muc tripbuilder):  .venv\\Scripts\\python.exe train/danh_gia_app/gan_nhan_lan_hai.py --xuat test3 --nguoi B
"""
import argparse
import hashlib
import html
import json
import os
import random
import sqlite3
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HC = os.path.join(GOC, "du_lieu_train", "hieu_cau")
RA = os.path.join(GOC, "results", "gan_nhan")
NHOM = ["Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"]
QUY_TAC = ("Gán nhóm vào THÍCH khi câu cho thấy người nói MUỐN trải nghiệm loại đó (hỏi gợi ý món ăn → Ẩm thực; muốn mua "
           "quà → Mua sắm; muốn xem bảo tàng, di tích → Văn hóa & lịch sử; chùa, đền, nhà thờ → Tâm linh; biển, núi, thác, "
           "công viên → Thiên nhiên & cảnh quan; quán bar, phố đêm, vui chơi, show → Giải trí về đêm). Gán KHÔNG THÍCH khi "
           "người nói nói rõ không muốn. Câu chỉ hỏi thủ tục (giá tour, đăng ký, phụ phí, visa) mà không nói muốn trải "
           "nghiệm gì → để trống. Một câu có thể có nhiều nhóm hoặc không có nhóm nào.")


def tep(tap, chua_nhan):
    hau = f"_{tap}" if tap else ""
    return os.path.join(HC, f"cau_doc_lap_chatbot{hau}{'_chua_nhan' if chua_nhan else ''}.json")


def doc_nhan(f):
    d = json.load(open(f, encoding="utf-8"))
    return d["cau"] if isinstance(d, dict) else d


# ============================================================================ xuat trang gan nhan
def xuat(tap, nguoi):
    ds = doc_nhan(tep(tap, True))
    thu_tu = list(range(len(ds)))
    random.Random(int(hashlib.md5(f"{tap}|{nguoi}".encode()).hexdigest()[:8], 16)).shuffle(thu_tu)
    os.makedirs(RA, exist_ok=True)
    hang = []
    for i in thu_tu:
        x = ds[i]
        o = "".join(f'<td><input type="checkbox" data-id="{x["id"]}" data-k="t" data-g="{html.escape(g)}"></td>' for g in NHOM)
        o += "".join(f'<td class="kt"><input type="checkbox" data-id="{x["id"]}" data-k="k" data-g="{html.escape(g)}"></td>'
                     for g in NHOM)
        hang.append(f'<tr><td class="c">{html.escape(x["cau"])}</td>{o}</tr>')
    tieu = "".join(f"<th>{html.escape(g)}</th>" for g in NHOM)
    trang = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gán nhãn sở thích – {html.escape(tap or 'dot1')} – {html.escape(nguoi)}</title>
<style>body{{font-family:system-ui,sans-serif;margin:16px;color:#1f2a33;background:#faf7f2}}table{{border-collapse:collapse;width:100%;background:#fff}}
th,td{{border:1px solid #e6e0d5;padding:6px;font-size:14px;vertical-align:top}}th{{position:sticky;top:0;background:#f3efe7;font-size:12px}}
td.c{{max-width:520px}}td.kt,th.kt{{background:#fff4f2}}td input{{transform:scale(1.3)}}.dau{{display:flex;gap:12px;align-items:center;flex-wrap:wrap}}
button{{padding:10px 18px;border-radius:10px;border:0;background:#0f766e;color:#fff;font-weight:600;cursor:pointer}}.nho{{color:#5d6a74;font-size:13px}}</style></head>
<body><div class="dau"><h2>Gán nhãn sở thích ({len(ds)} câu)</h2><button id="tai">⬇ Tải kết quả</button><span class="nho" id="tt"></span></div>
<p class="nho"><b>Quy tắc:</b> {html.escape(QUY_TAC)} Đừng xem nhãn của người khác hay kết quả mô hình. Bài làm tự lưu trong
trình duyệt này; xong thì bấm “Tải kết quả” và gửi tệp JSON.</p>
<table><thead><tr><th>Câu</th>{tieu.replace('<th>', '<th>THÍCH<br>')}{tieu.replace('<th>', '<th class="kt">KHÔNG THÍCH<br>')}</tr></thead>
<tbody>{''.join(hang)}</tbody></table>
<script>
const KHOA = "gan_nhan_{tap}_{nguoi}";
const o = [...document.querySelectorAll("input[type=checkbox]")];
let luu = {{}}; try {{ luu = JSON.parse(localStorage.getItem(KHOA) || "{{}}"); }} catch (e) {{}}
o.forEach(x => {{ const k = x.dataset.id + "|" + x.dataset.k + "|" + x.dataset.g; x.checked = !!luu[k];
  x.onchange = () => {{ luu[k] = x.checked; try {{ localStorage.setItem(KHOA, JSON.stringify(luu)); }} catch (e) {{}} dem(); }}; }});
function dem() {{ const s = new Set(o.filter(x => x.checked).map(x => x.dataset.id));
  document.getElementById("tt").textContent = s.size + " câu đã có ít nhất 1 nhãn (câu không có nhóm nào để trống là hợp lệ)"; }}
dem();
document.getElementById("tai").onclick = () => {{
  const kq = {{}}; {json.dumps([x["id"] for x in ds])}.forEach(i => kq[i] = {{so_thich: [], khong_thich: []}});
  o.filter(x => x.checked).forEach(x => kq[x.dataset.id][x.dataset.k === "t" ? "so_thich" : "khong_thich"].push(x.dataset.g));
  const b = new Blob([JSON.stringify({{tap: "{tap}", nguoi: "{nguoi}", nhan: kq}}, null, 1)], {{type: "application/json"}});
  const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "nhan_{tap or 'dot1'}_{nguoi}.json"; a.click(); }};
</script></body></html>"""
    f = os.path.join(RA, f"{tap or 'dot1'}_{nguoi}.html")
    open(f, "w", encoding="utf-8").write(trang)
    print("ghi", f, "-", len(ds), "cau (thu tu xao tron rieng cho nguoi gan", nguoi + ")")


# ============================================================================ cau that tu app
def tu_app(db):
    if not os.path.exists(db):
        sys.exit(f"khong co {db}")
    with sqlite3.connect(db) as c:
        rows = c.execute("SELECT s.du_lieu FROM su_kien s JOIN phien p USING (ma_phien) WHERE p.dong_y = 1 AND "
                         "s.loai = 'nhap_cau' ORDER BY s.id").fetchall()
    cau = []
    for (d,) in rows:
        try:
            x = (json.loads(d or "{}").get("cau") or "").strip()
        except ValueError:
            continue
        if x and x not in cau:
            cau.append(x)
    f = tep("app", True)
    json.dump([dict(id=i, cau=x) for i, x in enumerate(cau)], open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ghi", f, "-", len(cau), "cau that (khac nhau) tu", db)
    if not cau:
        print("Chua co cau nao: can buoi thu nghiem voi nguoi dung (chay_thu_nghiem.bat) va nguoi dung dong y ghi.")


# ============================================================================ dong thuan
def kappa(a, b):
    """Cohen's kappa nhi phan."""
    n = len(a)
    if n == 0:
        return float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def tinh(tap, tep_khac):
    goc = {x["id"]: x for x in doc_nhan(tep(tap, False))}
    nguoi = []
    for f in tep_khac:
        d = json.load(open(f, encoding="utf-8"))
        nguoi.append((d.get("nguoi", os.path.basename(f)), {int(k): v for k, v in d["nhan"].items()}))
    ids = sorted(set(goc).intersection(*[set(n[1]) for n in nguoi]))
    dong = [f"# Đồng thuận gán nhãn sở thích – tập `{tap or 'dot1'}` ({len(ids)} câu)", "",
            "Người 1 = nhãn gốc của tác giả; người 2.. = gán độc lập bằng trang `gan_nhan_lan_hai.py --xuat` (thứ tự xáo "
            "trộn, không thấy nhãn gốc / kết quả mô hình).", "",
            "| Người | Trùng hoàn toàn (thích) | κ trung bình 6 nhóm | " + " | ".join(f"κ {g}" for g in NHOM) + " |",
            "|---|---|---|" + "---|" * len(NHOM)]
    for ten, nh in nguoi:
        trung = sum(set(goc[i]["so_thich"]) == set(nh[i]["so_thich"]) for i in ids) / len(ids)
        ks = [kappa([g in goc[i]["so_thich"] for i in ids], [g in nh[i]["so_thich"] for i in ids]) for g in NHOM]
        kk = [k for k in ks if k == k]
        dong.append(f"| {ten} | {trung:.1%} | {sum(kk) / len(kk):.2f} | " + " | ".join(f"{k:.2f}" for k in ks) + " |")
    # danh gia lai mo hinh theo nhan nguoi 2 va nhan dong thuan
    sys.path.insert(0, os.path.join(GOC, "ung_dung"))
    os.chdir(os.path.join(GOC, "ung_dung"))
    import hieu_cau_ml
    import so_thich_v2 as S
    ml, v2 = hieu_cau_ml.nap(), S.HieuSoThich()
    du = {}
    for i in ids:
        y = ml.hieu(goc[i]["cau"])
        du[i] = (set(v2.hieu_ket_hop(goc[i]["cau"], y)["so_thich"]), set(y.so_thich))
    dong += ["", "## Mô hình đo theo từng bộ nhãn (tỉ lệ câu đúng hoàn toàn phần sở thích)", "",
             "| Bộ nhãn | Số câu | Hiểu sở thích v2 (app) | Bộ hiểu câu cũ |", "|---|---|---|---|"]
    bo = [("Người 1 (gốc)", {i: set(goc[i]["so_thich"]) for i in ids})]
    bo += [(ten, {i: set(nh[i]["so_thich"]) for i in ids}) for ten, nh in nguoi]
    dt = {i: set(goc[i]["so_thich"]) for i in ids if all(set(nh[i]["so_thich"]) == set(goc[i]["so_thich"]) for _, nh in nguoi)}
    bo.append(("Đồng thuận (mọi người trùng)", dt))
    for ten, nh in bo:
        if not nh:
            continue
        a = sum(du[i][0] == nh[i] for i in nh) / len(nh)
        b = sum(du[i][1] == nh[i] for i in nh) / len(nh)
        dong.append(f"| {ten} | {len(nh)} | {a:.1%} | {b:.1%} |")
    dong += ["", "Đọc: κ ≥ 0,8 rất tốt; 0,6–0,8 tốt; < 0,6 – quy tắc gán nhãn còn mơ hồ, kết quả mô hình nên báo theo nhãn "
             "đồng thuận."]
    f = os.path.join(GOC, "results", f"dong_thuan_{tap or 'dot1'}.md")
    open(f, "w", encoding="utf-8").write("\n".join(dong) + "\n")
    print("\n".join(dong))
    print("ghi", f)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--xuat")
    p.add_argument("--nguoi", default="B")
    p.add_argument("--tu-app")
    p.add_argument("--tinh", nargs="+")
    a = p.parse_args()
    if a.xuat is not None:
        xuat("" if a.xuat in ("dot1", "dev") else a.xuat, a.nguoi)
    elif a.tu_app:
        tu_app(a.tu_app)
    elif a.tinh:
        tinh("" if a.tinh[0] in ("dot1", "dev") else a.tinh[0], a.tinh[1:])
    else:
        p.print_help()

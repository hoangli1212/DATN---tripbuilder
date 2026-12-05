# -*- coding: utf-8 -*-
"""
KIEM THU GIAO DIEN THAT bang Playwright (github.com/microsoft/playwright-python, Apache-2.0; 22/11/2026) - thay cac script
CDP tu viet. Tu bat MAY CHU TAM (cong 8011, CSDL TAM, khong khoa Groq / Tavily, khong goi ban do / thoi tiet / anh ngoai)
roi mo app bang Microsoft Edge CAI SAN tren may (channel="msedge" - khong tai trinh duyet).

Kiem: huong dan nhanh (driver.js), lich mau thang hang, lap lich + tai lai, bieu do chi phi (thanh phan doan + Recharts),
dang lich tuan (FullCalendar), keo tha bang ban phim (dnd-kit), ban do (duong net dut khi tat OSRM, nut vi tri, cho o gom
nhom, ban do ngoai tuyen), anh lich trinh tai ve (html-to-image), xem anh toan man hinh (lightbox), tieng Anh (i18next),
tro ly tra loi dan (SSE), nhac chuyen di, giao dien dien thoai, loi JavaScript.
Them 22/11/2026 (dot 2): gan toi + gui vi tri (vi tri GIA cua Playwright), diem dung doc duong, lap lich tu yeu thich,
the san sang -> mo dung muc, nhat ky, hanh trinh, quy doi tien (ty gia GIA tu tep cuc bo).

CHAY (tu thu muc tripbuilder):  .venv\\Scripts\\python.exe web\\kiem_thu_giao_dien.py      (giao dien phai da build)
Anh chup: thu muc tam in ra cuoi.  Can ~2 GB RAM trong (may chu + Edge).
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request

from xml.sax.saxutils import escape as _esc

from playwright.sync_api import sync_playwright

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONG = int(os.environ.get("CONG_KIEM_THU", "8011"))
URL = f"http://localhost:{CONG}"
TMP = tempfile.mkdtemp(prefix="kt_gd_")
ANH = os.path.join(TMP, "anh")
os.makedirs(ANH, exist_ok=True)
kq = []


def kt(ten, dk, them=""):
    kq.append(bool(dk))
    print(("OK  " if dk else "SAI ") + ten + (f"  [{them}]" if them and not dk else ""), flush=True)


def bat_may_chu():
    env = {k: v for k, v in os.environ.items() if k not in ("GROQ_API_KEY", "TRO_LY_KEY", "TRO_LY_DU_PHONG_KEY",
                                                              "TRO_LY_DU_PHONG_URL", "TAVILY_API_KEY", "WEATHERAPI_KEY",
                                                              "SEARXNG_URL", "VALHALLA_URL", "PHOTON_URL", "SENTRY_DSN",
                                                              "SERPAPI_KEY", "SERPAPI_TOI_DA_THANG")}
    env.update(TAI_KHOAN_DB=os.path.join(TMP, "tk.db"), HANH_VI_DB=os.path.join(TMP, "hv.db"),
               CAU_HINH_EMAIL=os.path.join(TMP, "email.json"), DUONG_DI_DB=os.path.join(TMP, "dd.db"),
               VAPID_FILE=os.path.join(TMP, "vapid.pem"), SESSION_SECRET="kiem-thu-giao-dien", TAT_THONG_BAO_DAY="1",
               ANH_THEM="0", ANH_THEM_CACHE=os.path.join(TMP, "anh_them.json"), TU_BAT_NHUNG="0", OSRM_URL="",
               PYTHONIOENCODING="utf-8")
    # ty gia GIA (tep cuc bo, khong goi ExchangeRate-API that)
    f_tg = os.path.join(TMP, "ty_gia_gia.json")
    with open(f_tg, "w", encoding="utf-8") as f:
        json.dump({"result": "success", "base_code": "VND", "time_last_update_utc": "Sun, 22 Nov 2026 00:00:00 +0000",
                   "rates": {"VND": 1, "USD": 0.0000393, "EUR": 0.0000362, "JPY": 0.00589}}, f)
    env.update(TY_GIA_URL="file:///" + f_tg.replace(os.sep, "/"), TY_GIA_FILE=os.path.join(TMP, "ty_gia.json"),
               TRA_WEB_CACHE=os.path.join(TMP, "tra_web.json"), TRO_LY_THONG_KE=os.path.join(TMP, "tro_ly_tk.json"),
               TRO_LY_PHAN_HOI=os.path.join(TMP, "tro_ly_phan_hoi.json"), TRO_LY_BO_QUY=os.path.join(TMP, "bo_quy.json"),
               VE_MAY_BAY_CACHE=os.path.join(TMP, "ve_may_bay.json"))
    log = open(os.path.join(TMP, "may_chu.log"), "w", encoding="utf-8")
    # tai khoan quan tri trong CSDL tam (buoc 24: the "Hanh vi khach hang")
    subprocess.run([sys.executable, "-c", "import tai_khoan as T; T.tao_quan_tri('qt-gd@vd.vn', 'QT', 'Qt@12345678')"],
                   cwd=os.path.join(GOC, "web", "backend"), env=env, check=True, capture_output=True)
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", str(CONG)],
                         cwd=os.path.join(GOC, "web", "backend"), env=env, stdout=log, stderr=subprocess.STDOUT)
    for _ in range(400):
        try:
            if json.loads(urllib.request.urlopen(URL + "/api/trang_thai", timeout=3).read()).get("san_sang"):
                return p
        except Exception:                                          # noqa: BLE001 - chua mo cong
            pass
        if p.poll() is not None:
            raise SystemExit("May chu tam dung som - xem " + log.name)
        time.sleep(3)
    p.terminate()
    raise SystemExit("May chu tam khong san sang sau 20 phut")


def thu(ten, f):
    """chay 1 buoc kiem; loi bat ngo -> ghi SAI va chay tiep buoc sau."""
    try:
        f()
    except Exception as e:                                         # noqa: BLE001
        kt(ten, False, repr(e)[:220])


def mo_xem_them(trang, ten):
    """GIAO DIEN GON (23/11/2026): Dang lich tuan / Ban do ca chuyen / Toi dang di nam trong menu "⋯ Xem thêm"."""
    trang.evaluate("() => { const d = document.querySelector('#lich-chinh details.lich-xem-them'); if (d) d.open = true; }")
    trang.get_by_role("menuitem", name=re.compile(ten)).first.click()


def dong_huong_dan(trang):
    if trang.locator(".driver-popover").count():
        trang.keyboard.press("Escape")
        trang.wait_for_timeout(400)


def chay(pw):
    tr = pw.chromium.launch(channel="msedge", headless=True)
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, accept_downloads=True, locale="vi-VN")
    trang = ng.new_page()
    loi_js = []
    trang.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    trang.goto(URL + "/", wait_until="domcontentloaded")
    trang.wait_for_selector(".tc-hop textarea", timeout=120_000)

    # 1) huong dan nhanh lan dau
    try:
        trang.wait_for_selector(".driver-popover", timeout=8000)
        tieu_de = trang.locator(".driver-popover-title").inner_text()
        kt("huong dan nhanh tu hien lan dau (driver.js)", "một câu" in tieu_de, tieu_de)
        trang.locator(".driver-popover-next-btn").click()
        trang.wait_for_function("() => (document.querySelector('.driver-popover-progress-text')?.textContent || '')"
                                ".startsWith('2/')", timeout=8000)          # cho het hieu ung chuyen buoc
        kt("bam 'Tiếp' -> buoc 2", "2/" in trang.locator(".driver-popover-progress-text").inner_text())
        trang.keyboard.press("Escape")
        trang.wait_for_timeout(400)
    except Exception as e:                                         # noqa: BLE001
        kt("huong dan nhanh tu hien lan dau (driver.js)", False, repr(e)[:160])
    trang.reload(wait_until="domcontentloaded")
    trang.wait_for_selector(".tc-hop textarea", timeout=60_000)
    trang.wait_for_timeout(1500)
    kt("tai lai -> khong hien lai huong dan", trang.locator(".driver-popover").count() == 0)

    # 2) lich mau: anh cac the thang hang (button flex cot)
    trang.wait_for_selector(".the-lich-mau", timeout=60_000)
    y = [b["y"] for b in trang.locator(".the-lich-mau .the-than").evaluate_all(
        "ds => ds.slice(0, 4).map(d => d.previousElementSibling.getBoundingClientRect())")]
    kt("lich mau: anh cac the nam cung hang (lech <= 2px)", len(y) >= 2 and max(y) - min(y) <= 2, str(y))

    # 3) lap lich Hue hom nay trong CUNG phien trang, tai lai
    hn = dt.date.today().isoformat()
    st = trang.evaluate("""async (hn) => { const r = await fetch('/api/mot_cau', { method: 'POST', headers: {
        'Content-Type': 'application/json', 'X-Phien': localStorage.getItem('ma_phien') },
        body: JSON.stringify({ cau: 'Huế 3 ngày 2 người 6 triệu', ngay_bd: hn }) }); return r.status; }""", hn)
    kt("lap lich Hue 3 ngay (API cung phien)", st == 200, str(st))
    trang.reload(wait_until="domcontentloaded")
    trang.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    # GIAO DIEN GON (23/11/2026): huong dan phan lich KHONG tu bat nua (mo bang menu ⋯ - kiem o _b23)
    trang.wait_for_timeout(2500)
    kt("lan dau thay lich -> KHONG tu bat huong dan phan lich", trang.locator(".driver-popover").count() == 0)
    dong_huong_dan(trang)

    def b4():
        _b4(trang)
    thu("chi phi (thanh phan doan + Recharts)", b4)
    thu("dang lich tuan (FullCalendar)", lambda: _b5(trang))
    thu("keo tha ban phim (dnd-kit)", lambda: _b6(trang))
    thu("ban do", lambda: _b7(trang))
    thu("anh lich trinh (html-to-image)", lambda: _b8(trang))
    thu("lightbox", lambda: _b9(trang))
    thu("tro ly tra loi dan (SSE)", lambda: _b10(trang))
    thu("tieng Anh (i18next)", lambda: _b11(trang))
    thu("nhac chuyen di", lambda: _b12(trang))
    thu("gan toi + gui vi tri", lambda: _b14(trang))
    thu("diem dung doc duong", lambda: _b15(trang, hn))
    thu("lap lich tu yeu thich", lambda: _b16(trang))
    thu("san sang + nhat ky + hanh trinh", lambda: _b17(trang))
    thu("quy doi tien te", lambda: _b18(trang))
    thu("dot 3: di dau gan nha + lich (thang nen di, ban do ca chuyen, mua, mat troi, carbon)", lambda: _b19(tr, loi_js))
    thu("dot 4: GPX/KML, co chu, nhap diem, .ics, chi theo ngay, binh chon ngay, di ngay", lambda: _b20(tr, trang, loi_js))
    thu("dot 5: tim nhanh, so sanh vung, tu nhan diem, anh nhat ky, so ky niem, ghi nhanh", lambda: _b21(trang))
    thu("giao dien gon: hoi gia qua tro ly, menu ⋯, lich dien diem bieu dien", lambda: _b22(trang))
    thu("giao dien gon 3: tien trinh lap lich, huong dan lich chi khi bam", lambda: _b23(tr))
    thu("dot 6: muc chi tieu chon nhanh, sua nhanh khi thieu ngan sach, the Hanh vi khach hang", lambda: _b24(tr, loi_js))
    thu("dot 7: Di tiep dau (goi y diem ke tiep), muc Mo hinh goi y o quan tri", lambda: _b25(tr, loi_js))
    thu("dot 8: tro ly - nut Dung, danh gia cau tra loi, giu hoi thoai khi dang nhap, so lieu tro ly o quan tri",
        lambda: _b26(tr, loi_js))
    thu("dot 9: le hoi xep ngay, qua dac san, thiet yeu tung ngay, leo bac, Gan toi thiet yeu, Day la dau?",
        lambda: _b27(tr, loi_js))
    thu("dot 9: cung sua lich (2 trinh duyet, xung dot), khan cap gan toi", lambda: _b28(tr, loi_js))
    thu("dot 10: tieng Han + tieng Trung", lambda: _b29(tr, loi_js))
    thu("dot 11: tim ve xe, tau, may bay", lambda: _b30(tr, loi_js))
    thu("giao dien dien thoai", lambda: _b13(tr, loi_js, hn))
    kt("khong co loi JavaScript", not loi_js, "; ".join(loi_js)[:400])
    tr.close()


def _b4(trang):
    # 4) chi phi: thanh phan doan + o mau tung dong + bieu do cot Recharts (tooltip, dang bang)
    trang.locator("section.hop-chi-phi:not(.hop-cho-o) .dau-gap").click()
    trang.wait_for_selector(".bd-phan-doan span", timeout=10_000)
    kt("thanh phan doan chi phi (>= 3 doan) + o mau moi dong bang", trang.locator(".bd-phan-doan span").count() >= 3
       and trang.locator("section.hop-chi-phi .bang .cham-mau").count() >= 4)
    trang.wait_for_selector(".bd-khung .recharts-bar-rectangle", timeout=20_000)
    trang.locator(".bd-khung .recharts-bar-rectangle").first.hover()
    trang.wait_for_timeout(400)
    kt("bieu do cot theo ngay (Recharts) + goi y khi di chuot", trang.locator(".bd-goi-y").count() >= 1
       and "đ" in trang.locator(".bd-goi-y").first.inner_text())
    trang.locator(".bd-khung .bd-dau button").first.click()
    kt("'Xem dạng bảng' -> bang so lieu", trang.locator(".bd-khung table").count() >= 1)
    trang.screenshot(path=os.path.join(ANH, "1_chi_phi.png"), full_page=False)


def _b5(trang):
    # 5) dang lich tuan (FullCalendar)
    mo_xem_them(trang, "Dạng lịch tuần")
    trang.wait_for_selector(".lich-tuan .fc-event", timeout=30_000)
    kt("dang lich tuan: cac diem / bua an tren luoi gio", trang.locator(".lich-tuan .fc-event").count() >= 4)
    trang.locator(".lich-tuan").screenshot(path=os.path.join(ANH, "2_lich_tuan.png"))
    trang.get_by_role("button", name=re.compile("Dạng lịch tuần")).click()


def _b6(trang):
    # 6) keo tha bang BAN PHIM (dnd-kit): diem 2 ngay 1 -> len tren diem 1
    ten_truoc = trang.locator("#lich-chinh .dia-danh h4").all_inner_texts()
    tay = trang.locator("#lich-chinh .tay-keo")
    if tay.count() >= 2:
        tay.nth(1).focus()
        with trang.expect_response(lambda r: "/api/sap_xep" in r.url, timeout=90_000) as rr:
            trang.keyboard.press("Space")
            trang.wait_for_timeout(200)
            trang.keyboard.press("ArrowUp")
            trang.wait_for_timeout(200)
            trang.keyboard.press("Space")
        ma = rr.value.status
        trang.wait_for_timeout(1500)
        ten_sau = trang.locator("#lich-chinh .dia-danh h4").all_inner_texts()
        kt("dnd-kit ban phim (Space, mui ten, Space) -> goi sap xep lai", ma in (200, 400)
           and (ma == 400 or ten_sau != ten_truoc), f"{ma} {ten_truoc[:2]} -> {ten_sau[:2]}")
    else:
        kt("dnd-kit ban phim", False, "khong du 2 diem")


def _b7(trang):
    # 7) ban do: duong net dut (OSRM tat), nut vi tri, cho o quanh khu ngu (gom nhom), ban do ngoai tuyen
    trang.locator(".ban-do").first.scroll_into_view_if_needed()
    trang.wait_for_timeout(1500)
    chu_bd = trang.locator(".ban-do-duoi").first.inner_text()
    kt("ban do: OSRM tat -> ghi ro duong net dut khong phai duong that", "không phải đường đi thật" in chu_bd, chu_bd[:120])
    kt("nut 'Vị trí của tôi' (leaflet.locatecontrol)", trang.locator(".leaflet-control-locate").count() >= 1)
    trang.get_by_role("button", name=re.compile("Chỗ ở quanh khu ngủ")).first.click()
    trang.wait_for_timeout(3000)
    kt("cho o quanh khu ngu: diem / cum tren ban do (markercluster)",
       trang.locator(".marker-cluster, .cham-cho-o").count() >= 1)
    nut_nt = trang.get_by_role("button", name=re.compile("Tải bản đồ ngoại tuyến"))
    if nut_nt.count():
        nut_nt.first.click()
        nut_bat = trang.get_by_role("button", name=re.compile("Bản đồ ngoại tuyến"))
        nut_bat.first.wait_for(timeout=90_000)
        nut_bat.first.click()
        trang.wait_for_timeout(3000)
        kt("ban do ngoai tuyen: tai tep PMTiles vao may + ve bang protomaps-leaflet (canvas)",
           trang.locator(".ban-do canvas").count() >= 1)
    else:
        kt("ban do ngoai tuyen: co nut tai cho Hue", False, "khong thay nut (chua tao data_vn/ban_do_ngoai_tuyen/hue.pmtiles?)")
    trang.locator(".ban-do").first.screenshot(path=os.path.join(ANH, "3_ban_do.png"))


def _b8(trang):
    # 8) anh lich trinh (html-to-image) tai ve; tat Web Share (Edge Windows co the mo hop thoai chia se thay vi tai)
    trang.evaluate("() => { try { Object.defineProperty(navigator, 'canShare', { value: undefined, configurable: true }); } catch (e) {} }")
    trang.locator("details.menu-tai summary").click()
    with trang.expect_download(timeout=60_000) as tai:
        trang.get_by_role("button", name=re.compile("Ảnh lịch trình")).click()
    d = tai.value
    duong = os.path.join(ANH, "4_" + d.suggested_filename)
    d.save_as(duong)
    kt("anh lich trinh PNG tai ve (html-to-image)", d.suggested_filename.endswith(".png") and os.path.getsize(duong) > 20_000,
       f"{d.suggested_filename} {os.path.getsize(duong)}")


def _b9(trang):
    # 9) xem anh toan man hinh (lightbox) neu diem co anh
    anh_dd = trang.locator("#lich-chinh .dd-anh img")
    if anh_dd.count():
        anh_dd.first.click()
        trang.wait_for_selector(".bo-anh img", timeout=30_000)
        trang.locator(".bo-anh-phong-to").first.click()
        trang.wait_for_selector(".yarl__root", timeout=20_000)
        kt("xem anh toan man hinh (lightbox) + chu thich tac gia / giay phep",
           trang.locator(".yarl__slide_description").count() >= 1)
        trang.keyboard.press("Escape")
        trang.keyboard.press("Escape")
    else:
        print("    (bo qua lightbox: diem trong lich chua co anh khi ANH_THEM=0)")


def _b10(trang):
    # 10) tro ly tra loi dan (SSE): khong co khoa Groq -> su kien 'xong' bao chua cau hinh
    o = trang.locator(".tc-hop textarea")
    o.fill("Đại Nội Huế mở cửa mấy giờ?")
    with trang.expect_response(lambda r: "/api/chat_dong" in r.url, timeout=60_000) as rr:
        trang.locator(".tc-hop .tro-ly-gui").click()
    kt("tro ly goi /api/chat_dong (text/event-stream)", "text/event-stream" in (rr.value.headers.get("content-type") or ""))
    trang.wait_for_timeout(2000)
    tin = trang.locator(".tc-tin").inner_text()
    kt("tin tra loi hien ra: thieu khoa Groq -> cau de hieu, khong lo ten bien moi truong",
       "tạm nghỉ" in tin and "GROQ_API_KEY" not in tin, tin[-200:])


def _b11(trang):
    # 11) tieng Anh (i18next): chuoi cua chuc nang moi da dich
    mo_menu = "() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }"   # bam lai = dong
    trang.evaluate(mo_menu)
    trang.get_by_role("button", name="Switch to English").click()
    trang.wait_for_timeout(800)
    mo_xt = "() => { const d = document.querySelector('#lich-chinh details.lich-xem-them'); if (d) d.open = true; }"
    trang.evaluate(mo_xt)
    kt("che do EN: muc 'Week calendar' da dich", trang.get_by_role("menuitem", name=re.compile("Week calendar")).count() >= 1)
    trang.evaluate(mo_menu)
    trang.get_by_role("button", name=re.compile("Tiếng Việt|Vietnamese|tiếng Việt")).first.click()
    trang.wait_for_timeout(600)
    trang.evaluate(mo_xt)
    kt("doi lai tieng Viet", trang.get_by_role("menuitem", name=re.compile("Dạng lịch tuần")).count() >= 1)
    trang.evaluate("() => { const d = document.querySelector('#lich-chinh details.lich-xem-them'); if (d) d.open = false; }")


def _b12(trang):
    # 12) nhac chuyen di (Web Push) trong 'Chuyen di cua toi' sau khi dang ky + luu lich
    trang.evaluate("""async () => { const h = { 'Content-Type': 'application/json', 'X-Phien': localStorage.getItem('ma_phien') };
        await fetch('/api/tk/dang_ky', { method: 'POST', headers: h, body: JSON.stringify({ email: 'kt-gd@vd.vn', ten: 'KT',
          mat_khau: 'Kt@12345678' }) });
        await fetch('/api/tk/lich', { method: 'POST', headers: h, body: JSON.stringify({ ten: 'Huế thử' }) }); }""")
    trang.goto(URL + "/tai-khoan/lich", wait_until="domcontentloaded")
    trang.wait_for_selector(".nhac-chuyen-di", timeout=60_000)
    kt("the 'Nhắc chuyến đi' hien tren danh sach lich da luu", trang.locator(".nhac-chuyen-di").count() == 1)


def _api(trang, duong, du_lieu=None, phuong_thuc=None):
    """goi API trong CUNG phien trang (X-Phien + cookie dang nhap) -> (status, json)."""
    return trang.evaluate("""async ([duong, du, pt]) => { const r = await fetch('/api/' + duong, { method: pt || (du == null ?
        'GET' : 'POST'), headers: { 'Content-Type': 'application/json', 'X-Phien': localStorage.getItem('ma_phien') },
        body: du == null ? undefined : JSON.stringify(du) }); let j = null; try { j = await r.json(); } catch (e) {}
        return [r.status, j]; }""", [duong, du_lieu, phuong_thuc])


def _b14(trang):
    # 14) GAN TOI (vi tri GIA giua TP Hue) + GUI VI TRI CUA TOI
    ng = trang.context
    ng.grant_permissions(["geolocation"], origin=URL)
    ng.set_geolocation({"latitude": 16.4637, "longitude": 107.5909, "accuracy": 20})
    trang.goto(URL + "/", wait_until="domcontentloaded")
    trang.wait_for_selector(".tc-hop textarea", timeout=60_000)
    trang.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
    trang.get_by_role("menuitem", name=re.compile("Gần tôi")).click()
    hop = trang.get_by_role("dialog", name=re.compile("Gần tôi"))
    hop.wait_for(timeout=20_000)
    with trang.expect_request(lambda r: "/api/gan_toi" in r.url, timeout=60_000) as rq:
        hop.get_by_role("button", name=re.compile("Dùng vị trí hiện tại")).click()
    trang.wait_for_selector(".gt-dong", timeout=60_000)
    kt("gan toi: vi tri gui bang POST, khong nam trong URL", rq.value.method == "POST" and "lat=" not in rq.value.url,
       f"{rq.value.method} {rq.value.url}")
    kt("gan toi: danh sach diem quanh vi tri + trang thai mo cua", hop.locator(".gt-dong").count() >= 3
       and hop.locator(".gt-dong .chip").count() >= 1)
    href = hop.locator(".gt-dong a.nut-chinh").first.get_attribute("href") or ""
    kt("chi duong Google Maps chi co diem den (khong co vi tri nguoi dung)", "destination=" in href and "origin=" not in href
       and "16.4637" not in href, href)
    hop.get_by_role("tab", name=re.compile("Ăn uống")).click()
    trang.wait_for_timeout(400)
    kt("tab Ăn uống co quan", hop.locator(".gt-dong").count() >= 1)
    hop.screenshot(path=os.path.join(ANH, "6_gan_toi.png"))
    hop.get_by_role("button", name=re.compile("Gửi vị trí của tôi")).click()
    trang.wait_for_selector(".gvt-link", timeout=20_000)
    kt("gui vi tri: link Google Maps vi tri hien tai (chep / chia se / SMS)",
       "maps.google.com/?q=16.463700,107.590900" in hop.locator(".gvt-link").input_value()
       and hop.locator(".gvt-hop a[href^='sms:']").count() == 1, hop.locator(".gvt-link").input_value())
    trang.keyboard.press("Escape")


def _b15(trang, hn):
    # 15) DIEM DUNG DOC DUONG: lich Hue -> Phong Nha (sua tuyen tren chip "Ung dung hieu la")
    ngay = (dt.date.fromisoformat(hn) + dt.timedelta(days=20)).isoformat()
    st, _ = _api(trang, "mot_cau", {"cau": "Huế và Phong Nha 4 ngày 2 người 16 triệu", "ngay_bd": ngay,
                                    "sua": {"tuyen": ["hue", "phong_nha"], "so_ngay": 4}})
    trang.reload(wait_until="domcontentloaded")
    trang.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    dong_huong_dan(trang)
    tab = trang.locator("#lich-chinh [role=tab]")
    for i in range(tab.count()):                             # mo ngay co chang chuyen vung
        if trang.locator("#lich-chinh .dung-chan").count():
            break
        tab.nth(i).click()
        trang.wait_for_timeout(300)
    dc = trang.locator("#lich-chinh .dung-chan")
    kt("ngay chuyen vung co 'Điểm dừng dọc đường'", st == 200 and dc.count() >= 1, str(st))
    dc.first.locator("summary").click()
    kt("diem dung: danh sach + ghi ro uoc theo duong thang", dc.first.locator(".dc-ds li").count() >= 1
       and "đường thẳng" in dc.first.inner_text())


def _b16(trang):
    # 16) LAP LICH TU YEU THICH (da dang nhap o buoc 12)
    st, lh = _api(trang, "lich_hien_tai")
    ma = [m["ma"] for n in (lh or {}).get("lich", {}).get("ngay", []) if n.get("vung") == "hue"
          for m in n["muc"] if m.get("loai_nut") == "dia_danh"][:3]
    for m in ma:
        _api(trang, f"dia_diem/{m}/yeu_thich", {"co": True})
    trang.goto(URL + "/tai-khoan/yeu_thich", wait_until="domcontentloaded")
    trang.get_by_role("button", name=re.compile("Lập lịch từ các điểm này")).first.click()
    hop = trang.get_by_role("dialog", name=re.compile("Lập lịch từ"))
    hop.wait_for(timeout=20_000)
    with trang.expect_response(lambda r: "/api/tk/yeu_thich/lap_lich" in r.url, timeout=90_000) as rr:
        hop.get_by_role("button", name=re.compile("Lập lịch")).last.click()
    trang.wait_for_url(re.compile(r"/$"), timeout=30_000)
    trang.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    dong_huong_dan(trang)
    ten = trang.locator("#lich-chinh").inner_text()
    ten_yt = [x["ten"] for x in (rr.value.json().get("lich") or {}).get("ngay", [{}])[0].get("muc", [])
              if x.get("loai_nut") == "dia_danh"]
    kt("yeu thich -> lich hien o trang chinh", rr.value.status == 200 and len(ma) == 3 and ten_yt and ten_yt[0] in ten,
       f"{rr.value.status} {len(ma)}")


def _b17(trang):
    # 17) SAN SANG (the chuyen sap toi) -> mo dung muc; NHAT KY; HANH TRINH
    trang.goto(URL + "/", wait_until="domcontentloaded")
    trang.wait_for_selector(".san-sang", timeout=60_000)
    kt("the 'Sẵn sàng x/y' cho chuyen sap / dang di", trang.locator(".san-sang .ss-viec li").count() >= 3)
    trang.locator(".san-sang").get_by_role("button", name=re.compile("Soạn hành lý")).click()
    trang.wait_for_selector(".hl-dong, .the-con", timeout=60_000)
    tab_hl = trang.get_by_role("tab", name=re.compile("Hành lý"))
    tab_hl.wait_for(timeout=30_000)
    kt("bam viec 'Soạn hành lý' -> mo thang chuyen o muc Hanh ly", tab_hl.get_attribute("aria-selected") == "true")
    trang.get_by_role("tab", name=re.compile("Nhật ký")).click()
    trang.wait_for_selector(".nk-mau textarea", timeout=20_000)
    trang.locator(".nk-mau textarea").fill("Bún bò buổi sáng rất ngon")
    trang.locator(".nk-cam-xuc button", has_text="😍").click()
    trang.get_by_role("button", name=re.compile("Thêm vào nhật ký")).click()
    trang.wait_for_selector(".nk-muc", timeout=20_000)
    kt("nhat ky: them ghi chu + cam xuc", "Bún bò buổi sáng rất ngon" in trang.locator(".nk-muc").first.inner_text()
       and "😍" in trang.locator(".nk-muc").first.inner_text())
    trang.goto(URL + "/tai-khoan/hanh_trinh", wait_until="domcontentloaded")
    trang.wait_for_selector(".ht-hh", timeout=60_000)
    kt("hanh trinh: 8 huy hieu co tien do + so lieu + ban do", trang.locator(".ht-hh").count() == 8
       and trang.locator(".ht-o").count() == 5 and trang.locator(".ht-ban-do.leaflet-container").count() == 1)
    trang.screenshot(path=os.path.join(ANH, "7_hanh_trinh.png"), full_page=True)


def _b18(trang):
    # 18) QUY DOI TIEN (ty gia GIA tu tep cuc bo) + "≈ US$" o giao dien tieng Anh
    trang.goto(URL + "/", wait_until="domcontentloaded")
    trang.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    dong_huong_dan(trang)
    trang.locator("section.hop-chi-phi:not(.hop-cho-o) .dau-gap").click()
    trang.locator("details.qd-gap summary").first.click()
    trang.wait_for_selector(".quy-doi", timeout=20_000)
    chu = trang.locator(".quy-doi").first.inner_text()
    kt("o quy doi VND -> USD + ghi nguon ExchangeRate-API", "US$" in chu and "Exchange Rate API" in chu, chu[:160])
    mo_menu = "() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }"
    trang.evaluate(mo_menu)
    trang.get_by_role("button", name="Switch to English").click()
    trang.wait_for_timeout(800)
    nt = trang.locator(".ngoai-te")
    kt("giao dien EN: '≈ $...' canh tong tien", nt.count() >= 1 and "$" in nt.first.inner_text())
    trang.evaluate(mo_menu)
    trang.get_by_role("button", name=re.compile("Tiếng Việt|Vietnamese|tiếng Việt")).first.click()
    trang.wait_for_timeout(500)


def _b19(tr, loi_js):
    # 19) DOT 3 trong PHIEN MOI (trang chinh chua co tin tro ly): di dau gan nha -> lap lich -> thang nen di, ban do ca
    # chuyen, ke hoach mua, binh minh, carbon; cau tieng Viet thong dung
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t.evaluate("() => { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); }")
    ddg = t.locator(".di-dau-gan")
    ddg.wait_for(timeout=30_000)
    ddg.locator("summary").first.click()                          # muc thu gon (giao dien gon 23/11/2026)
    ddg.locator("select").first.select_option("tinh:1")                 # Ha Noi
    with t.expect_response(lambda r: "/api/di_dau_gan" in r.url, timeout=60_000) as rr:
        ddg.get_by_role("button", name=re.compile("Tìm")).click()
    t.wait_for_selector(".ddg-the", timeout=30_000)
    kt("di dau gan nha (tu Ha Noi): the vung + gio + chi phi + danh gia thoi tiet", rr.value.status == 200
       and t.locator(".ddg-the").count() >= 3 and "triệu" in t.locator(".ddg-the").first.inner_text()
       and t.locator(".ddg-the .chip").count() >= 3)
    ten0 = t.locator(".ddg-the h3").first.inner_text()
    t.locator(".ddg-the").first.get_by_role("button", name=re.compile("Lập lịch")).click()
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    t.wait_for_timeout(800)
    lich_chu = t.locator("#lich-chinh").inner_text()
    kt("bam 'Lap lich' -> lich vung do, co chang di tu Ha Noi", ten0 in lich_chu and "Hà Nội →" in lich_chu, ten0)
    t.locator("#lich-chinh details.hop-luu-y > summary").click()        # GIAO DIEN GON: thang nen di trong "Lưu ý"
    t.locator("#lich-chinh details.thang-nen-di > summary").click()     # > : trong co "Xem dang bang" long ben trong
    t.wait_for_selector("#lich-chinh .tnd-cot", timeout=20_000)
    kt("thang nen di: 12 cot co bieu tuong danh gia + bang so lieu", t.locator("#lich-chinh .tnd-cot").count() == 12
       and t.locator("#lich-chinh .tnd-bt").count() == 12)
    t.locator("#lich-chinh .tnd-cot").nth(9).click()
    kt("bam cot thang 10 -> chi tiet thang", "Tháng 10" in t.locator("#lich-chinh .tnd-chi-tiet").inner_text())
    t.locator("#lich-chinh details.ngay-phu > summary").first.click()   # GIAO DIEN GON: gio mat troi thu gon
    kt("moi ngay co binh minh / hoang hon", "Bình minh" in t.locator("#lich-chinh .mat-troi").first.inner_text())
    # lich tu "di dau gan" co the rat it diem (vd Mai Chau 2 ngay: ngay 1 het gio di xe, ngay 2 ve) -> phan ban do / mua dung
    # lich Hue 3 ngay lap rieng trong cung phien
    st0, _ = _api(t, "mot_cau", {"cau": "Huế 3 ngày 2 người 7 triệu",
                                 "ngay_bd": (dt.date.today() + dt.timedelta(days=30)).isoformat()})
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    st, lh = _api(t, "lich_hien_tai")
    co_mua = [i for i, n in enumerate((lh or {}).get("lich", {}).get("ngay", [])) if n.get("phuong_an_mua")]
    if co_mua:
        t.locator("#lich-chinh [role=tab]").nth(co_mua[0]).click()
        t.wait_for_timeout(500)
        t.locator("#lich-chinh details.ngay-phu > summary").first.click()
        pm = t.locator("#lich-chinh details.pa-mua")
        pm.locator("> summary").click()
        kt("☔ ngay co diem ngoai troi -> goi y diem trong nha + nut them", pm.locator(".pa-mua-ds li").count() >= 1
           and pm.get_by_role("button", name=re.compile("Thêm vào lịch")).count() >= 1)
    else:
        print("    (lich nay khong co ngay nao can phuong an mua)")
    mo_xem_them(t, "Bản đồ cả chuyến")
    t.wait_for_selector(".bdc-cham", timeout=30_000)
    so_ngay = t.locator(".ban-do-chuyen .vien-tron").count() - 1
    kt("ban do ca chuyen: cham danh so ngay + chon tung ngay", t.locator(".bdc-cham").count() >= 3 and so_ngay >= 2)
    t.locator(".ban-do-chuyen .vien-tron").nth(1).click()
    t.wait_for_timeout(600)
    kt("chon Ngay 1 -> cac ngay khac mo di", t.locator(".bdc-cham.noi").count() >= 1 and t.locator(".bdc-cham.mo").count() >= 1)
    t.locator(".ban-do-chuyen").screenshot(path=os.path.join(ANH, "8_ban_do_ca_chuyen.png"))
    t.locator("section.hop-chi-phi:not(.hop-cho-o) .dau-gap").click()
    t.wait_for_selector(".carbon", timeout=20_000)
    kt("dau chan carbon: tong kg CO2e + 2 phan + nguon", "CO₂e" in t.locator(".carbon").inner_text()
       and t.locator(".carbon-thanh span").count() >= 1 and t.locator(".carbon a[href*='ourworldindata']").count() == 1)
    # cau tieng Viet thong dung
    t.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
    t.get_by_role("menuitem", name=re.compile("Câu tiếng Việt")).click()
    hop = t.get_by_role("dialog", name=re.compile("Câu tiếng Việt"))
    hop.wait_for(timeout=20_000)
    kt("so tay cau: cau song ngu theo tinh huong", hop.locator(".cgt-ds li").count() >= 5)
    hop.get_by_role("tab", name=re.compile("Khẩn cấp")).click()
    hop.locator(".cgt-ds li").first.get_by_role("button", name=re.compile("Chữ to")).click()
    kt("chu to de dua nguoi ban / tai xe xem", hop.locator(".cgt-to-vi").inner_text().strip() == "Cứu tôi với!")
    hop.get_by_role("button", name=re.compile("Quay lại")).click()
    hop.locator(".cgt-so input").fill("1005000")
    kt("doc so tien thanh chu", hop.locator(".cgt-so-chu").inner_text().strip() == "một triệu không trăm lẻ năm nghìn đồng",
       hop.locator(".cgt-so-chu").inner_text())
    hop.screenshot(path=os.path.join(ANH, "9_cau_giao_tiep.png"))
    t.keyboard.press("Escape")
    ng.close()


def _b20(tr, trang, loi_js):
    # 20) DOT 4 (trang da dang nhap tu buoc 12, co lich Hue dang xem + lich da luu "Huế thử")
    t = trang
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    dong_huong_dan(t)
    t.locator("details.menu-tai summary").click()
    kt("menu tai ve co GPX + KML", t.locator("details.menu-tai a[href*='/api/xuat/gpx']").count() == 1
       and t.locator("details.menu-tai a[href*='/api/xuat/kml']").count() == 1)
    href = t.locator("details.menu-tai a[href*='/api/xuat/gpx']").get_attribute("href")
    gpx = t.evaluate("async (u) => { const r = await fetch(u); return [r.status, (await r.text()).slice(0, 400)]; }", href)
    kt("tai GPX: 200 + noi dung GPX 1.1", gpx[0] == 200 and "<gpx" in gpx[1] and 'version="1.1"' in gpx[1], str(gpx)[:200])
    t.locator("details.menu-tai summary").click()
    # co chu / tuong phan
    mo_menu = "() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }"
    t.evaluate(mo_menu)
    t.locator(".tro-nang").get_by_role("button", name="A++").click()
    t.locator(".tro-nang input[type=checkbox]").check()
    co = t.evaluate("() => [document.documentElement.className, getComputedStyle(document.documentElement).fontSize,"
                    " document.documentElement.scrollWidth <= window.innerWidth + 1]")
    kt("co chu A++ (125%) + tuong phan cao, khong tran ngang", "co-chu-2" in co[0] and "tuong-phan" in co[0] and co[1] == "20px"
       and co[2], str(co))
    t.screenshot(path=os.path.join(ANH, "10_chu_lon_tuong_phan.png"))
    t.evaluate(mo_menu)
    t.locator(".tro-nang").get_by_role("button", name="A", exact=True).click()
    t.locator(".tro-nang input[type=checkbox]").uncheck()
    # nhap diem tu KML (Google My Maps) -> Yeu thich
    st, lh = _api(t, "lich_hien_tai")
    dd_ = [m for n in (lh or {}).get("lich", {}).get("ngay", []) for m in n["muc"] if m.get("loai_nut") == "dia_danh"][:2]
    kml = ('<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document>' + "".join(
        f"<Placemark><name>{_esc(m['ten'])}</name><Point><coordinates>{m['lon']},{m['lat']},0</coordinates></Point></Placemark>"
        for m in dd_) + "<Placemark><name>Nhà bạn tôi</name><Point><coordinates>0.5,0.5,0</coordinates></Point></Placemark>"
        "</Document></kml>")
    f_kml = os.path.join(TMP, "muon_di.kml")
    open(f_kml, "w", encoding="utf-8").write(kml)
    t.goto(URL + "/tai-khoan/yeu_thich", wait_until="domcontentloaded")
    t.locator(".yt-nhap input[type=file]").set_input_files(f_kml)
    hop = t.get_by_role("dialog", name=re.compile("Điểm đọc được từ tệp"))
    hop.wait_for(timeout=30_000)
    kt("nhap KML: 2 diem khop danh muc + 1 diem chua co trong app", hop.locator(".nhap-ds li").count() == len(dd_) == 2
       and "1 chưa có trong app" in hop.inner_text(), hop.inner_text()[:200])     # ten diem nam trong <details> dang dong
    hop.get_by_role("button", name=re.compile("Lưu 2 điểm")).click()
    t.wait_for_timeout(1500)
    kt("luu vao Yeu thich -> hien trong danh sach", all(t.get_by_text(m["ten"], exact=False).count() >= 1 for m in dd_))
    # mo lich da luu -> Dat cho: nhap .ics; Chi tieu: theo ngay + CSV; Chia se: binh chon ngay
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nSUMMARY:Chuyến bay VN1541 Hà Nội → Huế\r\n"
           f"DTSTART:{(dt.date.today() + dt.timedelta(days=5)).strftime('%Y%m%d')}T013000Z\r\n"
           "DESCRIPTION:Mã đặt chỗ: XY7Z9Q\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
    f_ics = os.path.join(TMP, "ve.ics")
    open(f_ics, "w", encoding="utf-8", newline="").write(ics)
    t.goto(URL + "/tai-khoan/lich", wait_until="domcontentloaded")
    t.locator(".the-lich-luu").first.get_by_role("button", name="Xem").click()
    t.get_by_role("tab", name=re.compile("Đặt chỗ")).click()
    t.locator(".nhap-tep input[type=file]").set_input_files(f_ics)
    hop = t.get_by_role("dialog", name=re.compile("Đặt chỗ đọc được"))
    hop.wait_for(timeout=30_000)
    kt("nhap .ics: doan loai may bay + ma dat cho", "XY7Z9Q" in hop.inner_text() and hop.locator("select").first.input_value() == "bay")
    hop.get_by_role("button", name=re.compile("Lưu 1")).click()
    t.wait_for_timeout(1200)
    kt("dat cho da luu + nut 📅 them vao lich dien thoai", "VN1541" in t.locator(".dat-cho").inner_text()
       and t.get_by_role("button", name=re.compile("Thêm vào lịch điện thoại")).count() >= 1)
    _api(t, f"tk/lich/{_api(t, 'tk/lich')[1]['ds'][0]['id']}/chi_tieu",
         {"ngay": dt.date.today().isoformat(), "hang_muc": "an_uong", "mo_ta": "Cơm hến", "so_tien": 120000, "nguoi_tra": "Tôi",
          "chia_cho": []})
    t.get_by_role("tab", name=re.compile("Chi tiêu")).click()
    t.wait_for_selector(".ct-theo-ngay", timeout=20_000)
    kt("chi tieu theo ngay + nut xuat CSV", t.locator(".ct-theo-ngay tbody tr").count() >= 1
       and t.get_by_role("button", name=re.compile("Xuất CSV")).count() == 1)
    t.get_by_role("tab", name=re.compile("Chia sẻ")).click()
    if t.get_by_role("button", name=re.compile("Bật link chia sẻ")).count():
        t.get_by_role("button", name=re.compile("Bật link chia sẻ")).click()
    t.wait_for_selector(".bcn input[type=date]", timeout=20_000)
    d1 = (dt.date.today() + dt.timedelta(days=12)).isoformat()
    t.locator(".bcn input[type=date]").fill(d1)
    t.locator(".bcn").get_by_role("button", name=re.compile("Thêm ngày")).click()
    t.wait_for_selector(".bcn .bcn-ds li", timeout=20_000)
    link = t.locator(".o-mk input").input_value()
    ng2 = tr.new_context(viewport={"width": 1200, "height": 900}, locale="vi-VN")
    t2 = ng2.new_page()
    t2.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t2.goto(link, wait_until="domcontentloaded")
    t2.wait_for_selector(".bcn-khach", timeout=60_000)
    t2.locator(".binh-chon-dau input").fill("Lan")
    t2.locator(".bcn-khach").get_by_role("button", name=re.compile("Đi được")).click()
    t2.wait_for_timeout(1200)
    kt("ban dong hanh binh chon ngay qua link (khong tai khoan)", "(1)" in t2.locator(".bcn-khach").inner_text())
    ng2.close()
    # di ngay vai gio (vi tri gia tu buoc 14)
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t.evaluate(mo_menu)
    t.get_by_role("menuitem", name=re.compile("Gần tôi")).click()
    hop = t.get_by_role("dialog", name=re.compile("Gần tôi"))
    hop.get_by_role("button", name=re.compile("Dùng vị trí hiện tại")).click()
    t.wait_for_selector(".di-ngay", timeout=60_000)
    hop.locator(".di-ngay").get_by_role("button", name=re.compile("Lập kế hoạch")).click()
    t.wait_for_selector(".di-ngay .dn-ds li, .di-ngay p.nho", timeout=60_000)
    gio_ = dt.datetime.now().hour
    if 7 <= gio_ < 19:                                       # ban ngay: phai co lo trinh
        kt("⚡ di ngay: lo trinh co gio + chi duong", hop.locator(".dn-ds li").count() >= 1
           and hop.locator(".dn-ds a[href*='destination=']").count() >= 1, hop.locator(".di-ngay").inner_text()[:200])
    else:                                                    # toi / dem: diem da dong cua -> bao ro, khong loi
        kt("⚡ di ngay (ngoai gio mo cua): lo trinh hoac bao 'không còn điểm nào mở cửa'", hop.locator(".dn-ds li").count() >= 1
           or "Không còn điểm nào" in hop.locator(".di-ngay").inner_text(), hop.locator(".di-ngay").inner_text()[:200])
    t.keyboard.press("Escape")


def _b21(trang):
    # 21) DOT 5 (trang da dang nhap, co lich dang xem + lich da luu "Huế thử" co ghi chu nhat ky tu buoc 17)
    t = trang
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    dong_huong_dan(t)
    # tim nhanh bang phim "/"
    t.locator("body").click(position={"x": 5, "y": 300})
    t.keyboard.press("/")
    hop = t.get_by_role("dialog", name=re.compile("Tìm nhanh"))
    hop.wait_for(timeout=10_000)
    hop.locator(".tn-o").fill("dai noi")
    t.wait_for_selector(".tn-ds li", timeout=20_000)
    kt("tim nhanh: phim '/' mo o tim, 'dai noi' (khong dau) ra Dai Noi", "Đại Nội" in hop.locator(".tn-ds li").first.inner_text())
    hop.locator(".tn-o").press("Enter")
    t.get_by_role("dialog", name=re.compile("Chi tiết địa điểm")).wait_for(timeout=30_000)
    kt("Enter -> mo chi tiet dia diem", t.get_by_role("dialog", name=re.compile("Chi tiết địa điểm")).count() == 1)
    t.keyboard.press("Escape")
    # so sanh vung
    t.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
    t.get_by_role("menuitem", name=re.compile("So sánh vùng")).click()
    hop = t.get_by_role("dialog", name=re.compile("So sánh vùng"))
    hop.wait_for(timeout=10_000)
    hop.locator(".ssv-chon select").nth(0).select_option("hue")
    hop.locator(".ssv-chon select").nth(1).select_option("sa_pa")
    t.wait_for_selector(".ssv-bang", timeout=30_000)
    kt("so sanh 2 vung: bang 2 cot, co ⭐ o tot nhat", hop.locator(".ssv-bang thead th").count() == 3
       and "⭐" in hop.locator(".ssv-bang").inner_text())
    hop.screenshot(path=os.path.join(ANH, "11_so_sanh_vung.png"))
    t.keyboard.press("Escape")
    # tu nhan diem da toi (che do dang di, vi tri gia = toa do diem dau ngay 1)
    st, lh = _api(t, "lich_hien_tai")
    d0 = next(m for m in lh["lich"]["ngay"][0]["muc"] if m.get("loai_nut") == "dia_danh" and m.get("lat") is not None)
    t.context.set_geolocation({"latitude": d0["lat"], "longitude": d0["lon"], "accuracy": 15})
    mo_xem_them(t, "Tôi đang đi chuyến này")
    t.locator(".tu-nhan input[type=checkbox]").check()
    t.wait_for_selector(".tn-hoi", timeout=30_000)
    kt("tu nhan diem: toi gan diem -> hoi 'Bạn đang ở ... đánh dấu đã đến?'", d0["ten"] in t.locator(".tn-hoi").inner_text())
    t.locator(".tn-hoi").get_by_role("button", name=re.compile("Đã đến")).click()
    t.wait_for_timeout(500)
    kt("bam 'Đã đến' -> het hoi", t.locator(".tn-hoi").count() == 0)
    t.get_by_role("button", name=re.compile("Đang đi – tắt")).first.click()
    # anh nhat ky + so ky niem + ghi chi tieu nhanh (lich da luu)
    from PIL import Image
    f_anh = os.path.join(TMP, "anh_nhat_ky.jpg")
    Image.new("RGB", (640, 480), (30, 120, 160)).save(f_anh, "JPEG")
    t.goto(URL + "/tai-khoan/lich", wait_until="domcontentloaded")
    t.locator(".the-lich-luu").last.get_by_role("button", name="Xem").click()
    t.get_by_role("tab", name=re.compile("Nhật ký")).click()
    t.wait_for_selector(".nk-muc", timeout=30_000)
    t.locator(".nk-muc").first.locator(".nk-anh-them input[type=file]").set_input_files(f_anh)
    t.wait_for_selector(".nk-anh-o img", timeout=30_000)
    t.wait_for_function("() => { const i = document.querySelector('.nk-anh-o img'); return i && i.complete && i.naturalWidth > 0; }",
                        timeout=20_000)
    kt("anh nhat ky: tai len + hien anh (qua API co kiem quyen)", t.locator(".nk-anh-o img").count() == 1)
    t.get_by_role("button", name=re.compile("Sổ kỷ niệm")).click()
    t.wait_for_selector(".so-ky-niem .skn-trang", timeout=20_000)
    t.wait_for_timeout(800)
    kt("so ky niem: bia + tung ngay + ghi chu + anh", t.locator(".so-ky-niem h2").count() >= 2
       and t.locator(".so-ky-niem .skn-anh img").count() == 1 and "Bún bò buổi sáng" in t.locator(".so-ky-niem").inner_text())
    t.screenshot(path=os.path.join(ANH, "12_so_ky_niem.png"))
    t.locator(".skn-cong-cu").get_by_role("button", name=re.compile("Đóng")).click()
    t.get_by_role("tab", name=re.compile("Chi tiêu")).click()
    t.locator(".ghi-nhanh input").fill("bún bò 2 người 90k")
    t.wait_for_selector(".gn-xem", timeout=20_000)
    kt("ghi nhanh: xem truoc 90.000 đ, an uong", "90.000" in t.locator(".gn-xem").inner_text())
    t.locator(".ghi-nhanh input").press("Enter")
    t.wait_for_timeout(1500)
    kt("Enter -> luu khoan chi", "bún bò 2 người" in t.locator(".ct-khoi").inner_text())


def _b22(trang):
    # 22) GIAO DIEN GON (23/11/2026): 💬 Hoi gia -> tro ly tra web; Giu / Bo / Doi / Chuyen trong menu ⋯;
    # diem bieu dien (rap xiec) -> nut 🎭 Hoi lich dien
    t = trang
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    dong_huong_dan(t)
    dd = t.locator("#lich-chinh .dia-danh").first
    kt("dong dia diem: khong con nut 👍 / 👎 / 🔁 Đổi le, co '💬 Hỏi giá' + menu ⋯",
       dd.locator(".dd-nut > button", has_text=re.compile("👍|👎|🔁")).count() == 0
       and dd.get_by_role("button", name=re.compile("Hỏi giá")).count() == 1 and dd.locator("details.dd-them").count() == 1)
    dd.locator("details.dd-them > summary").click()
    kt("menu ⋯: Giữ / Bỏ / Đổi điểm khác", all(dd.get_by_role("menuitem", name=re.compile(x)).count() == 1
                                               for x in ("Giữ điểm này", "Bỏ điểm này", "Đổi điểm khác")))
    dd.locator("details.dd-them > summary").click()
    ten = dd.locator(".dd-dau-chu h4").first.inner_text().strip().split(" ", 1)[-1]
    with t.expect_response(lambda r: "/api/chat_dong" in r.url, timeout=60_000):
        dd.get_by_role("button", name=re.compile("Hỏi giá")).click()
    t.wait_for_timeout(1500)
    kt("💬 Hỏi giá -> mo tro ly, gui cau hoi gia ve mới nhất trên web cua dung diem",
       "mới nhất trên web" in t.locator("body").inner_text() and ten[:12] in t.locator("body").inner_text(), ten)
    t.keyboard.press("Escape")
    # chi tiet Rap Xiec Trung Uong (tim nhanh) -> nut 🎭 Hoi lich dien
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    t.locator("body").click(position={"x": 5, "y": 300})
    t.keyboard.press("/")
    hop = t.get_by_role("dialog", name=re.compile("Tìm nhanh"))
    hop.wait_for(timeout=10_000)
    hop.locator(".tn-o").fill("rap xiec trung uong")
    t.wait_for_selector(".tn-ds li", timeout=20_000)
    hop.locator(".tn-o").press("Enter")
    ct = t.get_by_role("dialog", name=re.compile("Chi tiết địa điểm"))
    ct.wait_for(timeout=30_000)
    ct.get_by_role("button", name=re.compile("Hỏi lịch diễn")).wait_for(timeout=20_000)
    kt("chi tiet Rap Xiec Trung Uong: co nut '🎭 Hỏi lịch diễn'", ct.get_by_role("button", name=re.compile("Hỏi lịch diễn")).count() == 1)
    with t.expect_response(lambda r: "/api/chat_dong" in r.url, timeout=60_000):
        ct.get_by_role("button", name=re.compile("Hỏi lịch diễn")).click()
    t.wait_for_timeout(1500)
    kt("🎭 Hỏi lịch diễn -> tro ly nhan cau 'có suất diễn ... không'", "có suất diễn" in t.locator("body").inner_text())
    t.screenshot(path=os.path.join(ANH, "13_lich_dien.png"))
    t.keyboard.press("Escape")


def _b23(tr):
    # 23) GIAO DIEN GON v3 (23/11/2026): trinh duyet MOI (chua xem huong dan) - 3 cau mau; lap lich du phong hien tien
    # trinh; huong dan phan lich KHONG tu bat; mo lai duoc tu menu "⋯ Xem thêm"
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); } catch (e) {}")   # HD trang chinh: kiem o buoc 1
    t = ng.new_page()
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t.wait_for_timeout(1500)
    kt("trang chinh: 3 cau mau (truoc 6)", t.locator(".tc-mau button").count() == 3, str(t.locator(".tc-mau button").count()))
    t.locator(".tc-hop textarea").fill("Huế 2 ngày 2 người 4 triệu")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector(".tien-trinh-lap", timeout=20_000)
    kt("dang lap lich -> khung tien trinh co cac buoc", t.locator(".tien-trinh-lap li").count() == 4)
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=120_000)
    t.wait_for_timeout(2500)
    kt("co lich: KHONG tu bat huong dan phan lich", t.locator(".driver-popover").count() == 0
       and t.locator(".tien-trinh-lap").count() == 0)
    mo_xem_them(t, "Hướng dẫn dùng lịch")
    t.wait_for_selector(".driver-popover", timeout=15_000)
    kt("menu ⋯ Xem thêm -> 'Hướng dẫn dùng lịch' mo huong dan", t.locator(".driver-popover").count() == 1)
    t.keyboard.press("Escape")
    ng.close()


def _b24(tr, loi_js):
    # 24) DOT 6 (27/11/2026) trong PHIEN MOI: Kham pha buoc 3 -> 3 the muc chi tieu; bam "Tiết kiệm" -> dien ngan sach;
    # tu nhap 1,5 trieu -> bo chon muc; lap lich -> nut sua nhanh -> bam -> co lich; trang chinh (bo hieu cau du phong):
    # cau thieu tien -> nut sua nhanh -> co lich; quan tri -> the "Hành vi khách hàng" (pheu, ban do nhiet, bieu do)
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/kham-pha", wait_until="domcontentloaded")
    t.wait_for_selector(".bo-loc-gap > summary", timeout=60_000)
    t.locator(".bo-loc-gap > summary").click()
    t.locator(".bo-loc-hang select").nth(2).select_option("phu_quoc")
    t.wait_for_selector(".dau-buoc h1", timeout=60_000)
    t.locator(".thanh-duoi .nut-chinh").click()
    t.wait_for_selector(".muc-chi-tieu .muc-the", timeout=60_000)
    tien = [float(re.sub(r"[^\d,]", "", x).replace(",", ".")) for x in t.locator(".muc-the .muc-tien").all_inner_texts()]
    kt("buoc 3: 3 the muc chi tieu, tien tang dan", len(tien) == 3 and tien[0] < tien[1] < tien[2], str(tien))
    t.locator(".muc-the").first.click()
    o_ns = t.locator(".bieu-mau input[type=number]").nth(2)
    kt("bam 'Tiết kiệm' -> o ngan sach = muc tiet kiem, the duoc chon", float(o_ns.input_value()) == tien[0]
       and t.locator(".muc-the.dang-chon").count() == 1, o_ns.input_value())
    o_ns.fill("1.5")
    t.wait_for_timeout(300)
    kt("tu nhap ngan sach -> bo chon muc", t.locator(".muc-the.dang-chon").count() == 0)
    t.get_by_role("button", name=re.compile("Lập lịch trình")).first.click()
    t.wait_for_selector(".sua-nhanh-nut", timeout=120_000)
    nut = t.locator(".sua-nhanh-nut").all_inner_texts()
    kt("thieu ngan sach -> nut sua nhanh (tang ngan sach + bot ngay)", any("Tăng ngân sách" in x for x in nut)
       and any("rút còn" in x for x in nut), str(nut))
    t.locator(".sua-nhanh-nut").first.click()
    t.wait_for_selector(".dia-danh", timeout=120_000)
    kt("bam 'Tăng ngân sách' -> co lich, o ngan sach da cap nhat", t.locator(".hop-loi").count() == 0)
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t.locator(".tc-hop textarea").fill("Đà Lạt 3 ngày 2 người 1 triệu")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector(".sua-nhanh-nut", timeout=120_000)
    t.locator(".sua-nhanh-nut").first.click()
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=120_000)
    kt("trang chinh: cau thieu tien -> bam sua nhanh -> co lich", t.locator("#lich-chinh .hop-loi").count() == 0)
    # 01/12/2026: cau CHUA neu tien -> 3 muc chi tieu; bat dau lai -> chip "Gan day"; xoa lich su
    t.get_by_role("button", name=re.compile("Bắt đầu lại")).click()
    t.locator(".tc-hop textarea").fill("Huế 2 ngày 2 người")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector("#lich-chinh .muc-chi-tieu .muc-the", timeout=120_000)
    kt("cau chua neu tien -> 3 the muc chi tieu", t.locator("#lich-chinh .muc-the").count() == 3)
    t.locator("#lich-chinh .muc-the").nth(1).click()
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=120_000)
    kt("bam muc 'Vua phai' -> co lich", t.locator("#lich-chinh .hop-loi").count() == 0)
    t.get_by_role("button", name=re.compile("Bắt đầu lại")).click()
    t.wait_for_selector(".gan-day .gan-day-chip", timeout=20_000)
    kt("chip 'Gan day' = cau vua ke (moi nhat truoc)",
       t.locator(".gan-day .gan-day-chip").first.inner_text() == "Huế 2 ngày 2 người")
    t.locator(".gan-day").get_by_role("button", name="Xóa lịch sử").click()
    kt("xoa lich su gan day", t.locator(".gan-day").count() == 0)
    ng.close()
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    q = ng.new_page()
    q.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    q.goto(URL + "/", wait_until="domcontentloaded")
    st = q.evaluate("""async () => (await fetch('/api/tk/dang_nhap', { method: 'POST', headers: { 'Content-Type':
        'application/json' }, body: JSON.stringify({ email: 'qt-gd@vd.vn', mat_khau: 'Qt@12345678' }) })).status""")
    q.goto(URL + "/quan-tri", wait_until="domcontentloaded")
    q.get_by_role("tab", name=re.compile("Hành vi khách hàng")).click()
    q.wait_for_selector(".qt-hanh-vi .qt-khoang", timeout=60_000)
    q.get_by_role("button", name="Toàn bộ").click()
    q.wait_for_selector(".qt-hanh-vi .pheu-dong, .qt-hanh-vi .hop-trong", timeout=60_000)
    kt("quan tri: the 'Hành vi khách hàng' hien (pheu / bao chua co phien)", st == 200
       and q.locator(".qt-hanh-vi .pheu-dong, .qt-hanh-vi .hop-trong").count() >= 1, str(st))
    href = q.locator(".qt-khoang a").get_attribute("href") or ""
    csv = q.evaluate("async (u) => { const r = await fetch(u); return [r.status, r.headers.get('content-type')]; }", href)
    kt("quan tri: loc vung + link tai bao cao CSV", q.locator(".qt-loc-vung select option").count() > 10
       and csv[0] == 200 and "text/csv" in (csv[1] or ""), str((href, csv)))
    ng.close()


def _b25(tr, loi_js):
    # 25) DOT 7 (01/12/2026): 🧭 "Đi tiếp đâu?" trong hop Gan toi (vi tri GIA = Van Mieu, Ha Noi) -> goi y diem ke tiep,
    # "Đã đến" -> chip "Hôm nay đã đến" (luu tren trinh duyet, con sau khi tai lai); quan tri -> muc "Mô hình gợi ý"
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    vm = t.evaluate("""async () => { const x = (await (await fetch('/api/tim_nhanh?q=van%20mieu')).json()).dia_diem[0];
        return await (await fetch('/api/dia_diem/' + x.ma)).json(); }""")       # chi tiet co lat / lon
    ng.grant_permissions(["geolocation"], origin=URL)
    ng.set_geolocation({"latitude": vm["lat"], "longitude": vm["lon"], "accuracy": 15})

    def mo_di_tiep():
        t.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
        t.get_by_role("menuitem", name=re.compile("Gần tôi")).click()
        hop_ = t.get_by_role("dialog", name=re.compile("Gần tôi"))
        hop_.get_by_role("button", name=re.compile("Dùng vị trí hiện tại")).click()
        t.wait_for_selector(".di-tiep", timeout=60_000)
        return hop_
    hop = mo_di_tiep()
    with t.expect_request(lambda r: "/api/di_tiep" in r.url, timeout=60_000) as rq:
        hop.locator(".di-tiep").get_by_role("button", name=re.compile("Gợi ý điểm tiếp theo")).click()
    t.wait_for_function("() => document.querySelector('.di-tiep .dt-ds li') || (document.querySelector('.di-tiep')"
                        "?.innerText || '').includes('Không còn nơi nào')", timeout=60_000)
    kt("di tiep: vi tri gui bang POST, khong nam trong URL", rq.value.method == "POST" and "lat=" not in rq.value.url)
    gio_ = dt.datetime.now().hour
    chu = hop.locator(".di-tiep").inner_text()
    if 8 <= gio_ < 19:                                       # ban ngay: phai co goi y
        kt("di tiep: nhan ra dang o Van Mieu + goi y co ly do + chi duong", "Bạn đang ở" in chu and vm["ten"] in chu
           and hop.locator(".dt-ds li").count() >= 1 and hop.locator(".dt-ly-do").count() >= 1
           and hop.locator(".dt-ds a[href*='destination=']").count() >= 1, chu[:300])
        ten1 = hop.locator(".dt-ds li .ten-link").first.inner_text()
        hop.locator(".dt-ds li").first.get_by_role("button", name=re.compile("Đã đến")).click()
        t.wait_for_selector(".di-tiep .gan-day-chip", timeout=30_000)
        kt("bam 'Đã đến' -> chip 'Hôm nay đã đến' co diem do", any(x.replace(" ✕", "").strip() in ten1 for x in
                                                                    hop.locator(".di-tiep .gan-day-chip").all_inner_texts()),
           str(hop.locator(".di-tiep .gan-day-chip").all_inner_texts()))
        t.keyboard.press("Escape")
        t.reload(wait_until="domcontentloaded")
        t.wait_for_selector(".tc-hop textarea", timeout=60_000)
        hop = mo_di_tiep()
        kt("tai lai trang: 'Hôm nay đã đến' van con (chi luu tren trinh duyet)",
           hop.locator(".di-tiep .gan-day-chip").count() == 1
           and "di_tiep_da_di" in t.evaluate("() => Object.keys(localStorage).join(',')"))
        hop.locator(".di-tiep").get_by_role("button", name="Xóa").click()
        kt("xoa danh sach da den", hop.locator(".di-tiep .gan-day-chip").count() == 0
           and t.evaluate("() => localStorage.getItem('di_tiep_da_di')") is None)
    else:                                                    # toi / dem: bao ro, khong loi
        kt("di tiep (ngoai gio mo cua): goi y hoac bao 'Không còn nơi nào'", hop.locator(".dt-ds li").count() >= 1
           or "Không còn nơi nào" in chu, chu[:200])
    t.keyboard.press("Escape")
    ng.close()
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    q = ng.new_page()
    q.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    q.goto(URL + "/", wait_until="domcontentloaded")
    q.evaluate("""async () => (await fetch('/api/tk/dang_nhap', { method: 'POST', headers: { 'Content-Type':
        'application/json' }, body: JSON.stringify({ email: 'qt-gd@vd.vn', mat_khau: 'Qt@12345678' }) })).status""")
    q.goto(URL + "/quan-tri", wait_until="domcontentloaded")
    q.get_by_role("tab", name=re.compile("Hành vi khách hàng")).click()
    q.wait_for_selector(".qt-hanh-vi .qt-khoang", timeout=60_000)
    q.get_by_role("button", name="Toàn bộ").click()
    q.wait_for_selector(".qt-hanh-vi >> text=Bản đang dùng", timeout=60_000)
    chu = q.locator(".qt-hanh-vi").inner_text()
    kt("quan tri: muc 'Mô hình gợi ý' – ban dang dung + du lieu hoc + ban truoc", "Mô hình gợi ý điểm" in chu
       and re.search(r"Bản đang dùng: \d{2}/\d{2}/\d{4}", chu) and "Học từ" in chu and "Bản trước" in chu, chu[:300])
    ng.close()


def _b26(tr, loi_js):
    # 26) DOT 8 (02/12/2026) - TRO LY: luong /api/chat_dong GIA (Playwright route, khong goi Groq): nut Dung khi dang tra
    # loi; nut Huu ich / Chua dung (+ ly do) -> /api/chat_danh_gia; "Đã tra lúc" khi tra tu bo nho; da dang nhap -> mo tab
    # moi van thay hoi thoai, dang xuat la xoa; quan tri -> muc "Trợ lý AI" (token, danh gia)
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    st = t.evaluate("""async () => (await fetch('/api/tk/dang_ky', { method: 'POST', headers: { 'Content-Type': 'application/json',
        'X-Phien': localStorage.getItem('ma_phien') }, body: JSON.stringify({ email: 'kt-tl@vd.vn', ten: 'KT Trợ lý',
        mat_khau: 'Kt@12345678' }) })).status""")
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector(".nut-avatar", timeout=60_000)
    che_do = {"loai": "giu"}
    dang_giu = []

    def chat_gia(route):
        if che_do["loai"] == "giu":                          # giu yeu cau (dang tra loi) -> kiem nut Dung
            dang_giu.append(route)
            return
        x = {"loai": "xong", "tra_loi": che_do["tra_loi"], "cong_cu": [{"ten": "thoi_tiet", "tham_so": {}}], "the": [],
             "tu_bo_nho": che_do.get("luc")}
        route.fulfill(status=200, headers={"Content-Type": "text/event-stream"},
                      body="data: " + json.dumps(x, ensure_ascii=False) + "\n\n")
    t.route("**/api/chat_dong", chat_gia)
    o = t.locator(".tc-hop textarea")
    o.fill("Giá vé Đại Nội Huế bao nhiêu?")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector(".tc-hop .tro-ly-dung", timeout=20_000)
    kt("dang tra loi: nut Gui doi thanh nut Dung", t.locator(".tc-hop .tro-ly-gui").count() == 0
       and t.locator(".tc-hop .tro-ly-dung").get_attribute("aria-label") == "Dừng trả lời")
    t.locator(".tc-hop .tro-ly-dung").click()
    t.wait_for_selector(".tc-tin .tl-da-dung", timeout=20_000)
    kt("bam Dung: bao 'Đã dừng', o nhap mo lai, khong goi lai /api/chat", t.locator(".tc-hop .tro-ly-gui").count() == 1
       and not t.locator(".tc-hop textarea").is_disabled() and "Đã dừng" in t.locator(".tc-tin").inner_text())
    for r_ in dang_giu:
        try:
            r_.abort()
        except Exception:                                    # noqa: BLE001 - trinh duyet da huy yeu cau
            pass
    che_do.update(loai="tra", tra_loi="Huế lúc này 24 độ, trời nhiều mây.", luc="14:05")
    o.fill("Thời tiết Huế bây giờ thế nào?")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector(".tc-tin .tl-danh-gia .tl-dg-nut", timeout=20_000)
    kt("tra tu bo nho: dong 'Đã tra lúc 14:05: thời tiết'", "Đã tra lúc 14:05: thời tiết" in t.locator(".tc-tin").inner_text(),
       t.locator(".tc-tin").inner_text()[-200:])
    with t.expect_response(lambda r: "/api/chat_danh_gia" in r.url, timeout=20_000) as rr:
        t.locator(".tc-tin").get_by_role("button", name="Câu trả lời hữu ích").last.click()
    kt("bam Huu ich -> /api/chat_danh_gia 200, cam on", rr.value.status == 200
       and "Cảm ơn bạn, đã ghi nhận." in t.locator(".tc-tin").inner_text())
    che_do.update(tra_loi="Hội An lúc này 26 độ.", luc=None)
    o.fill("Còn Hội An thì sao?")
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_function("() => (document.querySelector('.tc-tin')?.innerText || '').includes('Hội An lúc này 26')", timeout=20_000)
    t.locator(".tc-tin").get_by_role("button", name="Câu trả lời chưa đúng").last.click()
    kt("bam Chua dung -> hien 4 ly do", t.locator(".tc-tin .tl-danh-gia .vien-tron").count() == 4)
    hop_gui = t.locator(".tc-tin .tl-dg-gui input[type=checkbox]")
    kt("hop 'gui cau hoi cho quan tri' (04/12/2026): co, mac dinh KHONG chon", hop_gui.count() == 1 and not hop_gui.is_checked())
    hop_gui.check()
    with t.expect_response(lambda r: "/api/chat_danh_gia" in r.url, timeout=20_000) as rr:
        t.locator(".tc-tin .tl-danh-gia").get_by_role("button", name="Sai thông tin").click()
    pd_ = rr.value.request.post_data_json or {}
    kt("chon ly do -> gui danh gia, nut an di", rr.value.status == 200 and pd_.get("ly_do")
       == "sai_thong_tin" and t.locator(".tc-tin .tl-dg-nut").count() == 0, str(rr.value.request.post_data))
    kt("da chon hop -> gui kem cau hoi ngay truoc + cau tra loi, may chu luu mau", pd_.get("gui_mau") is True
       and pd_.get("cau") == "Còn Hội An thì sao?" and "Hội An lúc này 26" in (pd_.get("tra_loi") or "")
       and (rr.value.json() or {}).get("da_gui") is True, str(pd_)[:300])
    t.wait_for_timeout(500)
    khoa_ls = t.evaluate("() => Object.keys(localStorage).filter((k) => k.startsWith('tro_ly_ai_lich_su:'))")
    kt("da dang nhap: hoi thoai luu o localStorage theo tai khoan", st == 200 and len(khoa_ls) == 1, str((st, khoa_ls)))
    t2 = ng.new_page()                                        # tab moi: sessionStorage rong, localStorage dung chung
    t2.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t2.goto(URL + "/", wait_until="domcontentloaded")
    t2.wait_for_function("() => (document.querySelector('.tc-tin')?.innerText || '').includes('Hội An lúc này 26')",
                         timeout=60_000)
    kt("mo tab moi (da dang nhap) -> hoi thoai van con, giu trang thai danh gia",
       "Huế lúc này 24" in t2.locator(".tc-tin").inner_text() and t2.locator(".tc-tin .tl-dg-nut").count() == 0)
    t2.locator(".nut-avatar").click()
    t2.get_by_role("menuitem", name=re.compile("Đăng xuất")).click()
    t2.wait_for_selector(".menu-tk >> text=Đăng nhập", timeout=20_000)
    t2.wait_for_timeout(500)
    kt("dang xuat -> xoa hoi thoai da luu tren may", t2.evaluate(
        "() => Object.keys(localStorage).filter((k) => k.startsWith('tro_ly_ai_lich_su:')).length") == 0
       and "Hội An lúc này" not in t2.locator("body").inner_text())
    ng.close()
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    q = ng.new_page()
    q.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    q.goto(URL + "/", wait_until="domcontentloaded")
    q.evaluate("""async () => (await fetch('/api/tk/dang_nhap', { method: 'POST', headers: { 'Content-Type':
        'application/json' }, body: JSON.stringify({ email: 'qt-gd@vd.vn', mat_khau: 'Qt@12345678' }) })).status""")
    q.goto(URL + "/quan-tri", wait_until="domcontentloaded")
    q.wait_for_selector(".qt-tong-quan >> text=Token 24 giờ qua", timeout=60_000)
    chu = q.locator(".qt-tong-quan").inner_text()
    kt("quan tri tong quan: muc Tro ly AI (token 24 gio / han muc, danh gia 1 huu ich 1 chua dung)",
       "200.000" in chu and "1 hữu ích · 1 chưa đúng" in chu and "Sai thông tin" in chu, chu[:400])
    q.screenshot(path=os.path.join(ANH, "26_quan_tri_tro_ly.png"), full_page=False)
    # 04/12/2026: muc "Phan hoi tro ly AI" - mau 👎 vua gui -> dua vao bo cau hoi hoi quy
    kt("tong quan: o 'Phản hồi chờ xử lý' = 1", "Phản hồi chờ xử lý" in chu, chu[:400])
    q.get_by_role("tab", name=re.compile("Phản hồi trợ lý AI")).click()
    q.wait_for_selector(".tl-ph", timeout=30_000)
    kt("quan tri phan hoi: 1 mau, co cau hoi + cau tra loi; bo hoi quy 5 cau mau", q.locator(".tl-ph").count() == 1
       and "Còn Hội An thì sao?" in q.locator(".tl-ph").inner_text()
       and q.locator(".qt-noi-dung table.bang tbody tr").count() == 5)
    q.locator(".tl-ph").get_by_role("button", name="Đưa vào bộ hồi quy").click()
    q.locator(".tl-ph-cc label", has_text="thời tiết").locator("input").check()
    q.locator(".tl-ph-form textarea").fill("Hội An lúc này 26")
    with q.expect_response(lambda r: "/api/qt/tro_ly_phan_hoi/" in r.url and r.request.method == "POST", timeout=20_000) as rr:
        q.get_by_role("button", name="Lưu vào bộ hồi quy").click()
    q.wait_for_function("() => document.querySelectorAll('.qt-noi-dung table.bang tbody tr').length === 6", timeout=20_000)
    kt("luu vao bo hoi quy -> 200, bang them cau q6, mau het cho", rr.value.status == 200
       and "q6" in q.locator(".qt-noi-dung table.bang").inner_text() and q.locator(".tl-ph").count() == 0,
       str(rr.value.request.post_data))
    q.screenshot(path=os.path.join(ANH, "26_quan_tri_phan_hoi_ai.png"), full_page=False)
    ng.close()


def _anh_gps(lat, lon):
    """anh JPEG nho co EXIF GPS (cho "Đây là đâu?") -> duong dan tep tam."""
    import io
    from PIL import Image
    im = Image.new("RGB", (320, 240), (120, 160, 200))
    ex = Image.Exif()

    def dms(x):
        x = abs(x)
        d = int(x)
        m = int((x - d) * 60)
        return (float(d), float(m), round((x - d - m / 60) * 3600, 4))
    ex.get_ifd(0x8825).update({1: "N", 2: dms(lat), 3: "E", 4: dms(lon)})
    b = io.BytesIO()
    im.save(b, "JPEG", exif=ex)
    f = os.path.join(TMP, "anh_gps.jpg")
    with open(f, "wb") as t:
        t.write(b.getvalue())
    return f


def _b27(tr, loi_js):
    # 27) DOT 9 (03/12/2026): le hoi + nut "Xep ... vao ngay", qua dac san, benh vien / nha thuoc tung ngay, diem leo bac,
    # Gan toi -> the Thiet yeu + "Day la dau?" (anh co GPS)
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    st, _ = _api(t, "mot_cau", {"cau": "Hà Nội 3 ngày 2 người 9 triệu", "ngay_bd": "2027-02-20"})
    kt("dot 9: lap lich Ha Noi 20/02/2027 (mua le hoi Chua Huong)", st == 200, str(st))
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    lh = t.locator("#lich-chinh .hop-le-hoi")
    kt("dot 9: khoi le hoi co Le hoi Chua Huong + nut 'Xếp Động Hương Tích vào ngày 1'",
       "Chùa Hương" in lh.inner_text() and lh.get_by_role("button", name=re.compile("Xếp Động Hương Tích vào ngày 1")).count() == 1,
       lh.inner_text()[:300])
    lh.get_by_role("button", name=re.compile("Xếp Động Hương Tích vào ngày 1")).click()
    t.wait_for_selector(".thong-bao >> text=Đã dành ngày 1", timeout=120_000)
    t.wait_for_function("() => (document.querySelector('#lich-chinh .hop-le-hoi')?.innerText || '').includes('đã có')",
                        timeout=60_000)
    kt("dot 9: bam nut -> 'Đã dành ngày 1', khoi le hoi doi thanh 'Ngày 1 (20/02) đã có Động Hương Tích'",
       "Ngày 1 (20/02) đã có Động Hương Tích" in t.locator("#lich-chinh .hop-le-hoi").inner_text())
    t.screenshot(path=os.path.join(ANH, "27_le_hoi_xep_ngay.png"), full_page=False)
    qua = t.locator("#lich-chinh .hop-qua")
    qua.locator("summary").click()
    kt("dot 9: khoi 'Quà đặc sản mang về' Ha Noi co mon + noi mua + nguon", qua.count() == 1 and "Ô mai" in qua.inner_text()
       and "Mua ở" in qua.inner_text() and qua.locator("a[href^='http']").count() >= 1, qua.inner_text()[:200])
    ty = t.locator("#lich-chinh .ngay-thiet-yeu").first
    kt("dot 9: ngay dang xem co dong 'Gần các điểm hôm nay' (benh vien / nha thuoc + chi duong)",
       ty.count() == 1 and "Gần các điểm hôm nay" in ty.inner_text() and ty.locator("a[href*='google.com/maps/dir']").count() >= 1,
       ty.inner_text()[:200] if ty.count() else "")
    # diem leo bac: Ninh Binh co Hang Mua
    st, _ = _api(t, "mot_cau", {"cau": "Ninh Bình 2 ngày 2 người 6 triệu nhất định đi Hang Múa", "ngay_bd": "2026-12-20"})
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    dbac = ""
    for i in range(3):
        if t.locator("#lich-chinh .doc-bac").count():
            dbac = t.locator("#lich-chinh .doc-bac").first.inner_text()
            break
        nut = t.locator("#lich-chinh .the-ngay button[role=tab]", has_text=re.compile(f"Ngày {i + 2}"))
        if nut.count():
            nut.first.click()
            t.wait_for_timeout(500)
    kt("dot 9: the diem Hang Mua hien 'Phải leo nhiều: 486–500 bậc' + nguon", "486" in dbac and "Phải leo nhiều" in dbac, dbac)
    # (04/12/2026) trang chi tiet: leo bac + bieu do gio doan tour (Chua Cau co 44 lich trinh tour co gio)
    t.get_by_role("button", name="Xem chi tiết Hang Múa").first.click()
    t.wait_for_selector(".ct-dd .doc-bac", timeout=60_000)
    kt("dot 10: trang chi tiet Hang Mua co dong leo bac", "486" in t.locator(".ct-dd .doc-bac").inner_text())
    t.keyboard.press("Escape")
    _, lha = _api(t, "mot_cau", {"cau": "Hội An 2 ngày 2 người 5 triệu", "ngay_bd": "2026-12-20"})
    dong_api = [(i_, m["ten"]) for i_, n in enumerate((lha or {}).get("lich", {}).get("ngay", [])) for m in n["muc"]
                if (m.get("gio_tour") or {}).get("luc_den") == "dong"]
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    if dong_api:
        i_, ten_ = dong_api[0]
        if i_:
            t.locator("#lich-chinh .the-ngay button[role=tab]", has_text=re.compile(f"Ngày {i_ + 1}")).first.click()
            t.wait_for_timeout(500)
        the_ = t.locator("#lich-chinh article.dia-danh", has_text=ten_).first
        kt(f"dot 10: the diem {ten_} (gio den trung gio doan tour) co dong 'Giờ đoàn tour hay đến' + so lich trinh",
           "Giờ đoàn tour hay đến" in the_.inner_text() and "lịch trình tour" in the_.inner_text(), the_.inner_text()[:300])
    else:
        kt("dot 10: lich Hoi An khong co diem trung gio doan tour -> khong hien dong nhac", t.locator(".gio-tour").count() == 0)
    ten_ct = dong_api[0][1] if dong_api else "Phố cổ Hội An"
    t.get_by_role("button", name=f"Xem chi tiết {ten_ct}").first.click()
    t.wait_for_selector(".ct-dd .gtour", timeout=60_000)
    g_ = t.locator(".ct-dd .gtour")
    kt("dot 10: trang chi tiet: bieu do 'Đoàn tour thường đến lúc nào' 8 cot, 1 cot 'đông nhất', ghi so lich trinh",
       g_.locator(".gtour-cot").count() == 8 and g_.locator(".gtour-cot.cao").count() == 1
       and "đông nhất" in g_.inner_text() and "lịch trình tour có ghi giờ" in t.locator(".ct-dd").inner_text(), g_.inner_text()[:200])
    g_.scroll_into_view_if_needed()
    t.screenshot(path=os.path.join(ANH, "27_gio_doan_tour.png"), full_page=False)
    t.keyboard.press("Escape")
    # Gan toi -> Thiet yeu (vi tri GIA = Van Mieu)
    vm = t.evaluate("""async () => { const x = (await (await fetch('/api/tim_nhanh?q=van%20mieu')).json()).dia_diem[0];
        return await (await fetch('/api/dia_diem/' + x.ma)).json(); }""")
    ng.grant_permissions(["geolocation"], origin=URL)
    ng.set_geolocation({"latitude": vm["lat"], "longitude": vm["lon"], "accuracy": 15})
    t.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
    t.get_by_role("menuitem", name=re.compile("Gần tôi")).click()
    hop = t.get_by_role("dialog", name=re.compile("Gần tôi"))
    hop.get_by_role("button", name=re.compile("Dùng vị trí hiện tại")).click()
    hop.get_by_role("tab", name=re.compile("Thiết yếu")).click()
    t.wait_for_selector(".gt-kieu", timeout=60_000)
    kt("dot 9: Gan toi -> the Thiet yeu co danh sach + chip loai (Bệnh viện / Nhà thuốc / ATM)",
       hop.locator(".gt-ds li").count() >= 3 and hop.locator(".gt-kieu button").count() >= 3,
       hop.locator(".gt-kieu").inner_text())
    hop.locator(".gt-kieu button", has_text="Nhà thuốc").first.click()
    t.wait_for_timeout(400)
    kt("dot 9: loc 'Nhà thuốc' -> moi dong la nha thuoc", hop.locator(".gt-ds li").count() >= 1 and all(
        "Nhà thuốc" in x for x in hop.locator(".gt-ds li").all_inner_texts()), str(hop.locator(".gt-ds li").all_inner_texts()[:3]))
    with t.expect_response(lambda r: "/api/nhan_dien_anh" in r.url, timeout=120_000) as rs:
        hop.locator(".gt-day-la-dau input[type=file]").set_input_files(_anh_gps(vm["lat"], vm["lon"]))
    t.wait_for_selector(".gt-day-la-dau .gt-ds li", timeout=60_000)
    kt("dot 9: 'Day la dau?' anh co GPS o Van Mieu -> goi y dau la Van Mieu, ly do 'cách vị trí chụp'",
       rs.value.status == 200 and vm["ten"] in hop.locator(".gt-day-la-dau .gt-ds li").first.inner_text()
       and "cách vị trí chụp" in hop.locator(".gt-day-la-dau").inner_text(), hop.locator(".gt-day-la-dau").inner_text()[:300])
    t.screenshot(path=os.path.join(ANH, "27_gan_toi_thiet_yeu.png"), full_page=False)
    ng.close()


def _b28(tr, loi_js):
    # 28) DOT 9: CUNG SUA LICH (2 trinh duyet) - link moi, tham gia, 2 nguoi cung luu -> hop thoai xung dot, mo ban moi;
    # khoi khan cap: "Benh vien, nha thuoc gan toi"
    def mo(email, ten):
        ng_ = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
        ng_.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } "
                            "catch (e) {}")
        t_ = ng_.new_page()
        t_.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
        t_.goto(URL + "/", wait_until="domcontentloaded")
        t_.wait_for_selector(".tc-hop textarea", timeout=60_000)
        st_, _ = _api(t_, "tk/dang_ky", {"email": email, "ten": ten, "mat_khau": "Kt@12345678"})
        kt(f"dot 9: dang ky {ten}", st_ == 200, str(st_))
        return ng_, t_
    ngA, a = mo("chu-cs@vd.vn", "Chủ A")
    _api(a, "mot_cau", {"cau": "Huế 2 ngày 2 người 5 triệu", "ngay_bd": "2026-12-20"})
    st, j = _api(a, "tk/lich", {"ten": "Huế nhóm"})
    id_l = (j or {}).get("id")
    a.goto(URL + "/tai-khoan/lich", wait_until="domcontentloaded")
    a.wait_for_selector(".the-lich-luu", timeout=60_000)
    a.locator(".the-lich-luu").first.get_by_role("button", name=re.compile("Sửa tiếp")).click()
    a.get_by_role("button", name=re.compile("Cập nhật lịch đã lưu")).wait_for(timeout=90_000)
    a.get_by_role("tab", name=re.compile("Chia sẻ")).click()
    a.get_by_role("button", name=re.compile("Tạo link mời cùng sửa")).click()
    a.wait_for_selector(".cs-link input", timeout=30_000)
    link = a.locator(".cs-link input").input_value()
    kt("dot 9: chu tao link moi /cung-sua/<ma>", "/cung-sua/" in link, link)
    a.screenshot(path=os.path.join(ANH, "28_cung_sua_chu.png"), full_page=False)
    ngB, bb = mo("ban-cs@vd.vn", "Bạn B")
    bb.goto(link, wait_until="domcontentloaded")
    bb.wait_for_url(re.compile("/tai-khoan/lich"), timeout=60_000)
    bb.get_by_role("button", name=re.compile("Mở để sửa tiếp")).first.wait_for(timeout=60_000)
    kt("dot 9: B mo link -> tham gia, tu mo thang lich 'Huế nhóm' trong Lich da luu", "Huế nhóm" in bb.locator("body").inner_text())
    bb.get_by_role("button", name=re.compile("Mở để sửa tiếp")).first.click()
    bb.get_by_role("button", name=re.compile("Cập nhật lịch đã lưu")).wait_for(timeout=90_000)
    bb.get_by_role("button", name=re.compile("Cập nhật lịch đã lưu")).click()
    bb.wait_for_selector(".thong-bao >> text=Đã cập nhật lịch đã lưu", timeout=60_000)
    kt("dot 9: B luu de lich cua A", True)
    a.wait_for_selector(".ban-moi", timeout=45_000)              # A dang sua: tu hoi phien ban moi 20 giay / lan
    kt("dot 10: A dang sua -> tu hien dai 'Bạn B vừa lưu lịch này' + nut 'Tải bản mới' (khong can bam luu)",
       "Bạn B vừa lưu lịch này" in a.locator(".ban-moi").inner_text()
       and a.locator(".ban-moi").get_by_role("button", name=re.compile("Tải bản mới")).count() == 1,
       a.locator(".ban-moi").inner_text()[:200])
    a.get_by_role("tab", name=re.compile("Lịch trình")).click()
    a.get_by_role("button", name=re.compile("Cập nhật lịch đã lưu")).click()
    hop = a.get_by_role("dialog", name=re.compile("Lịch vừa được người khác sửa"))
    hop.wait_for(timeout=60_000)
    kt("dot 9: A luu sau -> hop thoai xung dot neu ten Bạn B + 2 lua chon",
       "Bạn B" in hop.inner_text() and hop.get_by_role("button", name=re.compile("Mở bản mới nhất")).count() == 1
       and hop.get_by_role("button", name=re.compile("Lưu thành lịch mới")).count() == 1, hop.inner_text()[:300])
    a.screenshot(path=os.path.join(ANH, "28_cung_sua_xung_dot.png"), full_page=False)
    hop.get_by_role("button", name=re.compile("Mở bản mới nhất")).click()
    a.wait_for_selector(".thong-bao >> text=Đã mở lại lịch", timeout=60_000)
    a.get_by_role("button", name=re.compile("Cập nhật lịch đã lưu")).click()
    a.wait_for_selector(".thong-bao >> text=Đã cập nhật lịch đã lưu", timeout=60_000)
    kt("dot 9: mo ban moi nhat roi luu -> thanh cong (khong xung dot)", a.get_by_role("dialog").count() == 0)
    kt("dot 10: da tai ban moi -> het dai bao", a.locator(".ban-moi").count() == 0)
    a.get_by_role("tab", name=re.compile("Chia sẻ")).click()
    a.wait_for_selector(".cung-sua .cs-tv", timeout=30_000)
    a.locator(".cs-lich-su summary").click()
    kt("dot 9: the Chia se: danh sach nguoi cung sua (Bạn B) + lich su luu 2 lan",
       "Bạn B" in a.locator(".cs-tv").inner_text() and a.locator(".cs-lich-su li").count() == 2,
       a.locator(".cung-sua").inner_text()[:300])
    # khan cap: benh vien gan toi (vi tri GIA giua Hue)
    ngA.grant_permissions(["geolocation"], origin=URL)
    ngA.set_geolocation({"latitude": 16.4637, "longitude": 107.5909, "accuracy": 20})
    a.locator(".khan-cap").get_by_role("button", name=re.compile("Bệnh viện, nhà thuốc gần tôi")).click()
    a.wait_for_selector(".khan-cap-ti .gt-ds li", timeout=60_000)
    kt("dot 9: khoi khan cap -> benh vien / nha thuoc gan toi + link chi duong",
       a.locator(".khan-cap-ti .gt-ds li").count() >= 2 and a.locator(".khan-cap-ti a[href*='google.com/maps/dir']").count() >= 2,
       a.locator(".khan-cap-ti").inner_text()[:300])
    bb.goto(URL + "/tai-khoan/lich", wait_until="domcontentloaded")
    bb.wait_for_selector(".the-lich-luu", timeout=60_000)
    the_b = bb.locator(".the-lich-luu").first
    kt("dot 9: danh sach cua B: 'Cùng sửa với Chủ A', nut 'Rời khỏi', khong co Doi ten / Xoa",
       "Cùng sửa với Chủ A" in the_b.inner_text() and the_b.get_by_role("button", name=re.compile("Rời khỏi")).count() == 1
       and the_b.get_by_role("button", name=re.compile("Đổi tên|Xóa")).count() == 0)
    kt("dot 9: id lich hop le", bool(id_l))
    ngA.close()
    ngB.close()


def _b29(tr, loi_js):
    # 29) (04/12/2026) TIENG HAN + TIENG TRUNG: nut 한 / 中 trong menu, chuoi giao dien da dich, lang cua trang, ve tieng Viet
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    mo_menu = "() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }"
    for nhan, lang, chu in (("한국어로 보기", "ko", "내 여행"), ("切换到中文", "zh", "我的行程")):
        t.evaluate(mo_menu)
        t.get_by_role("button", name=nhan).click()
        t.wait_for_timeout(800)
        body = t.locator("body").inner_text()
        kt(f"dot 10: giao dien {lang}: html lang={lang}, menu co '{chu}', khong con 'Chuyến đi của tôi'",
           t.evaluate("() => document.documentElement.lang") == lang and chu in body and "Chuyến đi của tôi" not in body,
           body[:200])
        t.screenshot(path=os.path.join(ANH, f"29_giao_dien_{lang}.png"), full_page=False)
    kt("dot 10: tai lai trang -> giu ngon ngu da chon (zh)", (t.reload(wait_until="domcontentloaded") or True)
       and t.wait_for_selector(".tc-hop textarea", timeout=60_000) and "我的行程" in t.locator("body").inner_text())
    t.evaluate(mo_menu)
    t.get_by_role("button", name=re.compile("tiếng Việt")).first.click()
    t.wait_for_timeout(500)
    kt("dot 10: ve lai tieng Viet", "Chuyến đi của tôi" in t.locator("body").inner_text()
       and t.evaluate("() => document.documentElement.lang") == "vi")
    ng.close()


def _b30(tr, loi_js):
    # 30) (04/12/2026) TIM VE XE / TAU / MAY BAY: menu "Thêm" -> hop thoai; chon vung -> nhom phuong tien + duong dan dat ve;
    # gia may bay hien tai + tra gia web GIA (Playwright route, khong goi SerpApi / Tavily); khu hoi; doi chieu; nut o lich trinh
    ng = tr.new_context(viewport={"width": 1366, "height": 900}, locale="vi-VN")
    ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); "
                       "localStorage.removeItem('tb_tim_ve'); } catch (e) {}")
    t = ng.new_page()
    t.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    goi = {"may_bay": [], "web": []}

    def tim_ve_bat_gia(route):                       # may chu tam tat SerpApi -> bat co tra_gia_may_bay de hien nut
        r = route.fetch()
        j = r.json()
        for n in j.get("nhom", []):
            if n["loai"] == "may_bay" and n["co"]:
                n["tra_gia_may_bay"] = True
        route.fulfill(response=r, json=j)

    def may_bay_gia(route):
        goi["may_bay"].append(route.request.url)
        route.fulfill(json={"san_bay_di": "HAN", "san_bay_den": "DAD", "ngay": "2027-01-03", "thap_nhat": 1290000,
                            "muc_gia": "low", "khoang_thuong_gap": [1400000, 2100000], "nguon": "Google Flights (qua SerpApi)",
                            "luc": "2026-12-04T10:00", "tu_luu_dem": False,
                            "luu_y": "Giá 1 người lớn, một chiều, hạng phổ thông lúc tra; có thể đổi khi đặt. Ứng dụng không bán vé.",
                            "chuyen": [{"hang": "Vietjet Air", "so_hieu": "VJ 511", "cat_canh": "06:00", "ha_canh": "07:20",
                                        "phut": 80, "diem_dung": 0, "gia_nguoi": 1290000},
                                       {"hang": "Bamboo Airways", "so_hieu": "QH 101, QH 2", "cat_canh": "10:00",
                                        "ha_canh": "15:00", "phut": 300, "diem_dung": 1, "gia_nguoi": 1450000}]})

    def web_gia(route):
        goi["web"].append(route.request.url)
        route.fulfill(json={"cau_tim": "giá vé máy bay", "nguon": "Tavily", "ngay_tra": "04/12/2026", "tu_luu_dem": False,
                            "luu_y": "", "ket_qua": [{"tieu_de": "Vé máy bay Hà Nội Đà Nẵng giá rẻ",
                                                      "url": "https://vi.example/ve-ha-noi-da-nang", "trang": "vi.example",
                                                      "trich": "từ 1.199.000đ", "gia": [{"so_tien": 1199000}]}]})
    t.route(re.compile(r"/api/tim_ve\?"), tim_ve_bat_gia)
    t.route(re.compile(r"/api/tim_ve/may_bay\?"), may_bay_gia)
    t.route(re.compile(r"/api/tim_ve/web\?"), web_gia)

    t.goto(URL + "/", wait_until="domcontentloaded")
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t.evaluate("() => { const d = document.querySelector('details.menu-them'); if (d) d.open = true; }")
    t.get_by_role("menuitem", name=re.compile("Tìm vé xe, tàu, máy bay")).click()
    hop = t.get_by_role("dialog", name=re.compile("Tìm vé xe, tàu, máy bay"))
    hop.wait_for(timeout=20_000)
    kt("dot 11: menu Them -> hop 'Tìm vé xe, tàu, máy bay', nhac chon noi di / den",
       "Chọn nơi đi và nơi đến" in hop.inner_text())
    hop.get_by_label("Đi từ").select_option("ha_noi")
    hop.get_by_label("Đến", exact=True).select_option("da_nang_hoi_an")
    t.wait_for_function("() => document.querySelectorAll('.tv-nhom').length >= 3", timeout=30_000)
    h3 = [x.strip() for x in hop.locator(".tv-nhom h3").all_inner_texts()]
    kt("dot 11: HN -> DN: 3 nhom Máy bay / Tàu hỏa / Xe khách", h3 == ["Máy bay", "Tàu hỏa", "Xe khách / limousine"], h3)
    kt("dot 11: tieu de nhom khong co bieu tuong dau (DESIGN.md)", all(x[:1].isalpha() for x in h3), h3)
    chu = hop.inner_text()
    kt("dot 11: san bay HAN -> DAD + ga Ha Noi -> Da Nang", "(HAN)" in chu and "(DAD)" in chu and "Ga Hà Nội" in chu, chu[:400])
    kt("dot 11: co uoc luong cua ung dung", hop.locator(".tv-uoc li").count() >= 1)
    kt("dot 11: khong co ' · ' trong hop", " · " not in chu)
    gf = hop.get_by_role("link", name=re.compile("Google Flights")).first
    href = gf.get_attribute("href") or ""
    kt("dot 11: Google Flights dien san HAN, DAD, mo tab moi an toan",
       href.startswith("https://www.google.com/travel/flights?") and "HAN" in href and "DAD" in href
       and gf.get_attribute("target") == "_blank" and "noopener" in (gf.get_attribute("rel") or ""), href)
    kt("dot 11: Vexere ghi '(tự nhập hành trình)'",
       "tự nhập hành trình" in hop.get_by_role("link", name=re.compile("Vexere")).first.inner_text())

    nut_bay = hop.get_by_role("button", name=re.compile("Xem giá máy bay hiện tại"))
    kt("dot 11: nut 'Xem giá máy bay hiện tại (chiều đi)'", nut_bay.count() == 1 and "chiều đi" in nut_bay.inner_text())
    nut_bay.click()
    hop.locator(".tv-may-bay table").wait_for(timeout=20_000)
    bang = hop.locator(".tv-may-bay").inner_text()
    kt("dot 11: bang gia may bay: 2 chuyen, diem dung, cot 'Giá / người'",
       "Vietjet Air" in bang and "Bamboo Airways" in bang and "1 điểm dừng" in bang and "Giá / người" in bang
       and goi["may_bay"] and "di=HAN" in goi["may_bay"][-1] and "den=DAD" in goi["may_bay"][-1], (bang[:300], goi))
    hop.locator(".tv-nhom").first.get_by_role("button", name=re.compile("Tra giá trên web")).click()
    hop.locator(".tv-web-ds li").first.wait_for(timeout=20_000)
    kt("dot 11: tra gia web: ket qua + canh bao chua kiem chung",
       "Vé máy bay Hà Nội Đà Nẵng giá rẻ" in hop.inner_text() and "chưa kiểm chứng" in hop.inner_text()
       and "loai=may_bay" in (goi["web"] or [""])[-1], goi["web"])
    t.screenshot(path=os.path.join(ANH, "30_tim_ve.png"), full_page=False)

    hop.locator(".tv-khu-hoi input[type=checkbox]").check()
    t.wait_for_function("() => (document.querySelector('.tv-kq')?.innerText || '').includes('Chiều về:')", timeout=30_000)
    kt("dot 11: khu hoi -> duong dan chieu ve", hop.get_by_role("link", name=re.compile("Google Flights")).count() >= 2)
    hop.get_by_role("button", name="Đổi chiều đi và đến").click()
    t.wait_for_function("() => /\\(DAD\\)\\s*→/.test(document.querySelector('.tv-kq')?.innerText || '')", timeout=30_000)
    kt("dot 11: doi chieu -> DAD -> HAN", hop.get_by_label("Đi từ").input_value() == "da_nang_hoi_an"
       and hop.get_by_label("Đến", exact=True).input_value() == "ha_noi")
    hop.get_by_label("Đến", exact=True).select_option("sa_pa")
    t.wait_for_function("() => (document.querySelector('.tv-kq')?.innerText || '').includes('chưa có sân bay')",
                        timeout=30_000)
    kt("dot 11: DN -> Sa Pa: nhom may bay bao 'chưa có sân bay', lam mo", hop.locator(".tv-nhom.tv-khong").count() >= 1)
    t.keyboard.press("Escape")
    hop.wait_for(state="detached", timeout=10_000)

    # nut o phan chi phi lich trinh -> mo hop voi vung dau tien cua lich
    ngay = (dt.date.today() + dt.timedelta(days=20)).isoformat()
    st, _ = _api(t, "mot_cau", {"cau": "Đà Nẵng 3 ngày 2 người 20 triệu", "ngay_bd": ngay})
    t.reload(wait_until="domcontentloaded")
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    gap = t.locator("section.hop-chi-phi:not(.hop-cho-o) .dau-gap")
    if gap.get_attribute("aria-expanded") != "true":
        gap.click()
    nut = t.get_by_role("button", name=re.compile("Tìm vé xe, tàu, máy bay cho chuyến này"))
    kt("dot 11: lich trinh co nut 'Tìm vé ... cho chuyến này'", st == 200 and nut.count() == 1, st)
    nut.scroll_into_view_if_needed()
    nut.click()
    hop.wait_for(timeout=20_000)
    kt("dot 11: bam nut -> hop mo, 'Đến' = vung cua lich, ngay di = ngay bat dau",
       hop.get_by_label("Đến", exact=True).input_value() == "da_nang_hoi_an"
       and hop.get_by_label("Ngày đi").input_value() == ngay,
       (hop.get_by_label("Đến", exact=True).input_value(), hop.get_by_label("Ngày đi").input_value()))
    ng.close()


def _b13(tr, loi_js, hn):
    # 13) dien thoai: khong tran ngang, tay keo hien (cham giu)
    dt_ = tr.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="vi-VN")
    t2 = dt_.new_page()
    t2.on("pageerror", lambda e: loi_js.append(str(e)[:300]))
    t2.goto(URL + "/", wait_until="domcontentloaded")
    t2.wait_for_selector(".tc-hop textarea", timeout=60_000)
    t2.evaluate("() => { localStorage.setItem('tb_hd_trang_chu', '1'); localStorage.setItem('tb_hd_lich', '1'); }")
    t2.evaluate("""async (hn) => { await fetch('/api/mot_cau', { method: 'POST', headers: { 'Content-Type': 'application/json',
        'X-Phien': localStorage.getItem('ma_phien') }, body: JSON.stringify({ cau: 'Huế 2 ngày 2 người 4 triệu', ngay_bd: hn }) }); }""", hn)
    t2.reload(wait_until="domcontentloaded")
    t2.wait_for_selector("#lich-chinh .dia-danh", timeout=90_000)
    kt("dien thoai: tay keo ⠿ hien (keo bang cham giu)", t2.locator("#lich-chinh .tay-keo").first.is_visible())
    kt("dien thoai: khong tran ngang", t2.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1"))
    t2.screenshot(path=os.path.join(ANH, "5_dien_thoai.png"))


def main():
    p = bat_may_chu()
    try:
        with sync_playwright() as pw:
            chay(pw)
    finally:
        p.terminate()
        try:
            p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            p.kill()
    print(f"\n{sum(kq)}/{len(kq)} kiem tra dat  (anh: {ANH})")


if __name__ == "__main__":
    main()

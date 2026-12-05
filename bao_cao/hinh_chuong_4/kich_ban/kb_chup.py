"""Chup giao dien theo KICH BAN THU NGHIEM (may chu tam cong 8011 - kb_may_chu.py).
CHAY: python kb_chup.py kb1 kb3 ...   -> anh vao kb_anh/, ket qua quan sat vao kb_anh/ket_qua.json
Moi kich ban chay trong mot 'phien' trinh duyet (chinh / kp / qt / dt); trang thai phien luu o kb_tt_<phien>.json."""
import json
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

URL = "http://localhost:8011"
HERE = os.path.dirname(os.path.abspath(__file__))
ANH = os.path.join(HERE, "kb_anh")
os.makedirs(ANH, exist_ok=True)
F_KQ = os.path.join(ANH, "ket_qua.json")
KQ = json.load(open(F_KQ, encoding="utf-8")) if os.path.exists(F_KQ) else {}
RONG = 1280
AN_CSS = ".tro-ly-nut { visibility: hidden !important; } .hoi-dong-y { display: none !important; }"
AN_BAO = ".thong-bao { display: none !important; }"


def ghi(khoa, gia_tri):
    KQ[khoa] = gia_tri
    json.dump(KQ, open(F_KQ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("  >", khoa, ":", str(gia_tri)[:400].replace("\n", " | "), flush=True)


def css(t, s):
    t.add_style_tag(content=s)


def chup(t, ten, el=None, **kw):
    p = os.path.join(ANH, ten + ".png")
    (el or t).screenshot(path=p, animations="disabled", **kw)
    print("  [anh]", ten, flush=True)


def chup_tu(t, ten, sel, cao=800, tren=100):
    """chup mot dai trang (toa do trang) tu dau phan tu sel, cao 'cao' px."""
    t.locator(sel).first.scroll_into_view_if_needed()
    t.wait_for_timeout(500)
    y = t.evaluate("(s) => document.querySelector(s).getBoundingClientRect().top + window.scrollY", sel)
    y0 = max(0, y - tren)
    t.evaluate("(y) => window.scrollTo(0, y)", y0)
    t.wait_for_timeout(700)
    chup(t, ten, full_page=True, clip={"x": 0, "y": y0, "width": RONG, "height": cao})


def an_dong_y(t):
    b = t.get_by_role("button", name="Không", exact=True)
    if b.count() and b.first.is_visible():
        b.first.click()
        t.wait_for_timeout(300)


def da_hieu(t):
    b = t.get_by_role("button", name="Đã hiểu", exact=True)
    if b.count() and b.first.is_visible():
        b.first.click()
        t.wait_for_timeout(300)


def cho_xong_tro_ly(t, toi_da=180):
    """cho tro ly tra loi xong: nut gui bat lai + khong con dau hieu dang tra loi."""
    t0 = time.time()
    t.wait_for_timeout(2500)
    while time.time() - t0 < toi_da:
        nut = t.locator(".tc-dau button").first
        if nut.count() and nut.is_enabled():
            break
        t.wait_for_timeout(1000)
    t.wait_for_timeout(1500)


def y_cua(t, loc):
    return t.evaluate("(e) => e.getBoundingClientRect().top + window.scrollY", loc.element_handle())


# ============================================================ KB1: lap lich bang mot cau o trang chinh (tro ly AI)
def kb1(t):
    t.goto(URL + "/", wait_until="networkidle")
    an_dong_y(t)
    css(t, AN_CSS)
    t.wait_for_timeout(1500)
    chup(t, "kb1_1_trang_chinh")
    cau = "Đà Nẵng 3 ngày 2 người 6 triệu, thích biển và ẩm thực"
    t.locator(".tc-hop textarea").fill(cau)
    t.locator(".tc-hop .tro-ly-gui").click()
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=240_000)
    cho_xong_tro_ly(t)
    da_hieu(t)
    ghi("kb1_b2_tro_ly", t.locator(".tc-tin").inner_text()[:1500] if t.locator(".tc-tin").count() else "")
    t.evaluate("window.scrollTo(0, 0)")
    chup_tu(t, "kb1_2_tro_ly_tra_loi", ".tc-hop", cao=800, tren=20)
    ghi("kb1_b3_lich", t.locator("#lich-chinh").inner_text()[:2500])
    hieu = t.locator("text=Ứng dụng hiểu là").first
    ghi("kb1_b3_hieu", hieu.locator("xpath=..").inner_text()[:600] if hieu.count() else "")
    chup_tu(t, "kb1_3_lich_trinh", "#lich-chinh", cao=1000, tren=90)
    t.locator("section.hop-chi-phi:not(.hop-cho-o) .dau-gap").first.click()
    t.wait_for_timeout(2500)
    ghi("kb1_b4_chi_phi", t.locator("section.hop-chi-phi:not(.hop-cho-o)").first.inner_text()[:1500])
    chup_tu(t, "kb1_4_chi_phi", "section.hop-chi-phi:not(.hop-cho-o)", cao=900, tren=90)


# ============================================================ KB2: trang Kham pha 4 buoc
def kb2(t):
    t.goto(URL + "/kham-pha", wait_until="networkidle")
    an_dong_y(t)
    css(t, AN_CSS + AN_BAO)
    cau = "biển yên tĩnh, ít người, hải sản ngon"
    t.locator("form.o-tim input").fill(cau)
    t.locator("form.o-tim button").click()
    t.wait_for_selector("text=Hợp với", timeout=60_000)
    t.wait_for_timeout(3000)
    ke = t.locator(".ke").filter(has_text="Hợp với").first
    ghi("kb2_b1_vung", ke.locator(".the h3, .the h4").all_inner_texts())
    chup_tu(t, "kb2_1_tim_noi_di", "form.o-tim", cao=980, tren=100)
    ke.get_by_role("button", name=re.compile("Chọn nơi này")).first.click()
    t.wait_for_selector(".dau-buoc h1", timeout=60_000)
    t.wait_for_timeout(3500)
    ghi("kb2_b2_tieu_de", t.locator(".dau-buoc h1").inner_text())
    ghi("kb2_b2_ke", t.locator(".ke h2, .ke h3").all_inner_texts()[:6])
    chup_tu(t, "kb2_2a_goi_y_diem", ".dau-buoc", cao=1000, tren=110)
    da = []
    for _ in range(2):
        b = t.get_by_role("button", name=re.compile("➕ Chọn")).first
        da.append(b.locator("xpath=ancestor::*[contains(@class,'the')][1]").inner_text().split("\n")[0][:60])
        b.click()
        t.wait_for_timeout(900)
    ghi("kb2_b2_da_chon", da)
    t.wait_for_timeout(1500)
    ghi("kb2_b2_vi_ban_chon", t.locator(".ke").first.inner_text()[:600])
    chup(t, "kb2_2b_vi_ban_chon")
    t.locator(".thanh-duoi .nut-chinh").click()
    t.wait_for_selector(".bieu-mau", timeout=30_000)
    t.wait_for_timeout(2000)
    ghi("kb2_b3_form", t.locator(".buoc.buoc-hep").first.inner_text()[:900])
    t.evaluate("window.scrollTo(0, 0)")
    t.wait_for_timeout(400)
    chup(t, "kb2_3_thong_tin")
    with t.expect_response(lambda r: "/api/lap_lich" in r.url, timeout=180_000) as rr:
        t.get_by_role("button", name=re.compile("Lập lịch trình")).first.click()
    ghi("kb2_b4_api", rr.value.status)
    t.wait_for_selector(".dia-danh", timeout=120_000)
    t.wait_for_timeout(3000)
    da_hieu(t)
    ghi("kb2_b4_lich", t.locator("main").inner_text()[:2000])
    t.evaluate("window.scrollTo(0, 0)")
    t.wait_for_timeout(400)
    chup(t, "kb2_4_lich", full_page=True, clip={"x": 0, "y": 0, "width": RONG, "height": 1100})


# ============================================================ KB4: ngan sach khong du (tiep phien Kham pha)
def kb4(t):
    t.goto(URL + "/kham-pha", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_selector(".dia-danh", timeout=60_000)
    t.get_by_role("button", name=re.compile("Sửa ngày")).click()
    t.wait_for_selector(".bieu-mau", timeout=30_000)
    o = t.locator(".bieu-mau input[type=number]")
    o.nth(2).fill("1.5")
    t.wait_for_timeout(1500)
    ghi("kb4_b1_form", t.locator(".buoc.buoc-hep").first.inner_text()[:900])
    t.evaluate("window.scrollTo(0, 0)")
    chup(t, "kb4_1_ngan_sach_thap")
    with t.expect_response(lambda r: "/api/lap_lich" in r.url, timeout=180_000) as rr:
        t.get_by_role("button", name=re.compile("Lập lịch trình")).first.click()
    ghi("kb4_b2_api", rr.value.status)
    t.wait_for_timeout(5000)
    da_hieu(t)
    ghi("kb4_b2_lich", t.locator("main").inner_text()[:2500])
    t.evaluate("window.scrollTo(0, 0)")
    t.wait_for_timeout(400)
    chup(t, "kb4_2_ket_qua", full_page=True, clip={"x": 0, "y": 0, "width": RONG, "height": 600})
    # buoc 3: tang ngan sach vua du -> lich khong vuot ngan sach
    t.get_by_role("button", name=re.compile("Sửa ngân sách")).first.click()
    t.wait_for_selector(".bieu-mau", timeout=30_000)
    t.locator(".bieu-mau input[type=number]").nth(2).fill("5.5")
    t.wait_for_timeout(800)
    with t.expect_response(lambda r: "/api/lap_lich" in r.url, timeout=180_000) as rr:
        t.get_by_role("button", name=re.compile("Lập lịch trình")).first.click()
    ghi("kb4_b3_api", rr.value.status)
    t.wait_for_selector(".dia-danh", timeout=120_000)
    t.wait_for_timeout(3000)
    da_hieu(t)
    ghi("kb4_b3_lich", t.locator("main").inner_text()[:2500])
    t.evaluate("window.scrollTo(0, 0)")
    t.wait_for_timeout(400)
    chup(t, "kb4_3_ngan_sach_vua_du", full_page=True, clip={"x": 0, "y": 0, "width": RONG, "height": 1000})


# ============================================================ KB3: chinh sua lich (lich Da Nang nhu KB1, lap lai qua API)
def _api(t, duong, du_lieu=None):
    return t.evaluate("""async ([duong, du]) => { const r = await fetch('/api/' + duong, { method: du == null ? 'GET' : 'POST',
        headers: { 'Content-Type': 'application/json', 'X-Phien': localStorage.getItem('ma_phien') },
        body: du == null ? undefined : JSON.stringify(du) }); let j = null; try { j = await r.json(); } catch (e) {}
        return [r.status, j]; }""", [duong, du_lieu])


def ten_trong_lich(t):
    st, lh = _api(t, "lich_hien_tai")
    return [[m["ten"] for m in n["muc"] if m.get("loai_nut") == "dia_danh"] for n in (lh or {}).get("lich", {}).get("ngay", [])]


def kb3(t):
    t.goto(URL + "/", wait_until="networkidle")
    st, _ = _api(t, "mot_cau", {"cau": "Đà Nẵng 3 ngày 2 người 6 triệu, thích biển và ẩm thực", "ngay_bd": "2026-12-11"})
    ghi("kb3_lap_lai", st)
    ghi("kb3_lich_dau", ten_trong_lich(t))
    t.reload(wait_until="networkidle")
    css(t, AN_CSS)
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    da_hieu(t)
    t.wait_for_timeout(1500)
    y = y_cua(t, t.locator("#lich-chinh .dia-danh").first)
    t.evaluate("(y) => window.scrollTo(0, y - 330)", y)
    t.wait_for_timeout(700)
    chup(t, "kb1_3b_ngay_1", full_page=True, clip={"x": 0, "y": max(0, y - 320), "width": RONG, "height": 900})
    dd = t.locator("#lich-chinh .dia-danh").nth(1)
    ten_cu = re.sub(r"^\W+\s*", "", dd.locator("h4").first.inner_text().strip())
    ghi("kb3_b1_ten_cu", ten_cu)
    dd.locator("details.dd-them > summary").click()
    t.wait_for_timeout(600)
    y = y_cua(t, dd)
    t.evaluate("(y) => window.scrollTo(0, y - 260)", y)
    t.wait_for_timeout(500)
    chup(t, "kb3_1_menu_diem", full_page=True, clip={"x": 0, "y": max(0, y - 250), "width": RONG, "height": 640})
    with t.expect_response(lambda r: r.request.method == "POST" and "/api/" in r.url, timeout=120_000) as rr:
        dd.get_by_role("menuitem", name=re.compile("Đổi điểm khác")).click()
    ghi("kb3_b2_api", [rr.value.url.split("/api/")[-1], rr.value.status])
    t.wait_for_timeout(3000)
    bao = t.locator(".thong-bao").all_inner_texts()
    m = re.search(r"→\s*(.+?)\s*\(", bao[0]) if bao else None
    ten_moi = m.group(1).strip() if m else ""
    ghi("kb3_b2_doi", {"cu": ten_cu, "moi": ten_moi, "thong_bao": bao, "lich": ten_trong_lich(t)})
    for i in range(t.locator("#lich-chinh [role=tab]").count()):
        if ten_moi and t.locator("#lich-chinh .dia-danh h4", has_text=ten_moi).count():
            break
        t.locator("#lich-chinh [role=tab]").nth(i).click()
        t.wait_for_timeout(800)
    dich = t.locator("#lich-chinh .dia-danh", has=t.locator("h4", has_text=ten_moi)) if ten_moi else         t.locator("#lich-chinh .dia-danh").nth(1)
    y = y_cua(t, dich.first)
    t.evaluate("(y) => window.scrollTo(0, y - 330)", y)
    t.wait_for_timeout(700)
    chup(t, "kb3_2_sau_khi_doi")
    # chinh bang cau: bo 1 diem dang co, them 1 diem chua co
    ds = ten_trong_lich(t)
    phang = [x for n in ds for x in n]
    bo = ds[-1][-1] if ds and ds[-1] else phang[-1]
    them = next(x for x in ("Bán Đảo Sơn Trà", "Chùa Linh Ứng Bãi Bụt", "Bảo tàng Đà Nẵng", "Bãi biển Mỹ Khê")
                if not any(x.lower() in y.lower() or y.lower() in x.lower() for y in phang + [ten_cu]))
    cau = f"bỏ {bo}, thêm {them}"
    ghi("kb3_b3_cau", cau)
    t.evaluate("window.scrollTo(0, 0)")
    t.locator("#lich-chinh details.lich-cong-cu > summary").click()
    t.wait_for_selector("#o-sua-cau", timeout=20_000)
    t.locator("#o-sua-cau").fill(cau)
    t.get_by_role("button", name=re.compile("Xem app hiểu")).click()
    t.wait_for_selector(".hieu-sua", timeout=60_000)
    t.wait_for_timeout(1000)
    ghi("kb3_b3_hieu", t.locator(".hieu-sua").inner_text())
    t.locator(".sua-bang-cau").scroll_into_view_if_needed()
    chup(t, "kb3_3_chinh_bang_cau", el=t.locator(".sua-bang-cau"))
    with t.expect_response(lambda r: "/api/" in r.url and r.request.method == "POST", timeout=180_000):
        t.locator(".hieu-sua").get_by_role("button", name=re.compile("Áp dụng")).click()
    t.wait_for_timeout(1500)
    bao = t.locator(".thong-bao").all_inner_texts()
    ghi("kb3_b4_thong_bao", bao)
    ghi("kb3_b4_lich", ten_trong_lich(t))
    for i in range(t.locator("#lich-chinh [role=tab]").count()):
        if t.locator("#lich-chinh .dia-danh h4", has_text=them).count():
            break
        t.locator("#lich-chinh [role=tab]").nth(i).click()
        t.wait_for_timeout(800)
    dich = t.locator("#lich-chinh .dia-danh", has=t.locator("h4", has_text=them))
    y = y_cua(t, dich.first) if dich.count() else 0
    t.evaluate("(y) => window.scrollTo(0, y - 330)", y)
    t.wait_for_timeout(700)
    chup(t, "kb3_4_sau_chinh")


# ============================================================ KB5: tro ly AI hoi dap (Groq + WeatherAPI + Tavily)
def kb5(t):
    t.goto(URL + "/", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_selector(".tc-hop textarea", timeout=60_000)
    for i, cau in enumerate(["Thời tiết Đà Nẵng mấy ngày tới thế nào, có nên tắm biển không?",
                             "Giá vé cáp treo Bà Nà Hills mới nhất hiện nay là bao nhiêu?"], 1):
        t.locator(".tc-hop textarea").fill(cau)
        t.locator(".tc-hop .tro-ly-gui").click()
        cho_xong_tro_ly(t, 240)
        tin = t.locator(".tc-tin")
        ghi(f"kb5_b{i}_tra_loi", tin.last.inner_text()[:2500] if tin.count() else "")
        t.evaluate("(c) => { const ds = [...document.querySelectorAll('.tc-hop *')].filter(e => e.children.length === 0 &&"
                   " (e.textContent || '').includes(c)); if (ds.length) ds[ds.length - 1].setAttribute('data-kb', 'cau'); }",
                   cau[:30])
        sel = "[data-kb=cau]" if t.locator("[data-kb=cau]").count() else ".tc-hop"
        chup_tu(t, f"kb5_{i}_tro_ly", sel, cao=900, tren=100)
        t.evaluate("() => document.querySelectorAll('[data-kb]').forEach(e => e.removeAttribute('data-kb'))")


# ============================================================ KB6: tai khoan + chuyen di cua toi
def kb6(t):
    t.goto(URL + "/", wait_until="networkidle")
    css(t, AN_CSS)
    dk = t.get_by_role("button", name="Đăng ký", exact=True)
    (dk if dk.count() else t.get_by_role("link", name="Đăng ký")).first.click()
    t.wait_for_timeout(1500)
    hop = t.get_by_role("dialog").first if t.get_by_role("dialog").count() else t.locator("main")
    o = hop.locator("input")
    ghi("kb6_b1_o_nhap", [(x.get_attribute("type"), x.get_attribute("autocomplete")) for x in o.all()])
    for x in o.all():
        ty = x.get_attribute("type")
        if ty == "email":
            x.fill("nguoidung.thu@vidu.vn")
        elif ty == "password":
            x.fill("ThuNghiem@2026")
        elif ty in (None, "text"):
            x.fill("Người dùng thử")
        elif ty == "checkbox":
            x.check()
    t.wait_for_timeout(500)
    chup(t, "kb6_1_dang_ky")
    with t.expect_response(lambda r: "/api/tk/dang_ky" in r.url, timeout=60_000) as rr:
        hop.get_by_role("button", name=re.compile("Đăng ký|Tạo tài khoản")).last.click()
    ghi("kb6_b1_api", rr.value.status)
    t.wait_for_timeout(2500)
    t.goto(URL + "/", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    da_hieu(t)
    t.get_by_role("button", name=re.compile("Lưu vào tài khoản")).first.click()
    dlg = t.get_by_role("dialog", name=re.compile("Lưu lịch trình"))
    dlg.wait_for(timeout=20_000)
    dlg.locator("input").fill("Đà Nẵng 3 ngày – biển và ẩm thực")
    chup(t, "kb6_2_luu_lich")
    with t.expect_response(lambda r: "/api/tk/lich" in r.url, timeout=60_000) as rr:
        dlg.get_by_role("button", name="Lưu", exact=True).click()
    ghi("kb6_b2_api", rr.value.status)
    t.wait_for_timeout(1500)
    t.goto(URL + "/tai-khoan/lich", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_selector(".the-lich-luu", timeout=60_000)
    t.wait_for_timeout(1500)
    ghi("kb6_b3_ds", t.locator("main").inner_text()[:1200])
    chup(t, "kb6_3_chuyen_di_cua_toi")
    kb6b(t, ghi_chi=True)


def kb6b(t, ghi_chi=False):
    if not ghi_chi:
        t.goto(URL + "/tai-khoan/lich", wait_until="networkidle")
        css(t, AN_CSS + AN_BAO)
        t.wait_for_selector(".the-lich-luu", timeout=60_000)
    t.locator(".the-lich-luu").first.get_by_role("button", name="Xem").click()
    t.wait_for_timeout(2500)
    ghi("kb6_b4_tab", t.get_by_role("tab").all_inner_texts())
    t.get_by_role("tab", name=re.compile("Chi tiêu")).click()
    t.wait_for_selector(".ghi-nhanh input", timeout=30_000)
    for cau in (("bún chả cá 2 người 120k", "taxi ra sân bay 180k") if ghi_chi else ()):
        t.locator(".ghi-nhanh input").fill(cau)
        t.wait_for_selector(".gn-xem", timeout=20_000)
        t.locator(".ghi-nhanh input").press("Enter")
        t.wait_for_timeout(1800)
    ghi("kb6_b4_chi_tieu", t.locator(".ct-khoi").first.inner_text()[:1200] if t.locator(".ct-khoi").count() else "")
    y = y_cua(t, t.get_by_role("tab", name=re.compile("Chi tiêu")).first)
    t.evaluate("(y) => window.scrollTo(0, y - 110)", y)
    t.wait_for_timeout(800)
    chup(t, "kb6_4_chi_tieu", full_page=True, clip={"x": 0, "y": max(0, y - 100), "width": RONG, "height": 900})


# ============================================================ KB7: quan tri
def kb7(t):
    t.goto(URL + "/", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    an_dong_y(t)
    t.get_by_role("button", name="Đăng nhập", exact=True).first.click()
    t.wait_for_timeout(1200)
    hop = t.get_by_role("dialog").first
    hop.locator("input[type=email]").fill("quantri@vidu.vn")
    hop.locator("input[type=password]").fill("QuanTri@2026")
    with t.expect_response(lambda r: "/api/tk/dang_nhap" in r.url, timeout=60_000) as rr:
        hop.get_by_role("button", name=re.compile("Đăng nhập")).last.click()
    ghi("kb7_b1_api", rr.value.status)
    t.wait_for_timeout(1500)
    t.goto(URL + "/quan-tri", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_timeout(3000)
    ghi("kb7_b1_tong_quan", t.locator("main").inner_text()[:1500])
    chup(t, "kb7_1_tong_quan", full_page=True, clip={"x": 0, "y": 0, "width": RONG, "height": 1000})
    for ten, anh in (("Người dùng", "kb7_2_nguoi_dung"), ("Địa điểm", "kb7_3_dia_diem")):
        tab = t.get_by_role("tab", name=re.compile(ten))
        if not tab.count():
            tab = t.get_by_role("button", name=re.compile(ten))
        if tab.count():
            tab.first.click()
            t.wait_for_timeout(2500)
            ghi(anh, t.locator("main").inner_text()[:1200])
            chup(t, anh, full_page=True, clip={"x": 0, "y": 0, "width": RONG, "height": 900})


# ============================================================ KB8: dien thoai (dung phien chinh)
def kb8(t):
    t.goto(URL + "/", wait_until="networkidle")
    css(t, AN_CSS + AN_BAO)
    t.wait_for_selector("#lich-chinh .dia-danh", timeout=60_000)
    da_hieu(t)
    t.wait_for_timeout(1500)
    chup(t, "kb8_1_dt_trang_chinh")
    t.evaluate("() => window.scrollTo(0, document.querySelector('#lich-chinh .dia-danh').getBoundingClientRect().top + window.scrollY - 330)")
    t.wait_for_timeout(800)
    chup(t, "kb8_2_dt_lich")
    ghi("kb8_tran_ngang", t.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth + 1"))


KB = {"kb1": (kb1, "chinh"), "kb3": (kb3, "chinh"), "kb5": (kb5, "chinh"), "kb6": (kb6, "chinh"), "kb6b": (kb6b, "chinh"), "kb8": (kb8, "dt"),
      "kb2": (kb2, "kp"), "kb4": (kb4, "kp"), "kb7": (kb7, "qt")}

if __name__ == "__main__":
    with sync_playwright() as pw:
        tr = pw.chromium.launch(channel="msedge", headless=True)
        for k in sys.argv[1:]:
            f, phien = KB[k]
            f_tt = os.path.join(HERE, f"kb_tt_{'chinh' if phien == 'dt' else phien}.json")
            a = dict(viewport={"width": RONG, "height": 800}, device_scale_factor=1.5, locale="vi-VN")
            if phien == "dt":
                a = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                         locale="vi-VN")
            if os.path.exists(f_tt) and k not in ("kb1", "kb2", "kb7"):
                a["storage_state"] = f_tt
            ng = tr.new_context(**a)
            ng.add_init_script("try { localStorage.setItem('tb_hd_trang_chu','1'); localStorage.setItem('tb_hd_lich','1');"
                               " } catch(e){}")
            t = ng.new_page()
            loi = []
            t.on("pageerror", lambda e: loi.append(str(e)[:200]))
            print("==", k, flush=True)
            try:
                f(t)
            finally:
                if phien != "dt":
                    ng.storage_state(path=f_tt)
                if loi:
                    print("LOI JS:", loi)
                ng.close()
        tr.close()

"""Chuong 4: them muc "Thu nghiem ung dung theo kich ban" (8 kich ban, anh chup tung buoc) thay muc 4.1.3 cu
(27/11/2026). CHAY: python sua_30.py <vao.docx> <ra.docx>"""
import copy
import os
import re
import sys
import zipfile

sys.path.insert(0, r"d:\DoAnTotNghiep\tripbuilder\bao_cao")
VAO, RA = sys.argv[1], sys.argv[2]
sys.argv = sys.argv[:1]
import tao_bao_cao_hoan_chinh as T  # noqa: E402
from lxml import etree  # noqa: E402
from PIL import Image  # noqa: E402

q, X, chu_cua, kieu_cua, thay = T.q, T.X, T.chu_cua, T.kieu_cua, T.thay
XS = T.XML_SPACE
TH = None
D_ANH = r"d:\DoAnTotNghiep\tripbuilder\bao_cao\hinh_chuong_4\kich_ban"
EMU_CM = 360000
ANH_MOI = []          # (ten tep, rId)
TL_PW = ("Microsoft, “Playwright for Python – Getting started.” [Trực tuyến]. Địa chỉ: "
         "https://playwright.dev/python/docs/intro (truy cập 27/11/2026).")


# ---------------------------------------------------------------- dung phan tu
def hinh(ten, rong_cm=15.0, cao_toi_da_cm=9.0):
    w, h = Image.open(os.path.join(D_ANH, ten + ".jpg")).size
    rong = rong_cm * min(1.0, w / 1600)
    cao = rong * h / w
    if cao > cao_toi_da_cm:
        rong, cao = rong * cao_toi_da_cm / cao, cao_toi_da_cm
    cx, cy = int(rong * EMU_CM), int(cao * EMU_CM)
    rid = f"rIdKB{len(ANH_MOI) + 1:02d}"
    ANH_MOI.append((ten + ".jpg", rid))
    did = 9000 + len(ANH_MOI)
    s = (f'<w:p xmlns:w="{T.W}" xmlns:r="{T.NS["r"]}" '
         'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
         'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
         'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
         '<w:pPr><w:keepNext/><w:spacing w:before="120" w:after="40"/><w:jc w:val="center"/></w:pPr>'
         '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
         f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="6350" t="6350" r="6350" b="6350"/>'
         f'<wp:docPr id="{did}" name="Hinh KB {did}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/>'
         '</wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
         f'<pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="{ten}.jpg"/><pic:cNvPicPr/></pic:nvPicPr>'
         f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
         f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect">'
         '<a:avLst/></a:prstGeom><a:ln w="6350"><a:solidFill><a:srgbClr val="BFBFBF"/></a:solidFill></a:ln></pic:spPr>'
         '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
    return etree.fromstring(s)


def bang_xml(dau, dong, rong, canh):
    s = T.bang(dau, dong, rong, canh=canh, sz=None)
    s = s.replace('w:before="30" w:after="30" w:line="252"', 'w:before="40" w:after="40" w:line="264"')
    s = s.replace('<w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/>',
                  '<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>')
    return X(s)


RONG4 = [700, 2450, 2650, 3270]
DAU4 = ["Bước", "Thao tác của người dùng", "Kết quả mong đợi", "Kết quả thực tế"]
CANH4 = ["center", "left", "left", "left"]
NH = [0]     # dem nhan hinh tam
NB = [0]     # dem nhan bang tam


def nhan_hinh():
    NH[0] += 1
    return f"4.N{NH[0]}"


def nhan_bang():
    NB[0] += 1
    return f"4.N{NB[0]}"


def kich_ban(so, tieu_de, mo_dau, cac_buoc, hinh_ds, sau=None):
    """cac_buoc: [(thao tac, mong doi, thuc te)]; hinh_ds: [(ten anh, chu thich, cau dan co {H})]."""
    nb = nhan_bang()
    out = [X(T.h_(f"4.20.{so}. Kịch bản {so}: {tieu_de}", 3)),
           X(T.p_(mo_dau.replace("{B}", f"Bảng {nb}"))),
           X(T.chu_thich("Bảng", nb, f"Các bước và kết quả của kịch bản {so}")),
           bang_xml(DAU4, [(str(i + 1), a, b, c) for i, (a, b, c) in enumerate(cac_buoc)], RONG4, CANH4)]
    for ten, ct, dan, *tuy in hinh_ds:
        nh = nhan_hinh()
        out.append(X(T.p_(dan.replace("{H}", f"Hình {nh}"), truoc=120)))
        out.append(hinh(ten, **(tuy[0] if tuy else {})))
        out.append(X(T.chu_thich("Hình", nh, ct)))
    if sau:
        out.append(X(T.p_(sau)))
    return out


# ---------------------------------------------------------------- tai lieu tham khao (nhu sua_29)
def tai_lieu_moi():
    doan = [e for e in TH.ds() if kieu_cua(e) == "Tailieuthamkhao"]
    goc = doan[-1]
    so = max(int(re.match(r"\[(\d+)\]", chu_cua(e)).group(1)) for e in doan) + 1
    rpr = goc.find(".//" + q("w:r") + "/" + q("w:rPr"))
    p = etree.Element(q("w:p"))
    p.append(copy.deepcopy(goc.find(q("w:pPr"))))
    bs = etree.SubElement(p, q("w:bookmarkStart"))
    bs.set(q("w:id"), "9800")
    bs.set(q("w:name"), f"TLTK_{so}")
    for noi in (f"[{so}]", None, TL_PW):
        r = etree.SubElement(p, q("w:r"))
        r.append(copy.deepcopy(rpr) if rpr is not None else etree.Element(q("w:rPr")))
        if noi is None:
            etree.SubElement(r, q("w:tab"))
        else:
            t = etree.SubElement(r, q("w:t"))
            t.text = noi
            t.set(XS, "preserve")
    be = etree.SubElement(p, q("w:bookmarkEnd"))
    be.set(q("w:id"), "9800")
    goc.addnext(p)
    return so


def danh_so_tai_lieu():
    doan_tl = [e for e in TH.ds() if kieu_cua(e) == "Tailieuthamkhao"]
    T.lien_ket_trich_dan(TH, {i: i for i in range(1, 120)}, set(doan_tl))
    tl_set, thu_tu = set(doan_tl), []
    for hl in TH.body.iter(q("w:hyperlink")):
        a = hl.get(q("w:anchor")) or ""
        if not a.startswith("TLTK_"):
            continue
        p = hl.getparent()
        while p is not None and p.tag != q("w:p"):
            p = p.getparent()
        if p not in tl_set and int(a[5:]) not in thu_tu:
            thu_tu.append(int(a[5:]))
    so_cua = {e: int(re.match(r"\[(\d+)\]", chu_cua(e)).group(1)) for e in doan_tl}
    assert set(so_cua.values()) == set(thu_tu), set(so_cua.values()) ^ set(thu_tu)
    moi = {cu: i + 1 for i, cu in enumerate(thu_tu)}
    for hl in TH.body.iter(q("w:hyperlink")):
        a = hl.get(q("w:anchor")) or ""
        if a.startswith("TLTK_"):
            cu = int(a[5:])
            hl.set(q("w:anchor"), f"TLTK_{moi[cu]}")
            for t in hl.iter(q("w:t")):
                t.text = re.sub(r"\[(\d+)\]", lambda m: f"[{moi[int(m.group(1))]}]", t.text or "")
    for e in doan_tl:
        cu = so_cua[e]
        for bs in e.iter(q("w:bookmarkStart")):
            if (bs.get(q("w:name")) or "").startswith("TLTK_"):
                bs.set(q("w:name"), f"TLTK_{moi[cu]}")
        thay(e, f"[{cu}]", f"[{moi[cu]}]")
    vt = doan_tl[0].getprevious()
    for e in doan_tl:
        e.getparent().remove(e)
    for e in sorted(doan_tl, key=lambda e: moi[so_cua[e]]):
        vt.addnext(e)
        vt = e
    print("tai lieu:", len(doan_tl), "| doi so:", sum(1 for k, v in moi.items() if k != v))


# ---------------------------------------------------------------- noi dung
def noi_dung(pw):
    out = [X(T.h_("4.20. Thử nghiệm ứng dụng theo kịch bản", 2)),
           X(T.p_("Các bộ kiểm thử ở mục 4.1.2 kiểm tra từng chức năng một cách tự động. Mục này kiểm tra ứng dụng theo "
                  "góc nhìn người dùng: 8 kịch bản thử nghiệm đi qua các chức năng chính của Bảng 3.1 và Bảng 3.2 "
                  "(Bảng 4.N1). Mỗi kịch bản nêu mục tiêu, dữ liệu vào, các bước thao tác, kết quả mong đợi và kết quả "
                  "thực tế; giao diện được chụp lại sau từng bước.")),
           X(T.p_("Thử nghiệm được thực hiện ngày 27/11/2026 trên ứng dụng web đầy đủ (máy chủ FastAPI và giao diện React "
                  "đã build) chạy trên máy ở Bảng 4.1, với cơ sở dữ liệu tạm không chứa dữ liệu người dùng thật. Máy chủ "
                  f"e5, OSRM [66], WeatherAPI [74], Groq [75] và Tavily [82] đều là dịch vụ thật. Thao tác được thực hiện "
                  f"trên trình duyệt Microsoft Edge điều khiển bằng Playwright [{pw}], khung nhìn 1280 × 800 điểm ảnh cho "
                  "máy tính và 390 × 844 cho điện thoại; các tài khoản dùng trong thử nghiệm là tài khoản thử tạo riêng. "
                  "Một bước được coi là đạt khi kết quả thực tế đúng như kết quả mong đợi.")),
           X(T.chu_thich("Bảng", nhan_bang(), "Tổng hợp các kịch bản thử nghiệm")),
           bang_xml(["Kịch bản", "Nội dung", "Chức năng", "Số bước", "Kết quả"],
                    [("1", "Lập lịch bằng một câu qua trợ lý AI", "CN5, CN6, CN16", "4", "Đạt"),
                     ("2", "Lập lịch qua trang Khám phá 4 bước", "CN1–CN5", "5", "Đạt"),
                     ("3", "Chỉnh sửa lịch: đổi điểm, chỉnh bằng câu", "CN7, CN8", "4", "Đạt"),
                     ("4", "Ngân sách không đủ (trường hợp ngoại lệ)", "CN4, CN5", "3", "Đạt"),
                     ("5", "Hỏi đáp với trợ lý AI: thời tiết, giá trên web", "CN16", "2", "1 đạt, 1 đạt một phần"),
                     ("6", "Tài khoản, lưu lịch và sổ chi tiêu", "CN11, CN12", "4", "Đạt"),
                     ("7", "Quản trị: tổng quan, người dùng, địa điểm", "QT1, QT3", "3", "Đạt"),
                     ("8", "Giao diện trên điện thoại", "CN14", "1", "Đạt")],
                    [1000, 3900, 1500, 900, 1770], ["center", "left", "center", "center", "center"])]

    out += kich_ban(
        1, "Lập lịch bằng một câu qua trợ lý AI",
        "Kịch bản 1 kiểm tra luồng chính của ứng dụng: người dùng chưa đăng nhập kể chuyến đi bằng một câu ở trang chính "
        "và nhận lịch đầy đủ (CN5, CN6, CN16). Câu thử là “Đà Nẵng 3 ngày 2 người 6 triệu, thích biển và ẩm thực”; trợ lý "
        "AI dùng mô hình thật của Groq. Các bước và kết quả được ghi ở {B}.",
        [("Mở trang chính", "Có ô nhập, câu mẫu và lịch mẫu theo tháng",
          "Đạt: một ô nhập, 3 câu mẫu, 6 lịch mẫu của tháng 11 kèm đánh giá thời tiết tháng"),
         ("Gõ câu thử, bấm Gửi", "Trợ lý gọi công cụ lập lịch, tóm tắt kết quả và dẫn tới lịch",
          "Đạt: gọi công cụ lập lịch một lần; tóm tắt tổng chi phí ≈ 5,68 triệu đ, điểm nổi bật từng ngày, lưu ý mùa mưa "
          "bão tháng 12; có nút “Xem lịch đầy đủ”"),
         ("Xem phần đầu của lịch", "Hiểu đúng nơi đi, số ngày, số người, ngân sách; lịch không vượt ngân sách",
          "Đạt: hiểu đúng “Đà Nẵng – Hội An · 3 ngày 2 đêm · 2 người · 6.000.000 đ”; dự kiến chi 5.685.000 đ (95 %), giữ "
          "300.000 đ dự phòng; giảm ưu tiên bãi biển vì tháng 12 mưa bão và gợi ý nơi hợp tắm biển hơn"),
         ("Mở “Chi tiết chi phí”", "Từng khoản có cách tính, tổng khớp với lịch",
          "Đạt: lưu trú 1.600.000 đ, ăn uống 2.100.000 đ, vé 420.000 đ, di chuyển 1.565.000 đ, dự phòng 300.000 đ; biểu "
          "đồ theo ngày; dấu chân carbon 22 kg CO₂e")],
        [("kb1_1_trang_chinh", "Kịch bản 1 – bước 1: trang chính của ứng dụng",
          "Trang chính chỉ có một ô nhập, ba câu mẫu và các lịch mẫu của tháng hiện tại ({H})."),
         ("kb1_2_tro_ly_tra_loi", "Kịch bản 1 – bước 2: trợ lý AI trả lời và dẫn tới lịch",
          "Sau khi nhận câu, trợ lý gọi công cụ lập lịch một lần rồi tóm tắt chi phí, điểm nổi bật và lưu ý thời tiết; thẻ "
          "bên dưới dẫn tới lịch đầy đủ ({H})."),
         ("kb1_3_lich_trinh", "Kịch bản 1 – bước 3: cách hiểu câu và tổng quan lịch",
          "Phần đầu lịch cho biết ứng dụng đã hiểu câu thế nào, ngân sách đã dùng bao nhiêu và các cảnh báo khí hậu ({H})."),
         ("kb1_4_chi_phi", "Kịch bản 1 – bước 4: chi tiết chi phí của lịch",
          "Bảng chi phí ghi cách tính từng khoản, kèm biểu đồ theo ngày và dấu chân carbon của chuyến đi ({H}).")])

    out += kich_ban(
        2, "Lập lịch qua trang Khám phá",
        "Kịch bản 2 đi theo trang Khám phá 4 bước và không dùng mô hình ngôn ngữ bên ngoài (CN1–CN5). Người dùng chưa "
        "biết đi đâu, chỉ biết mình thích biển yên tĩnh ({B}).",
        [("Vào Khám phá, gõ “biển yên tĩnh, ít người, hải sản ngon”, bấm Tìm",
          "Các vùng hợp nghĩa câu, có lý do, có xét khí hậu tháng đi",
          "Đạt: 8 vùng, đứng đầu là Phú Quốc, Vũng Tàu, Côn Đảo, Hạ Long; mỗi thẻ nêu điểm khớp câu, số quán ăn và khí hậu "
          "tháng 11"),
         ("Bấm “Chọn nơi này” ở Phú Quốc", "Danh sách điểm gợi ý, mỗi điểm có lý do",
          "Đạt: hàng “Khớp với câu tìm” (Làng Chài Hàm Ninh, Bãi Dài, Chợ Đêm Dinh Cậu …), hàng “Được ghé nhiều nhất” "
          "(Dinh Cậu có trong 135 ngày tour …), hàng “Đi thêm nơi khác”"),
         ("Bấm “Chọn” ở Làng Chài Hàm Ninh và Dinh Cậu", "Hiện các điểm người đến đây thường ghé cùng",
          "Đạt: hàng “Vì bạn chọn Dinh Cậu” gồm Grand World, Chợ Đêm Dinh Cậu, Bãi Sao, Hòn Thơm, mỗi điểm ghi số lịch "
          "trình có cả hai điểm (19–24)"),
         ("Bấm “Tiếp tục”, giữ mặc định 3 ngày, 2 người, 8 triệu", "Ước tính chi phí trước khi lập lịch",
          "Đạt: ước tính riêng ở + ăn khoảng 4.400.000 đ; ghi rõ ngân sách chưa gồm vé máy bay / tàu tới nơi"),
         ("Bấm “Lập lịch trình · 8 triệu”", "Lịch từng ngày có giờ, bản đồ, chi phí; không vượt ngân sách",
          "Đạt: dự kiến chi 7.497.000 đ (94 %), giữ 400.000 đ dự phòng; dùng dự báo WeatherAPI cho 2/3 ngày; ngày 1 bắt "
          "đầu bằng Dinh Cậu")],
        [("kb2_1_tim_noi_di", "Kịch bản 2 – bước 1: tìm nơi đi bằng câu mô tả",
          "Câu mô tả được so khớp nghĩa với mô tả địa điểm (mô-đun 2); mỗi thẻ vùng nêu lý do khớp và khí hậu tháng đi "
          "({H})."),
         ("kb2_2a_goi_y_diem", "Kịch bản 2 – bước 2: gợi ý điểm muốn ghé ở Phú Quốc",
          "Sau khi chọn Phú Quốc, các điểm được chia thành hàng khớp câu tìm và hàng được ghé nhiều nhất, mỗi điểm ghi lý "
          "do ({H})."),
         ("kb2_2b_vi_ban_chon", "Kịch bản 2 – bước 3: hàng “Vì bạn chọn …” sau khi chọn điểm",
          "Mỗi lần chọn một điểm, ứng dụng thêm hàng các điểm thường được ghé cùng ngày, kèm số lịch trình có cả hai điểm "
          "({H})."),
         ("kb2_3_thong_tin", "Kịch bản 2 – bước 4: nhập thông tin chuyến đi",
          "Bước thông tin chuyến đi ước tính trước chi phí ở và ăn để người dùng chọn ngân sách hợp lý ({H})."),
         ("kb2_4_lich", "Kịch bản 2 – bước 5: lịch trình Phú Quốc 3 ngày",
          "Lịch hiển thị tổng chi phí so với ngân sách, dự báo thời tiết, các điểm theo giờ và bản đồ đường đi ({H}).")])

    out += kich_ban(
        3, "Chỉnh sửa lịch",
        "Kịch bản 3 kiểm tra việc chỉnh lịch sau khi lập (CN7, CN8). Lịch đầu vào là lịch Đà Nẵng – Hội An 3 ngày, 2 "
        "người, 6 triệu, bắt đầu 11/12/2026, được lập lại từ câu của kịch bản 1 bằng bộ hiểu câu của ứng dụng ({B}).",
        [("Bấm “⋯” ở điểm thứ hai của ngày 1 (Bán đảo Sơn Trà)", "Có các thao tác giữ, bỏ, đổi và đổi vị trí",
          "Đạt: Giữ điểm này, Bỏ điểm này, Đổi điểm khác, Lên trước 1 điểm, chuyển sang ngày khác"),
         ("Chọn “Đổi điểm khác”", "Điểm được thay bằng điểm khác hợp ngữ cảnh; giờ, đường đi, chi phí được tính lại",
          "Đạt: “Đã đổi Bán đảo Sơn Trà → Bảo tàng Điêu khắc Chăm (điểm du khách hay ghé tiếp)”; ngày 1 được sắp lại, "
          "đường đi thật 15,1 km; có nút Hoàn tác"),
         ("Mở “Chỉnh lịch & giải thích”, gõ “bỏ Hội quán Phúc Kiến, thêm Chùa Linh Ứng Bãi Bụt”, bấm “Xem app hiểu”",
          "Liệt kê từng thao tác hiểu được trước khi áp dụng",
          "Đạt: “Bỏ Hội quán Phúc Kiến (ngày 3)” và “Thêm Chùa Linh Ứng Bãi Bụt (Sơn Trà)”"),
         ("Bấm “Áp dụng”", "Lịch đổi đúng; nếu điểm thêm làm tăng chi phí thì báo rõ",
          "Đạt: Hội quán Phúc Kiến bị bỏ, Chùa Linh Ứng được xếp vào ngày 3; thông báo ghi đã dùng thêm tiền dự phòng (đi "
          "lại + vé khoảng 206.000 đ) và gợi ý cách đi rẻ hơn")],
        [("kb3_1_menu_diem", "Kịch bản 3 – bước 1: menu thao tác trên một điểm",
          "Menu “⋯” của mỗi điểm cho phép giữ, bỏ, đổi điểm, đổi thứ tự hoặc chuyển sang ngày khác ({H})."),
         ("kb3_2_sau_khi_doi", "Kịch bản 3 – bước 2: lịch sau khi đổi Bán đảo Sơn Trà",
          "Sau khi đổi, ngày 1 được sắp lại, bản đồ vẽ lại đường đi và thông báo nêu điểm thay thế ({H})."),
         ("kb3_3_chinh_bang_cau", "Kịch bản 3 – bước 3: xem ứng dụng hiểu câu chỉnh lịch",
          "Câu chỉnh lịch được tách thành từng thao tác để người dùng kiểm tra trước khi áp dụng ({H})."),
         ("kb3_4_sau_chinh", "Kịch bản 3 – bước 4: ngày 3 sau khi áp dụng chỉnh sửa",
          "Chùa Linh Ứng Bãi Bụt được xếp vào ngày 3 với giờ đến, giờ đi và quãng đường được tính lại ({H}).")])

    out += kich_ban(
        4, "Ngân sách không đủ",
        "Kịch bản 4 là trường hợp ngoại lệ: ngân sách quá thấp. Theo yêu cầu ở mục 3.1.1, lịch không bao giờ vượt ngân "
        "sách; khi không thể lập lịch, ứng dụng phải báo rõ lý do thay vì tạo một lịch sai. Kịch bản dùng tiếp chuyến Phú "
        "Quốc của kịch bản 2 ({B}).",
        [("Bấm “Sửa ngày / người / ngân sách”, nhập ngân sách 1,5 triệu", "Cảnh báo sớm trước khi lập lịch",
          "Đạt: ô ước tính chuyển sang màu cảnh báo, ghi ở + ăn khoảng 4.400.000 đ và ngân sách đang thấp hơn mức này"),
         ("Bấm “Lập lịch trình · 1,5 triệu”", "Không tạo lịch vượt ngân sách, nêu lý do",
          "Đạt: “Chưa lập được lịch trong ngân sách này – Ngân sách 1.500.000 đ không đủ cho chi phí cố định 4.400.000 đ "
          "(lưu trú + ăn uống) và dự phòng 75.000 đ”, kèm nút sửa"),
         ("Sửa ngân sách thành 5,5 triệu, lập lại", "Có lịch nằm trong ngân sách",
          "Đạt: dự kiến chi 5.118.000 đ (93 %), giữ 275.000 đ dự phòng; ngày 1 gồm các điểm miễn phí đi bộ được từ khách "
          "sạn")],
        [("kb4_1_ngan_sach_thap", "Kịch bản 4 – bước 1: cảnh báo sớm khi ngân sách thấp",
          "Ngay khi nhập ngân sách 1,5 triệu, ô ước tính chi phí chuyển sang màu cảnh báo ({H})."),
         ("kb4_2_ket_qua", "Kịch bản 4 – bước 2: thông báo không lập được lịch",
          "Ứng dụng không tạo lịch vượt ngân sách mà nêu chi phí cố định còn thiếu và nút sửa ngân sách ({H})."),
         ("kb4_3_ngan_sach_vua_du", "Kịch bản 4 – bước 3: lịch với ngân sách 5,5 triệu",
          "Với ngân sách vừa đủ, lịch ưu tiên các điểm miễn phí gần khách sạn và vẫn giữ tiền dự phòng ({H}).")])

    out += kich_ban(
        5, "Hỏi đáp với trợ lý AI",
        "Kịch bản 5 kiểm tra trợ lý AI ở vai trò hỏi đáp (CN16), với mô hình thật của Groq [75], dự báo của WeatherAPI "
        "[74] và công cụ tìm kiếm Tavily [82]. Mỗi câu chỉ gửi một lần để tiết kiệm hạn mức ({B}).",
        [("Hỏi “Thời tiết Đà Nẵng mấy ngày tới thế nào, có nên tắm biển không?”",
          "Gọi công cụ thời tiết, nêu số liệu có nguồn, trả lời về tắm biển trong các ngày tới",
          "Đạt một phần: gọi đúng công cụ thời tiết; thẻ 24 °C, mưa vừa, gió 15 km/h, nguồn WeatherAPI.com; khuyên chưa "
          "nên tắm biển. Tuy nhiên trợ lý chỉ nêu thời tiết hiện tại, chưa dùng dự báo các ngày tới"),
         ("Hỏi “Giá vé cáp treo Bà Nà Hills mới nhất hiện nay là bao nhiêu?”",
          "Tra giá trên web, ghi nguồn, nói rõ là chưa kiểm chứng",
          "Đạt: gọi công cụ tra giá trên web; nêu từ 500.000 đ đến hơn 1.000.000 đ tùy combo theo vn.trip.com; thẻ “Trên "
          "web” ghi “chưa kiểm chứng” và nhắc xem giá ở trang chính thức")],
        [("kb5_1_tro_ly", "Kịch bản 5 – bước 1: hỏi thời tiết",
          "Câu trả lời về thời tiết có thẻ số liệu và nguồn WeatherAPI.com, kèm hai câu hỏi gợi ý tiếp theo ({H})."),
         ("kb5_2_tro_ly", "Kịch bản 5 – bước 2: hỏi giá vé mới nhất trên web",
          "Với câu hỏi về giá mới nhất, trợ lý tra web và tách riêng phần “Trên web” có ghi chưa kiểm chứng ({H}).")])

    out += kich_ban(
        6, "Tài khoản, lưu lịch và sổ chi tiêu",
        "Kịch bản 6 kiểm tra tài khoản, lịch đã lưu và tiện ích chuyến đi (CN11, CN12). Người dùng đang xem lịch Đà Nẵng "
        "của kịch bản 3 thì đăng ký tài khoản ({B}).",
        [("Bấm “Đăng ký”, nhập email, tên hiển thị, mật khẩu hai lần, bấm “Tạo tài khoản”",
          "Tạo được tài khoản, có kiểm tra độ mạnh mật khẩu",
          "Đạt: yêu cầu mật khẩu ít nhất 8 ký tự, có cả chữ và số; tạo thành công, tên người dùng hiện ở góc phải"),
         ("Bấm “Lưu vào tài khoản”, đặt tên lịch, bấm “Lưu”", "Lịch đang xem được lưu vào tài khoản",
          "Đạt: lưu lịch “Đà Nẵng 3 ngày – biển và ẩm thực”"),
         ("Mở “Chuyến đi của tôi”", "Danh sách lịch đã lưu có tóm tắt và các thao tác",
          "Đạt: thẻ lịch ghi Đà Nẵng – Hội An, 3 ngày, 2 người, đi 11/12/2026, 5.867.000 đ / 6.000.000 đ; có nút Xem, "
          "Sửa tiếp, Đổi tên, Xóa và mục bật nhắc chuyến đi"),
         ("Bấm “Xem”, mở thẻ “Chi tiêu”, ghi nhanh “bún chả cá 2 người 120k” và “taxi ra sân bay 180k”",
          "Hiểu số tiền và hạng mục từ câu, cộng dồn, chia tiền trong nhóm",
          "Đạt: 2 khoản – ăn uống 120.000 đ, di chuyển 180.000 đ; đã chi 300.000 đ (5 % ngân sách); bảng chia tiền 2 "
          "người, mỗi người 150.000 đ")],
        [("kb6_1_dang_ky", "Kịch bản 6 – bước 1: đăng ký tài khoản",
          "Hộp đăng ký kiểm tra mật khẩu ngay khi nhập và ghi rõ dữ liệu nào được lưu theo tài khoản ({H})."),
         ("kb6_2_luu_lich", "Kịch bản 6 – bước 2: lưu lịch vào tài khoản",
          "Lịch đang xem được lưu với tên do người dùng đặt ({H})."),
         ("kb6_3_chuyen_di_cua_toi", "Kịch bản 6 – bước 3: trang Chuyến đi của tôi",
          "Trang Chuyến đi của tôi liệt kê các lịch đã lưu cùng chi phí, ngày đi và các thao tác ({H})."),
         ("kb6_4_chi_tieu", "Kịch bản 6 – bước 4: sổ chi tiêu của chuyến đi",
          "Hai câu ghi nhanh được tách thành hai khoản chi đúng hạng mục, so với dự kiến của lịch và chia đều cho nhóm "
          "({H}).")])

    out += kich_ban(
        7, "Quản trị",
        "Kịch bản 7 kiểm tra trang quản trị (QT1, QT3) bằng một tài khoản quản trị tạo riêng trong cơ sở dữ liệu tạm. "
        "Để không làm thay đổi danh mục địa điểm thật, kịch bản chỉ xem dữ liệu; các thao tác sửa đã được kiểm thử tự động "
        "ở mục 4.1.2 ({B}).",
        [("Đăng nhập bằng tài khoản quản trị, mở trang Quản trị", "Hiện số liệu tổng quan của hệ thống",
          "Đạt: 2 người dùng (1 quản trị), 1 lịch đã lưu, 2 khoản chi, 1.814 địa điểm trong danh mục 32 vùng; đủ các thẻ "
          "chức năng quản trị"),
         ("Mở thẻ “Người dùng”", "Danh sách người dùng với phân quyền, khóa, đặt lại mật khẩu",
          "Đạt: hiện người dùng thử và quản trị viên kèm vai trò, trạng thái, số lịch; quản trị viên không tự bỏ quyền hay "
          "tự khóa chính mình được"),
         ("Mở thẻ “Địa điểm”, chọn vùng Cao Bằng", "Danh sách địa điểm có giá, giờ mở cửa, nguồn và nút sửa",
          "Đạt: 14 địa điểm của Cao Bằng với giá vé, giờ mở cửa, thời lượng, trạng thái, độ tin cậy của nguồn và nút Sửa")],
        [("kb7_1_tong_quan", "Kịch bản 7 – bước 1: trang tổng quan quản trị",
          "Trang tổng quan gom số liệu tài khoản, tiện ích chuyến đi và chất lượng dữ liệu ({H})."),
         ("kb7_2_nguoi_dung", "Kịch bản 7 – bước 2: quản lý người dùng",
          "Thẻ Người dùng cho phép tìm kiếm, cấp quyền, khóa và đặt lại mật khẩu ({H})."),
         ("kb7_3_dia_diem", "Kịch bản 7 – bước 3: quản lý dữ liệu địa điểm",
          "Thẻ Địa điểm hiện dữ liệu từng vùng kèm nguồn và độ tin cậy để quản trị viên rà soát ({H}).")])

    out += kich_ban(
        8, "Giao diện trên điện thoại",
        "Kịch bản 8 mở ứng dụng trên khung nhìn điện thoại 390 × 844 điểm ảnh (CN14), dùng tiếp phiên đã đăng nhập của "
        "kịch bản 6 ({B}).",
        [("Mở trang chính rồi cuộn tới lịch", "Giao diện một cột, không tràn ngang, dùng được bằng chạm",
          "Đạt: trang không tràn ngang (kiểm tra tự động độ rộng trang); thẻ chuyến sắp tới “Sẵn sàng 1/3”, ô nhập và "
          "lịch hiển thị đầy đủ")],
        [("kb8_dien_thoai", "Kịch bản 8: trang chính (trái) và lịch (phải) trên điện thoại",
          "Trên điện thoại, giao diện tự chuyển về một cột; mỗi điểm trong lịch vẫn đủ giờ, giá vé và các nút thao tác "
          "({H}).", {"cao_toi_da_cm": 11.0})],
        sau="Kết quả chung: cả 26 bước đều chạy được trên ứng dụng thật; 25 bước cho kết quả đúng như mong đợi, 1 bước "
            "đạt một phần (kịch bản 5, bước 1: được hỏi về “mấy ngày tới” nhưng trợ lý chỉ nêu thời tiết hiện tại). Thử "
            "nghiệm cũng cho thấy kết quả của nút “Đổi” có thể khác giữa các lần chạy, vì gợi ý thay thế dùng cả các phản "
            "hồi trước đó trong phiên (mục 3.3.6), và câu trả lời của trợ lý phụ thuộc mô hình bên ngoài. Các kịch bản do "
            "tác giả thực hiện nên chỉ kiểm tra được chức năng; mức độ hữu ích với người dùng thật cần một thử nghiệm riêng "
            "(phần Kết luận).")
    return out


def main():
    global TH
    zin = zipfile.ZipFile(VAO)
    goc = etree.fromstring(zin.read("word/document.xml"))
    TH = T.Than(goc.find(q("w:body")))
    pw = tai_lieu_moi()
    # 1) bo muc 4.1.3 cu (giao dien) - noi dung thay bang muc kich ban
    n = TH.xoa_khoang(TH.tim("4.1.3. Giao diện ứng dụng", "Heading3"), TH.tim("4.1.4. Thử nghiệm trợ lý AI", "Heading3"))
    print("xoa", n, "phan tu cua muc 4.1.3 cu")
    # 2) sua cac cau lien quan
    thay(TH.tim("Chương này trình bày môi trường cài đặt"), "môi trường cài đặt, quy trình",
         "môi trường cài đặt, các kịch bản thử nghiệm ứng dụng, quy trình")
    thay(TH.tim("Mục này mô tả môi trường cài đặt và thực nghiệm"),
         "các bộ kiểm thử tự động, giao diện của ứng dụng đã xây dựng và kết quả", "các bộ kiểm thử tự động và kết quả")
    thay(TH.tim("Thử với mô hình thật (ít câu"), " (Hình 4.2)", "")
    p = TH.tim("Về mặt hệ thống, ứng dụng web đã hoàn chỉnh")
    thay(p, "giao diện trên trình duyệt) đều đạt.",
         "giao diện trên trình duyệt) đều đạt; 8 kịch bản thử nghiệm theo góc nhìn người dùng (mục 4.20) có 25/26 bước "
         "đạt như mong đợi, bước còn lại đạt một phần.")
    # 3) chen muc moi truoc 4.2
    h42 = TH.tim("4.2. Quy trình đánh giá chung", "Heading2")
    for e in noi_dung(pw):
        h42.addprevious(e)
    danh_so_tai_lieu()
    ban_do_muc, ban_do_nhan = T.danh_so(TH, {"4.1.3": "4.20"})
    print("muc doi so:", {k: v for k, v in ban_do_muc.items() if k != v and k.startswith("4")})
    print("so nhan moi:", sum(1 for (a, b), v in ban_do_nhan.items() if "N" in b))
    for c in T.canh_bao:
        print("CANH BAO:", c)
    # 4) ghi tep: them anh + quan he + kieu noi dung
    rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")
    them = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
                   f'image" Target="media/kb_{ten}"/>' for ten, rid in ANH_MOI)
    rels = rels.replace("</Relationships>", them + "</Relationships>")
    ct = zin.read("[Content_Types].xml").decode("utf-8")
    if 'Extension="jpg"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
    with zipfile.ZipFile(RA, "w", zipfile.ZIP_DEFLATED) as z:
        for it in zin.infolist():
            if it.filename.endswith("/"):
                continue
            if it.filename == "word/document.xml":
                z.writestr(it, etree.tostring(goc, xml_declaration=True, encoding="UTF-8", standalone=True))
            elif it.filename == "word/_rels/document.xml.rels":
                z.writestr(it, rels)
            elif it.filename == "[Content_Types].xml":
                z.writestr(it, ct)
            else:
                z.writestr(it, zin.read(it.filename))
        for ten, _ in ANH_MOI:
            z.write(os.path.join(D_ANH, ten), "word/media/kb_" + ten)
    print("anh:", len(ANH_MOI))


if __name__ == "__main__":
    main()

"""(1) Chi giu cong thuc nen (Chuong 1); cong thuc tu dat o Chuong 2-3 -> loi van. (2) Muc 4.2 chi giu 1 kich ban
(Kham pha 4 buoc). 27/11/2026. CHAY: python sua_31.py <vao.docx> <ra.docx>"""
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

q, X, chu_cua, kieu_cua, thay, dat_chu = T.q, T.X, T.chu_cua, T.kieu_cua, T.thay, T.dat_chu
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
TH = None
D_ANH = r"d:\DoAnTotNghiep\tripbuilder\bao_cao\hinh_chuong_4\kich_ban"
ANH_MOI = []


def co_cong_thuc(e):
    return e.find(f".//{{{M}}}oMath") is not None


def tim(dau, kieu=None, sau=None):
    return TH.tim(dau, kieu, sau)


def cong_thuc_so(so):
    """doan chua cong thuc danh so (so) - vd '1.6'."""
    for e in TH.ds():
        if e.tag == q("w:p") and co_cong_thuc(e) and chu_cua(e).strip().endswith(f"({so})"):
            return e
    raise ValueError(so)


def xoa(*ds):
    for e in ds:
        e.getparent().remove(e)


def sau_n(e, n):
    out = []
    for _ in range(n):
        e = e.getnext()
        out.append(e)
    return out


def nhan_ban(mau, chu):
    p = copy.deepcopy(mau)
    for c in list(p):
        if c.tag != q("w:pPr"):
            p.remove(c)
    dat_chu(p, chu)
    return p


# ====================================================================== 1) cong thuc
def sua_cong_thuc():
    # ---- 1.5.6: (1.6) -> loi
    p = tim("TF-IDF và bi-encoder có điểm mạnh bổ sung cho nhau")
    f = cong_thuc_so("1.6")
    xoa(*sau_n(f, 4), f)                      # "Trong đó:" + 3 gach dau dong
    dat_chu(p, "TF-IDF và bi-encoder có điểm mạnh bổ sung cho nhau: TF-IDF khớp chính xác tên riêng, từ hiếm (“Sơn "
               "Đoòng”, “cáp treo”), còn bi-encoder hiểu được cách diễn đạt khác nhau của cùng một ý. Vì thang điểm của hai "
               "phương pháp khác nhau, điểm cosine của mỗi phương pháp được chuẩn hóa z-score (trừ trung bình, chia độ lệch "
               "chuẩn) trên các ứng viên của cùng truy vấn, rồi cộng lại theo trọng số: thành phần ngữ nghĩa nhân α, thành "
               "phần TF-IDF nhân (1 − α). Trọng số α ∈ [0, 1] được chọn trên tập phát triển, không dùng tập kiểm tra.")
    # ---- 1.6: truong hop mot doi tuong dung -> loi
    p = tim("Khi mỗi truy vấn chỉ có một đối tượng đúng")
    dat_chu(p, "Khi mỗi truy vấn chỉ có một đối tượng đúng, NDCG@k chỉ phụ thuộc vị trí của đối tượng đó: đứng đầu được 1, "
               "càng xuống thấp điểm càng giảm theo logarit, và bằng 0 nếu nằm ngoài k vị trí đầu.")
    # ---- 1.7.2: (1.11) -> loi
    p = tim("Một cách phát biểu tương đương là bài toán định tuyến có thu thưởng")
    f = cong_thuc_so("1.11")
    xoa(*sau_n(f, 3), f)                      # cong thuc + "Trong đó:" + 2 gach dau dong
    dat_chu(p, "Một cách phát biểu tương đương là bài toán định tuyến có thu thưởng (prize-collecting) [52], [53]: mọi điểm "
               "đều có thể bị bỏ qua nhưng phải chịu một khoản phạt bằng giá trị của điểm đó; mục tiêu là cực tiểu tổng chi "
               "phí đi lại (tiền, quãng đường hoặc các khoản phạt mềm trên mỗi chặng) cộng tổng phạt của các điểm bị bỏ. "
               "Điểm người dùng bắt buộc đi được gán phạt rất lớn nên luôn được giữ.")
    p2 = p.getnext()
    du = chu_cua(p2)
    i = du.index("Dạng này khớp")
    dat_chu(p2, "Vì tổng phạt bằng tổng giá trị của mọi điểm (một hằng số) trừ đi giá trị của các điểm được chọn, cực tiểu "
                "biểu thức này tương đương cực đại tổng thưởng của các điểm được chọn trừ chi phí đi lại. " + du[i:])
    # ---- 2.4.2: (2.1), (2.2) -> loi
    p = tim("Mỗi cặp (tình huống, ứng viên j) được mô tả bằng 33 đặc trưng")
    f = cong_thuc_so("2.1")
    xoa(*sau_n(f, 7), f)                      # (2.2) + "Trong đó:" + 5 gach dau dong
    dat_chu(p, "Mỗi cặp (tình huống, ứng viên j) được mô tả bằng 33 đặc trưng chia thành 7 nhóm (Bảng 2.9). Hai đặc trưng "
               "hành vi tập thể quan trọng nhất là xác suất chuyển và mức đi cùng. Xác suất chuyển chuyen(j) là số lần j "
               "được ghé ngay sau điểm vừa ghé trong tập A, chia cho tổng số lần chuyển từ điểm đó sang mọi ứng viên cùng "
               "vùng – tức xác suất chuyển tiếp kiểu chuỗi Markov [27]. Mức đi cùng cung_chuyen(j) là trung bình, trên mọi "
               "điểm đã ghé trong phiên, của xác suất j nằm trong cùng một hành trình với điểm đó; đây là phần “thích nghi "
               "theo phiên”: mỗi điểm người dùng chọn thêm đều làm thay đổi gợi ý.")
    for tr in TH.body.iter(q("w:tr")):
        t = chu_cua(tr)
        for tc in tr.iter(q("w:tc")):
            for pp in tc.findall(q("w:p")):
                thay(pp, "Xác suất (2.1) và", "Xác suất chuyển tiếp và", bat_buoc=False)
                thay(pp, " đã ghé (2.2)", " đã ghé", bat_buoc=False)
        _ = t
    # ---- 2.6.1: (2.3) -> loi
    p = tim("Trước khi giải, mỗi ứng viên v trong vùng nhận một điểm thưởng")
    f = cong_thuc_so("2.3")
    cu = sau_n(f, 9)                          # "Trong đó:" + 7 gach dau dong + doan "Khi người dùng nhập câu mô tả"
    mau_gach = cu[1]
    assert chu_cua(cu[-1]).startswith("Khi người dùng nhập câu mô tả"), chu_cua(cu[-1])[:40]
    dat_chu(p, "Trước khi giải, mỗi ứng viên trong vùng nhận một điểm thưởng – đại lượng bộ tối ưu cố gắng thu được nhiều "
               "nhất. Điểm gốc trộn đều điểm của mô hình gợi ý (mô-đun 1, điểm LightGBM chuẩn hóa về [0, 1] trong vùng) với "
               "mức nổi tiếng (giá trị lớn hơn giữa log số tour và log số người chụp ảnh tại điểm, đã chuẩn hóa), và được "
               "chặn dưới ở 0,05 để mọi ứng viên đều có điểm dương. Điểm gốc sau đó được nhân với các hệ số:")
    moi = [nhan_ban(mau_gach, x) for x in (
        "hệ số giảm cho điểm chưa từng có trong tour hoặc chưa có ai ghé (tránh xếp điểm “lấp chỗ”);",
        "hệ số theo thời gian tham quan – căn bậc hai của số giờ tham quan, số mũ 0,5 chọn trên tập B để một điểm lớn tốn "
        "nhiều thời gian không thua nhiều điểm nhỏ;",
        "hệ số mùa mưa bão hoặc dự báo mưa (điểm ngoài trời giảm, bảo tàng tăng);",
        "hệ số sở thích nhóm địa điểm (0,2 / 1 / 2,5 ứng với không thích / bình thường / rất thích) và hệ số cá nhân hóa "
        "trong phiên (mục 3.3.6).")]
    moi.append(nhan_ban(p, "Ở ngày đầu, điểm LightGBM là trung bình có trọng số khi xuất phát từ 10 điểm phổ biến nhất; các "
                           "ngày sau có thêm các điểm của những ngày trước làm ngữ cảnh. Khi người dùng nhập câu mô tả, điểm "
                           "khớp câu của mô-đun 2 (đã chuẩn hóa) được trộn đều với điểm thưởng trên."))
    xoa(*cu, f)
    vt = p
    for e in moi:
        vt.addnext(e)
        vt = e
    # ---- 2.6.2: (2.4) -> loi
    p = tim("Mỗi ngày là một bài toán định tuyến một xe")
    f = cong_thuc_so("2.4")
    g = sau_n(f, 5)                           # "Trong đó:" + 4 gach dau dong
    xoa(g[0], f)
    dat_chu(p, "Mỗi ngày là một bài toán định tuyến một xe: xe xuất phát từ khách sạn (hoặc sân bay, ga ngày đến), đi qua "
               "một tập con ứng viên và kết thúc ở khách sạn (hoặc điểm về ngày cuối). Theo dạng có thu thưởng ở mục 1.7.2, "
               "mỗi điểm bị bỏ chịu một khoản phạt tỉ lệ với điểm thưởng của nó, quy về thang 10⁶ cho điểm tốt nhất trong "
               "ngày (điểm bắt buộc: 10⁹). Hàm mục tiêu cần cực tiểu là tổng phạt của các điểm bị bỏ cộng chi phí của các "
               "chặng được đi, trong đó chi phí mỗi chặng gồm:")
    for e, chu in zip(g[1:], (
            "chi phí thật của chặng, tính bằng nghìn đồng (taxi hoặc tàu ra đảo, cộng vé tại điểm đến);",
            "một khoản phạt nhỏ theo km đường bộ (ma trận OSRM, hệ số 0,003 trên thang 10⁶), chủ yếu để sắp thứ tự tránh "
            "đi zic-zắc;",
            "một khoản phạt khi ghép hai điểm hiếm khi đi chung một ngày (hệ số 0,3, càng lớn khi tần suất hai điểm được đi "
            "cùng ngày trong tour thật và ảnh YFCC càng thấp);",
            "các phạt mềm: vượt số điểm mong muốn (mỗi điểm thêm 0,5 · 10⁶, tối đa 2 điểm) và vượt trần km/ngày học từ "
            "tour thật (P90 của ngày tour cùng vùng; mỗi km vượt 0,01 · 10⁶).")):
        dat_chu(e, chu)
    # ---- 2.6.4: lambda_km trong cau -> loi
    p = tim("Gom cụm theo ngày – k-means")
    for m in list(p.iter(f"{{{M}}}oMath")):
        m.getparent().remove(m)
    t = re.sub(r"\(\s*=\s*0,01\)", "(hệ số phạt km 0,01)", chu_cua(p))
    assert "hệ số phạt km 0,01" in t, t[-300:]
    dat_chu(p, t)
    # ---- 3.3.6: (3.1) -> loi
    p = tim("Module ca_nhan_hoa.py học sở thích ngay trong phiên")
    f = cong_thuc_so("3.1")
    xoa(*sau_n(f, 6), f)                      # "Trong đó:" + 5 gach dau dong
    dat_chu(p, "Module ca_nhan_hoa.py học sở thích ngay trong phiên từ phản hồi của chính người dùng: Thích (+1), Không thích "
               "(−1), Đổi (−0,5), Chốt lịch (+0,3 mỗi điểm). Vectơ sở thích được cập nhật theo phương pháp Rocchio [79] "
               "trong không gian vectơ e5 của địa điểm (đã trừ vectơ trung bình của vùng để phản ánh loại địa điểm thay vì "
               "vùng). Mức ưa thích từng nhóm địa điểm là trung bình hậu nghiệm của phân phối Beta, khởi đầu từ Beta(2, 2) "
               "rồi cộng dần số lần thích và số lần chê. Hệ số cá nhân hóa của một địa điểm tăng theo hàm mũ của độ giống "
               "cosine giữa vectơ địa điểm và vectơ sở thích, nhân thêm theo mức ưa thích nhóm của địa điểm so với mức trung "
               "lập, rồi được chặn trong khoảng từ 1/5 đến 5 lần để một vài phản hồi không lấn át mô hình chung. Các tham số "
               "được chọn trên tập người dùng mô phỏng dùng để phát triển.")
    # ---- tham chieu cong thuc trong van ban
    thay(tim("b) Lọc cộng tác (collaborative filtering)"), " ở công thức (2.1)", " (mục 2.4.2)")
    thay(tim("Kết hợp: điểm của mỗi nhánh được chuẩn hóa z-score"), "theo công thức (1.6)", "như ở mục 1.5.6")
    thay(tim("Điểm cuối cùng của một địa điểm d với câu q được tính theo công thức (1.6)"), "theo công thức (1.6)",
         "theo cách kết hợp ở mục 1.5.6")
    thay(tim("Nếu phần còn lại âm, hệ thống báo không khả thi"), " theo công thức (2.3) ở mục 2.6.1", " (mục 2.6.1)")
    # ---- danh so lai cong thuc con lai: (1.7)..(1.10) -> (1.6)..(1.9)
    for a, b in (("1.7", "1.6"), ("1.8", "1.7"), ("1.9", "1.8"), ("1.10", "1.9")):
        thay(cong_thuc_so(a), f"({a})", f"({b})")
    con = [chu_cua(e).strip()[-6:] for e in TH.ds() if e.tag == q("w:p") and co_cong_thuc(e)]
    print("doan co cong thuc con lai:", len(con), con)


# ====================================================================== 2) muc 4.2: 1 kich ban
def hinh(ten, rong_cm=15.0, cao_toi_da_cm=9.0):
    w, h = Image.open(os.path.join(D_ANH, ten + ".jpg")).size
    rong = rong_cm * min(1.0, w / 1600)
    cao = rong * h / w
    if cao > cao_toi_da_cm:
        rong, cao = rong * cao_toi_da_cm / cao, cao_toi_da_cm
    cx, cy = int(rong * 360000), int(cao * 360000)
    rid = f"rIdKC{len(ANH_MOI) + 1:02d}"
    ANH_MOI.append((ten + ".jpg", rid))
    did = 9100 + len(ANH_MOI)
    return etree.fromstring(
        f'<w:p xmlns:w="{T.W}" xmlns:r="{T.NS["r"]}" '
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


def bang_xml(dau, dong, rong, canh):
    s = T.bang(dau, dong, rong, canh=canh, sz=None)
    s = s.replace('w:before="30" w:after="30" w:line="252"', 'w:before="40" w:after="40" w:line="264"')
    s = s.replace('<w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/>',
                  '<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/>')
    return X(s)


def sua_kich_ban():
    h = tim("4.2. Thử nghiệm ứng dụng theo kịch bản", "Heading2")
    het = tim("4.3. Quy trình đánh giá chung", "Heading2")
    pw = re.search(r"Playwright \[(\d+)\]", chu_cua(h.getnext().getnext())).group(1)
    print("xoa", TH.xoa_khoang(h, het), "phan tu cua muc 4.2 cu")
    buoc = [
        ("Vào Khám phá, gõ “biển yên tĩnh, ít người, hải sản ngon”, bấm Tìm",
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
         "đầu bằng Dinh Cậu")]
    hinh_ds = [
        ("kb2_1_tim_noi_di", "Kịch bản thử nghiệm – bước 1: tìm nơi đi bằng câu mô tả",
         "Ở bước 1, câu mô tả được so khớp nghĩa với mô tả địa điểm (mô-đun 2); mỗi thẻ vùng nêu lý do khớp và khí hậu "
         "tháng đi (Hình 4.N1)."),
        ("kb2_2a_goi_y_diem", "Kịch bản thử nghiệm – bước 2: gợi ý điểm muốn ghé ở Phú Quốc",
         "Sau khi chọn Phú Quốc, các điểm được chia thành hàng khớp câu tìm và hàng được ghé nhiều nhất, mỗi điểm ghi lý "
         "do (Hình 4.N2)."),
        ("kb2_2b_vi_ban_chon", "Kịch bản thử nghiệm – bước 3: hàng “Vì bạn chọn …” sau khi chọn điểm",
         "Mỗi lần chọn một điểm, ứng dụng thêm hàng các điểm thường được ghé cùng ngày, kèm số lịch trình có cả hai điểm "
         "(Hình 4.N3)."),
        ("kb2_3_thong_tin", "Kịch bản thử nghiệm – bước 4: nhập thông tin chuyến đi",
         "Bước thông tin chuyến đi ước tính trước chi phí ở và ăn để người dùng chọn ngân sách hợp lý (Hình 4.N4)."),
        ("kb2_4_lich", "Kịch bản thử nghiệm – bước 5: lịch trình Phú Quốc 3 ngày",
         "Lịch cuối cùng hiển thị tổng chi phí so với ngân sách, dự báo thời tiết, các điểm theo giờ và bản đồ đường đi "
         "(Hình 4.N5).")]
    out = [X(T.h_("4.2. Kịch bản thử nghiệm ứng dụng", 2)),
           X(T.p_("Các bộ kiểm thử ở mục 4.1.2 kiểm tra từng chức năng một cách tự động. Mục này kiểm tra ứng dụng theo góc "
                  "nhìn người dùng qua một kịch bản đầy đủ: lập lịch ở trang Khám phá 4 bước (CN1–CN5 của Bảng 3.1). Kịch "
                  "bản này được chọn vì đây là luồng sử dụng dài nhất và là luồng chính của ứng dụng: nó đi qua cả hai "
                  "mô-đun AI của đồ án – so khớp câu với địa điểm khi tìm nơi đi (mô-đun 2), gợi ý điểm theo hành vi của du "
                  "khách trước khi chọn điểm muốn ghé (mô-đun 1) – rồi đến bộ tối ưu lịch trình, và không phụ thuộc mô hình "
                  "ngôn ngữ bên ngoài.")),
           X(T.p_("Thử nghiệm được thực hiện ngày 27/11/2026 trên ứng dụng web đầy đủ (máy chủ FastAPI và giao diện React "
                  "đã build) chạy trên máy ở Bảng 4.1, với cơ sở dữ liệu tạm không chứa dữ liệu người dùng thật; máy chủ "
                  f"e5, OSRM [66] và WeatherAPI [74] đều là dịch vụ thật. Thao tác được thực hiện trên trình duyệt Microsoft "
                  f"Edge điều khiển bằng Playwright [{pw}], khung nhìn 1280 × 800 điểm ảnh, và giao diện được chụp lại sau "
                  "từng bước. Người dùng chưa đăng nhập, chưa biết đi đâu, chỉ biết mình thích biển yên tĩnh. Một bước được "
                  "coi là đạt khi kết quả thực tế đúng như kết quả mong đợi (Bảng 4.N1).")),
           X(T.chu_thich("Bảng", "4.N1", "Các bước và kết quả của kịch bản thử nghiệm")),
           bang_xml(["Bước", "Thao tác của người dùng", "Kết quả mong đợi", "Kết quả thực tế"],
                    [(str(i + 1), a, b, c) for i, (a, b, c) in enumerate(buoc)], [700, 2450, 2650, 3270],
                    ["center", "left", "left", "left"])]
    for k, (ten, ct, dan) in enumerate(hinh_ds, 1):
        out += [X(T.p_(dan, truoc=120)), hinh(ten), X(T.chu_thich("Hình", f"4.N{k}", ct))]
    out.append(X(T.p_(
        "Cả 5 bước đều đạt. Kịch bản cho thấy các thành phần AI phối hợp đúng trong một luồng sử dụng thật: câu mô tả tự do "
        "được hiểu thành danh sách vùng phù hợp, gợi ý điểm thay đổi theo từng lựa chọn của người dùng, ngân sách được ước "
        "tính trước và lịch cuối cùng không vượt ngân sách. Các chức năng khác (lập lịch bằng một câu, chỉnh lịch, trợ lý "
        "AI, tài khoản, quản trị, giao diện điện thoại) được kiểm tra bằng các bộ kiểm thử tự động ở mục 4.1.2 và phần thử "
        "nghiệm trợ lý AI ở mục 4.1.3. Kịch bản do tác giả thực hiện nên chỉ kiểm tra được chức năng; mức độ hữu ích với "
        "người dùng thật cần một thử nghiệm riêng (phần Kết luận).")))
    for e in out:
        het.addprevious(e)
    thay(tim("Chương này trình bày môi trường cài đặt"), "các kịch bản thử nghiệm ứng dụng", "một kịch bản thử nghiệm ứng dụng")
    thay(tim("Về mặt hệ thống, ứng dụng web đã hoàn chỉnh"),
         "8 kịch bản thử nghiệm theo góc nhìn người dùng (mục 4.2) có 25/26 bước đạt như mong đợi, bước còn lại đạt một "
         "phần.", "kịch bản thử nghiệm lập lịch qua trang Khám phá (mục 4.2) đạt cả 5 bước.")


def main():
    global TH
    zin = zipfile.ZipFile(VAO)
    goc = etree.fromstring(zin.read("word/document.xml"))
    TH = T.Than(goc.find(q("w:body")))
    sua_cong_thuc()
    sua_kich_ban()
    doan_tl = [e for e in TH.ds() if kieu_cua(e) == "Tailieuthamkhao"]
    T.lien_ket_trich_dan(TH, {i: i for i in range(1, 120)}, set(doan_tl))
    ban_do_muc, ban_do_nhan = T.danh_so(TH, {})
    print("muc doi so:", {k: v for k, v in ban_do_muc.items() if k != v})
    for c in T.canh_bao:
        print("CANH BAO:", c)
    rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")
    rels = rels.replace("</Relationships>", "".join(
        f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
        f'Target="media/kc_{ten}"/>' for ten, rid in ANH_MOI) + "</Relationships>")
    ct = zin.read("[Content_Types].xml").decode("utf-8")
    if 'Extension="jpg"' not in ct and 'Extension="jpeg"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
    elif 'Extension="jpg"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="jpg" ContentType="image/jpeg"/><Default ', 1)
    with zipfile.ZipFile(RA, "w", zipfile.ZIP_DEFLATED) as z:
        for it in zin.infolist():
            if it.filename.endswith("/"):
                continue
            du = {"word/document.xml": lambda: etree.tostring(goc, xml_declaration=True, encoding="UTF-8", standalone=True),
                  "word/_rels/document.xml.rels": lambda: rels, "[Content_Types].xml": lambda: ct}
            z.writestr(it, du[it.filename]() if it.filename in du else zin.read(it.filename))
        for ten, _ in ANH_MOI:
            z.write(os.path.join(D_ANH, ten), "word/media/kc_" + ten)


if __name__ == "__main__":
    main()

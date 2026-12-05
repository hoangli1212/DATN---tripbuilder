# -*- coding: utf-8 -*-
"""
TAO FILE WORD "CHUONG 1: CO SO LY THUYET" cho do an (bo cuc theo mau do an cua khoa: 1.1 AI, 1.2 linh vuc ung dung,
1.3 mo hinh, 1.4 tong quan phuong phap, ... ket luan). Dung lai bo dung OOXML cua tao_bao_cao_word.py.
Hinh: bao_cao/hinh_chuong_1/ (ve_hinh_chuong_1.py).
Trich dan [n] theo danh muc chung bao_cao/tai_lieu_tham_khao.py (IEEE, so theo thu tu xuat hien).
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_chuong_1.py  -> bao_cao/Chuong_1_Co_so_ly_thuyet.docx
"""
import os
import re
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tao_bao_cao_word as W  # noqa: E402

W.HINH = os.path.join(W.HERE, "bao_cao", "hinh_chuong_1")
RA = os.path.join(W.HERE, "bao_cao", "Chuong_1_Co_so_ly_thuyet.docx")


# Dinh dang bao cao khoa hoc (theo quy cach trinh bay do an / luan van pho bien): A4, le trai 3 cm, phai 2 cm, tren /
# duoi 2 cm; Times New Roman 13, gian dong 1,5, can deu hai ben, thut dau dong 1 cm; tieu de chu den (khong to mau);
# chuong: "CHƯƠNG n" + ten chuong in hoa, can giua, 14 dam; muc cap 2 dam, cap 3 dam nghieng; chu thich 12, can giua,
# "Bảng n.m." o TREN bang, "Hình n.m." o DUOI hinh; cong thuc danh so (n.m) can phai.
STYLES_KH = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="26"/><w:szCs w:val="26"/><w:lang w:val="vi-VN"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:before="0" w:after="120" w:line="360" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="0" w:after="360"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:caps/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="120"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="160" w:after="80"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:b/><w:i/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:spacing w:before="60" w:after="160" w:line="276" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>
<w:rPr><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="720"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TaiLieu"><w:name w:val="Tai lieu tham khao"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:after="80" w:line="300" w:lineRule="auto"/><w:ind w:left="567" w:hanging="567"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/>
<w:pPr><w:jc w:val="center"/><w:spacing w:after="160"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="60"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="40"/><w:ind w:left="400"/></w:pPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>
<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>'''

_NGHIENG_1_SAO = re.compile(r"(?<![\w*])\*(?=[^\s*\d])([^*\n]+?)(?<=[^\s*])\*(?![\w*])")   # *chu* -> nghieng (khong bat "0,03*")


class Chuong(W.TaiLieu):
    """Danh so hinh / bang / cong thuc theo chuong (Hình 1.1, Bảng 1.1, (1.1)) va dinh dang bao cao khoa hoc (STYLES_KH)."""

    def __init__(self, so_chuong):
        super().__init__()
        self.c, self.so_ct = so_chuong, 0

    # ------------------------------------------------------------ chu: **dam**, __nghieng__ / *nghieng*, `ma`
    def _runs(self, noi_dung, **kw):
        if isinstance(noi_dung, list):
            return super()._runs(noi_dung, **kw)
        noi_dung = _NGHIENG_1_SAO.sub(r"__\1__", noi_dung)
        dam, ma, ng, buf, out, i = kw.pop("dam", False), False, kw.pop("nghieng", False), "", [], 0
        while i < len(noi_dung):
            tok = "**" if noi_dung.startswith("**", i) else "__" if noi_dung.startswith("__", i) else \
                  "`" if noi_dung[i] == "`" else None
            if tok:
                if buf:
                    out.append(self._run(buf, dam=dam, nghieng=ng, ma=ma, **kw))
                buf = ""
                dam, ng, ma = (not dam if tok == "**" else dam), (not ng if tok == "__" else ng), (not ma if tok == "`" else ma)
                i += len(tok)
                continue
            buf += noi_dung[i]
            i += 1
        if buf:
            out.append(self._run(buf, dam=dam, nghieng=ng, ma=ma, **kw))
        return "".join(out)

    @staticmethod
    def _nhan_manh(s):
        """Van ban khoa hoc: chi giu DAM cho nhan dau doan ("**a) ...**"); nhan manh giua cau -> nghieng."""
        if not isinstance(s, str):
            return s
        dau = ""
        if s.startswith("**") and "**" in s[2:]:
            j = s.index("**", 2) + 2
            dau, s = s[:j], s[j:]
        return dau + s.replace("**", "__")

    def doan(self, noi_dung, kieu=None, canh=None, sau=None, truoc=None, thut=None, **kw):
        """Doan than bai (khong kieu, khong canh rieng): can deu, thut dau dong 1 cm."""
        if thut is None:
            thut = kieu is None and canh is None and isinstance(noi_dung, str) and noi_dung.strip() != "" \
                   and not noi_dung.startswith("Trong đó")
        if kieu is None:
            noi_dung = self._nhan_manh(noi_dung)
        pp = (f'<w:pStyle w:val="{kieu}"/>' if kieu else "") + \
             (f'<w:spacing w:before="{truoc or 0}" w:after="{sau if sau is not None else 120}"/>'
              if sau is not None or truoc else "") + \
             ('<w:ind w:firstLine="567"/>' if thut else "") + (f'<w:jc w:val="{canh}"/>' if canh else "")
        self.than.append(f'<w:p>{f"<w:pPr>{pp}</w:pPr>" if pp else ""}{self._runs(noi_dung, **kw)}</w:p>')

    def tieu_de_chuong(self, ten):
        """Tieu de chuong 1 dong "CHƯƠNG n. Ten chuong" (theo chinh sua cua tac gia trong Word 13/11/2026)."""
        self.than.append(f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr>{self._run(f"CHƯƠNG {self.c}. ")}'
                         f'{self._run(ten)}</w:p>')

    def gach(self, ds, cap=0):
        for x in ds:
            self.than.append(f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="{cap}"/>'
                             f'<w:numId w:val="1"/></w:numPr><w:spacing w:after="60"/><w:jc w:val="both"/></w:pPr>'
                             f'{self._runs(self._nhan_manh(x))}</w:p>')

    def bang(self, dong, rong_cm, tieu_de=None, so_canh_phai=()):
        if tieu_de:                                              # chu thich bang: o TREN bang, can giua
            self.so_bang += 1
            self.doan([(f"Bảng {self.c}.{self.so_bang}. ", {"dam": True}), (tieu_de.replace("`", ""), {})],
                      kieu="Caption")
            self.than[-1] = self.than[-1].replace('<w:pStyle w:val="Caption"/>',
                                                  '<w:pStyle w:val="Caption"/><w:keepNext/>', 1)
        super().bang(dong, rong_cm, None, so_canh_phai)
        i = max(k for k, x in enumerate(self.than) if x.startswith("<w:tbl>"))
        self.than[i] = self.than[i].replace('<w:spacing w:before="40" w:after="40"/>',
                                            '<w:spacing w:before="40" w:after="40" w:line="264" w:lineRule="auto"/>')

    def hinh(self, ten_file, chu_thich, rong_cm=W.NOI_DUNG_CM):   # chu thich hinh: o DUOI hinh, can giua
        super().hinh(ten_file, chu_thich, rong_cm)
        self.than[-1] = self.than[-1].replace(f">Hình {self.so_hinh}. <", f">Hình {self.c}.{self.so_hinh}. <")

    def cong_thuc(self, omml):
        """Phuong trinh Word that (OMML, dung bang cac ham r/tx/F/SUB/... ben duoi) o giua, so (c.n) can phai bang tab."""
        self.so_ct += 1
        self.than.append(
            '<w:p><w:pPr><w:keepNext/><w:tabs><w:tab w:val="center" w:pos="4536"/><w:tab w:val="right" w:pos="9071"/>'
            '</w:tabs><w:spacing w:before="80" w:after="120"/><w:jc w:val="left"/></w:pPr>'
            f'<w:r><w:tab/></w:r><m:oMath>{omml}</m:oMath>'
            f'<w:r><w:tab/></w:r><w:r><w:t>({self.c}.{self.so_ct})</w:t></w:r></w:p>')
        return f"({self.c}.{self.so_ct})"

    def trong_do(self, ds):
        self.doan("Trong đó:", sau=40)
        self.gach(ds)

    def luu(self, duong):
        # "r_q" trong van ban (khong co ky tu Unicode q chi so duoi) -> run chi so duoi that
        def cs(a, b):
            return (f'{a}</w:t></w:r><w:r><w:rPr><w:vertAlign w:val="subscript"/></w:rPr><w:t>{b}</w:t></w:r>'
                    '<w:r><w:t xml:space="preserve">')
        self.than = [x.replace("r_q", cs("r", "q")).replace("d_N", cs("d", "N")) if "<m:oMath>" not in x else x
                     for x in self.than]
        # dau tru trong CONG THUC: "-" nhu ban tac gia da sua trong Word (chu thuong giu "−")
        self.than = [re.sub(r"(<m:t[^>]*>)([^<]*)", lambda m: m.group(1) + m.group(2).replace("−", "-"), x)
                     if "<m:oMath>" in x else x for x in self.than]
        super().luu(duong)
        tam = duong + ".tam"                                     # them namespace m: (OMML) vao goc document.xml
        with W.zipfile.ZipFile(duong) as zi, W.zipfile.ZipFile(tam, "w", W.zipfile.ZIP_DEFLATED) as zo:
            for it in zi.infolist():
                du = zi.read(it.filename)
                if it.filename == "word/styles.xml":
                    du = STYLES_KH.encode("utf-8")
                if it.filename == "word/document.xml":
                    du = du.replace(b"<w:document ", b'<w:document xmlns:m="http://schemas.openxmlformats.org/'
                                                     b'officeDocument/2006/math" ', 1)
                zo.writestr(it, du)
        os.replace(tam, duong)


# ---------------------------------------------------------------- dung OMML (phuong trinh Word) bang ham nho
def r(s):                                                     # ky hieu toan (chu nghieng mac dinh)
    return f'<m:r><m:t xml:space="preserve">{escape(s)}</m:t></m:r>'


def tx(s):                                                    # chu dung (ten ham, chu tieng Viet)
    return f'<m:r><m:rPr><m:sty m:val="p"/></m:rPr><m:t xml:space="preserve">{escape(s)}</m:t></m:r>'


def F(tu, mau):
    return f"<m:f><m:num>{tu}</m:num><m:den>{mau}</m:den></m:f>"


def SUB(co_so, duoi):
    return f"<m:sSub><m:e>{co_so}</m:e><m:sub>{duoi}</m:sub></m:sSub>"


def SUP(co_so, tren):
    return f"<m:sSup><m:e>{co_so}</m:e><m:sup>{tren}</m:sup></m:sSup>"


def SS(co_so, duoi, tren):
    return f"<m:sSubSup><m:e>{co_so}</m:e><m:sub>{duoi}</m:sub><m:sup>{tren}</m:sup></m:sSubSup>"


def SUM(duoi, tren, than):
    an = "" if tren else '<m:supHide m:val="1"/>'
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{an}</m:naryPr>'
            f"<m:sub>{duoi}</m:sub><m:sup>{tren or ''}</m:sup><m:e>{than}</m:e></m:nary>")


def RAD(x):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{x}</m:e></m:rad>'


def D(x, mo="(", dong=")"):
    pr = "" if (mo, dong) == ("(", ")") else f'<m:dPr><m:begChr m:val="{mo}"/><m:endChr m:val="{dong}"/></m:dPr>'
    return f"<m:d>{pr}<m:e>{x}</m:e></m:d>"


def HAT(x):
    return f'<m:acc><m:accPr><m:chr m:val="&#770;"/></m:accPr><m:e>{x}</m:e></m:acc>'


def s_(a, b):                                                 # a_b voi a, b la ky hieu
    return SUB(r(a), r(b))


def noi_dung(t):
    t.tieu_de_chuong("Cơ sở lý thuyết")
    t.doan("Chương này trình bày nền tảng lý thuyết của đề tài: trí tuệ nhân tạo và các nhóm bài toán học máy; tổng quan "
           "hệ thống gợi ý và đặc thù của lĩnh vực du lịch; bài toán gợi ý điểm đến tiếp theo dưới dạng học xếp hạng cùng "
           "thuật toán LambdaMART; các kỹ thuật xử lý ngôn ngữ tự nhiên dùng để so khớp câu mô tả với địa điểm; các độ "
           "đo đánh giá danh sách xếp hạng; và bài toán lập lịch trình cùng các phương pháp tối ưu tổ hợp dùng để giải "
           "nó. Đây là cơ sở cho phương pháp đề xuất ở Chương 2.")

    # ================================================================ 1.1
    t.tieu_de("1.1. Giới thiệu về trí tuệ nhân tạo", 2)
    t.tieu_de("1.1.1. Định nghĩa và lịch sử hình thành", 3)
    t.doan("Trí tuệ nhân tạo (Artificial Intelligence – AI) là lĩnh vực của khoa học máy tính nghiên cứu cách xây dựng "
           "các hệ thống có khả năng thực hiện những nhiệm vụ vốn đòi hỏi trí tuệ của con người như học tập, suy luận, "
           "nhận dạng mẫu, hiểu ngôn ngữ và ra quyết định [1]. Thuật ngữ “Artificial Intelligence” được John McCarthy "
           "đưa ra tại hội thảo Dartmouth năm 1956, sự kiện thường được xem là mốc khai sinh của ngành [1].")
    t.doan("Giai đoạn đầu, AI chủ yếu dựa trên các hệ suy luận ký hiệu và hệ luật (rule-based systems): tri thức do "
           "chuyên gia viết thành luật “nếu – thì”. Cách tiếp cận này minh bạch nhưng khó mở rộng khi dữ liệu lớn và "
           "môi trường biến động, vì mọi trường hợp phải được lường trước bằng tay. Từ thập niên 1990, học máy "
           "(Machine Learning – ML) dựa trên thống kê phát triển mạnh: thay vì viết luật, hệ thống tự rút ra quy luật "
           "từ dữ liệu. Theo Mitchell [2], một chương trình được gọi là học từ kinh nghiệm E đối với nhóm nhiệm vụ T "
           "và thước đo P nếu hiệu năng của nó trên T, đo bằng P, được cải thiện nhờ E.")
    t.doan("Bước ngoặt tiếp theo đến từ học sâu (Deep Learning – DL), dùng mạng nơ-ron nhiều lớp để tự động học biểu "
           "diễn từ dữ liệu thô [3]. Cùng với sự phát triển của GPU và dữ liệu lớn, học sâu đã tạo ra những tiến bộ "
           "vượt bậc trong thị giác máy tính, nhận dạng tiếng nói và đặc biệt là xử lý ngôn ngữ tự nhiên với kiến trúc "
           "Transformer [4] và các mô hình ngôn ngữ tiền huấn luyện như BERT [5].")
    t.hinh("h1_1_vi_tri_hai_mo_dun.png", "Vị trí hai mô-đun AI của đề tài trong lĩnh vực trí tuệ nhân tạo", 14.5)

    t.tieu_de("1.1.2. Các nhóm bài toán học máy", 3)
    t.doan("Tùy theo dạng dữ liệu và mục tiêu, các bài toán học máy thường được chia thành các nhóm sau [1], [3]:")
    t.gach(["**Học có giám sát (supervised learning):** dữ liệu có nhãn, mô hình học ánh xạ từ đầu vào sang đầu ra. "
            "Gồm phân loại (nhãn rời rạc) và hồi quy (giá trị liên tục).",
            "**Học không giám sát (unsupervised learning):** dữ liệu không nhãn, mô hình tìm cấu trúc ẩn như cụm, "
            "chủ đề hoặc biểu diễn thu gọn.",
            "**Học xếp hạng (learning to rank):** một dạng học có giám sát trong đó đầu ra không phải một nhãn cho từng "
            "mẫu mà là **thứ tự** của một danh sách ứng viên ứng với cùng một truy vấn [6]. Đây là dạng bài toán "
            "của các máy tìm kiếm và hệ thống gợi ý.",
            "**Học biểu diễn (representation learning):** học cách ánh xạ đối tượng phức tạp (câu, ảnh) thành vectơ "
            "số sao cho các đối tượng giống nhau về ngữ nghĩa nằm gần nhau [3]. Mô hình nhúng câu ở mục 1.4 thuộc "
            "nhóm này."])

    t.tieu_de("1.1.3. Vai trò của AI trong bài toán gợi ý và lập lịch trình du lịch", 3)
    t.doan("Lập một lịch trình du lịch là bài toán ra quyết định với rất nhiều lựa chọn: một tỉnh có thể có hàng trăm "
           "điểm tham quan, quán ăn, nơi lưu trú; người đi lại có sở thích, thời gian và ngân sách khác nhau. Khó có "
           "thể viết tay một bộ luật bao quát mọi tình huống “đã đi điểm A, B thì nên đi tiếp điểm nào” hay “câu "
           "mô tả này ứng với địa điểm nào”. AI giải quyết vấn đề theo hai cách bổ sung cho nhau:")
    t.gach(["**Học từ hành vi tập thể:** từ lịch trình thực tế của nhiều du khách, mô hình học xếp hạng rút ra quy luật "
            "di chuyển (điểm nào thường được ghé sau điểm nào, vào giờ nào, mùa nào) để gợi ý điểm đến tiếp theo.",
            "**Hiểu nhu cầu diễn đạt bằng ngôn ngữ tự nhiên:** người dùng mô tả mong muốn bằng một câu tiếng Việt tự do; "
            "mô hình ngôn ngữ biến câu và mô tả địa điểm thành vectơ để so khớp theo nghĩa thay vì theo từ khóa."])
    t.doan("Hai cách tiếp cận này tương ứng với hai mô-đun AI của đề tài (Hình 1.1), được trình bày cơ sở lý thuyết lần "
           "lượt ở mục 1.3 và mục 1.4.")

    # ================================================================ 1.2
    t.tieu_de("1.2. Tổng quan về hệ thống gợi ý", 2)
    t.tieu_de("1.2.1. Khái niệm", 3)
    t.doan("Hệ thống gợi ý (recommender system) là các công cụ và kỹ thuật phần mềm đề xuất cho người dùng những đối "
           "tượng (item) có khả năng hữu ích với họ, chẳng hạn sản phẩm cần mua, video nên xem hay địa điểm nên đến "
           "[7]. Các nền tảng lớn như Amazon [8] hay YouTube [9] dùng hệ thống gợi ý làm thành phần cốt lõi để giúp "
           "người dùng vượt qua tình trạng quá tải thông tin.")
    t.doan("Về hình thức, gọi U là tập người dùng và I là tập đối tượng. Hệ thống gợi ý ước lượng một hàm mức độ phù hợp "
           "f(u, i, c) cho người dùng u, đối tượng i trong ngữ cảnh c (thời gian, vị trí, thiết bị …), rồi trả về k đối "
           "tượng có điểm cao nhất. Hình 1.2 tóm tắt các hướng tiếp cận chính, được trình bày ở mục 1.2.2.")
    t.cong_thuc(tx("Gợi ý") + D(r("u,c")) + r("=") + tx("top-") + r("k ") + D(r("f") + D(r("u,i,c")) + r(" | i∈I"), "{", "}"))
    t.hinh("h1_2_phan_loai_he_goi_y.png", "Các hướng tiếp cận chính của hệ thống gợi ý")

    t.tieu_de("1.2.2. Các hướng tiếp cận", 3)
    t.doan("**a) Gợi ý dựa trên nội dung (content-based).** Mỗi đối tượng được mô tả bằng thuộc tính hoặc văn bản; hệ "
           "thống gợi ý những đối tượng có nội dung giống với điều người dùng đã thích hoặc đã yêu cầu [10]. Ưu điểm là "
           "gợi ý được cả đối tượng mới chưa ai tương tác và dễ giải thích (“vì địa điểm này có bãi biển”). Nhược điểm "
           "là phụ thuộc vào chất lượng mô tả và ít tạo ra gợi ý bất ngờ ngoài phạm vi nội dung đã biết.")
    t.doan("**b) Lọc cộng tác (collaborative filtering).** Hệ thống khai thác hành vi của cộng đồng: những người dùng "
           "có hành vi giống nhau thì thích những đối tượng giống nhau. Hai dạng phổ biến là lọc cộng tác theo đối tượng "
           "(item-to-item) [8], [11] và phân rã ma trận (matrix factorization) [12]. Với dạng item-to-item dựa trên đồng "
           "xuất hiện, mức độ liên quan của đối tượng j với đối tượng i có thể ước lượng bằng xác suất có điều kiện:")
    t.cong_thuc(r("P") + D(r("j|i")) + r("=") + F(r("N") + D(r("i→j")), r("N") + D(r("i"))))
    t.trong_do(["N(i → j): số lần j xuất hiện sau i trong cùng một phiên / hành trình;",
                "N(i): số lần i xuất hiện. Đây chính là ý tưởng “người xem sản phẩm này cũng xem …” của Amazon [8]."])
    t.doan("Phân rã ma trận biểu diễn mỗi người dùng u bằng vectơ pᵤ và mỗi đối tượng i bằng vectơ qᵢ trong không gian "
           "ẩn d chiều, mức độ yêu thích được dự đoán bằng tích vô hướng [12]:")
    t.cong_thuc(SUB(HAT(r("r")), r("ui")) + r("=") + SS(r("p"), r("u"), r("⊤")) + s_("q", "i"))
    t.doan("**c) Gợi ý dựa trên chuỗi / phiên (sequential, session-based).** Thay vì coi các tương tác là một tập không "
           "thứ tự, hướng này khai thác **thứ tự** tương tác để dự đoán đối tượng kế tiếp. Các mô hình từ đơn giản đến "
           "phức tạp gồm chuỗi Markov (xác suất chuyển từ đối tượng hiện tại), mạng nơ-ron hồi quy cho gợi ý theo phiên "
           "[13], và các mô hình xếp hạng dùng đặc trưng chuỗi. Bài toán gợi ý điểm đến tiếp theo của đề tài thuộc "
           "hướng này.")
    t.doan("**d) Gợi ý lai (hybrid).** Kết hợp nhiều nguồn tín hiệu (hành vi, nội dung, ngữ cảnh) trong cùng một mô "
           "hình hoặc tổ hợp điểm của nhiều mô hình, nhằm bù nhược điểm của từng hướng riêng lẻ [7]. Bảng 1.1 so sánh ưu, "
           "nhược điểm của bốn hướng tiếp cận.")
    t.bang([["Hướng tiếp cận", "Ưu điểm", "Nhược điểm"],
            ["Dựa trên nội dung", "Gợi ý được đối tượng mới; dễ giải thích; không cần dữ liệu của người khác",
             "Phụ thuộc chất lượng mô tả; gợi ý dễ trùng lặp, ít bất ngờ"],
            ["Lọc cộng tác", "Học được quy luật ẩn từ hành vi đám đông; không cần hiểu nội dung",
             "Khởi đầu lạnh với người dùng / đối tượng mới; dữ liệu thưa"],
            ["Dựa trên chuỗi / phiên", "Nắm được ngữ cảnh tức thời và thứ tự hành vi; không cần hồ sơ dài hạn",
             "Cần dữ liệu có thứ tự; chuỗi ngắn thì ít thông tin"],
            ["Lai", "Bù nhược điểm của từng hướng; linh hoạt", "Phức tạp hơn khi thiết kế và đánh giá"]],
           [3.6, 6.2, 6.2], "Đánh giá các hướng tiếp cận của hệ thống gợi ý")

    t.tieu_de("1.2.3. Vấn đề khởi đầu lạnh", 3)
    t.doan("Khởi đầu lạnh (cold-start) là tình huống hệ thống chưa có hoặc có rất ít dữ liệu tương tác về một người dùng "
           "hay một đối tượng, nên các phương pháp lọc cộng tác thuần túy không thể đưa ra gợi ý tốt [14]. Đây là đặc "
           "điểm nổi bật của lĩnh vực du lịch: phần lớn người dùng chỉ đi một vùng vài lần trong đời, nên hầu như không "
           "có lịch sử cá nhân. Các giải pháp phổ biến gồm: (1) dựa vào hành vi tập thể thay vì lịch sử cá nhân, "
           "(2) dựa vào ngữ cảnh của phiên hiện tại (vừa đi đâu, đang ở đâu, giờ nào) và (3) dựa vào nội dung, tức mô "
           "tả của đối tượng và yêu cầu người dùng nhập vào. Đề tài kết hợp cả ba giải pháp này.")

    t.tieu_de("1.2.4. Hệ thống gợi ý trong lĩnh vực du lịch", 3)
    t.doan("Gợi ý du lịch có những khác biệt so với gợi ý sản phẩm thông thường: đối tượng gợi ý là địa điểm có vị trí "
           "địa lý (point of interest – POI), việc “tiêu thụ” tốn thời gian và chi phí di chuyển, và mức độ phù hợp phụ "
           "thuộc mạnh vào ngữ cảnh như giờ mở cửa, mùa, thời tiết. Các bài toán tiêu biểu gồm:")
    t.gach(["**Gợi ý điểm đến tiếp theo (next / successive POI recommendation):** dựa trên chuỗi địa điểm vừa ghé, "
            "dự đoán địa điểm kế tiếp. Cheng và cộng sự [15] khai thác chuyển tiếp giữa các POI liên tiếp kết hợp ràng "
            "buộc khoảng cách; Liu và cộng sự [16] đưa ngữ cảnh không gian và thời gian vào mô hình hồi quy.",
            "**Gợi ý lịch trình (tour recommendation):** chọn và sắp thứ tự nhiều địa điểm trong giới hạn thời gian, "
            "phù hợp sở thích người dùng; Lim và cộng sự [17] xây dựng lịch trình cá nhân hóa từ thời gian tham quan "
            "thực tế suy ra từ ảnh có định vị.",
            "**Tìm kiếm địa điểm theo mô tả:** người dùng diễn đạt nhu cầu bằng ngôn ngữ tự nhiên, hệ thống truy hồi "
            "những địa điểm có mô tả phù hợp – một dạng gợi ý dựa trên nội dung."])

    # ================================================================ 1.3
    t.tieu_de("1.3. Bài toán gợi ý điểm đến tiếp theo và học xếp hạng", 2)
    t.tieu_de("1.3.1. Phát biểu bài toán", 3)
    t.doan("Cho hành trình hiện tại của du khách gồm các điểm đã ghé theo thứ tự S = (p₁, p₂, …, pₖ), ngữ cảnh c (giờ "
           "trong ngày, tháng đi, vị trí hiện tại) và tập ứng viên C gồm các điểm chưa ghé trong cùng vùng. Mục tiêu là "
           "học một hàm chấm điểm f sao cho điểm du khách thực sự ghé tiếp theo pₖ₊₁ được xếp ở vị trí càng cao càng tốt "
           "trong danh sách:")
    t.cong_thuc(r("π=") + tx("sắp xếp giảm dần ") + D(r("f") + D(r("x") + D(r("S,c,j"))) + r(" | j∈C"), "{", "}"))
    t.trong_do(["x(S, c, j): vectơ đặc trưng mô tả quan hệ giữa ứng viên j với hành trình S và ngữ cảnh c (ví dụ: tần "
                "suất chuyển tiếp từ điểm cuối pₖ sang j, khoảng cách, độ phổ biến của j theo giờ, mức độ giống nội dung "
                "với các điểm đã ghé);",
                "π: danh sách ứng viên đã xếp hạng, k phần tử đầu được hiển thị cho người dùng."])
    t.hinh("h1_3_bai_toan_diem_tiep_theo.png", "Minh họa bài toán gợi ý điểm đến tiếp theo dưới dạng xếp hạng ứng viên")
    t.doan("Cách phát biểu này biến bài toán gợi ý thành bài toán **học xếp hạng**: mỗi bước của một hành trình là một "
           "“truy vấn”, các ứng viên là “tài liệu”, và nhãn là 1 cho điểm thực sự được ghé tiếp, 0 cho các điểm còn lại "
           "(Hình 1.3).")

    t.tieu_de("1.3.2. Học xếp hạng", 3)
    t.doan("Theo Liu [6], các phương pháp học xếp hạng được chia thành ba nhóm theo cách xây dựng hàm mất mát:")
    t.gach(["**Pointwise:** coi mỗi cặp (truy vấn, ứng viên) là một mẫu độc lập, học phân loại hoặc hồi quy nhãn liên "
            "quan. Đơn giản nhưng không trực tiếp tối ưu thứ tự.",
            "**Pairwise:** học trên từng cặp ứng viên của cùng một truy vấn, phạt khi ứng viên kém liên quan bị xếp trên "
            "ứng viên liên quan hơn (ví dụ RankNet).",
            "**Listwise:** tối ưu trực tiếp (hoặc xấp xỉ) một độ đo trên cả danh sách như NDCG (mục 1.5)."])
    t.doan("LambdaMART, thuật toán được dùng trong mô-đun 1 của đề tài, kết hợp ý tưởng pairwise với trọng số lấy từ độ "
           "đo listwise, và dùng cây quyết định tăng cường độ dốc làm mô hình nền [18].")

    t.tieu_de("1.3.3. Cây quyết định và tăng cường độ dốc", 3)
    t.doan("Cây quyết định chia không gian đặc trưng thành các vùng bằng chuỗi phép so sánh “đặc trưng ≤ ngưỡng”, mỗi lá "
           "gán một giá trị dự đoán. Một cây đơn lẻ dễ hiểu nhưng dễ quá khớp. Tăng cường độ dốc (gradient boosting) "
           "do Friedman đề xuất [19] xây dựng mô hình mạnh bằng cách cộng dồn nhiều cây nhỏ, cây sau học phần sai số "
           "mà các cây trước còn để lại (Hình 1.4):")
    t.cong_thuc(s_("F", "m") + D(r("x")) + r("=") + s_("F", "m−1") + D(r("x")) + r("+ν·") + s_("h", "m") + D(r("x")) + tx(",    ") + r("m=1,…,M"))
    t.trong_do(["Fₘ(x): mô hình sau m vòng; F₀ là giá trị khởi tạo;",
                "hₘ(x): cây hồi quy thứ m;",
                "ν ∈ (0, 1]: tốc độ học (learning rate), giảm ảnh hưởng của từng cây để tránh quá khớp;",
                "M: số cây (vòng tăng cường)."])
    t.doan("Ở mỗi vòng, cây hₘ được huấn luyện để xấp xỉ gradient âm của hàm mất mát L theo đầu ra hiện tại của mô "
           "hình – còn gọi là “giả phần dư” (pseudo-residual):")
    t.cong_thuc(s_("g", "i") + r("=−") + F(r("∂L") + D(s_("y", "i") + r(",F") + D(s_("x", "i"))), r("∂F") + D(s_("x", "i"))) + tx(",   với ") + r("F=") + s_("F", "m−1"))
    t.doan("Với hàm mất mát bình phương, gᵢ chính là phần dư yᵢ − Fₘ₋₁(xᵢ). Do chỉ cần gradient, cùng một khung "
           "thuật toán dùng được cho phân loại, hồi quy và cả xếp hạng nếu định nghĩa được gradient phù hợp – đó là điều "
           "LambdaMART khai thác.")
    t.hinh("h1_4_gradient_boosting.png", "Mô hình tăng cường độ dốc là tổng của nhiều cây, mỗi cây sửa sai cho các cây "
           "trước")

    t.tieu_de("1.3.4. Thuật toán LambdaMART", 3)
    t.doan("LambdaMART là kết quả của chuỗi phát triển RankNet → LambdaRank → LambdaMART được Burges tổng kết [18]. "
           "Với hai ứng viên i, j của cùng một truy vấn, trong đó i liên quan hơn j, và điểm mô hình sᵢ = F(xᵢ), "
           "sⱼ = F(xⱼ), RankNet mô hình hóa xác suất i được xếp trên j bằng hàm sigmoid:")
    t.cong_thuc(s_("P", "ij") + r("=") + F(r("1"), r("1+") + tx("exp") + D(r("−σ") + D(s_("s", "i") + r("−") + s_("s", "j")))))
    t.doan("Hàm mất mát entropy chéo trên cặp này có gradient theo sᵢ là λᵢⱼ. LambdaRank nhân thêm trọng số bằng độ "
           "thay đổi của NDCG khi đổi chỗ i và j, để các cặp ở đầu danh sách – nơi người dùng thực sự nhìn thấy – được "
           "ưu tiên sửa:")
    t.cong_thuc(s_("λ", "ij") + r("=") + F(r("−σ"), r("1+") + tx("exp") + D(r("σ") + D(s_("s", "i") + r("−") + s_("s", "j")))) + r("·") + D(r("Δ") + SUB(tx("NDCG"), r("ij")), "|", "|"))
    t.doan("Gradient tổng hợp (“lambda”) cho mỗi ứng viên i là tổng đại số các λᵢⱼ trên mọi cặp chứa i:")
    t.cong_thuc(s_("λ", "i") + r("=") + SUM(r("j:(i,j)"), None, s_("λ", "ij")) + r("−") + SUM(r("j:(j,i)"), None, s_("λ", "ji")))
    t.trong_do(["σ: hệ số điều chỉnh độ dốc của hàm sigmoid;",
                "|ΔNDCGᵢⱼ|: độ chênh NDCG của danh sách khi hoán đổi vị trí i và j;",
                "(i, j): cặp trong đó i liên quan hơn j."])
    t.doan("LambdaMART dùng λᵢ làm giả phần dư gᵢ trong khung tăng cường độ dốc ở mục 1.3.3 (MART – Multiple Additive "
           "Regression Trees). Nhờ vậy mô hình tối ưu gần trực tiếp độ đo xếp hạng NDCG, trong khi vẫn giữ ưu điểm của "
           "cây quyết định: làm việc tốt với đặc trưng dạng bảng có thang đo khác nhau, nắm được tương tác phi tuyến "
           "giữa đặc trưng, và cho biết mức độ quan trọng của từng đặc trưng.")

    t.tieu_de("1.3.5. Các thư viện tăng cường độ dốc: LightGBM, XGBoost, CatBoost", 3)
    t.doan("Ba thư viện phổ biến hiện nay đều hỗ trợ học xếp hạng và khác nhau chủ yếu ở cách xây cây và tối ưu tốc độ "
           "(Bảng 1.2):")
    t.gach(["**XGBoost** [20] dùng hàm mục tiêu có điều chuẩn, xấp xỉ bậc hai (gradient và Hessian) và thuật toán tìm "
            "điểm chia nhận biết dữ liệu thưa; hỗ trợ mục tiêu xếp hạng rank:ndcg.",
            "**LightGBM** [21] dùng biểu đồ tần suất (histogram) để tìm điểm chia, phát triển cây theo lá (leaf-wise), "
            "cùng hai kỹ thuật GOSS (lấy mẫu theo độ lớn gradient) và EFB (gộp các đặc trưng loại trừ nhau), giúp "
            "huấn luyện nhanh và ít bộ nhớ; mục tiêu lambdarank là một cài đặt của LambdaMART.",
            "**CatBoost** [22] dùng cây đối xứng (oblivious trees) và kỹ thuật tăng cường có thứ tự (ordered boosting) "
            "để giảm thiên lệch dự đoán, xử lý tốt đặc trưng phân loại; hỗ trợ các hàm mất mát xếp hạng như YetiRank."])
    t.bang([["Tiêu chí", "XGBoost", "LightGBM", "CatBoost"],
            ["Cách phát triển cây", "Theo tầng (mặc định)", "Theo lá", "Cây đối xứng"],
            ["Tìm điểm chia", "Chính xác hoặc histogram", "Histogram, GOSS, EFB", "Histogram"],
            ["Điểm mạnh", "Ổn định, điều chuẩn tốt", "Nhanh, ít bộ nhớ", "Đặc trưng phân loại, ít phải tinh chỉnh"],
            ["Mục tiêu xếp hạng", "rank:ndcg, rank:pairwise", "lambdarank (LambdaMART)", "YetiRank, PairLogit …"]],
           [3.4, 4.2, 4.2, 4.2], "So sánh ba thư viện tăng cường độ dốc")
    t.doan("Đề tài chọn LightGBM với mục tiêu lambdarank làm mô hình chính cho mô-đun 1 vì tốc độ huấn luyện và suy luận "
           "nhanh trên CPU, phù hợp yêu cầu phản hồi tức thời của ứng dụng; XGBoost và CatBoost được dùng làm đối chứng "
           "trong phần thực nghiệm.")

    # ================================================================ 1.4
    t.tieu_de("1.4. Xử lý ngôn ngữ tự nhiên và so khớp ngữ nghĩa", 2)
    t.doan("Mô-đun 2 của đề tài giải bài toán truy hồi: cho một câu mô tả mong muốn của người dùng q và tập mô tả địa "
           "điểm D = {d₁, …, d_N}, tìm các địa điểm có mô tả phù hợp nhất với q. Chất lượng truy hồi phụ thuộc vào cách "
           "biểu diễn văn bản thành vectơ và cách đo độ tương đồng giữa hai vectơ.")

    t.tieu_de("1.4.1. Biểu diễn văn bản bằng TF-IDF", 3)
    t.doan("TF-IDF (term frequency – inverse document frequency) [23] biểu diễn mỗi văn bản bằng một vectơ thưa, mỗi "
           "chiều ứng với một từ (hoặc cụm từ) trong từ điển. Trọng số của từ t trong văn bản d là:")
    t.cong_thuc(r("w") + D(r("t,d")) + r("=") + tx("tf") + D(r("t,d")) + r("·") + tx("log") + F(r("N"), tx("df") + D(r("t"))))
    t.trong_do(["tf(t, d): số lần t xuất hiện trong d;",
                "df(t): số văn bản chứa t; N: tổng số văn bản;",
                "log(N / df(t)): làm giảm trọng số những từ xuất hiện ở hầu hết văn bản (như “du lịch”, “địa điểm”)."])
    t.doan("TF-IDF đơn giản, nhanh, khớp chính xác các từ hiếm và tên riêng, nhưng chỉ so khớp theo **mặt chữ**: hai "
           "câu “muốn tắm biển” và “bãi cát, nước trong” gần như không có từ chung nên bị coi là không liên quan dù "
           "cùng ý nghĩa.")

    t.tieu_de("1.4.2. Kiến trúc Transformer và mô hình BERT", 3)
    t.doan("Transformer [4] là kiến trúc mạng nơ-ron dựa hoàn toàn trên cơ chế chú ý (attention), cho phép mỗi từ trong "
           "câu “nhìn” tới mọi từ khác để xây dựng biểu diễn theo ngữ cảnh. Cơ chế chú ý tích vô hướng có chia tỉ lệ được "
           "định nghĩa:")
    t.cong_thuc(tx("Attention") + D(r("Q,K,V")) + r("=") + tx("softmax") + D(F(r("Q") + SUP(r("K"), r("⊤")), RAD(s_("d", "k")))) + r("V"))
    t.trong_do(["Q, K, V: ma trận truy vấn (query), khóa (key), giá trị (value), được chiếu tuyến tính từ biểu diễn các "
                "từ;",
                "dₖ: số chiều của vectơ khóa; phép chia √dₖ giữ cho giá trị softmax không quá bão hòa."])
    t.doan("BERT [5] là bộ mã hóa Transformer hai chiều được tiền huấn luyện trên kho văn bản lớn bằng nhiệm vụ đoán từ "
           "bị che (masked language modeling). Sau tiền huấn luyện, mô hình mang sẵn tri thức ngôn ngữ và có thể được "
           "tinh chỉnh (fine-tune) cho nhiều tác vụ với lượng dữ liệu nhỏ hơn nhiều. RoBERTa [24] cải tiến quy trình "
           "tiền huấn luyện của BERT (nhiều dữ liệu hơn, bỏ nhiệm vụ dự đoán câu tiếp theo, che từ động).")

    t.tieu_de("1.4.3. Mô hình ngôn ngữ tiền huấn luyện cho tiếng Việt: PhoBERT và multilingual-e5", 3)
    t.doan("PhoBERT [25] là mô hình ngôn ngữ tiền huấn luyện đơn ngữ quy mô lớn đầu tiên cho tiếng Việt, do VinAI "
           "công bố năm 2020, được huấn luyện theo phương pháp RoBERTa trên khoảng 20 GB văn bản tiếng Việt. Bản "
           "PhoBERT-base gồm 12 lớp Transformer với vectơ ẩn 768 chiều. Một đặc điểm quan trọng là PhoBERT làm việc ở "
           "mức **từ** chứ không phải âm tiết, nên văn bản đầu vào cần được tách từ trước (ví dụ “du_lịch”, “hải_sản”) "
           "bằng công cụ như RDRSegmenter trong VnCoreNLP [26]. Trên các tác vụ tiếng Việt như gán nhãn từ loại, "
           "nhận dạng thực thể và suy luận ngôn ngữ, PhoBERT đạt kết quả tốt hơn các mô hình đa ngữ cùng thời [25].")
    t.doan("Hướng thứ hai là mô hình **đa ngữ**. XLM-RoBERTa [54] được tiền huấn luyện theo cách của RoBERTa trên khoảng "
           "2,5 TB văn bản của 100 ngôn ngữ, trong đó có tiếng Việt, và tách văn bản thành **từ con** (subword) bằng "
           "SentencePiece nên không cần bước tách từ. Multilingual-e5 [53] lấy XLM-RoBERTa làm nền rồi huấn luyện tiếp "
           "chuyên cho biểu diễn câu theo hai giai đoạn: học tương phản (contrastive) trên khoảng một tỉ cặp văn bản đa ngữ "
           "có liên quan yếu, sau đó tinh chỉnh có giám sát trên các bộ truy hồi có gán nhãn. Bản multilingual-e5-base "
           "gồm 12 lớp Transformer, vectơ 768 chiều, khoảng 278 triệu tham số (phần lớn nằm ở bảng từ vựng đa ngữ). Theo "
           "quy ước của mô hình, câu truy vấn được thêm tiền tố “query: ” và tài liệu được thêm tiền tố “passage: ” trước "
           "khi mã hóa. Đề tài so sánh cả hai hướng trên dữ liệu du lịch (Chương 4) và chọn multilingual-e5 cho ứng dụng.")

    t.tieu_de("1.4.4. Mô hình bi-encoder và độ tương đồng cosine", 3)
    t.doan("BERT gốc được thiết kế để nhận cả hai câu cùng lúc (cross-encoder), cho độ chính xác cao nhưng phải chạy lại "
           "toàn bộ mô hình cho mỗi cặp (truy vấn, tài liệu) – không khả thi khi cần so một câu với hàng nghìn địa điểm "
           "theo thời gian thực. Sentence-BERT [27] đề xuất kiến trúc **bi-encoder** (mạng Xiêm – siamese): cùng một bộ "
           "mã hóa xử lý riêng từng câu để tạo vectơ câu, sau đó chỉ cần so hai vectơ (Hình 1.5). Vectơ mô tả của mọi "
           "địa điểm được tính một lần và lưu sẵn; khi người dùng nhập câu, hệ thống chỉ mã hóa đúng một câu.")
    t.doan("Vectơ câu u thường được lấy bằng gộp trung bình (mean pooling) các vectơ từ ở lớp cuối:")
    t.cong_thuc(r("u=") + F(r("1"), r("n")) + SUM(r("t=1"), r("n"), s_("h", "t")))
    t.doan("và độ phù hợp giữa câu truy vấn với mô tả địa điểm được đo bằng độ tương đồng cosine:")
    t.cong_thuc(tx("cos") + D(r("u,v")) + r("=") + F(r("u·v"), D(r("u"), "‖", "‖") + r("·") + D(r("v"), "‖", "‖")))
    t.trong_do(["hₜ: vectơ ngữ cảnh của từ (hoặc từ con) thứ t ở lớp cuối của bộ mã hóa; n: số từ trong câu;",
                "u, v: vectơ của câu truy vấn và của mô tả địa điểm; cos ∈ [−1, 1], càng lớn càng giống nghĩa."])
    t.hinh("h1_5_kien_truc_bi_encoder.png", "Kiến trúc bi-encoder để so khớp câu với mô tả địa điểm", 15)
    t.doan("Đề tài thử nhiều bộ mã hóa làm điểm xuất phát, gồm mô hình vietnamese-bi-encoder do nhóm BKAI công bố [28] "
           "(xây dựng trên nền PhoBERT, đã huấn luyện cho truy hồi tiếng Việt) và multilingual-e5 [53], rồi tinh chỉnh "
           "tiếp trên dữ liệu du lịch của đề tài. Bản dùng trong ứng dụng là multilingual-e5-base đã tinh chỉnh (mục 2.5).")

    t.tieu_de("1.4.5. Tinh chỉnh bằng hàm mất mát Multiple Negatives Ranking", 3)
    t.doan("Để mô hình phân biệt tốt mô tả đúng với các mô tả khác, đề tài tinh chỉnh bằng hàm mất mát Multiple Negatives "
           "Ranking (MNRL), xuất phát từ hệ thống Smart Reply [29] và được dùng rộng rãi cho truy hồi dày đặc [30]. "
           "Với một lô gồm N cặp (qᵢ, dᵢ) trong đó dᵢ là mô tả đúng của qᵢ, mọi dⱼ (j ≠ i) trong cùng lô được dùng "
           "làm mẫu âm (in-batch negatives):")
    t.cong_thuc(r("L=−") + F(r("1"), r("N")) + SUM(r("i=1"), r("N"), tx("log") + F(tx("exp") + D(r("s·") + tx("cos") + D(s_("q", "i") + r(",") + s_("d", "i"))), SUM(r("j=1"), r("N"), tx("exp") + D(r("s·") + tx("cos") + D(s_("q", "i") + r(",") + s_("d", "j")))))))
    t.trong_do(["s: hệ số nhân (scale) làm sắc nét phân phối softmax (thư viện sentence-transformers mặc định s = 20);",
                "mẫu số chứa cả cặp đúng và N − 1 cặp sai trong lô; có thể bổ sung “mẫu âm khó” – mô tả dễ nhầm với "
                "mô tả đúng – để mô hình học phân biệt kỹ hơn."])
    t.doan("Hàm mất mát này về bản chất là bài toán phân loại N lớp: với mỗi câu truy vấn, chọn đúng mô tả của nó trong "
           "số N mô tả của lô. Ưu điểm là chỉ cần các cặp dương (câu – mô tả đúng), không phải gán nhãn âm thủ công.")

    t.tieu_de("1.4.6. Kết hợp so khớp từ vựng và so khớp ngữ nghĩa", 3)
    t.doan("TF-IDF và bi-encoder có điểm mạnh bổ sung cho nhau: TF-IDF khớp chính xác tên riêng, từ hiếm (“Sơn Đoòng”, "
           "“cáp treo”), còn bi-encoder hiểu được cách diễn đạt khác nhau của cùng một ý. Vì thang điểm của hai phương "
           "pháp khác nhau, điểm của mỗi phương pháp được chuẩn hóa z-score trên tập ứng viên trước khi tổ hợp tuyến "
           "tính:")
    t.cong_thuc(tx("score") + D(r("q,d")) + r("=α·z") + D(SUB(tx("cos"), tx("nhúng")) + D(r("q,d"))) + r("+") + D(r("1−α")) + r("·z") + D(SUB(tx("cos"), tx("TF-IDF")) + D(r("q,d"))))
    t.trong_do(["z(·): chuẩn hóa z-score (trừ trung bình, chia độ lệch chuẩn) trên các ứng viên của truy vấn q;",
                "cos_nhúng: cosine giữa vectơ bi-encoder của câu và của mô tả địa điểm; cos_TF-IDF: "
                "cosine giữa hai vectơ TF-IDF;",
                "α ∈ [0, 1]: trọng số của thành phần ngữ nghĩa, được chọn trên tập phát triển (không dùng tập kiểm tra)."])

    t.tieu_de("1.4.7. Mô hình ngôn ngữ lớn và tác tử gọi công cụ", 3)
    t.doan("Mô hình ngôn ngữ lớn (large language model – LLM) là mô hình Transformer [4] chỉ gồm phần giải mã, có hàng "
           "chục đến hàng trăm tỷ tham số, được tiền huấn luyện để dự đoán từ tiếp theo trên khối văn bản rất lớn rồi tinh "
           "chỉnh để làm theo chỉ dẫn và trò chuyện. LLM hiểu được câu hỏi tự do, nhiều ý và viết câu trả lời tự nhiên, "
           "nhưng có hai hạn chế quan trọng với ứng dụng du lịch: kiến thức dừng ở thời điểm huấn luyện, và mô hình có thể "
           "sinh ra thông tin nghe hợp lý nhưng sai (hiện tượng “ảo giác” – hallucination), ví dụ một giá vé hay giờ mở cửa "
           "không có thật.")
    t.doan("Cách khắc phục phổ biến là cho LLM **gọi công cụ** (tool calling / function calling). Ứng dụng mô tả cho mô hình "
           "một danh sách hàm (tên, mô tả, tham số theo lược đồ JSON). Khi cần số liệu, mô hình không tự viết câu trả lời "
           "mà sinh ra một lời gọi hàm có cấu trúc; ứng dụng thực thi hàm trên dữ liệu của mình, gửi kết quả lại cho mô "
           "hình, và vòng này lặp lại tới khi mô hình đủ thông tin để trả lời. ReAct [57] cho thấy việc đan xen bước suy "
           "luận với bước hành động (gọi công cụ, quan sát kết quả) giúp mô hình trả lời đúng hơn và ít bịa hơn so với "
           "chỉ suy luận; Toolformer [58] cho thấy mô hình ngôn ngữ có thể tự học khi nào và cách gọi API. Hệ thống như vậy "
           "thường được gọi là **tác tử** (agent): mô hình đóng vai bộ điều phối, còn dữ liệu và tính toán nằm ở các "
           "công cụ.")
    t.doan("Các mô hình trọng số mở như gpt-oss-120b [59] (kiến trúc hỗn hợp chuyên gia – mixture of experts, khoảng "
           "117 tỷ tham số nhưng chỉ khoảng 5,1 tỷ tham số hoạt động cho mỗi token) hỗ trợ sẵn gọi công cụ và được nhiều "
           "nhà cung cấp phục vụ qua API. Trong đồ án, LLM **không** thay cho hai mô-đun học máy hay bộ lập lịch; nó chỉ "
           "là lớp giao tiếp bằng ngôn ngữ tự nhiên, gọi lại các chức năng đó như công cụ, để mọi con số người dùng thấy "
           "vẫn đến từ dữ liệu có nguồn của ứng dụng (thiết kế ở mục 3.3.10).")

    # ================================================================ 1.5
    t.tieu_de("1.5. Các độ đo đánh giá hệ thống gợi ý", 2)
    t.doan("Vì đầu ra của cả hai mô-đun là một danh sách xếp hạng, đề tài dùng các độ đo xếp hạng tiêu chuẩn trong truy "
           "hồi thông tin. Gọi Q là tập truy vấn kiểm tra (mỗi bước của một hành trình, hoặc mỗi câu mô tả), r_q là vị "
           "trí của đối tượng đúng trong danh sách trả về cho truy vấn q.")
    t.doan("**a) Hit@k (tỉ lệ trúng trong top-k):** tỉ lệ truy vấn có đối tượng đúng nằm trong k vị trí đầu:")
    t.cong_thuc(tx("Hit@") + r("k=") + F(r("1"), D(r("Q"), "|", "|")) + SUM(r("q∈Q"), None, r("𝟙") + D(s_("r", "q") + r("≤k"), "[", "]")))
    t.doan("**b) MRR (Mean Reciprocal Rank):** trung bình nghịch đảo thứ hạng của đối tượng đúng; MRR = 1 khi đối tượng "
           "đúng luôn đứng đầu:")
    t.cong_thuc(tx("MRR") + r("=") + F(r("1"), D(r("Q"), "|", "|")) + SUM(r("q∈Q"), None, F(r("1"), s_("r", "q"))))
    t.doan("**c) NDCG@k (Normalized Discounted Cumulative Gain)** [31]: cộng dồn mức liên quan của k đối tượng đầu, có "
           "chiết khấu theo vị trí (đối tượng đúng ở vị trí thấp được tính ít điểm hơn), rồi chuẩn hóa về [0, 1] bằng "
           "giá trị của danh sách lý tưởng:")
    t.cong_thuc(tx("DCG@") + r("k=") + SUM(r("i=1"), r("k"), F(SUP(r("2"), SUB(tx("rel"), r("i"))) + r("−1"), SUB(tx("log"), r("2")) + D(r("i+1")))) + tx(",     NDCG@") + r("k=") + F(tx("DCG@") + r("k"), tx("IDCG@") + r("k")))
    t.trong_do(["relᵢ: mức liên quan của đối tượng ở vị trí i (bằng 1 nếu là đối tượng đúng, 0 nếu không);",
                "IDCG@k: DCG@k của thứ tự lý tưởng (mọi đối tượng liên quan đứng đầu).",
                "Khi mỗi truy vấn chỉ có một đối tượng đúng, NDCG@k = 1 / log₂(r_q + 1) nếu r_q ≤ k, ngược lại "
                "bằng 0."])
    t.doan("Bảng 1.3 tóm tắt ý nghĩa và đặc điểm của ba độ đo.")
    t.bang([["Độ đo", "Ý nghĩa", "Đặc điểm"],
            ["Hit@k", "Có gợi ý đúng trong k gợi ý đầu không", "Dễ hiểu; không phân biệt vị trí trong top-k"],
            ["MRR", "Gợi ý đúng đứng ở vị trí thứ mấy", "Nhạy với vị trí đầu; mỗi truy vấn chỉ tính đối tượng đúng "
             "đầu tiên"],
            ["NDCG@k", "Chất lượng toàn bộ danh sách k phần tử", "Chiết khấu theo log vị trí; là mục tiêu tối ưu của "
             "LambdaMART"]],
           [2.6, 6.2, 7.2], "Các độ đo đánh giá danh sách xếp hạng")
    t.doan("Để kết quả đánh giá phản ánh đúng khả năng tổng quát hóa, dữ liệu được chia thành ba tập rời nhau theo **du "
           "khách / hành trình** thay vì theo từng dòng: tập huấn luyện để học mô hình, tập phát triển để chọn siêu tham "
           "số, và tập kiểm tra chỉ dùng một lần cho báo cáo cuối. Nếu chia ngẫu nhiên theo dòng, các bước của cùng một "
           "hành trình có thể nằm ở cả tập huấn luyện và tập kiểm tra, gây rò rỉ dữ liệu (data leakage) và cho kết quả "
           "cao một cách giả tạo.")

    # ================================================================ 1.6
    t.tieu_de("1.6. Bài toán lập lịch trình và tối ưu tổ hợp", 2)
    t.doan("Sau khi biết địa điểm nào phù hợp, hệ thống còn phải sắp chúng thành một lịch trình khả thi: chọn bao nhiêu "
           "điểm, đi theo thứ tự nào, ghé lúc mấy giờ để kịp giờ mở cửa, sao cho không vượt ngân sách và thời gian trong "
           "ngày. Đây là một bài toán tối ưu tổ hợp. Mục này trình bày mô hình toán học và các phương pháp giải được dùng "
           "trong đề tài.")

    t.tieu_de("1.6.1. Bài toán định hướng và các biến thể", 3)
    t.doan("Bài toán định hướng (Orienteering Problem – OP) [41] cho tập địa điểm V, mỗi điểm i có điểm thưởng Sᵢ ≥ 0, "
           "thời gian tham quan τᵢ và thời gian di chuyển tᵢⱼ giữa hai điểm. Cần tìm một đường đi từ điểm xuất phát 0 "
           "đến điểm kết thúc n + 1, ghé một tập con các điểm, sao cho tổng điểm thưởng lớn nhất trong khi tổng thời "
           "gian không vượt quá giới hạn Tₘₐₓ:")
    t.cong_thuc(tx("max ") + SUM(r("i∈V"), None, s_("S", "i") + s_("y", "i")) + tx(",     với  ") +
                SUM(r("(i,j)"), None, D(s_("τ", "i") + r("+") + s_("t", "ij")) + s_("x", "ij")) + r("≤") +
                s_("T", "max"))
    t.trong_do(["yᵢ ∈ {0, 1}: bằng 1 nếu điểm i được ghé;",
                "xᵢⱼ ∈ {0, 1}: bằng 1 nếu đi thẳng từ i đến j (các xᵢⱼ tạo thành một đường đi liên tục từ 0 đến n + 1);",
                "Tₘₐₓ: thời gian dành cho cả hành trình (ví dụ một ngày tham quan)."])
    t.doan("Khác với bài toán người du lịch (TSP) phải ghé mọi điểm, OP vừa **chọn** điểm vừa **xếp thứ tự**. Các biến "
           "thể sát với lập lịch du lịch gồm: OP có cửa sổ thời gian (OPTW) – mỗi điểm i chỉ được ghé trong khoảng "
           "[eᵢ, lᵢ] (giờ mở – đóng cửa); OP nhóm (Team OP) – lập nhiều tuyến cùng lúc, tương ứng các ngày của chuyến đi; "
           "và bài toán thiết kế chuyến du lịch (Tourist Trip Design Problem – TTDP) [42] bổ sung ngân sách, nhiều loại "
           "địa điểm và giờ ăn. OP là bài toán NP-khó [41], nên với hàng chục ứng viên mỗi ngày và nhiều ràng buộc, các "
           "hệ thống thực tế dùng thuật toán heuristic và metaheuristic thay cho phương pháp giải đúng.")

    t.tieu_de("1.6.2. Dạng bài toán định tuyến có thu thưởng", 3)
    t.doan("Một cách phát biểu tương đương là bài toán định tuyến có thu thưởng (prize-collecting) [43], [44]: mọi điểm "
           "đều có thể bị bỏ qua nhưng phải chịu một khoản phạt πᵢ bằng giá trị của điểm đó; mục tiêu là cực tiểu tổng "
           "chi phí đi lại cộng tổng phạt của các điểm bị bỏ:")
    t.cong_thuc(tx("min ") + SUM(r("(i,j)"), None, s_("c", "ij") + s_("x", "ij")) + r("+") +
                SUM(r("i∈V"), None, s_("π", "i") + D(r("1−") + s_("y", "i"))))
    t.trong_do(["cᵢⱼ: chi phí của cung (i, j), ví dụ tiền đi lại, quãng đường hoặc các khoản phạt mềm;",
                "πᵢ: phạt khi bỏ điểm i – tỉ lệ với điểm thưởng; với điểm người dùng bắt buộc đi, πᵢ được đặt rất lớn."])
    t.doan("Vì Σπᵢ(1 − yᵢ) = Σπᵢ − Σπᵢyᵢ và Σπᵢ là hằng số, cực tiểu biểu thức trên tương đương cực đại tổng thưởng của "
           "các điểm được chọn trừ chi phí đi lại. Dạng này khớp với bài toán định tuyến xe (Vehicle Routing Problem – "
           "VRP) [44]: một ngày là một tuyến xe xuất phát và kết thúc ở khách sạn; nhiều ngày là nhiều xe. Các điều kiện "
           "như cửa sổ thời gian, ngân sách, số điểm được biểu diễn bằng **đại lượng tích lũy** dọc tuyến: với mỗi đại "
           "lượng (thời gian, tiền, số điểm), giá trị tại điểm j không nhỏ hơn giá trị tại điểm i liền trước cộng lượng "
           "tăng trên cung (i, j), và phải nằm trong miền cho phép:")
    t.cong_thuc(s_("Q", "j") + r("≥") + s_("Q", "i") + r("+") + s_("q", "ij") + tx("   khi  ") + s_("x", "ij") +
                r("=1,") + tx("        ") + s_("a", "j") + r("≤") + s_("Q", "j") + r("≤") + s_("b", "j"))
    t.trong_do(["Qⱼ: giá trị tích lũy tại điểm j (ví dụ giờ bắt đầu tham quan, số tiền đã tiêu, số điểm đã ghé);",
                "qᵢⱼ: lượng tăng trên cung (i, j) – thời gian tham quan tại i cộng thời gian đi, tiền vé cộng tiền xe, "
                "hoặc 1 điểm;",
                "[aⱼ, bⱼ]: miền cho phép, ví dụ cửa sổ thời gian [eⱼ, lⱼ] hoặc 0 ≤ tiền ≤ ngân sách ngày. Dấu “≥” cho "
                "phép đến sớm và chờ đến giờ mở cửa."])

    t.tieu_de("1.6.3. Heuristic xây dựng lời giải ban đầu", 3)
    t.doan("Thuật toán chèn rẻ nhất (cheapest insertion) [45] bắt đầu từ tuyến rỗng và lặp lại: với mỗi điểm k chưa xếp "
           "và mỗi vị trí giữa hai điểm liên tiếp i, j trên tuyến, tính chi phí chèn")
    t.cong_thuc(r("Δ") + D(r("k;i,j")) + r("=") + s_("c", "ik") + r("+") + s_("c", "kj") + r("−") + s_("c", "ij"))
    t.doan("rồi thực hiện phép chèn có chi phí nhỏ nhất mà vẫn thỏa mọi ràng buộc. Ở dạng song song (parallel cheapest "
           "insertion), nhiều tuyến được xây đồng thời và mỗi bước chọn phép chèn rẻ nhất trên mọi tuyến. Khác với cách "
           "nối cung rẻ nhất (path cheapest arc) – luôn đi tiếp đến điểm có cung rẻ nhất từ cuối tuyến, tương tự thuật "
           "toán láng giềng gần nhất – phép chèn xét cả các vị trí giữa tuyến nên ít bị “kẹt” với điểm có cửa sổ thời "
           "gian hẹp. Với bài toán có thu thưởng, chi phí chèn được so với phạt πₖ: một điểm chỉ được chèn khi chèn có "
           "lợi hơn bỏ qua.")

    t.tieu_de("1.6.4. Tìm kiếm cục bộ và metaheuristic", 3)
    t.doan("Lời giải ban đầu được cải thiện bằng tìm kiếm cục bộ: lặp lại việc thử các phép biến đổi nhỏ (lân cận) và "
           "nhận phép làm giảm hàm mục tiêu. Các lân cận thường dùng cho bài toán định tuyến gồm đảo ngược một đoạn tuyến "
           "(2-opt), dời một điểm sang vị trí khác (relocate), đổi chỗ hai điểm (exchange), và với bài toán có thu thưởng "
           "là thêm hoặc bỏ một điểm. Tìm kiếm cục bộ dừng ở cực tiểu địa phương – lời giải không có lân cận nào tốt hơn. "
           "Metaheuristic là chiến lược giúp thoát khỏi cực tiểu địa phương:")
    t.gach(["**Tìm kiếm cục bộ có hướng dẫn (Guided Local Search – GLS)** [46]: khi kẹt ở cực tiểu địa phương, GLS "
            "tăng phạt cho một số **đặc trưng** của lời giải hiện tại – với bài toán định tuyến, đặc trưng là các cung "
            "đang dùng – rồi tiếp tục tìm kiếm trên hàm mục tiêu mở rộng h(s). Đặc trưng bị phạt là đặc trưng có độ "
            "hữu ích utilₐ cao nhất (chi phí lớn nhưng ít bị phạt), nên các cung đắt bị đẩy ra khỏi lời giải trước.",
            "**Mô phỏng luyện kim (Simulated Annealing – SA)** [47]: nhận cả lời giải xấu hơn với xác suất exp(−Δ/T), "
            "trong đó Δ là mức tăng chi phí và nhiệt độ T giảm dần theo thời gian.",
            "**Tìm kiếm tabu (Tabu Search)** [48]: luôn chuyển sang lân cận tốt nhất, kể cả khi xấu hơn lời giải hiện "
            "tại, và cấm (tabu) đảo ngược các phép biến đổi vừa thực hiện trong một số vòng để tránh đi vòng tròn."])
    t.cong_thuc(r("h") + D(r("s")) + r("=g") + D(r("s")) + r("+λ") + SUM(r("a"), None, s_("p", "a") + s_("I", "a") +
                                                                        D(r("s"))) +
                tx(",          util") + SUB(r(""), r("a")) + D(r("s")) + r("=") + s_("I", "a") + D(r("s")) + r("·") +
                F(s_("c", "a"), r("1+") + s_("p", "a")))
    t.trong_do(["g(s): hàm mục tiêu gốc của lời giải s;",
                "Iₐ(s): bằng 1 nếu lời giải s chứa đặc trưng a (cung a), ngược lại bằng 0;",
                "cₐ: chi phí của đặc trưng a; pₐ: số lần a đã bị phạt;",
                "λ: hệ số điều chỉnh mức ảnh hưởng của phạt."])
    t.doan("Bảng 1.4 tóm tắt cách ba metaheuristic thoát khỏi cực tiểu địa phương.")
    t.bang([["Phương pháp", "Cách thoát cực tiểu địa phương", "Tham số chính"],
            ["Tìm kiếm cục bộ có hướng dẫn", "Phạt dần các đặc trưng (cung) của những cực tiểu đã gặp, làm hàm mục tiêu "
             "mở rộng “đẩy” tìm kiếm sang vùng khác", "Hệ số phạt λ"],
            ["Mô phỏng luyện kim", "Nhận lời giải xấu hơn theo xác suất giảm dần", "Nhiệt độ đầu, tốc độ giảm nhiệt"],
            ["Tìm kiếm tabu", "Luôn đi sang lân cận tốt nhất, cấm lặp lại phép biến đổi gần đây",
             "Độ dài danh sách tabu"]],
           [4.2, 7.8, 4.0], "So sánh ba metaheuristic dùng cho bài toán định tuyến")
    t.doan("Không có metaheuristic nào tốt nhất cho mọi bài toán, nên đề tài chọn chiến lược bằng thực nghiệm trên tập "
           "phát triển (Chương 4).")

    t.tieu_de("1.6.5. Gom cụm trước – định tuyến sau", 3)
    t.doan("Với bài toán nhiều tuyến, một hướng tiếp cận cổ điển là **gom cụm trước, định tuyến sau** (cluster-first, "
           "route-second) [49]: chia các điểm thành những nhóm gần nhau về địa lý, giao mỗi nhóm cho một tuyến, rồi giải "
           "từng tuyến riêng. Thuật toán k-means [50] là cách gom cụm phổ biến: lặp lại hai bước – gán mỗi điểm vào tâm "
           "gần nhất và cập nhật tâm bằng trung bình các điểm trong cụm – để cực tiểu tổng bình phương khoảng cách:")
    t.cong_thuc(tx("min ") + SUM(r("c=1"), r("K"), SUM(r("i∈") + s_("C", "c"), None,
                                                       SUP(D(r("x") + SUB(r(""), r("i")) + r("−") + s_("μ", "c"), "‖",
                                                             "‖"), r("2")))))
    t.trong_do(["K: số cụm (trong lập lịch: số ngày của chuyến đi);",
                "C_c: tập điểm thuộc cụm c; xᵢ: tọa độ điểm i; μ_c: tâm của cụm c."])
    t.doan("K-means thuần có thể sinh các cụm lệch kích thước (một ngày quá nhiều điểm, một ngày quá ít); k-means có giới "
           "hạn kích thước [51] thêm ràng buộc số điểm tối đa của mỗi cụm khi gán. Gom cụm trước giúp giảm quãng đường "
           "nhưng có thể bỏ lỡ điểm giá trị cao nằm giữa hai cụm, nên thường được dùng như một phương án để so sánh với "
           "lời giải tối ưu trực tiếp.")

    t.tieu_de("1.6.6. Thư viện Google OR-Tools", 3)
    t.doan("OR-Tools [52] là bộ thư viện tối ưu mã nguồn mở của Google. Thư viện con định tuyến (routing) của OR-Tools cài "
           "đặt sẵn các thành phần ở trên: mô hình nhiều xe có điểm đầu, điểm cuối; đại lượng tích lũy (dimension) cho "
           "thời gian, tiền, số điểm; cửa sổ thời gian và khoảng nghỉ (break) trên từng xe; điểm có thể bỏ qua kèm phạt "
           "(disjunction); cận trên mềm có phạt; các chiến lược tạo lời giải ban đầu (trong đó có parallel cheapest "
           "insertion và path cheapest arc) và các metaheuristic (GLS, mô phỏng luyện kim, tìm kiếm tabu). Người dùng mô "
           "tả bài toán và chọn chiến lược; bộ giải dừng theo giới hạn thời gian hoặc số lời giải. Cách đề tài mô hình "
           "hóa bài toán lập lịch du lịch trên OR-Tools được trình bày ở Chương 2.")

    # ================================================================ 1.7
    t.tieu_de("1.7. Kết luận chương 1", 2)
    t.doan("Chương 1 đã trình bày nền tảng lý thuyết cho đề tài. Trước hết, chương giới thiệu trí tuệ nhân tạo, học máy "
           "và vai trò của chúng trong bài toán gợi ý du lịch – một lĩnh vực có đặc thù khởi đầu lạnh vì phần lớn người "
           "dùng không có lịch sử cá nhân. Tiếp theo, chương tổng quan các hướng tiếp cận của hệ thống gợi ý (dựa trên "
           "nội dung, lọc cộng tác, dựa trên chuỗi và lai) cùng ưu – nhược điểm của từng hướng.")
    t.doan("Với mô-đun gợi ý điểm đến tiếp theo, bài toán được phát biểu dưới dạng học xếp hạng và giải bằng LambdaMART "
           "trên nền cây quyết định tăng cường độ dốc, cho phép kết hợp tín hiệu hành vi tập thể, ngữ cảnh phiên và nội "
           "dung trong cùng một mô hình. Với mô-đun so khớp câu, chương trình bày từ biểu diễn TF-IDF đến kiến trúc "
           "Transformer, các mô hình tiền huấn luyện cho tiếng Việt (PhoBERT, multilingual-e5), kiến trúc bi-encoder với độ tương đồng cosine và cách tinh chỉnh "
           "bằng hàm mất mát MNRL, cùng cách kết hợp so khớp từ vựng với so khớp ngữ nghĩa; chương cũng giới thiệu mô hình "
           "ngôn ngữ lớn và cách cho mô hình gọi công cụ để hạn chế thông tin bịa. Cuối cùng, chương nêu các độ "
           "đo Hit@k, MRR, NDCG@k và nguyên tắc chia dữ liệu tránh rò rỉ. Với phần lập lịch, chương phát biểu bài toán "
           "định hướng và dạng định tuyến có thu thưởng tương đương, trình bày heuristic chèn rẻ nhất, tìm kiếm cục bộ "
           "với các metaheuristic GLS, mô phỏng luyện kim, tìm kiếm tabu, hướng gom cụm trước – định tuyến sau với "
           "k-means có giới hạn kích thước, và thư viện OR-Tools. Đây là cơ sở để Chương 2 trình bày phương pháp đề "
           "xuất, quy trình xây dựng dữ liệu, huấn luyện hai mô-đun và cách tối ưu lịch trình.")


if __name__ == "__main__":
    t = Chuong(1)
    noi_dung(t)
    t.luu(RA)
    print("ghi", RA, "-", t.so_hinh, "hinh,", t.so_bang, "bang,", t.so_ct, "cong thuc")

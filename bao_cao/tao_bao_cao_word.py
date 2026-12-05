# -*- coding: utf-8 -*-
"""
TAO FILE WORD BAO CAO "DU LIEU VA QUY TRINH HUAN LUYEN 2 MO-DUN AI" (khong can thu vien ngoai: .docx = ZIP chua XML).
So lieu lay tu results/ (lan train lai 31/10/2026) va models/nhung_phobert_ba_vung_v2/thong_tin_train.json; hinh lay tu
bao_cao/hinh_bao_cao/ (ve_bieu_do_bao_cao.py).
CHAY (tu thu muc tripbuilder):  python bao_cao/tao_bao_cao_word.py  -> bao_cao/Bao_cao_du_lieu_va_huan_luyen.docx
"""
import os
import struct
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HINH = os.path.join(HERE, "bao_cao", "hinh_bao_cao")
RA = os.path.join(HERE, "bao_cao", "Bao_cao_du_lieu_va_huan_luyen.docx")
EMU_CM = 360000
NOI_DUNG_CM = 16.0                                   # A4 21 cm - le trai 3 cm - le phai 2 cm


# ============================================================================ bo dung OOXML toi gian
class TaiLieu:
    def __init__(self):
        self.than, self.anh, self.so_hinh, self.so_bang = [], [], 0, 0

    @staticmethod
    def _run(chu, dam=False, nghieng=False, co=None, mau=None, ma=False):
        pr = ("<w:b/>" if dam else "") + ("<w:i/>" if nghieng else "") + \
             (f'<w:color w:val="{mau}"/>' if mau else "") + (f'<w:sz w:val="{co}"/><w:szCs w:val="{co}"/>' if co else "") + \
             ('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>' if ma else "")
        return f'<w:r>{f"<w:rPr>{pr}</w:rPr>" if pr else ""}<w:t xml:space="preserve">{escape(chu)}</w:t></w:r>'

    def _runs(self, noi_dung, **kw):
        """noi_dung: chuoi (cho phep **dam** va `ma`) hoac list (chu, dict dinh dang)."""
        if isinstance(noi_dung, list):
            return "".join(self._run(c, **{**kw, **d}) for c, d in noi_dung)
        dam_goc = kw.pop("dam", False)                      # dam cua ca doan (vd hang tieu de bang); **...** dao trang thai
        out, dam, ma, buf = [], dam_goc, False, ""
        i = 0
        while i < len(noi_dung):
            if noi_dung.startswith("**", i):
                out.append(self._run(buf, dam=dam, ma=ma, **kw)) if buf else None
                buf, dam, i = "", not dam, i + 2
                continue
            if noi_dung[i] == "`":
                out.append(self._run(buf, dam=dam, ma=ma, **kw)) if buf else None
                buf, ma, i = "", not ma, i + 1
                continue
            buf += noi_dung[i]
            i += 1
        if buf:
            out.append(self._run(buf, dam=dam, ma=ma, **kw))
        return "".join(out)

    def doan(self, noi_dung, kieu=None, canh=None, sau=None, truoc=None, **kw):
        pp = (f'<w:pStyle w:val="{kieu}"/>' if kieu else "") + \
             (f'<w:spacing w:before="{truoc or 0}" w:after="{sau if sau is not None else 120}"/>' if sau is not None or truoc else "") + \
             (f'<w:jc w:val="{canh}"/>' if canh else "")
        self.than.append(f'<w:p>{f"<w:pPr>{pp}</w:pPr>" if pp else ""}{self._runs(noi_dung, **kw)}</w:p>')

    def tieu_de(self, chu, cap):
        self.doan(chu, kieu=f"Heading{cap}")

    def gach(self, ds, cap=0):
        for x in ds:
            self.than.append(f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="{cap}"/>'
                             f'<w:numId w:val="1"/></w:numPr><w:spacing w:after="60"/><w:jc w:val="left"/></w:pPr>'
                             f'{self._runs(x)}</w:p>')

    def bang(self, dong, rong_cm, tieu_de=None, so_canh_phai=()):
        """dong[0] = tieu de cot; rong_cm = do rong tung cot (cm); so_canh_phai = chi so cot can phai (so lieu)."""
        if tieu_de:
            self.so_bang += 1
            self.doan([(f"Bảng {self.so_bang}. ", {"dam": True}), (tieu_de, {})], kieu="Caption", canh="left")
        tw = [int(c * 567) for c in rong_cm]
        luoi = "".join(f'<w:gridCol w:w="{w}"/>' for w in tw)
        hang = []
        for r, d in enumerate(dong):
            o = []
            for c, (gt, w) in enumerate(zip(d, tw)):
                nen = '<w:shd w:val="clear" w:color="auto" w:fill="E8EEF5"/>' if r == 0 else ""
                canh = "right" if c in so_canh_phai and r > 0 else ("center" if r == 0 else "left")
                o.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{nen}<w:vAlign w:val="center"/></w:tcPr>'
                         f'<w:p><w:pPr>{"<w:keepNext/>" if r < len(dong) - 1 else ""}'   # giu bang lien khoi
                         f'<w:spacing w:before="40" w:after="40"/><w:jc w:val="{canh}"/></w:pPr>'
                         f'{self._runs(str(gt), dam=(r == 0), co=22)}</w:p></w:tc>')
            hang.append(f'<w:tr><w:trPr><w:cantSplit/>{"<w:tblHeader/>" if r == 0 else ""}</w:trPr>{"".join(o)}</w:tr>')
        vien = "".join(f'<w:{v} w:val="single" w:sz="4" w:space="0" w:color="9CA3AF"/>'
                       for v in ("top", "left", "bottom", "right", "insideH", "insideV"))
        self.than.append(f'<w:tbl><w:tblPr><w:tblW w:w="{sum(tw)}" w:type="dxa"/><w:jc w:val="center"/>'
                         f'<w:tblBorders>{vien}</w:tblBorders><w:tblLayout w:type="fixed"/>'
                         f'<w:tblCellMar><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tblCellMar>'
                         f'</w:tblPr><w:tblGrid>{luoi}</w:tblGrid>{"".join(hang)}</w:tbl>')
        self.doan("", sau=60)

    def hinh(self, ten_file, chu_thich, rong_cm=NOI_DUNG_CM):
        f = os.path.join(HINH, ten_file)
        with open(f, "rb") as fh:
            du = fh.read()
        w_px, h_px = struct.unpack(">II", du[16:24])                # kich thuoc PNG (IHDR)
        cx = int(rong_cm * EMU_CM)
        cy = int(cx * h_px / w_px)
        self.anh.append((ten_file, du))
        rid, n = f"rIdHinh{len(self.anh)}", len(self.anh)
        self.so_hinh += 1
        self.than.append(
            f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="40"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{n}" name="Hinh {n}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/>'
            f'</wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="{escape(ten_file)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect">'
            f'<a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
        self.doan([(f"Hình {self.so_hinh}. ", {"dam": True}), (chu_thich, {})], kieu="Caption", canh="center")

    def ngat_trang(self):
        self.than.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def muc_luc(self):
        self.than.append(
            '<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>MỤC LỤC</w:t></w:r></w:p>'
            '<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve">'
            ' TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t>(Mở bằng Word, nhấn chuột phải → Update Field để hiện mục lục.)</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')

    def luu(self, duong):
        NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
              'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
              'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
              'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
              'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
        sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdFooter"/>'
                '<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" '
                'w:header="567" w:footer="567" w:gutter="0"/></w:sectPr>')
        doc = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>{"".join(self.than)}{sect}</w:body></w:document>'
        rels = ['<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
                '<Relationship Id="rIdNum" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
                '<Relationship Id="rIdSettings" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
                '<Relationship Id="rIdFooter" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>']
        rels += [f'<Relationship Id="rIdHinh{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                 f'Target="media/hinh{i + 1}.png"/>' for i in range(len(self.anh))]
        with zipfile.ZipFile(duong, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                       '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                       '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
                       '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                       '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                       '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
                       '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
                       '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
                       '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>')
            z.writestr("_rels/.rels",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                       '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>')
            z.writestr("docProps/core.xml",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                       'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Báo cáo dữ liệu và quy trình huấn luyện</dc:title></cp:coreProperties>')
            z.writestr("word/_rels/document.xml.rels",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       + "".join(rels) + "</Relationships>")
            z.writestr("word/document.xml", doc)
            z.writestr("word/styles.xml", STYLES)
            z.writestr("word/numbering.xml", NUMBERING)
            z.writestr("word/settings.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings '
                       'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:updateFields w:val="true"/>'
                       '<w:defaultTabStop w:val="720"/><w:compat><w:compatSetting w:name="compatibilityMode" '
                       'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>')
            z.writestr("word/footer1.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr '
                       'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
                       '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
                       '<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
            for i, (_, du) in enumerate(self.anh):
                z.writestr(f"word/media/hinh{i + 1}.png", du)


STYLES = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="26"/><w:szCs w:val="26"/><w:lang w:val="vi-VN"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="300" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:jc w:val="center"/><w:spacing w:before="0" w:after="160"/></w:pPr><w:rPr><w:b/><w:sz w:val="34"/><w:szCs w:val="34"/><w:color w:val="1F3B5C"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Subtitle"><w:name w:val="Subtitle"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:jc w:val="center"/><w:spacing w:after="80"/></w:pPr><w:rPr><w:i/><w:color w:val="4B5563"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="360" w:after="160"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/></w:pPr>
<w:rPr><w:b/><w:caps/><w:sz w:val="28"/><w:szCs w:val="28"/><w:color w:val="1F3B5C"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>
<w:rPr><w:b/><w:sz w:val="26"/><w:szCs w:val="26"/><w:color w:val="1F3B5C"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading3"><w:name w:val="heading 3"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="160" w:after="80"/><w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>
<w:rPr><w:b/><w:i/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/><w:qFormat/>
<w:pPr><w:keepNext/><w:spacing w:before="60" w:after="100"/></w:pPr><w:rPr><w:i/><w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="374151"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:pPr><w:ind w:left="720"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/><w:basedOn w:val="Normal"/>
<w:pPr><w:jc w:val="center"/><w:spacing w:after="160"/></w:pPr><w:rPr><w:b/><w:sz w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="60"/></w:pPr><w:rPr><w:b/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/><w:pPr><w:spacing w:after="40"/><w:ind w:left="400"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="GhiChu"><w:name w:val="Ghi chu"/><w:basedOn w:val="Normal"/>
<w:pPr><w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="1D5FA8"/></w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="F1F5FA"/>
<w:ind w:left="200" w:right="200"/><w:spacing w:before="120" w:after="160"/></w:pPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>
<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>'''

NUMBERING = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>
<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="–"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="680" w:hanging="320"/></w:pPr></w:lvl>
<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="◦"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="1100" w:hanging="320"/></w:pPr></w:lvl>
</w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>'''


# ============================================================================ noi dung
def noi_dung(t):
    # ---------------------------------------------------------------- trang bia
    t.doan("", sau=1200)
    t.doan("BÁO CÁO TIẾN ĐỘ ĐỒ ÁN TỐT NGHIỆP", kieu="Subtitle")
    t.doan("DỮ LIỆU VÀ QUY TRÌNH HUẤN LUYỆN HAI MÔ-ĐUN TRÍ TUỆ NHÂN TẠO", kieu="Title")
    t.doan("trong hệ thống gợi ý và lập lịch trình du lịch Việt Nam", kieu="Subtitle")
    t.doan("", sau=600)
    t.doan("Mô-đun 1: Gợi ý điểm đến tiếp theo (LightGBM LambdaMART)", canh="center", sau=60)
    t.doan("Mô-đun 2: So khớp câu mô tả với địa điểm (PhoBERT tinh chỉnh + TF-IDF)", canh="center", sau=1600)
    t.doan("Tháng 10/2026", canh="center", nghieng=True)
    t.ngat_trang()
    t.muc_luc()
    t.ngat_trang()

    # ---------------------------------------------------------------- 1. tong quan
    t.tieu_de("1. Tổng quan", 1)
    t.doan("Hệ thống gợi ý lịch trình du lịch của đề tài gồm hai mô-đun trí tuệ nhân tạo, mỗi mô-đun giải một bài toán "
           "riêng và được huấn luyện, đánh giá độc lập:")
    t.gach(["**Mô-đun 1 – Gợi ý điểm đến tiếp theo:** biết du khách đã đi những điểm nào (theo thứ tự), vào giờ và mùa "
            "nào, xếp hạng các điểm tham quan cùng vùng nên ghé tiếp. Mô hình học từ hành vi của du khách thật (lịch trình "
            "tour của các công ty du lịch và ảnh du lịch có định vị).",
            "**Mô-đun 2 – So khớp câu với địa điểm:** người dùng mô tả mong muốn bằng một câu tiếng Việt tự do (ví dụ "
            "“muốn ngắm hoàng hôn trên biển và ăn hải sản”); hệ thống tìm các địa điểm có mô tả gần nghĩa nhất."])
    t.doan("Báo cáo trình bày cho từng mô-đun: nguồn và cấu trúc dữ liệu, cách chia tập, đặc trưng hoặc kiến trúc mô "
           "hình, quy trình huấn luyện và kết quả đánh giá. Mọi số liệu được báo cáo trên tập kiểm tra không tham gia "
           "huấn luyện lẫn chọn siêu tham số. Hai mô-đun đã được huấn luyện / chấm lại ngày 31/10/2026 và cho kết quả "
           "trùng khớp với các lần trước (mục 4).")
    t.bang([["", "Mô-đun 1: Gợi ý điểm tiếp theo", "Mô-đun 2: So khớp câu"],
            ["Bài toán", "Xếp hạng (learning to rank)", "Truy hồi ngữ nghĩa (semantic retrieval)"],
            ["Mô hình", "LightGBM LambdaMART, 22 đặc trưng", "PhoBERT bi-encoder tinh chỉnh + TF-IDF"],
            ["Dữ liệu chính", "13.122 hành trình, 30.193 lượt ghé", "9.992 câu mô tả (3 vùng), 24.536 câu (toàn quốc)"],
            ["Chỉ số chính", "NDCG@10 = 0,651", "nDCG@5 = 0,608 (câu người dùng)"],
            ["Mốc so sánh tốt nhất", "Markov: 0,582", "PhoBERT gốc + TF-IDF: 0,584"],
            ["Thời gian huấn luyện", "≈ 5 phút (CPU, đo thực tế)", "≈ 1,5 giờ GPU (ước tính: 6 epoch × ≈ 15 phút)"]],
           [3.6, 6.2, 6.2], "Tóm tắt hai mô-đun")

    # ---------------------------------------------------------------- 2. mo-dun 1
    t.tieu_de("2. Mô-đun 1: Gợi ý điểm đến tiếp theo", 1)
    t.tieu_de("2.1. Phát biểu bài toán", 2)
    t.doan("Cho một hành trình trong ngày gồm k điểm đã ghé theo thứ tự (p₁, …, pₖ), giờ hiện tại và tháng đi, mô hình "
           "chấm điểm mọi địa điểm cùng vùng chưa ghé và xếp hạng chúng; đáp án đúng là điểm du khách thật đã ghé tiếp "
           "theo (pₖ₊₁). Mỗi hành trình gồm n điểm sinh ra n − 1 lần dự đoán (k = 1, …, n − 1). Trung bình mỗi lần dự "
           "đoán có 69 ứng viên. Đây là bài toán xếp hạng nên mô hình được tối ưu trực tiếp cho thứ tự (LambdaMART) và "
           "đánh giá bằng các chỉ số xếp hạng Hit@k, MRR, NDCG@10.")

    t.tieu_de("2.2. Dữ liệu", 2)
    t.doan("Dữ liệu huấn luyện nằm trong thư mục `du_lieu_train/toan_quoc/`, được tạo bởi `xu_ly/tao_du_lieu_toan_quoc.py` "
           "từ dữ liệu thu thập. Có ba nhóm dữ liệu:")
    t.tieu_de("a) Hành trình thật – phần cốt lõi", 3)
    t.bang([["Nguồn", "Số hành trình", "Ý nghĩa"],
            ["Lịch trình tour của 15 công ty du lịch", "9.476", "Kinh nghiệm chuyên môn về thứ tự tham quan hợp lý"],
            ["Ảnh du lịch YFCC (Flickr, có tọa độ và giờ chụp)", "2.992", "Hành vi tự túc thật: chụp ở đâu, lúc mấy giờ"],
            ["Ảnh Wikimedia Commons", "654", "Như YFCC, nguồn ảnh giấy phép mở"],
            ["Tổng", "13.122", "3.377 người / nhóm tour, 33 vùng"]],
           [6.4, 2.6, 7.0], "Nguồn hành trình của mô-đun 1", so_canh_phai=(1,))
    t.doan("Mỗi hành trình là một ngày đi. Hai tệp chính:")
    t.gach(["`hanh_trinh.csv` (13.122 dòng, 12 cột): mã hành trình, nguồn (tour / yfcc / commons), người hoặc nhóm tour, "
            "công ty, đường dẫn tour, vùng, số điểm, ngày thật (chỉ dữ liệu ảnh) và **cột tap** (A / B / C).",
            "`luot_ghe.csv` (30.193 dòng, 6 cột): mã hành trình, **thứ tự** ghé, mã địa điểm, giờ đến – rời, số ảnh. Thứ tự "
            "ghé là tín hiệu mô hình học. Với ảnh, giờ là giờ chụp thật; với tour, giờ chỉ giữ thứ tự (lịch tour thường "
            "không ghi giờ). Bổ sung `luot_ghe_gio_tour.csv`: 3.863 lượt ghé có giờ thật trích từ văn bản tour."])
    t.tieu_de("b) Thông tin địa điểm", 3)
    t.doan("`data_vn/toan_quoc/dia_diem_day_du.csv` gồm 1.301 địa điểm, 88 cột: tọa độ, nhóm loại, 12 nhãn chủ đề (biển, "
           "núi, tâm linh, …), số nguồn xác nhận, có trang Wikipedia hay không, số quán ăn và điểm tham quan xung quanh "
           "(OpenStreetMap / Overture Maps), thời gian tham quan ước tính.")
    t.tieu_de("c) Văn bản mô tả", 3)
    t.doan("`tai_lieu_dia_diem.jsonl` (1.149 địa điểm, ghép từ câu mô tả tour **chỉ thuộc tập huấn luyện**) và "
           "`wikipedia_dia_diem.jsonl` (528 địa điểm) – dùng để tính độ giống nội dung giữa ứng viên và các điểm đã đi.")
    t.tieu_de("d) Chia tập dữ liệu và chống rò rỉ", 3)
    t.bang([["Tập", "Tỉ lệ", "Hành trình", "Lần dự đoán", "Vai trò"],
            ["A", "60 %", "7.872", "9.112", "Huấn luyện; tính mọi thống kê hành vi"],
            ["B", "20 %", "2.626", "2.927", "Chọn siêu tham số, dừng sớm"],
            ["C", "20 %", "2.624", "2.994", "Kiểm tra – báo cáo đúng một lần"]],
           [1.4, 1.6, 2.4, 2.6, 8.0], "Chia tập theo người / nhóm tour", so_canh_phai=(1, 2, 3))
    t.gach(["Chia **theo người hoặc nhóm tour**, không chia theo dòng: các tour gần trùng nhau của cùng công ty hay các ngày "
            "của cùng một người chụp ảnh không rơi vào hai tập khác nhau.",
            "Mọi thống kê hành vi (xác suất chuyển, đi cùng chuyến, độ phổ biến) chỉ tính từ tập A. Riêng các mẫu huấn "
            "luyện trong A dùng thống kê **out-of-fold** 5 phần theo nhóm, để một hành trình không “nhìn thấy” chính nó.",
            "Mô tả địa điểm chỉ ghép từ câu tour thuộc tập huấn luyện."])

    t.tieu_de("2.3. Đặc trưng", 2)
    t.doan("Mỗi cặp (tình huống, ứng viên) được mô tả bởi 22 đặc trưng. Bảng 4 liệt kê theo nhóm kèm mức đóng góp (tổng "
           "gain của LightGBM, trung bình 3 seed); Hình 1 thể hiện 12 đặc trưng lớn nhất.")
    t.bang([["Nhóm", "Đặc trưng", "Ý nghĩa", "Gain"],
            ["Hành vi tập thể", "cung_chuyen", "Xác suất ứng viên nằm cùng hành trình với các điểm đã đi", "38,1 %"],
            ["", "chuyen", "Markov P(ứng viên | điểm vừa ghé)", "27,3 %"],
            ["", "pho_bien", "Số người / đoàn từng ghé", "5,7 %"],
            ["", "chuyen_dem", "Số lần chuyển tiếp thật", "2,9 %"],
            ["Thích nghi phiên", "da_ghe_truoc", "Đã có trong những ngày trước của chuyến", "9,5 %"],
            ["", "cos_noi_dung, cos_max", "Mô tả giống các điểm đã đi (TF-IDF)", "7,3 %"],
            ["Không gian", "kc_hang, kc_km", "Khoảng cách tới điểm vừa ghé", "5,1 %"],
            ["Thời gian", "mua_khop, gio_khop", "Hợp mùa, hợp giờ ghé thường thấy", "2,2 %"],
            ["Thuộc tính, ngữ cảnh", "10 đặc trưng còn lại", "Nhãn chủ đề, Wikipedia, dịch vụ xung quanh, …", "< 2 %"]],
           [3.0, 3.6, 7.2, 2.2], "Các nhóm đặc trưng của mô-đun 1", so_canh_phai=(3,))
    t.hinh("h1_03_dac_trung.png", "Độ quan trọng đặc trưng (gain) của mô hình LightGBM", 15.0)
    t.doan("Khoảng 74 % quyết định của mô hình đến từ hành vi tập thể của du khách, 17 % từ thích nghi theo phiên hiện "
           "tại; khoảng cách chỉ chiếm khoảng 5 %, nên mô hình không đơn thuần chọn điểm gần nhất.")

    t.tieu_de("2.4. Mô hình và quy trình huấn luyện", 2)
    t.doan("Mô hình là **LightGBM LambdaMART** (`LGBMRanker`, objective = lambdarank): một tập cây quyết định tăng cường "
           "gradient, tối ưu trực tiếp thứ tự xếp hạng. Mã nguồn: `train/huong1_hanh_vi/train_hanh_vi_toan_quoc.py`. "
           "Quy trình gồm 7 bước, toàn bộ ghi nhật ký (cấu hình, phiên bản thư viện, mã băm dữ liệu, thời gian):")
    t.bang([["Bước", "Nội dung"],
            ["1–3", "Nạp dữ liệu, tính thống kê hành vi trên A (out-of-fold cho mẫu A), sinh mẫu và 22 đặc trưng"],
            ["4", "Dò lưới 18 cấu hình siêu tham số trên B (seed 0)"],
            ["5", "Huấn luyện cuối trên A với cấu hình đã chọn, 3 seed, dừng sớm trên B"],
            ["6", "Đánh giá một lần trên C; so với 6 phương pháp cơ sở và 3 biến thể bỏ đặc trưng"],
            ["7", "Huấn luyện bản dùng trong ứng dụng trên A + B + C với cùng cấu hình"]],
           [1.6, 14.4], "Quy trình huấn luyện mô-đun 1")
    t.bang([["Siêu tham số", "Giá trị"],
            ["Lưới dò trên B", "num_leaves ∈ {7, 15, 31}; learning_rate ∈ {0,05; 0,1}; min_child_samples ∈ {20, 50, 100}"],
            ["Cấu hình được chọn", "num_leaves = 7, learning_rate = 0,05, min_child_samples = 50 (NDCG@10 trên B = 0,642)"],
            ["Cố định", "n_estimators = 1.500, subsample = 0,8, colsample_bytree = 0,8, reg_lambda = 1,0"],
            ["Dừng sớm", "50 vòng không tăng NDCG@10 trên B; số cây tốt nhất 507 / 404 / 285 (seed 0 / 1 / 2)"]],
           [4.0, 12.0], "Siêu tham số của mô-đun 1")
    t.hinh("h1_06_luoi_sieu_tham_so.png", "Kết quả dò 18 cấu hình siêu tham số trên tập B", 14.5)
    t.hinh("h1_04_duong_hoc.png", "Đường học: NDCG@10 trên B theo số cây, 3 seed (chấm tròn = điểm dừng sớm)", 15.0)

    t.tieu_de("2.5. Kết quả trên tập kiểm tra C", 2)
    t.bang([["Phương pháp", "Hit@1", "Hit@10", "MRR", "NDCG@10"],
            ["LightGBM (mô hình đề tài)", "0,428", "0,894", "0,580", "0,651"],
            ["Markov (điểm trước → sau)", "0,376", "0,812", "0,519", "0,582"],
            ["Hay đi cùng chuyến", "0,305", "0,827", "0,470", "0,549"],
            ["Phổ biến", "0,202", "0,724", "0,368", "0,442"],
            ["Nội dung (TF-IDF)", "0,204", "0,667", "0,343", "0,407"],
            ["Gần nhất", "0,118", "0,485", "0,238", "0,279"]],
           [6.4, 2.4, 2.4, 2.4, 2.4], "Kết quả mô-đun 1 trên C (2.994 lần dự đoán; LightGBM trung bình 3 seed)",
           so_canh_phai=(1, 2, 3, 4))
    t.hinh("h1_01_so_sanh_moc.png", "So sánh NDCG@10 của LightGBM với các phương pháp cơ sở trên tập C", 15.0)
    t.doan("LightGBM vượt phương pháp cơ sở tốt nhất (Markov) 0,069 NDCG@10 và vượt xếp hạng theo độ phổ biến 0,209. "
           "Thí nghiệm bỏ đặc trưng (Hình 5) cho thấy phần **thích nghi trong phiên** đóng góp nhiều nhất (bỏ đi giảm "
           "còn 0,601); bỏ đặc trưng nội dung giảm còn 0,638.")
    t.hinh("h1_02_ablation.png", "Thí nghiệm bỏ từng nhóm đặc trưng (thanh sai số: độ lệch chuẩn qua 3 seed)", 15.0)
    t.hinh("h1_05_theo_nguon.png", "Kết quả theo nguồn dữ liệu trên tập C", 15.0)
    t.doan("Theo nguồn, mô hình đạt 0,688 trên lịch trình tour và 0,453 trên ảnh YFCC. Trên ảnh Commons (chỉ 61 mẫu), "
           "mô hình không vượt phương pháp “gần nhất” (0,393 so với 0,426) – mẫu quá ít để kết luận.")

    # ---------------------------------------------------------------- 3. mo-dun 2
    t.tieu_de("3. Mô-đun 2: So khớp câu với địa điểm", 1)
    t.tieu_de("3.1. Phát biểu bài toán", 2)
    t.doan("Cho một câu người dùng viết tự do bằng tiếng Việt, xếp hạng các địa điểm (trong một vùng hoặc cả nước) theo "
           "mức độ gần nghĩa giữa câu và tài liệu mô tả của địa điểm. Mỗi địa điểm có một tài liệu gồm tên, loại và các "
           "câu mô tả lấy từ lịch trình tour, Wikipedia, trang giới thiệu. Câu và tài liệu được mã hóa thành vector 768 "
           "chiều bằng cùng một mô hình (bi-encoder); điểm khớp là độ tương đồng cosine.")

    t.tieu_de("3.2. Dữ liệu", 2)
    t.doan("Ý tưởng chính: trong lịch trình tour, mỗi câu mô tả một hoạt động tại một địa điểm cụ thể. **Che tên địa "
           "điểm** trong câu (thay bằng “[địa điểm]”) thì được một cặp (câu mô tả hoạt động → địa điểm đúng). Mô hình học "
           "từ các cặp này phải hiểu nghĩa hoạt động (“đi cáp treo”, “ngắm hoàng hôn”) thay vì dựa vào tên riêng, nhờ "
           "đó áp dụng được cho câu người dùng.")
    t.bang([["Tệp", "Dòng", "Cột", "Vai trò"],
            ["`ba_vung/du_lieu_train_cosine.jsonl`", "9.992", "11", "Dữ liệu huấn luyện mô hình dùng trong ứng dụng"],
            ["`toan_quoc/cau_mo_ta.jsonl`", "24.536", "5", "Câu mô tả tour toàn quốc; đánh giá trên tập test"],
            ["`toan_quoc/tai_lieu_dia_diem.jsonl`", "1.149", "5", "Tài liệu địa điểm toàn quốc (chỉ từ câu train)"],
            ["`ba_vung/cau_hoi_nguoi_dung_ba_vung.json`", "121", "4", "Câu người dùng có nhãn: dev 41, test 80"]],
           [6.6, 1.8, 1.4, 6.2], "Dữ liệu của mô-đun 2", so_canh_phai=(1, 2))
    t.doan("Tệp huấn luyện chính `du_lieu_train_cosine.jsonl` gồm 9.992 câu về 142 địa điểm và 20 khách sạn của Đà Nẵng – "
           "Hội An (6.037 câu) và Huế (3.955 câu); 8.368 câu tiếng Việt, 1.624 câu tiếng Anh; chia train 6.150 / val 1.276 / "
           "test 2.566 theo nhóm nguồn. Nguồn câu: Wikipedia 2.531, trang mô tả địa điểm 1.977, lịch trình tour 1.954, "
           "đánh giá khách sạn 1.855 và các nguồn khác. 11 cột:")
    t.bang([["Cột", "Ý nghĩa"],
            ["loai, ma", "Loại (địa điểm / khách sạn) và mã – nhãn đúng của câu"],
            ["ten, vung, nhom_dd", "Tên, vùng, loại địa điểm"],
            ["cau_goc", "Câu gốc, ví dụ: “Quý khách đi cáp treo, tham quan Vườn Tháp Tổ, Chùa Hoa Yên”"],
            ["cau_che", "Câu đã che tên: “quý khách đi cáp treo tham quan vườn tháp tổ [địa điểm]”"],
            ["ngon_ngu, nguon", "Tiếng Việt / tiếng Anh; nguồn của câu"],
            ["tai_lieu", "Tài liệu mô tả địa điểm (phía được so khớp)"],
            ["tap", "train / val / test"]],
           [4.2, 11.8], "Các cột của tệp huấn luyện mô-đun 2")
    t.doan("Bộ câu người dùng gồm các câu do người dùng viết với địa điểm phù hợp được gán nhãn, ví dụ “muốn ngắm tượng "
           "Phật Bà cao nhất nhìn ra biển” → Chùa Linh Ứng Bãi Bụt. Tập dev (41 câu) dùng chọn trọng số kết hợp; tập test "
           "(80 câu) chỉ dùng báo cáo.")

    t.tieu_de("3.3. Mô hình và quy trình huấn luyện", 2)
    t.gach(["**Mô hình gốc:** `bkai-foundation-models/vietnamese-bi-encoder` – PhoBERT-base đã được tinh chỉnh cho truy hồi "
            "tiếng Việt (≈ 135 triệu tham số, vector 768 chiều, tách từ bằng pyvi).",
            "**Hàm mất mát:** Multiple Negatives Ranking Loss với bộ ba (câu đã che tên, câu khác của cùng địa điểm, câu của "
            "địa điểm khác cùng vùng – ưu tiên cùng loại để làm mẫu âm khó). Mỗi lô chỉ chứa các địa điểm khác nhau.",
            "**Tài liệu địa điểm:** tên + loại + tối đa 40 câu thuộc tập train của địa điểm đó.",
            "**Môi trường:** Google Colab, GPU T4; mã nguồn `train/colab/train_cosine_colab.py` (bản chạy trên máy: "
            "`train/huong2_cosine/train_ba_vung.py`). Mô hình kết quả: `models/nhung_phobert_ba_vung_v2/`."])
    t.bang([["Tham số", "Giá trị"], ["Số epoch", "6 (chọn epoch theo MRR trên val)"], ["Learning rate", "2 × 10⁻⁵"],
            ["Batch size", "32"], ["Độ dài câu tối đa", "128 token"], ["Seed", "0"],
            ["Thêm câu khách sạn", "Có (1.855 câu)"]], [5.0, 11.0], "Siêu tham số tinh chỉnh PhoBERT")
    t.bang([["Epoch", "1", "2", "3", "4", "5", "6"],
            ["Loss huấn luyện", "3,322", "2,459", "1,980", "1,623", "1,389", "1,265"],
            ["MRR trên val", "0,349", "0,352", "0,367", "0,372", "0,374", "0,376"]],
           [4.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], "Quá trình tinh chỉnh (ghi trong thong_tin_train.json của mô hình)",
           so_canh_phai=(1, 2, 3, 4, 5, 6))
    t.doan("**Kết hợp với TF-IDF (tìm kiếm lai):** điểm cuối = a × z(cosine PhoBERT) + (1 − a) × z(cosine TF-IDF), trong đó "
           "z là chuẩn hóa theo phạm vi tìm. PhoBERT nắm nghĩa của câu kể cả khi không trùng từ; TF-IDF nắm từ khóa trùng. "
           "Trọng số a được chọn trên tập dev / val (a = 0,8). Mỗi địa điểm có thể biểu diễn bằng 1 vector (cả tài liệu) "
           "hoặc nhiều vector (từng câu, lấy cosine lớn nhất). Có thể xếp hạng lại 10 kết quả đầu bằng cross-encoder "
           "bge-reranker-v2-m3 (tùy chọn).")

    t.tieu_de("3.4. Kết quả trên tập kiểm tra", 2)
    t.doan("Đánh giá trên hai loại câu: 3.634 câu mô tả tour thuộc tập test toàn quốc (MRR, xếp hạng trong cùng vùng) và "
           "80 câu người dùng thật (nDCG@5). Các mô hình nhúng khác được thử với cùng cách kết hợp TF-IDF.")
    t.bang([["Phương pháp", "MRR (câu tour)", "nDCG@5 (câu người dùng)"],
            ["Chỉ TF-IDF (từ khóa)", "0,641", "0,498"],
            ["PhoBERT gốc (bkai) + TF-IDF", "0,696", "0,584"],
            ["e5 + TF-IDF", "0,689", "0,573"],
            ["bge-m3 + TF-IDF", "0,698", "0,578"],
            ["AITeamVN + TF-IDF", "0,692", "0,559"],
            ["PhoBERT tinh chỉnh toàn quốc (C) + TF-IDF", "0,731", "0,595"],
            ["PhoBERT tinh chỉnh (A, dùng trong ứng dụng) + TF-IDF", "0,696", "0,608"]],
           [9.0, 3.4, 3.6], "So sánh mô hình nhúng câu trên tập test", so_canh_phai=(1, 2))
    t.hinh("h2_01_so_sanh_mo_hinh.png", "So sánh các mô hình nhúng câu trên câu người dùng và câu tour", 16.0)
    t.doan("Tinh chỉnh PhoBERT tăng nDCG@5 trên câu người dùng từ 0,584 lên 0,608 so với PhoBERT gốc, và cao nhất trong "
           "các mô hình đã thử. Kết hợp TF-IDF có lợi cho mọi mô hình. Mô hình C (tinh chỉnh trên dữ liệu toàn quốc) mạnh "
           "hơn trên câu tour (0,731) nhưng kém hơn trên câu người dùng (0,595), nên ứng dụng dùng mô hình A. Kết quả "
           "chấm lại mô hình A ngày 31/10/2026 (Hình 7) trùng với số liệu trên.")
    t.hinh("h2_02_cham_lai_mo_hinh_app.png", "Chấm lại mô hình của ứng dụng: các cách biểu diễn và kết hợp TF-IDF", 16.0)

    # ---------------------------------------------------------------- 4. tai lap
    t.tieu_de("4. Tính tái lập", 1)
    t.gach(["Mô-đun 1 được huấn luyện lại toàn bộ ngày 31/10/2026 (≈ 5 phút): mô hình báo cáo trùng **từng byte** với bản "
            "trước, bảng kết quả trên C và độ quan trọng đặc trưng không đổi.",
            "Mô-đun 2 được chấm lại trên GPU (≈ 5 phút) bằng `train/huong2_cosine/train_toan_quoc.py --chi A`: MRR 0,696 và "
            "nDCG@5 0,608, trùng số đã báo cáo. Việc tinh chỉnh lại PhoBERT (ước tính ≈ 1,5 giờ GPU) chưa thực hiện lại.",
            "Mọi tệp dữ liệu huấn luyện nằm trong `du_lieu_train/`; kết quả trong `results/`; mô hình trong `models/`; mỗi "
            "lần huấn luyện mô-đun 1 ghi nhật ký kèm mã băm dữ liệu (`results/hanh_vi_toan_quoc_nhat_ky.md`)."])
    t.bang([["Mô-đun", "Lệnh (chạy từ thư mục tripbuilder)", "Đầu ra"],
            ["1", "python train/huong1_hanh_vi/train_hanh_vi_toan_quoc.py", "models/lgbm_hanh_vi_toan_quoc*.txt, results/hanh_vi_toan_quoc.md"],
            ["2 (huấn luyện)", "train/colab/train_cosine_colab.ipynb trên Google Colab", "models/nhung_phobert_ba_vung_v2/"],
            ["2 (đánh giá)", "python train/huong2_cosine/train_toan_quoc.py --chi A", "results/cosine_toan_quoc*.csv"],
            ["Biểu đồ", "python bao_cao/ve_bieu_do_bao_cao.py", "bao_cao/hinh_bao_cao/*.png"]],
           [2.6, 7.4, 6.0], "Lệnh tái lập")

    # ---------------------------------------------------------------- 5. han che
    t.tieu_de("5. Hạn chế và hướng tiếp theo", 1)
    t.gach(["**Dữ liệu mô-đun 1 thiên về tour** (72 % hành trình): phản ánh cách công ty thiết kế lịch trình nhiều hơn sở "
            "thích cá nhân; kết quả trên dữ liệu ảnh tự túc thấp hơn (0,453).",
            "**Hành trình ngắn** (trung vị 2 điểm / ngày) và **giờ của tour không có thật**, nên đặc trưng giờ gần như "
            "không đóng góp (0,5 %).",
            "**Dữ liệu dồn vào các vùng lớn** (Hà Nội, TP.HCM, Nha Trang, Đà Nẵng – Hội An); vùng nhỏ có rất ít hành trình.",
            "**Mô-đun 2 được tinh chỉnh trên dữ liệu 3 vùng** nhưng áp dụng cho 32 vùng; tập câu người dùng có nhãn nhỏ "
            "(80 câu test) nên chênh lệch giữa các cấu hình dưới 0,02 chưa đủ để kết luận.",
            "**Hướng tiếp theo:** thu thập dữ liệu người dùng thật qua ứng dụng (thao tác chọn / thích / bỏ, câu tìm kiếm) "
            "để đánh giá trong bối cảnh thật và mở rộng tập câu người dùng có nhãn."])


if __name__ == "__main__":
    tl = TaiLieu()
    noi_dung(tl)
    tl.luu(RA)
    print("ghi", RA, "|", tl.so_bang, "bang,", tl.so_hinh, "hinh")

# -*- coding: utf-8 -*-
"""
DUNG BAO CAO DO AN HOAN CHINH (23/11/2026) theo dinh dang bao cao DATN mau (bia, tom tat, loi noi dau, loi cam on, cam
doan, muc luc, danh sach hinh / bang, ky hieu viet tat, MO DAU, 4 chuong, KET LUAN, TAI LIEU THAM KHAO).

- DOC (khong sua): bao_cao/Chuong_1_Co_so_ly_thuyet.docx (ban da gop 4 chuong) + bao_cao/Tai_lieu_tham_khao.docx
- GHI:  bao_cao/Bao_cao_do_an_tot_nghiep.docx
- Viec lam: luoc phan bo cau hoi nguoi dung / muc chua co ket qua, them mau du lieu tour toan quoc that (doc tu
  du_lieu_train/toan_quoc, data_tour, data_vn/toan_quoc) + quy trinh tu du lieu tho den du lieu huan luyen, danh lai so
  hinh / bang / muc, trich dan [n] -> lien ket toi tai lieu tham khao, chia section (bia / phan dau so La Ma / noi dung so
  A Rap), header "Ten de tai", footer "Sinh vien thuc hien ... Huong dan ... so trang".
- Muc luc / danh sach hinh / bang la truong TOC: cap nhat bang Word (cap_nhat_word.ps1) hoac F9 trong Word.

CHAY (tu thu muc tripbuilder):  python bao_cao/tao_bao_cao_hoan_chinh.py
"""
import copy
import csv
import json
import os
import re
import sys
import zipfile
from xml.sax.saxutils import escape

from lxml import etree

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BC = os.path.join(GOC, "bao_cao")
NGUON = os.path.join(BC, "Chuong_1_Co_so_ly_thuyet.docx")
NGUON_TLTK = os.path.join(BC, "Tai_lieu_tham_khao.docx")
RA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BC, "Bao_cao_do_an_tot_nghiep.docx")

# ------------------------------------------------------------------ thong tin bia (o [..] = can dien, to vang)
TEN_DE_TAI = "Xây dựng hệ thống AI lập lịch trình du lịch cá nhân hóa dựa trên sở thích và tối ưu đa ràng buộc"
SV, MSSV, LOP, GVHD = "[Họ và tên sinh viên]", "[Mã số sinh viên]", "[Lớp]", "[Học vị, họ tên người hướng dẫn]"
TRUONG, KHOA, NGANH = "TRƯỜNG ĐẠI HỌC KIẾN TRÚC ĐÀ NẴNG", "KHOA CÔNG NGHỆ THÔNG TIN", "CÔNG NGHỆ THÔNG TIN"
NOI_NGAY = "Đà Nẵng, 12/2026"
CHO_DIEN = (SV, MSSV, LOP, GVHD, "[Chèn logo trường]")

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "v": "urn:schemas-microsoft-com:vml",
    "o": "urn:schemas-microsoft-com:office:office",
    "w10": "urn:schemas-microsoft-com:office:word",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
W = NS["w"]
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
ND_RONG = 9071                                            # A4 11906 - trai 1701 - phai 1134 (dxa)
canh_bao = []


def q(t):
    p, n = t.split(":")
    return "{%s}%s" % (NS[p], n)


def X(s):
    """chuoi XML (dung tien to w:, r:, v:, o:) -> phan tu lxml."""
    dn = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items())
    return etree.fromstring(f"<goc {dn}>{s}</goc>")[0]


# ====================================================================== dung doan / bang (chuoi XML)
def r_(chu, b=False, i=False, u=False, sz=None, font=None, mau=None, caps=False, hl=None):
    pr = ""
    if font:
        pr += f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}"/>'
    pr += ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + ("<w:caps/>" if caps else "")
    if mau:
        pr += f'<w:color w:val="{mau}"/>'
    if sz:
        pr += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if hl:
        pr += f'<w:highlight w:val="{hl}"/>'
    if u:
        pr += '<w:u w:val="single"/>'
    return f'<w:r>{f"<w:rPr>{pr}</w:rPr>" if pr else ""}<w:t xml:space="preserve">{escape(chu)}</w:t></w:r>'


def runs(chu, **kw):
    """**dam** dao dam; cac o can dien (CHO_DIEN) to vang."""
    out, dam = [], kw.pop("b", False)
    for k, phan in enumerate(chu.split("**")):
        dam_k = dam if k % 2 == 0 else not dam
        mau_cho = "(" + "|".join(re.escape(c) for c in CHO_DIEN) + ")"
        for m in re.split(mau_cho, phan):
            if m:
                out.append(r_(m, b=dam_k, hl="yellow" if m in CHO_DIEN else None, **kw))
    return "".join(out)


def p_(noi_dung="", kieu=None, canh=None, thut=True, truoc=None, sau=None, dong=None, giu=False, ngat_trang=False,
       so_dau=False, raw=False, **kw):
    pp = f'<w:pStyle w:val="{kieu}"/>' if kieu else ""
    pp += ("<w:keepNext/>" if giu else "") + ("<w:pageBreakBefore/>" if ngat_trang else "")
    if so_dau:
        pp += '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
    if truoc is not None or sau is not None or dong is not None:
        pp += "<w:spacing" + (f' w:before="{truoc}"' if truoc is not None else "") + \
              (f' w:after="{sau}"' if sau is not None else "") + \
              (f' w:line="{dong}" w:lineRule="auto"' if dong is not None else "") + "/>"
    if thut and not kieu and not so_dau and canh in (None, "both"):
        pp += '<w:ind w:firstLine="567"/>'
    if canh:
        pp += f'<w:jc w:val="{canh}"/>'
    noi = noi_dung if raw else runs(noi_dung, **kw)
    return f'<w:p>{f"<w:pPr>{pp}</w:pPr>" if pp else ""}{noi}</w:p>'


def bullet(chu, **kw):
    return p_(chu, kieu="ListParagraph", so_dau=True, sau=60, **kw)


def chu_thich(loai, nhan, tieu_de):
    """loai: 'Hình' | 'Bảng'; nhan vd '2.N1' (so tam, danh lai o buoc danh so)."""
    kieu = "ChuThichHinh" if loai == "Hình" else "ChuThichBang"
    return (f'<w:p><w:pPr><w:pStyle w:val="{kieu}"/>{"<w:keepNext/>" if loai == "Bảng" else ""}</w:pPr>'
            f'{r_(f"{loai} {nhan}. ", b=True)}{r_(tieu_de)}</w:p>')


def bang(dau, dong_ds, rong, canh=None, sz=22, mono=(), sz_mono=18):
    """dau: tieu de cot; dong_ds: list dong (list chuoi); rong: do rong cot (dxa); mono: cot dung Consolas."""
    assert abs(sum(rong) - min(sum(rong), ND_RONG)) < 2 and sum(rong) <= ND_RONG, sum(rong)
    canh = canh or ["left"] * len(dau)
    vien = "".join(f'<w:{c} w:val="single" w:sz="4" w:space="0" w:color="9CA3AF"/>'
                   for c in ("top", "left", "bottom", "right", "insideH", "insideV"))

    def o(chu, w, j, dau_bang=False, mo=False):
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="E8EEF5"/>' if dau_bang else ""
        doan = "".join(
            f'<w:p><w:pPr>{"<w:keepNext/>" if dau_bang else ""}<w:spacing w:before="30" w:after="30" w:line="252" '
            f'w:lineRule="auto"/><w:jc w:val="{"center" if dau_bang else j}"/></w:pPr>'
            f'{r_(dong, b=dau_bang, sz=sz_mono if mo else sz, font="Consolas" if mo else None)}</w:p>'
            for dong in (str(chu).split("\n") or [""]))
        return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>{doan}</w:tc>'

    hang = [f'<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>'
            + "".join(o(c, w, "center", True) for c, w in zip(dau, rong)) + "</w:tr>"]
    for d in dong_ds:
        hang.append('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
                    + "".join(o(c, w, j, mo=k in mono) for k, (c, w, j) in enumerate(zip(d, rong, canh))) + "</w:tr>")
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{sum(rong)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{vien}'
            f'</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/>'
            f'<w:right w:w="80" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" '
            f'w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>'
            + "".join(f'<w:gridCol w:w="{w}"/>' for w in rong) + "</w:tblGrid>" + "".join(hang) + "</w:tbl>")


def h_(chu, cap):
    return f'<w:p><w:pPr><w:pStyle w:val="Heading{cap}"/></w:pPr>{r_(chu)}</w:p>'


def truong_toc(lenh, goi_y):
    return (f'<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve">'
            f' {escape(lenh)} </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'{r_(goi_y, i=True)}<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


# ====================================================================== thao tac tren than tai lieu
def chu_cua(e):
    return "".join(t.text or "" for t in e.iter(q("w:t")))


def kieu_cua(e):
    s = e.find(q("w:pPr") + "/" + q("w:pStyle"))
    return s.get(q("w:val")) if s is not None else ""


class Than:
    def __init__(self, body):
        self.body = body

    def ds(self):
        return [c for c in self.body if c.tag != q("w:sectPr")]

    def tim(self, dau, kieu=None, sau=None, bat_buoc=True):
        ds = self.ds()
        k0 = ds.index(sau) + 1 if sau is not None else 0
        for e in ds[k0:]:
            if chu_cua(e).strip().startswith(dau) and (kieu is None or kieu_cua(e) == kieu):
                return e
        if bat_buoc:
            raise ValueError(f"khong tim thay doan bat dau bang: {dau!r}")
        return None

    def tim_hang(self, dau):
        for tr in self.body.iter(q("w:tr")):
            if chu_cua(tr).strip().startswith(dau):
                return tr
        raise ValueError(f"khong tim thay hang bang: {dau!r}")

    def xoa_khoang(self, dau, het):
        """xoa tu phan tu dau den TRUOC phan tu het."""
        ds = self.ds()
        a, b = ds.index(dau), ds.index(het)
        assert a < b, (chu_cua(dau)[:40], chu_cua(het)[:40])
        for e in ds[a:b]:
            self.body.remove(e)
        return b - a

    def chen_sau(self, e, xmls):
        for x in reversed(xmls):
            e.addnext(X(x) if isinstance(x, str) else x)

    def chen_truoc(self, e, xmls):
        for x in xmls:
            e.addprevious(X(x) if isinstance(x, str) else x)


def thay(e, cu, moi, bat_buoc=True):
    """thay chuoi con (co the trai qua nhieu run) - giu dinh dang run dau tien."""
    ts = list(e.iter(q("w:t")))
    toan = "".join(t.text or "" for t in ts)
    i = toan.find(cu)
    if i < 0:
        if bat_buoc:
            raise ValueError(f"khong thay {cu!r} trong {toan[:80]!r}")
        return False
    j, vt, xong = i + len(cu), 0, False
    for t in ts:
        s = t.text or ""
        a, b = vt, vt + len(s)
        vt = b
        if b <= i or a >= j:
            continue
        lo, hi = max(i, a) - a, min(j, b) - a
        t.text = s[:lo] + (moi if not xong else "") + s[hi:]
        t.set(XML_SPACE, "preserve")
        xong = True
    return True


def dat_chu(e, chu_moi):
    """thay toan bo noi dung doan bang mot run (giu pPr, giu rPr cua run dau neu khong dam)."""
    r0 = e.find(".//" + q("w:r"))
    rpr = r0.find(q("w:rPr")) if r0 is not None else None
    if rpr is not None and rpr.find(q("w:b")) is not None:
        rpr = None                                         # run dau la nhan dam (vd "Bảng 4.19.") -> khong chep
    rpr = copy.deepcopy(rpr) if rpr is not None else None
    for c in list(e):
        if c.tag != q("w:pPr"):
            e.remove(c)
    for x in etree.fromstring(f'<g xmlns:w="{W}">{runs(chu_moi)}</g>'):
        if rpr is not None and x.find(q("w:rPr")) is None:
            x.insert(0, copy.deepcopy(rpr))
        e.append(x)


def gop_run(goc):
    """gop cac run lien ke cung dinh dang, chi gom rPr + w:t (de tim / thay chuoi va trich dan on dinh)."""
    n = 0
    for p in goc.iter(q("w:p")):
        prev = None
        for r in list(p):
            if r.tag != q("w:r"):
                prev = None
                continue
            con = [c for c in r if c.tag != q("w:rPr")]
            if not (len(con) == 1 and con[0].tag == q("w:t")):
                prev = None
                continue
            if prev is not None:
                rp1, rp2 = prev.find(q("w:rPr")), r.find(q("w:rPr"))
                s1 = etree.tostring(rp1) if rp1 is not None else b""
                s2 = etree.tostring(rp2) if rp2 is not None else b""
                if s1 == s2:
                    t1, t2 = prev.find(q("w:t")), r.find(q("w:t"))
                    t1.text = (t1.text or "") + (t2.text or "")
                    t1.set(XML_SPACE, "preserve")
                    p.remove(r)
                    n += 1
                    continue
            prev = r
    return n


# ====================================================================== du lieu mau that (tour toan quoc)
def doc_csv(p):
    return list(csv.DictReader(open(os.path.join(GOC, p), encoding="utf-8-sig")))


def doc_jsonl(p):
    return [json.loads(x) for x in open(os.path.join(GOC, p), encoding="utf-8")]


def gon(s, n):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def so(n):
    return f"{n:,}".replace(",", ".")


class DuLieu:
    """doc cac tep du lieu that; moi so lieu / mau trong bao cao lay tu day."""

    def __init__(self):
        self.H = doc_csv("du_lieu_train/toan_quoc/hanh_trinh.csv")
        self.L = doc_csv("du_lieu_train/toan_quoc/luot_ghe.csv")
        self.D = {r["ma_dd"]: r for r in doc_csv("data_vn/toan_quoc/dia_diem.csv")}
        self.C = doc_jsonl("du_lieu_train/toan_quoc/cau_mo_ta.jsonl")
        self.T = {str(x["ma_dd"]): x for x in doc_jsonl("du_lieu_train/toan_quoc/tai_lieu_dia_diem.jsonl")}
        self.Hid = {h["trail_id"]: h for h in self.H}
        self.tap_cau = {t: sum(1 for c in self.C if c["tap"] == t) for t in ("train", "val", "test")}
        self.so_dd_cau = len({c["ma_dd"] for c in self.C})

    def luot(self, tid):
        return sorted([x for x in self.L if x["trail_id"] == tid], key=lambda x: int(x["thu_tu"]))

    def tour_tho(self, h):
        import glob
        for f in glob.glob(os.path.join(GOC, "data_tour", h["cong_ty"], "*.json")):
            j = json.load(open(f, encoding="utf-8"))
            if j.get("url") == h["url"]:
                return j
        raise ValueError("khong thay tour tho " + h["url"])

    def ten(self, ma):
        return self.D[str(ma)]["ten"]


# ====================================================================== noi dung moi: chuong 2 (du lieu)
def an_danh(nhom, bang_ma):
    """ma nguoi dung Flickr / Commons -> ma an danh (khong dua dinh danh ca nhan vao bao cao)."""
    nguon = nhom.split(":")[0]
    if nguon == "tour":
        return nhom
    bang_ma.setdefault(nhom, f"{nguon}:u{len(bang_ma) + 1:02d}")
    return bang_ma[nhom]


def noi_dung_233(dl):
    """thay cho phan bo cau nguoi dung / cau tong hop / du lieu giai doan dau o muc 2.3.3."""
    vd = next(c for c in dl.C if c["ma_dd"] == 10 and c["nhom_tour"] == 712)
    tl = dl.T["10"]["tai_lieu"]
    return [
        p_(f"Tệp câu mô tả gồm {so(len(dl.C))} câu thuộc {so(dl.so_dd_cau)} địa điểm trên toàn quốc: tập train "
           f"{so(dl.tap_cau['train'])} câu, val {so(dl.tap_cau['val'])} câu, test {so(dl.tap_cau['test'])} câu. Câu "
           "được lấy theo các quy tắc sau: mô tả của từng ngày tour được tách câu theo dấu câu và dấu gạch đầu dòng, chỉ "
           "giữ câu dài từ 25 ký tự; một câu chỉ được gán cho địa điểm thuộc chính ngày đó (đã trích ở giai đoạn 2), "
           "nhờ vậy nhãn của câu có độ chính xác cao; tên địa điểm trong câu được thay bằng “[địa điểm]”, tên tỉnh / "
           "thành phố bị bỏ, câu còn dưới 6 từ sau khi che thì bị loại. Một câu nhắc đến nhiều địa điểm sinh ra nhiều "
           "dòng, mỗi dòng che một địa điểm. Mỗi dòng của tệp có 5 cột (Bảng 2.N2)."),
        chu_thich("Bảng", "2.N2", "Cấu trúc tệp câu mô tả tour toàn quốc"),
        bang(["Cột", "Ý nghĩa", "Ví dụ"], [
            ["ma_dd", "Mã địa điểm – nhãn đúng của câu", f"{vd['ma_dd']} ({dl.ten(vd['ma_dd'])})"],
            ["cau_goc", "Câu gốc trong lịch trình tour", gon(vd["cau_goc"], 150)],
            ["cau_che", "Câu đã chuẩn hóa và che tên địa điểm", gon(vd["cau_che"], 150)],
            ["tap", "train / val / test – theo tập A / B / C của nhóm tour", vd["tap"]],
            ["nhom_tour", "Nhóm tour gần trùng (dùng để chia tập)", str(vd["nhom_tour"])],
        ], [1500, 3071, 4500], mono=(0,)),
        p_(f"Tài liệu mô tả địa điểm (phía được so khớp) có {so(len(dl.T))} dòng, mỗi dòng gồm mã địa điểm và văn bản "
           "ghép từ tên, nhóm loại, vùng và tối đa 12 câu thuộc tập huấn luyện của địa điểm đó (ưu tiên câu dài gần 180 "
           "ký tự), nên tài liệu không chứa câu của tập val / test. Ví dụ tài liệu của địa điểm "
           f"{dl.ten(10)} (trích): “{gon(tl, 330)}”."),
    ]


def noi_dung_235(dl):
    """muc moi 2.3.5: quy trinh tu du lieu tho -> du lieu huan luyen + theo dau mot ngay tour that."""
    h = dl.Hid["1308"]
    luot = dl.luot("1308")
    j = dl.tour_tho(h)
    ngay = next(n for n in j["ngay"] if n["ngay"] == h["ngay_thu"])
    ten_chuoi = ", ".join(dl.ten(x["ma_dd"]) for x in luot)
    ve_yfcc = "9824"                                       # hanh trinh anh YFCC o Hue, gio chup ban ngay
    hy = dl.Hid[ve_yfcc]
    bang_ma = {}
    cau = [c for c in dl.C if c["nhom_tour"] == int(h["nhom"].split(":")[1])
           and str(c["ma_dd"]) in {x["ma_dd"] for x in luot}][:4]
    so_c = {t: sum(1 for x in dl.H if x["tap"] == t) for t in "ABC"}
    ds = [
        h_("2.3.5. Quy trình xử lý từ dữ liệu thô đến dữ liệu huấn luyện", 3),
        p_("Bảng 2.N3 tổng hợp các bước biến trang lịch trình tour thô thành các tệp được dùng trực tiếp để huấn "
           "luyện hai mô-đun. Mỗi bước là một chương trình chạy tự động; đầu ra của bước trước là đầu vào của bước sau, "
           "nên toàn bộ dữ liệu có thể được tạo lại từ đầu khi bổ sung tour mới."),
        chu_thich("Bảng", "2.N3", "Các bước xử lý dữ liệu tour toàn quốc"),
        bang(["Bước", "Đầu vào", "Xử lý chính", "Đầu ra"], [
            ["1. Thu thập", "Trang lịch trình tour của 15 công ty du lịch",
             "Tải trang, tách tiêu đề tour và mô tả từng ngày; mỗi tour lưu thành một tệp JSON",
             "Tệp JSON tour thô (Bảng 2.N4)"],
            ["2. Làm sạch, lọc", "Tệp JSON tour",
             "Chỉ giữ tour trong nước; cắt phần giá, điều kiện, ghi chú ở cuối mô tả; bỏ câu nêu điểm hẹn đón khách",
             "Văn bản mô tả từng ngày"],
            ["3. Trích địa điểm", "Văn bản ngày; từ điển tên (Overture, Wikidata)",
             "Quét tiêu đề ngày rồi mô tả, khớp cụm dài nhất 2–8 âm tiết; chọn vị trí gần tâm vùng (≤ 120 km); gộp vị "
             "trí cách nhau < 150 m", "Chuỗi địa điểm theo thứ tự của từng ngày"],
            ["4. Dựng hành trình", "Chuỗi địa điểm; ảnh YFCC100M, Commons",
             "Mỗi ngày tour (hoặc mỗi chuyến ảnh) là một hành trình; tour gán giờ giả lập theo thứ tự; gom tour gần "
             "trùng (Jaccard ≥ 0,6)",
             f"hanh_trinh.csv ({so(len(dl.H))} dòng), luot_ghe.csv ({so(len(dl.L))} dòng), dia_diem.csv "
             f"({so(len(dl.D))} địa điểm)"],
            ["5. Chia tập", "Bảng hành trình", "Chia A / B / C = 60 / 20 / 20 % theo nhóm tour / người chụp ảnh",
             f"Cột tap: A {so(so_c['A'])}, B {so(so_c['B'])}, C {so(so_c['C'])} hành trình"],
            ["6. Câu mô tả, tài liệu", "Văn bản ngày và địa điểm của ngày",
             "Tách câu, che tên địa điểm, chia tập theo nhóm tour; ghép tài liệu chỉ từ câu tập huấn luyện",
             f"cau_mo_ta.jsonl ({so(len(dl.C))} câu), tai_lieu_dia_diem.jsonl ({so(len(dl.T))} dòng)"],
            ["7a. Mẫu mô-đun 1", "Hành trình tập A",
             "n điểm → n − 1 tình huống; ứng viên là địa điểm cùng vùng chưa ghé, nhãn 1 / 0; tính 22 đặc trưng",
             "9.112 tình huống huấn luyện (Bảng 2.N8)"],
            ["7b. Mẫu mô-đun 2", "Câu mô tả tập train",
             "Ghép bộ ba (neo, dương, âm khó cùng vùng, ưu tiên cùng loại)", "9.926 bộ ba từ câu tour (Bảng 2.N9)"],
        ], [1450, 1900, 3721, 2000], sz=20),
        p_(f"Để thấy dữ liệu ở từng bước, mục này theo dấu ngày thứ hai của một tour Huế do công ty {h['cong_ty']} "
           f"đăng. Bảng 2.N4 là bản ghi thô của tour sau bước 1, gồm địa chỉ trang, nguồn, tiêu đề tour và danh sách "
           "các ngày; mỗi ngày có tiêu đề ngày và văn bản mô tả tự do."),
        chu_thich("Bảng", "2.N4", "Mẫu một bản ghi tour thô (tệp JSON, trích)"),
        bang(["Trường", "Giá trị"], [
            ["url", j["url"]],
            ["nguon", j["nguon"]],
            ["tieu_de", j["tieu_de"]],
            ["ngay[1].ngay", ngay["ngay"]],
            ["ngay[1].tieu_de", ngay["tieu_de"]],
            ["ngay[1].mo_ta", gon(ngay["mo_ta"], 520)],
        ] + ([["lay_luc", j["lay_luc"]]] if j.get("lay_luc") else []), [1900, 7171], mono=(0, 1)),
        p_("Ở bước 3, chương trình quét tiêu đề ngày trước rồi đến phần mô tả, nên địa điểm xuất hiện trong tiêu đề "
           f"được ghi trước. Kết quả là chuỗi {len(luot)} địa điểm: {ten_chuoi}. Những tên không có trong danh mục "
           "địa điểm (ví dụ “Cây mắt biếc”, “Rú Chá”) không xuất hiện trong chuỗi. Chuỗi này trở thành một dòng "
           "của bảng hành trình (Bảng 2.N5) và bốn dòng của bảng lượt ghé (Bảng 2.N6). Để so sánh, hai bảng có thêm "
           "một hành trình từ ảnh YFCC100M và một hành trình từ ảnh Wikimedia Commons; mã người dùng của hai nguồn ảnh "
           "đã được thay bằng mã ẩn danh."),
        chu_thich("Bảng", "2.N5", "Mẫu bảng hành trình (hanh_trinh.csv, bỏ cột url)"),
        bang(["trail_id", "nguon", "nhom", "cong_ty", "vung", "ngay_thu", "so_diem", "ngay_that", "tap"],
             [[x["trail_id"], x["nguon"], an_danh(x["nhom"], bang_ma), x["cong_ty"] or "–", x["vung"],
               x["ngay_thu"] or "–", x["so_diem"], x["ngay_that"] or "–", x["tap"]]
              for x in (h, hy, dl.Hid["12479"])],
             [850, 950, 1300, 1350, 850, 1000, 950, 1171, 650], canh=["center"] * 9, sz=20),
        chu_thich("Bảng", "2.N6", "Mẫu bảng lượt ghé (luot_ghe.csv; cột tên địa điểm tra từ danh mục để dễ đọc)"),
        bang(["trail_id", "thu_tu", "ma_dd", "Tên địa điểm", "t_dau", "t_cuoi", "so_anh"],
             [[x["trail_id"], x["thu_tu"], x["ma_dd"], dl.ten(x["ma_dd"]), x["t_dau"], x["t_cuoi"], x["so_anh"]]
              for x in luot + dl.luot(ve_yfcc)],
             [850, 750, 750, 2271, 1800, 1800, 850], canh=["center", "center", "center", "left", "center", "center",
                                                         "center"], sz=20),
        p_("Với hành trình tour, ngày và giờ trong bảng lượt ghé là giá trị giả lập (08:00, cộng 90 phút cho mỗi điểm) "
           "chỉ để giữ thứ tự ghé; với hành trình ảnh, giờ đến và giờ rời là thời điểm chụp ảnh đầu và cuối tại điểm, "
           "và so_anh là số ảnh đã gộp thành lượt ghé. Mỗi mã địa điểm trỏ tới một dòng của danh mục địa điểm "
           "(Bảng 2.N7), nơi lưu tọa độ, nhóm loại, vùng và mức độ được xác nhận của địa điểm."),
        chu_thich("Bảng", "2.N7", "Mẫu danh mục địa điểm (dia_diem.csv, trích các cột chính)"),
        bang(["ma_dd", "ten", "nhom", "vung", "Vĩ độ", "Kinh độ", "so_cong_ty", "nguon_xac_nhan"],
             [[m, dl.D[m]["ten"], dl.D[m]["nhom"], dl.D[m]["vung"], f"{float(dl.D[m]['latitude']):.4f}",
               f"{float(dl.D[m]['longitude']):.4f}", dl.D[m]["so_cong_ty"], dl.D[m]["nguon_xac_nhan"].replace(";", "; ")]
              for m in [x["ma_dd"] for x in luot]],
             [750, 1450, 1350, 650, 900, 950, 1000, 2021], canh=["center", "left", "left", "center", "center", "center",
                                                               "center", "left"], sz=20),
        p_("Ở bước 6, câu nào trong mô tả của ngày chứa tên một địa điểm thuộc ngày đó sẽ sinh một dòng câu mô tả, "
           "với tên địa điểm được che (Bảng 2.N8a). Câu “Đầm Chuồn Phá Tam Giang: …” nhắc đến hai địa điểm nên sinh "
           "hai dòng, mỗi dòng che một tên; cách che này buộc mô hình phải dựa vào nội dung hoạt động (“ngắm hoàng "
           "hôn”, “kiến trúc pha trộn”) để nhận ra địa điểm."),
        chu_thich("Bảng", "2.N8a", "Mẫu câu mô tả sinh từ ngày tour ví dụ (cau_mo_ta.jsonl)"),
        bang(["cau_goc", "cau_che", "ma_dd (tên)", "tap"],
             [[gon(c["cau_goc"], 140), gon(c["cau_che"], 140), f"{c['ma_dd']} ({dl.ten(c['ma_dd'])})", c["tap"]]
              for c in cau], [3100, 3300, 1871, 800], canh=["left", "left", "left", "center"], sz=20),
    ]
    return ds


def noi_dung_241(dl):
    luot = dl.luot("1308")
    vung = dl.Hid["1308"]["vung"]
    n_vung = sum(1 for d in dl.D.values() if d["vung"] == vung)
    dong = []
    for k in range(1, len(luot)):
        ngu_canh = " → ".join(dl.ten(x["ma_dd"]) for x in luot[:k])
        dong.append([str(k), ngu_canh, dl.ten(luot[k]["ma_dd"]), str(n_vung - k), str(n_vung - k - 1)])
    return [
        p_(f"Bảng 2.N8 minh họa các tình huống sinh ra từ hành trình ví dụ ở mục 2.3.5 (4 điểm, vùng {vung}). Số ứng "
           f"viên được tính theo danh mục {n_vung} địa điểm của vùng {vung}: mỗi tình huống có đúng một ứng viên nhãn 1 "
           "(điểm được ghé tiếp theo trong hành trình thật), các ứng viên còn lại nhãn 0; mỗi cặp (tình huống, ứng viên) "
           "là một dòng dữ liệu kèm 22 đặc trưng ở mục 2.4.2."),
        chu_thich("Bảng", "2.N8", "Mẫu tình huống huấn luyện mô-đun 1 sinh từ một hành trình"),
        bang(["k", "Ngữ cảnh (k điểm đã biết)", "Đáp án (nhãn 1)", "Số ứng viên", "Số nhãn 0"], dong,
             [500, 3971, 2000, 1300, 1300], canh=["center", "left", "left", "center", "center"], sz=20),
    ]


def noi_dung_252(dl):
    neo = next(c for c in dl.C if c["ma_dd"] == 10 and c["nhom_tour"] == 761 and "bề thế" in c["cau_che"])
    duong = next(c for c in dl.C if c["ma_dd"] == 10 and c["nhom_tour"] == 690 and "nguy nga" in c["cau_che"])
    am = next(c for c in dl.C if c["ma_dd"] == 27 and c["tap"] == "train" and "kiến trúc" in c["cau_che"])
    d10, d27 = dl.D["10"], dl.D["27"]
    return [
        p_("Bảng 2.N9 là một bộ ba được ghép theo đúng quy tắc trên từ các câu thật của tập huấn luyện: neo và mẫu "
           "dương là hai câu của cùng một địa điểm nhưng thuộc hai nhóm tour khác nhau; mẫu âm khó là câu của một địa "
           f"điểm khác cùng vùng {d27['vung']} và cùng nhóm loại “{d27['nhom']}”, cũng nói về kiến trúc, nên mô hình "
           "phải dựa vào chi tiết riêng để phân biệt."),
        chu_thich("Bảng", "2.N9", "Ví dụ một bộ ba huấn luyện mô-đun 2"),
        bang(["Vai trò", "Câu (đã che tên)", "Địa điểm", "Nhóm tour"], [
            ["Neo", neo["cau_che"], d10["ten"], str(neo["nhom_tour"])],
            ["Dương", duong["cau_che"], d10["ten"], str(duong["nhom_tour"])],
            ["Âm khó", am["cau_che"], d27["ten"], str(am["nhom_tour"])],
        ], [1100, 4871, 1900, 1200], canh=["center", "left", "left", "center"], sz=20),
    ]


# ====================================================================== phan dau / mo dau / ket luan
VIET_TAT = [
    ("AI", "Artificial Intelligence", "Trí tuệ nhân tạo"),
    ("API", "Application Programming Interface", "Giao diện lập trình ứng dụng"),
    ("BERT", "Bidirectional Encoder Representations from Transformers", "Mô hình mã hóa hai chiều dựa trên Transformer"),
    ("CPU", "Central Processing Unit", "Bộ xử lý trung tâm"),
    ("CSV", "Comma-Separated Values", "Tệp dữ liệu dạng bảng, phân tách bằng dấu phẩy"),
    ("DL", "Deep Learning", "Học sâu"),
    ("GBDT", "Gradient Boosting Decision Tree", "Cây quyết định tăng cường độ dốc"),
    ("GLS", "Guided Local Search", "Tìm kiếm cục bộ có hướng dẫn"),
    ("GPU", "Graphics Processing Unit", "Bộ xử lý đồ họa"),
    ("HTTP", "Hypertext Transfer Protocol", "Giao thức truyền siêu văn bản"),
    ("JSON", "JavaScript Object Notation", "Định dạng dữ liệu có cấu trúc dạng văn bản"),
    ("KTC", "–", "Khoảng tin cậy"),
    ("LLM", "Large Language Model", "Mô hình ngôn ngữ lớn"),
    ("LTR", "Learning to Rank", "Học xếp hạng"),
    ("ML", "Machine Learning", "Học máy"),
    ("MNRL", "Multiple Negatives Ranking Loss", "Hàm mất mát xếp hạng với nhiều mẫu âm"),
    ("MRR", "Mean Reciprocal Rank", "Trung bình nghịch đảo thứ hạng của kết quả đúng đầu tiên"),
    ("NDCG", "Normalized Discounted Cumulative Gain", "Độ lợi tích lũy có chiết khấu, chuẩn hóa"),
    ("NLP", "Natural Language Processing", "Xử lý ngôn ngữ tự nhiên"),
    ("OP", "Orienteering Problem", "Bài toán định hướng"),
    ("OSM", "OpenStreetMap", "Bản đồ mở cộng đồng"),
    ("OSRM", "Open Source Routing Machine", "Máy tính đường đi mã nguồn mở"),
    ("POI", "Point of Interest", "Điểm tham quan, địa điểm quan tâm"),
    ("SASRec", "Self-Attentive Sequential Recommendation", "Mô hình gợi ý tuần tự dùng cơ chế tự chú ý"),
    ("SUS", "System Usability Scale", "Thang đo khả năng sử dụng của hệ thống"),
    ("TF-IDF", "Term Frequency – Inverse Document Frequency", "Trọng số tần suất từ – nghịch đảo tần suất tài liệu"),
    ("TSP", "Traveling Salesman Problem", "Bài toán người du lịch"),
    ("TTDP", "Tourist Trip Design Problem", "Bài toán thiết kế lịch trình du lịch"),
    ("VRP", "Vehicle Routing Problem", "Bài toán định tuyến xe"),
    ("VRPTW", "Vehicle Routing Problem with Time Windows", "Bài toán định tuyến xe có khung thời gian"),
    ("YFCC100M", "Yahoo Flickr Creative Commons 100 Million", "Bộ 100 triệu ảnh / video Flickr giấy phép mở"),
]


def bia(trang_dau):
    """trang bia: trang_dau=True -> them gay bia (o chu doc ben trai)."""
    gay = ""
    if trang_dau:
        chu_gay = f"{SV}          TÊN ĐỀ TÀI: {TEN_DE_TAI.upper()}"
        gay = ('<w:r><w:pict><v:shapetype id="_x0000_t202" coordsize="21600,21600" o:spt="202" '
               'path="m,l,21600r21600,l21600,xe"><v:stroke joinstyle="miter"/><v:path gradientshapeok="t" '
               'o:connecttype="rect"/></v:shapetype><v:shape id="GayBia" o:spid="_x0000_s2049" type="#_x0000_t202" '
               'style="position:absolute;margin-left:-74pt;margin-top:-14pt;width:30pt;height:758pt;z-index:251659264;'
               'mso-position-horizontal-relative:margin;mso-position-vertical-relative:margin" filled="f" '
               'strokeweight="1pt"><v:textbox style="layout-flow:vertical;mso-layout-flow-alt:bottom-to-top" '
               'inset="2pt,2pt,2pt,2pt"><w:txbxContent><w:p><w:pPr><w:spacing w:after="0" w:line="240" '
               'w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>' + runs(chu_gay, b=True, sz=20) +
               '</w:p></w:txbxContent></v:textbox></v:shape></w:pict></w:r>')
    c = "center"
    return [
        p_(raw=True, canh=c, sau=0, truoc=240, noi_dung=gay + r_(TRUONG, b=True, sz=28), ngat_trang=not trang_dau),
        p_(KHOA, canh=c, b=True, sz=28, sau=360),
        p_("[Chèn logo trường]", canh=c, sz=24, truoc=360, sau=480),
        p_("ĐỒ ÁN TỐT NGHIỆP", canh=c, b=True, sz=44, truoc=240, sau=120),
        p_(f"NGÀNH: {NGANH}", canh=c, b=True, sz=28, sau=840),
        p_("ĐỀ TÀI:", canh=c, b=True, sz=26, sau=120),
        p_(TEN_DE_TAI.upper(), canh=c, b=True, sz=32, sau=1500, dong=300),
        p_(f"Người hướng dẫn: {GVHD}", canh=c, sz=26, sau=60),
        p_(f"Sinh viên thực hiện: {SV}", canh=c, sz=26, sau=60),
        p_(f"Mã số sinh viên: {MSSV}", canh=c, sz=26, sau=60),
        p_(f"Lớp: {LOP}", canh=c, sz=26, sau=2400),
        p_(NOI_NGAY, canh=c, b=True, sz=26, sau=0),
    ]


def phan_dau():
    out = []
    out += [h_("TÓM TẮT", 1),
            p_(f"**Tên đề tài:** {TEN_DE_TAI}", thut=False),
            p_(f"**Sinh viên thực hiện:** {SV}", thut=False, sau=0),
            p_(f"**Mã số SV:** {MSSV}        **Lớp:** {LOP}", thut=False),
            p_("Du lịch tự túc tại Việt Nam phát triển nhanh, nhưng việc tự lên lịch trình vẫn tốn nhiều công sức: du "
               "khách phải tự chọn điểm đến phù hợp với sở thích, sắp xếp thứ tự đi sao cho hợp lý về quãng đường, giờ "
               "mở cửa và không vượt ngân sách. Đề tài xây dựng một ứng dụng web giúp du khách khám phá điểm đến và lập "
               "lịch trình du lịch trên phạm vi toàn quốc, gồm 33 vùng du lịch và 1.301 địa điểm tham quan."),
            p_("Hệ thống gồm hai mô-đun trí tuệ nhân tạo và một bộ lập lịch tối ưu. Mô-đun gợi ý điểm đến tiếp theo "
               "dùng mô hình học xếp hạng LightGBM LambdaMART với 22 đặc trưng, học từ 13.122 hành trình thật trích "
               "từ lịch trình tour của 15 công ty du lịch và từ ảnh có định vị. Mô-đun so khớp câu mô tả với địa điểm "
               "dùng mô hình nhúng câu multilingual-e5 được tinh chỉnh trên 24.536 câu mô tả tour toàn quốc, kết hợp "
               "TF-IDF. Bộ lập lịch dùng Google OR-Tools giải bài toán định tuyến có chọn điểm với các ràng buộc thời "
               "gian, giờ mở cửa và ngân sách. Ứng dụng còn có trợ lý AI trả lời câu hỏi bằng tiếng Việt bằng cách gọi "
               "lại chính các chức năng trên."),
            p_("Trên tập kiểm tra được tách theo nhóm tour để chống rò rỉ dữ liệu, mô hình gợi ý điểm tiếp theo đạt "
               "NDCG@10 0,651, cao hơn phương pháp Markov (0,582) và gợi ý theo độ phổ biến (0,442); mô hình e5 sau tinh "
               "chỉnh đạt MRR 0,741 trên 3.634 câu mô tả tour của 33 vùng, so với 0,688 trước khi tinh chỉnh. Lịch "
               "trình do hệ thống tự lập luôn nằm trong ngân sách người dùng nhập. Hướng phát triển tiếp theo là đánh "
               "giá với người dùng thật và mở rộng dữ liệu hành trình của du khách tự túc.")]
    out += [h_("LỜI NÓI ĐẦU", 1),
            p_("Trong bối cảnh chuyển đổi số, trí tuệ nhân tạo ngày càng được ứng dụng rộng rãi trong lĩnh vực du lịch, "
               "từ các hệ thống gợi ý điểm đến đến các công cụ tự động lập kế hoạch chuyến đi. Tại Việt Nam, du lịch tự "
               "túc theo nhóm nhỏ và gia đình tăng trưởng mạnh, nhưng du khách vẫn chủ yếu tự tìm thông tin rời rạc trên "
               "mạng xã hội và tự sắp xếp lịch trình; các nền tảng phổ biến tập trung vào đặt vé, đặt phòng mà chưa hỗ "
               "trợ lập lịch theo sở thích và theo các ràng buộc thực tế như thời gian, giờ mở cửa và ngân sách."),
            p_("Xuất phát từ thực tế đó và với mong muốn vận dụng kiến thức đã học vào một sản phẩm có ích, tôi thực "
               f"hiện đề tài “{TEN_DE_TAI}”. Đồ án tập trung vào ba thành phần chính: gợi ý điểm đến tiếp theo học từ "
               "hành vi thật của nhiều du khách, so khớp câu mô tả nhu cầu bằng tiếng Việt với địa điểm, và tối ưu lịch "
               "trình nhiều ngày với ràng buộc ngân sách; cả ba được tích hợp trong một ứng dụng web hoàn chỉnh."),
            p_("Nội dung của đồ án được trình bày trong các chương sau:", thut=True),
            bullet("Chương 1: Cơ sở lý thuyết."),
            bullet("Chương 2: Phương pháp đề xuất gợi ý điểm đến và so khớp nhu cầu du lịch."),
            bullet("Chương 3: Phân tích và thiết kế hệ thống."),
            bullet("Chương 4: Xây dựng, thử nghiệm và đánh giá hệ thống.")]
    out += [h_("LỜI CẢM ƠN", 1),
            p_("Để hoàn thành đồ án tốt nghiệp này, tôi đã nhận được rất nhiều sự giúp đỡ, chỉ bảo và động viên."),
            p_(f"Tôi xin bày tỏ lòng biết ơn sâu sắc tới {GVHD}, người đã tận tình hướng dẫn, định hướng và góp ý cho "
               "tôi trong suốt quá trình thực hiện đề tài."),
            p_("Tôi xin trân trọng cảm ơn Ban Giám hiệu Trường Đại học Kiến trúc Đà Nẵng, Ban Chủ nhiệm Khoa Công nghệ "
               "Thông tin cùng toàn thể quý thầy cô đã giảng dạy, tạo điều kiện và trang bị cho tôi nền tảng kiến thức "
               "trong những năm học vừa qua."),
            p_("Cuối cùng, tôi xin gửi lời cảm ơn chân thành đến gia đình và bạn bè đã luôn ở bên cạnh, động viên để tôi "
               "vượt qua khó khăn và hoàn thành đồ án."),
            p_("Mặc dù đã rất cố gắng, do kiến thức và kinh nghiệm còn hạn chế, đồ án không tránh khỏi những thiếu sót. "
               "Tôi rất mong nhận được ý kiến đóng góp của quý thầy cô và các bạn để đề tài được hoàn thiện hơn.")]
    out += [h_("CAM ĐOAN", 1),
            p_(f"Tôi xin cam đoan đồ án tốt nghiệp với đề tài “{TEN_DE_TAI}” là công trình nghiên cứu và phát triển của "
               "riêng tôi."),
            p_("Các số liệu, kết quả trình bày trong đồ án là trung thực và chưa từng được công bố ở nơi khác. Mọi tài "
               "liệu tham khảo, nguồn dữ liệu và mã nguồn mở được sử dụng trong đồ án đều được ghi rõ nguồn gốc."),
            p_("Tôi xin chịu hoàn toàn trách nhiệm về nội dung và tính liêm chính học thuật của đồ án này."),
            p_("Sinh viên thực hiện", canh="right", truoc=360, sau=960, i=True),
            p_(SV, canh="right")]
    out += [h_("MỤC LỤC", 1), truong_toc('TOC \\o "1-3" \\h \\z \\u', "Nhấn chuột phải → Cập nhật trường để tạo mục lục."),
            h_("DANH SÁCH CÁC HÌNH ẢNH", 1),
            truong_toc('TOC \\h \\z \\t "ChuThichHinh,9"', "Cập nhật trường để tạo danh sách hình."),
            h_("DANH MỤC BẢNG", 1), truong_toc('TOC \\h \\z \\t "ChuThichBang,9"', "Cập nhật trường để tạo danh mục bảng.")]
    return out


def bang_viet_tat(toan_van):
    co = [(a, b, c) for a, b, c in VIET_TAT
          if re.search(r"(?<![\w-])" + re.escape(a) + r"(?![\w-])", toan_van)]
    return [h_("DANH SÁCH CÁC KÝ HIỆU, CHỮ VIẾT TẮT", 1),
            bang(["Chữ viết tắt", "Diễn giải", "Ý nghĩa"], [list(x) for x in co], [1700, 3500, 3871],
                 canh=["left", "left", "left"])], len(co)


def mo_dau():
    b = []
    b += [h_("MỞ ĐẦU", 1),
          p_("Ngày nay, cùng với sự phát triển của khoa học công nghệ, các hệ thống thông minh ứng dụng trí tuệ nhân tạo "
             "đang trở thành một phần quen thuộc của ngành du lịch. Việc lập một lịch trình du lịch tốt đòi hỏi kết hợp "
             "nhiều thông tin: điểm nào đáng đi, đi theo thứ tự nào, mất bao lâu, tốn bao nhiêu tiền. Đề tài được thực "
             "hiện nhằm xây dựng một giải pháp tự động hóa công việc này cho du khách tự túc tại Việt Nam."),
          p_("**1. Tính cấp thiết của đề tài**", thut=False, giu=True),
          p_("Du lịch tự túc theo nhóm nhỏ, gia đình đang tăng trưởng nhanh tại Việt Nam. Tuy vậy, việc lập kế hoạch "
             "vẫn dựa nhiều vào tìm kiếm thủ công qua mạng xã hội, blog cá nhân – thông tin rời rạc, thiếu kiểm chứng và "
             "không cá nhân hóa. Các nền tảng đặt dịch vụ phổ biến chủ yếu tập trung vào đặt vé, đặt phòng; các ứng dụng "
             "quản lý lịch trình chủ yếu là công cụ ghi chú, người dùng vẫn phải tự cân đối thời gian, khoảng cách và "
             "ngân sách."),
          p_("Bên cạnh đó, chưa có bộ dữ liệu công khai nào về hành trình du lịch tại Việt Nam ở mức từng địa điểm để "
             "học thói quen di chuyển của du khách. Vì vậy, việc xây dựng dữ liệu từ các nguồn mở và một hệ thống vừa "
             "học được hành vi thật của nhiều du khách, vừa tối ưu lịch trình theo nhiều ràng buộc là nhu cầu thực tế và "
             "có ý nghĩa."),
          p_("**2. Mục tiêu đề tài**", thut=False, giu=True),
          p_("Mục tiêu tổng quát của đề tài là nghiên cứu, thiết kế và xây dựng hệ thống ứng dụng trí tuệ nhân tạo hỗ "
             "trợ lập lịch trình du lịch cá nhân hóa theo sở thích, có khả năng tối ưu đồng thời nhiều ràng buộc thực "
             "tế, trên phạm vi toàn quốc. Các mục tiêu cụ thể gồm:"),
          bullet("Xây dựng bộ dữ liệu hành trình và câu mô tả tour du lịch toàn quốc từ các nguồn mở, có quy trình "
                 "chia tập chống rò rỉ dữ liệu."),
          bullet("Xây dựng mô-đun gợi ý điểm đến tiếp theo bằng học xếp hạng, học từ hành vi tập thể của du khách."),
          bullet("Xây dựng mô-đun so khớp câu mô tả nhu cầu bằng tiếng Việt với địa điểm bằng mô hình nhúng câu."),
          bullet("Cài đặt bộ lập lịch tối ưu theo thời gian, giờ mở cửa, quãng đường và ngân sách cho chuyến nhiều "
                 "ngày, nhiều vùng."),
          bullet("Xây dựng ứng dụng web hoàn chỉnh có trợ lý AI và đánh giá các thành phần so với phương pháp cơ sở."),
          p_("**3. Đối tượng và phạm vi nghiên cứu**", thut=False, giu=True),
          bullet("Đối tượng nghiên cứu: các phương pháp học xếp hạng và hệ thống gợi ý trong du lịch; mô hình ngôn ngữ "
                 "tiền huấn luyện và mô hình nhúng câu cho tiếng Việt; bài toán định tuyến có chọn điểm và các thuật "
                 "toán tối ưu tổ hợp; dữ liệu lịch trình tour và địa điểm du lịch Việt Nam."),
          bullet("Phạm vi không gian: 33 vùng du lịch trên toàn quốc với 1.301 địa điểm tham quan."),
          bullet("Phạm vi nội dung: gợi ý điểm đến, so khớp câu mô tả và lập lịch với các ràng buộc thời gian, giờ mở "
                 "cửa, quãng đường, ngân sách; không xử lý đặt vé và thanh toán trực tuyến."),
          bullet("Đối tượng sử dụng: du khách cá nhân hoặc nhóm nhỏ tự lên kế hoạch chuyến đi."),
          p_("**4. Phương pháp nghiên cứu**", thut=False, giu=True),
          bullet("Phương pháp nghiên cứu lý thuyết: tổng hợp, phân tích tài liệu về hệ thống gợi ý, học xếp hạng, xử lý "
                 "ngôn ngữ tự nhiên và tối ưu tổ hợp để lựa chọn hướng tiếp cận."),
          bullet("Phương pháp thu thập và xử lý dữ liệu: thu thập lịch trình tour, ảnh có định vị và dữ liệu địa lý từ "
                 "các nguồn mở; trích chuỗi địa điểm và xây dựng dữ liệu huấn luyện bằng chương trình tự động."),
          bullet("Phương pháp thực nghiệm: huấn luyện mô hình, chọn tham số trên tập phát triển và báo cáo một lần trên "
                 "tập kiểm tra tách theo nhóm, so sánh với phương pháp cơ sở bằng bootstrap ghép cặp."),
          bullet("Phương pháp xây dựng phần mềm: phát triển ứng dụng web nhiều lớp (FastAPI, React), kiểm thử tự động."),
          p_("**5. Cấu trúc của đồ án**", thut=False, giu=True),
          p_("Ngoài phần Mở đầu, Kết luận và Tài liệu tham khảo, nội dung chính của đồ án được chia thành 4 chương:"),
          bullet("Chương 1: Cơ sở lý thuyết."),
          bullet("Chương 2: Phương pháp đề xuất gợi ý điểm đến và so khớp nhu cầu du lịch."),
          bullet("Chương 3: Phân tích và thiết kế hệ thống."),
          bullet("Chương 4: Xây dựng, thử nghiệm và đánh giá hệ thống.")]
    return b


def ket_luan():
    return [
        h_("KẾT LUẬN", 1),
        p_("**1. Kết quả đạt được**", thut=False, giu=True),
        p_("Đề tài đã xây dựng được bộ dữ liệu du lịch toàn quốc từ các nguồn mở: 13.122 hành trình (30.193 lượt ghé) "
           "trích từ lịch trình tour của 15 công ty và từ ảnh có định vị, danh mục 1.301 địa điểm thuộc 33 vùng, cùng "
           "24.536 câu mô tả tour đã che tên địa điểm. Toàn bộ quy trình từ dữ liệu thô đến dữ liệu huấn luyện được tự "
           "động hóa và chia tập theo nhóm tour để chống rò rỉ dữ liệu."),
        p_("Mô-đun gợi ý điểm đến tiếp theo dùng LightGBM LambdaMART với 22 đặc trưng đạt NDCG@10 0,651 trên tập kiểm "
           "tra, vượt phương pháp Markov (0,582), gợi ý theo độ phổ biến (0,442) và các mô hình tuần tự học sâu. Mô-đun "
           "so khớp câu dùng multilingual-e5 tinh chỉnh toàn quốc kết hợp TF-IDF đạt MRR 0,741 trên câu mô tả tour của 33 "
           "vùng, tăng từ 0,688 trước khi tinh chỉnh. Bộ lập lịch dùng OR-Tools sinh lịch từng ngày theo giờ, có chọn "
           "điểm, tôn trọng giờ mở cửa, quãng đường và ngân sách, hỗ trợ chuyến nhiều ngày và nhiều vùng."),
        p_("Các thành phần được tích hợp trong một ứng dụng web hoàn chỉnh: lập lịch bằng một câu, khám phá điểm đến theo "
           "4 bước, chỉnh lịch bằng câu, trợ lý AI gọi lại chính các chức năng của ứng dụng, dự báo thời tiết thực tế, "
           "tài khoản và trang quản trị dữ liệu. Các bộ kiểm thử tự động (hồi quy, API, liên kết các thành phần AI, giao "
           "diện trên trình duyệt) đều đạt."),
        p_("**2. Hạn chế**", thut=False, giu=True),
        bullet("Dữ liệu: khoảng 72 % hành trình là lịch trình tour do công ty chọn, dữ liệu ảnh YFCC100M đã cũ "
               "(2004–2014); lịch trình tour không ghi giờ cho từng điểm nên đặc trưng giờ chỉ giữ thứ tự trong ngày."),
        bullet("Đánh giá: mô-đun so khớp câu mới được đo trên câu mô tả tour – khác cách người dùng diễn đạt mong muốn – "
               "và vòng so sánh 15 mô hình nhúng chưa đo sạch; đồ án chưa có thử nghiệm với người dùng thật."),
        bullet("Ở lịch nhiều ngày, thành phần học máy chưa làm lịch tốt hơn rõ rệt so với độ nổi tiếng kết hợp luật "
               "thực tế; chất lượng lịch chủ yếu nhờ tối ưu ràng buộc."),
        bullet("Trợ lý AI dựa trên mô hình ngôn ngữ lớn của dịch vụ bên ngoài, mới được kiểm tra về chức năng; phần "
               "lớn giá vé và giờ mở cửa ngoài các điểm đã đối chiếu là giá trị ước lượng theo loại địa điểm."),
        p_("**3. Hướng phát triển**", thut=False, giu=True),
        bullet("Tổ chức thử nghiệm so sánh mù với người dùng thật (hai lịch cho cùng một yêu cầu, người dùng chọn lịch "
               "muốn đi) để đo trực tiếp đóng góp của học máy, kèm phiếu đánh giá khả năng sử dụng."),
        bullet("Thu thập câu mô tả nhu cầu của người dùng thật trên nhiều vùng để đánh giá lại và tinh chỉnh mô-đun so "
               "khớp câu; bổ sung hành trình của du khách tự túc gần đây."),
        bullet("Mở rộng dữ liệu giá vé, giờ mở cửa có nguồn kiểm chứng; phát triển phiên bản di động và chế độ dùng "
               "ngoại tuyến."),
        bullet("Học mục tiêu điểm thưởng trực tiếp cho lịch nhiều ngày và kết hợp phản hồi của người dùng để cá nhân "
               "hóa theo thời gian."),
    ]


# ====================================================================== header / footer / section
def header_xml():
    return (f'<w:hdr xmlns:w="{W}" xmlns:r="{NS["r"]}"><w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" '
            f'w:space="1" w:color="auto"/></w:pBdr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
            f'<w:jc w:val="center"/></w:pPr>{r_("Tên đề tài: " + TEN_DE_TAI, i=True, u=True, sz=19)}</w:p></w:hdr>')


def truong_trang(sz=22):
    return (f'<w:r><w:rPr><w:sz w:val="{sz}"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr>'
            f'<w:sz w:val="{sz}"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:rPr>'
            f'<w:sz w:val="{sz}"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>{r_("1", sz=sz)}'
            f'<w:r><w:rPr><w:sz w:val="{sz}"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>')


def footer_chinh_xml():
    return (f'<w:ftr xmlns:w="{W}" xmlns:r="{NS["r"]}"><w:p><w:pPr><w:pBdr><w:top w:val="single" w:sz="6" '
            f'w:space="1" w:color="auto"/></w:pBdr><w:tabs><w:tab w:val="right" w:pos="{ND_RONG}"/></w:tabs>'
            f'<w:spacing w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>'
            f'{runs(f"Sinh viên thực hiện: {SV}   Hướng dẫn: {GVHD}", sz=20)}<w:r><w:tab/></w:r>{truong_trang()}</w:p>'
            f'</w:ftr>')


def footer_giua_xml():
    return (f'<w:ftr xmlns:w="{W}" xmlns:r="{NS["r"]}"><w:p><w:pPr><w:spacing w:after="0" w:line="240" '
            f'w:lineRule="auto"/><w:jc w:val="center"/></w:pPr>{truong_trang(24)}</w:p></w:ftr>')


def sect(hdr=None, ftr=None, so=None, bat_dau=None, vien=False):
    s = ""
    if hdr:
        s += f'<w:headerReference w:type="default" r:id="{hdr}"/>'
    if ftr:
        s += f'<w:footerReference w:type="default" r:id="{ftr}"/>'
    s += ('<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1701" '
          'w:header="567" w:footer="567" w:gutter="0"/>')
    if vien:
        s += ('<w:pgBorders w:offsetFrom="text">' + "".join(
            f'<w:{c} w:val="thinThickSmallGap" w:sz="24" w:space="10" w:color="auto"/>'
            for c in ("top", "left", "bottom", "right")) + "</w:pgBorders>")
    if so:
        s += f'<w:pgNumType w:fmt="{so}"' + (f' w:start="{bat_dau}"' if bat_dau else "") + "/>"
    s += '<w:cols w:space="720"/>'
    return f'<w:sectPr>{s}</w:sectPr>'


def doan_sect(sect_xml):
    return f'<w:p><w:pPr>{sect_xml}</w:pPr></w:p>'


# ====================================================================== danh so lai
CHUONG_RE = re.compile(r"CHƯƠNG (\d+)")
SO_MUC_RE = re.compile(r"^(\d+)\.(\d+)(?:\.(\d+))?\.\s")
NHAN_RE = re.compile(r"\b(Hình|Bảng)\s+(\d+)\.(\d+[a-z]?|N\d+[a-z]?)(?![\d])")


def danh_so(than, chuyen_huong):
    """danh lai so muc (Heading2/3), so hinh / bang; thay moi tham chieu. chuyen_huong: muc cu bi xoa -> muc cu thay."""
    ban_do_muc, ban_do_nhan = {}, {}
    chuong, m2, m3, dem = 0, 0, 0, {"Hình": 0, "Bảng": 0}
    for e in than.ds():
        k, t = kieu_cua(e), chu_cua(e).strip()
        if k == "Heading1":
            m = CHUONG_RE.match(t)
            chuong = int(m.group(1)) if m else chuong
            m2 = m3 = 0
            dem = {"Hình": 0, "Bảng": 0}
        elif k in ("Heading2", "Heading3") and SO_MUC_RE.match(t):
            g = SO_MUC_RE.match(t)
            cu = ".".join(x for x in g.groups() if x)
            if k == "Heading2":
                m2, m3 = m2 + 1, 0
                moi = f"{chuong}.{m2}"
            else:
                m3 += 1
                moi = f"{chuong}.{m2}.{m3}"
            ban_do_muc[cu] = moi
            if cu != moi:
                thay(e, cu + ".", moi + ".")
        elif k in ("ChuThichHinh", "ChuThichBang"):
            m = NHAN_RE.match(t)
            if m:
                dem[m.group(1)] += 1
                ban_do_nhan[(m.group(1), f"{m.group(2)}.{m.group(3)}")] = f"{chuong}.{dem[m.group(1)]}"
    for cu, dich in chuyen_huong.items():
        ban_do_muc[cu] = ban_do_muc.get(dich) if dich else None

    def doi_nhan(m):
        kq = ban_do_nhan.get((m.group(1), f"{m.group(2)}.{m.group(3)}"))
        if kq is None:
            canh_bao.append(f"tham chieu toi {m.group(0)} khong con (hinh / bang da xoa?)")
            return m.group(0)
        return f"{m.group(1)} {kq}"

    so_re = re.compile(r"(?<![\d.,(])(\d)\.(\d{1,2})(?:\.(\d{1,2}))?(?![\d,]|\.\d)")
    for t in than.body.iter(q("w:t")):
        s = t.text or ""
        s2 = NHAN_RE.sub(doi_nhan, s)

        def doi_muc(m, s_goc=s2):
            truoc = s_goc[max(0, m.start() - 45):m.start()]
            if not re.search(r"[mM]ục\s+(?:\d+(?:\.\d+)*\s*(?:,|–|-|và)\s*)*$", truoc):
                return m.group(0)
            cu = ".".join(x for x in m.groups() if x)
            if cu not in ban_do_muc:
                return m.group(0)
            moi = ban_do_muc[cu]
            if moi is None:
                canh_bao.append(f"tham chieu toi muc {cu} da xoa: {s_goc[max(0, m.start() - 60):m.end() + 20]!r}")
                return m.group(0)
            return moi
        s3 = so_re.sub(doi_muc, s2)
        if s3 != s:
            t.text = s3
            t.set(XML_SPACE, "preserve")
    for e in than.ds():                               # nhan tam con sot
        if re.search(r"\b(Hình|Bảng)\s+\d+\.N\d", chu_cua(e)):
            canh_bao.append("nhan tam chua danh so: " + chu_cua(e)[:80])
    return ban_do_muc, ban_do_nhan


# ====================================================================== tai lieu tham khao + trich dan lien ket
def tai_lieu_tham_khao(than_tl):
    """-> {so cu: phan tu doan} tu Tai_lieu_tham_khao.docx."""
    ds = {}
    for p in than_tl.iter(q("w:p")):
        m = re.match(r"\[(\d+)\]", chu_cua(p))
        if m:
            ds[int(m.group(1))] = p
    return ds


TRICH_RE = r"(?<![\w\]\[.])\[\d{1,2}\]"                  # [n] dung sau khoang trang / dau cau, khong dinh chu


def lien_ket_trich_dan(than, ban_do_so, bo_qua):
    """[n] -> w:hyperlink toi bookmark TLTK_<so moi>; bo_qua: tap phan tu (doan TLTK) khong xu ly."""
    n_lk, n_bo = 0, 0
    for t in list(than.body.iter(q("w:t"))):
        r = t.getparent()
        if r.tag != q("w:r") or r.getparent().tag == q("w:hyperlink"):
            continue
        p = r.getparent()
        while p is not None and p.tag != q("w:p"):
            p = p.getparent()
        if p is None or p in bo_qua:
            continue
        s = t.text or ""
        if not re.search(TRICH_RE, s):
            continue
        f = r.find(q("w:rPr") + "/" + q("w:rFonts"))
        if f is not None and f.get(q("w:ascii")) == "Consolas":       # chu dang ma (vd "ngay[1].ngay") - khong phai trich dan
            continue
        con = [c for c in r if c.tag != q("w:rPr")]
        if any(c.tag != q("w:t") and c.tag != q("w:lastRenderedPageBreak") for c in con) or \
                sum(1 for c in con if c.tag == q("w:t")) != 1:
            n_bo += 1
            continue
        rpr = r.find(q("w:rPr"))
        cha = r.getparent()
        vt = list(cha).index(r)
        moi = []
        cat, dau = [], 0                                   # tach chuoi thanh [chu thuong, trich dan, chu thuong, ...]
        for m in re.finditer(TRICH_RE, s):
            cat += [s[dau:m.start()], m.group(0)]
            dau = m.end()
        cat.append(s[dau:])
        for phan in cat:
            if not phan:
                continue
            m = re.fullmatch(r"\[(\d{1,2})\]", phan)
            if m and int(m.group(1)) in ban_do_so:
                so_moi = ban_do_so[int(m.group(1))]
                hl = etree.Element(q("w:hyperlink"))
                hl.set(q("w:anchor"), f"TLTK_{so_moi}")
                hl.set(q("w:history"), "1")
                rr = etree.SubElement(hl, q("w:r"))
                rp = copy.deepcopy(rpr) if rpr is not None else etree.Element(q("w:rPr"))
                rs = etree.Element(q("w:rStyle"))
                rs.set(q("w:val"), "Hyperlink")
                rp.insert(0, rs)
                rr.append(rp)
                tt = etree.SubElement(rr, q("w:t"))
                tt.text = f"[{so_moi}]"
                moi.append(hl)
                n_lk += 1
            else:
                rr = etree.Element(q("w:r"))
                if rpr is not None:
                    rr.append(copy.deepcopy(rpr))
                tt = etree.SubElement(rr, q("w:t"))
                tt.text = phan
                tt.set(XML_SPACE, "preserve")
                moi.append(rr)
        cha.remove(r)
        for k, x in enumerate(moi):
            cha.insert(vt + k, x)
    return n_lk, n_bo


# ====================================================================== sua noi dung (luoc / them)
def sua_noi_dung(th, dl):
    # ---- chuong 2
    e = th.tim("Xử lý và chia tập:")
    thay(e, "câu mô tả đã che tên, câu người dùng và câu tổng hợp", "câu mô tả đã che tên và tài liệu mô tả địa điểm")

    cap = th.tim("Bảng 2.3.", kieu="Caption")
    thay(cap, "Dữ liệu văn bản của mô-đun 2", "Dữ liệu văn bản tour toàn quốc của mô-đun 2")
    tbl = cap.getnext()
    for tr in list(tbl.iter(q("w:tr"))):
        tx = chu_cua(tr)
        if tx.startswith(("Câu mô tả giai đoạn đầu", "Câu tổng hợp toàn quốc", "Câu người dùng có gán nhãn")):
            tr.getparent().remove(tr)
        elif tx.startswith("Câu mô tả tour toàn quốc"):
            thay(tr, "Tinh chỉnh mô hình e5 của ứng dụng (tập train), chọn epoch (val), đánh giá (test)",
                 f"Tinh chỉnh e5 (train {so(dl.tap_cau['train'])}), chọn epoch (val {so(dl.tap_cau['val'])}), "
                 f"đánh giá (test {so(dl.tap_cau['test'])})")
        elif tx.startswith("Tài liệu mô tả địa điểm toàn quốc"):
            thay(tr, "Tài liệu mô tả địa điểm (chỉ ghép từ câu tập huấn luyện)",
                 "Phía được so khớp; chỉ ghép từ câu tập huấn luyện")
    a = th.tim("Tệp tinh chỉnh chính gồm 9.992")
    b = th.tim("2.3.4.", kieu="Heading3")
    th.xoa_khoang(a, b)
    th.chen_truoc(b, noi_dung_233(dl))
    th.chen_truoc(th.tim("2.4.", kieu="Heading2"), noi_dung_235(dl))

    thay(th.tim("Về dữ liệu, chương đã mô tả quy trình"),
         "bộ câu mô tả đã che tên địa điểm, bộ câu người dùng có gán nhãn và bộ câu tổng hợp toàn quốc",
         "bộ câu mô tả tour toàn quốc đã che tên địa điểm, kèm mẫu dữ liệu ở từng bước từ dữ liệu thô đến dữ liệu "
         "huấn luyện")
    e = th.tim("Mỗi hành trình gồm n điểm sinh ra")
    th.chen_sau(e, noi_dung_241(dl))

    e = th.tim("Bộ ba được tạo từ hai nguồn.")
    dat_chu(e, "Bộ ba được tạo chủ yếu từ câu mô tả tour toàn quốc thuộc tập huấn luyện: 9.926 bộ ba theo đúng cách "
               "trên. Ngoài ra, 171 câu mô tả nhu cầu dạng ngắn (do mô hình ngôn ngữ viết, mỗi câu gắn với địa điểm có "
               "thật trong danh mục) được dùng làm neo cho thêm một phần nhỏ bộ ba, lặp 4 lần; tổng cộng 10.610 bộ ba.")
    th.chen_sau(e, noi_dung_252(dl))
    e = th.tim_hang("Tiêu chí chọn epoch")
    thay(e, "; nDCG@5 dev câu người dùng chỉ theo dõi", "")
    e = th.tim("Bối cảnh đánh giá mô hình")
    thay(e, "(val câu tour, dev câu tổng hợp, dev câu người dùng). Với e5 tinh chỉnh: α = 1,0 cho câu tour và câu tổng "
            "hợp, α = 0,7 cho câu người dùng.", "(với câu mô tả tour là tập val). Với e5 tinh chỉnh, α = 1,0.")
    thay(th.tim("Bối cảnh ứng dụng (tài liệu"), "α chọn lại trên 41 câu dev người dùng", "α chọn lại trên tập phát triển")
    thay(th.tim("Trong cả hai bối cảnh"), "trọng số cũng chọn trên 41 câu dev", "trọng số cũng chọn trên tập phát triển")

    # ---- chuong 3
    thay(th.tim("Không vượt ngân sách:"), "do người dùng nhập;",
         "do người dùng nhập (trừ khi người dùng chủ động thêm một điểm xa / đắt và được báo rõ số tiền vượt);")
    thay(th.tim("Dữ liệu huấn luyện: khoảng 6.000"), "; 75 câu thử viết độc lập chỉ dùng để đánh giá", "")

    # ---- chuong 4
    h441 = th.tim("4.4.1.", kieu="Heading3")
    h443 = th.tim("4.4.3.", kieu="Heading3")
    th.xoa_khoang(h441, h443)
    thay(h443, "So sánh trên câu mô tả tour", "So sánh các mô hình nhúng trên câu mô tả tour toàn quốc")
    thay(th.tim("e5 tinh chỉnh cao nhất nhưng"), "Lý do chọn e5 cho ứng dụng được trình bày ở mục 4.4.2.",
         "Vì ứng dụng phục vụ toàn quốc, đồ án chọn e5 tinh chỉnh – mô hình tốt nhất trên thước đo phủ cả 33 vùng – cho "
         "ứng dụng; e5 cũng cho kết quả ổn định qua các lần chạy lại, trong khi một số bản PhoBERT dao động do tính toán "
         "trên GPU không tất định.")
    dat_chu(th.tim("Lưu ý: kết quả mục này"),
            "Lưu ý: vòng so sánh 15 mô hình chạy sau khi tập test đã được dùng ở những vòng trước, nên kết quả chưa đo "
            "sạch (mục 4.8.2) – dùng để mô tả và chọn mô hình, chưa phải bằng chứng độc lập. Ngoài ra, câu tour là câu "
            "công ty viết để mô tả hoạt động, khác cách người dùng diễn đạt mong muốn, nên kết quả trên câu tour cao "
            "không bảo đảm kết quả tương ứng trên câu của người dùng thật.")
    thay(th.tim("Trên câu mô tả tour ngắn"), "tim_vung.md, ", "")
    thay(th.tim("Mục này đánh giá các mô hình hỗ trợ"), "cho việc chọn nơi đi và hiểu yêu cầu.", "cho việc chọn nơi đi.")
    th.xoa_khoang(th.tim("4.5.3.", kieu="Heading3"), th.tim("4.6.", kieu="Heading2"))
    th.xoa_khoang(th.tim("4.7.", kieu="Heading2"), th.tim("4.8.", kieu="Heading2"))
    cap = th.tim("Bảng 4.19.")
    tbl = cap.getnext()
    for tr in list(tbl.iter(q("w:tr"))):
        tx = chu_cua(tr)
        if tx.startswith("Hiểu sở thích"):
            tr.getparent().remove(tr)
        elif tx.startswith("So khớp câu"):
            tc = tr.findall(q("w:tc"))[1]
            for p in tc.findall(q("w:p"))[1:]:
                tc.remove(p)
            dat_chu(tc.find(q("w:p")), "Có: tinh chỉnh toàn quốc nâng MRR câu mô tả tour từ 0,688 lên 0,741 (+0,045* so "
                                        "với PhoBERT bản đầu); chỉ TF-IDF đạt 0,641")
    th.body.remove(th.tim("Bộ câu thử cho so khớp câu"))
    dat_chu(th.tim("Mô hình nhúng câu được chọn sau"),
            "Mô hình nhúng câu được chọn sau khi đã xem tập test: ứng dụng đổi từ PhoBERT bản đầu sang e5 sau vòng so "
            "sánh 15 mô hình (mục 4.4.3), khi tập câu mô tả tour test đã được dùng ở các vòng trước; các số đo e5 vì vậy "
            "chưa đo sạch. Cách khắc phục là một tập câu mô tả nhu cầu của người dùng thật, phủ nhiều vùng, có quy tắc "
            "đánh giá đăng ký trước và chỉ đo một lần.")
    dat_chu(th.tim("Chương 4 đã đánh giá từng thành phần"),
            "Chương 4 đã đánh giá từng thành phần theo cùng một quy trình chống rò rỉ dữ liệu. Mô hình gợi ý điểm tiếp "
            "theo vượt mọi phương pháp cơ sở và các mô hình tuần tự học sâu, đồng thời mô hình lai với SASRec cho cải "
            "thiện nhỏ nhưng có ý nghĩa; mô-đun so khớp câu dùng e5 tinh chỉnh toàn quốc – tốt nhất trên câu mô tả tour "
            "của 33 vùng trong 15 mô hình nhúng, dù kết quả chưa đo sạch. Ở mức lịch nhiều ngày, học máy không làm lịch "
            "tốt hơn so với độ nổi tiếng + luật thực tế; độ gọn của lịch cải thiện nhờ tối ưu di chuyển (phạt quãng "
            "đường, chọn rồi chia lại, tùy chọn “ít di chuyển” – mục 4.6.5); chất lượng lịch chủ yếu nhờ tối ưu ràng "
            "buộc và dữ liệu thực tế. Điểm yếu lớn nhất là chưa có đánh giá với người dùng thật.")

    thay(th.tim("Câu mô tả tour (đã che tên địa điểm) là dữ liệu chính"),
         "(mỗi mô hình kết hợp TF-IDF với trọng số chọn trên tập val, như Bảng 4.8)",
         "(mỗi mô hình kết hợp TF-IDF với trọng số chọn trên tập val)")
    thay(th.tim("Giao diện web có ba thẻ chính"), "phục vụ thử nghiệm người dùng (mục 4.7)",
         "phục vụ thử nghiệm người dùng (phần Kết luận – hướng phát triển)")
    thay(th.tim("Thước đo đại diện:"), "bằng thử nghiệm người dùng (mục 4.7).",
         "bằng thử nghiệm với người dùng thật (phần Kết luận – hướng phát triển).")

    # ---- bo ten tep ket qua noi bo (*.md): xu ly o muc ca doan (ten tep co the nam o run khac)
    tep = r"[\w\-/]+\.md(?:\s+mục\s+[\d–\-]+)?"
    mau = [(r"\s*\(" + tep + r"(?:[;,]\s*" + tep + r")*\)", ""),       # (a.md) / (a.md, b.md mục 84–85)
           (r"\(" + tep + r"[;,]\s*", "("),                             # (a.md; phần còn lại …) -> (phần còn lại …)
           (r"[;,]\s*" + tep + r"(?=[),;])", ""),                       # (…, a.md) / (…; a.md)
           (r",\s*" + tep + r",", ",")]                                  # …, a.md, …
    for e in th.ds():
        for _ in range(6):
            tx = chu_cua(e)
            for m_, moi in mau:
                g = re.search(m_, tx)
                if g:
                    thay(e, g.group(0), moi)
                    break
            else:
                break
    for e in th.ds():
        if re.search(r"[\w\-/]+\.md\b", chu_cua(e)):
            canh_bao.append("con ten tep .md: " + re.search(r".{0,60}[\w\-/]+\.md.{0,30}", chu_cua(e)).group(0))

    # ---- tieu de chuong "CHƯƠNG n." -> "CHƯƠNG n:" ; bo doan chi co ngat trang (Heading1 da tu sang trang)
    for e in th.ds():
        if kieu_cua(e) == "Heading1":
            m = CHUONG_RE.match(chu_cua(e))
            if m:
                cu = chu_cua(e).strip()
                ten = cu.split(". ", 1)[1] if ". " in cu else cu.split(": ", 1)[1]
                thay(e, cu, f"CHƯƠNG {m.group(1)}: {ten.upper()}")       # viet hoa that -> muc luc giong mau
        if e.tag == q("w:p") and not chu_cua(e).strip() and e.find(".//" + q("w:br") + f"[@{q('w:type')}='page']") \
                is not None and e.find(".//" + q("w:drawing")) is None:
            th.body.remove(e)
    # ---- chu thich hinh / bang: tach 2 kieu de lap danh sach hinh / bang
    for e in th.ds():
        if kieu_cua(e) == "Caption":
            t = chu_cua(e).strip()
            e.find(q("w:pPr") + "/" + q("w:pStyle")).set(q("w:val"), "ChuThichBang" if t.startswith("Bảng")
                                                          else "ChuThichHinh")


# ====================================================================== styles / parts
def sua_styles(xml):
    st = etree.fromstring(xml)

    def style(sid):
        return st.find(f"{q('w:style')}[@{q('w:styleId')}='{sid}']")
    h1 = style("Heading1")
    ppr = h1.find(q("w:pPr"))
    kn = ppr.find(q("w:keepNext"))
    kn.addnext(etree.Element(q("w:pageBreakBefore")))
    for sid, ten in (("ChuThichHinh", "ChuThichHinh"), ("ChuThichBang", "ChuThichBang")):   # TOC \t tra theo TEN
        st.append(X(f'<w:style w:type="paragraph" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{ten}"/>'
                    f'<w:basedOn w:val="Caption"/><w:qFormat/></w:style>'))
    t9 = style("TOC9")
    if t9 is not None:
        st.remove(t9)
    st.append(X('<w:style w:type="paragraph" w:styleId="TOC9"><w:name w:val="toc 9"/><w:basedOn w:val="Normal"/>'
                '<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:spacing w:after="60" '
                'w:line="300" w:lineRule="auto"/><w:ind w:left="0"/><w:jc w:val="left"/></w:pPr></w:style>'))
    for sid in ("TOC1", "TOC2", "TOC3"):
        s = style(sid)
        if s is not None:
            ppr = s.find(q("w:pPr"))
            if ppr is not None and ppr.find(q("w:jc")) is None:
                j = etree.SubElement(ppr, q("w:jc"))
                j.set(q("w:val"), "left")
    hl = style("Hyperlink")
    if hl is not None:
        c = hl.find(q("w:rPr") + "/" + q("w:color"))
        c.set(q("w:val"), "0563C1")
        for a in list(c.attrib):
            if a.endswith("themeColor"):
                del c.attrib[a]
    return etree.tostring(st, xml_declaration=True, encoding="UTF-8", standalone=True)


def main():
    zin = zipfile.ZipFile(NGUON)
    goc = etree.fromstring(zin.read("word/document.xml"))
    body = goc.find(q("w:body"))
    th = Than(body)
    print("gop run:", gop_run(goc))
    dl = DuLieu()
    sua_noi_dung(th, dl)
    ban_do_muc, ban_do_nhan = danh_so(th, {"4.4.1": "4.4.3", "4.4.2": "4.4.3", "4.5.3": None, "4.7": None})
    print("muc doi so:", {k: v for k, v in ban_do_muc.items() if k != v})

    # ---- tai lieu tham khao: giu tai lieu con duoc trich, danh lai theo thu tu cu
    tl_goc = tai_lieu_tham_khao(etree.fromstring(zipfile.ZipFile(NGUON_TLTK).read("word/document.xml")))
    toan_van = "\n".join(chu_cua(e) for e in th.ds())
    duoc_trich = sorted({int(x[1:-1]) for x in re.findall(TRICH_RE, toan_van)} & set(tl_goc))
    bo = sorted(set(tl_goc) - set(duoc_trich))
    ban_do_so = {cu: k + 1 for k, cu in enumerate(duoc_trich)}
    print(f"tai lieu: {len(tl_goc)} -> {len(ban_do_so)} (bo khong con trich: {bo})")
    doan_tl = [X(h_("TÀI LIỆU THAM KHẢO", 1))]
    for k, cu in enumerate(duoc_trich):
        p = copy.deepcopy(tl_goc[cu])
        p.find(q("w:pPr") + "/" + q("w:pStyle")).set(q("w:val"), "Tailieuthamkhao")
        thay(p, f"[{cu}]", f"[{ban_do_so[cu]}]")
        bs = etree.Element(q("w:bookmarkStart"))
        bs.set(q("w:id"), str(9000 + k))
        bs.set(q("w:name"), f"TLTK_{ban_do_so[cu]}")
        be = etree.Element(q("w:bookmarkEnd"))
        be.set(q("w:id"), str(9000 + k))
        p.find(q("w:pPr")).addnext(bs)
        p.append(be)
        doan_tl.append(p)

    # ---- lap rap: bia | phan dau (La Ma) | mo dau + 4 chuong + ket luan + TLTK (A Rap)
    sect_cuoi = body.find(q("w:sectPr"))
    body.remove(sect_cuoi)
    noi_dung = [e for e in body]
    for e in noi_dung:
        body.remove(e)
    toan_van_sau = "\n".join(chu_cua(e) for e in noi_dung)
    vt_doan, so_vt = bang_viet_tat(toan_van_sau)
    phan = bia(True) + bia(False) + [doan_sect(sect(vien=True))] + phan_dau() + vt_doan + \
        [doan_sect(sect(ftr="rIdChanLaMa", so="lowerRoman", bat_dau=1))] + mo_dau()
    for x in phan:
        body.append(X(x))
    for e in noi_dung:
        body.append(e)
    for x in ket_luan():
        body.append(X(x))
    for p in doan_tl:
        body.append(p)
    body.append(X(sect(hdr="rIdDauTrang", ftr="rIdChanChinh", so="decimal", bat_dau=1)))
    n_lk, n_bo = lien_ket_trich_dan(th, ban_do_so, set(doan_tl[1:]))
    print(f"trich dan -> lien ket: {n_lk} (bo qua {n_bo} run phuc tap); chu viet tat: {so_vt}")

    # ---- ghi docx
    rels = etree.fromstring(zin.read("word/_rels/document.xml.rels"))
    RNS = "http://schemas.openxmlformats.org/package/2006/relationships"
    for rid, loai, dich in (("rIdDauTrang", "header", "header_chinh.xml"), ("rIdChanChinh", "footer", "footer_chinh.xml"),
                            ("rIdChanLaMa", "footer", "footer_la_ma.xml")):
        r = etree.SubElement(rels, "{%s}Relationship" % RNS)
        r.set("Id", rid)
        r.set("Type", f"http://schemas.openxmlformats.org/officeDocument/2006/relationships/{loai}")
        r.set("Target", dich)
    ct = etree.fromstring(zin.read("[Content_Types].xml"))
    CNS = "http://schemas.openxmlformats.org/package/2006/content-types"
    for ten, loai in (("header_chinh.xml", "header"), ("footer_chinh.xml", "footer"), ("footer_la_ma.xml", "footer")):
        o = etree.SubElement(ct, "{%s}Override" % CNS)
        o.set("PartName", f"/word/{ten}")
        o.set("ContentType", f"application/vnd.openxmlformats-officedocument.wordprocessingml.{loai}+xml")
    core = zin.read("docProps/core.xml").decode("utf-8")
    core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", "", core)
    core = core.replace("</cp:coreProperties>", f"<dc:title>{escape(TEN_DE_TAI)}</dc:title></cp:coreProperties>")
    tmp = RA + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for it in zin.infolist():
            if it.filename.endswith("/"):
                continue
            n = it.filename
            if n == "word/document.xml":
                du = etree.tostring(goc, xml_declaration=True, encoding="UTF-8", standalone=True)
            elif n == "word/styles.xml":
                du = sua_styles(zin.read(n))
            elif n == "word/_rels/document.xml.rels":
                du = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
            elif n == "[Content_Types].xml":
                du = etree.tostring(ct, xml_declaration=True, encoding="UTF-8", standalone=True)
            elif n == "docProps/core.xml":
                du = core.encode("utf-8")
            else:
                du = zin.read(n)
            z.writestr(it, du)
        z.writestr("word/header_chinh.xml", header_xml())
        z.writestr("word/footer_chinh.xml", footer_chinh_xml())
        z.writestr("word/footer_la_ma.xml", footer_giua_xml())
    os.replace(tmp, RA)
    print("da ghi", RA)
    for c in canh_bao:
        print("CANH BAO:", c)


if __name__ == "__main__":
    main()

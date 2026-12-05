"""Co hinh 'Kich ban' dung sau khoang trong de vua trang. CHAY: python vua_trang.py <vao.docx> <vao.pdf> <ra.docx> [nguong_cm]"""
import re
import sys
import zipfile

import pymupdf
from lxml import etree

VAO, PDF, RA = sys.argv[1:4]
NG = float(sys.argv[4]) if len(sys.argv) > 4 else 2.5
SAN = 0.62                      # co toi da con 62 %
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
cm = 72 / 2.54
EMU = 360000


def khoang_trong():
    d = pymupdf.open(PDF)
    kq = []
    for i, p in enumerate(d):
        H = p.rect.height
        bl = sorted([b for b in p.get_text("blocks") if b[1] > 60 and b[3] < H - 75], key=lambda b: b[1])
        im = [r for x in p.get_images() for r in p.get_image_rects(x[0])]
        day = max([b[3] for b in bl] + [r.y1 for r in im] + [0])
        for dr in p.get_drawings():
            if 60 < dr["rect"].y0 and dr["rect"].y1 < H - 75:
                day = max(day, dr["rect"].y1)
        trong = (H - 2 * cm - 50 - day) / cm
        if i + 1 < len(d) and trong >= NG:
            m = re.search(r"Hình (4\.\d+)\. Kịch bản", d[i + 1].get_text())
            if m:
                kq.append((i + 1, trong, m.group(1)))
    return kq


z = zipfile.ZipFile(VAO)
g = etree.fromstring(z.read("word/document.xml"))
body = g.find(f"{{{W}}}body")
the = {}
for p in body:
    t = "".join(x.text or "" for x in p.iter(f"{{{W}}}t"))
    m = re.match(r"Hình (4\.\d+)\. Kịch bản", t)
    if m and p.getprevious() is not None and p.getprevious().find(f".//{{{WP}}}extent") is not None:
        the[m.group(1)] = p.getprevious()
doi = 0
for trang, trong, nhan in khoang_trong():
    hp = the.get(nhan)
    if hp is None:
        continue
    ex = hp.find(f".//{{{WP}}}extent")
    cx, cy = int(ex.get("cx")), int(ex.get("cy"))
    can = trong - 1.5                                    # chu thich + khoang cach
    s = can * EMU / cy
    print(f"trang {trang}: trong {trong:.1f} cm -> Hình {nhan} cao {cy / EMU:.1f} cm, ti le {s:.2f}", end="")
    if s >= 1 or s < SAN:
        print("  (bo qua)")
        continue
    cx2, cy2 = int(cx * s), int(cy * s)
    for e in (ex, hp.find(f".//{{{A}}}ext")):
        e.set("cx", str(cx2))
        e.set("cy", str(cy2))
    doi += 1
    print("  -> co lai")
with zipfile.ZipFile(RA, "w", zipfile.ZIP_DEFLATED) as o:
    for it in z.infolist():
        if not it.filename.endswith("/"):
            o.writestr(it, etree.tostring(g, xml_declaration=True, encoding="UTF-8", standalone=True)
                       if it.filename == "word/document.xml" else z.read(it.filename))
print("so hinh co lai:", doi)

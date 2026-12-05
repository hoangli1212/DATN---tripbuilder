"""Cat gon anh kich ban -> bao_cao/hinh_chuong_4/kich_ban/*.jpg (rong 1600 px, JPEG q90)."""
import os

from PIL import Image, ImageChops

VAO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb_anh")
RA = r"d:\DoAnTotNghiep\tripbuilder\bao_cao\hinh_chuong_4\kich_ban"
os.makedirs(RA, exist_ok=True)
# ten: (y_dau, y_cuoi) theo pixel anh goc (rong 1920); None = giu nguyen
CAT = {
    "kb1_1_trang_chinh": (0, 700), "kb1_2_tro_ly_tra_loi": (90, 830), "kb1_3_lich_trinh": (130, 1010),
    "kb1_4_chi_phi": (110, 1250),
    "kb2_1_tim_noi_di": (60, 1400), "kb2_2a_goi_y_diem": (0, 1190), "kb2_2b_vi_ban_chon": (0, 1190),
    "kb2_3_thong_tin": (0, 980), "kb2_4_lich": (0, 1300),
    "kb3_1_menu_diem": None, "kb3_2_sau_khi_doi": (180, 1200), "kb3_3_chinh_bang_cau": None, "kb3_4_sau_chinh": (100, 1100),
    "kb4_1_ngan_sach_thap": (0, 1120), "kb4_2_ket_qua": (0, 860), "kb4_3_ngan_sach_vua_du": (0, 1160),
    "kb5_1_tro_ly": (0, 830), "kb5_2_tro_ly": (0, 930),
    "kb6_1_dang_ky": None, "kb6_2_luu_lich": None, "kb6_3_chuyen_di_cua_toi": (0, 1000), "kb6_4_chi_tieu": (0, 1150),
    "kb7_1_tong_quan": (0, 1250), "kb7_2_nguoi_dung": "tu_dong", "kb7_3_dia_diem": None,
}


def tu_cat(im, le=40):
    """bo phan nen trong o duoi anh."""
    nen = Image.new(im.mode, im.size, im.getpixel((im.width - 5, im.height - 5)))
    hop = ImageChops.difference(im, nen).convert("L").point(lambda v: 255 if v > 18 else 0).getbbox()
    return im.crop((0, 0, im.width, min(im.height, hop[3] + le))) if hop else im


def luu(im, ten):
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.convert("RGB").save(os.path.join(RA, ten + ".jpg"), "JPEG", quality=90, optimize=True)
    print(ten, im.size)


for ten, c in CAT.items():
    im = Image.open(os.path.join(VAO, ten + ".png")).convert("RGB")
    if c == "tu_dong":
        im = tu_cat(im)
    elif c:
        im = im.crop((0, c[0], im.width, min(im.height, c[1])))
    luu(im, ten)
# dien thoai: 2 anh canh nhau
a = Image.open(os.path.join(VAO, "kb8_1_dt_trang_chinh.png")).convert("RGB")
b = Image.open(os.path.join(VAO, "kb8_2_dt_lich.png")).convert("RGB")
o = Image.new("RGB", (a.width + b.width + 60, max(a.height, b.height)), "white")
o.paste(a, (0, 0))
o.paste(b, (a.width + 60, 0))
luu(o, "kb8_dien_thoai")

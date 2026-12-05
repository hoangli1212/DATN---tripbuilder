# -*- coding: utf-8 -*-
"""
TAO TAI KHOAN QUAN TRI VIEN DAU TIEN (hoac nang quyen / dat lai mat khau tai khoan da co) - chay o dong lenh, khong co
API nao tu cap quyen admin.

CHAY (tu tripbuilder\\web\\backend):
    ..\\..\\.venv\\Scripts\\python.exe tao_quan_tri.py admin@vidu.vn "Tên hiển thị"
Mat khau nhap an (getpass), >= 8 ky tu, co chu va so.
"""
import getpass
import sys

import tai_khoan as tk


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    email, ten = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    mk = getpass.getpass("Mật khẩu quản trị: ")
    if mk != getpass.getpass("Nhập lại: "):
        print("Hai lần nhập không khớp")
        sys.exit(1)
    try:
        print("Đã", tk.tao_quan_tri(email, ten, mk), "–", email, "→ CSDL", tk.DB)
    except tk.LoiTaiKhoan as e:
        print("Lỗi:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()

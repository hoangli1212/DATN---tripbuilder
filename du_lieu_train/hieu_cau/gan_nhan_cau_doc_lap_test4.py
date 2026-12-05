# -*- coding: utf-8 -*-
"""Gan nhan 120 cau TEST4 (MartinDang travel chatbot, lay_mau_test4.py, seed 2029, loai cau dot 1-3) - lam SAU khi dong bang
so_thich_v2.py ban "bo ten san pham" (md5: so_thich_v2_dong_bang_3.md5) va TRUOC khi chay mo hinh tren cac cau nay.
1 nguoi, cung quy tac dot 1 (quy_tac trong cau_doc_lap_chatbot.json) + tien le cac dot truoc: hoi ve 1 dia diem thuoc loai ->
nhom do (vd di chuyen den rung X -> Thien nhien); hoi ve san pham tour co ten / thu tuc (gia, an toan, giay to, hoan tien,
lich khoi hanh, dien ap) -> khong; ho boi khach san -> khong; 'hoat dong giai tri' -> Giai tri; qua luu niem / trung tam mua
sam -> Mua sam; gia cua X (thu tuc) -> khong (tien le 'gia ve cho tour lan bien' -> khong); 'am thuc trong tour X' -> Am thuc
(tien le TEST3). Cau mo ho da ghi chu ben canh."""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
THICH = {0: [GT], 2: [GT],                       # 2: "muon con co the vui choi" (mo ho: tien ich tre em; theo tu 'vui choi')
         4: [MS], 8: [GT], 16: [TN], 17: [GT], 23: [MS], 26: [GT, MS], 27: [MS], 30: [MS], 37: [VH], 39: [GT], 41: [AT],
         42: [GT, MS], 43: [GT], 45: [MS], 46: [VH], 47: [VH], 48: [AT], 56: [AT], 57: [TN], 58: [GT], 60: [GT], 65: [GT],
         67: [MS], 69: [MS], 74: [MS], 75: [VH],     # 75: Trung tam Kham pha Singapore (bao tang khoa hoc) - mo ho
         76: [VH], 77: [GT], 79: [MS], 84: [MS], 86: [GT], 88: [MS], 93: [TN],   # 93: Dong Batu (hang dong) - mo ho
         94: [AT, GT],                              # 94: hoi nha hang + quan bar (boi o ho boi khach san -> khong)
         97: [TN],                                  # 97: Gardens by the Bay (cong vien) - mo ho voi Van hoa
         99: [GT], 103: [TL], 107: [MS], 111: [GT], 112: [MS], 116: [GT], 117: [GT, MS], 118: [GT, MS]}
KHONG_THICH = {}
ds = json.load(open(os.path.join(D, "cau_doc_lap_chatbot_test4_chua_nhan.json"), encoding="utf-8"))
dot1 = json.load(open(os.path.join(D, "cau_doc_lap_chatbot.json"), encoding="utf-8"))
out = [dict(id=x["id"], cau=x["cau"], so_thich=sorted(THICH.get(x["id"], [])), khong_thich=sorted(KHONG_THICH.get(x["id"], [])),
            tap="test4") for x in ds]
json.dump(dict(nguon=dot1["nguon"] + " - dot 4 (lay_mau_test4.py, seed 2029, loai cau dot 1-3)",
               gan_nhan="1 nguoi, SAU khi dong bang ban 'bo ten san pham' va TRUOC khi chay mo hinh; chi bao cao MOT LAN",
               quy_tac=dot1["quy_tac"], cau=out),
          open(os.path.join(D, "cau_doc_lap_chatbot_test4.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} cau, {sum(bool(x['so_thich']) for x in out)} co so thich")

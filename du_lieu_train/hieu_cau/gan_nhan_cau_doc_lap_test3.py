# -*- coding: utf-8 -*-
"""Gan nhan 120 cau TEST3 (MartinDang travel chatbot, mau seed 2028, loai cau dot 1 + TEST2) - lam SAU khi dong bang ca
ma nguon so_thich_v2.py va tham so models/so_thich_v2.json (md5: so_thich_v2_dong_bang_2.md5), TRUOC khi chay mo hinh.
1 nguoi, cung quy tac dot 1 (truong hop mo ho xu ly nhu cac dot truoc: hoi ve 1 dia diem thuoc loai -> nhom do; hoi ve
1 san pham tour -> khong; 'hoat dong phu hop cho tre em' chung chung -> khong)."""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
THICH = {2: [TN], 3: [AT], 4: [TN], 6: [TN], 8: [GT, MS], 13: [GT], 14: [GT], 18: [GT, MS], 23: [GT, MS], 24: [GT],
         25: [MS], 27: [TN], 29: [MS], 31: [TN], 36: [GT], 40: [GT, MS], 42: [GT], 43: [GT], 44: [TN], 54: [GT, MS],
         56: [MS], 57: [VH], 63: [GT], 64: [TN], 68: [GT, MS], 70: [MS], 72: [TN], 77: [MS], 79: [GT, MS], 84: [GT, MS],
         87: [GT], 89: [VH, TN], 90: [TN], 95: [TN], 98: [GT], 104: [TN], 106: [AT], 114: [GT], 117: [AT]}
KHONG_THICH = {}
ds = json.load(open(os.path.join(D, "cau_doc_lap_chatbot_test3_chua_nhan.json"), encoding="utf-8"))
dot1 = json.load(open(os.path.join(D, "cau_doc_lap_chatbot.json"), encoding="utf-8"))
out = [dict(id=x["id"], cau=x["cau"], so_thich=sorted(THICH.get(x["id"], [])), khong_thich=sorted(KHONG_THICH.get(x["id"], [])),
            tap="test3") for x in ds]
json.dump(dict(nguon=dot1["nguon"] + " - dot 3 (seed 2028, loai cau dot 1 + dot 2)",
               gan_nhan="1 nguoi, SAU khi dong bang ma nguon + tham so v2 va TRUOC khi chay mo hinh; chi bao cao MOT LAN",
               quy_tac=dot1["quy_tac"], cau=out),
          open(os.path.join(D, "cau_doc_lap_chatbot_test3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} cau, {sum(bool(x['so_thich']) for x in out)} co so thich")

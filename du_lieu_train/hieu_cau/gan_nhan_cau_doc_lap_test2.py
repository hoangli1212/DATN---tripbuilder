# -*- coding: utf-8 -*-
"""Gan nhan 120 cau TEST dot 2 (MartinDang travel chatbot, mau seed 2027, loai 160 cau dot 1) - lam SAU khi dong bang
ung_dung/so_thich_v2.py (md5 trong so_thich_v2_dong_bang.md5) va TRUOC khi chay mo hinh. 1 nguoi, cung quy tac dot 1."""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
THICH = {0: [MS], 5: [GT], 6: [VH], 8: [TL], 9: [TN], 13: [GT], 15: [VH, TL], 20: [MS], 25: [MS], 32: [MS],
         33: [GT, MS], 35: [GT], 36: [MS], 38: [GT, MS], 42: [AT], 43: [TN], 45: [MS], 52: [AT], 53: [AT], 55: [GT],
         58: [VH], 61: [TN], 63: [TL], 69: [VH], 70: [MS], 73: [GT], 75: [MS], 78: [TN], 81: [MS], 82: [VH], 83: [MS],
         84: [GT, MS], 85: [TL], 86: [MS], 87: [TN], 90: [MS], 92: [TL], 93: [MS], 94: [AT], 97: [MS], 98: [GT, MS],
         101: [AT], 103: [MS], 104: [TN], 108: [TN, VH], 110: [MS], 111: [GT, MS], 119: [VH]}
KHONG_THICH = {12: [AT], 26: [MS], 49: [AT]}
ds = json.load(open(os.path.join(D, "cau_doc_lap_chatbot_test2_chua_nhan.json"), encoding="utf-8"))
dot1 = json.load(open(os.path.join(D, "cau_doc_lap_chatbot.json"), encoding="utf-8"))
out = [dict(id=x["id"], cau=x["cau"], so_thich=sorted(THICH.get(x["id"], [])), khong_thich=sorted(KHONG_THICH.get(x["id"], [])),
            tap="test2") for x in ds]
json.dump(dict(nguon=dot1["nguon"] + " - dot 2 (seed 2027, loai cau dot 1)",
               gan_nhan="1 nguoi, SAU khi dong bang so_thich_v2.py va TRUOC khi chay mo hinh; chi dung bao cao MOT LAN",
               quy_tac=dot1["quy_tac"], cau=out),
          open(os.path.join(D, "cau_doc_lap_chatbot_test2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} cau, {sum(bool(x['so_thich']) for x in out)} co so thich, {sum(bool(x['khong_thich']) for x in out)} co khong thich")

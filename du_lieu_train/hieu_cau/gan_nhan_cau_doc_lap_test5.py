# -*- coding: utf-8 -*-
"""Gan nhan 120 cau TEST5 (MartinDang travel chatbot, lay_mau_test5.py, seed 2030, loai cau dot 1-4) - lam SAU khi dong bang
so_thich_v2.py ban sua "ho so / ho boi" (md5: so_thich_v2_dong_bang_4.md5) va TRUOC khi chay mo hinh tren cac cau nay.
1 nguoi, cung quy tac dot 1 (quy_tac trong cau_doc_lap_chatbot.json) + tien le dot 1-4: 'hoat dong / tien nghi giai tri',
'vui choi' -> Giai tri; qua luu niem / mua sam -> Mua sam; hoat dong ngoai troi / bien -> Thien nhien; cau thu tuc (ho so giay
to, gia, phu phi, hanh ly, thoi gian tu do, thoi gian di chuyen, thoi tiet) va hoi thong tin MOT SAN PHAM TOUR -> khong;
ho boi khach san -> khong; 'diem tham quan' chung chung -> khong; ten san pham ('The an uong Sentosa') khong la bang chung.
Cau mo ho da ghi chu ben canh."""
import json
import os

D = os.path.dirname(os.path.abspath(__file__))
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
THICH = {1: [AT],                                # cach che bien mon chao ech
         2: [MS], 3: [TN, MS], 4: [GT],          # 4: 'tien nghi giai tri' tai khach san (tien le 'hoat dong giai tri')
         6: [GT, MS], 7: [GT], 20: [GT, MS], 22: [GT], 23: [MS], 28: [MS], 30: [GT],   # 30: 'dia diem vui choi'
         35: [MS], 38: [GT], 42: [GT, MS],       # 42: ten san pham 'The an uong' khong tinh Am thuc
         44: [GT], 45: [GT, MS], 46: [MS], 49: [MS], 54: [MS], 57: [TN],
         59: [MS],                               # 59: 'Qua luu niem va thoi gian tu do cua KK Inn' - mo ho (mau cau thu tuc)
         64: [GT, MS], 65: [GT], 68: [GT], 72: [GT], 76: [TN], 80: [GT, TN], 81: [GT],
         85: [GT],                               # 85: lo lang ve hoat dong giai tri - mo ho
         86: [MS], 93: [GT], 103: [MS], 110: [MS], 111: [GT, MS], 113: [MS], 115: [GT], 117: [MS]}
KHONG_THICH = {}
# khong gan: 8 (thoi gian di chuyen den bai bien - thu tuc), 13 (thoi gian ranh o khach san - khong neu loai), 53 (khong thich
# di bo - khong co nhom), 79 / 89 / 96 (ho boi khach san), 82 (ke lai chuyen di dong duc - khong the hien muon), 112 (lo thich
# nghi thuc an - khong the hien muon)
ds = json.load(open(os.path.join(D, "cau_doc_lap_chatbot_test5_chua_nhan.json"), encoding="utf-8"))
dot1 = json.load(open(os.path.join(D, "cau_doc_lap_chatbot.json"), encoding="utf-8"))
out = [dict(id=x["id"], cau=x["cau"], so_thich=sorted(THICH.get(x["id"], [])), khong_thich=sorted(KHONG_THICH.get(x["id"], [])),
            tap="test5") for x in ds]
json.dump(dict(nguon=dot1["nguon"] + " - dot 5 (lay_mau_test5.py, seed 2030, loai cau dot 1-4)",
               gan_nhan="1 nguoi, SAU khi dong bang ban sua 'ho so / ho boi' va TRUOC khi chay mo hinh; chi bao cao MOT LAN",
               quy_tac=dot1["quy_tac"], cau=out),
          open(os.path.join(D, "cau_doc_lap_chatbot_test5.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} cau, {sum(bool(x['so_thich']) for x in out)} co so thich")

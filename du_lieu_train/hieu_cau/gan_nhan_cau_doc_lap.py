# -*- coding: utf-8 -*-
"""Gan nhan 160 cau doc lap (MartinDang travel chatbot) - lam TRUOC khi chay bat ky mo hinh nao. 1 nguoi gan nhan."""
import json

F = r"D:\DoAnTotNghiep\tripbuilder\du_lieu_train\hieu_cau\cau_doc_lap_chatbot_chua_nhan.json"
RA = r"D:\DoAnTotNghiep\tripbuilder\du_lieu_train\hieu_cau\cau_doc_lap_chatbot.json"
AT, VH, MS, TL, TN, GT = "Ẩm thực", "Văn hóa & lịch sử", "Mua sắm", "Tâm linh", "Thiên nhiên & cảnh quan", "Giải trí về đêm"
THICH = {
    0: [AT], 1: [TN], 2: [MS], 3: [TN], 5: [GT], 8: [MS], 9: [AT], 11: [GT, MS], 14: [MS], 15: [GT, VH], 19: [TN],
    23: [GT], 25: [MS], 31: [TN], 34: [MS], 38: [GT, MS], 39: [GT, MS], 40: [VH], 41: [VH], 42: [VH, TL], 44: [MS],
    45: [GT, MS], 46: [GT], 47: [GT, MS], 50: [MS], 51: [GT, MS], 52: [TL], 59: [GT, MS], 60: [AT], 61: [GT, MS],
    70: [GT], 72: [TN], 73: [TN, GT, MS], 77: [AT], 78: [GT, MS], 81: [VH, MS], 82: [VH], 83: [TN], 87: [GT, MS],
    92: [TN], 93: [VH], 95: [GT, MS], 96: [MS], 105: [AT], 107: [GT], 108: [MS], 109: [TN], 111: [GT, MS],
    112: [TN, GT], 117: [TN], 122: [GT], 123: [GT], 124: [TN], 125: [MS], 126: [GT], 128: [TN], 129: [TN],
    130: [GT], 135: [TN], 137: [GT], 139: [GT], 142: [GT, MS], 143: [MS], 145: [GT], 148: [VH], 149: [TN, GT, VH],
    150: [GT, MS], 152: [VH], 159: [MS]}
KHONG_THICH = {}           # khong cau nao the hien KHONG THICH mot NHOM trai nghiem (124: 'khong thich bien' nhung muon nui -> cung nhom)
QUY_TAC = ("Chi gan so thich khi nguoi dung the hien MUON lam / xem / tim hieu loai trai nghiem do (ke ca hoi ve mot dia "
           "diem cu the thuoc loai do: 'tim hieu ve nha tho X' -> Tam linh). Cau hoi thu tuc (bua an co bao gom, gia, dang "
           "ky, an toan, thoi tiet thuan tuy) va hoi thong tin MOT SAN PHAM TOUR (ten tour liet ke dia diem) -> khong co so "
           "thich. 'Hoat dong giai tri / vui choi / cong vien giai tri / show' -> Giai tri ve dem (nhom giai tri cua app); "
           "qua luu niem / cho / trung tam mua sam -> Mua sam; le hoi / lang co / bao tang / pho nguoi Hoa -> Van hoa & lich su; "
           "bien / lan / kayak / nui / rung / dao / hoat dong ngoai troi / mao hiem -> Thien nhien & canh quan.")
ds = json.load(open(F, encoding="utf-8"))
out = [dict(id=x["id"], cau=x["cau"], so_thich=sorted(THICH.get(x["id"], [])), khong_thich=sorted(KHONG_THICH.get(x["id"], [])),
            tap="dev" if x["id"] % 2 == 0 else "test") for x in ds]
json.dump(dict(nguon="HuggingFace MartinDang/travel-dataset-chatbot (cot inputs), loc cau co tu so thich, mau ngau nhien seed 2026",
               gan_nhan="1 nguoi, TRUOC khi chay mo hinh; chia dev (id chan) / test (id le)", quy_tac=QUY_TAC, cau=out),
          open(RA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
co = sum(bool(x["so_thich"]) for x in out)
print(f"{len(out)} cau, {co} cau co so thich; dev {sum(x['tap'] == 'dev' for x in out)}, test {sum(x['tap'] == 'test' for x in out)}")

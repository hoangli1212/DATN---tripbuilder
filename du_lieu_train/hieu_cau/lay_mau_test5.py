# -*- coding: utf-8 -*-
"""Lay mau TEST5 (120 cau) tu HuggingFace MartinDang/travel-dataset-chatbot (cot inputs) - SAU khi dong bang so_thich_v2.py
(ban co bo ten san pham, md5: so_thich_v2_dong_bang_4.md5 - ban sua "ho so / ho boi" sau TEST4), TRUOC khi gan nhan va TRUOC khi chay mo hinh.
Loc: cau co it nhat 1 tu chi so thich trong danh sach chung TU (khong lay tu bo tu khoa cua mo hinh), 15-250 ky tu, chua co
o dot 1-4; mau ngau nhien seed 2030."""
import glob
import json
import os
import random
import re

import pandas as pd

D = os.path.dirname(os.path.abspath(__file__))
TU = r"biển|núi|ẩm thực|món|chùa|đền|bảo tàng|mua sắm|\bchợ\b|giải trí|vui chơi|thiên nhiên|lịch sử|văn hóa|lễ hội|đảo|" \
     r"hang|thác|\bhồ\b|rừng|show|\bbar\b|khám phá|trải nghiệm|tham quan|thích"
da = set()
for f in ["cau_doc_lap_chatbot.json", "cau_doc_lap_chatbot_test2.json", "cau_doc_lap_chatbot_test3.json", "cau_doc_lap_chatbot_test4.json"]:
    da |= {x["cau"] for x in json.load(open(os.path.join(D, f), encoding="utf-8"))["cau"]}
cau = []
for f in sorted(glob.glob(os.path.join(D, "..", "..", "..", "du_lieu_ngoai", "hf", "MartinDang_travel-dataset-chatbot", "*.parquet"))):
    cau += pd.read_parquet(f, columns=["inputs"]).inputs.astype(str).tolist()
ung = sorted({c.strip() for c in cau if 15 <= len(c.strip()) <= 250 and re.search(TU, c.lower()) and c.strip() not in da})
random.Random(2030).shuffle(ung)
out = [dict(id=i, cau=c) for i, c in enumerate(ung[:120])]
json.dump(out, open(os.path.join(D, "cau_doc_lap_chatbot_test5_chua_nhan.json"), "w", encoding="utf-8"), ensure_ascii=False,
          indent=1)
print(len(ung), "ung vien ->", len(out), "cau")

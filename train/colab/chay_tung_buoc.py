# -*- coding: utf-8 -*-
"""Chay mot notebook dang .py TUNG O (giong bam Run tung o tren Colab) tren may ca nhan; in moc '=== BUOC ...' moi o.
Doi cau hinh bang bien moi truong CFG_THEM (JSON), vd CFG_THEM='{"EPOCHS": 10, "KIEN_NHAN": 3}'.
CHAY (tu thu muc tripbuilder\\colab, venv_sthgcn):
    ..\\..\\massive_steps\\external\\venv_sthgcn\\Scripts\\python.exe -u chay_tung_buoc.py train_reranker_colab.py"""
import os
import re
import sys
import time

F = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1] if len(sys.argv) > 1 else "train_cosine_colab.py")
src = open(F, encoding="utf-8").read()
o = re.split(r"^# %%(.*)$", src, flags=re.M)                       # [truoc, tieu de 1, than 1, tieu de 2, than 2, ...]
g = {"__file__": F, "__name__": "__main__"}
for tieu_de, than in zip(o[1::2], o[2::2]):
    if "[markdown]" in tieu_de:
        continue
    t0 = time.time()
    print(f"\n=== BUOC{tieu_de} ===", flush=True)
    exec(compile(than, f"o:{tieu_de.strip()}", "exec"), g)
    print(f"--- xong ({time.time() - t0:.0f} s)", flush=True)

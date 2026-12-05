# -*- coding: utf-8 -*-
"""
MAY CHU NHUNG CAU + XEP HANG LAI (chay trong venv_sthgcn - co PyTorch). Ung dung app_vn.py chay trong .venv (khong co
PyTorch) goi may chu nay:

  POST http://127.0.0.1:8765/nhung
    {"cau": "..."}                                -> {"vec": [...]}            vector cau hoi (chuan hoa do dai 1)
    {"cac_cau": [...], "la_cau_hoi": true/false}  -> {"vecs": [[...], ...]}    nhieu cau (demo_cosine.py)
    {"rerank": {"cau": "...", "tai_lieu": [...]}} -> {"diem": [...]}           diem cross-encoder cho tung tai lieu

Mo hinh nhung + reranker doc tu ung_dung/vector_dia_diem.npz (train/huong2_cosine/tao_vector_ung_dung.py):
  nhung    multilingual-e5 tinh chinh toan quoc + cau tong hop (models/nhung_v3_e5_toan_quoc, kieu "e5"; tu 17/11/2026,
           truoc do PhoBERT models/nhung_phobert_ba_vung_v2 - vector cu sao luu o ung_dung/_sao_luu_phobert_20261117/)
  reranker BAAI/bge-reranker-v2-m3 (ban goc, fp16, max 512 token) - chi nap neu npz co truong "reranker"

CHAY (cua so rieng, tu thu muc tripbuilder\\ung_dung):
    ..\\.venv_gpu\\Scripts\\python.exe nhung_cau_server.py
"""

import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

os.environ.setdefault("HF_HOME", r"D:\DoAnTotNghiep\hf_cache")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "train/huong2_cosine"))
from tour_cosine import chuan_bi          # noqa: E402  ("query: " cho e5, tach tu pyvi cho PhoBERT)

z = np.load(os.path.join(HERE, "vector_dia_diem.npz"), allow_pickle=True)
DUONG, KIEU = str(z["mo_hinh"]), str(z["kieu"])
THIET_BI = "cuda" if torch.cuda.is_available() else "cpu"
from sentence_transformers import SentenceTransformer, CrossEncoder   # noqa: E402
MO_HINH = SentenceTransformer(DUONG, device=THIET_BI)
MO_HINH.max_seq_length = 256
RR = str(z["reranker"]) if "reranker" in z.files else None
XEP_LAI = CrossEncoder(RR, max_length=512, device=THIET_BI,
                       automodel_args={"torch_dtype": torch.float16} if THIET_BI == "cuda" else {}) if RR else None


class XuLy(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n).decode("utf-8"))
        if "rerank" in body:                        # xep hang lai: (cau, tai lieu) -> diem
            r = body["rerank"]
            if XEP_LAI is None:
                out = {"loi": "chua nap reranker"}
            else:
                t0 = time.time()
                d = XEP_LAI.predict([(r["cau"], t) for t in r["tai_lieu"]], batch_size=8, show_progress_bar=False)
                out = {"diem": np.asarray(d, float).tolist(), "giay": round(time.time() - t0, 3), "reranker": RR}
        elif "cac_cau" in body:                     # nhieu cau mot lan (demo_cosine.py: cau mo ta dia diem)
            V = MO_HINH.encode(chuan_bi(KIEU, body["cac_cau"], bool(body.get("la_cau_hoi", False))),
                               normalize_embeddings=True, batch_size=64)
            out = {"vecs": V.tolist(), "mo_hinh": DUONG}
        else:
            v = MO_HINH.encode(chuan_bi(KIEU, [body.get("cau", "")], True), normalize_embeddings=True)[0]
            out = {"vec": v.tolist(), "mo_hinh": DUONG}
        out = json.dumps(out).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print(f"May chu nhung cau: {DUONG} ({KIEU}) | reranker: {RR or 'khong'} | {THIET_BI} "
          f"tai http://127.0.0.1:8765/nhung", flush=True)
    HTTPServer(("127.0.0.1", 8765), XuLy).serve_forever()

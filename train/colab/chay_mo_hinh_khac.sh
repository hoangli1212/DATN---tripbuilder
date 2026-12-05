#!/bin/bash
# Train lan luot cac mo hinh khac PhoBERT tren may (GPU 4 GB). Chay tu thu muc tripbuilder/colab.
PY=../../massive_steps/external/venv_sthgcn/Scripts/python.exe
export PYTHONIOENCODING=utf-8 PYTHONUNBUFFERED=1 HF_HOME=D:/DoAnTotNghiep/hf_cache HF_HUB_OFFLINE=1
CFG_THEM='{"BASE": "intfloat/multilingual-e5-base", "EPOCHS": 6, "KIEN_NHAN": 2, "DONG_BANG_EMB": true, "TEN_RA": "mo_hinh_e5_base"}' \
  $PY -W ignore -u chay_tung_buoc.py train_cosine_colab.py > nhat_ky_e5_base.txt 2>&1
CFG_THEM='{"BASE": "AITeamVN/Vietnamese_Embedding", "EPOCHS": 4, "KIEN_NHAN": 2, "SO_LOP_TRAIN": 6, "BS": 32, "TEN_RA": "mo_hinh_vietnamese_embedding"}' \
  $PY -W ignore -u chay_tung_buoc.py train_cosine_colab.py > nhat_ky_vietnamese_embedding.txt 2>&1
echo XONG_TAT_CA

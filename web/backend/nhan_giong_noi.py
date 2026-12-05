# -*- coding: utf-8 -*-
"""
NHAN DANG GIONG NOI TIENG VIET TREN MAY CHU (22/11/2026) - PhoWhisper (VinAI, github.com/VinAIResearch/PhoWhisper, BSD-3;
fine-tune Whisper tren 844 gio tieng Viet nhieu giong vung mien) chay bang faster-whisper (github.com/SYSTRAN/faster-whisper,
MIT; CTranslate2). Mac dinh ban BASE da chuyen CTranslate2: diepho/PhoWhisper-base-ct2 (~290 MB, tu tai tu Hugging Face
lan dau dung, luu bo nho dem HF). CPU int8 (~0,5 GB RAM); ASR_THIET_BI=cuda de dung GPU (can thu vien CUDA 12).

TUY CHON (mac dinh TAT): ASR_BAT=1. Khi bat, nut 🎤 ghi am trong trinh duyet (MediaRecorder) roi gui may chu -> chay
duoc ca Firefox va AM THANH KHONG GUI cho Google / Microsoft (khac nhan dang cua trinh duyet). Am thanh chi nam trong bo
nho trong luc nhan dang, KHONG luu xuong dia. Gioi han 2 MB (~ 1 phut), toi da 60 giay.
Cau hinh: ASR_BAT, ASR_MO_HINH (ten tren Hugging Face hoac thu muc CTranslate2), ASR_THIET_BI (cpu | cuda).
"""
import io
import os
import threading

TOI_DA_BYTE = 2 * 1024 * 1024
TOI_DA_GIAY = 60
_khoa = threading.Lock()
_mh = [None]


class LoiGiongNoi(Exception):
    pass


def bat():
    return os.environ.get("ASR_BAT", "0") == "1"


def ten_mo_hinh():
    return os.environ.get("ASR_MO_HINH", "diepho/PhoWhisper-base-ct2")


def _mo_hinh():
    with _khoa:
        if _mh[0] is None:
            from faster_whisper import WhisperModel
            tb = os.environ.get("ASR_THIET_BI", "cpu")
            _mh[0] = WhisperModel(ten_mo_hinh(), device=tb, compute_type="int8" if tb == "cpu" else "int8_float16")
        return _mh[0]


def nhan_dang(du_lieu):
    """bytes am thanh (webm/opus tu MediaRecorder, wav, mp3...) -> chu tieng Viet."""
    if not bat():
        raise LoiGiongNoi("Máy chủ chưa bật nhận dạng giọng nói (ASR_BAT).")
    if not du_lieu or len(du_lieu) > TOI_DA_BYTE:
        raise LoiGiongNoi("Đoạn ghi âm trống hoặc quá dài (tối đa khoảng 1 phút).")
    try:
        mh = _mo_hinh()
        doan, info = mh.transcribe(io.BytesIO(du_lieu), language="vi", task="transcribe", beam_size=1,
                                   vad_filter=True, condition_on_previous_text=False)
        if getattr(info, "duration", 0) > TOI_DA_GIAY + 5:
            raise LoiGiongNoi("Đoạn ghi âm quá dài (tối đa 1 phút).")
        return " ".join(d.text.strip() for d in doan if d.text.strip()).strip()
    except LoiGiongNoi:
        raise
    except Exception as e:                                      # noqa: BLE001 - tep hong / thieu mo hinh
        raise LoiGiongNoi(f"Không nhận dạng được đoạn ghi âm ({type(e).__name__}).") from e

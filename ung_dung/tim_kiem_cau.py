# -*- coding: utf-8 -*-
"""
DIEM KHOP CAU NGUOI DUNG -> TAI LIEU DIA DIEM (huong 2), dung chung cho app_vn.py (Streamlit) va web/backend.

  - Co may chu nhung cau (e5 tinh chinh toan quoc, cong 8765): cos e5 + TF-IDF. Cau GO KHONG DAU: TF-IDF tren chu da BO
    DAU ca hai phia, trong so a chon tren val (train/huong2_cosine/chung_cat_tim_kiem.py); cau co dau giu nguyen cau hinh app (a chon tren 41 cau nguoi dung dev).
  - KHONG co may chu: bo ma hoa CHUNG CAT tu e5 (TF-IDF tu + n-gram ky tu bo dau -> SVD -> Ridge, chay CPU) + TF-IDF
    bo dau.
Ket qua: results/tim_kiem_chung_cat.md. (Truoc 17/11/2026 mo hinh nhung la PhoBERT.)
"""
import json
import os
import re
import unicodedata
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
F_CHUNG_CAT = os.path.join(os.path.dirname(HERE), "models", "tim_kiem_chung_cat.joblib")
MAY_CHU = "http://127.0.0.1:8765/nhung"
TACH_VE = r"[,;.]| và | với | rồi | cùng | va | voi | roi | cung "


def bo_dau(s):
    s = unicodedata.normalize("NFD", str(s).lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def khong_dau(cau):
    """cau go khong dau: sau khi bo dau khong doi (va co chu cai)."""
    c = str(cau).lower()
    return bool(re.search(r"[a-z]", c)) and bo_dau(c) == c


class TimKiemCau:
    def __init__(self, z, a_mac_dinh=0.9):
        """z = noi dung tep vector dia diem (vector_dia_diem*.npz)."""
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vec, self.ten, self.vung, self.tai_lieu = z["vec"], z["ten"], z["vung"], z["tai_lieu"]
        self.mo_hinh = str(z["mo_hinh"])
        self.a = float(z["a_lai"]) if "a_lai" in z.files else a_mac_dinh
        self.rr_k = int(z["rr_k"]) if "rr_k" in z.files else 0
        self.rr_b = float(z["rr_b"]) if "rr_b" in z.files else 0.0
        self.tf = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(self.tai_lieu)
        self.tf_tl = self.tf.transform(self.tai_lieu)
        self.tfb = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit([bo_dau(t) for t in self.tai_lieu])
        self.tfb_tl = self.tfb.transform([bo_dau(t) for t in self.tai_lieu])
        self.cc = None
        if os.path.exists(F_CHUNG_CAT):
            import joblib
            self.cc = joblib.load(F_CHUNG_CAT)

    # ------------------------------------------------------------------ ma hoa
    def _nhung(self, ve):
        qs = []
        for x in ve:
            req = urllib.request.Request(MAY_CHU, data=json.dumps({"cau": x}).encode("utf-8"),
                                         headers={"Content-Type": "application/json"})
            qs.append(json.loads(urllib.request.urlopen(req, timeout=8).read())["vec"])
        return np.array(qs, dtype=np.float32)

    def _chung_cat(self, ve):
        import scipy.sparse as sp
        cc = self.cc
        X = sp.hstack([cc["v_tu"].transform([c.lower() for c in ve]),
                       cc["v_kt"].transform([bo_dau(c) for c in ve])]).tocsr()
        Y = np.asarray(X @ cc["C"].T) @ cc["W"]
        return (Y / (np.linalg.norm(Y, axis=1, keepdims=True) + 1e-9)).astype(np.float32)

    # ------------------------------------------------------------------ diem
    def diem(self, cau, m, ep=None):
        """cau nguoi dung, m = mat na dia diem dang xet -> (diem 0-1 tren MOI dia diem, mo ta cach, co_nhung).
        ep (chi de danh gia): None = tu chon nhu app; "nhung" / "chung_cat" / "tf" = buoc dung mot nhanh."""
        ve = [cau] + [x.strip() for x in re.split(TACH_VE, cau) if len(x.split()) >= 3]
        kd = khong_dau(cau)
        if ep == "tf":                                       # TF-IDF co dau thuan (du phong CU cua app)
            s_tf = (self.tf_tl @ self.tf.transform(ve).T).toarray().max(1)
            s = (s_tf - s_tf[m].mean()) / (s_tf[m].std() + 1e-9)
            return (s - s[m].min()) / (s[m].max() - s[m].min() + 1e-9), "chỉ TF-IDF", False
        # cau khong dau: dung mo hinh chung cat neu no hon mo hinh nhung that tren VAL (chung_cat_tim_kiem.py, khoa khong_dau_dung)
        cc_cho_kd = bool(kd and self.cc is not None and self.cc.get("khong_dau_dung") == "chung_cat")
        if ep in ("nhung", "phobert"):
            cc_cho_kd = False
        try:
            if ep == "chung_cat":
                raise LookupError("buoc dung mo hinh chung cat")
            if cc_cho_kd:
                raise LookupError("cau khong dau -> mo hinh chung cat")
            Q, cach, co_nhung = self._nhung(ve), "hiểu nghĩa câu (e5) + từ khóa", True
            a = float(self.cc.get("a_nhung", self.cc.get("a_phobert"))) if (kd and self.cc) else self.a
            bo = kd
        except Exception:                                    # noqa: BLE001 - may chu chua chay / cau khong dau
            co_nhung = False
            if self.cc is not None:
                Q, a, bo = self._chung_cat(ve), float(self.cc["a"]), True
                cach = ("câu không dấu: hiểu nghĩa bằng mô hình rút gọn + từ khóa bỏ dấu" if cc_cho_kd else
                        "hiểu nghĩa câu bằng mô hình rút gọn (CPU) + từ khóa")
            else:
                Q, a, bo, cach = None, 0.0, kd, "chỉ so khớp từ khóa – máy chủ hiểu nghĩa câu chưa chạy"
        if bo:
            s_tf = (self.tfb_tl @ self.tfb.transform([bo_dau(x) for x in ve]).T).toarray().max(1)
        else:
            s_tf = (self.tf_tl @ self.tf.transform(ve).T).toarray().max(1)
        if m.sum() < 2:
            return None, cach, co_nhung
        zz = lambda x: (x - x[m].mean()) / (x[m].std() + 1e-9)          # noqa: E731
        if Q is None:
            s = zz(s_tf)
        else:
            s_cos = (self.vec @ Q.T).max(1)
            s = a * zz(s_cos) + (1 - a) * zz(s_tf)
        s = (s - s[m].min()) / (s[m].max() - s[m].min() + 1e-9)
        return s, cach, co_nhung

    def xep_lai(self, cau, s, m):
        """xep hang lai top K bang cross-encoder cua may chu (nhu app_vn.py); doi cho gia tri trong top K."""
        if not self.rr_k:
            return s, ""
        idx = np.where(m)[0]
        top = idx[np.argsort(-s[idx])][:self.rr_k]
        try:
            req = urllib.request.Request(MAY_CHU, headers={"Content-Type": "application/json"},
                                         data=json.dumps({"rerank": {"cau": cau, "tai_lieu": [
                                             str(self.tai_lieu[i]) for i in top]}}).encode("utf-8"))
            r = json.loads(urllib.request.urlopen(req, timeout=30).read())
            rr = np.array(r["diem"], float)
            zt = lambda x: (x - x.mean()) / (x.std() + 1e-9)            # noqa: E731
            ket_hop = self.rr_b * zt(rr) + (1 - self.rr_b) * zt(s[top])
            s = s.copy()
            s[top[np.argsort(-ket_hop)]] = np.sort(s[top])[::-1]
            return s, f" + xếp hạng lại top {self.rr_k} bằng bge-reranker ({r.get('giay', 0):.1f} s)"
        except Exception:                                    # noqa: BLE001
            return s, " (chưa xếp hạng lại – máy chủ chưa nạp reranker)"

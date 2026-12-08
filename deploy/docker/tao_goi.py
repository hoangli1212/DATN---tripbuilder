"""DONG GOI APP THANH IMAGE DOCKER (dung boi deploy/cloudflare/chay_cong_khai.bat): chep ma + mo hinh + du lieu app THAT SU DUNG vao <thu_muc_ra>.

Khong chep: ung_dung/du_lieu_app (CSDL tai khoan / hanh vi / cache that), ban sao luu, mo hinh nhung chi de train,
du lieu thu thap tho cua ben thu ba (data_vn/ngoai tru tep app doc), cache '_*.json'.
Bien doi:
  - du_lieu_train/toan_quoc/hanh_trinh.csv: ten / ma tai khoan anh (YFCC, Commons) trong cot nhom + nguoi_dung doi sang
    MA GIA GIU THU TU (cung tien to, so thu hang) -> chia tap theo nguoi (sorted + seed) y het -> goi y khong doi.
  - sua_dia_diem (694 sua gia quan tri, 02/12/2026) xuat ra seed/sua_dia_diem.csv, KHONG kem email / id quan tri.
CHAY (o goc du an):  .venv/Scripts/python deploy/docker/tao_goi.py <thu_muc_ra>
"""
import csv
import glob
import os
import shutil
import sqlite3
import sys

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAY = os.path.dirname(os.path.abspath(__file__))
RA = os.path.abspath(sys.argv[1])
assert not RA.startswith(GOC + os.sep + "ung_dung"), "thu muc ra khong duoc nam trong du an"
if os.path.exists(RA):
    assert os.path.exists(os.path.join(RA, ".goi_hf")), f"{RA} da co va khong phai goi cu cua tao_goi.py - khong ghi de"
    shutil.rmtree(RA)
os.makedirs(RA)
open(os.path.join(RA, ".goi_hf"), "w").close()
CHEP = []


def chep(rel):
    nguon = os.path.join(GOC, rel)
    dich = os.path.join(RA, rel)
    os.makedirs(os.path.dirname(dich), exist_ok=True)
    shutil.copy2(nguon, dich)
    CHEP.append((rel, os.path.getsize(nguon)))


def la_tep(p):
    return os.path.isfile(p) and "__pycache__" not in p


def rel(p):
    return os.path.relpath(p, GOC).replace(os.sep, "/")


# ---- ma nguon
for p in glob.glob(os.path.join(GOC, "web", "backend", "*.py")):
    if not os.path.basename(p).startswith("kiem_thu"):
        chep(rel(p))
for p in glob.glob(os.path.join(GOC, "web", "backend", "ket_qua_danh_gia_tro_ly", "*")):
    chep(rel(p))
for p in glob.glob(os.path.join(GOC, "ung_dung", "*.py")) + glob.glob(os.path.join(GOC, "thu_vien", "*.py")) + \
        glob.glob(os.path.join(GOC, "train", "**", "*.py"), recursive=True):
    chep(rel(p))
# ---- giao dien da build
for p in glob.glob(os.path.join(GOC, "web", "frontend", "dist", "**", "*"), recursive=True):
    if la_tep(p):
        chep(rel(p))
# ---- du lieu + mo hinh
ds = set()
for dong in open(os.path.join(DAY, "tep_du_lieu.txt"), encoding="utf-8"):
    dong = dong.strip()
    if dong and not dong.startswith("#"):
        ds.add(dong)
for mau in ("models/*", "models/clip/*", "data_vn/toan_quoc/*", "data_vn/ban_do_ngoai_tuyen/*", "ung_dung/*"):
    for p in glob.glob(os.path.join(GOC, mau)):
        if la_tep(p) and not os.path.basename(p).startswith("_") and not p.endswith(".py"):
            ds.add(rel(p))
for r in sorted(ds):
    assert "du_lieu_app" not in r and "_sao_luu" not in r, r
    if r == "du_lieu_train/toan_quoc/hanh_trinh.csv":
        continue
    chep(r)

# ---- hanh_trinh.csv: ma gia giu thu tu cho tai khoan anh
ht = pd.read_csv(os.path.join(GOC, "du_lieu_train", "toan_quoc", "hanh_trinh.csv"), encoding="utf-8-sig", dtype=str,
                 keep_default_na=False)
anh = ht.nguon != "tour"
ten = sorted(set(ht.loc[anh, "nguoi_dung"]) | set(ht.loc[anh, "nhom"]))
ma = {}
for tien_to in sorted({t.split(":", 1)[0] for t in ten}):
    nhom_ten = [t for t in ten if t.split(":", 1)[0] == tien_to]
    for i, t in enumerate(nhom_ten):                      # ten da sorted -> so thu hang giu dung thu tu trong tien to
        ma[t] = f"{tien_to}:u{i:05d}"
for cot in ("nguoi_dung", "nhom"):
    ht.loc[anh, cot] = ht.loc[anh, cot].map(ma)
ht.loc[anh, "url"] = ""
dich = os.path.join(RA, "du_lieu_train", "toan_quoc", "hanh_trinh.csv")
os.makedirs(os.path.dirname(dich), exist_ok=True)
ht.to_csv(dich, index=False, encoding="utf-8-sig")
CHEP.append(("du_lieu_train/toan_quoc/hanh_trinh.csv (ma gia)", os.path.getsize(dich)))

# ---- seed sua gia quan tri (chi doc CSDL that)
c = sqlite3.connect("file:" + os.path.join(GOC, "ung_dung", "du_lieu_app", "tai_khoan.db").replace("\\", "/") + "?mode=ro",
                    uri=True)
COT = ["t", "vung", "ten", "truong", "gia_tri", "gia_tri_cu", "ly_do", "con_hieu_luc"]
hang = c.execute(f"SELECT {', '.join(COT)} FROM sua_dia_diem ORDER BY id").fetchall()
c.close()
os.makedirs(os.path.join(RA, "seed"))
with open(os.path.join(RA, "seed", "sua_dia_diem.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(COT)
    w.writerows(hang)

# ---- tep dung image
for f in ("Dockerfile", "requirements.txt", "khoi_dong.py"):
    if os.path.exists(os.path.join(DAY, f)):
        shutil.copy2(os.path.join(DAY, f), os.path.join(RA, f))
# .goi_hf: danh dau goi cu -> lan sau duoc ghi de (khong ghi de thu muc la)

tong = sum(s for _, s in CHEP)
print(f"chep {len(CHEP)} tep, {tong / 1e6:.0f} MB; sua gia: {len(hang)} dong; ma gia: {len(ma)} tai khoan anh -> {RA}")

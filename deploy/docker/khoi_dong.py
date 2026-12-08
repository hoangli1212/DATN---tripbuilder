"""KHOI DONG TRONG CONTAINER: chuan bi CSDL roi chay uvicorn (cong 7860).
1. CSDL tai khoan (volume Docker tb_du_lieu; lan dau la CSDL trong): nap seed/sua_dia_diem.csv (694 sua gia
   quan tri) neu bang con trong.
2. Tao tai khoan quan tri tu bien moi truong QT_EMAIL + QT_MAT_KHAU (deploy/cloudflare/.env; khong ghi trong ma).
3. uvicorn --proxy-headers: gioi han tan suat tinh theo IP that cua nguoi dung, khong theo IP duong ham / proxy."""
import csv
import os
import sys

GOC = os.path.dirname(os.path.abspath(__file__))
BE = os.path.join(GOC, "web", "backend")
sys.path.insert(0, BE)
import tai_khoan as tk  # noqa: E402

seed = os.path.join(GOC, "seed", "sua_dia_diem.csv")
with tk.ket_noi() as c:
    if os.path.exists(seed) and c.execute("SELECT COUNT(*) FROM sua_dia_diem").fetchone()[0] == 0:
        with open(seed, encoding="utf-8") as f:
            r = csv.DictReader(f)
            cot = r.fieldnames
            hang = [[d[k] if d[k] != "" else None for k in cot] for d in r]
        c.executemany(f"INSERT INTO sua_dia_diem ({', '.join(cot)}) VALUES ({', '.join('?' * len(cot))})", hang)
        print(f"[khoi_dong] nap {len(hang)} sua gia quan tri", flush=True)

em, mk = os.environ.get("QT_EMAIL", "").strip(), os.environ.get("QT_MAT_KHAU", "")
if em and mk:
    try:
        print("[khoi_dong] tai khoan quan tri:", tk.tao_quan_tri(em, os.environ.get("QT_TEN", "Quản trị viên"), mk), flush=True)
    except Exception as e:                               # mat khau yeu / email sai: van chay app, chi bao loi
        print("[khoi_dong] KHONG tao duoc quan tri:", e, flush=True)
else:
    print("[khoi_dong] chua dat QT_EMAIL / QT_MAT_KHAU -> khong co tai khoan quan tri", flush=True)

os.chdir(BE)
cong = os.environ.get("PORT", "7860")
os.execv(sys.executable, [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", cong,
                          "--proxy-headers", "--forwarded-allow-ips", "*"])

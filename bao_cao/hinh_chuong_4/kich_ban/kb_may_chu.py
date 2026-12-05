"""May chu TAM de chup kich ban thu nghiem: cong 8011, CSDL tam (kb_tmp), giu khoa Groq/Tavily/WeatherAPI that.
Khong ghi vao ung_dung/du_lieu_app/*.db. CHAY: .venv/Scripts/python kb_may_chu.py"""
import os
import shutil
import subprocess
import sys

GOC = r"d:\DoAnTotNghiep\tripbuilder"
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kb_tmp")
os.makedirs(TMP, exist_ok=True)
APP = os.path.join(GOC, "ung_dung", "du_lieu_app")
for f in ("anh_them_cache.json", "duong_di.db", "tra_web_cache.json"):
    if os.path.exists(os.path.join(APP, f)) and not os.path.exists(os.path.join(TMP, f)):
        shutil.copy2(os.path.join(APP, f), os.path.join(TMP, f))
env = dict(os.environ)
env.update(TAI_KHOAN_DB=os.path.join(TMP, "tk.db"), HANH_VI_DB=os.path.join(TMP, "hv.db"),
           CAU_HINH_EMAIL=os.path.join(TMP, "email.json"), DUONG_DI_DB=os.path.join(TMP, "duong_di.db"),
           VAPID_FILE=os.path.join(TMP, "vapid.pem"), SESSION_SECRET="kich-ban-thu-nghiem", TAT_THONG_BAO_DAY="1",
           ANH_THEM_CACHE=os.path.join(TMP, "anh_them_cache.json"), TRA_WEB_CACHE=os.path.join(TMP, "tra_web_cache.json"),
           TY_GIA_FILE=os.path.join(TMP, "ty_gia.json"), ANH_NHAT_KY_DIR=os.path.join(TMP, "anh_nhat_ky"),
           GIOI_HAN_TAT="1", PYTHONIOENCODING="utf-8")
for k in ("SENTRY_DSN",):
    env.pop(k, None)
# tai khoan quan tri trong CSDL tam
subprocess.run([sys.executable, "-c", "import tai_khoan as T; print(T.tao_quan_tri('quantri@vidu.vn','Quản trị viên','QuanTri@2026'))"],
               cwd=os.path.join(GOC, "web", "backend"), env=env, check=True)
os.execve(sys.executable, [sys.executable, "-m", "uvicorn", "main:app", "--port", "8011"], env) if os.name != "nt" else \
    sys.exit(subprocess.call([sys.executable, "-m", "uvicorn", "main:app", "--port", "8011"], cwd=os.path.join(GOC, "web", "backend"), env=env))

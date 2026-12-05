@echo off
chcp 65001 >nul
REM ============================================================================================
REM  CHAY UNG DUNG (backend + giao dien da build, 1 cong) -> http://localhost:8000
REM  Lan dau mo: may chu can ~30-60 giay nap mo hinh. Dong cua so nay de tat.
REM ============================================================================================
cd /d "%~dp0"
set PY=%~dp0.venv\Scripts\python.exe
if not exist "%PY%" set PY=%~dp0..\massive_steps\.venv\Scripts\python.exe
if not exist "%PY%" (
  echo Chua co moi truong Python - hay chay cai_dat.bat truoc.
  pause
  exit /b 1
)
if not exist "%~dp0web\frontend\dist\index.html" (
  echo Chua build giao dien - hay chay cai_dat.bat truoc.
  pause
  exit /b 1
)
echo  Mo trinh duyet: http://localhost:8000
start "" http://localhost:8000
cd /d "%~dp0web\backend"
"%PY%" -m uvicorn main:app --port 8000
pause

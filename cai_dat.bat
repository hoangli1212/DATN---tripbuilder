@echo off
chcp 65001 >nul
REM ============================================================================================
REM  CAI DAT MOI TRUONG PYTHON RIENG CHO tripbuilder (.venv) + build giao dien web
REM  Can: Python 3.12 (lenh "py -3.12"), Node.js 18+ (lenh "npm"). Chay 1 lan, ~5-10 phut.
REM  May chu nhung cau e5 (khong bat buoc, can GPU): xem requirements-gpu.txt
REM ============================================================================================
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Tao moi truong .venv ...
  py -3.12 -m venv .venv || (echo Khong tao duoc .venv - hay cai Python 3.12 & pause & exit /b 1)
)
echo [2/3] Cai thu vien (requirements.txt) ...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo Cai thu vien loi & pause & exit /b 1)
echo [3/3] Build giao dien web ...
cd web\frontend
call npm install || (echo npm install loi & pause & exit /b 1)
call npm run build || (echo npm run build loi & pause & exit /b 1)
cd /d "%~dp0"
echo.
echo  Xong. Chay ung dung: chay_ung_dung.bat
echo  Tao quan tri vien:  .venv\Scripts\python.exe web\backend\tao_quan_tri.py admin@vidu.vn "Quan tri"
pause

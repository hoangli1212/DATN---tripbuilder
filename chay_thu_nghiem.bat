@echo off
chcp 65001 >nul
REM ============================================================================================
REM  CHAY BUOI THU NGHIEM VOI NGUOI DUNG (so sanh mu 2 lich + phieu khao sat)
REM  - Du lieu ghi vao co so du lieu RIENG cua thu nghiem (khong lan du lieu chay thu cu)
REM  - Nguoi tham gia mo dia chi in ra ben duoi (may nay hoac dien thoai cung Wi-Fi)
REM  - Ke hoach day du: bao_cao\ke_hoach_thu_nghiem_nguoi_dung.md
REM ============================================================================================
cd /d "%~dp0"
set HANH_VI_DB=%~dp0ung_dung\du_lieu_app\thu_nghiem_nguoi_dung.db
set PY=%~dp0.venv\Scripts\python.exe
if not exist "%PY%" set PY=%~dp0..\massive_steps\.venv\Scripts\python.exe
if not exist "%PY%" (
  echo Khong tim thay Python tai %PY% - hay chay cai_dat.bat truoc
  pause
  exit /b 1
)
if not exist "%~dp0web\frontend\dist\index.html" (
  echo Chua build giao dien: chay "npm run build" trong web\frontend truoc.
  pause
  exit /b 1
)
echo.
echo  Co so du lieu thu nghiem: %HANH_VI_DB%
echo.
echo  Nguoi tham gia mo:
echo     - tren may nay:              http://localhost:8000
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /c:"IPv4"') do (
  for /f "tokens=* delims= " %%b in ("%%a") do echo     - dien thoai cung Wi-Fi:     http://%%b:8000
)
echo.
echo  Xem nhanh so luot trong buoi: http://localhost:8000/api/so_sanh/thong_ke
echo  Lan dau Windows co the hoi cho phep Python qua tuong lua: chon "Private networks".
echo  Dong cua so nay de ket thuc buoi thu nghiem.
echo.
cd /d "%~dp0web\backend"
"%PY%" -m uvicorn main:app --host 0.0.0.0 --port 8000
pause

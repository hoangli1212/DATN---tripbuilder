@echo off
chcp 65001 >nul
REM ============================================================================================
REM  MO APP RA INTERNET QUA CLOUDFLARE TUNNEL (mien phi, khong can tai khoan)
REM  - App chay trong Docker (image tripbuilder-cong), CSDL RIENG trong volume tb_du_lieu: nguoi dung tren mang
REM    KHONG ghi vao ung_dung\du_lieu_app that. Khoa Groq / WeatherAPI lay tu bien moi truong Windows.
REM  - Tai khoan quan tri rieng: deploy\cloudflare\.env (QT_EMAIL / QT_MAT_KHAU).
REM  - Dia chi https://....trycloudflare.com hien trong cua so nay va DOI moi lan chay. Dong cua so = tat duong ham.
REM  - "chay_cong_khai.bat cap_nhat": dong goi lai ma moi nhat + build lai image (du lieu trong volume giu nguyen).
REM ============================================================================================
cd /d "%~dp0..\.."
set PY=.venv\Scripts\python.exe
set ANH=tripbuilder-cong:latest

docker info >nul 2>&1
if errorlevel 1 (
  echo Dang mo Docker Desktop...
  start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
  for /l %%i in (1,1,60) do (
    timeout /t 3 >nul
    docker info >nul 2>&1 && goto docker_san
  )
  echo Docker khong khoi dong duoc.& pause & exit /b 1
)
:docker_san

if /i "%1"=="cap_nhat" goto build
docker image inspect %ANH% >nul 2>&1 && goto chay
:build
echo Dong goi ma + du lieu app va build image (vai phut)...
"%PY%" deploy\docker\tao_goi.py "%TEMP%\goi_tripbuilder_cong" || (pause & exit /b 1)
docker build -t %ANH% "%TEMP%\goi_tripbuilder_cong" || (pause & exit /b 1)
docker rm -f tb_cong >nul 2>&1

:chay
docker start tb_cong >nul 2>&1 || docker run -d --name tb_cong --restart unless-stopped -p 127.0.0.1:7862:7860 ^
  --env-file deploy\cloudflare\.env -e GROQ_API_KEY -e WEATHERAPI_KEY ^
  -v tb_du_lieu:/home/user/app/ung_dung/du_lieu_app %ANH% >nul || (pause & exit /b 1)
echo Cho app nap mo hinh (~1 phut)...
powershell -NoProfile -Command "for($i=0;$i -lt 100;$i++){try{if((Invoke-RestMethod http://127.0.0.1:7862/api/trang_thai -TimeoutSec 3).san_sang){exit 0}}catch{};Start-Sleep 3};exit 1"
if errorlevel 1 (echo App chua san sang - xem: docker logs tb_cong & pause & exit /b 1)
echo App san sang tai http://127.0.0.1:7862 . Mo duong ham Cloudflare - tim dong https://....trycloudflare.com ben duoi:
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --no-autoupdate --edge-ip-version 4 --url http://127.0.0.1:7862

@echo off
chcp 65001 >nul
REM TAT BAN CONG KHAI: dung container tb_cong (du lieu trong volume tb_du_lieu giu nguyen). Duong ham tat khi dong cua so chay_cong_khai.
docker stop tb_cong
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='cloudflared.exe'\" | Where-Object { $_.CommandLine -like '*127.0.0.1:7862*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Da tat.

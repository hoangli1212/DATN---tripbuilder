@echo off
chcp 65001 >nul
REM PHAN TICH KET QUA THU NGHIEM NGUOI DUNG -> results\so_sanh_nguoi_dung.md (ti le chon, kiem dinh dau, theo nguoi,
REM chenh so sao, thien lech vi tri, hieu ung truc tiep / khai quat cua ca nhan hoa) + diem SUS.
cd /d "%~dp0"
set HANH_VI_DB=%~dp0ung_dung\du_lieu_app\thu_nghiem_nguoi_dung.db
set PYTHONIOENCODING=utf-8
set PY=%~dp0.venv\Scripts\python.exe
if not exist "%PY%" set PY=%~dp0..\massive_steps\.venv\Scripts\python.exe
if not exist "%HANH_VI_DB%" (
  echo Chua co du lieu thu nghiem: chay chay_thu_nghiem.bat va moi nguoi tham gia truoc.
  pause
  exit /b 1
)
"%PY%" -W ignore train\danh_gia_app\phan_tich_so_sanh.py
"%PY%" -W ignore -c "import sqlite3,os; from statistics import mean, stdev; import sys; sys.path.insert(0, 'ung_dung'); from ghi_hanh_vi import diem_sus; c = sqlite3.connect(os.environ['HANH_VI_DB']); r = c.execute('select sus_1,sus_2,sus_3,sus_4,sus_5,sus_6,sus_7,sus_8,sus_9,sus_10,hai_long,hop_so_thich,hop_ngan_sach,se_dung from khao_sat k join phien p using (ma_phien) where p.dong_y = 1').fetchall(); s = [diem_sus(x[:10]) for x in r]; print(); print('PHIEU KHAO SAT:', len(r), 'phieu'); print('SUS trung binh: %%.1f (do lech chuan %%.1f)' %% (mean(s), stdev(s) if len(s) > 1 else 0) if s else 'chua co phieu'); [print('  %%s: %%.2f / 5' %% (t, mean(x[10 + i] for x in r))) for i, t in enumerate(['hai long', 'hop so thich', 'hop ngan sach', 'se dung']) if r]"
echo.
echo Ket qua chi tiet: results\so_sanh_nguoi_dung.md
pause

@echo off
rem Kiem tra do on dinh tren may nay: bai kiem thu, quet quy tac, giao dien that.
rem Uu tien lenh "py" (di kem bo cai Python tu python.org); may khong co "py" thi dung "python".
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% kiem_tra.py
echo.
pause

@echo off
rem Mo phan mem Khong Bo Sot.
rem Uu tien lenh "py" (di kem bo cai Python tu python.org, khong can tich "Add python.exe to PATH");
rem may khong co "py" thi dung "python".
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% chay.py || (echo. & echo Khong mo duoc phan mem. Kiem tra: da giai nen ca thu muc chua, da cai Python 3.8 tro len chua. & pause)

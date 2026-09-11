@echo off
title Khoi chay PAKMA 2002
cd /d "%~dp0Sources"

if not exist "Pakma.exe" (
    echo [Thong bao] Khong tim thay Sources\Pakma.exe!
    echo Vui long nhap dup chuot vao "build_and_run.bat" de bien dich project truoc.
    echo.
    pause
    exit /b 1
)

start "" "%~dp0Sources\Pakma.exe"
exit /b 0

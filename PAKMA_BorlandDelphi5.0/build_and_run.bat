@echo off
setlocal DisableDelayedExpansion
title Bien dich va khoi chay PAKMA 2002 (Delphi 7)

echo ======================================================================
echo          PAKMA 2002 - Script Build va Khoi Chay [Delphi 7]
echo ======================================================================
echo.

cd /d "%~dp0"

echo [1/3] Dang tim kiem trinh bien dich Delphi 7...
set DCC32=

:: 1. Kiem tra Registry (ca 64-bit va 32-bit Windows)
for /f "tokens=2*" %%A in ('reg query "HKLM\SOFTWARE\Wow6432Node\Borland\Delphi\7.0" /v RootDir 2^>nul') do (
    if exist "%%B\Bin\dcc32.exe" set DCC32="%%B\Bin\dcc32.exe"
)
if not defined DCC32 (
    for /f "tokens=2*" %%A in ('reg query "HKLM\SOFTWARE\Borland\Delphi\7.0" /v RootDir 2^>nul') do (
        if exist "%%B\Bin\dcc32.exe" set DCC32="%%B\Bin\dcc32.exe"
    )
)

:: 2. Kiem tra cac duong dan mac dinh
if not defined DCC32 (
    if exist "D:\delphi7\Borland\Delphi7\Bin\dcc32.exe" (
        set DCC32="D:\delphi7\Borland\Delphi7\Bin\dcc32.exe"
    ) else if exist "C:\Program Files (x86)\Borland\Delphi7\Bin\dcc32.exe" (
        set DCC32="C:\Program Files (x86)\Borland\Delphi7\Bin\dcc32.exe"
    ) else if exist "C:\Program Files\Borland\Delphi7\Bin\dcc32.exe" (
        set DCC32="C:\Program Files\Borland\Delphi7\Bin\dcc32.exe"
    )
)

:: 3. Kiem tra PATH he thong
if not defined DCC32 (
    where dcc32.exe >nul 2>&1
    if not errorlevel 1 (
        set DCC32=dcc32.exe
    )
)

if not defined DCC32 (
    echo [Loi] Khong tim thay trinh bien dich Delphi 7 dcc32.exe.
    echo Vui long kiem tra lai xem may ban da cai dat Delphi 7 chua.
    echo.
    pause
    exit /b 1
)

echo Tim thay Delphi 7 tai: %DCC32%
echo.

echo [2/3] Dang bien dich cac module cua project...
cd /d "%~dp0Sources"

echo  - Dang bien dich PakCassy.dll...
%DCC32% -B -Q -E"." PakCassy\PakCassy.dpr
if errorlevel 1 (
    echo [Loi] Bien dich PakCassy.dll that bai.
    echo.
    pause
    exit /b 1
)

echo  - Dang bien dich Pakma.exe...
%DCC32% -B -Q -E"." Pakma.dpr
if errorlevel 1 (
    echo [Loi] Bien dich Pakma.exe that bai.
    echo.
    pause
    exit /b 1
)

echo.
echo [3/3] Bien dich thanh cong. File thuc thi: Sources\Pakma.exe
echo Dang khoi dong PAKMA 2002...
echo.

start "" "%~dp0Sources\Pakma.exe"
exit /b 0

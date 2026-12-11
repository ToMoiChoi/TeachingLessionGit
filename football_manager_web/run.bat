@echo off
setlocal
cd /d "%~dp0"
title Football Manager Web

echo ========================================================
echo   FOOTBALL MANAGER WEB - PHIEN BAN FC MOBILE 24/25
echo ========================================================
echo.

:: [1] Giai phong cong 5000 va dong cac tien trinh cu
echo [1/3] Dang kiem tra va giai phong cong 5000...
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Get-NetTCPConnection -LocalPort 5000 -State Listen -EA Stop | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -EA 0 } } catch {}; exit 0" >nul 2>&1
taskkill /f /im FootballManager.exe >nul 2>&1

:: [2] Xac dinh trinh thong dich Python (uu tien .venv cuc bo)
set "PY_EXE=python"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -c "import sys" >nul 2>&1
    if not errorlevel 1 (
        set "PY_EXE=.venv\Scripts\python.exe"
    ) else (
        echo [CANH BAO] .venv bi hong ^(tao tu may khac, tro toi Python khong ton tai^). Dung Python he thong.
    )
)

echo [2/3] Dang kiem tra thu vien (%PY_EXE%)...
set "NEED_PSYCOPG="
if defined DATABASE_URL set "NEED_PSYCOPG=1"
if defined POSTGRES_URL set "NEED_PSYCOPG=1"
if defined FM_DB_URI set "NEED_PSYCOPG=1"

"%PY_EXE%" -c "import flask, flask_sqlalchemy" >nul 2>&1
if %errorlevel% neq 0 (
    echo Dang cai dat cac thu vien can thiet...
    set "DISABLE_SQLALCHEMY_CEXT=1"
    "%PY_EXE%" -m pip install -r requirements.txt --disable-pip-version-check
)

:: Neu dung Postgres dung chung (DATABASE_URL/POSTGRES_URL/FM_DB_URI) thi can driver psycopg
if defined NEED_PSYCOPG (
    "%PY_EXE%" -c "import psycopg" >nul 2>&1
    if errorlevel 1 (
        echo Dang cai driver Postgres ^(psycopg^)...
        "%PY_EXE%" -m pip install "psycopg[binary]>=3.1" --disable-pip-version-check
    )
)

:: [3] Khoi chay Game Server (app.py se tu dong mo trinh duyet)
echo [3/3] Dang khoi dong Game Server...
echo.
echo ========================================================
echo   GAME DA SAN SANG TAI: http://127.0.0.1:5000
echo   Giao dien Doi Hinh:   http://127.0.0.1:5000/squad
echo   Vui long khong dong cua so nay trong khi choi game!
echo ========================================================
echo.

"%PY_EXE%" app.py
if %errorlevel% neq 0 (
    echo.
    echo [LOI] Khong the khoi chay game!
    pause
)

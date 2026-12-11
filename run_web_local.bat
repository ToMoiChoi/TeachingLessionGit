@echo off
cd /d "%~dp0"
echo ========================================================
echo   KHOI DONG BAN WEB LOCAL - TRANG TONG HOP GAME
echo ========================================================
rem Dung 127.0.0.1 chu KHONG dung localhost: pygbag gap "localhost" se tuong
rem la server dev cua no va tai pygame tu /cdn/ local -> loi 404.
echo Dang mo trinh duyet tai http://127.0.0.1:8000 ...
start http://127.0.0.1:8000
rem Dung server rieng (tools\web_local_server.py) thay cho "python -m http.server":
rem server tinh khong chay duoc Flask nen bam Football Manager bi loi 404.
set "PY_EXE=python"
if exist "football_manager_web\.venv\Scripts\python.exe" set "PY_EXE=football_manager_web\.venv\Scripts\python.exe"
"%PY_EXE%" -c "import flask, flask_sqlalchemy" >nul 2>&1
if %errorlevel% neq 0 "%PY_EXE%" -m pip install -r football_manager_web\requirements.txt --disable-pip-version-check
"%PY_EXE%" tools\web_local_server.py
if %errorlevel% neq 0 pause

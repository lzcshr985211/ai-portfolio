@echo off
chcp 65001 >nul
cd /d "%~dp0job-radar-agent"

rem 优先用项目自己的 .venv，其次 py -3，最后 PATH 上的 python
set "PY=%~dp0job-radar-agent\.venv\Scripts\python.exe"
set "PYARGS="
if exist "%PY%" goto check
set "PY=py"
set "PYARGS=-3"
py -3 -c "import sys, operator; raise SystemExit(0 if operator.ge(sys.version_info, (3, 9)) else 1)" >nul 2>nul
if not errorlevel 1 goto check
set "PY=python"
set "PYARGS="

:check
"%PY%" %PYARGS% -c "import sys, operator; raise SystemExit(0 if operator.ge(sys.version_info, (3, 9)) else 1)" >nul 2>nul
if errorlevel 1 goto badpython
"%PY%" %PYARGS% -c "import streamlit, openai, pydantic, dotenv, pandas" >nul 2>nul
if errorlevel 1 goto nodeps

echo 求职雷达 Agent 正在启动，请打开 http://127.0.0.1:8502
"%PY%" %PYARGS% -m streamlit run app.py --server.port 8502 --server.headless true
exit /b 0

:badpython
echo [错误] 没找到 Python 3.9+。
echo 请先安装 Python 3.9+，或在本目录创建虚拟环境：
echo   python -m venv .venv
echo   .venv\Scripts\python.exe -m pip install -r requirements.txt
pause
exit /b 1

:nodeps
echo [错误] 依赖还没装好。
echo 请在本目录执行：
echo   "%PY%" %PYARGS% -m pip install -r requirements.txt
pause
exit /b 1

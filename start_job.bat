@echo off
chcp 65001 >nul
cd /d "%~dp0job-radar-agent"
set PY=%~dp0..\rag-demo\.venv\Scripts\python.exe
if not exist "%PY%" set PY=C:\Users\lenovo\anaconda3\python.exe
echo 求职雷达 Agent  ->  http://127.0.0.1:8502
"%PY%" -m streamlit run app.py --server.port 8502

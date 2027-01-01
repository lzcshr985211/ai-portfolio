@echo off
chcp 65001 >nul
cd /d "%~dp0meeting-minutes-agent"
set PY=%~dp0..\rag-demo\.venv\Scripts\python.exe
if not exist "%PY%" set PY=C:\Users\lenovo\anaconda3\python.exe
echo 会议纪要 Agent  ->  http://127.0.0.1:8501
"%PY%" -m streamlit run app.py --server.port 8501

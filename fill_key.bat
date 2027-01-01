@echo off
chcp 65001 >nul
cd /d "%~dp0"
"C:\Users\lenovo\anaconda3\python.exe" fill_api_key.py
if errorlevel 1 pause

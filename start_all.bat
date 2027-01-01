@echo off
chcp 65001 >nul
start "meeting-agent" cmd /c "%~dp0start_meeting.bat"
start "job-agent" cmd /c "%~dp0start_job.bat"
echo 正在启动两个服务，稍等 8 秒...
timeout /t 8 >nul
start "" http://127.0.0.1:8501
start "" http://127.0.0.1:8502

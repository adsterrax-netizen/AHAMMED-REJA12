@echo off
cd /d "%~dp0"
if exist .venv\Scripts\python.exe (
  .venv\Scripts\python.exe main.py --diagnose
) else (
  py -3 main.py --diagnose
)
pause

@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe call setup.bat
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-optional.txt
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m unittest discover -s tests -v
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe main.py --self-test
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm --onefile --name REJA_AI --console --noupx main.py
if errorlevel 1 exit /b 1
dist\REJA_AI.exe --self-test
if errorlevel 1 exit /b 1
where iscc >nul 2>&1
if not errorlevel 1 iscc installer\installer.iss
echo Build output: dist\REJA_AI.exe

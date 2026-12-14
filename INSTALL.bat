@echo off
cd /d "%~dp0"
python -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pytest -q
if errorlevel 1 goto fail
echo Installation test complete. Configure local_config.json per README.
pause
exit /b 0
:fail
echo Installation failed. Review messages above.
pause
exit /b 1

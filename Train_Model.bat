@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run Setup.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install -r training\requirements.txt
if errorlevel 1 goto fail
.venv\Scripts\python.exe training\train.py
if errorlevel 1 goto fail
.venv\Scripts\python.exe package_extension.py
if errorlevel 1 goto fail
echo Training and Blender package complete.
pause
exit /b 0
:fail
echo Training failed. See the error above.
pause
exit /b 1

@echo off
setlocal
cd /d "%~dp0"
title ROOK VISION AI V1.0 - Setup
set PYTHONUTF8=1
call Find_Python.bat
if errorlevel 1 goto fail
"%ROOK_PY%" %ROOK_ARGS% prepare.py
if errorlevel 1 goto fail
"%ROOK_PY%" %ROOK_ARGS% web_studio.py --check-core
if errorlevel 1 goto fail
echo Installing optional screen capture and voice components. Internet is needed only for missing packages.
if not exist .venv\Scripts\python.exe (
  "%ROOK_PY%" %ROOK_ARGS% -m venv .venv
  if errorlevel 1 goto optionalfail
)
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto optionalfail
.venv\Scripts\python.exe web_studio.py --check-core
if errorlevel 1 goto fail
echo Core setup complete. Run Setup_AI.bat for local AI or Start_Blender_Offline.bat for lessons.
pause
exit /b 0
:optionalfail
echo Optional package installation failed. The bundled UI and offline AI can still run using Start.bat.
echo Screen capture or voice may be unavailable until you install missing packages.
pause
exit /b 1
:fail
echo Setup check failed. Check the messages above.
pause
exit /b 1

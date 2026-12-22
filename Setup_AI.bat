@echo off
setlocal
cd /d "%~dp0"
call Find_Python.bat
if errorlevel 1 goto failed
"%ROOK_PY%" %ROOK_ARGS% prepare.py --ai
if errorlevel 1 goto failed
"%ROOK_PY%" %ROOK_ARGS% web_studio.py --check
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo See README.md for manual or offline setup.
pause
exit /b 1

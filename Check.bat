@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
call Find_Python.bat
if errorlevel 1 goto fail
"%ROOK_PY%" %ROOK_ARGS% web_studio.py --check > System_Check.txt 2>&1
set "RESULT=%ERRORLEVEL%"
type System_Check.txt
echo Report saved to System_Check.txt
pause
exit /b %RESULT%
:fail
echo Could not locate Python.
pause
exit /b 1

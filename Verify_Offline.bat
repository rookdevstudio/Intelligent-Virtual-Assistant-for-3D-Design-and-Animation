@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
call Find_Python.bat
if errorlevel 1 goto fail
echo Checking files, model checksum, Python tests and dashboard logic.
echo This check does not launch the browser or Blender.
"%ROOK_PY%" %ROOK_ARGS% -u verify_offline.py
if errorlevel 1 goto fail
echo See Verification_Report.txt for the results.
pause
exit /b 0
:fail
echo Verification did not finish successfully. Check the errors above.
pause
exit /b 1

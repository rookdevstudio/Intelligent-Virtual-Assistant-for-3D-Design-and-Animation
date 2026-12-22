@echo off
setlocal
cd /d "%~dp0"
title ROOK VISION AI V1.0 - Local Studio
set PYTHONUTF8=1
call Find_Python.bat
if errorlevel 1 goto fail
"%ROOK_PY%" %ROOK_ARGS% prepare.py
if errorlevel 1 goto fail
if not exist frontend\dist\index.html (echo Missing frontend\dist\index.html in the ROOK project folder. & goto fail)
echo Opening ROOK VISION AI V1.0 - no Node.js or npm needed.
echo Keep this console open. If the browser does not appear, open the printed URL.
"%ROOK_PY%" %ROOK_ARGS% -u web_studio.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo ROOK could not start. Run Check.bat and send the full error text if needed.
pause
exit /b 1

@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
call Find_Python.bat
if errorlevel 1 goto done
"%ROOK_PY%" %ROOK_ARGS% -m unittest discover -s tests -v
:done
pause

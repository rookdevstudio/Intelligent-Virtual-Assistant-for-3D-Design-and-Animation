@echo off
rem Called by other launchers. Exports ROOK_PY and ROOK_ARGS.
set "ROOK_PY="
set "ROOK_ARGS="
if exist "%~dp0.venv\Scripts\python.exe" (
  "%~dp0.venv\Scripts\python.exe" -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
  if not errorlevel 1 (
    set "ROOK_PY=%~dp0.venv\Scripts\python.exe"
    exit /b 0
  )
)
if exist "%USERPROFILE%\AppData\Local\Python\pythoncore-3.11-64\python.exe" (
  set "ROOK_PY=%USERPROFILE%\AppData\Local\Python\pythoncore-3.11-64\python.exe"
  exit /b 0
)
py -3.11 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  set "ROOK_PY=py"
  set "ROOK_ARGS=-3.11"
  exit /b 0
)
py -3 -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
  set "ROOK_PY=py"
  set "ROOK_ARGS=-3"
  exit /b 0
)
python -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
  set "ROOK_PY=python"
  exit /b 0
)
echo Python 3.10 or newer not found. Install Python 3.11 with Add Python to PATH.
exit /b 1

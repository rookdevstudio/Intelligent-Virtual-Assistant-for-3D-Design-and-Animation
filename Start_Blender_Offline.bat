@echo off
setlocal
cd /d "%~dp0"
set "ROOK_DATA_DIR=%CD%\runtime\model"
set "ROOK_OFFLINE_PORT=8769"
set "ROOK_START_BLENDER=1"
set "DOTNET_CLI_TELEMETRY_OPTOUT=1"
set "POWERSHELL_TELEMETRY_OPTOUT=1"
call Start.bat

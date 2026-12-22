@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run Setup.bat first. & pause & exit /b 1)
.venv\Scripts\python.exe -m pip install pyinstaller
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --windowed --add-data "rookvision/mind_weights.json;rookvision" --name RookVisionAI --collect-submodules pywinauto --collect-submodules pyttsx3 studio.py
if errorlevel 1 goto fail
mkdir "dist\RookVisionAI\blender" 2>nul
copy /Y "blender\ROOK_Vision_Blender_Extension.zip" "dist\RookVisionAI\blender\" >nul
if errorlevel 1 goto fail
echo Build complete. Keep the entire dist\RookVisionAI folder.
pause
exit /b 0
:fail
echo Build or extension copy failed. Review the messages above.
pause
exit /b 1

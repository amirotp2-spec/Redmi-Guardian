@echo off
setlocal
cd /d %~dp0
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name RedmiGuardian redmi_guardian.py
echo.
echo Build finished. EXE: windows\dist\RedmiGuardian.exe
pause

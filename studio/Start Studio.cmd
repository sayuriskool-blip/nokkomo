@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
  py -3 server.py
  if errorlevel 1 pause
  exit /b
)
where python >nul 2>nul
if %errorlevel% equ 0 (
  python server.py
  if errorlevel 1 pause
  exit /b
)
echo Python 3.10 or newer is needed to start Nokkomo Studio.
echo Install Python from https://www.python.org/downloads/windows/
echo Or run: winget install -e --id Python.Python.3.12
echo Then double-click this file again.
pause

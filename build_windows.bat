@echo off
setlocal
cd /d "%~dp0"
title Build Distortioner for Windows

echo ==========================================
echo   DISTORTIONER - WINDOWS EXE BUILDER
echo ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher not found.
  echo Install Python 3.11 or 3.12 from https://www.python.org/downloads/windows/
  echo During installation, enable the Python Launcher and Add Python to PATH.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo Creating isolated build environment...
  py -3.12 -m venv .venv
  if errorlevel 1 (
    echo Could not create the environment. Check that Python 3.12 is installed.
    pause
    exit /b 1
  )
)

set "PY=.venv\Scripts\python.exe"
echo Installing application and packaging dependencies...
"%PY%" -m pip install --upgrade pip
if errorlevel 1 goto :failed
"%PY%" -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto :failed

echo.
echo Running automated image-processing tests...
"%PY%" -m unittest -v test_distortioner.py
if errorlevel 1 goto :failed

echo.
echo Building the standalone Windows application...
"%PY%" -m PyInstaller --noconfirm --clean --windowed --onefile --name Distortioner --hidden-import=tkinterdnd2 --collect-all tkinterdnd2 distortioner.py
if errorlevel 1 goto :failed

if not exist "dist\Distortioner.exe" (
  echo Build command finished but the EXE was not found.
  goto :failed
)

echo.
echo SUCCESS: dist\Distortioner.exe
echo You can copy that EXE anywhere and double-click it.
echo.
explorer "%CD%\dist"
pause
exit /b 0

:failed
echo.
echo BUILD FAILED. Read the error above and check BUILD_EXE.txt.
pause
exit /b 1

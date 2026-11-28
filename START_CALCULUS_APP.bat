@echo off
setlocal EnableExtensions
title Calculus in Motion - Automatic Launcher
color 0F

:: Always run from the folder where this batch file lives
cd /d "%~dp0"

echo ====================================================================
echo   CALCULUS IN MOTION  -  One-Click Automatic Launcher
echo ====================================================================
echo.

:: --------------------------------------------------------------------
:: 1. Check if Python is installed and working (skip Windows Store stub)
:: --------------------------------------------------------------------
set "PY_CMD="
python -c "import sys; assert sys.version_info >= (3, 8)" >nul 2>&1
if %errorlevel%==0 (
    set "PY_CMD=python"
) else (
    py -3 -c "import sys; assert sys.version_info >= (3, 8)" >nul 2>&1
    if %errorlevel%==0 (
        set "PY_CMD=py -3"
    )
)

if defined PY_CMD goto :check_deps

echo [!] Python 3 was not found on this computer.
echo.
where winget >nul 2>&1
if %errorlevel%==0 (
    echo [*] Installing Python 3 automatically via Windows Package Manager...
    echo     (Please click "Yes" if Windows asks for permission.)
    echo.
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    if %errorlevel%==0 (
        echo.
        echo [OK] Python installed! Please CLOSE this window and double-click
        echo      START_CALCULUS_APP.bat one more time to finish launching.
        echo.
        pause
        exit /b 0
    )
)

echo [!] Could not install Python automatically.
echo     Opening the official Python download page in your browser...
echo     1. Install Python and TICK the box "Add python.exe to PATH".
echo     2. After installing, double-click START_CALCULUS_APP.bat again.
echo.
start "" "https://www.python.org/downloads/"
pause
exit /b 1

:: --------------------------------------------------------------------
:: 2. Check required Python packages (flask, numpy, matplotlib)
:: --------------------------------------------------------------------
:check_deps
echo [1/3] Python detected:
%PY_CMD% --version
echo.

echo [2/3] Checking required dependencies (flask, numpy, matplotlib)...
%PY_CMD% -c "import flask, numpy, matplotlib" >nul 2>&1
if %errorlevel%==0 (
    echo [OK] All dependencies are already installed!
    goto :check_port
)

echo [*] Some dependencies are missing. Installing them automatically...
echo     (This only happens once and needs an internet connection.)
echo.
%PY_CMD% -m pip install --upgrade pip >nul 2>&1
%PY_CMD% -m pip install -r "%~dp0requirements.txt"
if not %errorlevel%==0 (
    echo [*] Retrying installation for current user...
    %PY_CMD% -m pip install --user -r "%~dp0requirements.txt"
)

:: Re-verify after installation
%PY_CMD% -c "import flask, numpy, matplotlib" >nul 2>&1
if not %errorlevel%==0 (
    echo.
    echo [ERROR] Failed to install required packages.
    echo         Please check your internet connection and double-click again.
    echo.
    pause
    exit /b 1
)
echo [OK] All dependencies installed successfully!

:: --------------------------------------------------------------------
:: 3. Check if the website is already running on localhost:5050
:: --------------------------------------------------------------------
:check_port
echo.
echo [3/3] Starting Calculus in Motion on http://127.0.0.1:5050 ...

%PY_CMD% -c "import socket; s=socket.socket(); s.settimeout(0.5); r=s.connect_ex(('127.0.0.1', 5050)); s.close(); exit(0 if r==0 else 1)" >nul 2>&1
if %errorlevel%==0 (
    echo [OK] The website is already running! Opening it in your browser...
    start "" "http://127.0.0.1:5050"
    echo.
    echo You can close this window safely.
    ping -n 4 127.0.0.1 >nul
    exit /b 0
)

:: --------------------------------------------------------------------
:: 4. Launch the Python server (app.py automatically opens the browser)
:: --------------------------------------------------------------------
echo.
echo ====================================================================
echo   WEBSITE IS LAUNCHING IN YOUR BROWSER:  http://127.0.0.1:5050
echo   Keep this black window open while presenting to your teacher.
echo   Close this window when you are completely finished.
echo ====================================================================
echo.

%PY_CMD% "%~dp0app.py"

if not %errorlevel%==0 (
    echo.
    echo [ERROR] The application stopped unexpectedly.
    pause
)
endlocal

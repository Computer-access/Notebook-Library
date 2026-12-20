@echo off
REM ------------------------------------------------------------
REM  Starts Notebook Library straight from the source code, without building it.
REM  Double-click it, or run it from a command prompt.
REM
REM  The first time it makes the virtual environment .venv and installs the packages in
REM  requirements.txt (this needs the internet and takes a few minutes). It does not run the
REM  tests and does not build anything, so it works even when build.bat stops at a test.
REM  If the program stops with an error, the message stays in this window.
REM ------------------------------------------------------------
setlocal EnableExtensions
cd /d "%~dp0"
set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"

REM The .venv breaks when the Python it was made from is removed or upgraded.
if exist "%PY%" (
    "%PY%" -c "import sys" >nul 2>&1
    if errorlevel 1 (
        echo The .venv folder does not work any more. Making it again...
        rmdir /s /q "%VENV%"
    )
)

if not exist "%PY%" (
    echo Making the virtual environment .venv ...
    python -m venv "%VENV%" >nul 2>&1
    if not exist "%PY%" py -3 -m venv "%VENV%"
    if not exist "%PY%" (
        echo.
        echo Python was not found. Install 64-bit Python from python.org
        echo and tick "Add python.exe to PATH" during setup.
        goto :fail
    )
)

REM Install the packages only when they are missing (quick on later runs).
"%PY%" -c "import wx, accessible_output2, win32com.client" >nul 2>&1
if errorlevel 1 (
    echo Installing the packages from requirements.txt ...
    "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto :fail
)

echo Starting Notebook Library from source...
"%PY%" main.py %*
if errorlevel 1 goto :fail
exit /b 0

:fail
echo.
echo Notebook Library could not start. Read the messages above.
pause
exit /b 1

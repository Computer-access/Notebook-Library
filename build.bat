@echo off
REM ------------------------------------------------------------
REM  Builds dist\NotebookLibrary\NotebookLibrary.exe with PyInstaller.
REM  Double-click it, or run it from a command prompt.
REM  "build.bat nopause" does not wait for a key at the end (used by build_installer.cmd).
REM
REM  Python and the packages are always started as  python -m ...  (never through
REM  .venv\Scripts\pyinstaller.exe or activate.bat). Those small launchers remember the
REM  folder the .venv was made in and stop working when the project folder is moved.
REM ------------------------------------------------------------
setlocal EnableExtensions
cd /d "%~dp0"
set "VENV=%~dp0.venv"
set "PY=%VENV%\Scripts\python.exe"

REM The .venv also breaks when the Python it was made from is removed or upgraded.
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

"%PY%" -m pip install --disable-pip-version-check --upgrade pip
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :fail

echo.
echo Running the tests...
"%PY%" -m unittest discover -s tests
if errorlevel 1 goto :fail

REM A running copy locks the files in dist, and PyInstaller then fails with "Access is denied".
tasklist /fi "imagename eq NotebookLibrary.exe" 2>nul | find /i "NotebookLibrary.exe" >nul
if not errorlevel 1 (
    echo.
    echo Notebook Library is running. Save your notes, close it and run this again.
    goto :fail
)

echo.
echo Building the program...
"%PY%" -m PyInstaller --noconfirm --clean NotebookLibrary.spec
if errorlevel 1 goto :fail
if not exist "dist\NotebookLibrary\NotebookLibrary.exe" goto :fail

echo.
echo Writing the manuals (English, Hindi, Kannada)...
"%PY%" tools\make_manuals.py "dist\NotebookLibrary\manuals"
if errorlevel 1 goto :fail

echo.
echo Build finished. The program is in dist\NotebookLibrary\NotebookLibrary.exe
echo To make the installer, run build_installer.cmd
if /i not "%~1"=="nopause" pause
exit /b 0

:fail
echo.
echo Build failed. Read the messages above.
if /i not "%~1"=="nopause" pause
exit /b 1

@echo off
REM ------------------------------------------------------------
REM  Makes the installer  installer\output\NotebookLibrary-Setup-<version>.exe
REM  with NSIS (https://nsis.sourceforge.io, version 3).
REM
REM  build_installer.cmd           builds the program first (build.bat), then the installer
REM  build_installer.cmd nobuild   only makes the installer from the existing dist folder
REM
REM  The version number is read from notebooklibrary\config.py (APP_VERSION).
REM ------------------------------------------------------------
setlocal EnableExtensions
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"

if /i not "%~1"=="nobuild" (
    call "%~dp0build.bat" nopause
    if errorlevel 1 goto :fail
)

if not exist "dist\NotebookLibrary\NotebookLibrary.exe" (
    echo dist\NotebookLibrary\NotebookLibrary.exe is missing. Run build.bat first.
    goto :fail
)
if not exist "dist\NotebookLibrary\manuals\manual-en.html" (
    echo The manuals are missing. Run build.bat first.
    goto :fail
)

REM ---- find makensis.exe ----
set "MAKENSIS="
for /f "delims=" %%M in ('where makensis.exe 2^>nul') do if not defined MAKENSIS set "MAKENSIS=%%M"
if not defined MAKENSIS if exist "%ProgramFiles(x86)%\NSIS\makensis.exe" set "MAKENSIS=%ProgramFiles(x86)%\NSIS\makensis.exe"
if not defined MAKENSIS if exist "%ProgramFiles%\NSIS\makensis.exe" set "MAKENSIS=%ProgramFiles%\NSIS\makensis.exe"
if not defined MAKENSIS (
    echo NSIS was not found. Install NSIS 3 from https://nsis.sourceforge.io and run this again.
    goto :fail
)

REM ---- read the version ----
REM config.py has the line   APP_VERSION = "2.1.0"
set "VERSION="
for /f "tokens=2 delims==" %%V in ('findstr /b /c:"APP_VERSION" notebooklibrary\config.py') do set "VERSION=%%V"
if not defined VERSION goto :noversion
set "VERSION=%VERSION: =%"
set "VERSION=%VERSION:"=%"
:noversion
if not defined VERSION (
    echo Could not read APP_VERSION from notebooklibrary\config.py
    goto :fail
)

REM ---- sign the program (only when a certificate is set, see SIGNING.md) ----
call "%~dp0sign.cmd" "dist\NotebookLibrary\NotebookLibrary.exe"
if errorlevel 1 goto :fail

echo.
echo Making the installer for version %VERSION% ...
"%MAKENSIS%" /V2 /DVERSION=%VERSION% "installer\NotebookLibrary.nsi"
if errorlevel 1 goto :fail
call "%~dp0sign.cmd" "installer\output\NotebookLibrary-Setup-%VERSION%.exe"
if errorlevel 1 goto :fail

echo.
echo Installer finished: installer\output\NotebookLibrary-Setup-%VERSION%.exe
if /i not "%~2"=="nopause" if /i not "%~1"=="nopause" pause
exit /b 0

:fail
echo.
echo Making the installer failed. Read the messages above.
if /i not "%~2"=="nopause" if /i not "%~1"=="nopause" pause
exit /b 1

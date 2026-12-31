@echo off
setlocal
cd /d "%~dp0"
title EntryNav 1 CarPlay Installer
if not exist "f31_carplay_installer.py" (
  echo f31_carplay_installer.py is missing.
  echo Fully unpack the ZIP and start this .cmd from the unpacked folder.
  echo Do not double-click inside the WinRAR/7-Zip window.
  pause
  exit /b 1
)
if exist "python\python.exe" (
  "python\python.exe" -u "f31_carplay_installer.py" %*
  goto done
)
where py >nul 2>&1
if not errorlevel 1 (
  py -3 -u "f31_carplay_installer.py" %*
  goto done
)
where python >nul 2>&1
if not errorlevel 1 (
  python -u "f31_carplay_installer.py" %*
  goto done
)
echo Python 3 was not found.
echo Fully unpack the ZIP; python\python.exe must be present.
pause
exit /b 1
:done
if errorlevel 1 pause
endlocal

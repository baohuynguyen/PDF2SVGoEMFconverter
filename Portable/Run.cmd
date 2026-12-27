@echo off
setlocal
if not exist "%~dp0.runtime" mkdir "%~dp0.runtime"
set "TEMP=%~dp0.runtime"
set "TMP=%TEMP%"
set "PATH=%~dp0Inkscape\bin;%SystemRoot%\System32;%SystemRoot%"
set "TCL_LIBRARY=%~dp0Inkscape\lib\tcl8.6"
set "TK_LIBRARY=%~dp0Inkscape\lib\tk8.6"
"%~dp0Inkscape\bin\python.exe" -E -s -B -X utf8 "%~dp0app.pyw" %*
if errorlevel 1 pause

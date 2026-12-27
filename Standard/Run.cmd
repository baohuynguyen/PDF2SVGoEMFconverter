@echo off
setlocal
python -B -c "import sys, tkinter; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 goto usepython
py -3 -B -c "import sys, tkinter; sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 goto usepy
echo Python 3.9 or newer with Tkinter is required.
echo Install Python with Tcl/Tk and enable PATH or the Windows Python launcher.
pause
exit /b 1
:usepy
py -3 -B -X utf8 "%~dp0app.pyw" %*
goto done
:usepython
python -B -X utf8 "%~dp0app.pyw" %*
:done
if errorlevel 1 pause

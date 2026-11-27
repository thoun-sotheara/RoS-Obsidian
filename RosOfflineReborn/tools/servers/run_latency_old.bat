@echo off
setlocal
cd /d "%~dp0..\.."
set "ROOT=%CD%\"
set "SRV=%ROOT%tools\servers"
set "LOG=%SRV%\logs"
if not defined PYTHON set "PYTHON=C:\Users\MYPC\AppData\Local\Programs\Python\Python314\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
"%PYTHON%" "%SRV%\latency_responder.py" 9999 > "%LOG%\LATENCY_OLD.txt" 2>&1
endlocal

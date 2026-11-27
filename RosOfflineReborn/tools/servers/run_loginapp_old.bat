@echo off
setlocal
cd /d "%~dp0..\.."
set "ROOT=%CD%\"
set "GAME=%ROOT%ros"
set "SRV=%ROOT%tools\servers"
set "LOG=%SRV%\logs"
if not defined PYTHON set "PYTHON=C:\Users\MYPC\AppData\Local\Programs\Python\Python314\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
set ROS_NO_BASEAPP=1
set "ROS_RUN_MARKER=LOGIN-STAGE5-20260718-A"
"%PYTHON%" "%SRV%\loginapp_server.py" 20013 20015 > "%LOG%\LOGINAPP_OLD.txt" 2>&1
endlocal

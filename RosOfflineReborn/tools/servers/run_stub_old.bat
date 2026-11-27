@echo off
setlocal
cd /d "%~dp0..\.."
set "ROOT=%CD%\"
set "GAME=%ROOT%ros"
set "SRV=%ROOT%tools\servers"
set "LOG=%SRV%\logs"
if not defined PYTHON set "PYTHON=C:\Users\MYPC\AppData\Local\Programs\Python\Python314\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
set ROS_SHAPE=13
set "ROS_SERVERLINE=RosOfflineReborn 0 1 2 0 RosOfflineReborn 127.0.0.1:20013 127.0.0.1:20013 127.0.0.1:20013 10001 127.0.0.1:9999"
set "ROS_RUN_MARKER=LOGIN-STAGE5-20260718-A"
"%PYTHON%" "%SRV%\stub_server.py" --app "%GAME%" --rebuild
endlocal

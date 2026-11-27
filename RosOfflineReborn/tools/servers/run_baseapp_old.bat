@echo off
setlocal
cd /d "%~dp0..\.."
set "ROOT=%CD%\"
set "SRV=%ROOT%tools\servers"
set "LOG=%SRV%\logs"
if not defined PYTHON set "PYTHON=C:\Users\MYPC\AppData\Local\Programs\Python\Python314\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
set ROS_BASEAPP_REPLY=0
set ROS_BASEAPP_SWEEP=0
set ROS_BASEAPP_KEY_MODE=bfctx
set ROS_BASEAPP_LEN=32
set ROS_PUSH=1
set ROS_STAGE=5
set ROS_STAGE_REPEAT=1
rem Stage advancement is source-documented to occur on client RELIABLE handshake packets.
rem Do not advance on keepalives: that can deliver the next entity before the prior one is built.
set ROS_PUSH_ON_RELIABLE=1
set ROS_PUSH_WIDTH=2
set ROS_SEND_ROLELIST=1
set ROS_ONLOGIN_IDX=11
set ROS_ONCHANNELLOGIN_IDX=12
set ROS_PUSH_ATHLETE=0
set ROS_KEEPALIVE=1
set ROS_SAUTH_SERVERNAME=RosOfflineReborn
set ROS_HALL_MAP_ID=20
set "ROS_BASEAPP_RUN=LOGIN-STAGE5-20260718-A"
set "ROS_BASEAPP_LOG=%LOG%\BASEAPP_OLD.txt"
"%PYTHON%" "%SRV%\baseapp_server.py" 20015 > "%LOG%\BASEAPP_STDIO_OLD.txt" 2>&1
endlocal

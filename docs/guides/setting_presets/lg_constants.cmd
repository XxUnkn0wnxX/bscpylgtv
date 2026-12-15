@echo off
REM set LG constants

REM set main command
SET lgcli=D:\Progs\bscpylgtv\bscpylgtvcommand-full\bscpylgtvcommand.exe -p "D:\Progs\bscpylgtv\.aiopylgtv.sqlite"
SET lghost=192.168.1.18
SET mcmd=%lgcli% %lghost%
SET mcmdf=%lgcli% -s "[\"software_info\"]" %lghost%

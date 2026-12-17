@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
python src\upgrade\run_upgrade.py %*
if errorlevel 1 echo Upgrade did not finish. Original evaluation and working app are retained.
pause

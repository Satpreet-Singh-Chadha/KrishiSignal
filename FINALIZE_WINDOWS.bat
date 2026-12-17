@echo off
cd /d "%~dp0"
python src/finalize_submission.py
if errorlevel 1 echo FINALIZATION DID NOT COMPLETE. Read the message above.
pause

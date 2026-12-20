@echo off
cd /d "%~dp0"
schtasks /Delete /F /TN "로또추첨기_업데이트"
pause

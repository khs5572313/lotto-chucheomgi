@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python update_data.py >> data\update.log 2>&1

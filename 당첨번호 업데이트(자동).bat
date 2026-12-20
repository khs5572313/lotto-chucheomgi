@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo ===== %date% %time% >> data\update.log
python update_data.py >> data\update.log 2>&1
git add data/draws.json docs 로또추첨기.html
git diff --cached --quiet || (git commit -q -m "당첨 번호 업데이트" && git push -q origin main >> data\update.log 2>&1)

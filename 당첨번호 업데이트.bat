@echo off
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo 동행복권에서 새 회차 당첨 번호를 확인하는 중입니다...
python update_data.py
if errorlevel 1 (
  echo.
  echo 사이트에 연결하지 못해 새 회차를 받지 못했습니다. 지금 있는 자료로 엽니다.
  echo 잠시 뒤 이 파일을 다시 실행하세요.
  pause
)
start "" "로또추첨기.html"

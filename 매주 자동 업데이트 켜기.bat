@echo off
cd /d "%~dp0"
echo 매주 일요일 오전 9시에 새 당첨 번호를 자동으로 받도록 윈도우 작업 스케줄러에 등록합니다.
echo (그 시각에 컴퓨터가 꺼져 있었으면 다음에 켤 때 받습니다.)
schtasks /Create /F /SC WEEKLY /D SUN /ST 09:00 /TN "로또추첨기_업데이트" /TR "\"%~dp0당첨번호 업데이트(자동).bat\""
if errorlevel 1 (echo 등록에 실패했습니다.) else (echo 등록했습니다. 끄려면 「매주 자동 업데이트 끄기.bat」을 실행하세요.)
pause

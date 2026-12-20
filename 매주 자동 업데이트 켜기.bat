@echo off
cd /d "%~dp0"
echo 새 당첨 번호를 자동으로 받아 컴퓨터 파일과 휴대폰 앱에 반영하도록 윈도우 작업 스케줄러에 등록합니다.
echo  - 매주 토요일 밤 10시 30분, 일요일 오전 9시
echo  - 그 시각에 컴퓨터가 꺼져 있었으면 다음에 켤 때 실행합니다.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$a = New-ScheduledTaskAction -Execute '%~dp0당첨번호 업데이트(자동).bat' -WorkingDirectory '%~dp0'; $t1 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Saturday -At 22:30; $t2 = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 09:00; $s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries; Register-ScheduledTask -TaskName '로또추첨기_업데이트' -Action $a -Trigger $t1,$t2 -Settings $s -Force | Out-Null"
if errorlevel 1 (echo 등록에 실패했습니다.) else (echo 등록했습니다. 끄려면 「매주 자동 업데이트 끄기.bat」을 실행하세요.)
pause

@echo off
rem Power saving (run as administrator): RTX 3060 Ti power limit 200 W -> 170 W. Usually ~3-6 % slower render,
rem ~15 % less energy per frame. Resets at reboot. POWER_SAVE.bat off = back to normal.
if /i "%~1"=="off" ( nvidia-smi -pl 200 ) else ( nvidia-smi -pl 170 )
nvidia-smi --query-gpu=power.limit,power.draw --format=csv
pause

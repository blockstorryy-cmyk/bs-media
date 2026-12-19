@echo off
rem TURBO: auto-tune once per PC (GPU must be free, ~15-25 min). Usage: drag a .blend of the current series onto this file.

if "%~1"=="" ( echo Przeciagnij plik .blend na ten plik. & pause & exit /b )
python "%~dp0bench.py" "%~1" --res 1920x1920
pause

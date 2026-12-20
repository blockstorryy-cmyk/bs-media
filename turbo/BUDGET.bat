@echo off
rem 2-hour check BEFORE a render day: drag the series folder onto this file. --auto picks faster look-identical presets.
if "%~1"=="" ( echo Przeciagnij folder serii na ten plik. & pause & exit /b )
python "%~dp0budget.py" %* --auto
pause

@echo off
rem TURBO: one click = whole series day (all episodes + long film). Usage: drag the series folder onto this file,
rem or: RENDER_DAY.bat "F:\BLOCK STORY\MIDNIGHT WHEEL" [--shutdown] [--quality]

if "%~1"=="" ( echo Przeciagnij folder serii na ten plik. & pause & exit /b )
python "%~dp0day.py" %*

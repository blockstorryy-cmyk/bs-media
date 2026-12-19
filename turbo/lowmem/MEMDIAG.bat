@echo off
rem MEMORY DIAGNOSIS: drag a .blend onto this file (or MEMDIAG.bat "E:\...\bsi1\bsi1.blend"). ~5-10 min, safe:
rem every test stops itself at 10 GB. Results: memdiag_*.txt next to the .blend + MEMDIAG_SUMMARY.txt here.
setlocal
set "B=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "S=%~dp0memdiag.py"
set MEM_LIMIT_GB=10
if "%~1"=="" ( echo Przeciagnij plik .blend na ten plik. & pause & exit /b )
set "SUM=%~dp0MEMDIAG_SUMMARY.txt"
echo MEMDIAG %~1 %date% %time% > "%SUM%"
for %%V in ("report" "render simplify nomat" "render nomat" "render simplify notex" "render simplify" "render") do (
  echo === %%~V ===
  "%B%" -b "%~1" --disable-autoexec -P "%S%" -- %%~V > "%TEMP%\memdiag_run.txt" 2>&1
  echo === %%~V === >> "%SUM%"
  findstr /b /c:"MEM " /c:"PEAK" /c:"variant" /c:"ESTIMATED" /c:"objects with subdivision" /c:"materials used" /c:"evaluated polys" /c:"counts:" "%TEMP%\memdiag_run.txt" >> "%SUM%"
)
echo. & echo Gotowe: %SUM%
type "%SUM%"

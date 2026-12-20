@echo off
rem MEMDIAG for ONE render group: MEMDIAG_GROUP.bat "E:\...\bsa\bsa.blend" 2   (needs cull_full1080.json next to the blend)
setlocal
set "B=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
set "S=%~dp0memdiag.py"
set MEM_LIMIT_GB=13
set "CULL_JSON=%~dp1cull_full1080.json"
set "CULL_GROUP=%~2"
set "SUM=%~dp0MEMDIAG_GROUP_SUMMARY.txt"
echo MEMDIAG group %~2 of %~1 %date% %time% > "%SUM%"
for %%V in ("report" "render nomat" "render notex" "render simplify" "render nomat notex" "render") do (
  echo === %%~V ===
  "%B%" -b "%~1" --disable-autoexec -P "%S%" -- %%~V > "%TEMP%\memdiag_run.txt" 2>&1
  echo === %%~V === >> "%SUM%"
  findstr /b /c:"MEM " /c:"PEAK" /c:"variant" /c:"ESTIMATED" /c:"objects with subdivision" /c:"materials used" /c:"evaluated polys" /c:"counts:" /c:"CULL" "%TEMP%\memdiag_run.txt" >> "%SUM%"
)
type "%SUM%"

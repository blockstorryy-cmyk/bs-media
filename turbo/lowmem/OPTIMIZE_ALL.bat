@echo off
rem Morning: checks the invisible optimizer on every episode scene (needs the GPU, waits for running renders).
python "%~dp0optimize_all.py" %*
pause

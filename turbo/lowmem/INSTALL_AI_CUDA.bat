@echo off
rem One-time install of the CUDA AI tools for FAST mode (RIFE in-betweens + Real-ESRGAN upscale on the RTX card).
rem Creates its own Python 3.12 + PyTorch (CUDA 12.6) in _turbo\tools\aienv. Your normal Python 3.15 is not touched.
rem Download ~2.5 GB, needs ~6 GB on the drive. Safe to run again (it skips what is already there).
setlocal
set "TOOLS=%~dp0..\..\tools"
set "ENV=%TOOLS%\aienv"
if not exist "%TOOLS%" mkdir "%TOOLS%"

where uv >nul 2>nul
if errorlevel 1 (
  if not exist "%USERPROFILE%\.local\bin\uv.exe" (
    echo [1/4] installing uv ^(small Python manager from astral.sh^)...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex" || goto :fail
  )
  set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)

if not exist "%ENV%\Scripts\python.exe" (
  echo [2/4] creating Python 3.12 environment in %ENV% ...
  uv venv --python 3.12 "%ENV%" || goto :fail
)

echo [3/4] installing PyTorch CUDA 12.6 + numpy + pillow ^(big download, a few minutes^)...
uv pip install --python "%ENV%\Scripts\python.exe" torch --index-url https://download.pytorch.org/whl/cu126 || goto :fail
uv pip install --python "%ENV%\Scripts\python.exe" numpy pillow || goto :fail

echo [4/4] checking the GPU and downloading the AI weights...
"%ENV%\Scripts\python.exe" -I "%~dp0ai_torch.py" check || goto :fail
echo.
echo OK - FAST mode will now use the CUDA AI tools automatically.
exit /b 0

:fail
echo.
echo INSTALL FAILED - FAST mode keeps working without AI (in-betweens get rendered normally, upscale = Lanczos+CAS).
exit /b 1

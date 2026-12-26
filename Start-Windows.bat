@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto launch
where py >nul 2>nul
if errorlevel 1 (
  python -m venv .venv || goto failed
) else (
  py -3 -m venv .venv || goto failed
)
:launch
".venv\Scripts\python.exe" -c "import PIL, edge_tts, imageio_ffmpeg" 2>nul
if errorlevel 1 ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
".venv\Scripts\python.exe" studio.py || goto failed
exit /b 0
:failed
echo Please check Python 3.10+ and your internet connection. See README.md.
pause
exit /b 1

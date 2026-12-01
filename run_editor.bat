@echo off
cd /d "%~dp0"
python -c "import PySide6" 2>nul
if errorlevel 1 (
  echo Installing PySide6 ^(one time^)...
  python -m pip install -r requirements.txt
)
python cced.py %*
if errorlevel 1 pause

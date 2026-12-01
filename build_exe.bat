@echo off
rem Builds a single DoomBFA-SubtitleEditor.exe (needs Python + internet once).
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconsole --onefile --name DoomBFA-SubtitleEditor --add-data "english_base;english_base" cced.py
echo.
echo Done: dist\DoomBFA-SubtitleEditor.exe
pause

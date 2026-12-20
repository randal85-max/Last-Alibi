@echo off
REM Plays the game from source in the same clean venv (run build_exe.bat first)
cd /d "%~dp0"
if not exist venv\Scripts\python.exe (echo Run build_exe.bat first. & pause & exit /b 1)
venv\Scripts\python.exe the_last_alibi.py
pause

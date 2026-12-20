@echo off
REM Clean-room build: creates its own venv so pygame is guaranteed to be bundled.
setlocal
cd /d "%~dp0"
set LOG=build_log.txt
echo Build started > %LOG%
set PY=
for %%V in (3.15 3.14 3.13 3.12 3.11 3.10) do (
  if not defined PY (py -%%V --version >nul 2>nul && set PY=py -%%V)
)
if not defined PY (py -3 --version >nul 2>nul && set PY=py -3)
if not defined PY (python --version >nul 2>nul && set PY=python)
if not defined PY (
  echo Python not found. Install Python from python.org ^(tick "Add python.exe to PATH"^).
  pause & exit /b 1
)
echo Using: %PY%
%PY% --version >> %LOG% 2>&1
if exist venv rmdir /s /q venv
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist TheLastAlibi.spec del TheLastAlibi.spec
echo [1/4] Creating virtual environment...
%PY% -m venv venv >> %LOG% 2>&1 || goto :fail
echo [2/4] Installing pygame and PyInstaller...
venv\Scripts\python.exe -m pip install --upgrade pip >> %LOG% 2>&1
venv\Scripts\python.exe -m pip install --only-binary=:all: pygame-ce pyinstaller >> %LOG% 2>&1 || goto :fail
venv\Scripts\python.exe -c "import pygame,sys; print('pygame', pygame.version.ver, 'python', sys.version)" >> %LOG% 2>&1 || goto :fail
echo [3/4] Building exe (1-3 minutes)...
venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name TheLastAlibi --collect-all pygame --hidden-import pygame the_last_alibi.py >> %LOG% 2>&1 || goto :fail
echo [4/4] Checking pygame is inside the exe...
venv\Scripts\python.exe -m PyInstaller.utils.cliutils.archive_viewer -l -r dist\TheLastAlibi.exe 2>nul | findstr /i "pygame" >nul && echo pygame found in exe. || echo (could not verify, try running the exe)
echo.
echo DONE: %~dp0dist\TheLastAlibi.exe
pause
exit /b 0
:fail
echo.
echo BUILD FAILED. Last lines of build_log.txt:
powershell -NoProfile -Command "Get-Content build_log.txt -Tail 25"
echo.
echo Send me the file build_log.txt
pause
exit /b 1

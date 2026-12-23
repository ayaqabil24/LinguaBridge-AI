@echo off
cd /d "%~dp0"
setlocal
set PYTHONUTF8=1
if not exist .env312\Scripts\python.exe (echo Lancez Setup.cmd avant utilisation. & exit /b 1)
.env312\Scripts\python.exe download.py || exit /b 1
.env312\Scripts\python.exe prepare.py || exit /b 1
.env312\Scripts\python.exe launch.py talk
if errorlevel 1 (echo Echec LinguaBridge & pause & exit /b 1)

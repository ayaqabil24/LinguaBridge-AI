@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
.env312\Scripts\python.exe launch.py stop
if errorlevel 1 (echo Echec LinguaBridge & pause & exit /b 1)

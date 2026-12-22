@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
.env312\Scripts\python.exe -m pytest -q --cov=app --cov=frontend.csvtools > tests-results.txt 2>&1
set code=%errorlevel%
type tests-results.txt
exit /b %code%
if errorlevel 1 (echo Echec LinguaBridge & pause & exit /b 1)


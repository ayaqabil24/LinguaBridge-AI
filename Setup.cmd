@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
where uv >nul 2>&1 || python -m pip install --user uv || exit /b 1
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
if not exist .env312\Scripts\python.exe uv venv --python 3.12 .env312 || exit /b 1
uv pip install --python .env312\Scripts\python.exe -r requirements.txt || exit /b 1
.env312\Scripts\python.exe download.py || exit /b 1
.env312\Scripts\python.exe prepare.py || exit /b 1
.env312\Scripts\python.exe -c "from app.main import store,nlp;print(store.root);assert nlp.ready()"
if errorlevel 1 (echo Echec LinguaBridge & pause & exit /b 1)


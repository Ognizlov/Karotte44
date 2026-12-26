@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" || (
    echo Bitte zuerst Python 3.11 oder neuer von https://www.python.org installieren.
    pause & exit /b 1
  )
  py -3 -m venv .venv || (pause & exit /b 1)
)
.venv\Scripts\python -m pip install -q -r requirements.txt || (pause & exit /b 1)
.venv\Scripts\python -m memebot run
pause

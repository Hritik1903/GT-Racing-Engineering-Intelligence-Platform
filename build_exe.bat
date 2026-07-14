@echo off
REM Builds GREIP.exe with PyInstaller. Run this ON WINDOWS.
REM Output: dist\GREIP\GREIP.exe
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller==6.11.1

echo Building GREIP.exe ...
pyinstaller --noconfirm GREIP.spec

echo.
echo Done. Find your app at:  dist\GREIP\GREIP.exe
pause

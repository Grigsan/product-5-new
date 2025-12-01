@echo off
echo Starting web server on port 5003...
cd /d "%~dp0"
echo Current directory: %CD%
if not exist "web_app.py" (
    echo ERROR: web_app.py not found in current directory!
    echo Please run this script from the product_namer folder.
    pause
    exit /b 1
)
python web_app.py
pause


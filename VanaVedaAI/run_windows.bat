@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo             VANA VEDA AI - STARTUP
echo ================================================
if not exist "venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  py -m venv venv
  if errorlevel 1 goto error
)
call "venv\Scripts\activate.bat"
echo Installing required packages...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 goto error
if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Created .env. Add your admin email and secret key before using admin tools.
)
echo.
echo Vana Veda AI is starting at http://127.0.0.1:5000
echo Press CTRL+C to stop the server.
echo.
python -m flask --app app run --host 127.0.0.1 --port 5000
pause
exit /b 0
:error
echo.
echo Startup failed. Check that Python is installed and try again.
pause
exit /b 1

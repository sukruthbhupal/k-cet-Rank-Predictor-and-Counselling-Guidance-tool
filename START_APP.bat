@echo off
REM KCET Rank Predictor - Windows Startup Script
REM Double-click this file to start the application

title KCET Rank Predictor - Starting...
color 0A

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║       KCET RANK PREDICTOR - AUTOMATIC STARTUP (WINDOWS)       ║
echo ║    Starting backend and frontend servers...                   ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Get project directory
cd /d "%~dp0"
echo Project Directory: %cd%
echo.

REM Kill existing Python processes on ports 8000 and 5500
echo Checking for existing processes...
taskkill /F /IM python.exe /T >nul 2>&1
timeout /t 1 >nul
echo.

REM Start Backend
echo Starting Backend Server (port 8000)...
cd backend

REM Check if venv exists, if not create it
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -q -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

REM Start backend in new window
start "Backend Server" python app.py
echo ✅ Backend started
echo.

REM Wait for backend to initialize
timeout /t 3 >nul

REM Start Frontend
echo Starting Frontend Server (port 5500)...
cd ..\frontend
start "Frontend Server" python -m http.server 5500
echo ✅ Frontend started
echo.

REM Wait a bit more
timeout /t 2 >nul

REM Display completion message
color 0B
echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║               ✅ APPLICATION STARTED SUCCESSFULLY!            ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.
echo Open your browser and go to:
echo    👉 http://localhost:5500/index_enhanced.html
echo.
echo What to do next:
echo    1. A browser window may open automatically
echo    2. If not, copy and paste the URL above
echo    3. Click "Predictor" tab
echo    4. Enter your marks
echo    5. Click "Predict My Rank"
echo.
echo Useful links:
echo    Backend Health: http://localhost:8000/health
echo    Frontend: http://localhost:5500
echo.
echo ═══════════════════════════════════════════════════════════════════
echo Two new windows should open (Backend and Frontend servers).
echo Leave them running while you use the app.
echo ═══════════════════════════════════════════════════════════════════
echo.
echo Press any key to close this window...
pause >nul

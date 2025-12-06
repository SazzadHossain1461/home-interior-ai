@echo off
REM Quick Start Script for Home Interior AI
REM Runs both backend and frontend

echo.
echo ========================================
echo Home Interior AI - Quick Start
echo ========================================
echo.

REM Check if we're in the right directory
if not exist "backend" (
    echo Error: backend directory not found
    echo Please run this script from the root project directory
    pause
    exit /b 1
)

if not exist "frontend" (
    echo Error: frontend directory not found
    echo Please run this script from the root project directory
    pause
    exit /b 1
)

REM Start backend in separate window
echo [1/2] Starting Backend (Flask)...
start cmd /k "cd backend && python run.py"
timeout /t 3 /nobreak

REM Start frontend in separate window
echo [2/2] Starting Frontend (Next.js)...
start cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo ✓ Both servers starting!
echo ========================================
echo.
echo Frontend: http://localhost:3000
echo Backend:  http://localhost:5000
echo.
echo Health Check:
echo   http://localhost:5000/api/health
echo.
echo Note: Close both command windows to stop the servers
echo.
pause

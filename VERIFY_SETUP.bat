@echo off
REM Verification Script for Home Interior AI Setup

echo.
echo ========================================
echo Setup Verification Script
echo ========================================
echo.

setlocal enabledelayedexpansion

REM Check Node.js
echo [1/6] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Node.js not found. Please install Node.js first.
    goto error
) else (
    for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
    echo ✓ Node.js !NODE_VERSION! installed
)

REM Check npm
echo [2/6] Checking npm...
npm --version >nul 2>&1
if errorlevel 1 (
    echo ✗ npm not found
    goto error
) else (
    for /f "tokens=*" %%i in ('npm --version') do set NPM_VERSION=%%i
    echo ✓ npm !NPM_VERSION! installed
)

REM Check Python
echo [3/6] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python not found. Please install Python 3.8+ first.
    goto error
) else (
    for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
    echo ✓ !PYTHON_VERSION! installed
)

REM Check frontend directory
echo [4/6] Checking frontend directory...
if exist "frontend\package.json" (
    echo ✓ Frontend directory found
) else (
    echo ✗ Frontend directory not found
    goto error
)

REM Check backend directory
echo [5/6] Checking backend directory...
if exist "backend\app.py" (
    echo ✓ Backend directory found
) else (
    echo ✗ Backend directory not found
    goto error
)

REM Check npm packages
echo [6/6] Checking npm packages in frontend...
cd frontend
npm ls react-icons >nul 2>&1
if errorlevel 1 (
    echo ! react-icons may not be installed
    echo   Run 'npm install' in the frontend directory to fix
    cd ..
    goto warning
) else (
    echo ✓ Required packages found
    cd ..
)

echo.
echo ========================================
echo ✓ All checks passed!
echo ========================================
echo.
echo Ready to start development:
echo   Option 1: Run 'START_ALL.bat' to start both servers
echo   Option 2: Run 'FIX_FRONTEND.bat' if you have issues
echo.
pause
exit /b 0

:warning
echo.
echo ========================================
echo ⚠ Warning - Some packages may need reinstalling
echo ========================================
echo.
echo To fix, run:
echo   cd frontend
echo   npm install
echo.
pause
exit /b 1

:error
echo.
echo ========================================
echo ✗ Setup verification failed
echo ========================================
echo.
pause
exit /b 1

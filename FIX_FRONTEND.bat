@echo off
REM Frontend Fix Script for Home Interior AI
REM This script fixes common Next.js and React issues

echo.
echo ========================================
echo Frontend Fix Script
echo ========================================
echo.

cd frontend

echo [1/5] Clearing Next.js cache...
rmdir /s /q .next
echo ✓ Cache cleared

echo.
echo [2/5] Removing node_modules...
rmdir /s /q node_modules
echo ✓ node_modules removed

echo.
echo [3/5] Clearing npm cache...
call npm cache clean --force
echo ✓ npm cache cleared

echo.
echo [4/5] Installing dependencies...
call npm install
if errorlevel 1 (
    echo ✗ npm install failed
    exit /b 1
)
echo ✓ Dependencies installed

echo.
echo [5/5] Building Next.js project...
call npm run build
if errorlevel 1 (
    echo ✗ Build failed
    exit /b 1
)
echo ✓ Build successful

echo.
echo ========================================
echo ✓ All fixes completed!
echo ========================================
echo.
echo To start the development server, run:
echo   cd frontend
echo   npm run dev
echo.
pause

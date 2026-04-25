@echo off
echo ============================================
echo   ChronoLedger - 个人工时记录应用
echo ============================================
echo.

cd /d "%~dp0"

echo Starting Backend Server...
start "ChronoLedger Backend" cmd /c "cd backend && call start.bat"
echo.

timeout /t 3 /nobreak > nul

echo Starting Frontend Server...
start "ChronoLedger Frontend" cmd /c "cd frontend && call start.bat"
echo.

echo ============================================
echo   服务已启动！
echo   后端: http://localhost:5000
echo   前端: http://localhost:3000
echo ============================================
echo.

pause

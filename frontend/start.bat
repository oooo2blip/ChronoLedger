@echo off
echo Starting ChronoLedger Frontend Server...
echo.

echo Installing dependencies...
call npm install
echo Dependencies installed.
echo.

echo Starting Vite development server...
echo Server will run on http://localhost:3000
echo Press Ctrl+C to stop.
echo.

call npm run dev

pause

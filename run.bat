@echo off
echo ===================================================
echo   AI-Based Rockfall Prediction and Alert System
echo ===================================================
echo.

echo Starting Backend API Server...
start cmd /k "cd backend && python app.py"

echo Waiting for backend to start...
timeout /t 3 /nobreak > nul

echo Opening Frontend...
cd frontend
start index.html

echo.
echo System is running!
echo Backend: http://127.0.0.1:5000
echo Frontend: browser window should open automatically.
echo.
pause

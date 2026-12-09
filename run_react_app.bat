@echo off
start cmd /k "python src/api.py"
cd frontend
start cmd /k "npm run dev"
echo Railway Track Inspection System Started!
echo Backend: http://127.0.0.1:5000
echo Frontend: http://127.0.0.1:5173
pause

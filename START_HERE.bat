@echo off
echo ============================================
echo   LIBRIXA - Library Management System
echo ============================================
echo.
echo Installing dependencies...
pip install flask flask-sqlalchemy werkzeug gunicorn
echo.
echo Starting server...
echo.
echo Once started, open your browser and go to:
echo    http://localhost:5000
echo.
echo Press Ctrl+C to stop the server.
echo ============================================
python app.py
pause

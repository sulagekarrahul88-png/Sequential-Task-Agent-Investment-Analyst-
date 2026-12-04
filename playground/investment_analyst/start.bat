@echo off
title Investment Analyst Agent
color 0A

echo.
echo  =========================================================
echo   Sequential Task Agent -- Investment Analyst
echo   Powered by Gemini AI
echo  =========================================================
echo.

cd /d "%~dp0"

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

:: Install dependencies
echo [1/3] Installing dependencies...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo       Done.

:: Start Flask backend in background
echo [2/3] Starting Flask backend on http://localhost:5050 ...
start "Flask Backend" /min cmd /c "python app.py"
timeout /t 3 /nobreak >nul

:: Start Streamlit frontend
echo [3/3] Starting Streamlit UI on http://localhost:8501 ...
echo.
echo  Open your browser at:  http://localhost:8501
echo  Flask API available at: http://localhost:5050
echo.
echo  Press Ctrl+C in this window to stop Streamlit.
echo  Close the Flask window separately to stop the backend.
echo.

streamlit run streamlit_app.py --server.port 8501 --server.headless false --browser.gatherUsageStats false

pause

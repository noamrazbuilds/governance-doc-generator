@echo off
setlocal

:: Governance Document Generator — One-command startup (Windows)
:: Usage: start.bat

set API_PORT=8000
set FRONTEND_PORT=8501

cd /d "%~dp0"

:: Create virtual environment if it doesn't exist
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

:: Install dependencies if needed
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -e . --quiet
)

:: Ensure data directories exist
if not exist "data\generated" mkdir "data\generated"

echo Starting API server on port %API_PORT%...
start /B uvicorn gdg_app.main:app --host 0.0.0.0 --port %API_PORT%

:: Wait for API
echo Waiting for API...
timeout /t 5 /nobreak >nul

echo Starting frontend on port %FRONTEND_PORT%...
set GDG_API_URL=http://localhost:%API_PORT%
start /B streamlit run gdg_frontend/app.py --server.port %FRONTEND_PORT% --server.headless true --browser.gatherUsageStats false

timeout /t 3 /nobreak >nul

echo.
echo =========================================
echo   Governance Document Generator
echo   Frontend: http://localhost:%FRONTEND_PORT%
echo   API docs: http://localhost:%API_PORT%/docs
echo =========================================
echo.

start http://localhost:%FRONTEND_PORT%

echo Press Ctrl+C to stop all services.
pause >nul

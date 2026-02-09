@echo off
REM Quick Start Script for Phase 3 (Windows)
REM This script sets up the development environment and runs basic checks

echo ==========================================
echo Phase 3: AI Todo Chatbot - Quick Start
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.13+
    exit /b 1
)

REM Check if virtual environment exists
if not exist ".venv" (
    echo.
    echo Creating virtual environment...
    uv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Install dependencies
echo.
echo Installing dependencies...
uv pip install -r requirements.txt
echo [OK] Dependencies installed

REM Check if .env exists
if not exist ".env" (
    echo.
    echo [WARNING] .env file not found
    echo Creating .env from .env.example...
    copy .env.example .env
    echo [OK] .env file created
    echo.
    echo [IMPORTANT] Edit .env file with your actual credentials:
    echo   - OPENAI_API_KEY
    echo   - DATABASE_URL
    echo   - SECRET_KEY
) else (
    echo [OK] .env file exists
)

REM Create logs directory if it doesn't exist
if not exist "logs" (
    mkdir logs
    echo [OK] Logs directory created
)

REM Run basic checks
echo.
echo Running basic checks...

REM Check if main.py exists
if exist "src\main.py" (
    echo [OK] Main application file exists
) else (
    echo [ERROR] Main application file not found
    exit /b 1
)

REM Check if all MCP tools exist
set "tools=list_tasks.py create_task.py get_task.py update_task.py delete_task.py toggle_completion.py"
for %%t in (%tools%) do (
    if exist "src\mcp_server\tools\%%t" (
        echo [OK] %%t exists
    ) else (
        echo [ERROR] %%t not found
        exit /b 1
    )
)

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo Next steps:
echo 1. Edit .env file with your credentials
echo 2. Run database migrations: alembic upgrade head
echo 3. Start the application: python src\main.py
echo 4. Run tests: pytest tests\
echo.
echo For more information, see:
echo   - README.md
echo   - docs\developer_guide.md
echo   - docs\user_guide.md
echo.
pause

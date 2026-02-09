@echo off
ECHO Starting servers...

REM Start the backend server in a new window
ECHO Starting Backend Server...
start "Backend" cmd /k "cd Phase_2/src && python -m backend.main"

REM Start the frontend server in a new window
ECHO Starting Frontend Server...
start "Frontend" cmd /k "cd Phase_2/src/frontend && npm run dev"

ECHO Both servers are starting in separate windows.

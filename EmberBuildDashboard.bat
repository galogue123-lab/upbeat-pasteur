@echo off
title EmberBuild Server

REM Go to the project folder
cd /d D:\emberbuild-backoffice

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

REM Start the FastAPI admin app in a separate window
start "EmberBuild Admin API" cmd /k ".venv\Scripts\python.exe -m uvicorn app.admin_main:app --reload"

REM Give the server a moment to start
timeout /t 2 /nobreak >nul

REM Open the admin dashboard in the default browser
start "" "http://localhost:8000/admin"

REM Close this launcher window
exit

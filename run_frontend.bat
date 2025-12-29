@echo off
REM Build frontend (if needed) then start API server
SETLOCAL
cd /d %~dp0frontend
if not exist node_modules (
  echo Installing npm dependencies...
  npm install
)
echo Building frontend (production)...
npm run build
if %errorlevel% neq 0 (
  echo Frontend build failed. Exiting.
  exit /b %errorlevel%
)
echo Starting API server...
cd ..
python api_app.py
ENDLOCAL
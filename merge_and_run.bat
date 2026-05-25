@echo off
echo ========================================================
echo Merging Frontend and Backend into a single folder...
echo ========================================================

move backend\* .
move backend\app .
move backend\training .
move backend\models .
move backend\.env .
rmdir backend

echo.
echo ========================================================
echo Starting the Application...
echo ========================================================

echo Building and starting Docker containers...
docker-compose up -d --build

echo.
echo ========================================================
echo Done! Your frontend and backend are now in the same folder.
echo The server is starting in the background.
echo.
echo After a minute, open your browser to:
echo Frontend: http://localhost:8000/
echo API Docs: http://localhost:8000/docs
echo ========================================================
pause

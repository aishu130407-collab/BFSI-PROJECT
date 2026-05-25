@echo off
echo ========================================================
echo Starting BFSI Backend Server...
echo ========================================================
echo.

cd backend
echo Building and starting Docker containers...
docker-compose up -d --build

echo.
echo ========================================================
echo Server should be starting in the background!
echo Please wait a minute for the models to train and the 
echo database to initialize.
echo.
echo After a minute, go to: http://localhost:8000/docs
echo ========================================================
pause

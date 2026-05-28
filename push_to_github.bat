@echo off
echo ========================================================
echo Pushing BFSI-PROJECT to GitHub...
echo ========================================================
echo.

:: Initialize git repository if not already initialized
if not exist .git (
    echo Initializing Git repository...
    git init
)

:: Configure local Git identity
git config user.name "Aishu130407"
git config user.email "aishu130407@users.noreply.github.com"

:: Add all files (excluding node_modules, etc. via .gitignore)
echo Stage files...
git add .

:: Commit files
echo Committing files...
git commit -m "Initialize project and implement dynamic frontend views with offline fallback"

:: Set branch name to main
echo Setting branch to main...
git branch -M main

:: Configure remote origin
echo Configuring remote origin...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/aishu130407-collab/BFSI-PROJECT.git

echo.
echo ========================================================
echo Pushing to GitHub (https://github.com/aishu130407-collab/BFSI-PROJECT)...
echo ========================================================
git push -u origin main

echo.
echo ========================================================
echo Done!
echo ========================================================
pause

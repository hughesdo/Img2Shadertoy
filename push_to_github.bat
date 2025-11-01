@echo off
echo ========================================
echo Img2Shadertoy - GitHub Push Script
echo ========================================
echo.
echo This script will push your local repository to GitHub.
echo.
echo IMPORTANT: Make sure you've created the repository on GitHub first!
echo Repository URL: https://github.com/hughesdo/Img2Shadertoy
echo.
echo ========================================
echo Current Status
echo ========================================
echo.

git status

echo.
echo ========================================
echo Step 1: Adding GitHub Remote
echo ========================================
echo.

git remote add origin https://github.com/hughesdo/Img2Shadertoy.git 2>nul
if %errorlevel% neq 0 (
    echo Remote 'origin' already exists. Updating URL...
    git remote set-url origin https://github.com/hughesdo/Img2Shadertoy.git
)

echo ✓ Remote configured: https://github.com/hughesdo/Img2Shadertoy.git
echo.

echo ========================================
echo Step 2: Renaming Branch to 'main'
echo ========================================
echo.

git branch -M main
echo ✓ Branch renamed to 'main'
echo.

echo ========================================
echo Step 3: Pushing to GitHub
echo ========================================
echo.
echo This may prompt for authentication...
echo.

git push -u origin main

if %errorlevel% == 0 (
    echo.
    echo ========================================
    echo ✓ SUCCESS! Repository Pushed to GitHub
    echo ========================================
    echo.
    echo Your repository is now live at:
    echo https://github.com/hughesdo/Img2Shadertoy
    echo.
    echo Next steps:
    echo 1. Add topics: siren, neural-networks, shadertoy, glsl, pytorch, image-processing, audio-reactive
    echo 2. Verify README.md displays correctly
    echo 3. Check that all 23 files are visible
    echo.
) else (
    echo.
    echo ========================================
    echo ✗ Push Failed
    echo ========================================
    echo.
    echo Common issues:
    echo 1. Repository not created on GitHub yet
    echo 2. Authentication required (use Personal Access Token)
    echo 3. Network connection issues
    echo.
    echo To create repository: https://github.com/new
    echo.
    echo For authentication help, see:
    echo https://docs.github.com/en/authentication
    echo.
)

echo.
pause


@echo off
REM setup_and_push.bat
REM ----------------------------------------------------------------------
REM Windows CMD equivalent of setup_and_push.ps1 — for users who prefer
REM Command Prompt over PowerShell.
REM
REM USAGE
REM   1. edit the SET REPO_URL=... line below or pass it as %1
REM   2. double-click this file (or run from cmd.exe)
REM ----------------------------------------------------------------------

SET REPO_URL=https://github.com/KBber/edgeai-trash-classifier.git
IF NOT "%1"=="" SET REPO_URL=%1
SET BRANCH=main
SET COMMIT_MESSAGE=Initial release: edge-AI garbage classifier (Android + PyTorch Mobile)

echo === 1. Check git ===
where git >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo git not installed.
    echo Install from https://git-scm.com/download/win
    exit /b 1
)
git --version

echo.
echo === 2. Initialise repo ===
cd /d "%~dp0"
IF NOT EXIST ".git" git init -b %BRANCH%

echo === 3. Configure LFS ===
where git-lfs >nul 2>nul
IF %ERRORLEVEL% EQU 0 (
    git lfs install
    echo *.pth filter=lfs diff=lfs merge=lfs -text>> .gitattributes
    echo *.pt  filter=lfs diff=lfs merge=lfs -text>> .gitattributes
    echo *.h5  filter=lfs diff=lfs merge=lfs -text>> .gitattributes
) ELSE (
    echo git-lfs not installed; skipping.
)

echo === 4. Add + commit ===
git add .
git status --short
set /p ans="Continue? (Y/n) "
IF /I "%ans%"=="n" exit /b 0

git commit -m "%COMMIT_MESSAGE%"

echo === 5. Push ===
git remote get-url origin >nul 2>nul
IF %ERRORLEVEL% NEQ 0 git remote add origin %REPO_URL%
git push -u origin %BRANCH%

echo Done! View at: %REPO_URL%

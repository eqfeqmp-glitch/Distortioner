@echo off
setlocal
set "REPO_URL=https://github.com/eqfeqmp-glitch/Distortioner.git"
set "WORK_DIR=%TEMP%\Distortioner-publish"
title Publish Distortioner source to GitHub

echo ==========================================
echo   PUBLISH DISTORTIONER SOURCE TO GITHUB
echo ==========================================
echo.
where git >nul 2>nul
if errorlevel 1 (
  echo Git for Windows was not found.
  echo Install Git for Windows, then run this file again:
  echo https://git-scm.com/download/win
  pause
  exit /b 1
)

if exist "%WORK_DIR%" rmdir /s /q "%WORK_DIR%"
echo Cloning your empty GitHub repository...
git clone "%REPO_URL%" "%WORK_DIR%"
if errorlevel 1 goto :failed

echo Copying the application source and Windows build workflow...
xcopy "%~dp0*" "%WORK_DIR%\" /E /I /H /Y >nul
if errorlevel 4 goto :failed

echo Creating the first commit...
git -C "%WORK_DIR%" add -A
if errorlevel 1 goto :failed
git -C "%WORK_DIR%" -c user.name="Distortioner Setup" -c user.email="distortioner-setup@users.noreply.github.com" commit -m "Add Distortioner Desktop Windows app"
if errorlevel 1 goto :failed

echo Pushing source to your GitHub repository...
git -C "%WORK_DIR%" push -u origin HEAD:main
if errorlevel 1 goto :failed

echo.
echo SUCCESS: Source uploaded.
echo GitHub Actions should now start building Distortioner.exe.
start "" "https://github.com/eqfeqmp-glitch/Distortioner/actions"
echo.
echo Return to ChatGPT and tell it the upload is complete.
pause
exit /b 0

:failed
echo.
echo Upload did not complete. Check the Git/GitHub message above.
echo Make sure you are signed in to GitHub and have write access to the repository.
pause
exit /b 1

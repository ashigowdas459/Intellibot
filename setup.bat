@echo off
REM filepath: e:\Intellibot\setup.bat
REM Install required Python packages

echo.
echo ====================================
echo Installing Python Dependencies
echo ====================================
echo.

python -m pip install --upgrade pip
python -m pip install reportlab

echo.
echo ====================================
echo Installation Complete!
echo ====================================
echo.
pause
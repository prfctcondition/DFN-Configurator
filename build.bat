@echo off
echo ============================================
echo  Deflect Me Not Configurator - Build Script
echo ============================================
echo.

if not exist "venv\" (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create venv. Make sure Python 3.8+ is installed.
        exit /b 1
    )
)

echo [2/3] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies.
    exit /b 1
)

echo [3/3] Building executable...
pyinstaller --onefile --windowed --name "DFN-Configurator" configurator.py
if %errorlevel% neq 0 (
    echo ERROR: Build failed.
    exit /b 1
)

echo.
echo ============================================
echo  Build complete!
echo  Executable: dist\DFN-Configurator.exe
echo ============================================
pause

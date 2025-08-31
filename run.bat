@echo off
REM Experiment Data Logger startup script for Windows

REM Get script directory
set SCRIPT_DIR=%~dp0

REM Activate virtual environment if exists
if exist "%SCRIPT_DIR%.venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call "%SCRIPT_DIR%.venv\Scripts\activate.bat"
)

REM Check Python version
echo Checking Python installation...
python --version
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

REM Check dependencies
echo Checking dependencies...
python -c "import sys; missing = []"^
"try:"^
"    import PyQt5; print('✓ PyQt5 found')"^
"except ImportError:"^
"    missing.append('PyQt5'); print('✗ PyQt5 not found')"^
"try:"^
"    import watchdog; print('✓ watchdog found')"^
"except ImportError:"^
"    missing.append('watchdog'); print('✗ watchdog not found')"^
"try:"^
"    import pandas; print('✓ pandas found')"^
"except ImportError:"^
"    missing.append('pandas'); print('✗ pandas not found')"^
"try:"^
"    import openpyxl; print('✓ openpyxl found')"^
"except ImportError:"^
"    missing.append('openpyxl'); print('✗ openpyxl not found')"^
"if missing:"^
"    print(f'Missing dependencies: {missing}');"^
"    print('Please install with: pip install -r requirements.txt');"^
"    sys.exit(1)"^
"else:"^
"    print('All dependencies satisfied!')"

if errorlevel 1 (
    echo Please install missing dependencies and try again.
    pause
    exit /b 1
)

echo Starting Experiment Data Logger...
echo ===============================

REM Start the application
cd /d "%SCRIPT_DIR%"
python main.py

echo Application closed.
pause

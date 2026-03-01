@echo off
REM Smart Bus Attendance System - Windows Setup Script
REM This script automates the installation process

echo ============================================
echo Smart Bus Attendance System - Setup Wizard
echo ============================================
echo.

REM Check Python installation
echo [1/8] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org
    pause
    exit /b 1
)
python --version
echo.

REM Check MySQL installation
echo [2/8] Checking MySQL installation...
mysql --version >nul 2>&1
if errorlevel 1 (
    echo WARNING: MySQL not found in PATH
    echo Please ensure MySQL is installed and accessible
    echo.
) else (
    mysql --version
    echo.
)

REM Create virtual environment
echo [3/8] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    python -m venv venv
    echo Virtual environment created successfully
)
echo.

REM Activate virtual environment
echo [4/8] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated
echo.

REM Upgrade pip
echo [5/8] Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install requirements
echo [6/8] Installing Python dependencies...
echo This may take several minutes, especially for TensorFlow and DeepFace...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Try installing packages individually using: pip install -r requirements.txt
    cd ..
    pause
    exit /b 1
)
cd ..
echo Dependencies installed successfully
echo.

REM Setup environment file
echo [7/8] Setting up environment file...
if exist backend\.env (
    echo .env file already exists
) else (
    copy backend\.env.example backend\.env
    echo .env file created from template
    echo IMPORTANT: Please edit backend\.env and configure your database credentials
)
echo.

REM Database setup instructions
echo [8/8] Database Setup Instructions
echo ====================================
echo Please run the following commands manually:
echo.
echo 1. Login to MySQL:
echo    mysql -u root -p
echo.
echo 2. Create database:
echo    CREATE DATABASE smart_bus_attendance;
echo    EXIT;
echo.
echo 3. Import schema:
echo    mysql -u root -p smart_bus_attendance ^< backend\database\schema.sql
echo.
echo 4. Create admin account:
echo    cd backend
echo    python setup_db.py
echo    cd ..
echo.
echo 5. Edit backend\.env with your MySQL password
echo.
echo ====================================
echo Setup complete!
echo ====================================
echo.
echo To start the application:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Navigate to backend: cd backend
echo 3. Start server: python app.py
echo 4. Open bus 2.html in your browser
echo.
pause

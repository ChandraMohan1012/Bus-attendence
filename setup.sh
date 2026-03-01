#!/bin/bash
# Smart Bus Attendance System - Linux/Mac Setup Script
# This script automates the installation process

echo "============================================"
echo "Smart Bus Attendance System - Setup Wizard"
echo "============================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python installation
echo "[1/8] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}ERROR: Python3 is not installed${NC}"
    echo "Please install Python 3.8 or higher"
    exit 1
fi
python3 --version
echo ""

# Check MySQL installation
echo "[2/8] Checking MySQL installation..."
if ! command -v mysql &> /dev/null; then
    echo -e "${YELLOW}WARNING: MySQL not found in PATH${NC}"
    echo "Please ensure MySQL is installed and accessible"
    echo ""
else
    mysql --version
    echo ""
fi

# Create virtual environment
echo "[3/8] Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists"
else
    python3 -m venv venv
    echo "Virtual environment created successfully"
fi
echo ""

# Activate virtual environment
echo "[4/8] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Failed to activate virtual environment${NC}"
    exit 1
fi
echo "Virtual environment activated"
echo ""

# Upgrade pip
echo "[5/8] Upgrading pip..."
pip install --upgrade pip
echo ""

# Install requirements
echo "[6/8] Installing Python dependencies..."
echo "This may take several minutes, especially for TensorFlow and DeepFace..."
cd backend
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Failed to install dependencies${NC}"
    echo "Try installing packages individually using: pip install -r requirements.txt"
    cd ..
    exit 1
fi
cd ..
echo -e "${GREEN}Dependencies installed successfully${NC}"
echo ""

# Setup environment file
echo "[7/8] Setting up environment file..."
if [ -f "backend/.env" ]; then
    echo ".env file already exists"
else
    cp backend/.env.example backend/.env
    echo ".env file created from template"
    echo -e "${YELLOW}IMPORTANT: Please edit backend/.env and configure your database credentials${NC}"
fi
echo ""

# Database setup instructions
echo "[8/8] Database Setup Instructions"
echo "===================================="
echo "Please run the following commands manually:"
echo ""
echo "1. Login to MySQL:"
echo "   mysql -u root -p"
echo ""
echo "2. Create database:"
echo "   CREATE DATABASE smart_bus_attendance;"
echo "   EXIT;"
echo ""
echo "3. Import schema:"
echo "   mysql -u root -p smart_bus_attendance < backend/database/schema.sql"
echo ""
echo "4. Create admin account:"
echo "   cd backend"
echo "   python setup_db.py"
echo "   cd .."
echo ""
echo "5. Edit backend/.env with your MySQL password"
echo ""
echo "===================================="
echo -e "${GREEN}Setup complete!${NC}"
echo "===================================="
echo ""
echo "To start the application:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Navigate to backend: cd backend"
echo "3. Start server: python app.py"
echo "4. Open bus 2.html in your browser"
echo ""

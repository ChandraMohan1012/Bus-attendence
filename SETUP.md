# Smart Bus Attendance System - Complete Setup Guide

This guide provides step-by-step instructions to set up and run the Smart Bus Attendance System from scratch.

## 📋 Table of Contents
1. [Prerequisites](#prerequisites)
2. [System Requirements](#system-requirements)
3. [Installation Steps](#installation-steps)
4. [Database Setup](#database-setup)
5. [Configuration](#configuration)
6. [Running the Application](#running-the-application)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)

---

## 1. Prerequisites

Before starting, ensure you have the following installed on your system:

### Required Software

#### Windows

```powershell
# Check Python version (must be 3.8 or higher)
python --version

# Check MySQL version (must be 5.7 or higher)
mysql --version

# Check Git
git --version
```

#### Linux/Mac

```bash
# Check Python version
python3 --version

# Check MySQL version
mysql --version

# Check Git
git --version
```

### Download and Install (if not installed)

1. **Python 3.11.9** (recommended) or higher
   - Windows: https://www.python.org/downloads/
   - Linux: `sudo apt-get install python3.11 python3.11-venv python3-pip`
   - Mac: `brew install python@3.11`

2. **MySQL 8.0** or higher
   - Windows: https://dev.mysql.com/downloads/installer/
   - Linux: `sudo apt-get install mysql-server`
   - Mac: `brew install mysql`

3. **Git**
   - Windows: https://git-scm.com/download/win
   - Linux: `sudo apt-get install git`
   - Mac: `brew install git`

---

## 2. System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, Ubuntu 20.04+, macOS 11+
- **RAM**: 4 GB (8 GB recommended for face recognition)
- **Storage**: 2 GB free space
- **Camera**: Required for face recognition features
- **Browser**: Chrome, Firefox, Edge (latest versions)

### Network Requirements
- Internet connection for SMS features
- Local network access if deploying on a server

---

## 3. Installation Steps

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/ChandraMohan1012/Bus-attendence.git
cd Bus-attendence
```

### Step 2: Set Up Python Virtual Environment

#### Windows (PowerShell)

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

#### Windows (Command Prompt)

```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate.bat
```

#### Linux/Mac

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
# Navigate to backend directory
cd backend

# Upgrade pip
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt

# If you encounter errors, try installing packages individually:
pip install Flask==3.0.0
pip install Flask-CORS==4.0.1
pip install mysql-connector-python==8.2.0
pip install PyJWT==2.8.0
pip install bcrypt==4.1.2
pip install python-dotenv==1.0.1
pip install Pillow==10.2.0
pip install reportlab==4.1.0
pip install requests==2.31.0

# For Face Recognition (requires significant download time and space)
pip install deepface==0.0.93
pip install tensorflow==2.16.1
pip install opencv-python==4.9.0.80

# For SMS (optional)
pip install twilio==8.13.0
```

### Step 4: Install MySQL (if not already installed)

#### Windows

1. Download MySQL Installer from https://dev.mysql.com/downloads/installer/
2. Run installer and choose "Developer Default"
3. Set root password during installation
4. Complete the installation

#### Linux (Ubuntu/Debian)

```bash
# Update package index
sudo apt update

# Install MySQL Server
sudo apt install mysql-server

# Secure MySQL installation
sudo mysql_secure_installation

# Start MySQL service
sudo systemctl start mysql
sudo systemctl enable mysql
```

#### Mac

```bash
# Install MySQL using Homebrew
brew install mysql

# Start MySQL service
brew services start mysql

# Secure MySQL installation
mysql_secure_installation
```

---

## 4. Database Setup

### Step 1: Start MySQL Service

#### Windows
- MySQL should auto-start. If not, open Services and start "MySQL80"

#### Linux
```bash
sudo systemctl start mysql
sudo systemctl status mysql
```

#### Mac
```bash
brew services start mysql
```

### Step 2: Create Database

```bash
# Login to MySQL as root
mysql -u root -p

# Enter your MySQL root password when prompted
```

Then run the following SQL commands:

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS smart_bus_attendance 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Verify database creation
SHOW DATABASES;

-- Exit MySQL
EXIT;
```

### Step 3: Import Database Schema

```bash
# Navigate to database folder
cd backend/database

# Import schema (from project root)
mysql -u root -p smart_bus_attendance < backend/database/schema.sql

# Verify tables were created
mysql -u root -p smart_bus_attendance -e "SHOW TABLES;"
```

### Step 4: Create Default Admin Account

```bash
# Navigate to backend directory
cd backend

# Run setup script to create default admin
python setup_db.py
```

**Default Admin Credentials:**
- Username: `admin`
- Password: `admin123`

⚠️ **IMPORTANT**: Change this password after first login!

---

## 5. Configuration

### Step 1: Create Environment File

```bash
# Navigate to backend directory
cd backend

# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
```

### Step 2: Configure Environment Variables

Edit the `.env` file with your preferred text editor:

#### Windows
```powershell
notepad .env
```

#### Linux/Mac
```bash
nano .env
# or
vim .env
```

#### Required Configuration

```env
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=smart_bus_attendance

# JWT Secret (change this to a random string)
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-to-something-random

# Feature Toggles
FACE_RECOGNITION_ENABLED=true
SMS_ENABLED=false

# Flask Environment
FLASK_ENV=development
PORT=5000
```

#### Optional: SMS Configuration (Twilio)

If you want to enable SMS notifications:

```env
SMS_ENABLED=true
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=your_twilio_phone_number
```

See [FAST2SMS_SETUP.md](FAST2SMS_SETUP.md) for alternative SMS gateway setup.

### Step 3: Verify Configuration

```bash
# Test database connection
python check_admins.py

# Test students table
python check_students.py
```

---

## 6. Running the Application

### Step 1: Start Backend Server

#### Make sure you're in the backend directory and virtual environment is activated

```bash
# Windows
cd backend
.\venv\Scripts\Activate.ps1

# Linux/Mac
cd backend
source venv/bin/activate

# Start Flask server
python app.py
```

You should see:
```
╔══════════════════════════════════════════════════════════╗
║   Smart Bus Attendance System - Backend Server          ║
║   Running on http://0.0.0.0:5000                        ║
║   Debug Mode: True                                       ║
╚══════════════════════════════════════════════════════════╝
```

### Step 2: Open Frontend

1. Open your web browser (Chrome, Firefox, or Edge)
2. Navigate to the project folder
3. Open `bus 2.html` file in your browser

**Or use Python's HTTP server:**

```bash
# From project root directory (separate terminal)
python -m http.server 8000

# Then open browser to:
# http://localhost:8000/bus%202.html
```

### Step 3: Login

#### Admin Login
- Username: `admin`
- Password: `admin123`

#### Student Login
- Create students first through admin panel
- Use student ID as username
- Default password format: `student_<student_id>` (can be changed)

---

## 7. Testing

### Test Scripts

The project includes several test scripts in the `backend/` directory:

```bash
# Test database setup
python test_setup.py

# Test authentication
python test_login_direct.py

# Test attendance system
python test_attendance.py

# Test face recognition
python test_face_recognition.py

# Test SMS functionality
python test_sms_simulator.py

# Test report generation
python test_pdf_export.py

# Test complete admin features
python test_all_admin_features.py
```

### Manual Testing Checklist

- [ ] Admin can login
- [ ] Admin can add students
- [ ] Student can login
- [ ] Face capture works
- [ ] Face recognition attendance works
- [ ] Manual attendance works
- [ ] Reports generate correctly
- [ ] SMS sends (if enabled)
- [ ] Export to CSV/PDF works

---

## 8. Troubleshooting

### Common Issues and Solutions

#### Issue: "Module not found" errors

```bash
# Make sure virtual environment is activated
# Windows
.\venv\Scripts\Activate.ps1

# Linux/Mac
source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

#### Issue: MySQL connection errors

```bash
# Check MySQL is running
# Windows: Check Services
# Linux: sudo systemctl status mysql
# Mac: brew services list

# Verify credentials in .env file
# Test connection
mysql -u root -p smart_bus_attendance
```

#### Issue: Permission denied on MySQL

```sql
-- Grant all privileges to user
GRANT ALL PRIVILEGES ON smart_bus_attendance.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
```

#### Issue: Camera not working

- Check browser permissions (Camera access must be allowed)
- Use HTTPS or localhost (required for camera API)
- Try different browser (Chrome recommended)
- Check if camera is being used by another application

#### Issue: Face recognition not working

```bash
# Download models manually
python download_model.py

# Or reinstall deepface
pip uninstall deepface tensorflow
pip install deepface==0.0.93 tensorflow==2.16.1
```

#### Issue: Port 5000 already in use

```bash
# Change port in .env file
PORT=5001

# Or kill process using port 5000
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

#### Issue: CORS errors in browser

- Make sure backend is running on `http://0.0.0.0:5000`
- Check that CORS is enabled in `config.py`
- Open frontend using file:// protocol or HTTP server

#### Issue: Face encodings taking too long

```python
# In config.py, change model to 'small'
FACE_ENCODING_MODEL = 'small'  # faster but less accurate
```

---

## Quick Start Commands (Summary)

### First Time Setup

```bash
# 1. Clone repository
git clone https://github.com/ChandraMohan1012/Bus-attendence.git
cd Bus-attendence

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment (Windows)
.\venv\Scripts\Activate.ps1

# 4. Install dependencies
cd backend
pip install -r requirements.txt

# 5. Create database
mysql -u root -p -e "CREATE DATABASE smart_bus_attendance;"
mysql -u root -p smart_bus_attendance < database/schema.sql

# 6. Setup environment
cp .env.example .env
# Edit .env with your settings

# 7. Create admin account
python setup_db.py

# 8. Start server
python app.py
```

### Daily Use

```bash
# 1. Activate virtual environment
cd backend
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate      # Linux/Mac

# 2. Start server
python app.py

# 3. Open bus 2.html in browser
```

---

## Additional Resources

- **README.md**: Project overview and features
- **FAST2SMS_SETUP.md**: SMS gateway configuration
- **backend/database/schema.sql**: Database structure
- **backend/.env.example**: Configuration template

---

## Support

If you encounter issues not covered in this guide:

1. Check the error logs in the terminal
2. Review the browser console for frontend errors
3. Verify all prerequisites are installed correctly
4. Check GitHub issues for similar problems

---

## Security Notes

⚠️ **For Production Deployment:**

1. Change default admin password
2. Use strong JWT secret key
3. Use HTTPS for frontend
4. Restrict database access
5. Enable firewall rules
6. Regular backups of database
7. Update dependencies regularly

---

## Next Steps

After successful setup:

1. Change default admin password
2. Configure SMS gateway (if needed)
3. Add students through admin panel
4. Capture face images for students
5. Test attendance marking
6. Configure automatic backups

---

**Setup Complete! 🎉**

You're now ready to use the Smart Bus Attendance System.

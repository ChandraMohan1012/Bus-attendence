# Smart Bus Attendance System

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

A comprehensive face recognition-based attendance system for bus transportation with SMS notifications and detailed reporting capabilities.

## 🎯 Quick Links
- **[Setup Guide](SETUP.md)** - Complete installation instructions
- **[Contributing](CONTRIBUTING.md)** - How to contribute
- **[SMS Setup](FAST2SMS_SETUP.md)** - Configure SMS gateway
- **[License](LICENSE)** - MIT License

## ⚡ Quick Start

### Automated Setup (Recommended)

**Windows:**
```powershell
# Run the setup script
.\setup.bat
```

**Linux/Mac:**
```bash
# Make script executable
chmod +x setup.sh

# Run the setup script
./setup.sh
```

### Manual Setup

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 2. Install dependencies
cd backend
pip install -r requirements.txt

# 3. Setup database
mysql -u root -p -e "CREATE DATABASE smart_bus_attendance;"
mysql -u root -p smart_bus_attendance < database/schema.sql

# 4. Configure environment
cp .env.example .env
# Edit .env with your settings

# 5. Create admin account
python setup_db.py

# 6. Start server
python app.py
```

**Default Admin Login:**
- Username: `admin`
- Password: `admin123`

For detailed instructions, see **[SETUP.md](SETUP.md)**

## 📋 Table of Contents
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
- [SMS Gateway Setup](#sms-gateway-setup)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## ✨ Features

### Student Management
- Student registration with face capture
- Face recognition-based authentication
- Profile management with parent contact details
- Department and bus route assignment

### Attendance System
- **Face Recognition Attendance**: Automatic attendance marking using face detection
- **Manual Attendance**: Bulk marking capabilities
- **Attendance Reports**: Daily, weekly, and monthly summaries
- **Export Options**: CSV and PDF report generation
- **Attendance Analytics**: Attendance rates and statistics
- **Reset Options**: Delete all records or mark all as absent

### SMS Notifications
- Automated parent notifications for absences
- Manual SMS sending capability
- Bulk SMS support
- SMS delivery tracking and logs
- Multiple gateway support (Twilio, Fast2SMS, MSG91)

### Admin Panel
- Student management (add, edit, delete)
- Face registration for students
- Attendance monitoring and reports
- SMS management
- System logs and audit trail

## 🛠️ Technology Stack

### Backend
- **Python 3.11.9**
- **Flask 3.0.0**: Web framework
- **MySQL 8.0**: Database
- **DeepFace**: Face recognition (VGG-Face model)
- **JWT**: Authentication
- **Twilio/Fast2SMS**: SMS gateway integration
- **ReportLab**: PDF generation

### Frontend
- **HTML5/CSS3**: Modern responsive design
- **JavaScript (ES6+)**: Interactive UI
- **MediaDevices API**: Camera access for face capture

## 📁 Project Structure

```
Smart Bus Attendance/
├── backend/
│   ├── controllers/          # Business logic
│   │   ├── auth_controller.py
│   │   ├── student_controller.py
│   │   ├── attendance_controller.py
│   │   └── sms_controller.py
│   ├── routes/              # API endpoints
│   │   ├── auth.py
│   │   ├── student.py
│   │   ├── attendance.py
│   │   └── sms.py
│   ├── repositories/        # Database operations
│   │   ├── auth_repository.py
│   │   ├── student_repository.py
│   │   ├── attendance_repository.py
│   │   └── sms_repository.py
│   ├── models/             # Database models
│   ├── middleware/         # Authentication middleware
│   ├── utils/              # Utility services
│   │   ├── face_recognition.py
│   │   ├── sms_service.py
│   │   └── report_service.py
│   ├── database/           # Database schema
│   ├── uploads/            # Face images storage
│   ├── app.py             # Application entry point
│   ├── config.py          # Configuration
│   ├── requirements.txt   # Python dependencies
│   └── .env.example       # Environment variables template
├── bus 2.html            # Frontend application
├── README.md             # This file
└── Documentation/        # Additional guides
    ├── API_DOCUMENTATION.md
    ├── SMS_SETUP.md
    └── GETTING_STARTED.md
```

## 📋 Prerequisites

### Software Requirements
- **Python**: 3.11 or higher
- **MySQL**: 8.0 or higher
- **Web Browser**: Chrome/Firefox/Edge (latest version)
- **Webcam**: For face capture functionality

### Python Packages (automatically installed)
See `requirements.txt` for complete list

## 🚀 Installation

### Step 1: Clone/Extract the Project
```powershell
# Extract the zip file to your desired location
# Navigate to the project directory
cd "Smart Bus Attendance"
```

### Step 2: Set Up MySQL Database
```sql
-- Run MySQL command line or MySQL Workbench
mysql -u root -p

-- Create database
CREATE DATABASE smart_bus_attendance;

-- Create user (optional but recommended)
CREATE USER 'bus_admin'@'localhost' IDENTIFIED BY 'your_secure_password';
GRANT ALL PRIVILEGES ON smart_bus_attendance.* TO 'bus_admin'@'localhost';
FLUSH PRIVILEGES;
```

### Step 3: Create Python Virtual Environment
```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you encounter execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 4: Install Python Dependencies
```powershell
# Make sure virtual environment is activated
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables
```powershell
# Copy the example environment file
cp .env.example .env

# Edit .env file with your settings
notepad .env
```

**Required Configuration in `.env`:**
```ini
# Database Configuration
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=smart_bus_attendance

# JWT Configuration
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production

# Face Recognition (set to false for development)
FACE_RECOGNITION_ENABLED=false

# SMS Configuration (set to false for development)
SMS_ENABLED=false
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Alternative: Fast2SMS (recommended for India)
# FAST2SMS_API_KEY=your_api_key
```

## 🗄️ Database Setup

### Option 1: Automatic Setup (Recommended)
```powershell
# From backend directory with activated venv
python test_setup.py
```

This will:
- Create all required tables
- Set up initial schema
- Create default admin account (username: admin, password: admin123)

### Option 2: Manual Setup
```powershell
# Import the SQL schema
mysql -u root -p smart_bus_attendance < database/schema.sql
```

### Create Admin Account
```powershell
# Run the admin creation script
python create_admin.py

# Or use the provided utility
python check_admin.py
```

### Add Sample Students (Optional)
```powershell
# Add 4 sample students for testing
python add_sample_students.py
```

## 🎯 Running the Application

### Start the Backend Server
```powershell
# Make sure you're in the backend directory
cd backend

# Activate virtual environment (if not already activated)
.\venv\Scripts\Activate.ps1

# Start Flask server
python app.py
```

The server will start on `http://localhost:5000`

### Open the Frontend
1. Open `bus 2.html` in your web browser
2. Or use the development server:
   ```powershell
   # From project root
   python -m http.server 8080
   # Then open http://localhost:8080/bus%202.html
   ```

## 📖 Usage Guide

### Admin Login
1. Navigate to Admin Panel
2. **Username**: `admin`
3. **Password**: `admin123` (change after first login)

### Registering Students
1. Login to Admin Panel
2. Click "Add Student"
3. Fill in student details:
   - Student ID (e.g., STU001)
   - Full Name
   - Department
   - Bus Route
   - Parent Phone Number (for SMS)
4. Capture face photo using webcam
5. Click "Register Student"

### Marking Attendance (Student Side)
1. Student selects their name from dropdown
2. Click "Scan Face for Attendance"
3. Allow camera access
4. Align face within the guide
5. System automatically detects and marks attendance

### Viewing Attendance Reports
1. Admin Panel → Attendance Section
2. Select report type:
   - Today's Attendance
   - Weekly Summary
   - Monthly Report
3. Export as CSV or PDF
4. Send SMS to absent students

### Bulk Operations
- **Mark All Unmarked as Absent**: Marks all students who haven't checked in
- **Reset Attendance**: 
  - Delete Mode: Remove all records
  - Absent Mode: Mark everyone as absent

## 📱 SMS Gateway Setup

### Development Mode (Default)
- SMS sending is disabled by default
- All SMS operations are logged to database
- No actual messages sent (simulation mode)

### Production Setup

#### Option 1: Twilio (International)
1. Sign up at [https://www.twilio.com](https://www.twilio.com)
2. Get your Account SID and Auth Token
3. Purchase a phone number
4. Update `.env`:
   ```ini
   SMS_ENABLED=true
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_PHONE_NUMBER=+1234567890
   ```
**Cost**: ~₹0.50 per SMS

#### Option 2: Fast2SMS (India - Recommended)
1. Sign up at [https://www.fast2sms.com](https://www.fast2sms.com)
2. Get API key from dashboard
3. Update `.env`:
   ```ini
   SMS_ENABLED=true
   FAST2SMS_API_KEY=your_api_key
   ```
**Cost**: ~₹0.15 per SMS (5x cheaper than Twilio)

#### Option 3: MSG91 (India)
1. Sign up at [https://msg91.com](https://msg91.com)
2. Get Auth Key
3. Update `.env` with MSG91 credentials
**Cost**: ~₹0.20 per SMS

**Detailed Setup Guide**: See `SMS_SETUP.md` for complete instructions

### Testing SMS
```powershell
# Test SMS functionality
python test_sms.py

# Test with specific student
python test_sms_system.py
```

## 📚 API Documentation

### Authentication Endpoints
- `POST /auth/admin/login` - Admin login
- `POST /auth/student/login` - Student login (face recognition)

### Student Management
- `GET /student/list` - Get all students
- `POST /student/register` - Register new student
- `GET /student/{id}` - Get student details
- `PUT /student/{id}` - Update student
- `DELETE /student/{id}` - Delete student

### Attendance Endpoints
- `POST /attendance/mark` - Mark attendance (face scan)
- `POST /attendance/bulk-absent` - Mark all unmarked as absent
- `GET /attendance/daily` - Today's attendance
- `GET /attendance/weekly` - Weekly summary
- `GET /attendance/monthly` - Monthly report
- `POST /attendance/export/csv` - Export to CSV
- `POST /attendance/export/pdf` - Export to PDF
- `POST /attendance/reset` - Reset attendance

### SMS Endpoints
- `POST /sms/send` - Send SMS to student's parent
- `POST /sms/bulk` - Send bulk SMS
- `GET /sms/logs` - Get SMS history

**Complete API Documentation**: See `API_DOCUMENTATION.md`

## 🔧 Troubleshooting

### Database Connection Issues
```powershell
# Test database connection
python test_setup.py

# Check MySQL service
Get-Service -Name MySQL80
```

### Face Recognition Not Working
```ini
# In .env file, set to development mode
FACE_RECOGNITION_ENABLED=false
```
This allows testing without actual face detection.

### Camera Access Denied
- Check browser permissions (chrome://settings/content/camera)
- Ensure HTTPS or localhost (required for camera access)
- Try different browser

### SMS Not Sending
1. Check `SMS_ENABLED=true` in `.env`
2. Verify gateway credentials
3. Check SMS logs in database
4. See `SMS_SETUP.md` for detailed troubleshooting

### Port Already in Use
```powershell
# Kill process on port 5000
Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process -Force

# Or use different port in app.py
app.run(debug=True, port=5001)
```

### Virtual Environment Issues
```powershell
# Recreate virtual environment
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 🧪 Testing

### Run All Tests
```powershell
# Backend tests
python -m pytest tests/

# Specific test files
python test_attendance_endpoints.py
python test_sms_system.py
python test_face_utils.py
```

### Manual Testing
1. **Test Admin Login**: Use `check_admin.py`
2. **Test Face Recognition**: Use `test_face_capture.html`
3. **Test Database**: Use `test_connection.html`
4. **Test SMS**: Use `test_sms.py`

## 📊 Database Schema

### Main Tables
- **users**: Admin accounts
- **students**: Student information
- **student_faces**: Face encodings
- **attendance**: Attendance records
- **sms_logs**: SMS history
- **system_logs**: Audit trail

**Schema Details**: See `database/schema.sql`

## 🔒 Security Considerations

1. **Change Default Password**: Immediately change admin password
2. **JWT Secret**: Use strong random key in production
3. **Database Credentials**: Use separate MySQL user with limited privileges
4. **HTTPS**: Deploy with SSL certificate in production
5. **Environment Variables**: Never commit `.env` file to version control
6. **Face Data**: Stored securely in database, not as files

## 🚀 Production Deployment

### Recommended Stack
- **Web Server**: Nginx or Apache
- **WSGI Server**: Gunicorn or uWSGI
- **Database**: MySQL 8.0 (dedicated server)
- **SSL**: Let's Encrypt
- **SMS**: Fast2SMS or MSG91 (for India)

### Environment Setup
```ini
# Set production mode
FLASK_ENV=production
DEBUG=False

# Enable features
FACE_RECOGNITION_ENABLED=true
SMS_ENABLED=true

# Use strong secrets
JWT_SECRET_KEY=<generate-cryptographically-strong-key>
```

## 📞 Support

For issues or questions:
1. Check `GETTING_STARTED.md` for quick start guide
2. Review `API_DOCUMENTATION.md` for endpoint details
3. See `SMS_SETUP.md` for SMS configuration
4. Check troubleshooting section above

## 📝 Additional Documentation

- `API_DOCUMENTATION.md` - Complete API reference
- `SMS_SETUP.md` - SMS gateway configuration
- `GETTING_STARTED.md` - Quick start guide
- `ARCHITECTURE.md` - System architecture
- `ATTENDANCE_MODULE_DOCUMENTATION.md` - Attendance features
- `FACE_RECOGNITION_SETUP.md` - Face recognition setup

## 📄 License

This project is provided as-is for educational and commercial use.

## 🎉 Credits

Developed for Smart Bus Attendance Management System

**Version**: 1.0.0
**Last Updated**: February 2026

---

**Happy Tracking! 🚌**

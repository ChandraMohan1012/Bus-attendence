import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Application configuration class"""
    
    # Database Configuration
    # Support both DB_* and MYSQL_* env var names (README historically used MYSQL_*)
    DB_HOST = os.getenv('DB_HOST') or os.getenv('MYSQL_HOST', 'localhost')
    DB_USER = os.getenv('DB_USER') or os.getenv('MYSQL_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD') or os.getenv('MYSQL_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME') or os.getenv('MYSQL_DATABASE', 'smart_bus_attendance')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'change-this-secret-key-in-production')
    JWT_ALGORITHM = 'HS256'
    JWT_EXPIRATION_HOURS = 24
    
    # Twilio SMS Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')
    
    # File Upload Configuration
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    # Face Recognition Configuration
    FACE_RECOGNITION_TOLERANCE = 0.6
    FACE_ENCODING_MODEL = 'large'  # 'large' or 'small'
    
    # Application Settings
    DEBUG = os.getenv('FLASK_ENV', 'development') == 'development'
    PORT = int(os.getenv('PORT', 5000))
    HOST = '0.0.0.0'
    
    # CORS Settings (Allow all origins in development for file:// protocol testing)
    CORS_ORIGINS = '*'

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from config import Config
from db.connection import Database

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
app.url_map.strict_slashes = False  # Disable trailing slash redirects

# Enable CORS (Allow all origins for development testing)
CORS(app, 
     resources={r"/*": {"origins": "*"}},
     allow_headers=["Content-Type", "Authorization"],
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
     supports_credentials=True)


# Initialize database on startup
@app.before_request
def initialize_database():
    """Initialize database connection pool on first request"""
    if not hasattr(app, 'db_initialized'):
        try:
            Database.initialize_pool()
            app.db_initialized = True
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")


# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        db_status = Database.test_connection()
        return jsonify({
            'status': 'healthy' if db_status else 'unhealthy',
            'database': 'connected' if db_status else 'disconnected',
            'message': 'Smart Bus Attendance System API is running'
        }), 200 if db_status else 503
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e)
        }), 503


# Root endpoint
@app.route('/', methods=['GET'])
def index():
    """Root endpoint"""
    return jsonify({
        'message': 'Smart Bus Attendance System API',
        'version': '1.0.0',
        'endpoints': {
            'health': '/api/health',
            'auth': '/api/auth/*',
            'students': '/api/students/*',
            'attendance': '/api/attendance/*',
            'sms': '/api/sms/*'
        }
    })


# Import and register blueprints (routes)
# These will be created in the routes folder
try:
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.attendance import attendance_bp
    from routes.sms import sms_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(student_bp, url_prefix='/api/students')
    app.register_blueprint(attendance_bp, url_prefix='/api/attendance')
    app.register_blueprint(sms_bp, url_prefix='/api/sms')
    
    logger.info("All routes registered successfully")
except ImportError as e:
    logger.warning(f"Some routes not yet available: {e}")


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}")
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An unexpected error occurred'
    }), 500


@app.errorhandler(400)
def bad_request(error):
    """Handle 400 errors"""
    return jsonify({
        'error': 'Bad Request',
        'message': 'The request was invalid or malformed'
    }), 400


# Run the application
if __name__ == '__main__':
    print(f"""
    ╔══════════════════════════════════════════════════════════╗
    ║   Smart Bus Attendance System - Backend Server          ║
    ║   Running on http://{Config.HOST}:{Config.PORT}              ║
    ║   Debug Mode: {Config.DEBUG}                                     ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )

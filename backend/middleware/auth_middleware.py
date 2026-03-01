"""
Authentication Middleware
JWT token verification and role-based access control
"""

from functools import wraps
from flask import request, jsonify
import jwt
from config import Config
import logging

logger = logging.getLogger(__name__)


def token_required(f):
    """
    Decorator to verify JWT token for any authenticated user
    Adds 'current_user' to kwargs with decoded token data
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        # Get token from Authorization header
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                # Expected format: "Bearer <token>"
                token = auth_header.split(' ')[1]
            except IndexError:
                return jsonify({
                    'success': False,
                    'error': 'Invalid token format. Use: Bearer <token>'
                }), 401
        
        if not token:
            return jsonify({
                'success': False,
                'error': 'Authentication token is missing'
            }), 401
        
        try:
            # Decode and verify token
            data = jwt.decode(
                token,
                Config.JWT_SECRET_KEY,
                algorithms=[Config.JWT_ALGORITHM]
            )
            
            # Add decoded user data to kwargs
            kwargs['current_user'] = data
            
        except jwt.ExpiredSignatureError:
            return jsonify({
                'success': False,
                'error': 'Token has expired. Please login again'
            }), 401
        except jwt.InvalidTokenError as e:
            logger.error(f"Invalid token: {e}")
            return jsonify({
                'success': False,
                'error': 'Invalid token. Please login again'
            }), 401
        except Exception as e:
            logger.error(f"Token verification error: {e}")
            return jsonify({
                'success': False,
                'error': 'Token verification failed'
            }), 401
        
        return f(*args, **kwargs)
    
    return decorated


def admin_required(f):
    """
    Decorator to verify admin role
    Must be used after @token_required
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        # Get current_user from kwargs (set by token_required)
        current_user = kwargs.get('current_user')
        
        if not current_user:
            return jsonify({
                'success': False,
                'error': 'Authentication required'
            }), 401
        
        if current_user.get('role') != 'admin':
            return jsonify({
                'success': False,
                'error': 'Admin access required'
            }), 403
        
        return f(*args, **kwargs)
    
    return decorated


def student_required(f):
    """
    Decorator to verify student role
    Must be used after @token_required
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        # Get current_user from kwargs (set by token_required)
        current_user = kwargs.get('current_user')
        
        if not current_user:
            return jsonify({
                'success': False,
                'error': 'Authentication required'
            }), 401
        
        if current_user.get('role') != 'student':
            return jsonify({
                'success': False,
                'error': 'Student access required'
            }), 403
        
        return f(*args, **kwargs)
    
    return decorated


def get_current_user():
    """
    Utility function to get current user from request context
    Returns decoded token data or None
    """
    token = None
    
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(' ')[1]
        except IndexError:
            return None
    
    if not token:
        return None
    
    try:
        data = jwt.decode(
            token,
            Config.JWT_SECRET_KEY,
            algorithms=[Config.JWT_ALGORITHM]
        )
        return data
    except:
        return None

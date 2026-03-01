"""
Authentication Controller
Handles authentication logic, token generation, and password management
"""

from datetime import datetime, timedelta
import bcrypt
import jwt
from config import Config
from repositories import student_repository, admin_repository
from models.student import Student
from models.admin import Admin
import logging

logger = logging.getLogger(__name__)


class AuthController:
    """Controller for authentication operations"""
    
    @staticmethod
    def student_login(data):
        """
        Handle student login
        Args:
            data: dict with student_id and password
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Validate input
            if 'student_id' not in data or 'password' not in data:
                return {
                    'success': False,
                    'error': 'student_id and password are required'
                }, 400
            
            student_id = data['student_id']
            password = data['password']
            
            # Get student from database
            student_data = student_repository.get_student_by_id(student_id)
            
            if not student_data:
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }, 401
            
            # Check if student is active
            if not student_data.get('is_active', True):
                return {
                    'success': False,
                    'error': 'Account is inactive. Contact administrator.'
                }, 403
            
            # Verify password
            student = Student.from_dict(student_data)
            if not student.verify_password(password):
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }, 401
            
            # Generate JWT token
            token = AuthController._generate_token(
                user_id=student.student_id,
                role='student',
                name=student.name
            )
            
            logger.info(f"Student login successful: {student_id}")
            
            return {
                'success': True,
                'message': 'Login successful',
                'token': token,
                'user': {
                    'student_id': student.student_id,
                    'name': student.name,
                    'department': student.department,
                    'bus_route': student.bus_route,
                    'role': 'student'
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Student login error: {e}")
            return {
                'success': False,
                'error': 'Login failed'
            }, 500
    
    @staticmethod
    def admin_login(data):
        """
        Handle admin login
        Args:
            data: dict with username and password
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Validate input
            if 'username' not in data or 'password' not in data:
                return {
                    'success': False,
                    'error': 'username and password are required'
                }, 400
            
            username = data['username']
            password = data['password']
            
            # Get admin from database
            admin_data = admin_repository.get_admin_by_username(username)
            
            if not admin_data:
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }, 401
            
            # Verify password
            admin = Admin.from_dict(admin_data)
            if not admin.verify_password(password):
                return {
                    'success': False,
                    'error': 'Invalid credentials'
                }, 401
            
            # Generate JWT token
            token = AuthController._generate_token(
                user_id=admin.username,
                role='admin',
                name=admin.username
            )
            
            logger.info(f"Admin login successful: {username}")
            
            return {
                'success': True,
                'message': 'Login successful',
                'token': token,
                'user': {
                    'username': admin.username,
                    'email': admin.email,
                    'role': 'admin'
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Admin login error: {e}")
            return {
                'success': False,
                'error': 'Login failed'
            }, 500
    
    @staticmethod
    def verify_token(current_user):
        """
        Verify JWT token validity
        Args:
            current_user: dict with user info from token
        Returns:
            tuple: (response_dict, status_code)
        """
        return {
            'success': True,
            'valid': True,
            'user': {
                'user_id': current_user.get('user_id'),
                'role': current_user.get('role'),
                'name': current_user.get('name')
            }
        }, 200
    
    @staticmethod
    def logout(current_user):
        """
        Handle logout (token invalidation on client side)
        Args:
            current_user: dict with user info
        Returns:
            tuple: (response_dict, status_code)
        """
        logger.info(f"User logout: {current_user.get('user_id')}")
        
        return {
            'success': True,
            'message': 'Logged out successfully'
        }, 200
    
    @staticmethod
    def change_password(current_user, data):
        """
        Change user password
        Args:
            current_user: dict with user info from token
            data: dict with old_password and new_password
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Validate input
            if 'old_password' not in data or 'new_password' not in data:
                return {
                    'success': False,
                    'error': 'old_password and new_password are required'
                }, 400
            
            old_password = data['old_password']
            new_password = data['new_password']
            user_id = current_user['user_id']
            role = current_user['role']
            
            # Validate new password length
            if len(new_password) < 6:
                return {
                    'success': False,
                    'error': 'New password must be at least 6 characters'
                }, 400
            
            # Handle based on role
            if role == 'student':
                # Get student
                student_data = student_repository.get_student_by_id(user_id)
                if not student_data:
                    return {
                        'success': False,
                        'error': 'User not found'
                    }, 404
                
                # Verify old password
                student = Student.from_dict(student_data)
                if not student.verify_password(old_password):
                    return {
                        'success': False,
                        'error': 'Incorrect old password'
                    }, 401
                
                # Hash new password and update
                new_password_hash = bcrypt.hashpw(
                    new_password.encode('utf-8'),
                    bcrypt.gensalt()
                ).decode('utf-8')
                
                student_repository.update_password(user_id, new_password_hash)
                
            elif role == 'admin':
                # Get admin
                admin_data = admin_repository.get_admin_by_username(user_id)
                if not admin_data:
                    return {
                        'success': False,
                        'error': 'User not found'
                    }, 404
                
                # Verify old password
                admin = Admin.from_dict(admin_data)
                if not admin.verify_password(old_password):
                    return {
                        'success': False,
                        'error': 'Incorrect old password'
                    }, 401
                
                # Hash new password and update
                new_password_hash = bcrypt.hashpw(
                    new_password.encode('utf-8'),
                    bcrypt.gensalt()
                ).decode('utf-8')
                
                admin_repository.update_password(user_id, new_password_hash)
            
            logger.info(f"Password changed for {role}: {user_id}")
            
            return {
                'success': True,
                'message': 'Password changed successfully'
            }, 200
            
        except Exception as e:
            logger.error(f"Change password error: {e}")
            return {
                'success': False,
                'error': 'Failed to change password'
            }, 500
    
    @staticmethod
    def _generate_token(user_id, role, name):
        """
        Generate JWT token
        Args:
            user_id: User identifier
            role: User role (student/admin)
            name: User name
        Returns:
            str: JWT token
        """
        payload = {
            'user_id': user_id,
            'role': role,
            'name': name,
            'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
        }
        
        token = jwt.encode(
            payload,
            Config.JWT_SECRET_KEY,
            algorithm=Config.JWT_ALGORITHM
        )
        
        return token

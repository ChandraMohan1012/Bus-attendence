"""
Student Controller
Handles student management operations
"""

from flask import jsonify
import bcrypt
from repositories import student_repository
from models.student import Student
import logging

logger = logging.getLogger(__name__)


class StudentController:
    """Controller for student operations"""
    
    @staticmethod
    def get_all_students():
        """
        Get all students
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            students = student_repository.get_all_students()
            
            return {
                'success': True,
                'count': len(students),
                'students': students
            }, 200
            
        except Exception as e:
            logger.error(f"Get all students error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve students'
            }, 500
    
    @staticmethod
    def get_student_by_id(current_user, student_id):
        """
        Get single student by ID
        Args:
            current_user: dict with user info from token
            student_id: Student ID to retrieve
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Students can only view their own data
            if current_user['role'] == 'student' and current_user['user_id'] != student_id:
                return {
                    'success': False,
                    'error': 'Unauthorized access'
                }, 403
            
            student_data = student_repository.get_student_by_id(student_id)
            
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            return {
                'success': True,
                'student': student_data
            }, 200
            
        except Exception as e:
            logger.error(f"Get student error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve student'
            }, 500
    
    @staticmethod
    def register_student(current_user, data):
        """
        Register new student
        Args:
            current_user: dict with admin info
            data: dict with student details
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Validate required fields
            required_fields = ['student_id', 'name', 'department', 'bus_route', 'password']
            for field in required_fields:
                if field not in data:
                    return {
                        'success': False,
                        'error': f'{field} is required'
                    }, 400
            
            # Check if student already exists
            existing_student = student_repository.get_student_by_id(data['student_id'])
            if existing_student:
                return {
                    'success': False,
                    'error': 'Student ID already exists'
                }, 409
            
            # Hash password
            password_hash = bcrypt.hashpw(
                data['password'].encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            
            # Create student
            student_repository.create_student({
                'student_id': data['student_id'],
                'name': data['name'],
                'department': data['department'],
                'bus_route': data['bus_route'],
                'parent_phone': data.get('parent_phone'),
                'password_hash': password_hash
            })
            
            logger.info(f"Student {data['student_id']} registered by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': 'Student registered successfully',
                'student': {
                    'student_id': data['student_id'],
                    'name': data['name'],
                    'department': data['department'],
                    'bus_route': data['bus_route']
                }
            }, 201
            
        except Exception as e:
            logger.error(f"Register student error: {e}")
            return {
                'success': False,
                'error': 'Failed to register student'
            }, 500
    
    @staticmethod
    def update_student(current_user, student_id, data):
        """
        Update student details
        Args:
            current_user: dict with admin info
            student_id: Student ID to update
            data: dict with fields to update
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Check if student exists
            existing_student = student_repository.get_student_by_id(student_id)
            if not existing_student:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Extract updatable fields
            update_fields = {}
            allowed_fields = ['name', 'department', 'bus_route', 'parent_phone']
            
            for field in allowed_fields:
                if field in data:
                    update_fields[field] = data[field]
            
            if not update_fields:
                return {
                    'success': False,
                    'error': 'No valid fields to update'
                }, 400
            
            # Update student
            student_repository.update_student(student_id, update_fields)
            
            logger.info(f"Student {student_id} updated by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': 'Student updated successfully'
            }, 200
            
        except Exception as e:
            logger.error(f"Update student error: {e}")
            return {
                'success': False,
                'error': 'Failed to update student'
            }, 500
    
    @staticmethod
    def delete_student(current_user, student_id):
        """
        Soft delete student
        Args:
            current_user: dict with admin info
            student_id: Student ID to delete
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Check if student exists
            existing_student = student_repository.get_student_by_id(student_id)
            if not existing_student:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Soft delete
            student_repository.delete_student(student_id)
            
            logger.info(f"Student {student_id} deleted by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': 'Student deleted successfully'
            }, 200
            
        except Exception as e:
            logger.error(f"Delete student error: {e}")
            return {
                'success': False,
                'error': 'Failed to delete student'
            }, 500
    
    @staticmethod
    def capture_face_encoding(current_user, student_id, data):
        """
        Capture and store face encoding
        Args:
            current_user: dict with admin info
            student_id: Student ID
            data: dict with face_image
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Validate input
            if 'face_image' not in data:
                return {
                    'success': False,
                    'error': 'face_image is required'
                }, 400
            
            # Check if student exists
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Import face recognition utility
            from utils.face_recognition import validate_face_image, extract_face_encoding
            
            face_image = data['face_image']
            
            # Validate face image
            is_valid, error_message = validate_face_image(face_image)
            if not is_valid:
                return {
                    'success': False,
                    'error': error_message
                }, 400
            
            # Extract face encoding
            success, face_encoding, error_message = extract_face_encoding(face_image)
            if not success:
                return {
                    'success': False,
                    'error': error_message
                }, 400
            
            # Update student with face encoding
            student_repository.update_face_encoding(student_id, face_encoding)
            
            logger.info(f"Face encoding captured for student {student_id} by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': 'Face encoding captured successfully',
                'student': {
                    'student_id': student_id,
                    'name': student_data['name'],
                    'has_face_encoding': True
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Capture face encoding error: {e}")
            return {
                'success': False,
                'error': 'Failed to capture face encoding'
            }, 500
    
    @staticmethod
    def get_students_by_department(department):
        """
        Get students filtered by department
        Args:
            department: Department name
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            students = student_repository.get_students_by_department(department)
            
            return {
                'success': True,
                'department': department,
                'count': len(students),
                'students': students
            }, 200
            
        except Exception as e:
            logger.error(f"Get students by department error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve students'
            }, 500
    
    @staticmethod
    def get_students_by_route(bus_route):
        """
        Get students filtered by bus route
        Args:
            bus_route: Bus route name
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            students = student_repository.get_students_by_route(bus_route)
            
            return {
                'success': True,
                'bus_route': bus_route,
                'count': len(students),
                'students': students
            }, 200
            
        except Exception as e:
            logger.error(f"Get students by route error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve students'
            }, 500
    
    @staticmethod
    def get_student_stats():
        """
        Get student statistics
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            all_students = student_repository.get_all_students()
            
            total_students = len(all_students)
            active_students = sum(1 for s in all_students if s.get('is_active', True))
            students_with_face = sum(1 for s in all_students if s.get('has_face_encoding', False))
            
            face_capture_percentage = (
                (students_with_face / total_students * 100) 
                if total_students > 0 else 0
            )
            
            return {
                'success': True,
                'stats': {
                    'total_students': total_students,
                    'active_students': active_students,
                    'students_with_face': students_with_face,
                    'face_capture_percentage': round(face_capture_percentage, 2)
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Get student stats error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve statistics'
            }, 500

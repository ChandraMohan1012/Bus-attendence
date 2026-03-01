"""
Authentication Routes
Student and Admin login/logout endpoints
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required
from controllers.auth_controller import AuthController

# Create blueprint
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login/student', methods=['POST'])
def student_login():
    """
    Student login endpoint
    POST /api/auth/login/student
    Body: { "student_id": "STU001", "password": "student123" }
    """
    data = request.get_json()
    response, status_code = AuthController.student_login(data)
    return jsonify(response), status_code


@auth_bp.route('/login/admin', methods=['POST'])
def admin_login():
    """
    Admin login endpoint
    POST /api/auth/login/admin
    Body: { "username": "admin", "password": "admin123" }
    """
    data = request.get_json()
    response, status_code = AuthController.admin_login(data)
    return jsonify(response), status_code


@auth_bp.route('/verify', methods=['GET'])
@token_required
def verify_token(current_user):
    """
    Verify JWT token validity
    GET /api/auth/verify
    Headers: Authorization: Bearer <token>
    """
    response, status_code = AuthController.verify_token(current_user)
    return jsonify(response), status_code


@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout(current_user):
    """
    Logout endpoint (client-side token removal)
    POST /api/auth/logout
    Headers: Authorization: Bearer <token>
    """
    response, status_code = AuthController.logout(current_user)
    return jsonify(response), status_code


@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password(current_user):
    """
    Change password endpoint
    POST /api/auth/change-password
    Headers: Authorization: Bearer <token>
    Body: { "old_password": "old123", "new_password": "new123" }
    """
    data = request.get_json()
    response, status_code = AuthController.change_password(current_user, data)
    return jsonify(response), status_code

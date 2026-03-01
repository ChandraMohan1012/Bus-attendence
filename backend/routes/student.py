"""
Student Routes
Student management endpoints
Routes only - delegates to StudentController for business logic
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required, admin_required, student_required
from controllers.student_controller import StudentController

# Create blueprint
student_bp = Blueprint('student', __name__)


@student_bp.route('/', methods=['GET'])
@token_required
@admin_required
def get_all_students(current_user):
    """
    Get all students
    GET /api/students/
    """
    response, status_code = StudentController.get_all_students()
    return jsonify(response), status_code


@student_bp.route('/<student_id>', methods=['GET'])
@token_required
def get_student_by_id(current_user, student_id):
    """
    Get single student by ID
    GET /api/students/<student_id>
    """
    response, status_code = StudentController.get_student_by_id(current_user, student_id)
    return jsonify(response), status_code


@student_bp.route('/register', methods=['POST'])
@token_required
@admin_required
def register_student(current_user):
    """
    Register new student
    POST /api/students/register
    Body: {
        "student_id": "STU003",
        "name": "Jane Smith",
        "department": "Electronics",
        "bus_route": "Erode",
        "parent_phone": "+919987654321",
        "password": "password123"
    }
    """
    data = request.get_json()
    response, status_code = StudentController.register_student(current_user, data)
    return jsonify(response), status_code


@student_bp.route('/<student_id>', methods=['PUT'])
@token_required
@admin_required
def update_student(current_user, student_id):
    """
    Update student details
    PUT /api/students/<student_id>
    Body: {
        "name": "Updated Name",
        "department": "IT",
        "bus_route": "Perundurai",
        "parent_phone": "+919999999999"
    }
    """
    data = request.get_json()
    response, status_code = StudentController.update_student(current_user, student_id, data)
    return jsonify(response), status_code


@student_bp.route('/<student_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_student(current_user, student_id):
    """
    Soft delete student
    DELETE /api/students/<student_id>
    """
    response, status_code = StudentController.delete_student(current_user, student_id)
    return jsonify(response), status_code


@student_bp.route('/<student_id>/face', methods=['POST'])
@token_required
@admin_required
def capture_face_encoding(current_user, student_id):
    """
    Capture and store face encoding
    POST /api/students/<student_id>/face
    Body: {
        "face_image": "base64_encoded_image_data"
    }
    """
    data = request.get_json()
    response, status_code = StudentController.capture_face_encoding(current_user, student_id, data)
    return jsonify(response), status_code


@student_bp.route('/department/<department>', methods=['GET'])
@token_required
@admin_required
def get_students_by_department(current_user, department):
    """
    Get students filtered by department
    GET /api/students/department/<department_name>
    """
    response, status_code = StudentController.get_students_by_department(department)
    return jsonify(response), status_code


@student_bp.route('/route/<bus_route>', methods=['GET'])
@token_required
@admin_required
def get_students_by_route(current_user, bus_route):
    """
    Get students filtered by bus route
    GET /api/students/route/<route_name>
    """
    response, status_code = StudentController.get_students_by_route(bus_route)
    return jsonify(response), status_code


@student_bp.route('/stats', methods=['GET'])
@token_required
@admin_required
def get_student_stats(current_user):
    """
    Get student statistics
    GET /api/students/stats
    """
    response, status_code = StudentController.get_student_stats()
    return jsonify(response), status_code

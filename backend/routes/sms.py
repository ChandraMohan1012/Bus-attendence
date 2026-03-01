"""
SMS Routes
SMS notification and history endpoints
Routes only - delegates to SMSController for business logic
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required, admin_required
from controllers.sms_controller import SMSController

# Create blueprint
sms_bp = Blueprint('sms', __name__)


@sms_bp.route('/send', methods=['POST'])
@token_required
@admin_required
def send_sms(current_user):
    """
    Send SMS to specific student
    POST /api/sms/send
    Body: {
        "student_id": "STU001",
        "message": "Your child was absent today.",
        "phone_number": "+919876543210"
    }
    """
    data = request.get_json()
    response, status_code = SMSController.send_sms(current_user, data)
    return jsonify(response), status_code


@sms_bp.route('/send/bulk', methods=['POST'])
@token_required
@admin_required
def send_bulk_sms(current_user):
    """
    Send bulk SMS to multiple students
    POST /api/sms/send/bulk
    Body: {
        "student_ids": ["STU001", "STU002", "STU003"],
        "message": "Reminder: School event tomorrow."
    }
    """
    data = request.get_json()
    response, status_code = SMSController.send_bulk_sms(current_user, data)
    return jsonify(response), status_code


@sms_bp.route('/notify-absent', methods=['POST'])
@token_required
@admin_required
def notify_absent_students(current_user):
    """
    Send SMS to parents of absent students
    POST /api/sms/notify-absent
    Body: {
        "date": "2026-02-18",
        "message_template": "Dear Parent, Your child {student_name} was absent on {date}."
    }
    """
    data = request.get_json()
    response, status_code = SMSController.notify_absent_students(current_user, data)
    return jsonify(response), status_code


@sms_bp.route('/history', methods=['GET'])
@token_required
@admin_required
def get_sms_history(current_user):
    """
    Get SMS history
    GET /api/sms/history?limit=50
    """
    limit = request.args.get('limit', 50, type=int)
    response, status_code = SMSController.get_sms_history(limit)
    return jsonify(response), status_code


@sms_bp.route('/history/student/<student_id>', methods=['GET'])
@token_required
@admin_required
def get_student_sms_history(current_user, student_id):
    """
    Get SMS history for specific student
    GET /api/sms/history/student/<student_id>
    """
    response, status_code = SMSController.get_student_sms_history(student_id)
    return jsonify(response), status_code


@sms_bp.route('/stats', methods=['GET'])
@token_required
@admin_required
def get_sms_stats(current_user):
    """
    Get SMS statistics
    GET /api/sms/stats
    """
    response, status_code = SMSController.get_sms_stats()
    return jsonify(response), status_code

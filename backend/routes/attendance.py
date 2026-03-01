"""
Attendance Routes
Attendance marking and viewing endpoints
Routes only - delegates to AttendanceController for business logic
"""

from flask import Blueprint, request, jsonify
from middleware.auth_middleware import token_required, admin_required, student_required
from controllers.attendance_controller import AttendanceController

# Create blueprint
attendance_bp = Blueprint('attendance', __name__)


@attendance_bp.route('/mark/face', methods=['POST'])
@token_required
@student_required
def mark_attendance_face(current_user):
    """
    Mark attendance using face recognition
    POST /api/attendance/mark/face
    Body: {
        "face_image": "base64_encoded_image_data"
    }
    """
    data = request.get_json()
    response, status_code = AttendanceController.mark_attendance_face(current_user, data)
    return jsonify(response), status_code


@attendance_bp.route('/mark/manual', methods=['POST'])
@token_required
@admin_required
def mark_attendance_manual(current_user):
    """
    Manually mark attendance (Admin only)
    POST /api/attendance/mark/manual
    Body: {
        "student_id": "STU001",
        "status": "present",
        "date": "2026-02-18",
        "time": "08:15:30"
    }
    """
    data = request.get_json()
    response, status_code = AttendanceController.mark_attendance_manual(current_user, data)
    return jsonify(response), status_code


@attendance_bp.route('/today', methods=['GET'])
@token_required
@admin_required
def get_today_attendance(current_user):
    """
    Get today's attendance records
    GET /api/attendance/today
    """
    response, status_code = AttendanceController.get_today_attendance()
    return jsonify(response), status_code


@attendance_bp.route('/date/<attendance_date>', methods=['GET'])
@token_required
@admin_required
def get_attendance_by_date(current_user, attendance_date):
    """
    Get attendance for a specific date
    GET /api/attendance/date/2026-02-18
    """
    response, status_code = AttendanceController.get_attendance_by_date(attendance_date)
    return jsonify(response), status_code


@attendance_bp.route('/student/<student_id>/history', methods=['GET'])
@token_required
def get_student_attendance_history(current_user, student_id):
    """
    Get attendance history for a student
    GET /api/attendance/student/<student_id>/history?limit=10
    """
    limit = request.args.get('limit', 10, type=int)
    response, status_code = AttendanceController.get_student_attendance_history(
        current_user, student_id, limit
    )
    return jsonify(response), status_code


@attendance_bp.route('/report', methods=['GET'])
@token_required
@admin_required
def get_attendance_report(current_user):
    """
    Get attendance report for date range
    GET /api/attendance/report?start_date=2026-02-01&end_date=2026-02-18&route=Perundurai
    """
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    bus_route = request.args.get('route')
    
    response, status_code = AttendanceController.get_attendance_report(
        start_date, end_date, bus_route
    )
    return jsonify(response), status_code


@attendance_bp.route('/stats/dashboard', methods=['GET'])
@token_required
@admin_required
def get_dashboard_stats(current_user):
    """
    Get dashboard statistics
    GET /api/attendance/stats/dashboard
    """
    response, status_code = AttendanceController.get_dashboard_stats()
    return jsonify(response), status_code


@attendance_bp.route('/stats/route/<attendance_date>', methods=['GET'])
@token_required
@admin_required
def get_route_wise_stats(current_user, attendance_date):
    """
    Get route-wise attendance statistics
    GET /api/attendance/stats/route/2026-02-18
    """
    response, status_code = AttendanceController.get_route_wise_stats(attendance_date)
    return jsonify(response), status_code


@attendance_bp.route('/reset/<attendance_date>', methods=['DELETE', 'POST'])
@token_required
@admin_required
def reset_attendance(current_user, attendance_date):
    """
    Reset attendance for a specific date
    DELETE /api/attendance/reset/2026-02-18
    POST /api/attendance/reset/2026-02-18
    Body (optional): { "mode": "delete" | "absent" }
    """
    mode = 'delete'
    if request.method == 'POST':
        data = request.get_json() or {}
        mode = data.get('mode', 'delete')
    
    response, status_code = AttendanceController.reset_attendance(current_user, attendance_date, mode)
    return jsonify(response), status_code


@attendance_bp.route('/bulk/mark-absent', methods=['POST'])
@token_required
@admin_required
def mark_bulk_absent(current_user):
    """
    Mark all unmarked students as absent
    POST /api/attendance/bulk/mark-absent
    Body (optional): { "date": "2026-02-18" }
    """
    data = request.get_json() or {}
    response, status_code = AttendanceController.mark_bulk_absent(current_user, data)
    return jsonify(response), status_code


@attendance_bp.route('/summary/<attendance_date>', methods=['GET'])
@token_required
@admin_required
def get_attendance_summary(current_user, attendance_date):
    """
    Get attendance summary for a specific date
    GET /api/attendance/summary/2026-02-18
    """
    response, status_code = AttendanceController.get_attendance_summary(attendance_date)
    return jsonify(response), status_code


@attendance_bp.route('/report/daily', methods=['GET'])
@token_required
@admin_required
def get_daily_report(current_user):
    """
    Get daily attendance report
    GET /api/attendance/report/daily?date=2026-02-18
    """
    report_date = request.args.get('date')
    response, status_code = AttendanceController.get_daily_report(report_date)
    return jsonify(response), status_code


@attendance_bp.route('/report/weekly', methods=['GET'])
@token_required
@admin_required
def get_weekly_report(current_user):
    """
    Get weekly attendance report (last 7 days)
    GET /api/attendance/report/weekly?end_date=2026-02-18
    """
    end_date = request.args.get('end_date')
    response, status_code = AttendanceController.get_weekly_report(end_date)
    return jsonify(response), status_code


@attendance_bp.route('/report/monthly', methods=['GET'])
@token_required
@admin_required
def get_monthly_report(current_user):
    """
    Get monthly attendance report
    GET /api/attendance/report/monthly?year=2026&month=2
    """
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    response, status_code = AttendanceController.get_monthly_report(year, month)
    return jsonify(response), status_code


@attendance_bp.route('/export/csv', methods=['GET'])
@token_required
@admin_required
def export_csv(current_user):
    """
    Export attendance report as CSV
    GET /api/attendance/export/csv?start_date=2026-02-01&end_date=2026-02-18&route=Perundurai
    """
    from flask import make_response
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    bus_route = request.args.get('route')
    
    csv_data, filename = AttendanceController.export_report_csv(start_date, end_date, bus_route)
    
    if csv_data is None:
        return jsonify({
            'success': False,
            'error': filename  # filename contains error message
        }), 400
    
    response = make_response(csv_data)
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    
    return response


@attendance_bp.route('/export/pdf', methods=['GET'])
@token_required
@admin_required
def export_pdf(current_user):
    """
    Export attendance report as PDF
    GET /api/attendance/export/pdf?start_date=2026-02-01&end_date=2026-02-18&route=Perundurai
    """
    from flask import make_response
    
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    bus_route = request.args.get('route')
    
    pdf_data, filename = AttendanceController.export_report_pdf(start_date, end_date, bus_route)
    
    if pdf_data is None:
        return jsonify({
            'success': False,
            'error': filename  # filename contains error message
        }), 400
    
    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename={filename}'
    
    return response


@attendance_bp.route('/student/<student_id>/status', methods=['GET'])
@token_required
def get_student_attendance_status(current_user, student_id):
    """
    Check if student has marked attendance today
    GET /api/attendance/student/<student_id>/status
    """
    response, status_code = AttendanceController.get_student_attendance_status(
        current_user, student_id
    )
    return jsonify(response), status_code

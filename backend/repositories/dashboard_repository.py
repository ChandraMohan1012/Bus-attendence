"""
Dashboard Repository
Data access layer for dashboard statistics
"""

from db.connection import Database
from datetime import date
from repositories import student_repository, attendance_repository, sms_repository


def get_dashboard_stats():
    """
    Get statistics for admin dashboard
    
    Returns:
        Dictionary with dashboard statistics
    """
    stats = {}
    
    # Total students
    stats['total_students'] = student_repository.get_student_count()
    
    # Students present today
    stats['present_today'] = attendance_repository.get_today_present_count()
    
    # Absent today
    stats['absent_today'] = stats['total_students'] - stats['present_today']
    
    # Students with face captured
    stats['face_captured_count'] = student_repository.get_face_captured_count()
    
    # SMS sent today
    stats['sms_sent_today'] = sms_repository.get_sms_count_by_date(date.today())
    
    return stats


def get_attendance_summary(start_date, end_date):
    """
    Get attendance summary for date range
    
    Args:
        start_date: Start date
        end_date: End date
        
    Returns:
        Attendance summary statistics
    """
    query = """
        SELECT 
            attendance_date,
            COUNT(CASE WHEN status = 'present' THEN 1 END) as present_count,
            COUNT(CASE WHEN status = 'absent' THEN 1 END) as absent_count,
            COUNT(*) as total_marked
        FROM attendance
        WHERE attendance_date BETWEEN %s AND %s
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """
    return Database.execute_query(query, (start_date, end_date), fetch=True)


def get_route_wise_attendance(attendance_date):
    """
    Get route-wise attendance for a date
    
    Args:
        attendance_date: Date to check
        
    Returns:
        Route-wise attendance statistics
    """
    query = """
        SELECT 
            s.bus_route,
            COUNT(CASE WHEN a.status = 'present' THEN 1 END) as present_count,
            COUNT(s.student_id) as total_students
        FROM students s
        LEFT JOIN attendance a ON s.student_id = a.student_id AND a.attendance_date = %s
        WHERE s.is_active = TRUE
        GROUP BY s.bus_route
        ORDER BY s.bus_route
    """
    return Database.execute_query(query, (attendance_date,), fetch=True)


def get_department_wise_attendance(attendance_date):
    """
    Get department-wise attendance for a date
    
    Args:
        attendance_date: Date to check
        
    Returns:
        Department-wise attendance statistics
    """
    query = """
        SELECT 
            s.department,
            COUNT(CASE WHEN a.status = 'present' THEN 1 END) as present_count,
            COUNT(s.student_id) as total_students
        FROM students s
        LEFT JOIN attendance a ON s.student_id = a.student_id AND a.attendance_date = %s
        WHERE s.is_active = TRUE
        GROUP BY s.department
        ORDER BY s.department
    """
    return Database.execute_query(query, (attendance_date,), fetch=True)

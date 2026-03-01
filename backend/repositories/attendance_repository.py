"""
Attendance Repository
Data access layer for attendance-related database operations
"""

from db.connection import Database
from datetime import date


def mark_attendance(student_id, attendance_date, attendance_time, status='present', marked_by='face_recognition'):
    """
    Mark student attendance
    
    Args:
        student_id: Student ID
        attendance_date: Date of attendance
        attendance_time: Time of attendance
        status: 'present' or 'absent'
        marked_by: 'face_recognition', 'manual', or 'admin'
        
    Returns:
        ID of attendance record
    """
    query = """
        INSERT INTO attendance (student_id, attendance_date, attendance_time, status, marked_by)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE 
            attendance_time = VALUES(attendance_time),
            status = VALUES(status),
            marked_by = VALUES(marked_by)
    """
    params = (student_id, attendance_date, attendance_time, status, marked_by)
    return Database.execute_query(query, params)


def get_attendance_by_date(attendance_date):
    """
    Get all attendance records for a specific date
    
    Args:
        attendance_date: Date to fetch attendance for
        
    Returns:
        List of attendance records with student details
    """
    query = """
        SELECT a.*, s.name, s.department, s.bus_route, s.parent_phone
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE a.attendance_date = %s
        ORDER BY a.attendance_time DESC
    """
    return Database.execute_query(query, (attendance_date,), fetch=True)


def get_today_attendance():
    """
    Get today's attendance records
    
    Returns:
        List of today's attendance records
    """
    return get_attendance_by_date(date.today())


def get_student_attendance_history(student_id, limit=10):
    """
    Get attendance history for a specific student
    
    Args:
        student_id: Student ID
        limit: Number of records to fetch
        
    Returns:
        List of attendance records
    """
    query = """
        SELECT * FROM attendance 
        WHERE student_id = %s 
        ORDER BY attendance_date DESC, attendance_time DESC 
        LIMIT %s
    """
    return Database.execute_query(query, (student_id, limit), fetch=True)


def get_attendance_by_date_range(start_date, end_date, bus_route=None):
    """
    Get attendance records for a date range
    
    Args:
        start_date: Start date
        end_date: End date
        bus_route: Optional bus route filter
        
    Returns:
        List of attendance records
    """
    if bus_route:
        query = """
            SELECT a.*, s.name, s.department, s.bus_route 
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.attendance_date BETWEEN %s AND %s
                AND s.bus_route = %s
            ORDER BY a.attendance_date DESC, a.attendance_time DESC
        """
        params = (start_date, end_date, bus_route)
    else:
        query = """
            SELECT a.*, s.name, s.department, s.bus_route 
            FROM attendance a
            JOIN students s ON a.student_id = s.student_id
            WHERE a.attendance_date BETWEEN %s AND %s
            ORDER BY a.attendance_date DESC, a.attendance_time DESC
        """
        params = (start_date, end_date)
    
    return Database.execute_query(query, params, fetch=True)


def check_attendance_exists(student_id, attendance_date):
    """
    Check if attendance is already marked for a student on a date
    
    Args:
        student_id: Student ID
        attendance_date: Date to check
        
    Returns:
        Attendance record if exists, None otherwise
    """
    query = """
        SELECT * FROM attendance 
        WHERE student_id = %s AND attendance_date = %s
    """
    return Database.execute_query(query, (student_id, attendance_date), fetch=True, fetch_one=True)


def get_present_count_by_date(attendance_date):
    """
    Get count of students present on a date
    
    Args:
        attendance_date: Date to check
        
    Returns:
        Number of students present
    """
    query = """
        SELECT COUNT(*) as count FROM attendance 
        WHERE attendance_date = %s AND status = 'present'
    """
    result = Database.execute_query(query, (attendance_date,), fetch=True, fetch_one=True)
    return result['count'] if result else 0


def get_today_present_count():
    """
    Get count of students present today
    
    Returns:
        Number of students present today
    """
    return get_present_count_by_date(date.today())


def delete_attendance_by_date(attendance_date):
    """
    Delete all attendance records for a date (for reset functionality)
    
    Args:
        attendance_date: Date to delete attendance for
        
    Returns:
        Number of rows deleted
    """
    query = "DELETE FROM attendance WHERE attendance_date = %s"
    return Database.execute_query(query, (attendance_date,))


def mark_all_absent(attendance_date):
    """
    Mark all students without attendance as absent for a specific date
    
    Args:
        attendance_date: Date to mark absent for
        
    Returns:
        Number of students marked absent
    """
    query = """
        INSERT INTO attendance (student_id, attendance_date, attendance_time, status, marked_by)
        SELECT 
            s.student_id,
            %s,
            CURTIME(),
            'absent',
            'admin'
        FROM students s
        WHERE s.is_active = TRUE
            AND s.student_id NOT IN (
                SELECT student_id 
                FROM attendance 
                WHERE attendance_date = %s
            )
    """
    return Database.execute_query(query, (attendance_date, attendance_date))


def reset_all_to_absent(attendance_date):
    """
    Reset all attendance records for a date to absent
    
    Args:
        attendance_date: Date to reset
        
    Returns:
        Number of rows updated
    """
    query = """
        UPDATE attendance 
        SET status = 'absent', marked_by = 'admin', updated_at = NOW()
        WHERE attendance_date = %s
    """
    return Database.execute_query(query, (attendance_date,))


def log_system_action(action, user_type, user_id, ip_address=None, details=None):
    """
    Log system action to audit trail
    
    Args:
        action: Action performed
        user_type: 'admin' or 'student'
        user_id: User ID
        ip_address: Optional IP address
        details: Optional additional details
        
    Returns:
        Log entry ID
    """
    query = """
        INSERT INTO system_logs (action, user_type, user_id, ip_address, details)
        VALUES (%s, %s, %s, %s, %s)
    """
    params = (action, user_type, user_id, ip_address, details)
    return Database.execute_query(query, params)


def get_attendance_summary_by_date(attendance_date):
    """
    Get attendance summary statistics for a date
    
    Args:
        attendance_date: Date to get summary for
        
    Returns:
        Dictionary with summary statistics
    """
    query = """
        SELECT 
            COUNT(DISTINCT CASE WHEN a.status = 'present' THEN a.student_id END) as present_count,
            COUNT(DISTINCT CASE WHEN a.status = 'absent' THEN a.student_id END) as absent_count,
            (SELECT COUNT(*) FROM students WHERE is_active = TRUE) as total_students,
            COUNT(DISTINCT CASE WHEN a.marked_by = 'face_recognition' THEN a.student_id END) as face_marked,
            COUNT(DISTINCT CASE WHEN a.marked_by = 'admin' THEN a.student_id END) as manually_marked
        FROM attendance a
        WHERE a.attendance_date = %s
    """
    return Database.execute_query(query, (attendance_date,), fetch=True, fetch_one=True)

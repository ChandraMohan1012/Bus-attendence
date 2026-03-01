"""
SMS Repository
Data access layer for SMS log-related database operations
"""

from db.connection import Database


def log_sms(student_id, phone_number, message, message_type='attendance', status='sent', error_message=None):
    """
    Log SMS sent to parent
    
    Args:
        student_id: Student ID (can be None)
        phone_number: Phone number
        message: SMS message text
        message_type: Type of message ('attendance', 'absent', 'custom')
        status: 'sent', 'failed', or 'pending'
        error_message: Error message if failed
        
    Returns:
        ID of SMS log record
    """
    query = """
        INSERT INTO sms_logs (student_id, phone_number, message, message_type, status, error_message)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return Database.execute_query(query, (student_id, phone_number, message, message_type, status, error_message))


def create_sms_log(student_id, phone_number, message, message_type='custom', status='sent', error_message=None, sent_by=None):
    """
    Create SMS log entry (alias for log_sms with additional parameters)
    Note: sent_by parameter is accepted but not stored (for compatibility)
    
    Args:
        student_id: Student ID (can be None)
        phone_number: Phone number
        message: SMS message text
        message_type: Type of message ('attendance', 'absent', 'custom')
        status: 'sent', 'failed', or 'pending'
        error_message: Error message if failed
        sent_by: User who sent the SMS (not stored in DB currently)
        
    Returns:
        ID of SMS log record
    """
    return log_sms(student_id, phone_number, message, message_type, status, error_message)


def get_sms_history(limit=50):
    """
    Get recent SMS history
    
    Args:
        limit: Number of records to fetch
        
    Returns:
        List of SMS log records with student names
    """
    query = """
        SELECT sl.*, s.name as student_name 
        FROM sms_logs sl
        LEFT JOIN students s ON sl.student_id = s.student_id
        ORDER BY sl.sent_at DESC
        LIMIT %s
    """
    return Database.execute_query(query, (limit,), fetch=True)


def get_recent_sms_logs(limit=50):
    """
    Get recent SMS logs (alias for get_sms_history)
    
    Args:
        limit: Number of records to fetch
        
    Returns:
        List of SMS log records with student names
    """
    return get_sms_history(limit)


def get_sms_by_student(student_id, limit=20):
    """
    Get SMS history for a specific student
    
    Args:
        student_id: Student ID
        limit: Number of records to fetch
        
    Returns:
        List of SMS log records
    """
    query = """
        SELECT * FROM sms_logs 
        WHERE student_id = %s 
        ORDER BY sent_at DESC 
        LIMIT %s
    """
    return Database.execute_query(query, (student_id, limit), fetch=True)


def get_sms_logs_by_student(student_id, limit=20):
    """
    Get SMS logs for a specific student (alias for get_sms_by_student)
    
    Args:
        student_id: Student ID
        limit: Number of records to fetch
        
    Returns:
        List of SMS log records
    """
    return get_sms_by_student(student_id, limit)


def get_sms_count_by_date(date_value):
    """
    Get count of SMS sent on a specific date
    
    Args:
        date_value: Date to check
        
    Returns:
        Number of SMS sent
    """
    query = "SELECT COUNT(*) as count FROM sms_logs WHERE DATE(sent_at) = %s"
    result = Database.execute_query(query, (date_value,), fetch=True, fetch_one=True)
    return result['count'] if result else 0


def get_failed_sms(limit=20):
    """
    Get failed SMS records
    
    Args:
        limit: Number of records to fetch
        
    Returns:
        List of failed SMS records
    """
    query = """
        SELECT sl.*, s.name as student_name 
        FROM sms_logs sl
        LEFT JOIN students s ON sl.student_id = s.student_id
        WHERE sl.status = 'failed'
        ORDER BY sl.sent_at DESC
        LIMIT %s
    """
    return Database.execute_query(query, (limit,), fetch=True)


def update_sms_status(sms_id, status, error_message=None):
    """
    Update SMS status
    
    Args:
        sms_id: SMS log ID
        status: New status ('sent', 'failed', 'pending')
        error_message: Error message if failed
        
    Returns:
        Number of rows affected
    """
    query = """
        UPDATE sms_logs 
        SET status = %s, error_message = %s
        WHERE id = %s
    """
    return Database.execute_query(query, (status, error_message, sms_id))

"""
Student Repository
Data access layer for student-related database operations
"""

from db.connection import Database


def get_student_by_id(student_id):
    """
    Get student by ID
    
    Args:
        student_id: Student ID
        
    Returns:
        Student record as dictionary or None
    """
    query = "SELECT * FROM students WHERE student_id = %s AND is_active = TRUE"
    return Database.execute_query(query, (student_id,), fetch=True, fetch_one=True)


def get_all_students():
    """
    Get all active students
    
    Returns:
        List of student records
    """
    query = "SELECT * FROM students WHERE is_active = TRUE ORDER BY registration_date DESC"
    return Database.execute_query(query, fetch=True)


def get_students_by_department(department):
    """
    Get students by department
    
    Args:
        department: Department name
        
    Returns:
        List of student records
    """
    query = "SELECT * FROM students WHERE department = %s AND is_active = TRUE"
    return Database.execute_query(query, (department,), fetch=True)


def get_students_by_route(bus_route):
    """
    Get students by bus route
    
    Args:
        bus_route: Bus route name
        
    Returns:
        List of student records
    """
    query = "SELECT * FROM students WHERE bus_route = %s AND is_active = TRUE"
    return Database.execute_query(query, (bus_route,), fetch=True)


def create_student(student_data):
    """
    Create a new student
    
    Args:
        student_data: Dictionary with student information
            - student_id
            - name
            - department
            - bus_route
            - parent_phone
            - password_hash
            
    Returns:
        Student ID of newly created student
    """
    query = """
        INSERT INTO students (student_id, name, department, bus_route, parent_phone, password_hash)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (
        student_data['student_id'],
        student_data['name'],
        student_data['department'],
        student_data['bus_route'],
        student_data['parent_phone'],
        student_data['password_hash']
    )
    Database.execute_query(query, params)
    return student_data['student_id']


def update_student(student_id, student_data):
    """
    Update student information
    
    Args:
        student_id: Student ID
        student_data: Dictionary with updated information
        
    Returns:
        Number of rows affected
    """
    query = """
        UPDATE students 
        SET name = %s, department = %s, bus_route = %s, parent_phone = %s
        WHERE student_id = %s
    """
    params = (
        student_data['name'],
        student_data['department'],
        student_data['bus_route'],
        student_data['parent_phone'],
        student_id
    )
    return Database.execute_query(query, params)


def update_face_encoding(student_id, face_encoding):
    """
    Update student face encoding
    
    Args:
        student_id: Student ID
        face_encoding: Face encoding as JSON string
        
    Returns:
        Number of rows affected
    """
    query = """
        UPDATE students 
        SET face_encoding = %s, face_captured = TRUE
        WHERE student_id = %s
    """
    return Database.execute_query(query, (face_encoding, student_id))


def delete_student(student_id):
    """
    Soft delete a student (mark as inactive)
    
    Args:
        student_id: Student ID
        
    Returns:
        Number of rows affected
    """
    query = "UPDATE students SET is_active = FALSE WHERE student_id = %s"
    return Database.execute_query(query, (student_id,))


def get_students_with_face_captured():
    """
    Get all students who have face encoding captured
    
    Returns:
        List of student records with face encodings
    """
    query = """
        SELECT student_id, name, department, bus_route, face_encoding 
        FROM students 
        WHERE is_active = TRUE AND face_captured = TRUE
    """
    return Database.execute_query(query, fetch=True)


def get_student_count():
    """
    Get total count of active students
    
    Returns:
        Total number of active students
    """
    query = "SELECT COUNT(*) as count FROM students WHERE is_active = TRUE"
    result = Database.execute_query(query, fetch=True, fetch_one=True)
    return result['count'] if result else 0


def get_face_captured_count():
    """
    Get count of students with face captured
    
    Returns:
        Number of students with face captured
    """
    query = "SELECT COUNT(*) as count FROM students WHERE is_active = TRUE AND face_captured = TRUE"
    result = Database.execute_query(query, fetch=True, fetch_one=True)
    return result['count'] if result else 0


def update_password(student_id, password_hash):
    """
    Update student password
    
    Args:
        student_id: Student ID
        password_hash: New password hash
        
    Returns:
        True if successful
    """
    query = "UPDATE students SET password_hash = %s WHERE student_id = %s"
    Database.execute_query(query, (password_hash, student_id))
    return True

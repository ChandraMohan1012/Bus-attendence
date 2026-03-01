"""
Admin Repository
Data access layer for admin-related database operations
"""

from db.connection import Database


def get_admin_by_username(username):
    """
    Get admin by username
    
    Args:
        username: Admin username
        
    Returns:
        Admin record as dictionary or None
    """
    query = "SELECT * FROM admins WHERE username = %s"
    return Database.execute_query(query, (username,), fetch=True, fetch_one=True)


def create_admin(username, password_hash, email=None):
    """
    Create a new admin
    
    Args:
        username: Admin username
        password_hash: Hashed password
        email: Admin email (optional)
        
    Returns:
        ID of newly created admin
    """
    query = "INSERT INTO admins (username, password_hash, email) VALUES (%s, %s, %s)"
    return Database.execute_query(query, (username, password_hash, email))


def update_admin_password(username, new_password_hash):
    """
    Update admin password
    
    Args:
        username: Admin username
        new_password_hash: New hashed password
        
    Returns:
        Number of rows affected
    """
    query = "UPDATE admins SET password_hash = %s WHERE username = %s"
    return Database.execute_query(query, (new_password_hash, username))


def update_password(username, password_hash):
    """
    Update admin password (alias for update_admin_password)
    
    Args:
        username: Admin username
        password_hash: New hashed password
        
    Returns:
        Number of rows affected
    """
    return update_admin_password(username, password_hash)

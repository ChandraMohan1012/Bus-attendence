"""
Database Connection Management
Handles MySQL connection pooling and query execution
"""

import mysql.connector
from mysql.connector import pooling
from config import Config
import logging
from datetime import date, datetime, time, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def serialize_value(value):
    """
    Convert database types to JSON-serializable formats
    
    Args:
        value: Database value to serialize
        
    Returns:
        JSON-serializable value
    """
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    elif isinstance(value, time):
        return value.isoformat()
    elif isinstance(value, timedelta):
        # Convert timedelta to time string (HH:MM:SS)
        total_seconds = int(value.total_seconds())
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    return value


def serialize_row(row):
    """
    Serialize all values in a database row dictionary
    
    Args:
        row: Dictionary row from database
        
    Returns:
        Dictionary with serialized values
    """
    if row is None:
        return None
    return {key: serialize_value(value) for key, value in row.items()}


class Database:
    """Database connection handler with connection pooling"""
    
    _connection_pool = None
    
    @classmethod
    def initialize_pool(cls):
        """Initialize the MySQL connection pool"""
        try:
            cls._connection_pool = pooling.MySQLConnectionPool(
                pool_name="smart_bus_pool",
                pool_size=5,
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
                autocommit=False
            )
            logger.info("Database connection pool initialized successfully")
        except mysql.connector.Error as err:
            logger.error(f"Error initializing database pool: {err}")
            raise
    
    @classmethod
    def get_connection(cls):
        """Get a connection from the pool"""
        if cls._connection_pool is None:
            cls.initialize_pool()
        
        try:
            return cls._connection_pool.get_connection()
        except mysql.connector.Error as err:
            logger.error(f"Error getting database connection: {err}")
            raise
    
    @classmethod
    def execute_query(cls, query, params=None, fetch=False, fetch_one=False):
        """
        Execute a database query
        
        Args:
            query: SQL query string
            params: Query parameters (tuple or dict)
            fetch: Whether to fetch results
            fetch_one: Whether to fetch only one result
            
        Returns:
            Query results (serialized) or lastrowid for INSERT operations
        """
        connection = None
        cursor = None
        
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchone() if fetch_one else cursor.fetchall()
                # Serialize date/time/timedelta objects
                if fetch_one:
                    return serialize_row(result)
                else:
                    return [serialize_row(row) for row in result] if result else []
            else:
                connection.commit()
                return cursor.lastrowid if query.strip().upper().startswith('INSERT') else cursor.rowcount
                
        except mysql.connector.Error as err:
            if connection:
                connection.rollback()
            logger.error(f"Database error: {err}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    @classmethod
    def test_connection(cls):
        """Test database connection"""
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            connection.close()
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False

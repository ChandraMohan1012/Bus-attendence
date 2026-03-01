"""
SMS Log Model
Data structure for SMS Log entity
"""

from datetime import datetime


class SMSLog:
    """SMS Log data model"""
    
    def __init__(self, phone_number, message, student_id=None, message_type='attendance', 
                 status='pending', error_message=None, id=None, sent_at=None):
        self.id = id
        self.student_id = student_id
        self.phone_number = phone_number
        self.message = message
        self.message_type = message_type
        self.status = status
        self.error_message = error_message
        self.sent_at = sent_at or datetime.now()
    
    @classmethod
    def from_dict(cls, data):
        """Create SMSLog object from dictionary"""
        return cls(
            id=data.get('id'),
            student_id=data.get('student_id'),
            phone_number=data.get('phone_number'),
            message=data.get('message'),
            message_type=data.get('message_type', 'attendance'),
            status=data.get('status', 'pending'),
            error_message=data.get('error_message'),
            sent_at=data.get('sent_at')
        )
    
    def to_dict(self):
        """Convert SMSLog object to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'phone_number': self.phone_number,
            'message': self.message,
            'message_type': self.message_type,
            'status': self.status,
            'error_message': self.error_message,
            'sent_at': self.sent_at.isoformat() if isinstance(self.sent_at, datetime) else str(self.sent_at)
        }
    
    def __repr__(self):
        return f"<SMSLog {self.id}: {self.phone_number} - {self.status}>"

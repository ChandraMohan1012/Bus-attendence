"""
Student Model
Data structure for Student entity
"""

from datetime import datetime


class Student:
    """Student data model"""
    
    def __init__(self, student_id, name, department, bus_route, parent_phone, 
                 password_hash, face_encoding=None, face_captured=False, 
                 registration_date=None, is_active=True):
        self.student_id = student_id
        self.name = name
        self.department = department
        self.bus_route = bus_route
        self.parent_phone = parent_phone
        self.password_hash = password_hash
        self.face_encoding = face_encoding
        self.face_captured = face_captured
        self.registration_date = registration_date or datetime.now()
        self.is_active = is_active
    
    @classmethod
    def from_dict(cls, data):
        """Create Student object from dictionary"""
        return cls(
            student_id=data.get('student_id'),
            name=data.get('name'),
            department=data.get('department'),
            bus_route=data.get('bus_route'),
            parent_phone=data.get('parent_phone'),
            password_hash=data.get('password_hash'),
            face_encoding=data.get('face_encoding'),
            face_captured=data.get('face_captured', False),
            registration_date=data.get('registration_date'),
            is_active=data.get('is_active', True)
        )
    
    def verify_password(self, password):
        """Verify password against stored hash"""
        import bcrypt
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            self.password_hash.encode('utf-8')
        )
    
    def to_dict(self, include_password=False):
        """Convert Student object to dictionary"""
        data = {
            'student_id': self.student_id,
            'name': self.name,
            'department': self.department,
            'bus_route': self.bus_route,
            'parent_phone': self.parent_phone,
            'face_captured': self.face_captured,
            'registration_date': self.registration_date.isoformat() if isinstance(self.registration_date, datetime) else str(self.registration_date),
            'is_active': self.is_active
        }
        
        if include_password:
            data['password_hash'] = self.password_hash
        
        return data
    
    def __repr__(self):
        return f"<Student {self.student_id}: {self.name}>"

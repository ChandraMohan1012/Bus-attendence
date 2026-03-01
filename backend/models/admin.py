"""
Admin Model
Data structure for Admin entity
"""

from datetime import datetime


class Admin:
    """Admin data model"""
    
    def __init__(self, username, password_hash, email=None, id=None, created_at=None):
        self.id = id
        self.username = username
        self.password_hash = password_hash
        self.email = email
        self.created_at = created_at or datetime.now()
    
    @classmethod
    def from_dict(cls, data):
        """Create Admin object from dictionary"""
        return cls(
            id=data.get('id'),
            username=data.get('username'),
            password_hash=data.get('password_hash'),
            email=data.get('email'),
            created_at=data.get('created_at')
        )
    
    def verify_password(self, password):
        """Verify password against stored hash"""
        import bcrypt
        return bcrypt.checkpw(
            password.encode('utf-8'), 
            self.password_hash.encode('utf-8')
        )
    
    def to_dict(self, include_password=False):
        """Convert Admin object to dictionary"""
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else str(self.created_at)
        }
        
        if include_password:
            data['password_hash'] = self.password_hash
        
        return data
    
    def __repr__(self):
        return f"<Admin {self.username}>"

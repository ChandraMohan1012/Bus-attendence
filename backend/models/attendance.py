"""
Attendance Model
Data structure for Attendance entity
"""

from datetime import datetime, date, time


class Attendance:
    """Attendance data model"""
    
    def __init__(self, student_id, attendance_date, attendance_time, 
                 status='present', marked_by='face_recognition', remarks=None, id=None):
        self.id = id
        self.student_id = student_id
        self.attendance_date = attendance_date if isinstance(attendance_date, date) else datetime.strptime(attendance_date, '%Y-%m-%d').date()
        self.attendance_time = attendance_time if isinstance(attendance_time, time) else datetime.strptime(attendance_time, '%H:%M:%S').time()
        self.status = status
        self.marked_by = marked_by
        self.remarks = remarks
    
    @classmethod
    def from_dict(cls, data):
        """Create Attendance object from dictionary"""
        return cls(
            id=data.get('id'),
            student_id=data.get('student_id'),
            attendance_date=data.get('attendance_date'),
            attendance_time=data.get('attendance_time'),
            status=data.get('status', 'present'),
            marked_by=data.get('marked_by', 'face_recognition'),
            remarks=data.get('remarks')
        )
    
    def to_dict(self):
        """Convert Attendance object to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'attendance_date': self.attendance_date.isoformat() if isinstance(self.attendance_date, date) else str(self.attendance_date),
            'attendance_time': self.attendance_time.isoformat() if isinstance(self.attendance_time, time) else str(self.attendance_time),
            'status': self.status,
            'marked_by': self.marked_by,
            'remarks': self.remarks
        }
    
    def __repr__(self):
        return f"<Attendance {self.student_id} on {self.attendance_date}: {self.status}>"

"""
Attendance Controller
Handles attendance marking and reporting operations
"""

from datetime import datetime, date, time
from repositories import attendance_repository, student_repository, dashboard_repository
import logging

logger = logging.getLogger(__name__)


class AttendanceController:
    """Controller for attendance operations"""
    
    @staticmethod
    def mark_attendance_face(current_user, data):
        """
        Mark attendance using face recognition
        Args:
            current_user: dict with student info
            data: dict with face_image
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if 'face_image' not in data:
                return {
                    'success': False,
                    'error': 'face_image is required'
                }, 400
            
            student_id = current_user['user_id']
            
            # Check if already marked today
            today = date.today()
            existing_attendance = attendance_repository.check_attendance_exists(student_id, today)
            
            if existing_attendance:
                # Handle both date objects and strings from database
                attendance_date = existing_attendance['attendance_date']
                if isinstance(attendance_date, str):
                    date_str = attendance_date
                else:
                    date_str = attendance_date.isoformat()
                
                return {
                    'success': False,
                    'error': 'Attendance already marked for today',
                    'attendance': {
                        'date': date_str,
                        'time': str(existing_attendance['attendance_time']),
                        'status': existing_attendance['status']
                    }
                }, 409
            
            # Get student data
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Import face recognition utility
            from utils.face_recognition import validate_face_image, FACE_RECOGNITION_ENABLED
            
            face_image = data['face_image']
            
            # Validate face image format
            is_valid, error_message = validate_face_image(face_image)
            if not is_valid:
                return {
                    'success': False,
                    'error': f'Invalid face image: {error_message}'
                }, 400
            
            # In development mode (face recognition not available), accept any valid face image
            if not FACE_RECOGNITION_ENABLED:
                logger.info(f"DEVELOPMENT MODE: Marking attendance for {student_id} without face verification")
                
                # Mark attendance
                current_time = datetime.now().time()
                attendance_repository.mark_attendance(
                    student_id=student_id,
                    attendance_date=today,
                    attendance_time=current_time,
                    status='present',
                    marked_by='face_recognition'
                )
                
                logger.info(f"Attendance marked for student {student_id} via camera (development mode)")
                
                return {
                    'success': True,
                    'message': 'Attendance marked successfully (Development Mode)',
                    'attendance': {
                        'student_id': student_id,
                        'student_name': student_data['name'],
                        'date': today.isoformat(),
                        'time': current_time.isoformat(),
                        'status': 'present',
                        'marked_by': 'face_recognition',
                        'match_confidence': 100,
                        'dev_mode': True
                    }
                }, 201
            
            # Production mode - do actual face recognition
            from utils.face_recognition import extract_face_encoding, compare_faces
            
            # Extract face encoding from captured image
            success, new_encoding, error_message = extract_face_encoding(face_image)
            if not success:
                return {
                    'success': False,
                    'error': f'Face extraction failed: {error_message}'
                }, 400
            
            # Get student's stored face encoding
            if not student_data.get('face_encoding'):
                return {
                    'success': False,
                    'error': 'No face encoding registered. Please contact admin to register your face.'
                }, 400
            
            # Compare faces
            is_match, distance = compare_faces(student_data['face_encoding'], new_encoding)
            
            # Ensure distance is a valid number
            if distance is None or not isinstance(distance, (int, float)):
                logger.error(f"Invalid distance value: {distance}")
                distance = 1.0
            
            if not is_match:
                logger.warning(f"Face mismatch for student {student_id}, distance: {distance}")
                return {
                    'success': False,
                    'error': 'Face does not match registered face. Please try again or contact admin.',
                    'details': {
                        'match_distance': round(float(distance), 4)
                    }
                }, 403
            
            # Mark attendance
            current_time = datetime.now().time()
            attendance_repository.mark_attendance(
                student_id=student_id,
                attendance_date=today,
                attendance_time=current_time,
                status='present',
                marked_by='face_recognition'
            )
            
            logger.info(f"Attendance marked for student {student_id} via face recognition (distance: {distance:.4f})")
            
            # Calculate match confidence (0-100%)
            # Lower distance = better match, so confidence = (1 - distance) * 100
            match_confidence = max(0, min(100, round((1 - float(distance)) * 100, 2)))
            
            return {
                'success': True,
                'message': 'Attendance marked successfully',
                'attendance': {
                    'student_id': student_id,
                    'student_name': student_data['name'],
                    'date': today.isoformat(),
                    'time': current_time.isoformat(),
                    'status': 'present',
                    'marked_by': 'face_recognition',
                    'match_confidence': match_confidence,
                    'match_distance': round(float(distance), 4)
                }
            }, 201
            
        except Exception as e:
            logger.error(f"Mark attendance face error: {e}")
            return {
                'success': False,
                'error': 'Failed to mark attendance'
            }, 500
    
    @staticmethod
    def mark_attendance_manual(current_user, data):
        """
        Manually mark attendance (Admin only)
        Args:
            current_user: dict with admin info
            data: dict with student_id, status, optional date and time
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if 'student_id' not in data:
                return {
                    'success': False,
                    'error': 'student_id is required'
                }, 400
            
            student_id = data['student_id']
            status = data.get('status', 'present')
            
            # Validate status
            if status not in ['present', 'absent']:
                return {
                    'success': False,
                    'error': 'status must be either "present" or "absent"'
                }, 400
            
            # Check if student exists
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Get date and time
            attendance_date = date.fromisoformat(data['date']) if 'date' in data else date.today()
            attendance_time = time.fromisoformat(data['time']) if 'time' in data else datetime.now().time()
            
            # Mark attendance
            attendance_repository.mark_attendance(
                student_id=student_id,
                attendance_date=attendance_date,
                attendance_time=attendance_time,
                status=status,
                marked_by='admin'
            )
            
            logger.info(f"Attendance manually marked for {student_id} by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': f'Attendance marked as {status}',
                'attendance': {
                    'student_id': student_id,
                    'student_name': student_data['name'],
                    'date': attendance_date.isoformat(),
                    'time': attendance_time.isoformat(),
                    'status': status,
                    'marked_by': 'admin'
                }
            }, 201
            
        except Exception as e:
            logger.error(f"Mark attendance manual error: {e}")
            return {
                'success': False,
                'error': 'Failed to mark attendance'
            }, 500
    
    @staticmethod
    def get_today_attendance():
        """
        Get today's attendance records
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            attendance_records = attendance_repository.get_today_attendance()
            
            return {
                'success': True,
                'date': date.today().isoformat(),
                'count': len(attendance_records),
                'present_count': sum(1 for r in attendance_records if r['status'] == 'present'),
                'absent_count': sum(1 for r in attendance_records if r['status'] == 'absent'),
                'attendance': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get today attendance error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve attendance'
            }, 500
    
    @staticmethod
    def get_attendance_by_date(attendance_date):
        """
        Get attendance for a specific date
        Args:
            attendance_date: Date string in ISO format
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Parse and validate date
            try:
                attendance_date_obj = date.fromisoformat(attendance_date)
            except ValueError:
                return {
                    'success': False,
                    'error': 'Invalid date format. Use YYYY-MM-DD'
                }, 400
            
            attendance_records = attendance_repository.get_attendance_by_date(attendance_date_obj)
            
            return {
                'success': True,
                'date': attendance_date,
                'count': len(attendance_records),
                'present_count': sum(1 for r in attendance_records if r['status'] == 'present'),
                'absent_count': sum(1 for r in attendance_records if r['status'] == 'absent'),
                'attendance': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get attendance by date error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve attendance'
            }, 500
    
    @staticmethod
    def get_student_attendance_history(current_user, student_id, limit):
        """
        Get attendance history for a student
        Args:
            current_user: dict with user info
            student_id: Student ID
            limit: Number of records to return
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Students can only view their own history
            if current_user['role'] == 'student' and current_user['user_id'] != student_id:
                return {
                    'success': False,
                    'error': 'Unauthorized access'
                }, 403
            
            # Check if student exists
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            attendance_records = attendance_repository.get_student_attendance_history(student_id, limit)
            
            return {
                'success': True,
                'student_id': student_id,
                'student_name': student_data['name'],
                'count': len(attendance_records),
                'attendance': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get student attendance history error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve attendance history'
            }, 500
    
    @staticmethod
    def get_attendance_report(start_date_str, end_date_str, bus_route):
        """
        Get attendance report for date range
        Args:
            start_date_str: Start date string
            end_date_str: End date string
            bus_route: Bus route filter (optional)
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if not start_date_str or not end_date_str:
                return {
                    'success': False,
                    'error': 'start_date and end_date are required'
                }, 400
            
            try:
                start_date = date.fromisoformat(start_date_str)
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                return {
                    'success': False,
                    'error': 'Invalid date format. Use YYYY-MM-DD'
                }, 400
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date_range(
                start_date, 
                end_date, 
                bus_route
            )
            
            return {
                'success': True,
                'start_date': start_date_str,
                'end_date': end_date_str,
                'bus_route': bus_route,
                'count': len(attendance_records),
                'attendance': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get attendance report error: {e}")
            return {
                'success': False,
                'error': 'Failed to generate report'
            }, 500
    
    @staticmethod
    def get_dashboard_stats():
        """
        Get dashboard statistics
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            stats = dashboard_repository.get_dashboard_stats()
            
            return {
                'success': True,
                'stats': stats
            }, 200
            
        except Exception as e:
            logger.error(f"Get dashboard stats error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve statistics'
            }, 500
    
    @staticmethod
    def get_route_wise_stats(attendance_date):
        """
        Get route-wise attendance statistics
        Args:
            attendance_date: Date string in ISO format
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            try:
                attendance_date_obj = date.fromisoformat(attendance_date)
            except ValueError:
                return {
                    'success': False,
                    'error': 'Invalid date format. Use YYYY-MM-DD'
                }, 400
            
            stats = dashboard_repository.get_route_wise_attendance(attendance_date_obj)
            
            return {
                'success': True,
                'date': attendance_date,
                'route_stats': stats
            }, 200
            
        except Exception as e:
            logger.error(f"Get route wise stats error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve statistics'
            }, 500
    
    @staticmethod
    def reset_attendance(current_user, attendance_date, mode='delete'):
        """
        Reset attendance for a specific date
        Args:
            current_user: dict with admin info
            attendance_date: Date string in ISO format
            mode: 'delete' to remove records, 'absent' to mark all as absent
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            try:
                attendance_date_obj = date.fromisoformat(attendance_date)
            except ValueError:
                return {
                    'success': False,
                    'error': 'Invalid date format. Use YYYY-MM-DD'
                }, 400
            
            if mode == 'delete':
                affected_count = attendance_repository.delete_attendance_by_date(attendance_date_obj)
                message = f'Attendance records deleted for {attendance_date}'
                action = 'attendance_reset_delete'
            elif mode == 'absent':
                affected_count = attendance_repository.reset_all_to_absent(attendance_date_obj)
                message = f'All attendance marked as absent for {attendance_date}'
                action = 'attendance_reset_absent'
            else:
                return {
                    'success': False,
                    'error': 'Invalid mode. Use "delete" or "absent"'
                }, 400
            
            # Log the action
            attendance_repository.log_system_action(
                action=action,
                user_type='admin',
                user_id=current_user['user_id'],
                details=f"Reset {affected_count} records for {attendance_date} (mode: {mode})"
            )
            
            logger.info(f"Attendance reset for {attendance_date} by admin {current_user['user_id']} (mode: {mode})")
            
            return {
                'success': True,
                'message': message,
                'affected_count': affected_count,
                'mode': mode
            }, 200
            
        except Exception as e:
            logger.error(f"Reset attendance error: {e}")
            return {
                'success': False,
                'error': 'Failed to reset attendance'
            }, 500
    
    @staticmethod
    def get_student_attendance_status(current_user, student_id):
        """
        Check if student has marked attendance today
        Args:
            current_user: dict with user info
            student_id: Student ID
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Students can only check their own status
            if current_user['role'] == 'student' and current_user['user_id'] != student_id:
                return {
                    'success': False,
                    'error': 'Unauthorized access'
                }, 403
            
            today = date.today()
            attendance = attendance_repository.check_attendance_exists(student_id, today)
            
            if attendance:
                return {
                    'success': True,
                    'marked': True,
                    'status': attendance['status'],
                    'time': str(attendance['attendance_time']),
                    'marked_by': attendance['marked_by']
                }, 200
            else:
                return {
                    'success': True,
                    'marked': False,
                    'message': 'Attendance not marked for today'
                }, 200
            
        except Exception as e:
            logger.error(f"Get student attendance status error: {e}")
            return {
                'success': False,
                'error': 'Failed to check attendance status'
            }, 500
    
    @staticmethod
    def mark_bulk_absent(current_user, data):
        """
        Mark all unmarked students as absent for a specific date
        Args:
            current_user: dict with admin info
            data: dict with optional 'date' field
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Get date
            attendance_date = date.fromisoformat(data['date']) if 'date' in data else date.today()
            
            # Mark all unmarked students as absent
            marked_count = attendance_repository.mark_all_absent(attendance_date)
            
            # Log the action
            attendance_repository.log_system_action(
                action='bulk_mark_absent',
                user_type='admin',
                user_id=current_user['user_id'],
                details=f"Marked {marked_count} students as absent for {attendance_date}"
            )
            
            logger.info(f"Bulk absent marking: {marked_count} students marked for {attendance_date} by admin {current_user['user_id']}")
            
            return {
                'success': True,
                'message': f'Marked {marked_count} students as absent',
                'date': attendance_date.isoformat(),
                'marked_count': marked_count
            }, 200
            
        except Exception as e:
            logger.error(f"Mark bulk absent error: {e}")
            return {
                'success': False,
                'error': 'Failed to mark students absent'
            }, 500
    
    @staticmethod
    def get_attendance_summary(attendance_date_str):
        """
        Get attendance summary for a specific date
        Args:
            attendance_date_str: Date string in ISO format
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            try:
                attendance_date = date.fromisoformat(attendance_date_str)
            except ValueError:
                return {
                    'success': False,
                    'error': 'Invalid date format. Use YYYY-MM-DD'
                }, 400
            
            summary = attendance_repository.get_attendance_summary_by_date(attendance_date)
            
            if not summary:
                return {
                    'success': True,
                    'date': attendance_date_str,
                    'summary': {
                        'total_students': 0,
                        'present_count': 0,
                        'absent_count': 0,
                        'unmarked_count': 0,
                        'face_marked': 0,
                        'manually_marked': 0
                    }
                }, 200
            
            total_students = summary['total_students'] or 0
            present_count = summary['present_count'] or 0
            absent_count = summary['absent_count'] or 0
            unmarked = total_students - (present_count + absent_count)
            
            return {
                'success': True,
                'date': attendance_date_str,
                'summary': {
                    'total_students': total_students,
                    'present_count': present_count,
                    'absent_count': absent_count,
                    'unmarked_count': unmarked,
                    'face_marked': summary['face_marked'] or 0,
                    'manually_marked': summary['manually_marked'] or 0,
                    'attendance_rate': round((present_count / total_students * 100), 2) if total_students > 0 else 0
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Get attendance summary error: {e}")
            return {
                'success': False,
                'error': 'Failed to get attendance summary'
            }, 500
    
    @staticmethod
    def get_daily_report(report_date_str=None):
        """
        Get daily attendance report
        Args:
            report_date_str: Date string in ISO format (defaults to today)
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if report_date_str:
                try:
                    report_date = date.fromisoformat(report_date_str)
                except ValueError:
                    return {
                        'success': False,
                        'error': 'Invalid date format. Use YYYY-MM-DD'
                    }, 400
            else:
                report_date = date.today()
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date(report_date)
            
            # Get summary
            summary = attendance_repository.get_attendance_summary_by_date(report_date)
            
            total_students = summary['total_students'] if summary else 0
            present_count = summary['present_count'] if summary else 0
            absent_count = summary['absent_count'] if summary else 0
            
            return {
                'success': True,
                'report_type': 'daily',
                'date': report_date.isoformat(),
                'summary': {
                    'total_students': total_students,
                    'present_count': present_count,
                    'absent_count': absent_count,
                    'unmarked_count': total_students - (present_count + absent_count),
                    'attendance_rate': round((present_count / total_students * 100), 2) if total_students > 0 else 0
                },
                'records': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get daily report error: {e}")
            return {
                'success': False,
                'error': 'Failed to generate daily report'
            }, 500
    
    @staticmethod
    def get_weekly_report(end_date_str=None):
        """
        Get weekly attendance report (last 7 days from end_date)
        Args:
            end_date_str: End date string in ISO format (defaults to today)
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            from datetime import timedelta
            
            if end_date_str:
                try:
                    end_date = date.fromisoformat(end_date_str)
                except ValueError:
                    return {
                        'success': False,
                        'error': 'Invalid date format. Use YYYY-MM-DD'
                    }, 400
            else:
                end_date = date.today()
            
            start_date = end_date - timedelta(days=6)
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date_range(start_date, end_date)
            
            return {
                'success': True,
                'report_type': 'weekly',
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'count': len(attendance_records),
                'records': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get weekly report error: {e}")
            return {
                'success': False,
                'error': 'Failed to generate weekly report'
            }, 500
    
    @staticmethod
    def get_monthly_report(year=None, month=None):
        """
        Get monthly attendance report
        Args:
            year: Year (defaults to current year)
            month: Month (defaults to current month)
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            import calendar
            
            if year is None:
                year = date.today().year
            if month is None:
                month = date.today().month
            
            # Validate month
            if not (1 <= month <= 12):
                return {
                    'success': False,
                    'error': 'Month must be between 1 and 12'
                }, 400
            
            # Get first and last day of month
            start_date = date(year, month, 1)
            last_day = calendar.monthrange(year, month)[1]
            end_date = date(year, month, last_day)
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date_range(start_date, end_date)
            
            return {
                'success': True,
                'report_type': 'monthly',
                'year': year,
                'month': month,
                'month_name': calendar.month_name[month],
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'count': len(attendance_records),
                'records': attendance_records
            }, 200
            
        except Exception as e:
            logger.error(f"Get monthly report error: {e}")
            return {
                'success': False,
                'error': 'Failed to generate monthly report'
            }, 500
    
    @staticmethod
    def export_report_csv(start_date_str, end_date_str, bus_route=None):
        """
        Export attendance report as CSV
        Args:
            start_date_str: Start date string
            end_date_str: End date string
            bus_route: Optional bus route filter
        Returns:
            tuple: (csv_data, filename)
        """
        try:
            import csv
            from io import StringIO
            
            if not start_date_str or not end_date_str:
                return None, 'Missing date range'
            
            try:
                start_date = date.fromisoformat(start_date_str)
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                return None, 'Invalid date format'
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date_range(
                start_date, 
                end_date, 
                bus_route
            )
            
            # Create CSV
            output = StringIO()
            writer = csv.writer(output)
            
            # Write header
            writer.writerow(['Student ID', 'Name', 'Department', 'Bus Route', 'Date', 'Time', 'Status', 'Marked By'])
            
            # Write data
            for record in attendance_records:
                writer.writerow([
                    record['student_id'],
                    record['name'],
                    record['department'],
                    record['bus_route'],
                    record['attendance_date'],
                    record['attendance_time'],
                    record['status'],
                    record['marked_by']
                ])
            
            filename = f"attendance_report_{start_date}_{end_date}.csv"
            if bus_route:
                filename = f"attendance_report_{bus_route}_{start_date}_{end_date}.csv"
            
            return output.getvalue(), filename
            
        except Exception as e:
            logger.error(f"Export CSV error: {e}")
            return None, str(e)
    
    @staticmethod
    def export_report_pdf(start_date_str, end_date_str, bus_route=None):
        """
        Export attendance report as PDF
        Args:
            start_date_str: Start date string
            end_date_str: End date string
            bus_route: Optional bus route filter
        Returns:
            tuple: (pdf_data, filename)
        """
        try:
            from io import BytesIO
            try:
                from reportlab.lib import colors
                from reportlab.lib.pagesizes import letter, A4
                from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
                from reportlab.lib.styles import getSampleStyleSheet
                from reportlab.lib.units import inch
            except ImportError:
                logger.warning("reportlab not installed, PDF export unavailable")
                return None, 'PDF export requires reportlab library. Install with: pip install reportlab'
            
            if not start_date_str or not end_date_str:
                return None, 'Missing date range'
            
            try:
                start_date = date.fromisoformat(start_date_str)
                end_date = date.fromisoformat(end_date_str)
            except ValueError:
                return None, 'Invalid date format'
            
            # Get attendance records
            attendance_records = attendance_repository.get_attendance_by_date_range(
                start_date, 
                end_date, 
                bus_route
            )
            
            # Create PDF
            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            
            # Title
            title_text = "Smart Bus Attendance Report"
            elements.append(Paragraph(title_text, styles['Title']))
            elements.append(Spacer(1, 12))
            
            # Report info
            info_text = f"Period: {start_date} to {end_date}"
            if bus_route:
                info_text += f" | Route: {bus_route}"
            info_text += f" | Total Records: {len(attendance_records)}"
            elements.append(Paragraph(info_text, styles['Normal']))
            elements.append(Spacer(1, 12))
            
            # Table data
            data = [['Student ID', 'Name', 'Department', 'Route', 'Date', 'Time', 'Status']]
            
            for record in attendance_records:
                data.append([
                    record['student_id'],
                    record['name'][:20],  # Truncate long names
                    record['department'],
                    record['bus_route'],
                    str(record['attendance_date']),
                    str(record['attendance_time'])[:5],  # HH:MM only
                    record['status'].upper()
                ])
            
            # Create table
            table = Table(data, colWidths=[1*inch, 1.5*inch, 1*inch, 1*inch, 1*inch, 0.7*inch, 0.8*inch])
            
            # Table style
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
            ]))
            
            elements.append(table)
            
            # Build PDF
            doc.build(elements)
            
            filename = f"attendance_report_{start_date}_{end_date}.pdf"
            if bus_route:
                filename = f"attendance_report_{bus_route}_{start_date}_{end_date}.pdf"
            
            return buffer.getvalue(), filename
            
        except Exception as e:
            logger.error(f"Export PDF error: {e}")
            return None, str(e)

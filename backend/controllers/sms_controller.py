"""
SMS Controller
Handles SMS sending and logging operations
"""

from datetime import datetime, date
from repositories import sms_repository, student_repository, attendance_repository
from utils.sms_service import send_sms as send_sms_via_gateway
import logging

logger = logging.getLogger(__name__)


class SMSController:
    """Controller for SMS operations"""
    
    @staticmethod
    def send_sms(current_user, data):
        """
        Send SMS to specific student
        Args:
            current_user: dict with admin info
            data: dict with student_id, message, optional phone_number
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if 'student_id' not in data or 'message' not in data:
                return {
                    'success': False,
                    'error': 'student_id and message are required'
                }, 400
            
            student_id = data['student_id']
            message = data['message']
            
            # Get student info
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            # Get phone number
            phone_number = data.get('phone_number') or student_data.get('parent_phone')
            if not phone_number:
                return {
                    'success': False,
                    'error': 'No phone number available. Provide phone_number or ensure student has parent_phone.'
                }, 400
            
            # Send actual SMS via Twilio/SMS gateway
            sms_success, sms_error, sms_data = send_sms_via_gateway(phone_number, message)
            
            # Determine status based on actual send result
            sms_status = 'sent' if sms_success else 'failed'
            
            # Save SMS log with actual status
            sms_log_id = sms_repository.create_sms_log(
                student_id=student_id,
                message=message,
                phone_number=phone_number,
                status=sms_status,
                sent_by=current_user['user_id']
            )
            
            # Log the result
            if sms_success:
                logger.info(f"SMS sent successfully to {phone_number} for student {student_id}")
            else:
                logger.warning(f"SMS failed to {phone_number} for student {student_id}: {sms_error}")
            
            # Return response based on actual SMS status
            return {
                'success': sms_success,
                'message': 'SMS sent successfully' if sms_success else f'SMS failed: {sms_error}',
                'sms': {
                    'id': sms_log_id,
                    'student_id': student_id,
                    'student_name': student_data['name'],
                    'phone_number': phone_number,
                    'message': message,
                    'status': sms_status,
                    'sent_at': datetime.now().isoformat(),
                    'sms_gateway_response': sms_data if sms_success else {'error': sms_error}
                }
            }, 201 if sms_success else 500
            
        except Exception as e:
            logger.error(f"Send SMS error: {e}")
            return {
                'success': False,
                'error': 'Failed to send SMS'
            }, 500
    
    @staticmethod
    def send_bulk_sms(current_user, data):
        """
        Send bulk SMS to multiple students
        Args:
            current_user: dict with admin info
            data: dict with student_ids (array) and message
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            if 'student_ids' not in data or 'message' not in data:
                return {
                    'success': False,
                    'error': 'student_ids (array) and message are required'
                }, 400
            
            student_ids = data['student_ids']
            message = data['message']
            
            if not isinstance(student_ids, list) or len(student_ids) == 0:
                return {
                    'success': False,
                    'error': 'student_ids must be a non-empty array'
                }, 400
            
            sent_count = 0
            failed_count = 0
            results = []
            
            for student_id in student_ids:
                try:
                    # Get student info
                    student_data = student_repository.get_student_by_id(student_id)
                    if not student_data:
                        results.append({
                            'student_id': student_id,
                            'status': 'failed',
                            'error': 'Student not found'
                        })
                        failed_count += 1
                        continue
                    
                    phone_number = student_data.get('parent_phone')
                    if not phone_number:
                        results.append({
                            'student_id': student_id,
                            'student_name': student_data['name'],
                            'status': 'failed',
                            'error': 'No parent phone number'
                        })
                        failed_count += 1
                        continue

                    sms_success, sms_error, sms_data = send_sms_via_gateway(phone_number, message)
                    sms_status = 'sent' if sms_success else 'failed'

                    sms_repository.create_sms_log(
                        student_id=student_id,
                        message=message,
                        phone_number=phone_number,
                        status=sms_status,
                        error_message=None if sms_success else sms_error,
                        sent_by=current_user['user_id']
                    )

                    if sms_success:
                        sent_count += 1
                    else:
                        failed_count += 1

                    results.append({
                        'student_id': student_id,
                        'student_name': student_data['name'],
                        'phone_number': phone_number,
                        'status': sms_status,
                        'sms_gateway_response': sms_data if sms_success else {'error': sms_error}
                    })
                    
                except Exception as e:
                    logger.error(f"Failed to send SMS to {student_id}: {e}")
                    results.append({
                        'student_id': student_id,
                        'status': 'failed',
                        'error': str(e)
                    })
                    failed_count += 1
            
            logger.info(f"Bulk SMS sent: {sent_count} successful, {failed_count} failed")
            
            return {
                'success': failed_count == 0,
                'message': f'Bulk SMS completed: {sent_count} sent, {failed_count} failed',
                'sent_count': sent_count,
                'failed_count': failed_count,
                'results': results
            }, 200
            
        except Exception as e:
            logger.error(f"Send bulk SMS error: {e}")
            return {
                'success': False,
                'error': 'Failed to send bulk SMS'
            }, 500
    
    @staticmethod
    def notify_absent_students(current_user, data):
        """
        Send SMS to parents of absent students for a specific date
        Args:
            current_user: dict with admin info
            data: dict with optional date and message_template
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Get date
            attendance_date_str = data.get('date') if data else None
            if attendance_date_str:
                try:
                    attendance_date = date.fromisoformat(attendance_date_str)
                except ValueError:
                    return {
                        'success': False,
                        'error': 'Invalid date format. Use YYYY-MM-DD'
                    }, 400
            else:
                attendance_date = date.today()
            
            # Get absent students
            attendance_records = attendance_repository.get_attendance_by_date(attendance_date)
            absent_students = [r for r in attendance_records if r['status'] == 'absent']
            
            if len(absent_students) == 0:
                return {
                    'success': True,
                    'message': 'No absent students found',
                    'sent_count': 0
                }, 200
            
            # Message template
            message_template = data.get('message_template', 
                'Dear Parent, Your child {student_name} was absent on {date}. Please contact school if this is unexpected.') if data else 'Dear Parent, Your child {student_name} was absent on {date}. Please contact school if this is unexpected.'
            
            sent_count = 0
            failed_count = 0
            results = []
            
            for record in absent_students:
                try:
                    student_id = record['student_id']
                    student_name = record['student_name']
                    
                    # Get student details for phone
                    student_data = student_repository.get_student_by_id(student_id)
                    if not student_data:
                        failed_count += 1
                        continue
                    
                    phone_number = student_data.get('parent_phone')
                    if not phone_number:
                        results.append({
                            'student_id': student_id,
                            'student_name': student_name,
                            'status': 'failed',
                            'error': 'No parent phone number'
                        })
                        failed_count += 1
                        continue
                    
                    # Format message
                    message = message_template.format(
                        student_name=student_name,
                        date=attendance_date.isoformat()
                    )

                    sms_success, sms_error, sms_data = send_sms_via_gateway(phone_number, message)
                    sms_status = 'sent' if sms_success else 'failed'

                    sms_repository.create_sms_log(
                        student_id=student_id,
                        message=message,
                        phone_number=phone_number,
                        status=sms_status,
                        error_message=None if sms_success else sms_error,
                        sent_by=current_user['user_id']
                    )

                    if sms_success:
                        sent_count += 1
                    else:
                        failed_count += 1

                    results.append({
                        'student_id': student_id,
                        'student_name': student_name,
                        'phone_number': phone_number,
                        'status': sms_status,
                        'sms_gateway_response': sms_data if sms_success else {'error': sms_error}
                    })
                    
                except Exception as e:
                    logger.error(f"Failed to send absence notification: {e}")
                    failed_count += 1
            
            logger.info(f"Absent notifications sent for {attendance_date}: {sent_count} successful, {failed_count} failed")
            
            return {
                'success': failed_count == 0,
                'message': f'Notifications completed: {sent_count} sent, {failed_count} failed',
                'date': attendance_date.isoformat(),
                'sent_count': sent_count,
                'failed_count': failed_count,
                'results': results
            }, 200
            
        except Exception as e:
            logger.error(f"Notify absent students error: {e}")
            return {
                'success': False,
                'error': 'Failed to send notifications'
            }, 500
    
    @staticmethod
    def get_sms_history(limit):
        """
        Get SMS history
        Args:
            limit: Number of records to return
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            sms_logs = sms_repository.get_recent_sms_logs(limit)
            
            return {
                'success': True,
                'count': len(sms_logs),
                'sms_history': sms_logs
            }, 200
            
        except Exception as e:
            logger.error(f"Get SMS history error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve SMS history'
            }, 500
    
    @staticmethod
    def get_student_sms_history(student_id):
        """
        Get SMS history for specific student
        Args:
            student_id: Student ID
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Check if student exists
            student_data = student_repository.get_student_by_id(student_id)
            if not student_data:
                return {
                    'success': False,
                    'error': 'Student not found'
                }, 404
            
            sms_logs = sms_repository.get_sms_logs_by_student(student_id)
            
            return {
                'success': True,
                'student_id': student_id,
                'student_name': student_data['name'],
                'count': len(sms_logs),
                'sms_history': sms_logs
            }, 200
            
        except Exception as e:
            logger.error(f"Get student SMS history error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve SMS history'
            }, 500
    
    @staticmethod
    def get_sms_stats():
        """
        Get SMS statistics
        Returns:
            tuple: (response_dict, status_code)
        """
        try:
            # Get recent SMS logs
            all_sms = sms_repository.get_recent_sms_logs(1000)
            
            total_sent = sum(1 for sms in all_sms if sms['status'] == 'sent')
            total_failed = sum(1 for sms in all_sms if sms['status'] == 'failed')
            
            return {
                'success': True,
                'stats': {
                    'total_sms': len(all_sms),
                    'sent': total_sent,
                    'failed': total_failed,
                    'success_rate': round((total_sent / len(all_sms) * 100), 2) if len(all_sms) > 0 else 0
                }
            }, 200
            
        except Exception as e:
            logger.error(f"Get SMS stats error: {e}")
            return {
                'success': False,
                'error': 'Failed to retrieve SMS statistics'
            }, 500

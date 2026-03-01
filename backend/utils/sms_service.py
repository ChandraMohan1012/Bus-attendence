"""
SMS Service
Handles SMS sending via multiple gateways: Fast2SMS, Twilio
"""

import os
import logging
import requests
from typing import Tuple

logger = logging.getLogger(__name__)

# Try to import Twilio, but don't fail if it's not installed
try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except ImportError:
    logger.warning("Twilio module not available.")
    TWILIO_AVAILABLE = False
    Client = None

# SMS Gateway Configuration
SMS_PROVIDER = os.getenv('SMS_PROVIDER', 'simulator').lower()  # fast2sms, twilio, or simulator
SMS_ENABLED = os.getenv('SMS_ENABLED', 'false').lower() == 'true'

# Fast2SMS Configuration
FAST2SMS_API_KEY = os.getenv('FAST2SMS_API_KEY', '')
FAST2SMS_SENDER_ID = os.getenv('FAST2SMS_SENDER_ID', 'TXTIND')  # 6-char sender ID

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', '')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', '')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER', '')


class SMSService:
    """Service for sending SMS messages via multiple gateways"""
    
    def __init__(self):
        """Initialize SMS service based on provider"""
        self.provider = SMS_PROVIDER
        self.twilio_client = None
        
        if not SMS_ENABLED:
            logger.info("SMS disabled. Using simulator mode.")
            self.provider = 'simulator'
            return
        
        # Initialize based on provider
        if self.provider == 'fast2sms':
            if FAST2SMS_API_KEY:
                logger.info("Fast2SMS provider initialized")
            else:
                logger.warning("Fast2SMS API key not configured. Using simulator mode.")
                self.provider = 'simulator'
                
        elif self.provider == 'twilio':
            if TWILIO_AVAILABLE and TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
                try:
                    self.twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
                    logger.info("Twilio SMS client initialized successfully")
                except Exception as e:
                    logger.error(f"Failed to initialize Twilio client: {e}")
                    self.provider = 'simulator'
            else:
                logger.warning("Twilio credentials not configured. Using simulator mode.")
                self.provider = 'simulator'
        else:
            logger.info(f"Using simulator mode (provider: {self.provider})")
    
    def send_sms(self, phone_number: str, message: str) -> Tuple[bool, str, dict]:
        """
        Send SMS to a phone number
        
        Args:
            phone_number: Recipient phone number (with country code, e.g., +919876543210)
            message: Message content
            
        Returns:
            Tuple of (success, error_message, response_data)
            - success: True if SMS sent successfully
            - error_message: Error description if failed
            - response_data: SMS details (sid, status, etc.)
        """
        # Normalize phone number
        phone_number = phone_number.strip()
        if phone_number.startswith('+91'):
            phone_number_india = phone_number[3:]  # Remove +91 for Indian services
        elif phone_number.startswith('91'):
            phone_number_india = phone_number[2:]
        elif not phone_number.startswith('+'):
            phone_number_india = phone_number
            phone_number = f'+91{phone_number}'  # Add +91 for international format
        else:
            phone_number_india = phone_number.replace('+', '')
        
        # Route to appropriate provider
        if self.provider == 'fast2sms':
            return self._send_via_fast2sms(phone_number_india, message, phone_number)
        elif self.provider == 'twilio':
            return self._send_via_twilio(phone_number, message)
        else:
            return self._simulate_sms(phone_number, message)
    
    def _send_via_fast2sms(self, phone_number: str, message: str, full_number: str) -> Tuple[bool, str, dict]:
        """Send SMS via Fast2SMS"""
        try:
            url = "https://www.fast2sms.com/dev/bulkV2"
            
            payload = {
                "route": "q",  # Quick transactional route
                "message": message,
                "language": "english",
                "flash": 0,
                "numbers": phone_number  # Without +91
            }
            
            headers = {
                "authorization": FAST2SMS_API_KEY,
                "Content-Type": "application/x-www-form-urlencoded",
                "Cache-Control": "no-cache"
            }
            
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            response_data = response.json()
            
            if response.status_code == 200 and response_data.get('return'):
                logger.info(f"SMS sent successfully via Fast2SMS to {full_number}")
                return True, "", {
                    'sid': response_data.get('message')[0] if response_data.get('message') else 'FAST2SMS',
                    'status': 'sent',
                    'to': full_number,
                    'from': FAST2SMS_SENDER_ID,
                    'body': message,
                    'provider': 'fast2sms',
                    'response': response_data
                }
            else:
                error = response_data.get('message', 'Unknown error from Fast2SMS')
                logger.error(f"Fast2SMS error: {error}")
                return False, str(error), {}
                
        except requests.exceptions.Timeout:
            error = "Fast2SMS request timeout"
            logger.error(error)
            return False, error, {}
        except Exception as e:
            error = f"Fast2SMS error: {str(e)}"
            logger.error(error)
            return False, error, {}
    
    def _send_via_twilio(self, phone_number: str, message: str) -> Tuple[bool, str, dict]:
        """Send SMS via Twilio"""
        if not self.twilio_client:
            error = "Twilio client not initialized"
            logger.error(error)
            return False, error, {}
        
        try:
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            
            logger.info(f"SMS sent successfully via Twilio to {phone_number}, SID: {message_obj.sid}")
            
            return True, "", {
                'sid': message_obj.sid,
                'status': message_obj.status,
                'to': message_obj.to,
                'from': message_obj.from_,
                'body': message_obj.body,
                'provider': 'twilio',
                'date_sent': message_obj.date_sent.isoformat() if message_obj.date_sent else None
            }
            
        except Exception as e:
            error = f"Twilio error: {str(e)}"
            logger.error(error)
            return False, error, {}
    
    def _simulate_sms(self, phone_number: str, message: str) -> Tuple[bool, str, dict]:
        """Simulate SMS sending (for development/testing)"""
        logger.info(f"[SMS SIMULATION] To: {phone_number}, Message: {message}")
        return True, "", {
            'sid': 'SIM_' + str(abs(hash(phone_number)))[:10],
            'status': 'simulated',
            'to': phone_number,
            'from': 'SIMULATOR',
            'body': message,
            'provider': 'simulator'
        }
    
    def send_bulk_sms(self, recipients: list, message: str) -> dict:
        """
        Send SMS to multiple recipients
        
        Args:
            recipients: List of phone numbers
            message: Message content
            
        Returns:
            dict with success_count, failed_count, and details
        """
        success_count = 0
        failed_count = 0
        results = []
        
        for phone_number in recipients:
            success, error, data = self.send_sms(phone_number, message)
            
            if success:
                success_count += 1
                results.append({
                    'phone_number': phone_number,
                    'status': 'sent',
                    'sid': data.get('sid')
                })
            else:
                failed_count += 1
                results.append({
                    'phone_number': phone_number,
                    'status': 'failed',
                    'error': error
                })
        
        return {
            'success_count': success_count,
            'failed_count': failed_count,
            'total': len(recipients),
            'results': results
        }


# Singleton instance
_sms_service = None

def get_sms_service() -> SMSService:
    """Get SMS service singleton instance"""
    global _sms_service
    if _sms_service is None:
        _sms_service = SMSService()
    return _sms_service


# Quick send function
def send_sms(phone_number: str, message: str) -> Tuple[bool, str, dict]:
    """
    Quick function to send SMS
    
    Args:
        phone_number: Recipient phone number
        message: Message content
        
    Returns:
        Tuple of (success, error_message, response_data)
    """
    service = get_sms_service()
    return service.send_sms(phone_number, message)

"""
Twilio SMS handler for sending appointment confirmation messages.
"""
from typing import Dict
from twilio.rest import Client

from utils.config import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_PHONE_NUMBER,
)


class SMSHandler:
    """Handles sending SMS messages via Twilio."""
    
    def __init__(self):
        """Initialize Twilio SMS client."""
        self.client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        self.from_number = TWILIO_PHONE_NUMBER
    
    def send_confirmation(self, appointment_data: Dict) -> Dict:
        """
        Send appointment confirmation SMS.
        
        Args:
            appointment_data: Dictionary containing appointment details
                - first_name: str
                - last_name: str
                - doctor: str
                - date: str (YYYY-MM-DD)
                - time: str (HH:MM)
                - phone: str (E.164 format)
        
        Returns:
            Dictionary with status and message details
        """
        try:
            # Format date and time for display
            from datetime import datetime
            appointment_date = datetime.strptime(appointment_data['date'], "%Y-%m-%d")
            appointment_time = datetime.strptime(appointment_data['time'], "%H:%M")
            
            # Format date as "January 15, 2025"
            date_str = appointment_date.strftime("%B %d, %Y")
            # Format time as "10:00 AM"
            time_str = appointment_time.strftime("%I:%M %p")
            
            # Create SMS message
            message_body = (
                f"Your appointment with {appointment_data['doctor']} "
                f"on {date_str} at {time_str} is confirmed. Thank you!"
            )
            
            # Send SMS
            message = self.client.messages.create(
                body=message_body,
                from_=self.from_number,
                to=appointment_data['phone']
            )
            
            return {
                'status': 'success',
                'message_sid': message.sid,
                'to': appointment_data['phone']
            }
            
        except Exception as e:
            print(f"Error sending SMS: {e}")
            return {
                'status': 'error',
                'message': 'Failed to send confirmation SMS',
                'error': str(e)
            }


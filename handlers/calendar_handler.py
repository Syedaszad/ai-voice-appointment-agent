"""
Google Calendar handler for checking availability and creating appointments.
"""
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from utils.config import (
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_REFRESH_TOKEN,
    GOOGLE_CALENDAR_ID,
    CLINIC_TIMEZONE,
    APPOINTMENT_DURATION_MINUTES,
    AVAILABILITY_RANGE_MINUTES,
    CLINIC_HOURS,
)


class CalendarHandler:
    """Handles Google Calendar operations for appointment scheduling."""
    
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    
    def __init__(self):
        """Initialize Google Calendar service."""
        self.calendar_id = GOOGLE_CALENDAR_ID
        self.timezone = pytz.timezone(CLINIC_TIMEZONE)
        self.service = self._build_calendar_service()
    
    def _build_calendar_service(self):
        """
        Build and return Google Calendar API service.
        
        Returns:
            Google Calendar API service object
        """
        creds = None
        
        # Create credentials from refresh token
        creds = Credentials(
            token=None,
            refresh_token=GOOGLE_REFRESH_TOKEN,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=GOOGLE_CLIENT_ID,
            client_secret=GOOGLE_CLIENT_SECRET,
            scopes=self.SCOPES
        )
        
        # Refresh token if needed
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        
        # Build service
        service = build('calendar', 'v3', credentials=creds)
        return service
    
    def _validate_clinic_hours(self, date: datetime, time: datetime.time) -> Tuple[bool, Optional[str]]:
        """
        Validate if the requested time is within clinic hours.
        
        Args:
            date: Appointment date
            time: Appointment time
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        weekday = date.weekday()
        
        # Check if clinic is closed on this day
        if CLINIC_HOURS[weekday] is None:
            return False, "The clinic is closed on weekends. Please choose a weekday."
        
        # Get clinic hours for this day
        open_hour, close_hour = CLINIC_HOURS[weekday]
        
        # Check if time is within clinic hours
        if time.hour < open_hour or time.hour >= close_hour:
            return False, f"The clinic is open Monday to Friday from 9:00 AM to 5:00 PM."
        
        # Check if appointment would end after clinic closes
        appointment_end = datetime.combine(date, time) + timedelta(minutes=APPOINTMENT_DURATION_MINUTES)
        if appointment_end.hour >= close_hour and appointment_end.minute > 0:
            return False, f"The appointment would extend beyond clinic hours. Latest available time is {close_hour - 1}:30 PM."
        
        return True, None
    
    def _is_past_date(self, date: datetime, time: datetime.time) -> bool:
        """
        Check if the requested date/time is in the past.
        
        Args:
            date: Appointment date
            time: Appointment time
            
        Returns:
            True if date/time is in the past
        """
        appointment_datetime = datetime.combine(date, time)
        appointment_datetime = self.timezone.localize(appointment_datetime)
        now = datetime.now(self.timezone)
        return appointment_datetime < now
    
    def check_availability(
        self, 
        date: str, 
        time: str, 
        doctor: str
    ) -> Tuple[bool, Optional[List[str]]]:
        """
        Check if a time slot is available and return available alternatives if not.
        
        Args:
            date: Appointment date (YYYY-MM-DD format)
            time: Appointment time (HH:MM format)
            doctor: Doctor name
            
        Returns:
            Tuple of (is_available, alternative_times)
        """
        try:
            # Parse date and time
            appointment_date = datetime.strptime(date, "%Y-%m-%d").date()
            appointment_time = datetime.strptime(time, "%H:%M").time()
            appointment_datetime = datetime.combine(appointment_date, appointment_time)
            appointment_datetime = self.timezone.localize(appointment_datetime)
            
            # Check if past date
            if self._is_past_date(appointment_date, appointment_time):
                return False, None
            
            # Validate clinic hours
            is_valid, error_msg = self._validate_clinic_hours(appointment_date, appointment_time)
            if not is_valid:
                return False, None
            
            # Check range: ±AVAILABILITY_RANGE_MINUTES
            range_start = appointment_datetime - timedelta(minutes=AVAILABILITY_RANGE_MINUTES)
            range_end = appointment_datetime + timedelta(minutes=AVAILABILITY_RANGE_MINUTES + APPOINTMENT_DURATION_MINUTES)
            
            # Query calendar for existing events
            events_result = self.service.events().list(
                calendarId=self.calendar_id,
                timeMin=range_start.isoformat(),
                timeMax=range_end.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            # Check if requested time conflicts
            requested_end = appointment_datetime + timedelta(minutes=APPOINTMENT_DURATION_MINUTES)
            
            for event in events:
                event_start = datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
                event_end = datetime.fromisoformat(event['end']['dateTime'].replace('Z', '+00:00'))
                
                # Convert to clinic timezone
                event_start = event_start.astimezone(self.timezone)
                event_end = event_end.astimezone(self.timezone)
                
                # Check for overlap
                if (appointment_datetime < event_end and requested_end > event_start):
                    # Conflict found, find alternatives
                    alternatives = self._find_alternative_times(appointment_date, appointment_time)
                    return False, alternatives
            
            # Time slot is available
            return True, None
            
        except Exception as e:
            print(f"Error checking availability: {e}")
            return False, None
    
    def _find_alternative_times(self, date: datetime.date, time: datetime.time) -> List[str]:
        """
        Find alternative available times within ±30 minutes.
        
        Args:
            date: Appointment date
            time: Requested time
            
        Returns:
            List of available time strings
        """
        alternatives = []
        base_datetime = datetime.combine(date, time)
        base_datetime = self.timezone.localize(base_datetime)
        
        # Check times in 15-minute increments within ±30 minutes
        for offset_minutes in range(-30, 35, 15):
            if offset_minutes == 0:
                continue  # Skip the requested time (already checked)
            
            check_datetime = base_datetime + timedelta(minutes=offset_minutes)
            check_date = check_datetime.date()
            check_time = check_datetime.time()
            
            # Validate clinic hours
            is_valid, _ = self._validate_clinic_hours(check_date, check_time)
            if not is_valid:
                continue
            
            # Check if this time slot is free
            range_start = check_datetime - timedelta(minutes=AVAILABILITY_RANGE_MINUTES)
            range_end = check_datetime + timedelta(minutes=AVAILABILITY_RANGE_MINUTES + APPOINTMENT_DURATION_MINUTES)
            
            try:
                events_result = self.service.events().list(
                    calendarId=self.calendar_id,
                    timeMin=range_start.isoformat(),
                    timeMax=range_end.isoformat(),
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()
                
                events = events_result.get('items', [])
                
                # Check for conflicts
                check_end = check_datetime + timedelta(minutes=APPOINTMENT_DURATION_MINUTES)
                has_conflict = False
                
                for event in events:
                    event_start = datetime.fromisoformat(event['start']['dateTime'].replace('Z', '+00:00'))
                    event_end = datetime.fromisoformat(event['end']['dateTime'].replace('Z', '+00:00'))
                    event_start = event_start.astimezone(self.timezone)
                    event_end = event_end.astimezone(self.timezone)
                    
                    if (check_datetime < event_end and check_end > event_start):
                        has_conflict = True
                        break
                
                if not has_conflict:
                    # Format time for display
                    time_str = check_datetime.strftime("%I:%M %p")
                    alternatives.append(time_str)
                    
                    if len(alternatives) >= 3:  # Limit to 3 alternatives
                        break
                        
            except Exception:
                continue
        
        return alternatives
    
    def create_appointment(self, appointment_data: Dict) -> Dict:
        """
        Create an appointment in Google Calendar.
        
        Args:
            appointment_data: Dictionary containing appointment details
                - first_name: str
                - last_name: str
                - doctor: str
                - date: str (YYYY-MM-DD)
                - time: str (HH:MM)
                - phone: str
                - email: str
        
        Returns:
            Dictionary with status and appointment details
        """
        try:
            # Parse date and time
            appointment_date = datetime.strptime(appointment_data['date'], "%Y-%m-%d").date()
            appointment_time = datetime.strptime(appointment_data['time'], "%H:%M").time()
            appointment_datetime = datetime.combine(appointment_date, appointment_time)
            appointment_datetime = self.timezone.localize(appointment_datetime)
            
            # Calculate end time
            end_datetime = appointment_datetime + timedelta(minutes=APPOINTMENT_DURATION_MINUTES)
            
            # Create event title
            title = f"Appointment: {appointment_data['first_name']} {appointment_data['last_name']} with {appointment_data['doctor']}"
            
            # Create calendar event
            event = {
                'summary': title,
                'start': {
                    'dateTime': appointment_datetime.isoformat(),
                    'timeZone': CLINIC_TIMEZONE,
                },
                'end': {
                    'dateTime': end_datetime.isoformat(),
                    'timeZone': CLINIC_TIMEZONE,
                },
            }
            
            # Insert event
            created_event = self.service.events().insert(
                calendarId=self.calendar_id,
                body=event
            ).execute()
            
            return {
                'status': 'success',
                'event_id': created_event.get('id'),
                'title': title,
                'date': appointment_date.strftime("%B %d, %Y"),
                'time': appointment_datetime.strftime("%I:%M %p"),
                'doctor': appointment_data['doctor']
            }
            
        except HttpError as e:
            print(f"Error creating calendar event: {e}")
            return {
                'status': 'error',
                'message': 'Failed to create appointment in calendar'
            }
        except Exception as e:
            print(f"Unexpected error: {e}")
            return {
                'status': 'error',
                'message': 'An unexpected error occurred'
            }


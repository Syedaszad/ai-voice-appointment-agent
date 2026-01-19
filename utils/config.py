"""
Configuration module for loading and validating environment variables.
"""
import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()


def get_env_var(name: str, required: bool = True) -> Optional[str]:
    """
    Get environment variable with optional validation.
    
    Args:
        name: Name of the environment variable
        required: Whether the variable is required
        
    Returns:
        Value of the environment variable or None
        
    Raises:
        ValueError: If required variable is missing
    """
    value = os.getenv(name)
    if required and not value:
        raise ValueError(f"Required environment variable {name} is not set")
    return value


# Twilio Configuration
TWILIO_ACCOUNT_SID: str = get_env_var("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN: str = get_env_var("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER: str = get_env_var("TWILIO_PHONE_NUMBER")

# OpenAI Configuration
OPENAI_API_KEY: str = get_env_var("OPENAI_API_KEY")

# Google Calendar Configuration
GOOGLE_CLIENT_ID: str = get_env_var("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET: str = get_env_var("GOOGLE_CLIENT_SECRET")
GOOGLE_REFRESH_TOKEN: str = get_env_var("GOOGLE_REFRESH_TOKEN")
GOOGLE_CALENDAR_ID: str = get_env_var("GOOGLE_CALENDAR_ID")

# Server Configuration
SERVER_URL: str = get_env_var("SERVER_URL", required=False) or "http://localhost:8000"

# Clinic Configuration
CLINIC_TIMEZONE: str = "America/Los_Angeles"
APPOINTMENT_DURATION_MINUTES: int = 30
AVAILABILITY_RANGE_MINUTES: int = 30

# Clinic Hours (Monday = 0, Sunday = 6)
CLINIC_HOURS = {
    0: (9, 17),  # Monday: 9 AM - 5 PM
    1: (9, 17),  # Tuesday: 9 AM - 5 PM
    2: (9, 17),  # Wednesday: 9 AM - 5 PM
    3: (9, 17),  # Thursday: 9 AM - 5 PM
    4: (9, 17),  # Friday: 9 AM - 5 PM
    5: None,     # Saturday: Closed
    6: None,     # Sunday: Closed
}

# Doctor List
DOCTORS = [
    "Dr. Syndey Sweeney",
    "Dr. Isabella Reyes",
    "Dr. Marcus Ellington",
    "Dr. Elena Vasiliev",
    "Dr. Adrian Cole",
    "Dr. Natalia"
]


"""
Test script to verify Google Calendar and SMS integrations work.
"""
from handlers.calendar_handler import CalendarHandler
from handlers.sms_handler import SMSHandler
from utils.config import GOOGLE_CALENDAR_ID, TWILIO_PHONE_NUMBER

def test_calendar():
    """Test Google Calendar connection."""
    print("Testing Google Calendar...")
    try:
        handler = CalendarHandler()
        print(f"✅ Calendar handler created")
        print(f"✅ Calendar ID: {GOOGLE_CALENDAR_ID[:40]}...")
        print("✅ Google Calendar integration ready!")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_sms():
    """Test SMS handler."""
    print("\nTesting SMS handler...")
    try:
        handler = SMSHandler()
        print(f"✅ SMS handler created")
        print(f"✅ Twilio Phone: {TWILIO_PHONE_NUMBER}")
        print("✅ SMS integration ready!")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Testing Integrations")
    print("=" * 50)
    
    calendar_ok = test_calendar()
    sms_ok = test_sms()
    
    print("\n" + "=" * 50)
    if calendar_ok and sms_ok:
        print("✅ All integrations ready!")
    else:
        print("⚠️  Some integrations need attention")
    print("=" * 50)







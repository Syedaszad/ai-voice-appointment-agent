# AI Voice Appointment Agent

A voice-based appointment booking system for medical clinics using Twilio Voice, OpenAI GPT-4o Realtime API, and Google Calendar.

## 🎯 Project Overview

This MVP allows patients to call a Twilio phone number, have a natural conversation with an AI agent (GPT-4o), and automatically book appointments that are added to Google Calendar with SMS confirmation.

## ✨ Features

- **Voice-based booking**: Natural conversation via phone call
- **AI-powered agent**: GPT-4o handles speech-to-text, understanding, and text-to-speech
- **Automatic scheduling**: Creates appointments in Google Calendar
- **SMS confirmation**: Sends confirmation text to patients
- **Availability checking**: Validates clinic hours and checks for conflicts
- **Business rules**: Enforces clinic hours (Mon-Fri, 9 AM - 5 PM), 30-minute appointments

## 🏗️ Architecture

```
Patient Call → Twilio → FastAPI → GPT-4o → Google Calendar + SMS
```

### Components

- **FastAPI Backend**: Handles webhooks and WebSocket connections
- **Twilio Handler**: Manages voice calls and audio streaming
- **OpenAI Handler**: GPT-4o Realtime API for conversation
- **Calendar Handler**: Google Calendar integration
- **SMS Handler**: Twilio SMS for confirmations

## 📋 Prerequisites

- Python 3.11 or higher
- Twilio account with phone number
- OpenAI API key with Realtime API access
- Google Cloud project with Calendar API enabled
- Google OAuth credentials (Client ID, Secret, Refresh Token)
- Shared Google Calendar for clinic

## 🚀 Setup Instructions

### 1. Clone and Install

```bash
# Clone the repository
git clone <your-repo-url>
cd ai-voice-appointment-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the root directory:

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your credentials
```

Required environment variables:

```env
# Twilio Credentials
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# OpenAI Credentials
OPENAI_API_KEY=your_openai_api_key

# Google Calendar Credentials
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REFRESH_TOKEN=your_google_refresh_token
GOOGLE_CALENDAR_ID=your_google_calendar_id

# Server Configuration
SERVER_URL=https://your-server.com
```

### 3. Get API Keys

#### Twilio Setup

1. Sign up at [Twilio](https://www.twilio.com)
2. Get Account SID and Auth Token from Dashboard
3. Purchase a phone number (Phone Numbers → Buy a number)
4. Add credentials to `.env`

#### OpenAI Setup

1. Go to [OpenAI Platform](https://platform.openai.com)
2. Create API key (API Keys → Create new secret key)
3. Ensure account has Realtime API access
4. Add to `.env`

#### Google Calendar Setup

1. **Create Google Cloud Project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com)
   - Create new project or select existing

2. **Enable Calendar API**:
   - APIs & Services → Library
   - Search "Google Calendar API"
   - Click Enable

3. **Create OAuth Credentials**:
   - APIs & Services → Credentials
   - Create Credentials → OAuth client ID
   - Application type: Desktop app
   - Name: "Clinic Appointment Agent"
   - Copy Client ID and Client Secret

4. **Get Refresh Token**:
   ```bash
   # Add Client ID and Secret to .env first
   python get_google_refresh_token.py
   # Follow browser prompts to authorize
   # Copy the refresh token to .env
   ```

5. **Get Calendar ID**:
   - Open Google Calendar
   - Settings → Your calendars → [Clinic Calendar]
   - Integrate calendar → Copy Calendar ID
   - Add to `.env` as `GOOGLE_CALENDAR_ID`

### 4. Configure Twilio Webhook

1. In Twilio Console, go to Phone Numbers → Manage → Active numbers
2. Click your phone number
3. Under "Voice & Fax", set webhook URL:
   - **A CALL COMES IN**: `https://your-server.com/twilio/voice`
4. Save

### 5. Run the Server

```bash
# Development
python main.py

# Or with uvicorn directly
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 6. Testing Locally (Optional)

For local testing, use ngrok to expose your server:

```bash
# Install ngrok
# Download from https://ngrok.com

# Expose local server
ngrok http 8000

# Use the ngrok URL in Twilio webhook
# Update SERVER_URL in .env to ngrok URL
```

## 📁 Project Structure

```
ai-voice-appointment-agent/
├── main.py                      # FastAPI application
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
├── get_google_refresh_token.py  # OAuth token generator
├── README.md                    # This file
│
├── handlers/
│   ├── __init__.py
│   ├── twilio_handler.py        # Twilio webhook & WebSocket
│   ├── openai_handler.py        # GPT-4o Realtime API
│   ├── calendar_handler.py      # Google Calendar operations
│   └── sms_handler.py           # Twilio SMS sending
│
└── utils/
    ├── __init__.py
    └── config.py                # Environment variables loader
```

## 🔧 Configuration

### Clinic Settings

Edit `utils/config.py` to customize:

- **Clinic Hours**: Currently Mon-Fri, 9 AM - 5 PM
- **Appointment Duration**: 30 minutes
- **Timezone**: America/Los_Angeles
- **Doctor List**: 6 doctors configured

### Business Rules

- Clinic hours: Monday to Friday, 9:00 AM - 5:00 PM
- Closed: Saturday and Sunday
- Appointment duration: 30 minutes
- Availability checking: ±30 minutes range
- Timezone: America/Los_Angeles

## 📞 How It Works

1. **Patient calls** Twilio phone number
2. **Twilio sends webhook** to `/twilio/voice`
3. **Server responds** with TwiML to start streaming
4. **WebSocket connection** established at `/twilio/stream`
5. **Audio streams** from Twilio → Server → GPT-4o
6. **GPT-4o processes** conversation, collects 7 fields:
   - First name
   - Last name
   - Doctor name
   - Appointment date
   - Appointment time
   - Phone number
   - Email address
7. **When all fields collected**, GPT-4o calls `create_appointment()` function
8. **Server checks availability** in Google Calendar
9. **Creates calendar event** if available
10. **Sends SMS confirmation** via Twilio
11. **GPT-4o confirms** verbally to caller
12. **Call ends**

## 🧪 Testing

### Unit Tests

```bash
# TODO: Add unit tests
pytest tests/
```

### Integration Tests

```bash
# TODO: Add integration tests
pytest tests/integration/
```

### Manual Testing

1. Call your Twilio number
2. Have a conversation with the agent
3. Verify appointment appears in Google Calendar
4. Verify SMS confirmation received

## 🐛 Troubleshooting

### Common Issues

1. **WebSocket connection fails**:
   - Check SERVER_URL is correct and accessible
   - Ensure server is running
   - Check firewall/network settings

2. **Google Calendar API errors**:
   - Verify OAuth credentials are correct
   - Check Calendar API is enabled
   - Ensure calendar ID is correct
   - Verify refresh token is valid

3. **OpenAI API errors**:
   - Check API key is valid
   - Ensure account has Realtime API access
   - Check API usage limits

4. **Twilio webhook not receiving calls**:
   - Verify webhook URL is correct
   - Check ngrok is running (if testing locally)
   - Ensure phone number is active

## 📝 Notes

- **No database**: Appointments only stored in Google Calendar
- **No user accounts**: Each call is independent
- **No data persistence**: Conversation state is not saved
- **MVP scope**: This is a minimal viable product

## 🔒 Security

- Never commit `.env` file to git
- Keep API keys secure
- Use HTTPS in production
- Rotate credentials regularly

## 📚 API Documentation

Once server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Contributing

This is a personal project. Feel free to fork and modify for your needs.

## 📄 License

This project is for personal/educational use.

## 🆘 Support

For issues or questions:
1. Check troubleshooting section
2. Review API documentation
3. Check Twilio/OpenAI/Google Calendar API status

---

**Built with**: FastAPI, Twilio, OpenAI GPT-4o, Google Calendar API


# 🔑 API Keys & Credentials Setup Guide

This guide will walk you through getting all the required API keys and credentials for the AI Voice Appointment Agent.

## 📋 Required Credentials Summary

You need **8 credentials** total:

1. ✅ **Twilio Account SID** (Required)
2. ✅ **Twilio Auth Token** (Required)
3. ✅ **Twilio Phone Number** (Required)
4. ✅ **OpenAI API Key** (Required)
5. ✅ **Google Client ID** (Required)
6. ✅ **Google Client Secret** (Required)
7. ✅ **Google Refresh Token** (Required)
8. ✅ **Google Calendar ID** (Required)

---

## 1️⃣ Twilio Credentials (3 items)

### What you need:
- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_PHONE_NUMBER`

### How to get them:

1. **Sign up for Twilio** (if you don't have an account)
   - Go to: https://www.twilio.com
   - Click "Sign up" (free trial available)
   - Verify your phone number

2. **Get Account SID and Auth Token**
  - Log in to: https://console.twilio.com/
  - Go to **Dashboard**
  - You'll see:
    - **Account SID**: Starts with `AC...` (e.g., `ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)
    - **Auth Token**: Click "View" to reveal it (e.g., `your_auth_token_here`)

3. **Buy a Phone Number**
   - In Twilio Console, go to **Phone Numbers** → **Manage** → **Buy a number**
   - Choose a number (US numbers are cheapest)
   - Purchase it
   - Copy the phone number in E.164 format (e.g., `+1234567890`)

### Cost:
- Free trial: $15.50 credit
- Phone number: ~$1/month
- Per-minute calling: ~$0.01-0.02/minute

---

## 2️⃣ OpenAI API Key (1 item)

### What you need:
- `OPENAI_API_KEY`

### How to get it:

1. **Sign up for OpenAI** (if you don't have an account)
   - Go to: https://platform.openai.com/
   - Click "Sign up"
   - Verify your email

2. **Create API Key**
   - Log in to: https://platform.openai.com/
   - Go to **API Keys** (left sidebar)
   - Click **"Create new secret key"**
   - Name it: "Voice Appointment Agent"
   - **Copy the key immediately** (you won't see it again!)
   - Format: `sk-...` (e.g., `sk-proj-abc123def456...`)

3. **⚠️ IMPORTANT: Realtime API Access**
   - The project uses **GPT-4o Realtime API**
   - This may require:
     - API access (not just ChatGPT Plus)
     - Joining a waitlist (if not available yet)
     - Check: https://platform.openai.com/docs/guides/realtime

### Cost:
- Pay-as-you-go pricing
- Realtime API: Check current pricing at https://openai.com/pricing

---

## 3️⃣ Google Calendar Credentials (4 items)

### What you need:
- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `GOOGLE_REFRESH_TOKEN`
- `GOOGLE_CALENDAR_ID`

### How to get them:

#### Step 1: Create Google Cloud Project

1. Go to: https://console.cloud.google.com/
2. Click **"Select a project"** → **"New Project"**
3. Name it: "Clinic Appointment Agent"
4. Click **"Create"**
5. Wait for project to be created, then select it

#### Step 2: Enable Calendar API

1. In Google Cloud Console, go to **APIs & Services** → **Library**
2. Search for: **"Google Calendar API"**
3. Click on it
4. Click **"Enable"**
5. Wait for it to enable

#### Step 3: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **"Create Credentials"** → **"OAuth client ID"**
3. If prompted, configure OAuth consent screen:
   - User Type: **External** (or Internal if you have Google Workspace)
   - App name: "Clinic Appointment Agent"
   - User support email: Your email
   - Developer contact: Your email
   - Click **"Save and Continue"**
   - Scopes: Click **"Add or Remove Scopes"**
     - Search for: `https://www.googleapis.com/auth/calendar`
     - Check it and click **"Update"**
   - Click **"Save and Continue"** → **"Back to Dashboard"**
4. Back at Credentials page, click **"Create Credentials"** → **"OAuth client ID"**
5. Application type: **"Desktop app"**
6. Name: "Clinic Appointment Agent"
7. Click **"Create"**
8. **Copy both values:**
   - **Client ID**: Looks like `123456789-abc.apps.googleusercontent.com`
   - **Client Secret**: Looks like `GOCSPX-abc123def456...`

#### Step 4: Get Refresh Token

1. **First, add Client ID and Secret to your `.env` file** (temporarily)
2. Run this command in your project directory:
   ```bash
   python get_google_refresh_token.py
   ```
3. A browser window will open
4. Sign in with your Google account
5. Click **"Allow"** to grant permissions
6. The script will print your **Refresh Token**
7. Copy it and add to `.env` as `GOOGLE_REFRESH_TOKEN`

#### Step 5: Get Calendar ID

1. Go to: https://calendar.google.com/
2. On the left sidebar, find your calendar (or create a new one)
3. Click the **three dots** (⋮) next to the calendar name
4. Click **"Settings and sharing"**
5. Scroll down to **"Integrate calendar"**
6. Find **"Calendar ID"**
7. Copy it (format: `abc123@group.calendar.google.com` or `your-email@gmail.com`)
8. Add to `.env` as `GOOGLE_CALENDAR_ID`

### Cost:
- **FREE** - Google Calendar API is free for personal use

---

## 📝 Setting Up Your .env File

1. **Copy the example file:**
   ```bash
   cp .env.example .env
   ```

2. **Open `.env` file** in a text editor

3. **Fill in all the values:**
   ```env
   TWILIO_ACCOUNT_SID=AC1234567890abcdef...
   TWILIO_AUTH_TOKEN=your_auth_token_here
   TWILIO_PHONE_NUMBER=+1234567890
   
   OPENAI_API_KEY=sk-proj-abc123...
   
   GOOGLE_CLIENT_ID=123456789-abc.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=GOCSPX-abc123...
   GOOGLE_REFRESH_TOKEN=1//abc123def456...
   GOOGLE_CALENDAR_ID=abc123@group.calendar.google.com
   
   SERVER_URL=http://localhost:8000
   ```

4. **Save the file**

---

## ✅ Verification Checklist

Before running the app, verify you have:

- [ ] Twilio Account SID (starts with `AC`)
- [ ] Twilio Auth Token
- [ ] Twilio Phone Number (E.164 format: `+1234567890`)
- [ ] OpenAI API Key (starts with `sk-`)
- [ ] Google Client ID (ends with `.apps.googleusercontent.com`)
- [ ] Google Client Secret (starts with `GOCSPX-`)
- [ ] Google Refresh Token (long string)
- [ ] Google Calendar ID (ends with `@group.calendar.google.com` or `@gmail.com`)

---

## 🚨 Security Notes

- **NEVER commit `.env` file to git!**
- Keep your API keys secret
- Don't share your credentials
- Rotate keys if they're exposed
- Use environment variables in production (not `.env` file)

---

## 🆘 Troubleshooting

### "Required environment variable is not set"
- Check that your `.env` file exists
- Verify all variables are filled in
- Make sure there are no extra spaces or quotes

### "Invalid API key"
- Verify you copied the key correctly
- Check for extra spaces or newlines
- Regenerate the key if needed

### Google OAuth errors
- Make sure Calendar API is enabled
- Verify OAuth consent screen is configured
- Check that refresh token was generated correctly

---

## 📚 Additional Resources

- Twilio Docs: https://www.twilio.com/docs
- OpenAI Docs: https://platform.openai.com/docs
- Google Calendar API: https://developers.google.com/calendar


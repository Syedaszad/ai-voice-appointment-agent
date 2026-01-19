"""
Script to generate Google OAuth Refresh Token.
Run this once to get your refresh token, then add it to .env file.

You can use this script in 3 ways:
1. Put your credentials JSON file path as argument: python get_google_refresh_token.py path/to/credentials.json
2. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env file
3. Enter them when prompted
"""
import os
import sys
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes needed for Google Calendar
SCOPES = ['https://www.googleapis.com/auth/calendar']

# Try to load from JSON file first (if provided as argument)
CLIENT_ID = None
CLIENT_SECRET = None
client_config = None

if len(sys.argv) > 1:
    # Load from JSON file
    json_path = sys.argv[1]
    try:
        with open(json_path, 'r') as f:
            client_config = json.load(f)
            if 'installed' in client_config:
                CLIENT_ID = client_config['installed']['client_id']
                CLIENT_SECRET = client_config['installed']['client_secret']
                print(f"✅ Loaded credentials from: {json_path}")
    except FileNotFoundError:
        print(f"❌ File not found: {json_path}")
    except Exception as e:
        print(f"❌ Error reading JSON file: {e}")

# If not loaded from JSON, try environment variables
if not CLIENT_ID or not CLIENT_SECRET:
    CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')

# If still not found, prompt user
if not CLIENT_ID or not CLIENT_SECRET:
    print("\n📝 Please provide your Google OAuth credentials:")
    print("   Option 1: Run with JSON file: python get_google_refresh_token.py path/to/credentials.json")
    print("   Option 2: Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env file")
    print("   Option 3: Enter them below\n")
    CLIENT_ID = input("Google Client ID: ").strip()
    CLIENT_SECRET = input("Google Client Secret: ").strip()

def get_refresh_token():
    """Generate and print refresh token."""
    # Use client_config if loaded from JSON, otherwise build it
    if client_config and 'installed' in client_config:
        config = client_config
    else:
        config = {
            "installed": {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "redirect_uris": ["http://localhost"]
            }
        }
    
    # Create OAuth flow
    flow = InstalledAppFlow.from_client_config(config, SCOPES)
    
    # Run OAuth flow
    creds = flow.run_local_server(port=0)
    
    # Print refresh token
    print("\n" + "="*50)
    print("SUCCESS! Your refresh token:")
    print("="*50)
    print(creds.refresh_token)
    print("="*50)
    print("\nAdd this to your .env file as:")
    print(f"GOOGLE_REFRESH_TOKEN={creds.refresh_token}")
    print("\n" + "="*50)

if __name__ == "__main__":
    get_refresh_token()


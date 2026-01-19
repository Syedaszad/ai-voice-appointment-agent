# 🔑 Step 4: How to Get Google Refresh Token

This guide explains how to get your Google Refresh Token, which is needed for the app to access Google Calendar.

## 📋 What is a Refresh Token?

A refresh token allows your app to access Google Calendar without asking you to log in every time. You only need to get it **once**.

---

## 🚀 Method 1: Using Your JSON File (EASIEST!)

You already have a Google credentials JSON file! Use this method:

### Steps:

1. **Copy your JSON file to the project folder** (optional, but recommended)
   - Your file is at: `path/to/your/client_secret_XXXXX.apps.googleusercontent.com.json`
   - You can copy it to your project folder for easier access

2. **Run the script with your JSON file:**
   ```bash
   python get_google_refresh_token.py "path/to/your/client_secret_XXXXX.apps.googleusercontent.com.json"
   ```
   
   Or if you copied it to project folder:
   ```bash
   python get_google_refresh_token.py "client_secret_XXXXX.apps.googleusercontent.com.json"
   ```

3. **A browser window will open automatically**
   - Sign in with your Google account
   - Click **"Allow"** or **"Continue"** to grant permissions
   - The browser will show "The authentication flow has completed"

4. **Copy the refresh token**
   - The script will print something like:
     ```
     ==================================================
     SUCCESS! Your refresh token:
     ==================================================
     1//0abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
     ==================================================
     ```
   - **Copy the entire token** (it's a long string)

5. **Add it to your .env file:**
   ```env
   GOOGLE_REFRESH_TOKEN=1//0abc123def456ghi789jkl012mno345pqr678stu901vwx234yz
   ```

---

## 🔧 Method 2: Using .env File

If you prefer to use your .env file:

### Steps:

1. **First, add Client ID and Secret to .env:**
   ```env
   GOOGLE_CLIENT_ID=your_google_client_id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   ```

2. **Run the script:**
   ```bash
   python get_google_refresh_token.py
   ```

3. **Follow steps 3-5 from Method 1** (browser will open, authorize, copy token)

---

## 📝 Method 3: Manual Entry

If you want to enter credentials manually:

1. **Run the script:**
   ```bash
   python get_google_refresh_token.py
   ```

2. **When prompted, enter:**
   - Client ID: `your_client_id.apps.googleusercontent.com`
   - Client Secret: `your_client_secret`

3. **Follow steps 3-5 from Method 1**

---

## ✅ What Happens When You Run It?

1. ✅ Script loads your credentials
2. ✅ Opens a browser window
3. ✅ You sign in to Google
4. ✅ You grant calendar access permissions
5. ✅ Script receives the refresh token
6. ✅ Token is printed to console
7. ✅ You copy it to .env file

---

## 🎯 Quick Start (Recommended)

Since you have the JSON file, just run:

```bash
cd /path/to/your/project
python get_google_refresh_token.py "path/to/your/client_secret_XXXXX.apps.googleusercontent.com.json"
```

Then copy the token it prints and add it to your `.env` file!

---

## ⚠️ Troubleshooting

### "File not found"
- Check the path to your JSON file
- Use quotes around the path if it has spaces

### "Invalid credentials"
- Make sure you copied Client ID and Secret correctly
- Check that Calendar API is enabled in Google Cloud Console

### Browser doesn't open
- Make sure you have a default browser set
- Try running the script again

### "Access denied" in browser
- Make sure you're signing in with the correct Google account
- Check that OAuth consent screen is configured in Google Cloud Console

---

## 🔒 Security Note

- The refresh token is **sensitive** - keep it secret!
- Never commit it to git
- Store it only in your `.env` file (which should be in `.gitignore`)







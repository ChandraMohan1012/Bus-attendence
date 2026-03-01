# Fast2SMS Setup Guide

## 🚀 Quick Setup (5 minutes)

### Step 1: Create Fast2SMS Account

1. Go to: **https://www.fast2sms.com/**
2. Click **"Sign Up"** (top right)
3. Fill in:
   - Name
   - Email
   - Mobile Number (Indian +91)
   - Password
4. Verify your mobile number (OTP will be sent)
5. Login to your account

### Step 2: Get Your API Key

1. After login, go to: **https://www.fast2sms.com/dashboard/dev-api**
2. You'll see your **API Key** (long string)
3. Copy the API key

### Step 3: Update .env File

1. Open: `backend/.env`
2. Find the line: `FAST2SMS_API_KEY=your_api_key_here`
3. Replace `your_api_key_here` with your actual API key
4. Save the file

Example:
```
FAST2SMS_API_KEY=ABC123XYZ789YOUR_ACTUAL_KEY_HERE
```

### Step 4: Restart Backend

Run this command:
```powershell
cd "D:\Smart Bus Attendance-clean\Smart Bus Attendance\backend"
& "D:/Smart Bus Attendance-clean/Smart Bus Attendance/.venv/Scripts/python.exe" app.py
```

## ✅ Benefits of Fast2SMS

- ✅ **FREE**: 50 SMS per day on free plan
- ✅ **No Trial Restrictions**: Works with any Indian mobile number
- ✅ **Fast Delivery**: 2-3 seconds
- ✅ **India-Focused**: Best for +91 numbers
- ✅ **Easy API**: Simple integration

## 📊 Free Plan Limits

- **50 SMS/day** - Perfect for testing
- All Indian mobile numbers supported
- No credit card required
- Sender ID: TXTIND

## 💰 Paid Plans (Optional)

If you need more SMS:
- **Starter**: ₹100 = 1000 SMS
- **Basic**: ₹500 = 6000 SMS
- **Pro**: ₹1000 = 15000 SMS

## 🔧 Testing

After setup, test SMS from admin dashboard:
1. Login as admin
2. Go to "SMS Management"
3. Select student
4. Send test message
5. Check console logs for success

## ⚠️ Important Notes

1. **Phone Format**: System automatically handles +91 prefix
2. **Message Length**: Max 160 characters per SMS
3. **Delivery Time**: 2-5 seconds typically
4. **DND Numbers**: Some numbers may be on DND (Do Not Disturb)

## 🆘 Troubleshooting

**If SMS fails:**
1. Check API key is correct in .env
2. Verify you have remaining SMS balance
3. Check phone number is valid Indian number
4. View backend console for error messages

**Need help?**
- Fast2SMS Support: https://www.fast2sms.com/contact
- Documentation: https://www.fast2sms.com/docs

## 🔄 Switch Back to Simulator (Testing Only)

To use simulator mode (no real SMS):
```
SMS_ENABLED=false
```

or

```
SMS_PROVIDER=simulator
```

---

**Current Configuration:**
- Provider: Fast2SMS
- SMS Enabled: Yes
- API Key: To be added by you

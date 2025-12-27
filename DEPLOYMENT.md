# 🚀 RENDER DEPLOYMENT GUIDE

## Step 1: Push to GitHub

```bash
# Navigate to your project directory
cd c:\pec_agent3

# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: Anomaly Detection Agent"

# Add your GitHub remote
git remote add origin https://github.com/josephsam-hub/pec_agent3.git

# Push to GitHub
git push -u origin main
```

## Step 2: Deploy on Render

1. **Go to Render Dashboard**
   - Visit: https://render.com
   - Sign in with your GitHub account

2. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository: `josephsam-hub/pec_agent3`

3. **Configure Deployment**
   - **Name**: `anomaly-detection-agent`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python api_server.py`
   - **Instance Type**: `Free` (for testing)

4. **Environment Variables**
   - Add: `PORT = 10000`
   - Add: `FLASK_ENV = production`

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes)

## Step 3: Test Your Deployment

Your API will be available at: `https://anomaly-detection-agent-XXXX.onrender.com`

### Test Endpoints:

```bash
# Health Check
curl https://your-app-url.onrender.com/health

# Quick Test
curl https://your-app-url.onrender.com/test

# Analyze Transaction
curl -X POST https://your-app-url.onrender.com/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "TXN-TEST-001",
    "aadhaar": "12345-XXXX-6789",
    "transaction_details": {
      "amount": 5000,
      "timestamp": "2025-12-28T14:30:00Z",
      "withdrawal_location": {
        "latitude": 28.7041,
        "longitude": 77.1025,
        "city": "Delhi",
        "state": "Delhi"
      }
    },
    "beneficiary_profile": {
      "home_location": {
        "latitude": 25.5941,
        "longitude": 85.1376,
        "city": "Patna",
        "state": "Bihar"
      }
    },
    "historical_data": {
      "last_30_days_transactions": [
        {"date": "2025-12-27", "amount": 500, "location": "Patna", "time": "11:30"}
      ]
    }
  }'
```

## Step 4: Monitor Deployment

- Check logs in Render dashboard
- Monitor performance and errors
- Set up alerts if needed

## 🎯 Expected Result

Your Anomaly Detection Agent will be live and accessible via HTTPS with:
- Real-time fraud detection
- REST API endpoints
- Automatic scaling
- SSL certificate
- 99.9% uptime

## 📞 Troubleshooting

If deployment fails:
1. Check build logs in Render dashboard
2. Verify requirements.txt has all dependencies
3. Ensure api_server.py uses PORT environment variable
4. Check for any syntax errors in code

Your agent will be production-ready and accessible worldwide!
# 🚀 Quick Start Guide

## Prerequisites
- Docker & Docker Compose installed
- Groq API key (free at https://console.groq.com)

## 5-Minute Setup

### Step 1: Configure Environment
```bash
cd backend
cp .env.example .env
```

Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=gsk_your_key_here
```

### Step 2: Train ML Model (First Time Only)
```bash
cd experiment
pip install -r requirements.txt
jupyter notebook
```

Open `crypto_experiments.ipynb` and run all cells. This generates the ML model file.

### Step 3: Start Services
```bash
cd ..
docker-compose up --build
```

Wait for all services to start (about 30 seconds).

### Step 4: Access Application
Open browser to: http://localhost:3000

## First Use

1. **Register an account**
   - Click "Register here"
   - Fill in username, email, password
   - Choose role: "User" or "Analyst"

2. **Analyze a token**
   - Enter a token contract address
   - Click "Analyze Token"
   - View risk assessment, scores, and AI explanation

3. **View history**
   - Click "History" in navigation
   - See all your previous analyses

## Example Token Addresses to Test

Since this is a demo system, you can use any Ethereum token address from DexScreener:

- WETH: `0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2`
- USDC: `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48`
- Or find tokens at: https://dexscreener.com/

## API Testing with cURL

### Register
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password2": "TestPass123!",
    "role": "user"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "TestPass123!"
  }'
```

Save the `access` token from the response.

### Analyze Token
```bash
curl -X GET http://localhost:8000/api/analyze/0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Troubleshooting

### "Model not found" error
Run the Jupyter notebook to generate the model file.

### Services won't start
```bash
docker-compose down
docker-compose up --build
```

### Can't connect to backend
Check that all services are running:
```bash
docker-compose ps
```

All services should show "Up" status.

### View logs
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

## Stop Services
```bash
docker-compose down
```

## Need Help?
Check the full README.md for detailed documentation.

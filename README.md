# Plaid Transaction Importer

A simple test application that connects to Plaid to import your last 12 months of transaction history and export it to CSV or JSON.

## Features

- 🏦 Connect your bank account via Plaid Link
- 📊 Fetch transactions from the last 12 months
- 📥 Export transactions to CSV and JSON formats
- 🧪 Use Plaid's sandbox environment for safe testing

## Prerequisites

Before you start, you'll need:

1. **Plaid Account**: Sign up at [https://dashboard.plaid.com/signup](https://dashboard.plaid.com/signup)
2. **Python 3.8+**: Install from [https://www.python.org](https://www.python.org)
3. **API Keys**: After creating a Plaid account:
   - Navigate to **Team Settings → Keys** in the Plaid dashboard
   - Copy your **Client ID** and **Sandbox Secret**

## Setup

### 1. Clone or download this repository

```bash
cd openbankingtest
```

### 2. Create a Python virtual environment

```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then edit `.env` and add your Plaid credentials:

```
PLAID_CLIENT_ID=your_client_id_here
PLAID_SECRET=your_sandbox_secret_here
PLAID_ENV=sandbox
```

### 5. Run the application

```bash
uvicorn main:app --reload
```

The app will start at `http://localhost:8000`

## Usage

### In the browser:

1. Open [http://localhost:8000](http://localhost:8000)
2. Click **"Connect Bank Account"**
3. Plaid Link will open in a modal
4. In **Sandbox mode**, use these test credentials:
   - Username: `user_good`
   - Password: `pass_good`
   - Select **"First Platypus Bank"** (or any test institution)
5. Complete the link flow
6. Once connected, click **"Download as CSV"** or **"Download as JSON"**
7. The transaction file will be saved to your downloads folder

### Programmatically:

You can also interact with the API endpoints directly:

```bash
# Create a link token
curl -X POST http://localhost:8000/api/create-link-token

# Get transactions as JSON
curl http://localhost:8000/api/transactions

# Download CSV
curl http://localhost:8000/api/export/csv > transactions.csv

# Download JSON
curl http://localhost:8000/api/export/json > transactions.json
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main UI page |
| `/api/create-link-token` | POST | Create a Plaid Link token |
| `/api/exchange-token` | POST | Exchange public token for access token |
| `/api/transactions` | GET | Fetch all transactions (last 12 months) |
| `/api/export/csv` | GET | Download transactions as CSV |
| `/api/export/json` | GET | Download transactions as JSON |
| `/health` | GET | Health check |

## Project Structure

```
openbankingtest/
├── main.py                      # FastAPI application
├── plaid_client.py             # Plaid API client setup
├── routers/
│   ├── link.py                 # Link token & exchange endpoints
│   └── transactions.py         # Transaction fetch & export endpoints
├── templates/
│   └── index.html              # Web UI with Plaid Link
├── exports/                    # Generated CSV/JSON files (gitignored)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## Sandbox Testing

The Plaid sandbox environment provides:

- **Test credentials**: `user_good` / `pass_good`
- **Test institutions**: Multiple fake banks (First Platypus Bank, etc.)
- **Sample data**: Pre-populated transactions (typically 12+ months of history)
- **No real data**: All test data is synthetic and safe to use

For more info on Plaid sandbox testing, see: [Plaid Sandbox Documentation](https://plaid.com/docs/sandbox/)

## Switching to Production

To use real bank connections (not recommended for testing):

1. Upgrade your Plaid account to production
2. Update `.env`:
   ```
   PLAID_ENV=production
   PLAID_SECRET=your_production_secret_here
   ```
3. Users will be able to connect real bank accounts

⚠️ **Warning**: Only use production keys if you have explicit authorization and understand the security implications.

## Troubleshooting

### "No access token found" error

Make sure you've completed the Plaid Link flow by clicking "Connect Bank Account" first.

### "Failed to create link token"

- Check your `PLAID_CLIENT_ID` and `PLAID_SECRET` are correct
- Make sure `PLAID_ENV=sandbox` is set
- Verify your Plaid account has the Transactions API enabled

### Transactions not appearing

The sandbox may take a few seconds to return transactions. Try refreshing the page.

## License

This project is for testing and learning purposes.

## References

- [Plaid API Documentation](https://plaid.com/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Plaid Python SDK](https://github.com/plaid/plaid-python)

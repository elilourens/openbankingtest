import os
import logging
import plaid
from plaid import ApiClient, Configuration
from plaid.api import plaid_api

logger = logging.getLogger(__name__)

# Load environment variables
plaid_client_id = os.getenv("PLAID_CLIENT_ID")
plaid_secret = os.getenv("PLAID_SECRET")
plaid_env = os.getenv("PLAID_ENV", "sandbox")

# Validate that credentials are loaded
if not plaid_client_id or not plaid_secret:
    logger.warning(f"⚠️  Plaid credentials not found. Client ID: {bool(plaid_client_id)}, Secret: {bool(plaid_secret)}")
else:
    logger.info(f"✓ Plaid credentials loaded. Environment: {plaid_env}")

# Map environment string to Plaid environment
if plaid_env == "production":
    plaid_host = plaid.Environment.Production
else:
    plaid_host = plaid.Environment.Sandbox

# Configure Plaid API client
configuration = Configuration(
    host=plaid_host,
    api_key={
        "clientId": plaid_client_id,
        "secret": plaid_secret,
    },
)

api_client = ApiClient(configuration)
plaid_api_client = plaid_api.PlaidApi(api_client)

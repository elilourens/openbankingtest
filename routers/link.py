import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.item_public_token_exchange_request import ItemPublicTokenExchangeRequest
from plaid.model.products import Products
from plaid.model.country_code import CountryCode
from plaid_client import plaid_api_client

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory storage of access tokens (for a single-user test app)
access_tokens = {}


class LinkTokenResponse(BaseModel):
    link_token: str


class ExchangeTokenRequest(BaseModel):
    public_token: str


class ExchangeTokenResponse(BaseModel):
    success: bool


@router.post("/create-link-token", response_model=LinkTokenResponse)
async def create_link_token():
    """
    Create a Plaid Link token to initiate the bank connection flow.
    """
    try:
        request = LinkTokenCreateRequest(
            user=LinkTokenCreateRequestUser(
                client_user_id="test-user-1"
            ),
            products=[Products("transactions")],
            country_codes=[CountryCode("GB")],
            language="en",
            client_name="Plaid Transaction Importer",
        )
        response = plaid_api_client.link_token_create(request)
        return LinkTokenResponse(link_token=response.link_token)
    except Exception as e:
        logger.error(f"Plaid Link Token Error: {type(e).__name__}: {str(e)}", exc_info=True)
        error_msg = str(e)
        if "unauthorized" in error_msg.lower() or "invalid" in error_msg.lower():
            raise HTTPException(
                status_code=400,
                detail="Invalid Plaid credentials. Check your PLAID_CLIENT_ID and PLAID_SECRET in .env"
            )
        raise HTTPException(status_code=400, detail=f"Failed to create link token: {error_msg}")


@router.post("/exchange-token", response_model=ExchangeTokenResponse)
async def exchange_token(request: ExchangeTokenRequest):
    """
    Exchange the public token from Plaid Link for an access token.
    """
    try:
        exchange_request = ItemPublicTokenExchangeRequest(
            public_token=request.public_token
        )
        response = plaid_api_client.item_public_token_exchange(exchange_request)

        # Store the access token in memory (keyed by user ID for multi-user scenarios)
        access_tokens["test-user-1"] = response.access_token

        return ExchangeTokenResponse(success=True)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to exchange token: {str(e)}")

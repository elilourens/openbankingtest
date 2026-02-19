import csv
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from plaid.model.transactions_get_request import TransactionsGetRequest
from plaid.model.transactions_get_request_options import TransactionsGetRequestOptions
from plaid_client import plaid_api_client
from routers.link import access_tokens

logger = logging.getLogger(__name__)
router = APIRouter()

EXPORTS_DIR = Path("exports")


def get_access_token():
    """Retrieve the access token from memory."""
    access_token = access_tokens.get("test-user-1")
    if not access_token:
        raise HTTPException(
            status_code=400,
            detail="No access token found. Please connect a bank account first."
        )
    return access_token


def fetch_transactions(access_token: str) -> list:
    """
    Fetch all transactions from the last 12 months.
    Handles pagination since Plaid returns max 500 per request.
    """
    transactions_list = []
    today = datetime.now().date()
    start_date = today - timedelta(days=365)

    offset = 0
    while True:
        try:
            options = TransactionsGetRequestOptions(
                offset=offset,
                count=500,
            )
            request = TransactionsGetRequest(
                access_token=access_token,
                start_date=start_date,
                end_date=today,
                options=options,
            )
            response = plaid_api_client.transactions_get(request)
            transactions_list.extend(response.transactions)

            # Check if there are more transactions to fetch
            if len(response.transactions) < 500:
                break
            offset += 500
        except Exception as e:
            logger.error(f"Plaid Transactions Error: {type(e).__name__}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=400,
                detail=f"Failed to fetch transactions: {str(e)}"
            )

    return transactions_list


@router.get("/transactions")
async def get_transactions():
    """
    Retrieve transactions from the last 12 months as JSON.
    """
    access_token = get_access_token()
    transactions_list = fetch_transactions(access_token)

    # Convert to serializable format
    transactions_data = [
        {
            "date": str(tx.date),
            "name": tx.name,
            "amount": float(tx.amount),
            "iso_currency_code": tx.iso_currency_code,
            "category": tx.personal_finance_category.primary if tx.personal_finance_category else None,
            "merchant_name": tx.merchant_name,
            "transaction_id": tx.transaction_id,
            "account_id": tx.account_id,
        }
        for tx in transactions_list
    ]

    return {
        "transaction_count": len(transactions_data),
        "transactions": transactions_data,
    }


@router.get("/export/csv")
async def export_csv():
    """
    Export transactions to CSV file and return it for download.
    """
    access_token = get_access_token()
    transactions_list = fetch_transactions(access_token)

    csv_file = EXPORTS_DIR / "transactions.csv"

    try:
        with open(csv_file, "w", newline="", encoding="utf-8") as f:
            fieldnames = [
                "date",
                "name",
                "amount",
                "iso_currency_code",
                "category",
                "merchant_name",
                "transaction_id",
                "account_id",
            ]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for tx in transactions_list:
                writer.writerow({
                    "date": str(tx.date),
                    "name": tx.name,
                    "amount": float(tx.amount),
                    "iso_currency_code": tx.iso_currency_code,
                    "category": tx.personal_finance_category.primary if tx.personal_finance_category else "",
                    "merchant_name": tx.merchant_name or "",
                    "transaction_id": tx.transaction_id,
                    "account_id": tx.account_id,
                })

        return FileResponse(
            path=csv_file,
            media_type="text/csv",
            filename="transactions.csv"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export CSV: {str(e)}")


@router.get("/export/json")
async def export_json():
    """
    Export transactions to JSON file and return it for download.
    """
    access_token = get_access_token()
    transactions_list = fetch_transactions(access_token)

    json_file = EXPORTS_DIR / "transactions.json"

    try:
        transactions_data = [
            {
                "date": str(tx.date),
                "name": tx.name,
                "amount": float(tx.amount),
                "iso_currency_code": tx.iso_currency_code,
                "category": tx.personal_finance_category.primary if tx.personal_finance_category else None,
                "merchant_name": tx.merchant_name,
                "transaction_id": tx.transaction_id,
                "account_id": tx.account_id,
            }
            for tx in transactions_list
        ]

        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(transactions_data, f, indent=2)

        return FileResponse(
            path=json_file,
            media_type="application/json",
            filename="transactions.json"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export JSON: {str(e)}")

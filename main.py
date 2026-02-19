import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# MUST load environment variables BEFORE importing routers
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path, verbose=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import FileResponse

from routers import link, transactions

# Create exports directory if it doesn't exist
exports_dir = Path("exports")
exports_dir.mkdir(exist_ok=True)

# Initialize FastAPI app
app = FastAPI(title="Plaid Transaction Importer")

# Mount routers
app.include_router(link.router, prefix="/api", tags=["link"])
app.include_router(transactions.router, prefix="/api", tags=["transactions"])

# Setup Jinja2 templates
templates = Jinja2Templates(directory="templates")


@app.get("/")
async def root(request: Request):
    """Serve the main page with Plaid Link UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

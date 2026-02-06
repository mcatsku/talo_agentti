"""
Talo Agentti - Configuration

Design decision: Centralized config simplifies environment-specific
configuration and allows easy switching between dev/prod.
"""

import os
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parent

# Data
DATA_DIR = BASE_DIR / "data"
LISTINGS_CSV = DATA_DIR / "listings.csv"
ANALYTICS_CSV = DATA_DIR / "analytics.csv"  # Query log, security log

# Scraper - minimal, respectful
SCRAPER_DELAY_SECONDS = 3  # Delay between requests
SCRAPER_MAX_LISTINGS = 50  # Max listings per run (avoid overload)
ETUOVI_URLS = [
    "https://www.etuovi.com/myytavat-asunnot",
    "https://www.etuovi.com/myytavat-asunnot?haku=M2404454270",  # Uusimaa search
]
OIKOTIE_URLS = [
    "https://asunnot.oikotie.fi/myytavat-asunnot/helsinki",
    "https://asunnot.oikotie.fi/myytavat-asunnot?cardType=100&locations=%5B%5B2,7,%22Uusimaa%22%5D%5D",  # Uusimaa search
]
SCRAPER_USER_AGENT = (
    "TaloAgentti/1.0 (hobby project; "
    "https://github.com/your-repo/talo_agentti)"
)

# LLM - Ollama
# Alternatives: qwen2.5:7b, mistral. Default: llama3.2
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Admin
# NOTE: Change for production! Password is hashed, not plain text.
ADMIN_PASSWORD_HASH = os.getenv(
    "ADMIN_PASSWORD_HASH",
    None
)
ADMIN_PASSWORD_PLAIN = os.getenv("ADMIN_PASSWORD", "admin")  # Development

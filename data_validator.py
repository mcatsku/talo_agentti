"""
Talo Agentti - Data Validator

Validates listing data before use in chatbot.
Requires: price (number), location (non-empty), type (known), URL (valid).
"""

import re
from urllib.parse import urlparse

import pandas as pd

import config

VALID_TYPES = {"Kerrostalo", "Rivitalo", "Omakotitalo", "Paritalo", "Luhtitalo", "Erillistalo"}


def is_valid_url(url: str) -> bool:
    """Checks that URL is valid and from etuovi/oikotie."""
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urlparse(str(url).strip())
        if not parsed.scheme or not parsed.netloc:
            return False
        return "etuovi" in parsed.netloc or "oikotie" in parsed.netloc
    except Exception:
        return False


def is_valid_price(price) -> bool:
    """Price must be a positive number."""
    if price is None or (isinstance(price, str) and not str(price).strip()):
        return False
    try:
        s = str(price).replace(" ", "").replace(",", ".")
        return float(s) > 0
    except (ValueError, TypeError):
        return False


def is_valid_location(loc) -> bool:
    """Location: allow empty (scraped data may miss it); fill with placeholder later."""
    return loc is None or isinstance(loc, str)


def is_valid_type(t) -> bool:
    """Type: allow empty or known type (scraped data may miss it)."""
    if t is None or (isinstance(t, float) and pd.isna(t)) or str(t).strip() == "":
        return True  # Accept empty, will use placeholder
    return str(t).strip() in VALID_TYPES


def _normalize_row(row: dict) -> dict:
    """Fills missing location/type with placeholders so scraped data is usable."""
    r = dict(row)
    loc = r.get("location")
    if not loc or (isinstance(loc, str) and len(str(loc).strip()) < 2):
        r["location"] = "See listing"
    atype = r.get("type")
    if not atype or (isinstance(atype, str) and atype.strip() not in VALID_TYPES):
        r["type"] = "Property"
    return r


def validate_row(row: dict) -> tuple[bool, list[str]]:
    """
    Validates a single listing row.

    Returns:
        (is_valid, list of error messages)
    """
    errors = []
    if not is_valid_price(row.get("price")):
        errors.append("Invalid or missing price")
    if not is_valid_location(row.get("location")):
        errors.append("Invalid or missing location")
    if not is_valid_type(row.get("type")):
        errors.append("Invalid or missing type")
    if not is_valid_url(row.get("url")):
        errors.append("Invalid or missing URL")
    return len(errors) == 0, errors


def load_validated_listings() -> pd.DataFrame:
    """
    Loads listings from CSV and returns valid rows.
    Supports Example_apartment_data.csv format: price (k), area, size m^2, type, link.
    Requires URL (etuovi/oikotie) and price; location/type filled if missing.
    """
    if not config.LISTINGS_CSV.exists():
        return pd.DataFrame(columns=["price", "location", "type", "url", "source"])

    df = pd.read_csv(config.LISTINGS_CSV)
    # Map Example_apartment_data.csv columns to internal names
    if "price (k)" in df.columns:
        df = df.rename(columns={
            "price (k)": "price",
            "area": "location",
            "size m^2": "size",
            "link": "url",
        })
    valid_mask = df.apply(
        lambda r: validate_row(r.to_dict())[0],
        axis=1
    )
    df_valid = df[valid_mask].copy()
    # Fill missing location/type (common in scraped data)
    for i in df_valid.index:
        row = df_valid.loc[i].to_dict()
        norm = _normalize_row(row)
        df_valid.at[i, "location"] = norm["location"]
        df_valid.at[i, "type"] = norm["type"]
    return df_valid

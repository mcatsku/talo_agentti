"""
Talo Agentti - Web Scraper

Collects listings from Etuovi and Oikotie. Minimal and respectful:
- Long delay between requests
- Limited number of listings
- Clear User-Agent (hobby project)

Design: No JavaScript rendering (requests + BeautifulSoup),
so no Selenium/Playwright needed. Works for basic pages.
"""

import re
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

import config


def _headers():
    """Returns HTTP headers for scraper."""
    return {
        "User-Agent": config.SCRAPER_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "fi,en;q=0.9",
    }


def _extract_price(text: str) -> str | None:
    """Extracts price from text (e.g. '163 000 €' -> '163000')."""
    match = re.search(r"(\d[\d\s]*)\s*€", text)
    if match:
        return match.group(1).replace(" ", "").strip()
    return None


def _extract_type(text: str) -> str | None:
    """Extracts property type (Kerrostalo, Rivitalo, Omakotitalo, Paritalo, Luhtitalo)."""
    types = ["Kerrostalo", "Rivitalo", "Omakotitalo", "Paritalo", "Luhtitalo", "Erillistalo"]
    for t in types:
        if t in text:
            return t
    return None


def _extract_size(text: str) -> str | None:
    """Extracts size in m² from text (e.g. '44,5 m²' or '166 / 192 m²' -> first number)."""
    # Match patterns like "44,5 m²", "78 m²", "166 / 192 m²", "98,5 m²"
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:/\s*\d+(?:[.,]\d+)?)?\s*m[²2]", text, re.IGNORECASE)
    if match:
        return match.group(1).replace(",", ".")
    return None


def _scrape_etuovi_page(url: str, max_listings: int, seen_urls: set) -> list[dict]:
    """Scrapes one Etuovi page. Returns new listings only (not in seen_urls)."""
    results = []
    try:
        resp = requests.get(url, headers=_headers(), timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"Etuovi ({url[:50]}...): request failed: {e}")
        return results

    soup = BeautifulSoup(resp.text, "html.parser")

    # Find listing links (/kohde/ID) - IDs can be long numeric (80480824) or alphanumeric (eb2466)
    links = soup.find_all("a", href=re.compile(r"/kohde/[\da-zA-Z]+"))

    for a in links:
        if len(results) >= max_listings:
            break

        href = a.get("href", "")
        if not href.startswith("http"):
            href = "https://www.etuovi.com" + href

        if href in seen_urls:
            continue
        seen_urls.add(href)

        text = a.get_text(separator=" ", strip=True)
        price = _extract_price(text)
        atype = _extract_type(text)
        size = _extract_size(text)

        # Location: usually before type (e.g. "Yliopistonkatu 14b, Keskusta, Turku")
        location = ""
        if atype:
            idx = text.find(atype)
            if idx > 0:
                location = text[:idx].strip()
                location = re.sub(r"\s+", " ", location).strip()

        results.append({
            "price": price or "",
            "area": location,
            "size": size or "",
            "type": atype or "",
            "url": href,
            "source": "etuovi",
        })

        if len(results) >= max_listings:
            break
        time.sleep(config.SCRAPER_DELAY_SECONDS)

    return results


def scrape_etuovi(max_listings: int = None) -> list[dict]:
    """
    Collects listings from Etuovi (all URLs in config.ETUOVI_URLS).

    Args:
        max_listings: Max total listing count (default from config)

    Returns:
        List of dicts: price, location, type, url, source
    """
    max_listings = max_listings or config.SCRAPER_MAX_LISTINGS
    results = []
    seen_urls = set()
    per_url = max(10, max_listings // len(config.ETUOVI_URLS))

    for url in config.ETUOVI_URLS:
        if len(results) >= max_listings:
            break
        batch = _scrape_etuovi_page(url, per_url, seen_urls)
        results.extend(batch)
        time.sleep(config.SCRAPER_DELAY_SECONDS)

    return results[:max_listings]


def _scrape_oikotie_page(url: str, max_listings: int, seen_urls: set) -> list[dict]:
    """Scrapes one Oikotie page. Returns new listings only (not in seen_urls)."""
    results = []
    try:
        resp = requests.get(url, headers=_headers(), timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"Oikotie ({url[:50]}...): request failed: {e}")
        return results

    soup = BeautifulSoup(resp.text, "html.parser")

    # Oikotie: /myytavat-asunnot/city/id or /kohde/... or search result links
    links = soup.find_all("a", href=re.compile(r"/myytavat-asunnot/[^/]+/\d+"))
    if not links:
        links = soup.find_all("a", href=re.compile(r"/kohde/[\da-zA-Z]+"))
    if not links:
        links = soup.find_all("a", href=re.compile(r"oikotie\.fi.*/(?:myytavat-asunnot|kohde)/"))

    for a in links:
        if len(results) >= max_listings:
            break

        href = a.get("href", "")
        if not href.startswith("http"):
            href = "https://asunnot.oikotie.fi" + href if href.startswith("/") else "https://asunnot.oikotie.fi/" + href

        if "oikotie.fi" not in href or href in seen_urls:
            continue
        seen_urls.add(href)

        text = a.get_text(separator=" ", strip=True)
        price = _extract_price(text)
        atype = _extract_type(text)
        size = _extract_size(text)

        location = ""
        if atype:
            idx = text.find(atype)
            if idx > 0:
                location = text[:idx].strip()
                location = re.sub(r"\s+", " ", location).strip()

        results.append({
            "price": price or "",
            "area": location,
            "size": size or "",
            "type": atype or "",
            "url": href,
            "source": "oikotie",
        })

        if len(results) >= max_listings:
            break
        time.sleep(config.SCRAPER_DELAY_SECONDS)

    return results


def scrape_oikotie(max_listings: int = None) -> list[dict]:
    """
    Collects listings from Oikotie (all URLs in config.OIKOTIE_URLS).

    Oikotie often renders listings via JS; we try static HTML anyway.
    """
    max_listings = max_listings or config.SCRAPER_MAX_LISTINGS
    results = []
    seen_urls = set()
    per_url = max(10, max_listings // len(config.OIKOTIE_URLS))

    for url in config.OIKOTIE_URLS:
        if len(results) >= max_listings:
            break
        batch = _scrape_oikotie_page(url, per_url, seen_urls)
        results.extend(batch)
        time.sleep(config.SCRAPER_DELAY_SECONDS)

    return results[:max_listings]


# CSV structure follows Example_apartment_data.csv: price (k), area, size m^2, type, link
EXAMPLE_CSV_COLUMNS = ["price (k)", "area", "size m^2", "type", "link"]


def _location_to_city(location: str) -> str:
    """Extract city/municipality from full address (last comma-separated part)."""
    if not location or not isinstance(location, str):
        return ""
    parts = [p.strip() for p in location.split(",") if p.strip()]
    if not parts:
        return ""
    last = parts[-1]
    # e.g. "Munkkiniemi Helsinki" -> "Helsinki", "keskus Espoo" -> "Espoo"
    if " " in last:
        return last.split()[-1]
    return last


def _price_to_int(price_str: str) -> str:
    """Normalize price to integer string (no spaces): '189 000' -> '189000'."""
    if not price_str:
        return ""
    cleaned = str(price_str).replace(" ", "").strip()
    if cleaned.isdigit():
        return cleaned
    return ""


def _listings_to_csv_columns(listings: list[dict]) -> list[dict]:
    """Normalize listing dicts to Example_apartment_data.csv structure."""
    rows = []
    for x in listings:
        raw_area = x.get("area") or x.get("location", "") or ""
        rows.append({
            "price (k)": _price_to_int(x.get("price", "")),
            "area": _location_to_city(raw_area),
            "size m^2": x.get("size", "") or "",
            "type": x.get("type", "") or "",
            "link": x.get("url", "") or "",
        })
    return rows


def normalize_csv_to_example_structure(csv_path: Path) -> None:
    """
    Read a listings CSV and rewrite it to match Example_apartment_data.csv:
    price (k), area, size m^2, type, link.
    """
    csv_path = Path(csv_path)
    if not csv_path.exists():
        return
    df = pd.read_csv(csv_path)
    # Map possible column names to our structure
    price_col = "price (k)" if "price (k)" in df.columns else "price"
    area_col = "area" if "area" in df.columns else "location"
    size_col = "size m^2" if "size m^2" in df.columns else "size"
    link_col = "link" if "link" in df.columns else "url"

    out = pd.DataFrame()
    # Price as integer string, no spaces (e.g. 189000)
    out["price (k)"] = df[price_col].astype(str).str.replace(r"\s+", "", regex=True)
    out["area"] = df[area_col].astype(str).apply(_location_to_city)
    out["size m^2"] = df[size_col].fillna("").astype(str)
    out["type"] = df["type"].fillna("").astype(str)
    out["link"] = df[link_col].fillna("").astype(str) if link_col in df.columns else ""

    out.to_csv(csv_path, index=False)
    print(f"Normalized {len(out)} rows to {csv_path}")


def run_scraper() -> None:
    """
    Runs both scrapers and saves to CSV.
    Merges with existing data (dedupe by URL).
    """
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    all_listings = []
    all_listings.extend(scrape_etuovi())
    all_listings.extend(scrape_oikotie())

    if not all_listings:
        print("No listings collected. Check network and sites.")
        return

    df_new = pd.DataFrame(all_listings)

    if config.LISTINGS_CSV.exists():
        df_old = pd.read_csv(config.LISTINGS_CSV)
        if "location" in df_old.columns and "area" not in df_old.columns:
            df_old = df_old.rename(columns={"location": "area"})
        if "url" in df_old.columns and "link" not in df_old.columns:
            df_old["link"] = df_old["url"]
        if "size" not in df_old.columns:
            df_old["size"] = ""
        df_combined = pd.concat([df_old, df_new], ignore_index=True)
        df_combined = df_combined.drop_duplicates(subset=["url"], keep="last")
    else:
        df_combined = df_new

    out = df_combined.copy()
    if "link" not in out.columns and "url" in out.columns:
        out["link"] = out["url"]
    if "area" not in out.columns and "location" in out.columns:
        out["area"] = out["location"]
    if "size" not in out.columns:
        out["size"] = ""
    out["area"] = out["area"].fillna(out["location"] if "location" in out.columns else "")
    out["size"] = out["size"].fillna("")
    # Normalize to Example_apartment_data.csv structure
    out["price (k)"] = out["price"].astype(str).str.replace(r"\s+", "", regex=True)
    out["area"] = out["area"].apply(_location_to_city)
    out["size m^2"] = out["size"].fillna("")
    out[EXAMPLE_CSV_COLUMNS].to_csv(config.LISTINGS_CSV, index=False)
    print(f"Saved {len(df_combined)} listings to {config.LISTINGS_CSV}")


def scrape_two_urls_to_csv(
    etuovi_url: str,
    oikotie_url: str,
    output_path: Path | None = None,
    max_per_site: int = 100,
) -> Path:
    """
    Scrapes the given Etuovi and Oikotie search URLs and writes a CSV with
    columns: price, area, size, type, link.
    """
    output_path = output_path or config.LISTINGS_CSV
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)

    all_listings = []
    seen = set()

    batch_etuovi = _scrape_etuovi_page(etuovi_url, max_per_site, seen)
    all_listings.extend(batch_etuovi)
    time.sleep(config.SCRAPER_DELAY_SECONDS)

    batch_oikotie = _scrape_oikotie_page(oikotie_url, max_per_site, seen)
    all_listings.extend(batch_oikotie)

    rows = _listings_to_csv_columns(all_listings)
    df = pd.DataFrame(rows, columns=EXAMPLE_CSV_COLUMNS)
    df.to_csv(output_path, index=False)
    print(f"Saved {len(df)} listings to {output_path}")
    return output_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "two-urls":
        # Scrape the two Uusimaa URLs and write to listings.csv (Example format)
        scrape_two_urls_to_csv(
            etuovi_url="https://www.etuovi.com/myytavat-asunnot?haku=M2404454270",
            oikotie_url="https://asunnot.oikotie.fi/myytavat-asunnot?cardType=100&locations=%5B%5B2,7,%22Uusimaa%22%5D%5D",
            output_path=config.LISTINGS_CSV,
            max_per_site=80,
        )
    else:
        run_scraper()

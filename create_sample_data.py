"""
Creates sample data if etuovi/oikotie scraping is not yet available.
Use to test the chatbot without the scraper.
Output format matches Example_apartment_data.csv: price (k), area, size m^2, type, link.
"""

import pandas as pd

import config

# Example_apartment_data.csv structure: price (k), area, size m^2, type, link
SAMPLE_LISTINGS = [
    {"price (k)": "185000", "area": "Helsinki", "size m^2": "52", "type": "Kerrostalo", "link": "https://www.etuovi.com/kohde/80480824"},
    {"price (k)": "245000", "area": "Espoo", "size m^2": "72", "type": "Rivitalo", "link": "https://www.etuovi.com/kohde/80480900"},
    {"price (k)": "320000", "area": "Helsinki", "size m^2": "85", "type": "Kerrostalo", "link": "https://www.etuovi.com/kohde/80443296"},
    {"price (k)": "195000", "area": "Tampere", "size m^2": "65", "type": "Kerrostalo", "link": "https://asunnot.oikotie.fi/myytavat-asunnot/tampere/20653187"},
    {"price (k)": "410000", "area": "Espoo", "size m^2": "120", "type": "Omakotitalo", "link": "https://asunnot.oikotie.fi/myytavat-asunnot/espoo/21012184"},
]


def main():
    """Creates sample data only if listings.csv does not exist (avoids overwriting scraped data)."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if config.LISTINGS_CSV.exists():
        print(
            f"{config.LISTINGS_CSV} already exists. Use web_scraper to add/update real data.\n"
            "Delete the file first if you want to reset to sample data."
        )
        return
    df = pd.DataFrame(SAMPLE_LISTINGS)
    df.to_csv(config.LISTINGS_CSV, index=False)
    print(f"Created {len(df)} sample listings -> {config.LISTINGS_CSV}")


if __name__ == "__main__":
    main()

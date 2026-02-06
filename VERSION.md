# Talo Agentti – Version history

This document records each release and its main features. Use it as a reference if the program breaks in future development: you can see what v1.0 included and restore or compare against it (e.g. via git tag `v1.0`).

---

## Current release: **1.0**

---

## 1.0 (February 2026)

First stable release. The application runs in the browser (Streamlit), uses local LLM (Ollama), and works with scraped listing data from Etuovi (and optionally Oikotie via static HTML).

### Main features

**Web app**
- Streamlit UI: Chat page and Admin page (sidebar).
- Chat: User types a message; chatbot suggests listings from validated data and includes links to source ads (Etuovi/Oikotie). Uses Ollama if available; otherwise shows a demo response with listings.
- Admin: Password-protected (default `admin`). View event log (chat queries, admin logins) in `data/analytics.csv`. No scraper run or config edit in UI.

**Data**
- Single listings file: `data/listings.csv` in Example format (`price (k)`, `area`, `size m^2`, `type`, `link`).
- Schema reference: `data/Example_apartment_data.csv`.
- Validation: Only rows with valid price, location, type, and etuovi/oikotie URL are shown to the chatbot. Empty links are rejected.
- Sample data: `python3 create_sample_data.py` creates `listings.csv` in Example format if the file does not exist.

**Scraper**
- Etuovi: `web_scraper.py` scrapes listing pages (requests + BeautifulSoup). Extracts price, area (city), size m², type, link. Writes Example format.
- Oikotie: Same script can hit Oikotie URLs, but Oikotie search is JS-rendered so little data is obtained without a browser (Playwright not in v1.0).
- Commands: `python3 web_scraper.py` (merge into `listings.csv` from config URLs); `python3 web_scraper.py two-urls` (Uusimaa Etuovi + Oikotie → `listings.csv`).
- Polite: delay between requests, limited listings per run, clear User-Agent.

**LLM**
- Ollama (local): `llm_chatbot.py` calls Ollama; default model `llama3.2` (configurable). System prompt in English; responses in English; must use only provided listings and include exact URL in links.
- Fallback: If Ollama is not running, chatbot returns a short demo response listing some entries and Ollama install instructions.

**Config & project**
- `config.py`: Paths (`LISTINGS_CSV`, `ANALYTICS_CSV`, `DATA_DIR`), scraper URLs and delay, Ollama model/host, admin password (plain for dev, or hash).
- `PROJECT_FOUNDATIONS.md`: Project goal, design decisions, file roles, known limitations, user answers (audience, language, sources, etc.), and work process (ask when vague).
- `prompt_shop.txt`: Original project brief.

**Security / operations**
- Admin password hashed (SHA-256) at runtime when checking.
- Input length limit (2000 chars) for chat.
- Event log: timestamp, event type, detail (e.g. chat query text, admin login). No PII beyond what’s in the CSVs.

### Tech stack (v1.0)

- Python 3.10+
- Streamlit, pandas, requests, BeautifulSoup4, ollama (PyPI).
- Data: CSV only. No database.
- LLM: Ollama (local). No cloud API.

### How to run v1.0

```bash
pip3 install -r requirements.txt
# Optional: ollama pull llama3.2
python3 create_sample_data.py   # only if data/listings.csv does not exist
streamlit run app.py
```

Open the URL shown (e.g. http://localhost:8501). Chat; for Admin use password `admin`.

### Backup / restore

To keep a backup of this version in git:

```bash
git add -A
git commit -m "Release v1.0"
git tag v1.0
```

To return to this state later:

```bash
git checkout v1.0
```

Or create a branch from the tag and work there: `git checkout -b fix-from-v1.0 v1.0`.

---

## Future versions

- **1.1 (planned):** Building year in listings (scraper + schema + chatbot).
- **Later:** Playwright scraper for Oikotie; once-a-day refresh; optional deployment notes for AWS.

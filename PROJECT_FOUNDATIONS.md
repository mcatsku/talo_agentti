# Talo Agentti – Project Foundations

This document captures the project’s purpose, constraints, and current design so you can give better, more specific prompts. Fill in or update the **Questions for you** section; the rest is derived from the codebase and `prompt_shop.txt`.

---

## 1. What the project is

- **Goal:** AI chatbot for the Finnish housing market. Users describe what they want in natural language; the bot filters and suggests listings from scraped data.
- **Scope:** Portfolio project, intended to run on AWS later for FinOps practice. For now: Mac, Jupyter-friendly, local LLM (Ollama).
- **Data:** Listings from Etuovi and Oikotie (no public APIs → web scraping). Stored in CSV; format defined by `data/Example_apartment_data.csv`.
- **Stack:** Python, Streamlit (UI), Ollama (LLM), pandas + CSV, requests + BeautifulSoup (scraper).

---

## 2. Design decisions (from code)

| Area | Decision | Reason |
|------|----------|--------|
| Data store | CSV in `data/` | Simplicity; easy to move to SQLite/AWS later |
| LLM | Ollama (local) | Data stays on machine; no API cost |
| UI | Streamlit | Simple, works in Jupyter/Mac |
| Scraping | Polite (delay, limited rows, clear User-Agent) | Avoid overload; hobby/portfolio use |
| Auth | Single admin password (hashed) | Dev simplicity; change for production |
| Listings schema | `price (k)`, `area`, `size m^2`, `type`, `link` | Single format; see `Example_apartment_data.csv` |

---

## 3. Current file roles

- **`app.py`** – Streamlit: chat + admin dashboard + auth.
- **`web_scraper.py`** – Scrapes Etuovi/Oikotie; `python web_scraper.py` (merge into `listings.csv`) or `python web_scraper.py two-urls` (Uusimaa → `listings.csv`).
- **`data_validator.py`** – Loads and validates listings; maps Example CSV columns to internal names.
- **`llm_chatbot.py`** – Builds context from validated listings, calls Ollama, enforces “use only provided listings + include exact URL”.
- **`config.py`** – Paths, scraper URLs, Ollama model/host, admin password.
- **`create_sample_data.py`** – Creates `listings.csv` in Example format if file doesn’t exist (no scraper needed).
- **`data/listings.csv`** – Single source of listings (Example format).
- **`data/Example_apartment_data.csv`** – Schema reference only.
- **`data/analytics.csv`** – Event log (chat queries, admin logins).
- **`prompt_shop.txt`** – Original project brief (objectives, context, requirements, constraints).

---

## 4. Known limitations

- **Oikotie:** Search results are largely JS-rendered; current scraper (requests + BeautifulSoup) gets little from Oikotie. Most data is from Etuovi.
- **Language:** Chatbot system prompt is in English; responses in English. Listing data is Finnish (area names, types).
- **Safety:** Admin password in config; hashed at runtime. No rate limiting, no PII handling beyond what’s in the CSVs.

---

## 5. Questions for you (for better prompts)

Answering these (here or in a separate doc) will help when you ask for new features or changes.

1. **Audience**  
   Who is the primary user? (e.g. yourself only, recruiters, end-users in Finland?)

   Primary user will be me and perhaps some family members.

2. **Language**  
   Should the chatbot and UI stay in English, switch to Finnish, or support both?

   Stay in english since the LMM model works much better with english.

3. **Listing sources**  
   Do you want to invest in a browser-based scraper (e.g. Playwright) for Oikotie, or is Etuovi-only acceptable for now?

   Yes. The idea is to use both etuovi and oikotie.

4. **Deployment**  
   When you say “run in AWS for FinOps”: do you have a target (e.g. Lambda + DynamoDB, EC2 + RDS, Streamlit Cloud) or should we keep deployment unspecified for now?

   Lets first make it work, but still keeping the ultimate goal (running in aws) in mind when doing design decicions. 

5. **Admin vs user**  
   What should only admins do (e.g. run scraper, see analytics, change config)? What should any visitor be able to do?

   See analytics for now.

6. **Data freshness**  
   How often should listings be refreshed? Manual run of scraper only, or scheduled (e.g. cron / Lambda)?

   When the program is able to fetch the data and validate it then one a day is enough.

7. **Extra listing fields**  
   Do you want to add or expose more fields (e.g. room count, year, condition) later? If yes, which ones?

   Yes, add building year.

8. **Success criteria**  
   How do you know the project is “done” for the portfolio? (e.g. “User can ask in Finnish and get 5 matching listings with links.”)

   The application provides the user valid data with the links to the source ad.

---

## 6. How to use this with prompts

- **When asking for a feature:** Mention audience, language, and whether it’s admin-only or for all users.
- **When asking for scraping/data changes:** Refer to `Example_apartment_data.csv` and “listings in `listings.csv`”.
- **When asking for deployment or AWS:** Refer to section 5, question 4, and your FinOps goal.
- **When something is ambiguous:** Point to the relevant question above and give a short answer; that can be pasted into future prompts.

You can keep `PROJECT_FOUNDATIONS.md` in the repo and add a line in the README: “For detailed context and prompt tips, see PROJECT_FOUNDATIONS.md.”

---

## 7. Work process: vague prompts

**Rule:** If your prompt is too vague and the assistant would have to **guess or make predictions**, the assistant must **ask you to specify** instead of proceeding on assumptions.

- The assistant should say what is unclear and what choices or interpretations it would otherwise guess.
- You then clarify (e.g. “I meant X” or “prefer option A”); after that, the assistant can proceed.
- This reduces wrong assumptions and keeps the app aligned with what you want.

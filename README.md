# Talo Agentti

AI chatbot for the Finnish housing market. Users can filter properties using natural language.

For project context, design decisions, and prompt tips, see **PROJECT_FOUNDATIONS.md**.  
For release history and v1.0 backup reference, see **VERSION.md**.

## Project Structure

- **web_scraper.py** – Data collection from Etuovi and Oikotie (minimal, respectful)
- **data_validator.py** – Data validation (price, location, type, URL)
- **llm_chatbot.py** – Local LLM (Ollama) with English prompts
- **app.py** – Streamlit app: user chat + admin dashboard + authentication
- **config.py** – Configuration
- **data/** – CSV database

## Requirements

- Python 3.10+
- Ollama (local LLM)
- Mac (Jupyter environment)

## Installation

```bash
pip install -r requirements.txt
```

Install Ollama: https://ollama.ai

```bash
ollama pull llama3.2   # alternatives: qwen2.5:7b, mistral
```

## Usage

1. **Get real data** (run the scraper first for production):
   ```bash
   python web_scraper.py
   ```

2. Or create sample data only if `listings.csv` does not exist yet:
   ```bash
   python create_sample_data.py
   ```

3. Start the app:
   ```bash
   streamlit run app.py
   ```

Default admin password: `admin` (change in `config.py` for production!)

## Design Decisions

- **CSV vs SQL**: CSV for development simplicity; easy to migrate to SQLite/AWS later
- **Ollama**: Local model keeps data on machine and is free to use
- **Streamlit**: Simple web UI, works well in Jupyter environment
- **Minimal scraping**: 2–3 s delay, max ~20 listings per run; only required fields

## Security

- Input length limited (max 2000 chars)
- Admin password hashed (SHA-256 for development)
- Event log: chat queries and admin logins
- No sensitive user data stored

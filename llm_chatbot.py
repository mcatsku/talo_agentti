"""
Talo Agentti - LLM Chatbot

Uses local Ollama model for Finnish housing market chat.
Prompts in English; context is validated listings.
"""

from ollama import Client

import config
from data_validator import load_validated_listings


# System prompt: chatbot role and constraints
SYSTEM_PROMPT = """You are Talo Agentti, an expert on the Finnish housing market.
Always respond in English. Write clearly with correct grammar.
Help the user find properties using natural language.
Use only the provided listings as context - do not invent listings.

IMPORTANT: When mentioning a property, ALWAYS include the FULL original source URL in Markdown format.
Use the exact URL from the listings - they look like https://www.etuovi.com/kohde/80480824 or https://asunnot.oikotie.fi/...
Format: [Title or location](full_exact_url)
Example: [Kallio, Helsinki - Apartment 185 000 €](https://www.etuovi.com/kohde/80480824)

If you don't find a suitable match, say so honestly and suggest other criteria.
Be friendly and professional."""


def _demo_response(user_message: str, context: str, error: str) -> str:
    """
    Demo response when Ollama is not available.
    Shows available listings and Ollama installation instructions.
    """
    lines = [l.strip() for l in context.split("\n") if l.strip() and l.startswith("-")]
    if not lines:
        intro = "No listings yet. Run: `python3 create_sample_data.py`"
    else:
        intro = "**Demo response** (Ollama not running – showing available listings):\n\n"
        intro += "\n".join(lines[:10])
    return (
        f"{intro}\n\n"
        "---\n"
        "**Full AI response requires Ollama:**\n"
        "1. Download: https://ollama.ai/download\n"
        "2. Open Ollama app on Mac\n"
        "3. In terminal: `ollama pull llama3.2`"
    )


def _listings_to_context(df) -> str:
    """Converts listings to short text for the LLM."""
    if df.empty:
        return "No listings currently available. Run web_scraper.py to fetch data."
    lines = []
    for _, row in df.iterrows():
        price = row.get("price", "")
        loc = row.get("location", "")
        atype = row.get("type", "")
        url = row.get("url", "")
        lines.append(f"- {loc} | {atype} | {price} € | {url}")
    return "\n".join(lines[:50])  # Max 50 listings in context


def get_response(user_message: str, conversation_history: list = None) -> str:
    """
    Returns chatbot response to user message.

    Args:
        user_message: User input
        conversation_history: Optional history list [{"role","content"}]

    Returns:
        Model response as text
    """
    df = load_validated_listings()
    context = _listings_to_context(df)

    messages = [
        {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nCurrent listings:\n{context}"},
    ]

    if conversation_history:
        messages.extend(conversation_history[-10:])  # Max 10 messages from history

    messages.append({"role": "user", "content": user_message})

    try:
        client = Client(host=config.OLLAMA_HOST)
        response = client.chat(
            model=config.OLLAMA_MODEL,
            messages=messages,
        )
        msg = response.message if hasattr(response, "message") else response.get("message", {})
        content = msg.content if hasattr(msg, "content") else (msg.get("content") if isinstance(msg, dict) else str(msg))
        return content or "Error: empty response"
    except Exception as e:
        # Ollama not available: return demo response with listings
        return _demo_response(user_message, context, str(e))

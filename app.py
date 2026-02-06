"""
Talo Agentti - Streamlit App

Includes:
- User chat interface
- Admin dashboard (security, analytics)
- Admin authentication
"""

import hashlib
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

import config
from data_validator import load_validated_listings
from llm_chatbot import get_response


# ============== Authentication ==============

def _hash_password(password: str) -> str:
    """Simple hash for development (no bcrypt dependency)."""
    return hashlib.sha256(password.encode()).hexdigest()


def check_admin_password(password: str) -> bool:
    """Verifies admin password."""
    expected = config.ADMIN_PASSWORD_HASH or _hash_password(config.ADMIN_PASSWORD_PLAIN)
    return _hash_password(password) == expected


# ============== Analytics / security log ==============

def _ensure_analytics():
    """Ensures analytics CSV exists."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not config.ANALYTICS_CSV.exists():
        pd.DataFrame(columns=["timestamp", "event", "detail"]).to_csv(
            config.ANALYTICS_CSV, index=False
        )


def log_event(event: str, detail: str = ""):
    """Logs event to analytics CSV."""
    _ensure_analytics()
    row = {"timestamp": datetime.utcnow().isoformat(), "event": event, "detail": detail}
    pd.DataFrame([row]).to_csv(
        config.ANALYTICS_CSV, mode="a", header=False, index=False
    )


# ============== Page structure ==============

st.set_page_config(page_title="Talo Agentti", page_icon="🏠", layout="wide")

# Sidebar: navigation
st.sidebar.title("🏠 Talo Agentti")
st.sidebar.caption("v1.0")
page = st.sidebar.radio(
    "Select page",
    ["Chat", "Admin"],
    label_visibility="collapsed"
)

if page == "Admin":
    # Admin: password
    pwd = st.sidebar.text_input("Admin password", type="password", key="admin_pwd")
    if not pwd or not check_admin_password(pwd):
        st.warning("Enter admin password on the left to access admin.")
        st.stop()
    log_event("admin_login", "success")

    st.title("Admin Dashboard")

    # Security: latest events
    st.subheader("Event log")
    if config.ANALYTICS_CSV.exists():
        df = pd.read_csv(config.ANALYTICS_CSV)
        df = df.tail(50).iloc[::-1]  # 50 most recent, newest first
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No events yet.")

    # Stats
    st.subheader("Statistics")
    col1, col2, col3 = st.columns(3)
    with col1:
        df_list = load_validated_listings()
        st.metric("Listings", len(df_list))
    with col2:
        if config.ANALYTICS_CSV.exists():
            df_a = pd.read_csv(config.ANALYTICS_CSV)
            chat_count = len(df_a[df_a["event"] == "chat_query"])
            st.metric("Chat queries", chat_count)
        else:
            st.metric("Chat queries", 0)
    with col3:
        st.metric("Data file", "listings.csv" if config.LISTINGS_CSV.exists() else "–")

    st.divider()
    st.caption("Admin panel. Change password in config.py for production.")

else:
    # User chat
    st.title("Talo Agentti")
    st.caption("v1.0 — Ask about properties in natural language. I respond in English.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Search properties, e.g. 'Cheaper apartments in Helsinki'"):
        # Security: limit input length
        prompt = str(prompt)[:2000].strip() if prompt else ""
        if not prompt:
            st.warning("Enter a message.")
            st.stop()
        st.session_state.messages.append({"role": "user", "content": prompt})
        log_event("chat_query", prompt[:100])

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching..."):
                history = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages[:-1]
                ]
                response = get_response(prompt, conversation_history=history)
            st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})

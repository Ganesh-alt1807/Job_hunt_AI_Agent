"""
Configuration — reads from environment variables or .env file.
Copy .env.example to .env and fill in your values.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Job search settings ────────────────────────────────────────────────────
    JOB_ROLES = [
        "Data Analyst",
        "Data Analyst Intern",
        "Data Scientist Intern",
    ]
    LOCATION = os.getenv("JOB_LOCATION", "India")          # change to your city/country

    # ── Storage ────────────────────────────────────────────────────────────────
    DB_PATH  = os.getenv("DB_PATH",  "data/jobs.db")
    CSV_PATH = os.getenv("CSV_PATH", "data/jobs.csv")

    # ── Ollama (local LLM) ─────────────────────────────────────────────────────
    OLLAMA_URL   = os.getenv("OLLAMA_URL",   "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")     # or mistral, phi3, etc.

    # ── Adzuna API (free tier — sign up at developer.adzuna.com) ──────────────
    ADZUNA_APP_ID  = os.getenv("ADZUNA_APP_ID",  "")
    ADZUNA_API_KEY = os.getenv("ADZUNA_API_KEY", "")

    # ── Telegram Bot ──────────────────────────────────────────────────────────
    TELEGRAM_TOKEN   = os.getenv("TELEGRAM_TOKEN",   "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

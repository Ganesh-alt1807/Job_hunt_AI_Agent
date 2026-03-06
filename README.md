# 🤖 Job Hunt AI Agent

An automated job discovery agent for **Data Analyst**, **Data Analyst Intern**, and **Data Scientist Intern** roles. It scrapes multiple job boards, uses a local LLM (via Ollama) to filter fresher-friendly listings, deduplicates results, stores them in SQLite + CSV, and sends notifications via Telegram and console.

---

## 📁 Project Structure

```
job_agent/
├── main.py                    # Entry point + scheduler
├── requirements.txt
├── .env.example               # Copy to .env and fill in values
├── data/                      # Auto-created: jobs.db, jobs.csv
├── logs/                      # Auto-created: agent.log
│
├── scrapers/
│   ├── base_scraper.py        # Abstract base class
│   ├── indeed_scraper.py      # Indeed (HTML scraping)
│   ├── remotive_scraper.py    # Remotive (free JSON API)
│   ├── jobicy_scraper.py      # Jobicy (free JSON API)
│   └── adzuna_scraper.py      # Adzuna (free API key required)
│
├── filters/
│   └── llm_filter.py          # Ollama LLM relevance classifier
│
├── storage/
│   └── database.py            # SQLite + CSV export
│
├── notifiers/
│   ├── console_notifier.py    # Pretty-prints to terminal
│   └── telegram_notifier.py   # Sends Telegram messages
│
└── utils/
    ├── config.py              # All config from .env
    ├── helpers.py             # ID hashing, text cleaning
    └── logger.py              # Centralised logging
```

---

## ⚙️ Installation

### 1. Clone / download the project
```bash
cd job_agent
```

### 2. Create a virtual environment (recommended)
```bash
python3 -m venv venv
source venv/bin/activate          # Linux/macOS
venv\Scripts\activate             # Windows
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Install and start Ollama (local LLM)
```bash
# Install Ollama from https://ollama.com/download
# Then pull a model (llama3 recommended, ~4 GB):
ollama pull llama3

# Smaller / faster alternatives:
# ollama pull mistral         (~4 GB)
# ollama pull phi3            (~2 GB)  ← good for low-RAM machines
# ollama pull tinyllama       (~600 MB) ← fastest, less accurate

# Start the Ollama server (keep this running in a separate terminal):
ollama serve
```

### 5. Configure environment variables
```bash
cp .env.example .env
# Open .env and fill in your values (see below)
```

**Minimum required for basic usage (no Telegram, no Adzuna):**
```
JOB_LOCATION=India
OLLAMA_MODEL=llama3
```

**For Adzuna API (recommended — free tier available):**
1. Sign up at https://developer.adzuna.com/
2. Copy your App ID and API Key into `.env`

**For Telegram notifications:**
1. Open Telegram, search `@BotFather` → `/newbot` → follow steps → copy token
2. Start a chat with your new bot
3. Visit `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` → copy `chat.id`
4. Paste both into `.env`

---

## ▶️ Running the Agent

```bash
# Make sure Ollama is running in another terminal first!
python main.py
```

The agent will:
1. **Run immediately** on startup
2. **Re-run every hour** automatically via the built-in scheduler
3. Print job summaries to the console
4. Send Telegram messages if configured
5. Save results to `data/jobs.db` and `data/jobs.csv`
6. Log everything to `logs/agent.log`

---

## 🔄 How It Works

```
Every hour:
  ┌─────────────┐
  │  Scrapers   │  Indeed · Remotive · Jobicy · Adzuna
  └──────┬──────┘
         │ raw jobs
  ┌──────▼──────┐
  │  Dedupe     │  skip job_ids already in DB
  └──────┬──────┘
         │ new jobs only
  ┌──────▼──────┐
  │ LLM Filter  │  Ollama classifies each job → YES/NO
  └──────┬──────┘
         │ relevant jobs
  ┌──────▼──────┐
  │   Storage   │  SQLite + CSV export
  └──────┬──────┘
         │
  ┌──────▼──────┐
  │  Notifiers  │  Console + Telegram
  └─────────────┘
```

---

## 💡 Suggestions to Improve the Agent

### More Job Sources
| Source | Type | Notes |
|--------|------|-------|
| LinkedIn Jobs | Scraping | Requires session cookies / Playwright |
| Naukri.com | Scraping | Use `naukri-api` or Playwright |
| Internshala | Scraping | Great for Indian internships |
| AngelList/Wellfound | API | Startup jobs |
| Google Jobs (SerpApi) | Paid API | Very broad coverage |
| GitHub Jobs Archive | Free | Remote-first roles |

### Better Filtering
- Add a **skills extractor** (extract required skills from job description)
- Score jobs 1–10 instead of binary YES/NO
- Filter by **salary range** if available
- Add **resume-match scoring** by sending your resume to the LLM alongside each job

### Smarter Deduplication
- Fuzzy title+company matching (using `rapidfuzz`) to catch near-duplicates
- URL normalisation (remove tracking params before hashing)

### Scheduling Improvements
- Use **APScheduler** or **Celery** for production-grade scheduling
- Add `--run-once` CLI flag for manual runs
- Deploy to a free cloud VM (Render, Railway, Fly.io) for 24/7 operation

### Notifications
- Add **email** support (smtplib / SendGrid)
- Add a **WhatsApp** notifier (Twilio or WhatsApp Business API)
- **Daily digest** mode — collect all day, send one summary at 8 AM

### Data & Analytics
- Build a simple **Streamlit dashboard** to browse jobs interactively
- Track which companies hire freshers most often
- Alert when a **dream company** posts any new role

### Reliability
- Add retry logic with **exponential backoff** for failed scrapes
- Rotate **User-Agent** strings to avoid blocks
- Use **proxies** if Indeed starts rate-limiting you

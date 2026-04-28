# LeadPilot AI — Full Project Analysis & Production Roadmap

---

## 🏗️ What is LeadPilot?

LeadPilot is a **fully automated B2B client acquisition engine** built in Python.

It takes a niche (e.g. "restaurants") and a city (e.g. "Bangalore"), and automatically:
1. Finds local businesses on Google Maps
2. Scores them by their digital presence (no website = hot lead)
3. Writes a personalized outreach email using GPT
4. Sends that email via Mailgun
5. Marks leads as "contacted" in the database

**One command. Full pipeline.**

```bash
python app/main.py --niche "restaurants" --location "Bangalore" --limit 20
```

---

## 📁 Project Structure

```
LeadPilot AI/
├── app/
│   ├── main.py              # Orchestrator — runs the full pipeline
│   ├── scraper/
│   │   └── google_maps.py   # Playwright scraper for Google Maps
│   ├── db/
│   │   └── database.py      # SQLite database layer
│   ├── scoring/
│   │   └── lead_score.py    # Lead scoring and prioritization
│   ├── ai/
│   │   └── generator.py     # OpenAI email generation
│   └── outreach/
│       └── mailer.py        # Mailgun email sending
├── data/
│   └── leadpilot.db         # SQLite database (auto-created)
├── logs/
│   └── email.log            # Outreach activity log
├── plans/                   # All implementation and walkthrough docs
├── .env                     # Secret keys (NOT committed to git)
└── requirements.txt
```

---

## 🔁 How the Pipeline Works (Step-by-Step)

```
[CLI Input] --niche "restaurants" --location "Bangalore" --limit 20
     ↓
[Scraper] → Playwright opens Google Maps → Extracts Name, Address, Phone, Website
     ↓
[Database] → Inserts leads into SQLite → Skips duplicates
     ↓
[Scoring Engine] → Scores each lead → Marks HIGH as "ready", others "pending"
     ↓
[AI Generator] → Fetches "ready" leads → GPT writes personalized emails
     ↓
[Mailer] → Sends via Mailgun → Marks lead as "contacted" in DB
```

---

## 🐛 CONFIRMED BUGS (Code-Level Issues Found in Audit)

### BUG 1 — `database.py`: Relative DB Path Will Break
**File:** `app/db/database.py`, Line 6
```python
DB_PATH = os.path.join("data", "leadpilot.db")
```
**Problem:** This path is relative to whatever directory you run the script FROM.
If you run from inside `app/`, it looks for `app/data/leadpilot.db`. If you run from root, it looks for `data/leadpilot.db`.
This will cause a `FileNotFoundError` depending on where you launch from.

**Fix Needed:** Use an absolute path anchored to the file's location.
```python
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "leadpilot.db")
```

---

### BUG 2 — `mailer.py`: Mailgun URL Builds Before Keys Are Loaded
**File:** `app/outreach/mailer.py`, Line 11
```python
MAILGUN_URL = f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages"
```
**Problem:** `MAILGUN_DOMAIN` is fetched at import time. At this point, `.env` may not be fully loaded yet (since only `main.py` calls `load_dotenv()`). The URL will silently become `https://api.mailgun.net/v3/None/messages`, which will cause all emails to fail with no obvious error.

**Fix Needed:** Build the URL dynamically inside the `send_emails()` function.

---

### BUG 3 — `generator.py`: Hard Crash on Import if Key Is Missing
**File:** `app/ai/generator.py`, Lines 8-9
```python
if not api_key or api_key == "your_openai_api_key_here":
    raise ValueError("OPENAI_API_KEY not found...")
```
**Problem:** This `raise` happens at **import time**, not inside a function. So even if another module just does `from app.ai.generator import generate_emails`, the entire program crashes immediately, before `main.py` can even try to recover.

**Fix Needed:** Move this validation inside `generate_emails()` so the error is catchable.

---

### BUG 4 — `lead_score.py`: Re-Scores ALL Leads Every Run
**File:** `app/scoring/lead_score.py`, Line 49
```python
leads = get_leads(limit=100)
```
**Problem:** Every time you run the pipeline, the scoring engine fetches **all** leads and re-scores them, including ones already `contacted`. This will reset the status of a `contacted` lead back to `pending` or `ready`, potentially triggering another email to the same person.

**Fix Needed:** Only score leads with `status = "new"`.
```python
leads = get_leads(limit=100, status="new")
```

---

### BUG 5 — `scraper/google_maps.py`: `listings_collected` is Unused
**File:** `app/scraper/google_maps.py`, Line 51
```python
listings_collected = 0
```
This variable is declared but never used or updated. While not a crash bug, it is dead code that signals a logic error in the scroll tracking.

---

### BUG 6 — `scraper`: `niche` and `location` Are NOT Passed to DB
**File:** `app/scraper/google_maps.py`, Lines 112-117
```python
results.append({
    "name": ...,
    "address": ...,
    "phone": ...,
    "website": ...
})
```
**Problem:** The `niche` and `location` CLI args are scraped from user input, but they are **never added to the result dictionary**. The `leads` table has `niche` and `location` columns, and the scoring/AI generation depends on `niche` to write relevant emails. They will always be `NULL` in the DB.

**Fix Needed:** Pass `keyword` and `location` into `results.append()`.

---

## 🕵️ HIDDEN RISKS (Will Hit You in Production)

### RISK 1 — The "Email Gap" (Critical for Outreach)
Google Maps **does not expose email addresses**. The scraper collects Name, Phone, Website — but no email.

The mailer checks for `lead.get("email")` and skips everyone who doesn't have one.
**Result:** 100% of your emails will be skipped unless you manually add emails to the DB.

**Solution:** Build an **Email Finder module** that:
- Visits each lead's website URL
- Scrapes `mailto:` links or `contact@` style patterns
- Optionally uses Hunter.io API

---

### RISK 2 — Scraper Selector Fragility
The scraper depends on Google Maps CSS selectors like `a.hfpxzc` and `div.m67qY`. Google updates these every few weeks. When they change, **the entire scraper returns 0 results silently**.

**Solution:** Add fallback selectors + a validation check that warns if 0 results are returned.

---

### RISK 3 — No Logging in the Scraper or Scoring Modules
Only `mailer.py` uses Python's `logging` module. The scraper and scorer only use `print()`. In a production environment, prints disappear. You'll have no trace of what happened when something fails at 2 AM.

---

### RISK 4 — No `.gitignore`
If you push this project to GitHub without a `.gitignore`, your `.env` file (containing your OpenAI and Mailgun secrets) will be exposed publicly. This is a **serious security vulnerability**.

---

### RISK 5 — `insert_many()` Opens N Database Connections
```python
def insert_many(leads: list):
    for lead in leads:
        insert_lead(lead)  # Opens a new DB connection for each lead
```
If you scrape 50 leads, this opens 50 separate DB connections. It works, but it is slow and inefficient. A proper bulk insert uses `executemany()`.

---

## 🗺️ PRODUCTION ROADMAP (What To Do Next, In Order)

### Phase 1 — Stability Fixes (Do This First)
These are the bugs that need to be fixed before the pipeline can run end-to-end reliably.

| Priority | Fix | File |
| :--- | :--- | :--- |
| 🔴 Critical | Fix relative `DB_PATH` | `database.py` |
| 🔴 Critical | Build `MAILGUN_URL` dynamically | `mailer.py` |
| 🔴 Critical | Move API key check inside function | `generator.py` |
| 🔴 Critical | Only score `new` leads | `lead_score.py` |
| 🟡 High | Pass `niche` and `location` to scraper results | `google_maps.py` |
| 🟡 High | Add `.gitignore` with `.env` | project root |

### Phase 2 — Email Gap Solution
Without emails, the outreach engine does nothing. This is the most important feature addition.

- Build `app/scraper/email_finder.py`
- Visits each lead's `website` URL using `requests` + `BeautifulSoup`
- Finds `mailto:` links and contact email patterns
- Optionally integrates Hunter.io API for professional-grade email finding
- Stores found email back into `leads.email`

### Phase 3 — Robustness & Logging
- Add Python `logging` to the scraper and scoring modules
- Add a `--dry-run` flag to `main.py` (scrape + score, but don't send)
- Add retry logic to the OpenAI call (handles rate limits)
- Validate at startup that all required `.env` vars are present before running

### Phase 4 — Scale & Optimization
- Convert `insert_many()` to use `executemany()` for real bulk inserts
- Add SQLite indexes on `status` and `name` columns for faster queries
- Add lead deduplication at the scraper level (before hitting the DB)

### Phase 5 — Scheduling & Deployment
- Add a `scheduler.py` using `schedule` or `APScheduler` to auto-run daily
- Package into a Docker container
- Deploy to a VPS (DigitalOcean/AWS EC2) or a serverless cron (GitHub Actions)

---

## ✅ Immediate Action Items for You

Before touching code, do these 3 things:

1. **Add your real API key to `.env`:**
   ```env
   OPENAI_API_KEY=sk-your-actual-key
   MAILGUN_API_KEY=your-key
   MAILGUN_DOMAIN=your-domain.com
   SENDER_EMAIL=You <you@yourdomain.com>
   ```

2. **Install Playwright browsers:**
   ```bash
   playwright install chromium
   ```

3. **Install all dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

*Report generated by full code audit of LeadPilot AI — April 2026*

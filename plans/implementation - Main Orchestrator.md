# Implementation Plan - Main Orchestrator (LeadPilot)

## 1. Module Structure
- File: `app/main.py`
- Role: Central control unit that coordinates all LeadPilot modules.

## 2. Pipeline Stages
The orchestrator executes the client acquisition workflow in a strict sequence:

1.  **Ingestion (Scraping)**:
    - Calls `scrape_google_maps` with user-provided niche and location.
    - Captures raw business data from Google Maps.
2.  **Persistence (Database)**:
    - Passes raw leads to `insert_many` for storage.
    - Handles duplicate prevention automatically via the DB module.
3.  **Intelligence (Scoring)**:
    - Calls `score_leads` to analyze data and prioritize prospects.
    - Updates leads with numerical scores and statuses (`ready` or `pending`).
4.  **Creative (AI Generation)**:
    - Calls `generate_emails` to produce personalized outreach for `ready` leads.
5.  **Outreach (Mailer)**:
    - Calls `send_emails` to deliver messages via Mailgun and updates status to `contacted`.

## 3. CLI Interface
- Uses `argparse` for a professional command-line experience.
- Arguments:
    - `--niche`: Type of business (e.g., "Dental Clinic").
    - `--location`: Geographic target (e.g., "Austin, TX").
    - `--limit`: Optional maximum number of leads to scrape.

## 4. Error Handling & Robustness
- Each stage is wrapped in a try-except block.
- A failure in one stage (e.g., scraping timeout) will be logged, but won't necessarily crash the entire script if subsequent steps can still run on existing data.
- Clear console logging provides real-time feedback on progress.

## 5. Execution Command
```bash
python app/main.py --niche "restaurants" --location "Bangalore" --limit 20
```

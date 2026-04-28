# Walkthrough - Main Orchestrator (LeadPilot)

The Main Orchestrator (`app/main.py`) is the brain of LeadPilot. It connects all independent modules—Scraper, Database, Scoring, AI, and Mailer—into a seamless, automated machine.

## How it Works

The orchestrator follows a 5-step sequential process:
1. **Scrape**: Find businesses on Google Maps.
2. **Store**: Save them to the local SQLite database.
3. **Score**: Identify which businesses are high-value prospects.
4. **Generate**: Use AI to write a personalized outreach email for high-value leads.
5. **Send**: Deliver the emails through Mailgun and mark them as contacted.

## Usage

You can run the entire system from your terminal using simple arguments:

```bash
python app/main.py --niche "Dental Clinics" --location "New York" --limit 25
```

### CLI Arguments:
- `--niche`: The type of business you want to target.
- `--location`: The city or area to search in.
- `--limit`: (Optional) The maximum number of leads to collect. Defaults to 50.

## Error Handling

Each stage of the pipeline is isolated. If the AI generator fails due to an API limit, the script will catch the error and log it without crashing the entire system. This allows you to inspect the database and resume or troubleshoot specific stages.

## Logging

Progress is printed directly to your console, providing a clear view of the pipeline's status:
- `[INFO]` for progress updates.
- `[ERROR]` for any issues encountered during a specific stage.

## Scheduled Runs
Because this is a CLI script, you can easily schedule it using:
- **Windows**: Task Scheduler
- **Linux/Mac**: Crontab
- **Cloud**: GitHub Actions or a dedicated VPS.

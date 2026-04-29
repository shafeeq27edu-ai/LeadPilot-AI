import argparse
import sys
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Force load .env from project root for reliability
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Debug: Check if key is loaded (only prints the first few chars for safety)
api_key_check = os.getenv("OPENAI_API_KEY")
if api_key_check:
    logger.debug(f"OPENAI_API_KEY loaded: {api_key_check[:6]}...")
else:
    logger.debug("OPENAI_API_KEY is STILL None")

def validate_env():
    """Validates that all required environment variables are present."""
    required_vars = ["OPENAI_API_KEY", "MAILGUN_API_KEY", "MAILGUN_DOMAIN", "SENDER_EMAIL"]
    missing_vars = [var for var in required_vars if not os.getenv(var) or os.getenv(var) == "your_openai_api_key_here"]
    if missing_vars:
        logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
        logger.error("Please update your .env file before running.")
        sys.exit(1)

# Ensure the root directory is in the path for module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.scraper.google_maps import scrape_google_maps
from app.scraper.email_finder import find_emails
from app.db.database import insert_many
from app.scoring.lead_score import score_leads
from app.ai.generator import generate_emails
from app.outreach.mailer import send_emails

def run_pipeline(niche: str, location: str, limit: int, dry_run: bool = False):
    """
    Orchestrates the full LeadPilot pipeline.
    """
    print("="*50)
    print(f"🚀 LeadPilot Starting: {niche} in {location}")
    if dry_run:
        print("⚠️  DRY RUN MODE ENABLED - No emails will be sent")
    print("="*50)

    # --- STEP 1: SCRAPING ---
    logger.info("Step 1: Scraping leads...")
    try:
        raw_leads = scrape_google_maps(niche, location, max_results=limit)
        logger.info(f"{len(raw_leads)} leads collected from Google Maps.")
    except Exception as e:
        logger.error(f"Scraping failed: {e}")
        return

    # --- STEP 2: STORAGE ---
    logger.info("Step 2: Storing leads in database...")
    try:
        insert_many(raw_leads)
        logger.info("Database updated.")
    except Exception as e:
        logger.error(f"Database storage failed: {e}")
        # We can continue if we already have leads in DB, but usually this is a blocker
        return

    # --- STEP 3: EMAIL DISCOVERY ---
    logger.info("Step 3: Discovering email addresses from lead websites...")
    try:
        found_emails = find_emails(limit=limit)
        logger.info(f"Email discovery complete. {len(found_emails)} emails found.")
    except Exception as e:
        logger.warning(f"Email discovery failed: {e}. Continuing pipeline...")
        # Non-fatal — pipeline continues, mailer will skip leads without emails

    # --- STEP 4: SCORING ---
    logger.info("Step 4: Scoring leads...")
    try:
        scored_leads = score_leads()
        logger.info(f"Scoring completed. {len(scored_leads)} leads processed.")
    except Exception as e:
        logger.error(f"Scoring failed: {e}")
        return

    # --- STEP 5: AI GENERATION ---
    logger.info("Step 5: Generating AI personalized emails...")
    try:
        emails = generate_emails()
        logger.info(f"{len(emails)} personalized emails generated.")
    except Exception as e:
        logger.error(f"AI generation failed: {e}")
        return

    # --- STEP 6: OUTREACH ---
    if dry_run:
        logger.info("Step 6: Skipping outreach (DRY RUN).")
    else:
        logger.info("Step 6: Sending emails via Mailgun...")
        try:
            if not emails:
                logger.info("No emails to send.")
            else:
                send_emails(emails)
                logger.info("Outreach process complete.")
        except Exception as e:
            logger.error(f"Outreach failed: {e}")
            return

    print("\n" + "="*50)
    print("✅ Pipeline execution finished successfully!")
    print("="*50)

def main():
    validate_env()
    
    parser = argparse.ArgumentParser(description="LeadPilot: AI-Powered Client Acquisition Engine")
    
    parser.add_argument("--niche", type=str, required=True, help="Business type (e.g., 'restaurants')")
    parser.add_argument("--location", type=str, required=True, help="Location (e.g., 'Bangalore')")
    parser.add_argument("--limit", type=int, default=50, help="Max leads to scrape (default: 50)")
    parser.add_argument("--dry-run", action="store_true", help="Run the pipeline without sending emails")
    
    args = parser.parse_args()
    
    run_pipeline(args.niche, args.location, args.limit, args.dry_run)

if __name__ == "__main__":
    main()

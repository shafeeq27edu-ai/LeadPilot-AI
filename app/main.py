import argparse
import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Force load .env from project root for reliability
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Debug: Check if key is loaded (only prints the first few chars for safety)
api_key_check = os.getenv("OPENAI_API_KEY")
if api_key_check:
    print(f"[DEBUG] OPENAI_API_KEY loaded: {api_key_check[:6]}...")
else:
    print("[DEBUG] OPENAI_API_KEY is STILL None")

# Ensure the root directory is in the path for module imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.scraper.google_maps import scrape_google_maps
from app.scraper.email_finder import find_emails
from app.db.database import insert_many
from app.scoring.lead_score import score_leads
from app.ai.generator import generate_emails
from app.outreach.mailer import send_emails

def run_pipeline(niche: str, location: str, limit: int):
    """
    Orchestrates the full LeadPilot pipeline.
    """
    print("="*50)
    print(f"🚀 LeadPilot Starting: {niche} in {location}")
    print("="*50)

    # --- STEP 1: SCRAPING ---
    print("\n[INFO] Step 1: Scraping leads...")
    try:
        raw_leads = scrape_google_maps(niche, location, max_results=limit)
        print(f"[INFO] {len(raw_leads)} leads collected from Google Maps.")
    except Exception as e:
        print(f"[ERROR] Scraping failed: {e}")
        return

    # --- STEP 2: STORAGE ---
    print("\n[INFO] Step 2: Storing leads in database...")
    try:
        insert_many(raw_leads)
        print("[INFO] Database updated.")
    except Exception as e:
        print(f"[ERROR] Database storage failed: {e}")
        # We can continue if we already have leads in DB, but usually this is a blocker
        return

    # --- STEP 3: EMAIL DISCOVERY ---
    print("\n[INFO] Step 3: Discovering email addresses from lead websites...")
    try:
        found_emails = find_emails(limit=limit)
        print(f"[INFO] Email discovery complete. {len(found_emails)} emails found.")
    except Exception as e:
        print(f"[WARNING] Email discovery failed: {e}. Continuing pipeline...")
        # Non-fatal — pipeline continues, mailer will skip leads without emails

    # --- STEP 4: SCORING ---
    print("\n[INFO] Step 4: Scoring leads...")
    try:
        scored_leads = score_leads()
        print(f"[INFO] Scoring completed. {len(scored_leads)} leads processed.")
    except Exception as e:
        print(f"[ERROR] Scoring failed: {e}")
        return

    # --- STEP 5: AI GENERATION ---
    print("\n[INFO] Step 5: Generating AI personalized emails...")
    try:
        emails = generate_emails()
        print(f"[INFO] {len(emails)} personalized emails generated.")
    except Exception as e:
        print(f"[ERROR] AI generation failed: {e}")
        return

    # --- STEP 6: OUTREACH ---
    print("\n[INFO] Step 6: Sending emails via Mailgun...")
    try:
        if not emails:
            print("[INFO] No emails to send.")
        else:
            send_emails(emails)
            print("[INFO] Outreach process complete.")
    except Exception as e:
        print(f"[ERROR] Outreach failed: {e}")
        return

    print("\n" + "="*50)
    print("✅ Pipeline execution finished successfully!")
    print("="*50)

def main():
    parser = argparse.ArgumentParser(description="LeadPilot: AI-Powered Client Acquisition Engine")
    
    parser.add_argument("--niche", type=str, required=True, help="Business type (e.g., 'restaurants')")
    parser.add_argument("--location", type=str, required=True, help="Location (e.g., 'Bangalore')")
    parser.add_argument("--limit", type=int, default=50, help="Max leads to scrape (default: 50)")
    
    args = parser.parse_args()
    
    run_pipeline(args.niche, args.location, args.limit)

if __name__ == "__main__":
    main()
